import json, re
p='/app/frontend/src/App.css'
s=open(p).read()
a=s.index('/* title timeline */'); b=s.index('/* intro centered */')
s=s[:a]+'''/* title timeline */
.title { cursor: pointer; }
.t-slot { position: relative; display: inline-flex; }
.t-tile.jiggle { animation: jiggle 0.125s ease-in-out 4; }
@keyframes jiggle { 0%, 100% { rotate: 0deg; } 50% { rotate: 8deg; } }
.t-tile.popup { animation: popup 0.3s var(--spring) forwards; }
@keyframes popup { to { translate: 0 -0.25em; scale: 1.08; } }
.t-tile.slam { animation: tslam 0.3s var(--spring); }
@keyframes tslam { 0% { scale: 1.35 0.7; } 45% { scale: 0.88 1.15; } 100% { scale: 1; } }
.t-tile.shoved { animation: shoved 0.6s cubic-bezier(0.4, 0, 0.7, 0.4) forwards; }
@keyframes shoved { to { translate: -6em 0.6em; rotate: -540deg; } }
.t-tile.settle { animation: settle 0.3s var(--spring); }
@keyframes settle { 0% { translate: 0 -0.12em; scale: 1.1 0.9; } 60% { translate: 0 0.03em; scale: 0.95 1.06; } 100% { translate: 0 0; scale: 1; } }
.title.done .t-tile { animation: idle 6s ease-in-out 1s infinite; }
@keyframes idle { 0%, 92%, 100% { rotate: 0deg; } 94% { rotate: -6deg; } 96% { rotate: 6deg; } 98% { rotate: -3deg; } }
.t-ga { position: absolute; left: 0; top: 0; z-index: 3; display: inline-flex; }
.t-ga.drop { animation: gadrop 0.5s cubic-bezier(0.5, 0, 0.75, 0) both; translate: 0 -0.62em; }
@keyframes gadrop { from { translate: 0 -2.6em; } }
.t-ga.in { animation: gain 0.25s ease-out forwards; translate: 0 -0.62em; }
@keyframes gain { to { translate: 0 0; } }
.t-speed { position: absolute; left: 30%; bottom: 100%; width: 0.4em; height: 0.55em; }
.t-burst { position: absolute; width: 0.42em; height: 0.42em; left: -0.18em; top: -0.18em; z-index: 4; animation: pop2 0.25s var(--spring) both; }
.t-burst.big { width: 0.6em; height: 0.6em; left: -0.3em; top: 0.1em; }
.t-say { position: absolute; right: 4px; top: 0; font-size: clamp(11px, 2.6vw, 18px); color: var(--ink); animation: pop2 0.2s var(--spring) both; }
.t-jaiter { top: 42%; }
.t-dhakka { right: auto; left: 0; top: 46%; color: var(--ink); }

'''+s[b:]
# test report fixes
s=s.replace('.err-code { margin: 0; font-family: var(--body); font-size: 12px; color: rgba(13, 13, 13, 0.55); }','.err-code { margin: 0; font-family: var(--body); font-weight: 700; font-size: 12px; color: var(--ink); opacity: 0.78; }')
s=s.replace('@media (hover: hover) { .qp-pill:hover { background: var(--ink); color: var(--bg); } }','@media (hover: hover) { .qp-pill:hover { translate: 0 -3px; box-shadow: 3px 3px 0 var(--ink); } }')
s=s.replace('.qp-pill:active { transform: scale(0.94); }','.qp-pill:active { transform: scale(0.94); }\n.qp-pill { transition: transform 0.15s var(--spring), translate 0.15s var(--spring), box-shadow 0.15s ease; }')
s=s.replace('.ko-face .bolti { position: absolute; left: 50%; bottom: -6%;','.ko-face .bolti { position: absolute; left: 50%; bottom: 2%;')
s=s.replace('.ko-face { position: relative; width: min(140px, 18cqh); margin: 1cqh 0 22px;','.ko-face { position: relative; width: min(124px, 15cqh); margin: 30px 0 18px;')
s=s.replace('.dmg-user { left: 18%; font-size: 14px;','.dmg-user { left: 30%; top: 12px; font-size: 16px; color: var(--lime);')
s+='''
.ko-mode .recap-wrap { -webkit-mask-image: linear-gradient(to bottom, transparent 0, #000 18px); mask-image: linear-gradient(to bottom, transparent 0, #000 18px); padding-top: 14px; }
@container (max-aspect-ratio: 1/1) { .ko-mode .ko { font-size: 16px; top: calc(100% + 4px); } }
.share-card .recap-wrap { -webkit-mask-image: none; mask-image: none; }
'''
open(p,'w').write(s)

p='/app/frontend/src/components/rg/Home.jsx'
s=open(p).read()
s=s.replace('''      document.getElementById("fp-title")?.scrollIntoView({ block: "center", behavior: "smooth" });''','''      setTimeout(() => document.querySelector('[data-testid="chars-note"]')?.scrollIntoView({ block: "center", behavior: "smooth" }), 60);''')
open(p,'w').write(s)

p='/app/frontend/src/components/rg/Title.jsx'
s=open(p).read()
s=s.replace('''  const ids = useRef([]);
  const skip = useCallback(() => {
    ids.current.forEach(clearTimeout);
    setPhase(FINAL);
  }, []);''','''  const ids = useRef([]);
  const skippedAt = useRef(0);
  const skip = useCallback(() => {
    ids.current.forEach(clearTimeout);
    skippedAt.current = Date.now();
    setPhase(FINAL);
  }, []);''')
s=s.replace('''  const replay = () => phase >= FINAL && !REDUCED && setRun((r) => r + 1);''','''  const replay = () => phase >= FINAL && !REDUCED && Date.now() - skippedAt.current > 600 && setRun((r) => r + 1);''')
open(p,'w').write(s)

# backend: split merged rounds
p='/app/backend/server.py'
s=open(p).read()
s=s.replace('''def parse_json(text):''','''def split_dupes(pairs):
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
        data["rounds"] = fixed
    return data


def parse_json(text):''')
s=s.replace('''    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:''','''    try:
        return flatten(json.loads(text[start:end + 1], object_pairs_hook=split_dupes))
    except json.JSONDecodeError:''')
s=s.replace('''        + f"Return ONLY valid JSON, exactly this shape: {shape(n, lose)}"''','''        + f"Return ONLY valid JSON, exactly this shape: {shape(n, lose)}\\n"
        + f"'rounds' must be an array of exactly {n} separate objects, one per round."''')
open(p,'w').write(s)
print('ok')
