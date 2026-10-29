import re
# fonts
p='/app/frontend/public/fonts/fonts.css'
s=open(p).read()
s=re.sub(r"@font-face \{ font-family: 'Schibsted Grotesk'[^\n]*\n", "", s)
s+="@font-face { font-family: 'Chango'; font-style: normal; font-weight: 400; font-display: swap; src: url('Chango-400.woff2') format('woff2'); }\n"
s+="@font-face { font-family: 'Grandstander'; font-style: normal; font-weight: 100 900; font-display: swap; src: url('Grandstander.woff2') format('woff2'); }\n"
open(p,'w').write(s)
p='/app/frontend/public/index.html'
s=open(p).read()
s=s.replace('''        <link rel="preload" href="%PUBLIC_URL%/fonts/YatraOne-deva.woff2" as="font" type="font/woff2" crossorigin />''','''        <link rel="preload" href="%PUBLIC_URL%/fonts/YatraOne-deva.woff2" as="font" type="font/woff2" crossorigin />
        <link rel="preload" href="%PUBLIC_URL%/fonts/Chango-400.woff2" as="font" type="font/woff2" crossorigin />
        <link rel="preload" href="%PUBLIC_URL%/fonts/Grandstander.woff2" as="font" type="font/woff2" crossorigin />''')
open(p,'w').write(s)

p='/app/frontend/src/App.css'
s=open(p).read()
s=s.replace('  --body: "Schibsted Grotesk", "Helvetica Neue", sans-serif;','  --body: "Grandstander", "Helvetica Neue", sans-serif;\n  --heading: "Chango", "Bowlby One", sans-serif;')
s=s.replace('.h-label { margin: 0; font-family: var(--body); font-weight: 800; font-size: 20px; }','.h-label { margin: 0; font-family: var(--heading); font-weight: 400; text-transform: uppercase; line-height: 1.1; font-size: clamp(17px, 5.2vw, 22px); }')
s+='''
/* fat retro home type */
.dream-word { font-family: var(--heading); text-transform: uppercase; line-height: 1.1; font-size: clamp(34px, 10vw, 44px); white-space: nowrap; }
.hint { display: inline-block; font-family: var(--body); text-transform: none; font-weight: 600; font-size: max(13px, 0.68em); opacity: 0.85; }
.tagline, .fp-name, .mz-hint, .mz-name, .home-footer { font-family: var(--body); font-weight: 700; }
.qp-pill, .pg-pill { font-family: var(--body); font-weight: 800; }
.qp-pill { box-shadow: 4px 4px 0 var(--ink); }
@media (hover: hover) { .qp-pill:hover { translate: 0 -3px; box-shadow: 6px 6px 0 var(--ink); } }
.qp-pill:active { box-shadow: 2px 2px 0 var(--ink); }
@media (min-width: 768px) { .dream-word { font-size: 56px; } .h-label { font-size: 26px; } }
@media (min-width: 1200px) { .dream-word { font-size: min(72px, calc((45vw - 110px) / 8.8)); } .h-label { font-size: min(30px, 2.1vw); } }
'''
open(p,'w').write(s)

# backend devanagari guard
p='/app/backend/server.py'
s=open(p).read()
s=s.replace('''def to_fight(data, character, lose, n):''','''DEVA = re.compile(r"[\\u0900-\\u097F]")
DEVA_WORD = re.compile(r"[\\u0900-\\u097F]+")
ROMAN_ONLY = "\\nROMAN SCRIPT ONLY. No Hindi script (Devanagari) characters at all. Write Hindi words in English letters."


class DevaError(ValueError):
    pass


def roman(text):
    def word(m):
        w = m.group(0)
        out = transliterate(w, sanscript.DEVANAGARI, sanscript.HK).lower()
        if len(out) > 2 and out.endswith("a") and "\\u0915" <= w[-1] <= "\\u0939":
            out = out[:-1]
        return out
    return DEVA_WORD.sub(word, text).replace("\\u0964", ".")


def romanize(f):
    f.rounds = [Round(taunt=roman(r.taunt), smart=roman(r.smart), savage=roman(r.savage)) for r in f.rounds]
    if f.counter:
        f.counter = roman(f.counter)
    return f


def has_deva(f):
    return any(DEVA.search(t) for r in f.rounds for t in (r.taunt, r.smart, r.savage)) or bool(f.counter and DEVA.search(f.counter))


def to_fight(data, character, lose, n):''')
s=s.replace('''            f = to_fight(parse_json(reply), character, lose, n)
            logger.info(''','''            f = to_fight(parse_json(reply), character, lose, n)
            if has_deva(f):
                if attempt == 0:
                    raise DevaError("devanagari")
                f = romanize(f)
            logger.info(''')
s=s.replace('''            reply = await asyncio.wait_for(chat.send_message(UserMessage(text=prompt + ("\\nReturn ONLY valid JSON." if attempt else ""))), CALL_TIMEOUT) or ""''','''            extra = (ROMAN_ONLY if code == "DEVANAGARI" else "\\nReturn ONLY valid JSON.") if attempt else ""
            reply = await asyncio.wait_for(chat.send_message(UserMessage(text=prompt + extra)), CALL_TIMEOUT) or ""''')
s=s.replace('''        except asyncio.TimeoutError:
            code = "LLM_TIMEOUT"''','''        except asyncio.TimeoutError:
            code = "LLM_TIMEOUT"
        except DevaError:
            code = "DEVANAGARI"''')
s=s.replace("from json_repair import repair_json\n","from json_repair import repair_json\nfrom indic_transliteration import sanscript\nfrom indic_transliteration.sanscript import transliterate\n",1)
open(p,'w').write(s)
print('ok', s.count('DevaError'))
