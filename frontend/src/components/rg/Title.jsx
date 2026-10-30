import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { C, REDUCED } from "../../lib/rabe";
import { Sticker } from "./Signature";

const JA = "\u091C";
const BA = "\u092C";
const GA = "\u0917";
const FINAL = 9;
const STEPS = [[1, 800], [2, 1400], [3, 1700], [4, 2400], [5, 3300], [6, 3700], [7, 4200], [8, 5200], [9, 5600]];

const Tile = ({ tref, bg, rot, ch, className = "" }) => (
  <span ref={tref} className={`t-tile ${className}`} style={{ background: bg, "--rot": `${rot}deg` }}>
    <span className="deva" lang="hi">{ch}</span>
  </span>
);

const Burst = ({ className = "" }) => (
  <svg className={`t-burst ${className}`} viewBox="0 0 40 40" aria-hidden="true">
    <path d="M20 0 L24 14 L38 8 L28 20 L40 28 L25 27 L22 40 L17 27 L3 34 L12 21 L0 10 L15 14 Z" fill={C.lime} stroke={C.ink} strokeWidth="2" />
  </svg>
);

const Speed = () => (
  <svg className="t-speed" viewBox="0 0 30 40" aria-hidden="true">
    <path d="M6 0 L6 26 M15 0 L15 34 M24 0 L24 22" stroke={C.ink} strokeWidth="3" strokeLinecap="round" />
  </svg>
);

const Dhakka = () => (
  <span className="t-dhakka" data-testid="title-dhakka" aria-hidden="true">
    <svg viewBox="0 0 40 40" preserveAspectRatio="none"><path d="M20.0 0.0 L23.4 4.9 L28.7 2.0 L29.7 7.9 L35.6 7.5 L34.0 13.3 L39.5 15.5 L35.5 20.0 L39.5 24.5 L34.0 26.7 L35.6 32.5 L29.7 32.1 L28.7 38.0 L23.4 35.1 L20.0 40.0 L16.6 35.1 L11.3 38.0 L10.3 32.1 L4.4 32.5 L6.0 26.7 L0.5 24.5 L4.5 20.0 L0.5 15.5 L6.0 13.3 L4.4 7.5 L10.3 7.9 L11.3 2.0 L16.6 4.9 Z" fill={C.lime} stroke={C.ink} strokeWidth="1.6" strokeLinejoin="round" /></svg>
    <b className="pixel">DHAKKA!</b>
  </span>
);

const R0 = 20;
const LEN = [48, 58, 48];
const burstLines = (side) => [-60, -35, -10].map((deg, i) => {
  const a = ((side === "left" ? deg : -deg) * Math.PI) / 180;
  const ox = side === "left" ? 90 : 0;
  const dx = Math.sin(a);
  const dy = -Math.cos(a);
  return [ox + dx * R0, 90 + dy * R0, ox + dx * (R0 + LEN[i]), 90 + dy * (R0 + LEN[i])].map((v) => +v.toFixed(1));
});

const TitleBurst = ({ side, on }) => (
  <svg className={`tb tb-${side} ${on ? "on" : ""}`} viewBox="0 0 90 90" aria-hidden="true" data-testid={`title-burst-${side}`}>
    {burstLines(side).map(([x1, y1, x2, y2], i) => (
      <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={C.ink} strokeWidth="8" strokeLinecap="round" />
    ))}
  </svg>
);

const useTitleTimeline = () => {
  const [phase, setPhase] = useState(REDUCED ? FINAL : 0);
  const [run, setRun] = useState(0);
  const ids = useRef([]);
  const skippedAt = useRef(0);
  const skip = useCallback(() => {
    ids.current.forEach(clearTimeout);
    skippedAt.current = Date.now();
    setPhase(FINAL);
  }, []);
  useEffect(() => {
    if (REDUCED) return undefined;
    let alive = true;
    (async () => {
      await Promise.all([document.fonts.ready, document.fonts.load(`1em "Yatra One"`, JA + BA + GA)]).catch(() => {});
      if (!alive) return;
      setPhase(0);
      ids.current = STEPS.map(([p, t]) => setTimeout(() => setPhase(p), t));
    })();
    return () => {
      alive = false;
      ids.current.forEach(clearTimeout);
    };
  }, [run]);
  useEffect(() => {
    if (phase >= FINAL) return undefined;
    const evs = ["pointerdown", "wheel", "touchmove", "keydown"];
    const onUser = (e) => e.isTrusted && skip();
    evs.forEach((e) => window.addEventListener(e, onUser, { passive: true }));
    return () => evs.forEach((e) => window.removeEventListener(e, onUser));
  }, [phase, skip]);
  const replay = () => phase >= FINAL && !REDUCED && Date.now() - skippedAt.current > 600 && setRun((r) => r + 1);
  return [phase, replay];
};

