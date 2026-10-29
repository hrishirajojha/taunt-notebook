import { useEffect, useMemo, useState } from "react";
import { C, FALLBACK, LOADING_LINES, shuffle } from "../../lib/rabe";
import { Face } from "./Faces";
import { Frame, HealthBar, MemeText, Pill, Sticker } from "./Signature";

const LINE_MS = 2200;

export const Loading = ({ zz, characters, done }) => {
  const lines = useMemo(() => {
    const mine = LOADING_LINES.filter(([c]) => characters.includes(c));
    const rest = LOADING_LINES.filter(([c]) => !characters.includes(c));
    return [...shuffle(mine), ...shuffle(rest)];
  }, [characters]);
  const [i, setI] = useState(0);
  const [fill, setFill] = useState(false);
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    const id = setInterval(() => setI((x) => (x + 1) % lines.length), LINE_MS);
    const raf = requestAnimationFrame(() => requestAnimationFrame(() => setFill(true)));
    const s = setTimeout(() => setSlow(true), 12000);
    return () => {
      clearInterval(id);
      cancelAnimationFrame(raf);
      clearTimeout(s);
    };
  }, [lines]);
  const [face, text] = lines[i];
  return (
    <main className="takeover loading" style={{ background: C.teal }} data-testid="loading-screen" aria-live="polite">
      <Frame zz={C.marigold} size={zz} />
      <div className="takeover-inner">
        <div className={`loading-hb ${done ? "done" : fill ? "filling" : ""}`}>
          <HealthBar label="LOADING..." color={C.marigold} value={done ? 100 : fill ? 90 : 0} testId="loading-bar" />
        </div>
        <div className="loading-stage">
          <MemeText as="p" className="loading-line" key={i} data-testid="loading-line">{text}</MemeText>
        </div>
        <div className="loading-face" key={`f${i}`}><Face name={face} size={110} /></div>
        {slow && <Sticker bg={C.magenta} rot={-4} className="slow-stk pop" data-testid="loading-slow">thoda lamba chal raha hai, rishtedaar zyada hain 😅</Sticker>}
      </div>
    </main>
  );
};

export const ErrorScreen = ({ zz, code, onRetry, onHome }) => (
  <main className="takeover" style={{ background: C.tomato }} data-testid="error-screen" role="alert">
    <Frame zz={C.marigold} size={zz} />
    <div className="takeover-inner">
      <p className="pixel err-label">ERROR 404: RISHTEDAAR</p>
      <MemeText as="p" className="loading-line err-line">{FALLBACK}</MemeText>
      <Pill className="pill-xl" onClick={onRetry} data-testid="retry-button">DUBARA TRY KAR →</Pill>
      <button type="button" className="link-sm" onClick={onHome} data-testid="error-home">ghar wapas</button>
      {code && <p className="err-code" data-testid="error-code">code: {code}</p>}
    </div>
  </main>
);
