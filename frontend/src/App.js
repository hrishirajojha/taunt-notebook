import { useEffect, useState } from "react";
import "@/App.css";
import { CHAR_COLOR, CHARACTERS, DEFAULT_SETTINGS, frameFor, generate, cleanReaction } from "@/lib/rabe";
import Home from "@/components/rg/Home";
import { ErrorScreen, Loading } from "@/components/rg/Loading";
import CharacterSlide from "@/components/rg/CharacterSlide";
import { Frame } from "@/components/rg/Signature";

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
  const [idx, setIdx] = useState(0);
  const [sent, setSent] = useState(null);

  const run = async () => {
    const payload = { ...settings, dream: settings.dream.trim(), characters: CHARACTERS.filter((c) => settings.characters.includes(c)) };
    setSent(payload);
    setScreen("loading");
    try {
      const d = await generate(payload);
      setResult({ ...d, reactions: d.reactions.map(cleanReaction) });
      setIdx(0);
      setScreen("story");
    } catch {
      setScreen("error");
    }
  };
  const home = () => setScreen("home");

  if (screen === "loading") return <Loading zz={zz} />;
  if (screen === "error") return <ErrorScreen zz={zz} onRetry={run} onHome={home} />;
  if (screen === "story" && result) {
    const r = result.reactions[idx];
    const bg = CHAR_COLOR[r.character];
    const f = frameFor(bg);
    const next = () => (idx + 1 < result.reactions.length ? setIdx(idx + 1) : home());
    const update = (nr) => setResult((res) => ({ ...res, reactions: res.reactions.map((x, i) => (i === idx ? nr : x)) }));
    return (
      <main className="story" style={{ background: bg }} data-testid="story-screen">
        <Frame zz={f.zz} med={f.med} size={zz} />
        <div className="story-card">
          <CharacterSlide key={`${idx}-${r.line}`} reaction={r} index={idx} total={result.reactions.length} settings={sent} zz={26} onNext={next} onUpdate={update} />
          <button type="button" className="close-x" onClick={home} aria-label="close, wapas ghar" data-testid="close-story">×</button>
        </div>
      </main>
    );
  }
  return <Home settings={settings} setSettings={setSettings} onSubmit={run} zz={zz} />;
}
