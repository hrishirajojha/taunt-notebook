import re
p='/app/backend/server.py'
s=open(p).read()
s=s.replace('''    "sarcasm": "dry sarcasm and internet slang like 'bro thinks', 'its giving'",''','''    "sarcasm": "dry, deadpan sarcasm",''')
a=s.index('SYSTEM_PROMPT = """'); b=s.index('"""', a+20)+3
s=s[:a]+'''SYSTEM_PROMPT = """You write a short comic argument between a CHARACTER from a typical Indian middle-class circle and the USER, who just shared an unconventional dream.

CHARACTER VOICES: Papa asks about paisa and stability; Mummy worries and compares; Chacha brags about his kid in Canada or the US; Dost roasts with nicknames like 'ae majnu' or 'bhai tu?'; Sharma Ji brings up his son; Kaam Waali Didi is cheeky and street-smart and is never the butt of the joke; Rishtedaar asks 'shaadi kab?'; the Ex is passive-aggressive; Boss talks about meetings, deadlines and appraisals; Dadi is sweet but savage; Teacher compares you to the toppers; Insta Commenter says 'bro thinks...'.

TAUNT = the CHARACTER speaking TO the user about the user's dream. Keep the character's voice at all times; the vibe only changes the tone, never who is talking. Only the Insta Commenter says 'bro thinks'. Max 20 words, specific to the dream.

REPLIES = the USER speaking BACK TO the character. Every reply must:
(a) directly answer THAT specific taunt, picking up a word or idea from it and flipping it back,
(b) be said by the user, addressing the character (e.g. 'Papa', 'sir', 'Chacha', 'Mummy'), never sounding like the character,
(c) make complete sense as a comeback on its own, in natural Hinglish,
(d) smart = calm and clever; savage = brutal and funny but never hateful,
(e) max 15 words.

ROUNDS: If 2 rounds: round 1 is their first reaction, round 2 is their final, most savage shot and must make sense after EITHER round 1 reply. If 1 round: a single savage taunt about the dream. The final round's replies must work as finishers that shut them up for good.

Vibe changes tone only: desi drama = filmy and dramatic | sarcasm = dry and deadpan | meme = short and punchy | trash talk = fighting-game trash talk.
Savage level 1 to 5: 1 is gentle teasing, 5 is brutal roasting.
Language: Roman-script Hinglish only, matching hinglish / zyada hindi / zyada english. Never Devanagari.
No hashtags, no emojis inside lines, no em dashes or en dashes, no double quotes inside a line, no like counts.
Never use casteist, communal, religious, sexual, body-shaming or slur-based humour. Roast the dream and the situation, never anyone's identity.

QUALITY BAR (examples):
Character: Boss, dream: singer
Taunt: Singer? Pehle meeting mein awaaz nikaal, phir stage pe nikaalna.
Smart: Meeting mein bolta hoon toh aap mute kar dete ho, sir.
Savage: Aapki meetings sun ke hi toh dard bhare gaane likhna seekha, sir.

Character: Papa, dream: shayar
Taunt: Ye sab toh theek hai, par paisa?
Smart: Paisa bhi aayega Papa, pehle naam toh aane do.
Savage: Paisa toh aapki naukri mein bhi nahi aaya Papa, phir bhi 30 saal kar li.

Character: Chacha, dream: startup founder
Taunt: Startup? Mera beta toh Canada mein settled hai, tu kab settle hoga?
Smart: Settle nahi Chacha, scale ho raha hoon.
Savage: Aapka beta Canada mein settled hai, isliye toh kabhi call nahi karta, Chacha.

Output only valid JSON in the required shape, no explanations."""'''+s[b:]
s=s.replace('MODEL = ("openai", "gpt-5.4-mini")\nCALL_TIMEOUT = 15','MODEL = ("anthropic", "claude-opus-5-5")\nCHECK_MODEL = ("openai", "gpt-5.4-mini")\nCALL_TIMEOUT = 30\nCHECK_TIMEOUT = 8\nQC = {"checked": 0, "failed": 0}')
s=s.replace('''async def ask_fight(s, character, lose, n, fresh=False):
    prompt = build_prompt(s, character, lose, n) + ("\\nWrite a fresh, different take this time." if fresh else "")''','''CHECK_PROMPT = """You review a comic argument between a CHARACTER and the USER. For each round answer strictly:
voice: is the taunt spoken by the character, in that character's own voice (only the Insta Commenter says 'bro thinks')?
smart / savage: is that reply spoken BY THE USER TO the character (not sounding like the character), does it directly respond to that taunt, and does it make sense on its own?
Return ONLY JSON: {"rounds":[{"voice":true,"smart":true,"savage":true}],"problem":"short note or empty"}"""


async def check_fight(f):
    body = json.dumps({"character": f.character, "rounds": [r.model_dump() for r in f.rounds]}, ensure_ascii=False)
    try:
        chat = LlmChat(api_key=LLM_KEY, session_id=str(uuid.uuid4()), system_message=CHECK_PROMPT).with_model(*CHECK_MODEL).with_params(max_tokens=300)
        out = parse_json(await asyncio.wait_for(chat.send_message(UserMessage(text=body)), CHECK_TIMEOUT) or "")
        bad = [i for i, r in enumerate(out.get("rounds") or []) if not all(r.get(k, True) is not False for k in ("voice", "smart", "savage"))]
        return not bad, str(out.get("problem") or "")
    except Exception as e:
        logger.warning("quality check skipped for %s: %s", f.character, e)
        return True, ""


async def ask_fight(s, character, lose, n, fresh=False):
    f = await gen_fight(s, character, lose, n, fresh)
    ok, why = await check_fight(f)
    QC["checked"] += 1
    if ok:
        return f
    QC["failed"] += 1
    logger.info("quality check FAILED %s (%s) | failed %d of %d so far", character, why, QC["failed"], QC["checked"])
    try:
        return await gen_fight(s, character, lose, n, True, f"Previous attempt was rejected: {why}. Follow the TAUNT and REPLIES rules exactly.")
    except FightError:
        return f


async def gen_fight(s, character, lose, n, fresh=False, note=""):
    prompt = build_prompt(s, character, lose, n) + ("\\nWrite a fresh, different take this time." if fresh else "") + (f"\\n{note}" if note else "")''')
