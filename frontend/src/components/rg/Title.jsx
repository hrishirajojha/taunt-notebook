import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { C, REDUCED } from "../../lib/rabe";
import { Sticker } from "./Signature";

const JA = "\u091C";
const BA = "\u092C";
const GA = "\u0917";
const STEPS = [[1, 500], [2, 900], [3, 1400], [4, 1800], [5, 2200], [6, 2600], [7, 3000]];

const Tile = ({ tref, bg, rot, ch, className = "" }) => (
  <span ref={tref} className={`t-tile ${className}`} style={{ background: bg, "--rot": `${rot}deg` }}>
    <span className="deva" lang="hi">{ch}</span>
  </span>
);

const Burst = () => (
  <svg className="t-burst" viewBox="0 0 40 40" aria-hidden="true">
    <path d="M20 0 L24 14 L38 8 L28 20 L40 28 L25 27 L22 40 L17 27 L3 34 L12 21 L0 10 L15 14 Z" fill={C.lime} stroke={C.ink} strokeWidth="2" />
  </svg>
);

const useTitleTimeline = () => {
  const [phase, setPhase] = useState(REDUCED ? 7 : 0);
  const [run, setRun] = useState(0);
  useEffect(() => {
    if (REDUCED) return undefined;
    let alive = true;
    let ids = [];
    (async () => {
      await Promise.all([document.fonts.ready, document.fonts.load(`1em "Yatra One"`, JA + BA + GA)]).catch(() => {});
      if (!alive) return;
      setPhase(0);
      ids = STEPS.map(([p, t]) => setTimeout(() => setPhase(p), t));
    })();
    return () => {
      alive = false;
      ids.forEach(clearTimeout);
    };
  }, [run]);
  return [phase, () => !REDUCED && setRun((r) => r + 1)];
};

export const Title = () => {
  const top = useRef(null);
  const bottom = useRef(null);
  const anims = useRef([]);
  const [phase, replay] = useTitleTimeline();
  useEffect(() => {
    if (phase !== 2 || !top.current || !bottom.current) return;
    const a = top.current.getBoundingClientRect();
    const b = bottom.current.getBoundingClientRect();
    const dx = b.left - a.left;
    const dy = b.top - a.top;
    const lift = a.height * 0.6;
    const o = { duration: 480, easing: "cubic-bezier(.3,1.3,.5,1)", fill: "forwards" };
    anims.current = [
      top.current.animate([{ transform: "rotate(-4deg)" }, { transform: `translate(${dx / 2 + a.width}px, ${dy / 2 - lift}px) rotate(-16deg)` }, { transform: `translate(${dx}px, ${dy}px) rotate(5deg)` }], o),
      bottom.current.animate([{ transform: "rotate(5deg)" }, { transform: `translate(${-dx / 2 - a.width}px, ${-dy / 2 + lift}px) rotate(16deg)` }, { transform: `translate(${-dx}px, ${-dy}px) rotate(-4deg)` }], o),
    ];
  }, [phase]);
  useLayoutEffect(() => {
    if (phase >= 3) anims.current.forEach((x) => x.cancel());
  }, [phase]);
  const swapped = phase >= 3;
  const topTile = swapped ? { bg: C.teal, ch: BA } : { bg: C.magenta, ch: JA };
  const botTile = phase >= 6 ? { bg: C.tangerine, ch: GA } : swapped ? { bg: C.magenta, ch: JA } : { bg: C.teal, ch: BA };
  const jig = phase === 1 ? "jiggle" : "";
  return (
    <div className="title-wrap">
      <h1 className="title" aria-label="RABE GAITER" data-testid="app-title" onClick={replay} title="tap to replay">
        <span className="t-line" aria-hidden="true">
          RA
          <span className="t-slot">
            <Tile tref={top} rot={-4} className={`${jig} ${phase === 3 ? "slam" : ""}`} {...topTile} />
            {phase === 3 && <Burst />}
          </span>
          E
        </span>
        <span className="t-line" aria-hidden="true">
          <span className="t-slot">
            <Tile tref={bottom} rot={5} className={`${jig} ${phase === 3 ? "slam" : ""} ${phase === 5 ? "shoved" : ""} ${phase === 6 ? "slam" : ""}`} {...botTile} />
            {(phase === 4 || phase === 5) && <Tile rot={-8} className={`t-ga ${phase === 5 ? "in" : "drop"}`} bg={C.tangerine} ch={GA} />}
            {(phase === 5 || phase === 6) && <Burst />}
          </span>
          AITER
        </span>
      </h1>
      {(phase === 1 || phase === 2) && <span className="pixel t-say t-wait">WAIT...</span>}
      {phase === 4 && <span className="pixel t-say t-jaiter">JAITER??</span>}
      {phase === 5 && <span className="pixel t-say t-dhakka">DHAKKA!</span>}
      {phase >= 7 && <Sticker bg={C.magenta} rot={-6} className="samjhe pop" data-testid="samjhe-sticker">samjhe samjhe? 😏</Sticker>}
    </div>
  );
};
