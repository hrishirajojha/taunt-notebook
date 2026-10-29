import { Fragment } from "react";
import { C, CHARACTERS, LANGS, LANG_COLOR, PALETTE, PICKS, SAVAGE, TILT, VIBES, VIBE_COLOR, slug } from "../../lib/rabe";
import { CircleMark, Flame, Hl, Swipe, Tally, Washi, Writing } from "./Marks";
import { CharSticker } from "./Characters";

const DreamField = ({ value, onChange }) => (
  <label className="row dream-row">
    <span>Sapna:</span>
    <span className="dream-wrap">
      <span className="dream-mirror hl" style={{ "--c": C.green }} aria-hidden="true" data-testid="dream-highlight">
        {value}
        {value && <Swipe />}
      </span>
      <input
        className="dream-input"
        data-testid="dream-input"
        value={value}
        maxLength={80}
        autoComplete="off"
        enterKeyHint="go"
        placeholder="jaise: shayar"
        onChange={(e) => onChange(e.target.value)}
        onFocus={(e) => {
          const el = e.target;
          setTimeout(() => el.scrollIntoView({ block: "center", behavior: "smooth" }), 350);
        }}
      />
    </span>
  </label>
);

const QuickPicks = ({ value, onPick }) => (
  <div className="picks" data-testid="quick-picks">
    {PICKS.map((p, i) => (
      <button key={p} type="button" className={`pick ${value === p ? "on" : ""}`} onClick={() => onPick(p)} data-testid={`pick-${slug(p)}`} aria-pressed={value === p}>
        <span className="pick-face" style={{ "--c": PALETTE[i % 5], "--r": `${TILT[i]}deg` }}>{p}</span>
        {value === p && <CircleMark />}
      </button>
    ))}
  </div>
);

const CharacterStickers = ({ selected, onToggle }) => (
  <div>
    <p className="row">kaun kaun bolega? <span className="small">(max 6)</span></p>
    <div className="chars">
      {CHARACTERS.map((c, i) => {
        const on = selected.includes(c);
        return (
          <button type="button" role="checkbox" aria-checked={on} key={c} className={`sticker ${on ? "on" : "off"}`} onClick={() => onToggle(c)} data-testid={`char-${slug(c)}`}>
            <CharSticker name={c} tilt={TILT[(i + 3) % 12]} taped={on} />
            <span className="sticker-name">{c}</span>
          </button>
        );
      })}
    </div>
  </div>
);

const TallyField = ({ level, onChange }) => {
  const tap = (e) => {
    const next = level === 5 ? 1 : level + 1;
    onChange(next);
    const lines = e.currentTarget.closest(".lines");
    if (next === 5 && lines) {
      lines.classList.remove("shake");
      void lines.offsetWidth;
      lines.classList.add("shake");
      setTimeout(() => lines.classList.remove("shake"), 500);
    }
  };
  return (
    <p className="row tally-row">
      <span>Kitni kir kir?</span>{" "}
      <button type="button" className="tally-btn tap" onClick={tap} aria-label={`kir kir level ${level} of 5`} data-testid="savage-tally">
        <Tally n={level} />
      </button>
      {level === 5 && <Flame />}{" "}
      <span className="small" data-testid="savage-label">{level} · {SAVAGE[level]}</span>
    </p>
  );
};

const OptionRow = ({ label, name, options, colors, value, onChange }) => (
  <p className="opts" role="radiogroup" aria-label={label}>
    <span>{label}</span>{" "}
    {options.map((o, i) => (
      <Fragment key={o}>
        {i > 0 && <span className="sep"> / </span>}
        <button type="button" role="radio" aria-checked={value === o} className={`opt tap ${value === o ? "hl on" : ""}`} style={{ "--c": colors[i] }} onClick={() => onChange(o)} data-testid={`${name}-${slug(o)}`}>
          {o}
          {value === o && <Swipe />}
        </button>
      </Fragment>
    ))}
  </p>
);

const StickyButton = () => (
  <button type="submit" className="sticky-btn" data-testid="generate-button">
    <Washi c={C.pink} r={-3} className="btn-tape" />
    <span className="sticky-label">likh ke do →</span>
    <svg className="curl" viewBox="0 0 40 40" aria-hidden="true">
      <path className="curl-cut" d="M40 14 L40 40 L14 40 Z" />
      <path className="curl-shadow" d="M14 40 C22 36 30 28 36 16 L40 14 C33 30 25 38 14 40 Z" />
      <path className="curl-fold" d="M14 40 C18 30 26 20 40 14 C30 26 24 32 14 40 Z" />
    </svg>
  </button>
);

export const InputForm = ({ form, setForm, onSubmit, loading, note, setNote, after = null }) => {
  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }));
  const toggle = (c) => {
    const has = form.characters.includes(c);
    if (!has && form.characters.length >= 6) {
      setNote("bas 6. itne log ek saath taane nahi maarte.");
      return;
    }
    setNote("");
    set("characters", has ? form.characters.filter((x) => x !== c) : CHARACTERS.filter((x) => x === c || form.characters.includes(x)));
  };
  return (
    <form className="form" noValidate data-testid="input-form" onSubmit={(e) => { e.preventDefault(); if (!loading) onSubmit(); }}>
      <p className="row">bata kya banna hai. <Hl c={C.yellow} testId="tagline-highlight">sabki tippadi</Hl> hum pehle hi likh denge.</p>
      <div className="gap" />
      <DreamField value={form.dream} onChange={(v) => set("dream", v)} />
      <QuickPicks value={form.dream.trim().toLowerCase()} onPick={(v) => set("dream", v)} />
      <div className="gap" />
      <CharacterStickers selected={form.characters} onToggle={toggle} />
      <div className="gap" />
      <TallyField level={form.savage_level} onChange={(v) => set("savage_level", v)} />
      <OptionRow label="Bhasha:" name="bhasha" options={LANGS} colors={LANG_COLOR} value={form.language} onChange={(v) => set("language", v)} />
      <OptionRow label="Vibe:" name="vibe" options={VIBES} colors={VIBE_COLOR} value={form.vibe} onChange={(v) => set("vibe", v)} />
      <div className="gap" />
      {loading ? <Writing text="ruk, likh raha hu..." /> : <StickyButton />}
      <p className="row" data-testid="form-note">{note}</p>
      {after}
    </form>
  );
};
