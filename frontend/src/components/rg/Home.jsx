import { useLayoutEffect, useRef, useState } from "react";
import { C } from "../../lib/rabe";
import { Face } from "./Faces";
import { ZigZagBorder } from "./Signature";
import { FormAlert, HomeFooter, Title } from "./HomeParts";

const BUBBLES = [
  { tag: "MOM", face: "mom", bg: C.magenta, line: "Ye sab theek hai par isme future kya hai? 😅", pos: "b1" },
  { tag: "DAD", face: "dad", bg: C.blue, line: "Poet banega? Paisa kaise ayega? 🤔", pos: "b2" },
  { tag: "FRIEND", face: "friend", bg: C.teal, line: "Ae Majnu, phir se naya shauk? 😂", pos: "b3" },
  { tag: "UNCLE", face: "uncle", bg: C.tangerine, line: "Humare time pe log serious jobs karte the beta. 😎", pos: "b4" },
  { tag: "COLLEAGUE", face: "colleague", bg: C.purple, line: "Isme growth hai kya? 😂", pos: "b5" },
];

const STEPS = [
  { n: 1, bg: C.magenta, title: "Tell us your dream", text: "Singer, filmmaker, entrepreneur, writer, anything!", icon: "M4 20l4-1 11-11-3-3L5 16l-1 4z M14 6l3 3" },
  { n: 2, bg: C.teal, title: "Get reactions", text: "From friends, family, relatives and more.", icon: "M9 11a3.5 3.5 0 100-7 3.5 3.5 0 000 7z M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6 M16 4.5a3.5 3.5 0 010 6.5 M18 14.5c2.2.6 3.5 2.6 3.5 5.5" },
  { n: 3, bg: C.tangerine, title: "Get the reply to ragebait them", text: "Emergent sets the record straight and gives you witty comebacks.", icon: "M12 3c5 0 9 3.4 9 7.6s-4 7.6-9 7.6c-1 0-2-.1-2.9-.4L4 20l1.3-4C4 14.6 3 12.7 3 10.6 3 6.4 7 3 12 3z M8 10.6h.01 M12 10.6h.01 M16 10.6h.01" },
  { n: 4, bg: C.purple, title: "Share & have fun", text: "Save and share with your friends.", icon: "M12 15V3 M7 8l5-5 5 5 M5 12v8h14v-8" },
];

const Bubble = ({ tag, face, bg, line, pos, i }) => (
  <div className={`rx-bubble ${pos}`} style={{ "--d": `${5.4 + i * 0.3}s`, "--f": `${3 + (i % 3) * 0.6}s` }} data-testid={`rx-bubble-${i}`}>
    <span className="rx-tag" style={{ background: bg }}>{tag}</span>
    <img className="rx-face" src={`/chars/faces/${face}.webp`} alt="" draggable={false} />
    <p>{line}</p>
  </div>
);

const ReactionCloud = () => (
  <div className="rx-cloud" aria-label="what everyone will say, example" data-testid="reaction-cloud">
    <Face name="Mummy" className="rx-hero" halo={false} shake decorative />
    {BUBBLES.map((b, i) => <Bubble key={b.tag} {...b} i={i} />)}
  </div>
);

const HowItWorks = () => (
  <section className="hiw" data-testid="how-it-works">
    <h2 className="hiw-label"><span>HOW IT WORKS</span></h2>
    <ol className="hiw-steps">
      {STEPS.map((s) => (
        <li key={s.n} className="hiw-step" data-testid={`hiw-step-${s.n}`}>
          <div className="hiw-top">
            <span className="hiw-num" style={{ background: s.bg }}>{s.n}</span>
            <svg viewBox="0 0 24 24" className="hiw-icon" aria-hidden="true"><path d={s.icon} fill="none" stroke="#0D0D0D" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" /></svg>
          </div>
          <h3>{s.title}</h3>
          <p>{s.text}</p>
        </li>
      ))}
    </ol>
  </section>
);

