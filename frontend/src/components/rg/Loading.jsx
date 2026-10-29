import { useEffect, useState } from "react";
import { C, FALLBACK, LOADING_LINES } from "../../lib/rabe";
import { Face } from "./Faces";
import { Frame, HealthBar, MemeText, Pill } from "./Signature";

const LOADING_FACES = ["Papa", "Chacha", "Sharma Ji", "Rishtedaar"];

export const Loading = ({ zz }) => {
  const [i, setI] = useState(0);
  useEffect(() => {
    const id = setInterval(() => setI((x) => (x + 1) % LOADING_LINES.length), 800);
    return () => clearInterval(id);
  }, []);
  return (
    <main className="takeover loading" style={{ background: C.teal }} data-testid="loading-screen" aria-live="polite">
      <Frame zz={C.marigold} med={C.magenta} size={zz} />
      <div className="takeover-inner">
        <div className="loading-hb"><HealthBar label="LOADING..." color={C.marigold} value={100} testId="loading-bar" /></div>
        <MemeText as="p" className="loading-line" key={i} data-testid="loading-line">{LOADING_LINES[i]}</MemeText>
        <div className="loading-face" key={`f${i}`}><Face name={LOADING_FACES[i]} size={110} /></div>
      </div>
    </main>
  );
};

export const ErrorScreen = ({ zz, onRetry, onHome }) => (
  <main className="takeover" style={{ background: C.tomato }} data-testid="error-screen" role="alert">
    <Frame zz={C.marigold} med={C.teal} size={zz} />
    <div className="takeover-inner">
      <p className="pixel err-label">ERROR 404: RISHTEDAAR</p>
      <MemeText as="p" className="loading-line">{FALLBACK}</MemeText>
      <Pill className="pill-xl" onClick={onRetry} data-testid="retry-button">DUBARA TRY KAR →</Pill>
      <button type="button" className="link-sm" onClick={onHome} data-testid="error-home">ghar wapas</button>
    </div>
  </main>
);
