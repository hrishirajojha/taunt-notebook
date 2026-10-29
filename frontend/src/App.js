import { useEffect, useState } from "react";
import "@/App.css";
import { CHARACTERS, DEFAULT_SETTINGS, generate, cleanReaction } from "@/lib/rabe";
import Home from "@/components/rg/Home";
import { ErrorScreen, Loading } from "@/components/rg/Loading";
import Story from "@/components/rg/Story";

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
  const [result, setResult] = useState(null);
  const [genKey, setGenKey] = useState(0);
  const [sent, setSent] = useState(null);

  const run = async (payload) => {
    setSent(payload);
    setScreen("loading");
    window.scrollTo(0, 0);
    try {
      const d = await generate(payload);
      setResult({ ...d, reactions: d.reactions.map(cleanReaction) });
      setGenKey((k) => k + 1);
      setScreen("story");
    } catch {
      setScreen("error");
    }
  };
  const submit = () => run({ ...settings, dream: settings.dream.trim(), characters: CHARACTERS.filter((c) => settings.characters.includes(c)) });
  const home = () => setScreen("home");
  const update = (i, nr) => setResult((res) => ({ ...res, reactions: res.reactions.map((x, j) => (j === i ? nr : x)) }));

  if (screen === "loading") return <Loading zz={zz} />;
  if (screen === "error") return <ErrorScreen zz={zz} onRetry={() => run(sent)} onHome={home} />;
  if (screen === "story" && result) {
    return <Story key={genKey} result={result} settings={sent} zz={zz} wide={wide} onHome={home} onRegenAll={() => run(sent)} onUpdate={update} />;
  }
  return <Home settings={settings} setSettings={setSettings} onSubmit={submit} zz={zz} />;
}
