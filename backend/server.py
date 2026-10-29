from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, field_validator
from typing import List, Literal
from datetime import datetime, timezone
from pathlib import Path
import os
import re
import json
import uuid
import random
import logging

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
For each character, write one reaction (max 20 words) that is specific to THIS dream, not generic. Then write a comeback (max 15 words) that cuts their sentence short and completes it in the user's favour: witty and confident, never mean.
Vibe: [desi drama = filmy, dramatic Bollywood-style dialogue | sarcasm = dry sarcasm and internet slang like 'bro thinks', 'its giving' | meme = short, punchy meme captions | trash talk = fighting-game trash talk and gaming references].
Savage level [1-5]: 1 is gentle teasing, 5 is brutal roasting.
Language: Roman-script Hinglish matching [hinglish / zyada hindi / zyada english]. Never Devanagari.
Also give each taunt a fun like count (e.g. '1.2k') and each comeback a much higher one (e.g. '48.9k'), and name the most savage character.
No hashtags, no emojis inside lines, no em dashes or en dashes.
Never use casteist, communal, religious, sexual, body-shaming or slur-based humour. Roast the dream and the situation, never anyone's identity.
Return only valid JSON in the required shape.

FEW-SHOT EXAMPLE
Dream: "shayar"
Dost: "Ae majnu, kaun kaat ke gayi re tera ab?"
Papa: "Ye sab toh theek hai, par paisa?"
Chacha: "Arey mera beta toh Canada jaa raha hai higher studies ke liye, hahaha."
Kaam Waali Didi: "Mere liye likh raha hai na tu?"
"""

SHAPE = ('{"most_savage":"<one of the characters>","reactions":[{"character":"...","line":"...",'
         '"comeback":"...","taunt_likes":"1.2k","comeback_likes":"48.9k"}]}')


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
    characters: List[str] = Field(min_length=1, max_length=6)

    @field_validator("characters")
    @classmethod
    def known_chars(cls, v):
        if any(c not in CHARACTERS for c in v) or len(set(v)) != len(v):
            raise ValueError("unknown character")
        return v


class RegenerateIn(Settings):
    character: Literal[tuple(CHARACTERS)]


class Reaction(BaseModel):
    character: str
    line: str
    comeback: str
    taunt_likes: str
    comeback_likes: str


class GenerateOut(BaseModel):
    most_savage: str
    reactions: List[Reaction]


def no_dash(s):
    return re.sub(r"\s*[\u2014\u2013]\s*", ", ", str(s)).lstrip(", ").strip()


def parse_likes(s):
    m = re.match(r"^\s*([\d.]+)\s*([kKmM]?)", str(s))
    if not m:
        return None
    n = float(m.group(1))
    return n * {"k": 1e3, "m": 1e6}.get(m.group(2).lower(), 1)


def fmt_likes(n):
    if n >= 1e6:
        return f"{n / 1e6:.1f}m".replace(".0m", "m")
    if n >= 1e3:
        return f"{n / 1e3:.1f}k".replace(".0k", "k")
    return str(int(n))


def fix_likes(taunt, comeback):
    t = parse_likes(taunt) or random.randint(800, 4000)
    c = parse_likes(comeback)
    if not c or c < t * 5:
        c = t * random.uniform(12, 40)
    return fmt_likes(t), fmt_likes(c)


def build_prompt(s, characters):
    return (
        f'Dream: "{s.dream}"\n'
        f"Characters (keep this exact order and spelling): {', '.join(characters)}\n"
        f"Savage level: {s.savage_level}/5 ({SAVAGE_HINT[s.savage_level]})\n"
        f"Vibe: {s.vibe} ({VIBE_HINT[s.vibe]})\n"
        f"Language: {LANG_HINT[s.language]}\n"
        f"Return JSON only, exactly this shape: {SHAPE}"
    )


def parse_json(text):
    text = re.sub(r"```(?:json)?", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no json")
    return json.loads(text[start:end + 1])


def pick(data, characters):
    by_name = {str(r.get("character", "")).strip().lower(): r for r in data.get("reactions", [])}
    out = []
    for c in characters:
        r = by_name.get(c.lower())
        if not r or not r.get("line") or not r.get("comeback"):
            raise ValueError(f"missing {c}")
        tl, cl = fix_likes(r.get("taunt_likes"), r.get("comeback_likes"))
        out.append(Reaction(character=c, line=no_dash(r["line"]), comeback=re.sub(r"^[.\u2026\s]+", "", no_dash(r["comeback"])),
                            taunt_likes=tl, comeback_likes=cl))
    savage = str(data.get("most_savage", "")).strip()
    match = next((c for c in characters if c.lower() == savage.lower()), characters[0])
    return match, out


async def ask(prompt, characters):
    last = None
    for _ in range(2):
        try:
            chat = LlmChat(api_key=LLM_KEY, session_id=str(uuid.uuid4()), system_message=SYSTEM_PROMPT) \
                .with_model("anthropic", "claude-opus-5-5")
            reply = await chat.send_message(UserMessage(text=prompt))
            return pick(parse_json(reply), characters)
        except Exception as e:
            last = e
            logger.warning("llm attempt failed: %s", e)
    raise last


async def log(kind, body, most_savage, reactions):
    await db.generations.insert_one({
        "id": str(uuid.uuid4()), "type": kind, **body.model_dump(),
        "most_savage": most_savage, "reactions": [r.model_dump() for r in reactions],
        "created_at": datetime.now(timezone.utc).isoformat(),
    })


@api_router.get("/")
async def root():
    return {"message": "rabe gaiter"}


@api_router.post("/generate", response_model=GenerateOut)
async def generate(body: GenerateIn):
    try:
        most, reactions = await ask(build_prompt(body, body.characters), body.characters)
    except Exception as e:
        logger.exception("generate failed: %s", e)
        raise HTTPException(status_code=502, detail="rishtedaar abhi busy hain, dubara try kar")
    await log("generate", body, most, reactions)
    return GenerateOut(most_savage=most, reactions=reactions)


@api_router.post("/regenerate", response_model=Reaction)
async def regenerate(body: RegenerateIn):
    try:
        _, reactions = await ask(build_prompt(body, [body.character]) + "\nWrite a fresh, different take this time.",
                                 [body.character])
    except Exception as e:
        logger.exception("regenerate failed: %s", e)
        raise HTTPException(status_code=502, detail="rishtedaar abhi busy hain, dubara try kar")
    await log("regenerate", body, body.character, reactions)
    return reactions[0]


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
