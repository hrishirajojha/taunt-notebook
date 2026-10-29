import re
p='/app/frontend/src/components/rg/HomeParts.jsx'
s=open(p).read()
def cut(start, end):
    global s
    a=s.index(start); b=s.index(end)
    s=s[:a]+s[b:]
cut('export const DreamInput', 'export const QuickPicks')
cut('export const FacePicker', 'export const FormAlert')
cut('const Chilli = ', 'export const PillGroup')
s=s.replace('import { C, CHARACTERS, LANGS, LEVELS, MAX_CHARS, PICKS, PICK_COLORS, REDUCED, SHORT, TILT, VIBES, slug } from "../../lib/rabe";','import { C, PICKS, PICK_COLORS, VIBES, slug } from "../../lib/rabe";')
s=s.replace('import { useEffect, useRef, useState } from "react";\n','')
s=s.replace('import { Face } from "./Faces";\n','')
s=s.replace('export { VIBES, LANGS };','export { VIBES };')
open(p,'w').write(s)
print([m for m in re.findall(r'\b(TILT|SHORT|Face|Sticker|useState|LANGS|CHARACTERS)\b', s)])

p='/app/frontend/src/lib/rabe.js'
s=open(p).read()
s=s.replace('export const PICKS = ["shayar", "youtuber", "startup founder", "singer", "filmmaker", "stand-up comedian", "influencer", "artist", "gamer"];','export const PICKS = ["shayar", "youtuber", "startup founder"];')
s=s.replace('export const DEFAULT_SETTINGS = { dream: "", characters: ["Papa", "Mummy", "Dost", "Chacha"], savage_level: 3, vibe: "desi drama", language: "hinglish" };','export const DEFAULT_SETTINGS = { dream: "", vibe: "desi drama" };\nexport const FIGHTERS = 3;')
open(p,'w').write(s)

p='/app/frontend/src/App.js'
s=open(p).read()
s=s.replace('import { CHARACTERS, DEFAULT_SETTINGS, cleanFight, createSession, errorCode, fetchFight } from "@/lib/rabe";','import { CHARACTERS, DEFAULT_SETTINGS, FIGHTERS, cleanFight, createSession, errorCode, fetchFight, shuffle } from "@/lib/rabe";')
s=s.replace('const submit = () => run({ ...settings, dream: settings.dream.trim(), characters: CHARACTERS.filter((c) => settings.characters.includes(c)) });','const submit = () => run({ dream: settings.dream.trim(), vibe: settings.vibe, characters: shuffle(CHARACTERS).slice(0, FIGHTERS) });')
open(p,'w').write(s)

p='/app/backend/server.py'
s=open(p).read()
s=s.replace('''class Settings(BaseModel):
    dream: str = Field(min_length=1, max_length=40)
    savage_level: int = Field(ge=1, le=5)
    vibe: Vibe
    language: Language''','''class Settings(BaseModel):
    dream: str = Field(min_length=1, max_length=40)
    savage_level: int = Field(default=3, ge=1, le=5)
    vibe: Vibe
    language: Language = "hinglish"''')
s=s.replace('''class GenerateIn(Settings):
    characters: List[str] = Field(min_length=1, max_length=4)''','''class GenerateIn(Settings):
    characters: List[str] = Field(default_factory=lambda: random.sample(CHARACTERS, 3), min_length=1, max_length=4)''')
# QC hardening
s=s.replace('''async def check_fight(f):
    body = json.dumps({"character": f.character, "rounds": [r.model_dump() for r in f.rounds]}, ensure_ascii=False)
    try:''','''async def check_fight(f):
    if f.character != "Insta Commenter" and any("bro thinks" in r.taunt.lower() for r in f.rounds):
        return False, "only the Insta Commenter says bro thinks"
    body = json.dumps({"character": f.character, "rounds": [r.model_dump() for r in f.rounds]}, ensure_ascii=False)
    t0 = time.monotonic()
    try:''')
s=s.replace('''        bad = [i for i, r in enumerate(out.get("rounds") or []) if not all(r.get(k, True) is not False for k in ("voice", "smart", "savage"))]
        return not bad, str(out.get("problem") or "")''','''        bad = [i for i, r in enumerate(out.get("rounds") or []) if not all(r.get(k) is True for k in ("voice", "smart", "savage"))]
        logger.info("qc %s %s %.2fs", "ok" if not bad else "bad", f.character, time.monotonic() - t0)
        return not bad, str(out.get("problem") or "")''')
s=s.replace('''logger.warning("fight fail %s attempt=%d code=%s %.2fs | %r", character, attempt + 1, code, time.monotonic() - t0, str(reply)[:200])''','''logger.warning("fight fail %s attempt=%d code=%s %.2fs | %r", character, attempt + 1, code, time.monotonic() - t0, str(reply) if code == "PARSE_FAIL" else str(reply)[:200])''')
open(p,'w').write(s)
print('ok')
