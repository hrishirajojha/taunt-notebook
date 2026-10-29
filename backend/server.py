from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, field_validator
from typing import List, Literal, Optional
from datetime import datetime, timezone
from pathlib import Path
import os
import asyncio
import re
import json
import uuid
import random
import logging
from json_repair import repair_json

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
For each character, write a 3-round argument. Round 1 is their first reaction to the dream. Round 2 is their reply after the user talks back, and must make sense after EITHER of the user's round 1 replies. Round 3 is their final, most savage shot, which must also make sense after either round 2 reply. For every round, write two user replies: 'smart' (clever, calm, max 15 words) and 'savage' (brutal but never hateful, max 15 words). Each round 3 reply must work as a finishing line that shuts them up for good. Taunts stay max 20 words, each specific to the dream and escalating in savageness from round 1 to round 3, while staying in that character's voice. Do not include like counts.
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
SHAPE = '{"character":"<name>","rounds":[' + ",".join([ROUND] * 3) + ']}'
SHAPE_LOSE = SHAPE[:-1] + ',"counter":"..."}'
COUNTER_RULE = ("This character WINS this fight. Also write \"counter\": their final line that beats the user's round 3 reply, "
                "max 15 words, savage but never hateful, and it must work after EITHER round 3 reply.")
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


class FightIn(BaseModel):
    session_id: str
    character: Literal[tuple(CHARACTERS)]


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


def build_prompt(s, character, lose):
    return (
        f'Dream: "{s.dream}"\n'
        f"Character: {character}\n"
        f"Savage level: {s.savage_level}/5 ({SAVAGE_HINT[s.savage_level]})\n"
        f"Vibe: {s.vibe} ({VIBE_HINT[s.vibe]})\n"
        f"Language: {LANG_HINT[s.language]}\n"
        + (COUNTER_RULE + "\n" if lose else "")
        + f"Return JSON only, exactly this shape: {SHAPE_LOSE if lose else SHAPE}"
    )


def parse_json(text):
    text = re.sub(r"```(?:json)?", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no json")
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return repair_json(text[start:end + 1], return_objects=True)


def to_fight(data, character, lose):
    rounds = data.get("rounds") or []
    if len(rounds) < 3:
        raise ValueError("need 3 rounds")
    clean = []
    for r in rounds[:3]:
        if not all(str(r.get(k, "")).strip() for k in ("taunt", "smart", "savage")):
            raise ValueError("empty line")
        clean.append(Round(**{k: re.sub(r"^[.\u2026\s]+", "", no_dash(r[k])) for k in ("taunt", "smart", "savage")}))
    counter = no_dash(data.get("counter", "")) if lose else None
    if lose and not counter:
        raise ValueError("missing counter")
    return Fight(character=character, rounds=clean, outcome="lose" if lose else "win", counter=counter)


async def ask_fight(s, character, lose, fresh=False):
    prompt = build_prompt(s, character, lose) + ("\nWrite a fresh, different take this time." if fresh else "")
    last = None
    for _ in range(2):
        try:
            chat = LlmChat(api_key=LLM_KEY, session_id=str(uuid.uuid4()), system_message=SYSTEM_PROMPT) \
                .with_model("anthropic", "claude-opus-5-5").with_params(max_tokens=1500)
            reply = ""
            reply = await chat.send_message(UserMessage(text=prompt))
            return to_fight(parse_json(reply), character, lose)
        except Exception as e:
            last = e
            logger.warning("llm attempt failed for %s: %s | %r", character, e, str(reply)[:300])
    raise last


def most_savage(fights, savage_level):
    return max(fights, key=lambda f: sum(len(r.taunt) for r in f.rounds) * savage_level).character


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
        f = await ask_fight(s, body.character, doc.get("loser") == body.character)
    except Exception as e:
        logger.exception("fight failed: %s", e)
        raise HTTPException(status_code=503, detail=ERR)
    await log("fight", s, [f])
    return f


@api_router.post("/generate", response_model=GenerateOut)
async def generate(body: GenerateIn):
    loser = pick_loser(body.characters)
    results = await asyncio.gather(*[ask_fight(body, c, c == loser) for c in body.characters], return_exceptions=True)
    fights = [r for r in results if isinstance(r, Fight)]
    if not fights:
        logger.error("generate failed: %s", results)
        raise HTTPException(status_code=503, detail=ERR)
    await log("generate", body, fights)
    return GenerateOut(most_savage=most_savage(fights, body.savage_level), fights=fights)


@api_router.post("/regenerate", response_model=Fight)
async def regenerate(body: RegenerateIn):
    try:
        f = await ask_fight(body, body.character, body.outcome == "lose", fresh=True)
    except Exception as e:
        logger.exception("regenerate failed: %s", e)
        raise HTTPException(status_code=503, detail=ERR)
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
