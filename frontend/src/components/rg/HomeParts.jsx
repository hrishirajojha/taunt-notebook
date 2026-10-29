import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { C, CHARACTERS, LANGS, LEVELS, PICKS, PICK_COLORS, REDUCED, SHORT, TILT, VIBES, slug } from "../../lib/rabe";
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

export const DreamInput = ({ value, onChange, slap }) => (
  <label className="dream" data-testid="dream-field">
    <span className="dream-word">MUJHE</span>
    <input
      className={`dream-input ${slap ? "slap" : ""}`}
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
    <h2 id="fp-title" className="h-label">kaun kaun bolega?</h2>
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

export const KirKir = ({ level, onChange }) => {
  const [flash, setFlash] = useState(false);
  const set = (v) => {
    onChange(v);
    if (v === 5 && !REDUCED) {
      setFlash(true);
      setTimeout(() => setFlash(false), 500);
    }
  };
  return (
    <div className="kk" data-testid="kirkir">
      <div className="kk-head">
        <span className="pixel kk-lvl" data-testid="kirkir-level">KIR KIR LVL {level}</span>
        <span className="kk-name" data-testid="kirkir-name">{LEVELS[level]}</span>
      </div>
      <div className={`kk-meter ${flash ? "flash" : ""}`}>
        {[1, 2, 3, 4, 5].map((i) => <span key={i} className={i <= level ? "on" : ""} />)}
        <input type="range" min="1" max="5" step="1" value={level} className="kk-range" aria-label="kir kir level" aria-valuetext={LEVELS[level]} onChange={(e) => set(Number(e.target.value))} data-testid="kirkir-range" />
      </div>
    </div>
  );
};

export const PillGroup = ({ label, name, options, value, onChange }) => (
  <div className="pg" role="radiogroup" aria-label={label}>
    <span className="h-label pg-label">{label}</span>
    <div className="pg-row">
      {options.map((o) => (
        <button key={o} type="button" role="radio" aria-checked={value === o} className={`pg-pill ${value === o ? "sel" : ""}`} onClick={() => onChange(o)} data-testid={`${name}-${slug(o)}`}>
          {o}
        </button>
      ))}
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
