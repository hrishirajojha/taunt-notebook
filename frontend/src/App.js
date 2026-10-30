import { useEffect, useRef, useState } from "react";
import "@/App.css";
import { CHARACTERS, DEFAULT_SETTINGS, FIGHTERS, cleanFight, createSession, errorCode, fetchFight, shuffle } from "@/lib/rabe";
import Home from "@/components/rg/Home";
import { ErrorScreen } from "@/components/rg/Loading";
import Story from "@/components/rg/Story";
import { charSrc } from "@/components/rg/Faces";

const MAX_WAIT = 90000;

const useWide = () => {
  const q = "(min-width: 1200px)";
  const [wide, setWide] = useState(() => window.matchMedia(q).matches);
  useEffect(() => {
    const m = window.matchMedia(q);
    const f = () => setWide(m.matches);
    m.addEventListener("change", f);
    return () => m.removeEventListener("change", f);
  }, []);
  return wide;
};

export default function App() {
  const wide = useWide();
  const zz = wide ? 34 : 26;
  const [settings, setSettings] = useState(DEFAULT_SETTINGS);
  const [screen, setScreen] = useState("home");
  const [fights, setFights] = useState({});
  const [genKey, setGenKey] = useState(0);
  const [sent, setSent] = useState(null);
  const [code, setCode] = useState("");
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
    payload.characters.forEach((c) => ["taunt", "ko"].forEach((x) => { new Image().src = charSrc(c, x); }));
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

  const submit = () => run({ dream: settings.dream.trim(), characters: shuffle(CHARACTERS).slice(0, FIGHTERS) });
  const home = () => {
    token.current += 1;
    clearTimeout(failTimer.current);
    setScreen("home");
  };
  const update = (c, f) => setFights((p) => ({ ...p, [c]: { status: "ready", fight: f } }));

  if (screen === "error") return <ErrorScreen zz={zz} code={code} onRetry={() => run(sent)} onHome={home} />;
  if (screen === "story") {
    return <Story key={genKey} fights={fights} settings={sent} zz={zz} wide={wide} onHome={home} onRegenAll={() => run(sent)} onUpdate={update} />;
  }
  return <Home settings={settings} setSettings={setSettings} onSubmit={submit} zz={zz} />;
}
