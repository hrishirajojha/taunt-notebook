import { useState } from "react";
import { C, CHARACTERS, LANGS, VIBES } from "../../lib/rabe";
import { Frame } from "./Signature";
import { DreamInput, FacePicker, HomeFooter, KirKir, PillGroup, QuickPicks, Title } from "./HomeParts";

export default function Home({ settings, setSettings, onSubmit, zz }) {
  const [slap, setSlap] = useState(false);
  const [shake, setShake] = useState(null);
  const [note, setNote] = useState("");
  const [dreamNote, setDreamNote] = useState("");
  const [screenShake, setScreenShake] = useState(false);
  const set = (k, v) => setSettings((s) => ({ ...s, [k]: v }));

  const pick = (p) => {
    set("dream", p);
    setSlap(false);
    requestAnimationFrame(() => setSlap(true));
    setTimeout(() => setSlap(false), 320);
  };
  const toggle = (c) => {
    const has = settings.characters.includes(c);
    if (!has && settings.characters.length >= 6) {
      setShake(c);
      setNote("bas kar, 6 kaafi hai 😭");
      setTimeout(() => setShake(null), 450);
      return;
    }
    setNote("");
    set("characters", has ? settings.characters.filter((x) => x !== c) : CHARACTERS.filter((x) => x === c || settings.characters.includes(x)));
  };
  const level = (v) => {
    set("savage_level", v);
    if (v === 5) {
      setScreenShake(true);
      setTimeout(() => setScreenShake(false), 420);
    }
  };
  const none = settings.characters.length === 0;
  const submit = (e) => {
    e.preventDefault();
    if (none) return;
    if (!settings.dream.trim()) {
      setDreamNote("pehle sapna toh likh bhai ✍️");
      document.querySelector('[data-testid="dream-input"]')?.focus();
      return;
    }
    onSubmit();
  };

  return (
    <main className={`home ${screenShake ? "shake-screen" : ""}`} data-testid="home-screen">
      <Frame med={C.teal} fixed className="meds-back" />
      <Frame zz={C.magenta} size={zz} fixed />
      <form className="home-grid" onSubmit={submit} noValidate>
        <div className="home-left">
          <Title />
          <p className="tagline">bata kya banna hai. sabki tippadi hum pehle hi bata denge.</p>
          <DreamInput value={settings.dream} onChange={(v) => { set("dream", v); setDreamNote(""); }} slap={slap} />
          {dreamNote && <p className="dream-note" role="alert" data-testid="dream-note">{dreamNote}</p>}
          <QuickPicks onPick={(p) => { pick(p); setDreamNote(""); }} />
        </div>
        <div className="home-right">
          <FacePicker selected={settings.characters} onToggle={toggle} shake={shake} note={note} />
          <KirKir level={settings.savage_level} onChange={level} />
          <PillGroup label="vibe" name="vibe" options={VIBES} value={settings.vibe} onChange={(v) => set("vibe", v)} />
          <PillGroup label="bhasha" name="bhasha" options={LANGS} value={settings.language} onChange={(v) => set("language", v)} />
          <button type="submit" className="pill pill-black pill-xl" disabled={none} data-testid="generate-button">
            {none ? "kisi ko toh chuno bhai" : "TIPPADI LAAO →"}
          </button>
          <HomeFooter />
        </div>
      </form>
    </main>
  );
}
