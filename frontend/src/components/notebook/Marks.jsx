const NS = { vectorEffect: "non-scaling-stroke" };
const SWIPE = "M4 9 L30 5 L62 8 L95 4 L131 7 L166 3 L197 7 L199 16 L196 25 L199 33 L168 36 L134 33 L99 37 L64 34 L31 37 L2 33 L4 24 L1 16 Z";

export const Swipe = ({ className = "" }) => (
  <svg className={`swipe ${className}`} viewBox="0 0 200 40" preserveAspectRatio="none" aria-hidden="true">
    <path d={SWIPE} />
  </svg>
);

export const Hl = ({ c, children, className = "", testId }) => (
  <span className={`hl ${className}`} style={{ "--c": c }} data-testid={testId}>
    {children}
    <Swipe />
  </span>
);

export const Washi = ({ c, r = -5, className = "" }) => (
  <span className={`washi ${className}`} style={{ "--wc": c, "--wr": `${r}deg` }} aria-hidden="true" />
);

export const CircleMark = () => (
  <svg className="circle-mark" viewBox="0 0 100 40" preserveAspectRatio="none" aria-hidden="true">
    <path className="draw" {...NS} pathLength="1" d="M60 5 C30 1 5 8 3 20 C2 32 30 38 56 36 C84 35 98 27 97 17 C96 7 74 2 42 6" />
  </svg>
);

const TALLY = [
  { d: "M8 5 L7 28", c: "#FFF04D" },
  { d: "M17 4 L16.5 28", c: "#FFA53D" },
  { d: "M26 5 L25.5 28.5", c: "#FF5FB8" },
  { d: "M35 4 L35 28", c: "#FF5FB8" },
  { d: "M1 23 L43 9", c: "#D2261E" },
];

export const Tally = ({ n }) => (
  <svg className="tally" viewBox="0 0 46 32" aria-hidden="true">
    {TALLY.slice(0, n).map((t) => (
      <path key={t.d} className="draw" {...NS} pathLength="1" d={t.d} stroke={t.c} />
    ))}
  </svg>
);

export const Flame = () => (
  <svg className="flame" viewBox="0 0 24 32" aria-hidden="true" data-testid="savage-fire">
    <path className="draw" {...NS} pathLength="1" stroke="#FFA53D" d="M12 30 C3 28 1 19 6 12 C7 16 9 17 10 15 C9 9 12 4 15 1 C15 7 22 11 21 20 C20 27 16 30 12 30 Z" />
    <path className="draw" {...NS} pathLength="1" stroke="#D2261E" d="M12 28 C8 27 7 22 10 18 C11 21 13 21 13 19 C13 17 14 15 15 14 C17 18 18 21 16 25 C15 27 14 28 12 28" />
  </svg>
);

export const ScribbleLoader = () => (
  <svg className="scribble-loader" viewBox="0 0 200 12" preserveAspectRatio="none" aria-hidden="true">
    <path className="loop" {...NS} pathLength="1" d="M0 8 C10 2 20 12 30 6 S50 2 60 8 S80 12 90 5 S110 2 120 8 S140 12 150 5 S170 2 180 8 S195 10 200 6" />
  </svg>
);

export const StampTick = () => (
  <svg className="stamp-tick" viewBox="0 0 24 24" aria-hidden="true">
    <path {...NS} d="M3 13 L9 19 L21 4" />
  </svg>
);

export const Writing = ({ text, testId = "loading-state" }) => (
  <div className="writing" data-testid={testId}>
    <p className="row">{text}</p>
    <ScribbleLoader />
  </div>
);

export const InkBleedDefs = () => (
  <svg width="0" height="0" style={{ position: "absolute" }} aria-hidden="true">
    <filter id="ink-bleed" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="4" result="n" />
      <feDisplacementMap in="SourceGraphic" in2="n" scale="3" xChannelSelector="R" yChannelSelector="G" result="d" />
      <feMorphology in="d" operator="dilate" radius="0.4" />
    </filter>
  </svg>
);
