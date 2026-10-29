from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, field_validator
from typing import List, Literal
from datetime import datetime, timezone
from pathlib import Path
import os
import json
import re
import uuid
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
SAVAGE = {1: "pyaar se (gentle, loving)", 2: "halka sa (light teasing)", 3: "seedha seedha (normal roast)",
          4: "tez mirchi (sharp, spicy)", 5: "lanka laga do (maximum savage, still not mean-spirited)"}
LANG_HINT = {
    "hinglish": "natural Hinglish, an even mix of Hindi and English words",
    "zyada hindi": "mostly Hindi words (Roman script), very few English words",
    "zyada english": "mostly English with a light Hindi flavour",
}
Language = Literal["hinglish", "zyada hindi", "zyada english"]
Vibe = Literal["desi drama", "dry sarcasm", "filmy", "passive aggressive"]

SYSTEM_PROMPT = """You write short, hilarious, painfully relatable reactions that people in a typical Indian middle-class social circle say when someone shares an unconventional dream. Each character has a distinct voice: Papa always asks about paisa and stability; Mummy worries and compares; Chacha brags about his own kid going to Canada/US; the Dost roasts with nicknames like 'ae majnu' or 'bhai tu?'; Sharma Ji brings up his son; the Kaam Waali Didi is cheeky and street-smart, never the butt of the joke; Rishtedaar asks 'shaadi kab?'; the Ex is passive-aggressive; the Insta Commenter says 'bro thinks he's...'. Boss talks deadlines and appraisals; Dadi mixes blessings with old-school worry; Teacher brings up marks and attendance.
For each character, write one reaction (max 20 words) specific to this dream, not generic: mention concrete things from that exact field. Then write a comeback (max 15 words) that cuts their sentence short and completes it in the user's favour: witty, confident, not mean. The comeback starts with "..." and continues from roughly the middle of their sentence, as if the user interrupted them and finished it.
Write in Roman-script Hinglish matching the requested language mix, savage level and vibe. No hashtags, no emojis. Never use em dashes or en dashes; use a comma or a full stop instead. Never use casteist, communal, religious, sexual, body-shaming or slur-based humour; roast the dream and the situation, never anyone's identity. Return only JSON.

Example reactions for Dream: "shayar"
Dost: "Ae majnu, kaun kaat ke gayi re tera ab?"
Papa: "Ye sab toh theek hai, par paisa?"
Chacha: "Arey mera beta toh Canada jaa raha hai higher studies ke liye, hahaha."
Kaam Waali Didi: "Mere liye likh raha hai na tu?"
"""


class GenerateIn(BaseModel):
    dream: str = Field(min_length=1, max_length=120)
    characters: List[str] = Field(min_length=1, max_length=6)
    savage_level: int = Field(ge=1, le=5)
    language: Language
    vibe: Vibe

    @field_validator("dream")
    @classmethod
    def strip_dream(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("dream empty")
        return v

    @field_validator("characters")
    @classmethod
    def known_chars(cls, v):
        if any(c not in CHARACTERS for c in v) or len(set(v)) != len(v):
            raise ValueError("unknown character")
        return v


class RegenerateIn(BaseModel):
    dream: str = Field(min_length=1, max_length=120)
    character: Literal[tuple(CHARACTERS)]
    savage_level: int = Field(ge=1, le=5)
    language: Language
    vibe: Vibe


class Reaction(BaseModel):
    character: str
    line: str
    comeback: str


class GenerateOut(BaseModel):
    reactions: List[Reaction]


class RegenerateOut(BaseModel):
    line: str
    comeback: str


def build_prompt(dream, characters, savage, language, vibe):
    return (
        f'Dream: "{dream}"\n'
        f"Characters (keep this exact order and spelling): {', '.join(characters)}\n"
        f"Savage level: {savage}/5, {SAVAGE[savage]}\n"
        f"Language mix: {LANG_HINT[language]}\n"
        f"Vibe: {vibe}\n"
        'Return JSON only, exactly: {"reactions":[{"character":"...","line":"...","comeback":"..."}]}'
    )


def parse_json(text):
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no json")
    return json.loads(text[start:end + 1])


async def ask_llm(prompt):
    chat = LlmChat(api_key=LLM_KEY, session_id=str(uuid.uuid4()), system_message=SYSTEM_PROMPT) \
        .with_model("anthropic", "claude-opus-5-5")
    reply = await chat.send_message(UserMessage(text=prompt))
    return parse_json(reply)


def no_dash(s):
    return re.sub(r"\s*[\u2014\u2013]\s*", ", ", s).lstrip(", ").strip()


def pick_reactions(data, characters):
    by_name = {str(r.get("character", "")).strip().lower(): r for r in data.get("reactions", [])}
    out = []
    for c in characters:
        r = by_name.get(c.lower())
        if not r or not r.get("line") or not r.get("comeback"):
            raise ValueError(f"missing {c}")
        out.append(Reaction(character=c, line=no_dash(str(r["line"])), comeback=no_dash(str(r["comeback"]))))
    return out


@api_router.get("/")
async def root():
    return {"message": "rabe gaiter"}


@api_router.post("/generate", response_model=GenerateOut)
async def generate(body: GenerateIn):
    try:
        data = await ask_llm(build_prompt(body.dream, body.characters, body.savage_level, body.language, body.vibe))
        reactions = pick_reactions(data, body.characters)
    except Exception as e:
        logger.exception("generate failed: %s", e)
        raise HTTPException(status_code=502, detail="rishtedaar abhi busy hain, dubara try kar")
    await db.generations.insert_one({
        "id": str(uuid.uuid4()),
        "type": "generate",
        **body.model_dump(),
        "reactions": [r.model_dump() for r in reactions],
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    return GenerateOut(reactions=reactions)


@api_router.post("/regenerate", response_model=RegenerateOut)
async def regenerate(body: RegenerateIn):
    try:
        data = await ask_llm(build_prompt(body.dream, [body.character], body.savage_level, body.language, body.vibe)
                             + "\nWrite a fresh, different take this time.")
        r = pick_reactions(data, [body.character])[0]
    except Exception as e:
        logger.exception("regenerate failed: %s", e)
        raise HTTPException(status_code=502, detail="rishtedaar abhi busy hain, dubara try kar")
    await db.generations.insert_one({
        "id": str(uuid.uuid4()),
        "type": "regenerate",
        **body.model_dump(),
        "reactions": [r.model_dump()],
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    return RegenerateOut(line=r.line, comeback=r.comeback)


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