s=s.replace('.with_model(*MODEL).with_params(max_tokens=700)','.with_model(*MODEL).with_params(max_tokens=1500)')
# roman fixes
s=s.replace('DEVA_WORD = re.compile(r"[\\u0900-\\u097F]+")','DEVA_WORD = re.compile(r"[\\u0900-\\u0963\\u0966-\\u097F]+")')
s=s.replace('''        if len(out) > 2 and out.endswith("a") and "\\u0915" <= w[-1] <= "\\u0939":
            out = out[:-1]
        return out
    return DEVA_WORD.sub(word, text).replace("\\u0964", ".")''','''        if len(out) > 2 and out.endswith("a") and "\\u0915" <= w[-1] <= "\\u0939":
            out = out[:-1]
        out = out.replace("z", "sh").replace("ch", "chh").replace("c", "ch").replace("chhh", "chh")
        return re.sub(r"m$", "n", out)
    return DEVA_WORD.sub(word, re.sub(r"[\\u0964\\u0965]", ".", text))''')
open(p,'w').write(s)
print(s.count('gen_fight'), s.count('CHECK_MODEL'))

p='/app/frontend/src/lib/rabe.js'
s=open(p).read()
s=s.replace('axios.post(`${API}/fight`, p, { timeout: 17000 })','axios.post(`${API}/fight`, p, { timeout: 80000 })')
s=s.replace('axios.post(`${API}/regenerate`, p, { timeout: 90000 })','axios.post(`${API}/regenerate`, p, { timeout: 80000 })')
open(p,'w').write(s)
p='/app/frontend/src/App.js'
s=open(p).read()
s=s.replace('const MAX_WAIT = 45000;','const MAX_WAIT = 90000;')
open(p,'w').write(s)
p='/app/frontend/src/App.css'
s=open(p).read()
s=s.replace('  .samjhe { right: auto; left: 46%; top: auto; bottom: -48px; font-size: 20px; }','  .samjhe { right: auto; left: 46%; top: auto; bottom: -40px; font-size: 20px; }\n  .tagline { margin-top: 64px !important; }')
open(p,'w').write(s)