export const Title = () => {
  const top = useRef(null);
  const bottom = useRef(null);
  const anims = useRef([]);
  const [phase, replay] = useTitleTimeline();
  useEffect(() => {
    if (phase !== 3 || !top.current || !bottom.current) return;
    const a = top.current.getBoundingClientRect();
    const b = bottom.current.getBoundingClientRect();
    const dx = b.left - a.left;
    const dy = b.top - a.top;
    const lift = a.height * 0.7;
    const up = a.height * 0.25;
    const o = { duration: 700, easing: "cubic-bezier(.6,-0.15,.3,1.2)", fill: "forwards" };
    anims.current = [
      top.current.animate([{ transform: `translateY(${-up}px) rotate(-4deg)` }, { transform: `translate(${dx / 2 + a.width}px, ${dy / 2 - lift}px) rotate(-18deg)` }, { transform: `translate(${dx}px, ${dy}px) rotate(5deg)` }], o),
      bottom.current.animate([{ transform: `translateY(${-up}px) rotate(5deg)` }, { transform: `translate(${-dx / 2 - a.width}px, ${-dy / 2 + lift}px) rotate(18deg)` }, { transform: `translate(${-dx}px, ${-dy}px) rotate(-4deg)` }], o),
    ];
  }, [phase]);
  useLayoutEffect(() => {
    if (phase >= 4) anims.current.forEach((x) => x.cancel());
  }, [phase]);
  const swapped = phase >= 4;
  const topTile = swapped ? { bg: C.teal, ch: BA } : { bg: C.magenta, ch: JA };
  const botTile = phase >= 8 ? { bg: C.tangerine, ch: GA } : swapped ? { bg: C.magenta, ch: JA } : { bg: C.teal, ch: BA };
  const pre = phase === 1 ? "jiggle" : phase === 2 ? "popup" : "";
  const done = phase >= FINAL;
  return (
    <div className="title-wrap">
      <span className={`title-box ${phase === 7 ? "impact" : ""}`}>
      <TitleBurst side="left" on={phase >= 8} />
      <TitleBurst side="right" on={phase >= 8} />
      <h1 className={`title ${done ? "done" : ""}`} aria-label="RABE GAITER" data-testid="app-title" onClick={replay}>
        <span className="t-line" aria-hidden="true">
          RA
          <span className="t-slot">
            <Tile tref={top} rot={-4} className={`${pre} ${phase === 4 ? "slam" : ""}`} {...topTile} />
            {phase === 4 && <Burst />}
          </span>
          E
          {phase >= 5 && phase <= 7 && <span className="pixel t-say t-jaiter" data-testid="title-jaiter">JAITER??</span>}
        </span>
        <span className="t-line" aria-hidden="true">
          <span className="t-slot">
            <Tile tref={bottom} rot={5} className={`${pre} ${phase === 4 ? "slam" : ""} ${phase === 7 ? "shoved" : ""} ${phase === 8 ? "settle" : ""}`} {...botTile} />
            {(phase === 6 || phase === 7) && (
              <span className={`t-ga ${phase === 7 ? "in" : "drop"}`}>
                {phase === 6 && <Speed />}
                <Tile rot={-8} bg={C.tangerine} ch={GA} />
              </span>
            )}
            {(phase === 4 || phase === 7) && <Burst className={phase === 7 ? "big" : ""} />}
            {phase === 7 && <Dhakka />}
          </span>
          AITER
        </span>
      </h1>
      </span>
      {phase >= 1 && phase <= 3 && <span className="pixel t-say t-wait">WAIT...</span>}
      <Sticker bg={C.magenta} rot={-6} className={`samjhe ${done ? "pop" : "pre"}`} aria-hidden={!done || undefined} data-testid={done ? "samjhe-sticker" : undefined}>samjhe samjhe? 😏</Sticker>
    </div>
  );
};
