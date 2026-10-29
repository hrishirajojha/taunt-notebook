from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, field_validator
from typing import List, Literal, Optional
from datetime import datetime, timezone
from pathlib import Path
import os
import time
import asyncio
import re
import json
import uuid
import random
import logging
from json_repair import repair_json
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate

from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

client = AsyncIOMotorClient(os.environ['MONGO_URL'])
db = client[os.environ['DB_NAME']]
LLM_KEY = os.environ['EMERGENT_LLM_KEY']

app = FastAPI()
api_router = APIRouter(prefix="/api")
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

CHARACTERS = ["Papa", "Mummy", "Dost", "Chacha", "Sharma Ji", "Kaam Waali Didi", "Rishtedaar",
              "Ex", "Boss", "Dadi", "Teacher", "Insta Commenter"]
VIBE_HINT = {
    "desi drama": "filmy, dramatic Bollywood-style dialogue",
    "sarcasm": "dry sarcasm and internet slang like 'bro thinks', 'its giving'",
    "meme": "short, punchy meme captions",
    "trash talk": "fighting-game trash talk and gaming references",
}
SAVAGE_HINT = {1: "gentle teasing", 2: "light roasting", 3: "proper roasting", 4: "sharp, savage roasting", 5: "brutal roasting"}
LANG_HINT = {
    "hinglish": "hinglish, an even mix of Hindi and English",
    "zyada hindi": "zyada hindi, mostly Hindi words",
    "zyada english": "zyada english, mostly English with a Hindi flavour",
}
Language = Literal["hinglish", "zyada hindi", "zyada english"]
Vibe = Literal["desi drama", "sarcasm", "meme", "trash talk"]

SYSTEM_PROMPT = """You write short, hilarious, painfully relatable reactions that people in a typical Indian middle-class social circle say when someone shares an unconventional dream. Each character has a distinct voice: Papa always asks about paisa and stability; Mummy worries and compares; Chacha brags about his kid going to Canada or the US; Dost roasts with nicknames like 'ae majnu' or 'bhai tu?'; Sharma Ji brings up his son; Kaam Waali Didi is cheeky and street-smart and is never the butt of the joke; Rishtedaar asks 'shaadi kab?'; the Ex is passive-aggressive; Boss talks about deadlines and appraisals; Dadi is sweet but savage; Teacher compares you to the toppers; Insta Commenter says 'bro thinks...'.
Write the requested 1 or 2-round argument. If 2 rounds: round 1 is their first reaction, round 2 is their final, most savage shot and must make sense after EITHER round 1 reply. If 1 round: write a single savage taunt about the dream. Every round has a 'smart' reply (clever, calm, max 15 words) and a 'savage' reply (brutal but never hateful, max 15 words); the final round's replies must work as finishers that shut them up for good. Taunts max 20 words, specific to the dream, in that character's voice. No like counts, no explanations, output JSON only.
Vibe: [desi drama = filmy, dramatic Bollywood-style dialogue | sarcasm = dry sarcasm and internet slang like 'bro thinks', 'its giving' | meme = short, punchy meme captions | trash talk = fighting-game trash talk and gaming references].
Savage level [1-5]: 1 is gentle teasing, 5 is brutal roasting.
Language: Roman-script Hinglish matching [hinglish / zyada hindi / zyada english]. Never Devanagari.
No hashtags, no emojis inside lines, no em dashes or en dashes. Never put double quotes inside a line; use single quotes if you must quote something.
Never use casteist, communal, religious, sexual, body-shaming or slur-based humour. Roast the dream and the situation, never anyone's identity.
Return only valid JSON in the required shape.

FEW-SHOT EXAMPLE (round 1 taunts only)
Dream: "shayar"
Dost: "Ae majnu, kaun kaat ke gayi re tera ab?"
Papa: "Ye sab toh theek hai, par paisa?"
Chacha: "Arey mera beta toh Canada jaa raha hai higher studies ke liye, hahaha."
Kaam Waali Didi: "Mere liye likh raha hai na tu?"
"""

ROUND = '{"taunt":"...","smart":"...","savage":"..."}'
COUNTER_RULE = ("This character WINS this fight. Also write \"counter\": their final line that beats the user's final reply, "
                "max 15 words, savage but never hateful, and it must work after EITHER final reply.")
MODEL = ("openai", "gpt-5.4-mini")
CALL_TIMEOUT = 15


class FightError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def shape(n, lose):
    out = '{"character":"<name>","rounds":[' + ",".join([ROUND] * n) + ']'
    return out + (',"counter":"..."}' if lose else "}")


def pick_rounds():
    return random.choice([1, 2])


LOSE_CHANCE = 0.1
ERR = "rishtedaar abhi busy hain, dubara try kar"


