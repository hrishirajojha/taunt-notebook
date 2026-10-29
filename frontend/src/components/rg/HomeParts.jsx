import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { C, CHARACTERS, LANGS, LEVELS, MAX_CHARS, PICKS, PICK_COLORS, REDUCED, SHORT, TILT, VIBES, slug } from "../../lib/rabe";
import { Face } from "./Faces";
import { Sticker } from "./Signature";

const Tile = ({ tref, bg, rot, latin, deva, swapped }) => (
  <span ref={tref} className={`t-tile ${swapped ? "flip" : ""}`} style={{ background: bg, "--rot": `${rot}deg` }}>
    {swapped ? <span className="deva" lang="hi">{deva}</span> : latin}
  </span>
);

export const Title = () => {
  const g = useRef(null);
  const b = useRef(null);
  const anims = useRef([]);
  const [swapped, setSwapped] = useState(REDUCED);
  useEffect(() => {
    if (REDUCED) return undefined;
    let alive = true;
    const t = setTimeout(async () => {
      await Promise.all([document.fonts.ready, document.fonts.load('1em "Yatra One"', "\u092C\u091C")]).catch(() => {});
      if (!alive || !g.current || !b.current) return;
      const gr = g.current.getBoundingClientRect();
      const br = b.current.getBoundingClientRect();
      const dx = br.left - gr.left;
      const dy = br.top - gr.top;
      const lift = gr.height * 0.6;
      const opts = { duration: 560, easing: "cubic-bezier(.3,1.3,.5,1)", fill: "forwards" };
      anims.current = [
        g.current.animate([{ transform: "rotate(-4deg)" }, { transform: `translate(${dx / 2 + gr.width}px, ${dy / 2 - lift}px) rotate(-16deg)` }, { transform: `translate(${dx}px, ${dy}px) rotate(5deg)` }], opts),
        b.current.animate([{ transform: "rotate(5deg)" }, { transform: `translate(${-dx / 2 - gr.width}px, ${-dy / 2 + lift}px) rotate(16deg)` }, { transform: `translate(${-dx}px, ${-dy}px) rotate(-4deg)` }], opts),
      ];
      await Promise.all(anims.current.map((a) => a.finished)).catch(() => {});
      if (alive) setSwapped(true);
    }, 600);
    return () => {
      alive = false;
      clearTimeout(t);
    };
  }, []);
  useLayoutEffect(() => {
    if (swapped) anims.current.forEach((a) => a.cancel());
  }, [swapped]);
  const top = swapped ? { bg: C.teal, rot: -4, latin: "B", deva: "\u092C" } : { bg: C.magenta, rot: -4, latin: "G" };
  const bottom = swapped ? { bg: C.magenta, rot: 5, latin: "G", deva: "\u091C" } : { bg: C.teal, rot: 5, latin: "B" };
  return (
    <div className="title-wrap">
      <h1 className={`title ${swapped ? "done" : ""}`} aria-label="RABE GAITER" data-testid="app-title">
        <span className="t-line" aria-hidden="true">RA<Tile tref={g} swapped={swapped} {...top} />E</span>
        <span className="t-line" aria-hidden="true"><Tile tref={b} swapped={swapped} {...bottom} />AITER</span>
      </h1>
      {swapped && <Sticker bg={C.magenta} rot={-6} className="samjhe pop" data-testid="samjhe-sticker">samjhe samjhe? 😏</Sticker>}
    </div>
  );
};

export const DreamInput = ({ value, onChange, slap, nudge, inputRef }) => (
  <label className="dream" data-testid="dream-field">
    <span className="dream-word">MUJHE</span>
    <input
      ref={inputRef}
      className={`dream-input ${slap ? "slap" : ""} ${nudge ? "nudge" : ""}`}
      data-testid="dream-input"
      aria-label="mujhe kya banna hai"
      value={value}
      maxLength={40}
      placeholder="startup founder"
      autoComplete="off"
      enterKeyHint="go"
      onChange={(e) => onChange(e.target.value)}
      onFocus={(e) => {
        const el = e.target;
        setTimeout(() => el.scrollIntoView({ block: "center", behavior: "smooth" }), 350);
      }}
    />
    <span className="dream-word">BANNA HAI</span>
  </label>
);

export const QuickPicks = ({ onPick }) => (
  <div className="qp" data-testid="quick-picks">
    {PICKS.map((p, i) => (
      <button key={p} type="button" className="qp-pill" style={{ "--bg": PICK_COLORS[i % 4], "--fg": PICK_COLORS[i % 4] === C.lime ? C.ink : "#fff" }} onClick={() => onPick(p)} data-testid={`pick-${slug(p)}`}>
        {p}
      </button>
    ))}
  </div>
);

export const FacePicker = ({ selected, onToggle, shake, note }) => (
  <section className="fp-wrap" aria-labelledby="fp-title">
    <h2 id="fp-title" className="h-label">kaun kaun bolega? <span className="hint">(max {MAX_CHARS})</span></h2>
    <div className="fp">
      {CHARACTERS.map((c) => {
        const on = selected.includes(c);
        return (
          <button
            key={c}
            type="button"
            role="checkbox"
            aria-checked={on}
            aria-label={c}
            className={`fp-item ${on ? "on" : "off"} ${shake === c ? "shake-x" : ""}`}
            style={{ "--tilt": `${TILT[c]}deg` }}
            onClick={() => onToggle(c)}
            data-testid={`char-${slug(c)}`}
          >
            <span className="fp-face">
              {on && <span className="washi" aria-hidden="true" />}
              <Face name={c} decorative />
            </span>
            <span className="fp-name">{SHORT[c] || c.toLowerCase()}</span>
          </button>
        );
      })}
    </div>
    <p className="note" role="status" data-testid="picker-note">{note}</p>
  </section>
);