const DreamPill = ({ value, onChange, inputRef, nudge }) => {
  useLayoutEffect(() => {
    const el = inputRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${el.scrollHeight}px`;
  }, [value, inputRef]);
  return (
    <div className={`dream-pill ${nudge ? "nudge" : ""}`} data-testid="dream-field">
      <textarea
        ref={inputRef}
        rows={1}
        className="dream-input"
        data-testid="dream-input"
        aria-label="your dream"
        placeholder="e.g. I want to become a poet"
        value={value}
        maxLength={40}
        spellCheck={false}
        enterKeyHint="go"
        onChange={(e) => onChange(e.target.value.replace(/\n/g, " "))}
        onFocus={(e) => {
          if (window.innerWidth >= 768) return;
          const el = e.currentTarget;
          const vv = window.visualViewport;
          let done = false;
          const place = () => {
            vv?.removeEventListener("resize", place);
            if (done) return;
            done = true;
            setTimeout(() => {
              const h = vv?.height || window.innerHeight;
              window.scrollBy({ top: el.getBoundingClientRect().top - h / 3, behavior: "smooth" });
            }, 120);
          };
          vv?.addEventListener("resize", place);
          setTimeout(place, 700);
        }}
        onKeyDown={(e) => {
          if (e.key === "Enter") {
            e.preventDefault();
            e.currentTarget.form?.requestSubmit();
          }
        }}
      />
      <button type="submit" className="dream-go" aria-label="see reactions" data-testid="generate-button">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13 M13 6l6 6-6 6" fill="none" stroke="currentColor" strokeWidth="2.8" strokeLinecap="round" strokeLinejoin="round" /></svg>
      </button>
    </div>
  );
};

export default function Home({ settings, setSettings, onSubmit, zz }) {
  const [alert, setAlert] = useState(false);
  const [nudge, setNudge] = useState(0);
  const [nudgeOn, setNudgeOn] = useState(false);
  const inputRef = useRef(null);

  const submit = (e) => {
    e.preventDefault();
    if (settings.dream.trim()) {
      onSubmit();
      return;
    }
    const el = inputRef.current;
    el?.focus({ preventScroll: true });
    el?.scrollIntoView({ block: "center", behavior: "smooth" });
    setAlert(true);
    setNudge((n) => n + 1);
    setNudgeOn(true);
    setTimeout(() => setNudgeOn(false), 760);
  };

  return (
    <main className="home home2" data-testid="home-screen">
      <ZigZagBorder color={C.magenta} size={zz} only="top" className="home-zz" />
      <form className="home2-grid" onSubmit={submit} noValidate>
        <div className="home2-left">
          <div className="title-zone">
            <Title />
          </div>
          <p className="headline" data-testid="tagline">
            Bata kya banna hai.<br />Sabki tippani hum pehle hi<br />bata denge.
            <svg className="scribble" viewBox="0 0 120 22" aria-hidden="true"><path d="M4 8c30-6 70-6 110-2 M14 17c25-4 55-4 86-1" fill="none" stroke={C.magenta} strokeWidth="5" strokeLinecap="round" /></svg>
          </p>
          <DreamPill inputRef={inputRef} value={settings.dream} nudge={nudgeOn} onChange={(v) => { setSettings((s) => ({ ...s, dream: v })); setAlert(false); }} />
          {alert && <FormAlert key={`d${nudge}`} text="pehle sapna toh likho bhai 😤" testId="dream-note" />}
          <p className="hand-hint" data-testid="hand-hint">
            <svg viewBox="0 0 40 30" aria-hidden="true"><path d="M30 3c-14 0-24 6-22 14 2 7 12 6 11-1-1-5-9-4-11 3l-2 8 M2 22l4 6 6-3" fill="none" stroke="#0D0D0D" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" /></svg>
            Type your dream and see what everyone will say!
          </p>
        </div>
        <div className="home2-right"><ReactionCloud /></div>
      </form>
      <HowItWorks />
      <HomeFooter />
      <ZigZagBorder color={C.magenta} size={zz} only="bottom" className="home-zz" />
    </main>
  );
}
