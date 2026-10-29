import { useEffect, useRef, useState } from "react";
import "@/App.css";
import { CHARACTERS, DEFAULT_SETTINGS, cleanFight, createSession, fetchFight } from "@/lib/rabe";
import Home from "@/components/rg/Home";
import { ErrorScreen, Loading } from "@/components/rg/Loading";
import Story from "@/components/rg/Story";

const MIN_LOADING = 2200;
const MAX_LOADING = 45000;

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
  const [loadDone, setLoadDone] = useState(false);
  const token = useRef(0);
  const t0 = useRef(0);
  const failTimer = useRef(null);

  const fail = () => {
    token.current += 1;
    clearTimeout(failTimer.current);
    setScreen("error");
  };

  const run = async (payload) => {
    const me = ++token.current;
    const alive = () => token.current === me;
    setSent(payload);
    setFights(Object.fromEntries(payload.characters.map((c) => [c, { status: "pending" }])));
    setLoadDone(false);
    setScreen("loading");
    window.scrollTo(0, 0);
    t0.current = Date.now();
    clearTimeout(failTimer.current);
    failTimer.current = setTimeout(() => alive() && fail(), MAX_LOADING);
    let sid;
    try {
      sid = (await createSession(payload)).session_id;
    } catch {
      if (alive()) fail();
      return;
    }
    payload.characters.forEach(async (c) => {
      let f = null;
      for (let k = 0; k < 2 && !f && alive(); k += 1) {
        try {
          f = cleanFight(await fetchFight({ session_id: sid, character: c }));
        } catch {
          f = null;
        }
      }
      if (alive()) setFights((p) => ({ ...p, [c]: f ? { status: "ready", fight: f } : { status: "failed" } }));
    });
  };

  useEffect(() => {
    if (screen !== "loading" || loadDone || !sent) return undefined;
    const active = sent.characters.filter((c) => fights[c]?.status !== "failed");
    if (active.length === 0) {
      fail();
      return undefined;
    }
    if (fights[active[0]]?.status !== "ready") return undefined;
    const me = token.current;
    const t = setTimeout(() => {
      clearTimeout(failTimer.current);
      setLoadDone(true);
      setTimeout(() => {
        if (token.current !== me) return;
        setGenKey((k) => k + 1);
        setScreen("story");
      }, 380);
    }, Math.max(0, MIN_LOADING - (Date.now() - t0.current)));
    return () => clearTimeout(t);
  }, [fights, screen, sent, loadDone]);

  const submit = () => run({ ...settings, dream: settings.dream.trim(), characters: CHARACTERS.filter((c) => settings.characters.includes(c)) });
  const home = () => {
    token.current += 1;
    clearTimeout(failTimer.current);
    setScreen("home");
  };
  const update = (c, f) => setFights((p) => ({ ...p, [c]: { status: "ready", fight: f } }));

  if (screen === "loading") return <Loading zz={zz} characters={sent.characters} done={loadDone} />;
  if (screen === "error") return <ErrorScreen zz={zz} onRetry={() => run(sent)} onHome={home} />;
  if (screen === "story") {
    return <Story key={genKey} fights={fights} settings={sent} zz={zz} wide={wide} onHome={home} onRegenAll={() => run(sent)} onUpdate={update} />;
  }
  return <Home settings={settings} setSettings={setSettings} onSubmit={submit} zz={zz} />;
}