export const FormAlert = ({ text, testId }) => (
  <div className="form-alert" role="alert" data-testid={testId}>
    <svg className="fa-arrow" viewBox="0 0 60 70" aria-hidden="true">
      <path d="M38 66 C 18 56, 14 36, 26 10" fill="none" stroke={C.ink} strokeWidth="5" strokeLinecap="round" />
      <path d="M12 20 L26 6 L36 24" fill="none" stroke={C.ink} strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
    <span className="stk fa-stk" style={{ "--bg": C.magenta, "--rot": "-4deg" }}>{text}</span>
  </div>
);

const Chilli = ({ on }) => (
  <svg className="chilli" viewBox="0 0 64 64" aria-hidden="true">
    <path d="M30 14 C 32 6, 40 4, 44 8" fill="none" stroke={C.ink} strokeWidth="4" strokeLinecap="round" />
    <path d="M24 18 C 30 12, 40 12, 44 18 C 42 22, 30 24, 24 18 Z" fill={on ? "#2FA84F" : C.cream} stroke={C.ink} strokeWidth="3.5" strokeLinejoin="round" />
    <path d="M26 20 C 40 18, 48 28, 44 40 C 40 52, 26 58, 12 58 C 22 50, 26 42, 24 32 C 23 27, 23 23, 26 20 Z" fill={on ? C.tomato : C.cream} stroke={C.ink} strokeWidth="3.5" strokeLinejoin="round" />
    {on && <path d="M34 26 C 38 30, 38 36, 36 40" fill="none" stroke={C.cream} strokeWidth="3" strokeLinecap="round" />}
  </svg>
);

const Flames = () => (
  <div className="flames" aria-hidden="true">
    {[0, 1, 2, 3, 4].map((i) => (
      <svg key={i} viewBox="0 0 30 40" style={{ "--fi": i }}>
        <path d="M15 2 C 22 12, 28 18, 26 28 C 24 36, 6 36, 4 28 C 2 20, 10 16, 15 2 Z" fill={C.tomato} stroke={C.ink} strokeWidth="2.5" />
        <path d="M15 16 C 19 22, 21 25, 19 30 C 17 34, 12 34, 11 30 C 10 26, 13 22, 15 16 Z" fill={C.marigold} />
      </svg>
    ))}
  </div>
);

export const Mirchi = ({ level, onChange }) => {
  const [wave, setWave] = useState(!REDUCED);
  const refs = useRef([]);
  useEffect(() => {
    const t = setTimeout(() => setWave(false), 1500);
    return () => clearTimeout(t);
  }, []);
  const set = (v, focus) => {
    onChange(v);
    if (focus) refs.current[v - 1]?.focus();
  };
  const onKey = (e) => {
    const next = { ArrowRight: level + 1, ArrowUp: level + 1, ArrowLeft: level - 1, ArrowDown: level - 1, Home: 1, End: 5 }[e.key];
    if (next === undefined) return;
    e.preventDefault();
    set(Math.min(5, Math.max(1, next)), true);
  };
  return (
    <div className="mirchi" data-testid="mirchi">
      <div className="mz-head">
        <span className="h-label" id="mz-title">kitni mirchi?</span>
        <span className="mz-hint">tap karke badha 👆</span>
        <span className="pixel kk-lvl" data-testid="kirkir-level">KIR KIR LVL {level}</span>
      </div>
      <div className={`mz-row ${level === 5 ? "hot" : ""} ${wave ? "wave" : ""}`} role="radiogroup" aria-labelledby="mz-title" aria-label={`mirchi level ${level} of 5, ${LEVELS[level]}`} onKeyDown={onKey}>
        {level === 5 && <Flames />}
        {[1, 2, 3, 4, 5].map((i) => (
          <button
            key={i}
            ref={(el) => { refs.current[i - 1] = el; }}
            type="button"
            role="radio"
            aria-checked={i === level}
            tabIndex={i === level ? 0 : -1}
            aria-label={`mirchi level ${i} of 5, ${LEVELS[i]}`}
            className={`mz-btn ${i <= level ? "on" : ""}`}
            style={{ "--i": i }}
            onClick={() => set(i)}
            data-testid={`mirchi-${i}`}
          >
            <span className="mz-in" key={`${i}-${i <= level}`}><Chilli on={i <= level} /></span>
          </button>
        ))}
      </div>
      <div className="mz-name-wrap"><span key={level} className="mz-name" data-testid="kirkir-name">{LEVELS[level]}</span></div>
    </div>
  );
};

export const PillGroup = ({ label, name, options, colors, value, onChange }) => (
  <div className="pg" role="radiogroup" aria-label={label}>
    <span className="h-label pg-label">{label} <span className="hint">(ek chun)</span></span>
    <div className="pg-row">
      {options.map((o) => {
        const sel = value === o;
        return (
          <button key={o} type="button" role="radio" aria-checked={sel} className={`pg-pill ${sel ? "sel" : ""}`} style={{ "--c": colors[o][0], "--fg": colors[o][1] }} onClick={() => onChange(o)} data-testid={`${name}-${slug(o)}`}>
            <span key={sel ? "s" : "u"} className="pg-in">{sel && <span aria-hidden="true">✓ </span>}{o}</span>
          </button>
        );
      })}
    </div>
  </div>
);

export const HomeFooter = () => (
  <p className="home-footer" data-testid="home-footer">
    made by <a href="https://www.instagram.com/iamparitoshanand/" target="_blank" rel="noopener noreferrer" data-testid="footer-instagram">paritosh</a>
    {" · "}built with <a href="https://emergent.sh" target="_blank" rel="noopener noreferrer" data-testid="footer-emergent">emergent</a>
  </p>
);

export { VIBES, LANGS };