class Settings(BaseModel):
    dream: str = Field(min_length=1, max_length=40)
    savage_level: int = Field(ge=1, le=5)
    vibe: Vibe
    language: Language

    @field_validator("dream")
    @classmethod
    def strip_dream(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("dream empty")
        return v


class GenerateIn(Settings):
    characters: List[str] = Field(min_length=1, max_length=4)

    @field_validator("characters")
    @classmethod
    def known_chars(cls, v):
        if any(c not in CHARACTERS for c in v) or len(set(v)) != len(v):
            raise ValueError("unknown character")
        return v


class RegenerateIn(Settings):
    character: Literal[tuple(CHARACTERS)]
    outcome: Literal["win", "lose"] = "win"
    rounds: Literal[1, 2] = 2


class FightIn(BaseModel):
    session_id: str
    character: Literal[tuple(CHARACTERS)]
    rounds: Optional[Literal[1, 2]] = None


class Round(BaseModel):
    taunt: str
    smart: str
    savage: str


class Fight(BaseModel):
    character: str
    rounds: List[Round]
    outcome: Literal["win", "lose"] = "win"
    counter: Optional[str] = None


class GenerateOut(BaseModel):
    most_savage: str
    fights: List[Fight]


class SessionOut(BaseModel):
    session_id: str
    characters: List[str]


def no_dash(s):
    return re.sub(r"\s*[\u2014\u2013]\s*", ", ", str(s)).lstrip(", ").strip()


def build_prompt(s, character, lose, n):
    return (
        f'Dream: "{s.dream}"\n'
        f"Character: {character}\n"
        f"Rounds: {n}\n"
        f"Savage level: {s.savage_level}/5 ({SAVAGE_HINT[s.savage_level]})\n"
        f"Vibe: {s.vibe} ({VIBE_HINT[s.vibe]})\n"
        f"Language: {LANG_HINT[s.language]}\n"
        + (COUNTER_RULE + "\n" if lose else "")
        + f"Return ONLY valid JSON, exactly this shape: {shape(n, lose)}\n"
        + f"'rounds' must be an array of exactly {n} separate objects, one per round."
    )


def split_dupes(pairs):
    out, cur = {}, {}
    rounds = []
    for k, v in pairs:
        if k in ("taunt", "smart", "savage"):
            if k in cur:
                rounds.append(cur)
                cur = {}
            cur[k] = v
        else:
            out[k] = v
    if rounds and cur:
        rounds.append(cur)
        out["__rounds"] = rounds
    elif cur:
        out.update(cur)
    return out


def flatten(data):
    if isinstance(data, dict) and isinstance(data.get("rounds"), list):
        fixed = []
        for r in data["rounds"]:
            fixed.extend(r.pop("__rounds") if isinstance(r, dict) and "__rounds" in r else [r])
        merged = []
        for r in fixed:
            if merged and isinstance(r, dict) and isinstance(merged[-1], dict) and not set(r) & set(merged[-1]) and len(merged[-1]) < 3:
                merged[-1].update(r)
            else:
                merged.append(r)
        data["rounds"] = merged
    return data


def parse_json(text):
    text = re.sub(r"```(?:json)?", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no json")
    try:
        return flatten(json.loads(text[start:end + 1], object_pairs_hook=split_dupes))
    except json.JSONDecodeError:
        return repair_json(text[start:end + 1], return_objects=True)


DEVA = re.compile(r"[\u0900-\u097F]")
DEVA_WORD = re.compile(r"[\u0900-\u097F]+")
ROMAN_ONLY = "\nROMAN SCRIPT ONLY. No Hindi script (Devanagari) characters at all. Write Hindi words in English letters."


class DevaError(ValueError):
    pass


def roman(text):
    def word(m):
        w = m.group(0)
        out = transliterate(w, sanscript.DEVANAGARI, sanscript.HK).lower()
        if len(out) > 2 and out.endswith("a") and "\u0915" <= w[-1] <= "\u0939":
            out = out[:-1]
        return out
    return DEVA_WORD.sub(word, text).replace("\u0964", ".")


def romanize(f):
    f.rounds = [Round(taunt=roman(r.taunt), smart=roman(r.smart), savage=roman(r.savage)) for r in f.rounds]
    if f.counter:
        f.counter = roman(f.counter)
    return f


def has_deva(f):
    return any(DEVA.search(t) for r in f.rounds for t in (r.taunt, r.smart, r.savage)) or bool(f.counter and DEVA.search(f.counter))


def to_fight(data, character, lose, n):
    rounds = data.get("rounds") or []
    if len(rounds) < n:
        raise ValueError(f"need {n} rounds")
    clean = []
    for r in rounds[:n]:
        if not all(str(r.get(k) or "").strip() for k in ("taunt", "smart", "savage")):
            raise ValueError("empty line")
        clean.append(Round(**{k: re.sub(r"^[.\u2026\s]+", "", no_dash(r[k])) for k in ("taunt", "smart", "savage")}))
    counter = no_dash(data.get("counter") or "") if lose else None
    if lose and not counter:
        raise ValueError("missing counter")
    return Fight(character=character, rounds=clean, outcome="lose" if lose else "win", counter=counter)


async def ask_fight(s, character, lose, n, fresh=False):
    prompt = build_prompt(s, character, lose, n) + ("\nWrite a fresh, different take this time." if fresh else "")
    code = "LLM_ERROR"
    for attempt in range(2):
        t0 = time.monotonic()
        reply = ""
        try:
            chat = LlmChat(api_key=LLM_KEY, session_id=str(uuid.uuid4()), system_message=SYSTEM_PROMPT) \
                .with_model(*MODEL).with_params(max_tokens=700)
            extra = (ROMAN_ONLY if code == "DEVANAGARI" else "\nReturn ONLY valid JSON.") if attempt else ""
            reply = await asyncio.wait_for(chat.send_message(UserMessage(text=prompt + extra)), CALL_TIMEOUT) or ""
            f = to_fight(parse_json(reply), character, lose, n)
            if has_deva(f):
                if attempt == 0:
                    raise DevaError("devanagari")
                f = romanize(f)
            logger.info("fight ok %s model=%s rounds=%d attempt=%d %.2fs out_chars=%d", character, MODEL[1], n, attempt + 1, time.monotonic() - t0, len(reply))
            return f
        except asyncio.TimeoutError:
            code = "LLM_TIMEOUT"
        except DevaError:
            code = "DEVANAGARI"
        except (ValueError, json.JSONDecodeError, AttributeError, TypeError):
            code = "PARSE_FAIL"
        except Exception as e:
            status = getattr(e, "status_code", None)
            code = f"LLM_{status}" if status else "LLM_ERROR"
        logger.warning("fight fail %s attempt=%d code=%s %.2fs | %r", character, attempt + 1, code, time.monotonic() - t0, str(reply)[:200])
    raise FightError(code)


def most_savage(fights, savage_level):
    return max(fights, key=lambda f: max(len(r.taunt) for r in f.rounds) * savage_level).character


def pick_loser(characters):
    return random.choice(characters) if random.random() < LOSE_CHANCE else None


async def log(kind, body, fights):
    await db.generations.insert_one({
        "id": str(uuid.uuid4()), "type": kind, **body.model_dump(),
        "fights": [f.model_dump() for f in fights],
        "created_at": datetime.now(timezone.utc).isoformat(),
    })


@api_router.get("/")
async def root():
    return {"message": "rabe gaiter"}


@api_router.post("/session", response_model=SessionOut)
async def session(body: GenerateIn):
    sid = str(uuid.uuid4())
    await db.sessions.insert_one({
        "id": sid, **body.model_dump(), "loser": pick_loser(body.characters),
        "rounds": {c: pick_rounds() for c in body.characters},
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    return SessionOut(session_id=sid, characters=body.characters)


@api_router.post("/fight", response_model=Fight)
async def fight(body: FightIn):
    doc = await db.sessions.find_one({"id": body.session_id}, {"_id": 0})
    if not doc or body.character not in doc["characters"]:
        raise HTTPException(status_code=404, detail="session not found")
    s = Settings(**{k: doc[k] for k in ("dream", "savage_level", "vibe", "language")})
    try:
        n = body.rounds or doc.get("rounds", {}).get(body.character) or pick_rounds()
        f = await ask_fight(s, body.character, doc.get("loser") == body.character, n)
    except FightError as e:
        raise HTTPException(status_code=503, detail={"message": ERR, "code": e.code})
    await log("fight", s, [f])
    return f


@api_router.post("/generate", response_model=GenerateOut)
async def generate(body: GenerateIn):
    loser = pick_loser(body.characters)
    results = await asyncio.gather(*[ask_fight(body, c, c == loser, pick_rounds()) for c in body.characters], return_exceptions=True)
    fights = [r for r in results if isinstance(r, Fight)]
    if not fights:
        logger.error("generate failed: %s", results)
        raise HTTPException(status_code=503, detail={"message": ERR, "code": next(r.code for r in results if isinstance(r, FightError))})
    await log("generate", body, fights)
    return GenerateOut(most_savage=most_savage(fights, body.savage_level), fights=fights)


@api_router.post("/regenerate", response_model=Fight)
async def regenerate(body: RegenerateIn):
    try:
        f = await ask_fight(body, body.character, body.outcome == "lose", body.rounds, fresh=True)
    except FightError as e:
        raise HTTPException(status_code=503, detail={"message": ERR, "code": e.code})
    await log("regenerate", body, [f])
    return f


app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
