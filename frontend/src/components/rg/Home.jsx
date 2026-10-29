import { useRef, useState } from "react";
import { C, CHARACTERS, LANGS, LANG_COLORS, MAX_CHARS, VIBES, VIBE_COLORS } from "../../lib/rabe";
import { Frame } from "./Signature";
import { DreamInput, FacePicker, FormAlert, HomeFooter, Mirchi, PillGroup, QuickPicks, Title } from "./HomeParts";

export default function Home({ settings, setSettings, onSubmit, zz }) {
  const [slap, setSlap] = useState(false);
  const [shake, setShake] = useState(null);
  const [note, setNote] = useState("");
  const [alert, setAlert] = useState(null);
  const [nudge, setNudge] = useState(0);
  const [nudgeOn, setNudgeOn] = useState(false);
  const [screenShake, setScreenShake] = useState(false);
  const [btnNudge, setBtnNudge] = useState(false);
  const inputRef = useRef(null);
  const set = (k, v) => setSettings((s) => ({ ...s, [k]: v }));

  const pick = (p) => {
    set("dream", p);
    setAlert((a) => (a === "dream" ? null : a));
    setSlap(false);
    requestAnimationFrame(() => setSlap(true));
    setTimeout(() => setSlap(false), 320);
  };
  const toggle = (c) => {
    const has = settings.characters.includes(c);
    if (!has && settings.characters.length >= MAX_CHARS) {
      setShake(c);
      setNote(`bas kar, ${MAX_CHARS} kaafi hai 😭`);
      setTimeout(() => setShake(null), 450);
      return;
    }
    setNote("");
    if (!has) setAlert((a) => (a === "chars" ? null : a));
    set("characters", has ? settings.characters.filter((x) => x !== c) : CHARACTERS.filter((x) => x === c || settings.characters.includes(x)));
  };
  const level = (v) => {
    set("savage_level", v);
    if (v === 5) {
      setScreenShake(true);
      setTimeout(() => setScreenShake(false), 420);
    }
  };
  const submit = (e) => {
    e.preventDefault();
    if (!settings.dream.trim()) {
      const el = inputRef.current;
      el?.focus({ preventScroll: true });
      el?.scrollIntoView({ block: "center", behavior: "smooth" });
      setBtnNudge(true);
      setTimeout(() => setBtnNudge(false), 1500);
      setTimeout(() => {
        setAlert("dream");
        setNudge((n) => n + 1);
        setNudgeOn(true);
        setTimeout(() => setNudgeOn(false), 760);
      }, 320);
      return;
    }
    if (settings.characters.length === 0) {
      setAlert("chars");
      setTimeout(() => document.querySelector('[data-testid="chars-note"]')?.scrollIntoView({ block: "center", behavior: "smooth" }), 60);
      return;
    }
    onSubmit();
  };

  return (
    <main className={`home ${screenShake ? "shake-screen" : ""}`} data-testid="home-screen">
      <Frame zz={C.magenta} size={zz} fixed />
      <form className="home-grid" onSubmit={submit} noValidate>
        <div className="home-left">
          <Title />
          <p className="tagline">bata kya banna hai. sabki tippadi hum pehle hi bata denge.</p>
          <DreamInput inputRef={inputRef} value={settings.dream} nudge={nudgeOn} onChange={(v) => { set("dream", v); setAlert((a) => (a === "dream" ? null : a)); }} slap={slap} />
          {alert === "dream" && <FormAlert key={`d${nudge}`} text="pehle sapna toh likho bhai 😤" testId="dream-note" />}
          <QuickPicks onPick={pick} />
        </div>
        <div className="home-right">
          <FacePicker selected={settings.characters} onToggle={toggle} shake={shake} note={note} />
          {alert === "chars" && <FormAlert text="kisi ko toh chuno bhai" testId="chars-note" />}
          <Mirchi level={settings.savage_level} onChange={level} />
          <PillGroup label="kaisa vibe chahiye?" name="vibe" options={VIBES} colors={VIBE_COLORS} value={settings.vibe} onChange={(v) => set("vibe", v)} />
          <PillGroup label="kis bhasha mein?" name="bhasha" options={LANGS} colors={LANG_COLORS} value={settings.language} onChange={(v) => set("language", v)} />
          <button type="submit" className={`pill pill-black pill-xl ${btnNudge ? "shake-x" : ""}`} data-testid="generate-button">{btnNudge ? "PEHLE SAPNA LIKHO ↑" : "TIPPADI LAAO →"}</button>
          <HomeFooter />
        </div>
      </form>
    </main>
  );
}
