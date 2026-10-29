import { useEffect, useRef, useState } from "react";
import { C, CHAR_COLOR, FALLBACK, REDUCED, cleanReaction, copyText, copyToClipboard, fmtLikes, frameFor, parseLikes, regenerate, slug, splitHalf } from "../../lib/rabe";
import { Face } from "./Faces";
import { Frame, HealthBar, MemeText, Pill, ProgressBars, Stamp } from "./Signature";

const useWords = (count, key, instant) => {
  const [n, setN] = useState(REDUCED || instant ? count : 0);
  useEffect(() => {
    if (REDUCED || instant) return setN(count);
    setN(0);
    let i = 0;
    const id = setInterval(() => {
      i += 1;
      setN(i);
      if (i >= count) clearInterval(id);
    }, 40);
    return () => clearInterval(id);
  }, [count, key, instant]);
  return n;
};

const useCountUp = (target, instant) => {
  const [v, setV] = useState(REDUCED || instant ? target : 0);
  useEffect(() => {
    if (REDUCED || instant) return setV(target);
    let raf;
    const t0 = performance.now();
    const tick = (t) => {
      const p = Math.min(1, (t - t0) / 600);
      setV(target * (1 - (1 - p) ** 3));
      if (p < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [target, instant]);
  return v;
};

const tauntSize = (line) => (line.length < 45 ? "t-lg" : line.length < 80 ? "t-md" : line.length < 110 ? "t-sm" : "t-xs");

const Taunt = ({ line, shown, step }) => {
  const [a, b] = splitHalf(line);
  const words = [...a, ...b];
  return (
    <MemeText as="p" className={`taunt ${tauntSize(line)}`} data-testid="taunt-text" aria-label={line}>
      {words.map((w, i) => (
        <span key={i} aria-hidden="true" className={`w ${i < shown ? "in" : ""} ${i >= a.length && step >= 1 ? "slashed" : ""}`} style={{ "--sd": `${((i - a.length) * 300) / Math.max(1, b.length)}ms` }}>
          {w}{" "}
        </span>
      ))}
    </MemeText>
  );
};

const Comeback = ({ r, instant }) => {
  const target = parseLikes(r.comeback_likes);
  const likes = useCountUp(target, instant);
  return (
    <div className="cb" data-testid="comeback-sticker">
      <span className="cb-label">MERA JAWAB:</span>
      <span className="cb-text" data-testid="comeback-text">{r.comeback}</span>
      <span className="cb-likes" data-testid="comeback-likes">{likes >= target ? r.comeback_likes : fmtLikes(likes)} likes</span>
      <Stamp rot={12} className="ratio" data-testid="ratio-stamp">RATIO</Stamp>
    </div>
  );
};

export default function CharacterSlide({ reaction, index, total, settings, zz, revealed, onReveal, onNext, onUpdate, onShare }) {
  const r = reaction;
  const bg = CHAR_COLOR[r.character];
  const frame = frameFor(bg);
  const [step, setStep] = useState(revealed ? 5 : 0);
  const [instant] = useState(revealed);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [copied, setCopied] = useState(false);
  const timers = useRef([]);
  const wordCount = r.line.split(" ").length;
  const shown = useWords(wordCount, r.line, instant);
  useEffect(() => () => timers.current.forEach(clearTimeout), []);

  const kaat = () => {
    onReveal();
    if (REDUCED) return setStep(5);
    setStep(1);
    timers.current = [[2, 300], [3, 700], [4, 900], [5, 1200]].map(([s, t]) => setTimeout(() => setStep(s), t));
    return undefined;
  };
  const dubara = async () => {
    setBusy(true);
    setMsg("");
    try {
      const d = await regenerate({ ...settings, character: r.character });
      onUpdate(cleanReaction(d));
    } catch {
      setMsg(FALLBACK);
    } finally {
      setBusy(false);
    }
  };
  const copy = async () => {
    await copyToClipboard(copyText(r, step >= 4));
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };
  const name = r.character.toUpperCase();

  return (
    <section className={`slide char-slide ${step === 2 ? "shake-screen" : ""} ${step >= 4 ? "revealed" : ""}`} style={{ background: bg }} data-testid={`slide-${slug(r.character)}`}>
      <Frame zz={frame.zz} med={frame.med} size={zz} />
      <div className="slide-inner">
        <ProgressBars total={total} current={index} />
        <div className="hud">
          <HealthBar label="TU" color={C.lime} value={100} testId="hud-tu" />
          <span className="pixel vs" aria-hidden="true">VS</span>
          <HealthBar label={name} color={C.marigold} value={step >= 2 ? 0 : 100} align="right" testId="hud-enemy" />
        </div>
        {step >= 3 && <span className={`pixel ko ${instant ? "no-anim" : ""}`} data-testid="ko-label">K.O.!</span>}
        <div className="lc">
          <div className={`slide-face ${step >= 4 ? "small" : ""}`}>
            <Face name={r.character} />
          </div>
          <h2 className="kahe" data-testid="kahe-header">~ {name} KAHE ~</h2>
        </div>
        <div className="rc">
          {busy ? <MemeText as="p" className="taunt t-md">RUKO ZARA...</MemeText> : <Taunt line={r.line} shown={shown} step={step} />}
          <p className="likes" data-testid="taunt-likes">{r.taunt_likes} likes</p>
          {step >= 4 && <Comeback r={r} instant={instant} />}
          <div className="slide-spacer" />
          <p className="slide-actions">
            <button type="button" onClick={dubara} disabled={busy} data-testid="dubara-button">dubara</button>
            <span aria-hidden="true"> · </span>
            <button type="button" onClick={copy} data-testid="copy-button">copy</button>
            {copied && <span className="copied" data-testid="copied-label"> copied ✓</span>}
            {onShare && (
              <>
                <span aria-hidden="true"> · </span>
                <button type="button" onClick={() => onShare(step >= 4)} data-testid="share-button">share</button>
              </>
            )}
          </p>
          {msg && <p className="slide-msg" role="alert">{msg}</p>}
          {step >= 4 ? (
            <Pill className="pill-xl slide-pill" onClick={onNext} data-testid="next-button">NEXT →</Pill>
          ) : (
            <Pill className="pill-xl slide-pill" onClick={kaat} disabled={busy || shown < wordCount || step > 0} data-testid="kaat-do-button">KAAT DO</Pill>
          )}
        </div>
      </div>
    </section>
  );
}
