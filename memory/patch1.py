p='App.js'
s=open(p).read()
s=s.replace('import { CHARACTERS, DEFAULT_SETTINGS, cleanFight, createSession, fetchFight } from "@/lib/rabe";','import { CHARACTERS, DEFAULT_SETTINGS, cleanFight, createSession, errorCode, fetchFight } from "@/lib/rabe";')
s=s.replace('import { ErrorScreen, Loading } from "@/components/rg/Loading";','import { ErrorScreen } from "@/components/rg/Loading";')
s=s.replace('''const MIN_LOADING = 2200;
const MAX_LOADING = 45000;''','''const MAX_WAIT = 45000;''')
a=s.index('  const [loadDone'); b=s.index('  const submit =')
s=s[:a]+'''  const [code, setCode] = useState("");
  const token = useRef(0);
  const failTimer = useRef(null);

  const fail = (c) => {
    token.current += 1;
    clearTimeout(failTimer.current);
    setCode(c);
    setScreen("error");
  };

  const run = async (payload) => {
    const me = ++token.current;
    const alive = () => token.current === me;
    const t0 = performance.now();
    setSent(payload);
    setFights(Object.fromEntries(payload.characters.map((c) => [c, { status: "pending" }])));
    setGenKey((k) => k + 1);
    setScreen("story");
    window.scrollTo(0, 0);
    clearTimeout(failTimer.current);
    failTimer.current = setTimeout(() => alive() && fail("TOO_SLOW"), MAX_WAIT);
    let sid;
    try {
      sid = (await createSession(payload)).session_id;
    } catch (e) {
      if (alive()) fail(errorCode(e));
      return;
    }
    payload.characters.forEach(async (c) => {
      let f = null;
      let err = "";
      for (let k = 0; k < 2 && !f && alive(); k += 1) {
        try {
          f = cleanFight(await fetchFight({ session_id: sid, character: c }));
        } catch (e) {
          err = errorCode(e);
          if (e?.response) break;
        }
      }
      if (!alive()) return;
      console.info(`[rabe] ${c} ${f ? "ready" : `failed ${err}`} in ${Math.round(performance.now() - t0)}ms`);
      setFights((p) => ({ ...p, [c]: f ? { status: "ready", fight: f } : { status: "failed", code: err } }));
    });
  };

  useEffect(() => {
    if (screen !== "story" || !sent) return;
    const all = sent.characters.map((c) => fights[c]).filter(Boolean);
    if (all.some((x) => x.status === "ready")) clearTimeout(failTimer.current);
    else if (all.length && all.every((x) => x.status === "failed")) fail(all[0].code || "ALL_FAILED");
  }, [fights, screen, sent]);

'''+s[b:]
s=s.replace('''  if (screen === "loading") return <Loading zz={zz} characters={sent.characters} done={loadDone} />;
  if (screen === "error") return <ErrorScreen zz={zz} onRetry={() => run(sent)} onHome={home} />;''','''  if (screen === "error") return <ErrorScreen zz={zz} code={code} onRetry={() => run(sent)} onHome={home} />;''')
open(p,'w').write(s)

p='components/rg/Loading.jsx'
s=open(p).read()
s=s.replace('export const ErrorScreen = ({ zz, onRetry, onHome }) => (','export const ErrorScreen = ({ zz, code, onRetry, onHome }) => (')
s=s.replace('''      <button type="button" className="link-sm" onClick={onHome} data-testid="error-home">ghar wapas</button>''','''      <button type="button" className="link-sm" onClick={onHome} data-testid="error-home">ghar wapas</button>
      {code && <p className="err-code" data-testid="error-code">code: {code}</p>}''')
s=s.replace('      <Frame zz={C.marigold} med={C.magenta} size={zz} />','      <Frame zz={C.marigold} size={zz} />')
s=s.replace('      <Frame zz={C.marigold} med={C.teal} size={zz} />','      <Frame zz={C.marigold} size={zz} />')
open(p,'w').write(s)

p='components/rg/Story.jsx'
s=open(p).read()
s=s.replace('import FightSlide, { WaitSlide } from "./FightSlide";','import FightSlide, { WaitSlide } from "./FightSlide";\nimport { Loading } from "./Loading";')
s=s.replace('''  else if (cur && !cur.fight) slide = <WaitSlide''','''  else if (cur && !cur.fight && idx === 1) slide = <Loading zz={zz} characters={list.map((x) => x.character)} />;
  else if (cur && !cur.fight) slide = <WaitSlide''')
s=s.replace('har insaan se 3 round ki ladai. jawab chun, bolti band kar 🥊','har insaan se ek chhoti si ladai. jawab chun, bolti band kar 🥊')
s=s.replace('const finished = fights.filter((f) => fightDone(pk(f)));','const finished = fights.filter((f) => fightDone(f, pk(f)));')
s=s.replace('value={`${savage}/${fights.length * 3}`}','value={`${savage}/${fights.reduce((n, f) => n + f.rounds.length, 0)}`}')
for m in ['med={C.teal} ','med={C.magenta} ','med={f.med} ']:
    s=s.replace(m,'')
open(p,'w').write(s)

p='components/rg/Home.jsx'
s=open(p).read()
s=s.replace('      <Frame med={C.teal} fixed className="meds-back" />\n','')
open(p,'w').write(s)

p='components/rg/Signature.jsx'
s=open(p).read()
a=s.index('export const Medallions'); b=s.index('export const Frame')
s=s[:a]+s[b:]
s=s.replace('export const Frame = ({ zz, med, size, fixed = false, className = "" }) => (','export const Frame = ({ zz, size, fixed = false, className = "" }) => (')
s=s.replace('    {med && <Medallions color={med} />}\n','')
open(p,'w').write(s)

p='lib/rabe.js'
s=open(p).read()
s=s.replace('''export const frameFor = (bg) => ({
  zz: bg === C.marigold ? C.magenta : C.marigold,
  med: bg === C.magenta || bg === C.pink ? C.teal : C.magenta,
});''','''export const frameFor = (bg) => ({ zz: bg === C.marigold ? C.magenta : C.marigold });''')
s=s.replace('// background colour -> zig-zag + medallion colours\n','')
open(p,'w').write(s)

import re
p='App.css'
s=open(p).read()
lines=[l for l in s.split('\n') if not re.search(r'\.med\b|\.med-|meds-back', l)]
s='\n'.join(lines)
open(p,'w').write(s)
print('ok')
