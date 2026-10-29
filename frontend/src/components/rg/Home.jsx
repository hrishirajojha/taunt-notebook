import { useRef, useState } from "react";
import { C, VIBES, VIBE_COLORS } from "../../lib/rabe";
import { Frame } from "./Signature";
import { DreamInput } from "./DreamInput";
import { FormAlert, HomeFooter, PillGroup, QuickPicks, Title } from "./HomeParts";

export default function Home({ settings, setSettings, onSubmit, zz }) {
  const [slap, setSlap] = useState(false);
  const [alert, setAlert] = useState(false);
  const [nudge, setNudge] = useState(0);
  const [nudgeOn, setNudgeOn] = useState(false);
  const [btnNudge, setBtnNudge] = useState(false);
  const inputRef = useRef(null);
  const set = (k, v) => setSettings((s) => ({ ...s, [k]: v }));

  const pick = (p) => {
    set("dream", p);
    setAlert(false);
    setSlap(false);
    requestAnimationFrame(() => setSlap(true));
    setTimeout(() => setSlap(false), 320);
  };
  const submit = (e) => {
    e.preventDefault();
    if (settings.dream.trim()) {
      onSubmit();
      return;
    }
    const el = inputRef.current;
    el?.focus({ preventScroll: true });
    el?.scrollIntoView({ block: "center", behavior: "smooth" });
    setBtnNudge(true);
    setTimeout(() => setBtnNudge(false), 1500);
    setTimeout(() => {
      setAlert(true);
      setNudge((n) => n + 1);
      setNudgeOn(true);
      setTimeout(() => setNudgeOn(false), 760);
    }, 320);
  };

  return (
    <main className="home" data-testid="home-screen">
      <Frame zz={C.magenta} size={zz} fixed />
      <form className="home-grid" onSubmit={submit} noValidate>
        <div className="home-left">
          <Title />
          <p className="tagline">bata kya banna hai. sabki tippadi hum pehle hi bata denge.</p>
        </div>
        <div className="home-right">
          <div className="dream-block">
            <DreamInput inputRef={inputRef} value={settings.dream} nudge={nudgeOn} onChange={(v) => { set("dream", v); setAlert(false); }} slap={slap} />
            {alert && <FormAlert key={`d${nudge}`} text="pehle sapna toh likho bhai 😤" testId="dream-note" />}
            <QuickPicks onPick={pick} />
          </div>
          <PillGroup label="kaisa vibe chahiye?" name="vibe" options={VIBES} colors={VIBE_COLORS} value={settings.vibe} onChange={(v) => set("vibe", v)} />
          <button type="submit" className={`pill pill-black pill-xl ${btnNudge ? "shake-x" : ""}`} data-testid="generate-button">{btnNudge ? "PEHLE SAPNA LIKHO ↑" : "TIPPADI LAAO →"}</button>
          <HomeFooter />
        </div>
      </form>
    </main>
  );
}
