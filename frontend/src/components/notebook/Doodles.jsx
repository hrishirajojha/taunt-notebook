const NS = { vectorEffect: "non-scaling-stroke" };

const Spiral = () => (
  <svg viewBox="0 0 32 32" className="dd dd-spiral" aria-hidden="true">
    <path {...NS} d="M16 16 C17 15 19 16 18 18 C17 21 13 20 13 17 C13 13 18 11 21 14 C25 17 23 24 18 24 C12 25 8 19 10 14 C12 8 20 6 24 10 C29 14 29 22 25 26" />
  </svg>
);
const Star = () => (
  <svg viewBox="0 0 24 24" className="dd dd-star" aria-hidden="true">
    <path {...NS} d="M12 2 L14.5 9 L22 9 L16 13.5 L18.5 21 L12 16.5 L5.5 21 L8 13.5 L2 9 L9.5 9 Z" />
  </svg>
);
const Skull = () => (
  <svg viewBox="0 0 24 32" className="dd dd-skull" aria-hidden="true">
    <path {...NS} d="M12 3 C4 3 2 11 3 17 C4 21 6 22 7 25 L17 25 C18 22 20 21 21 17 C22 11 20 3 12 3 Z" />
    <circle cx="8.5" cy="15" r="2.6" className="fill" />
    <circle cx="15.5" cy="15" r="2.6" className="fill" />
    <path {...NS} d="M12 18 L10.5 21 L13.5 21 Z M7 25 L7 29 L17 29 L17 25 M10 25 L10 29 M14 25 L14 29" />
  </svg>
);
const Bolt = () => (
  <svg viewBox="0 0 24 32" className="dd dd-bolt" aria-hidden="true">
    <path {...NS} d="M14 2 L5 17 L11 17 L8 30 L19 12 L13 12 L16 2 Z" />
  </svg>
);
const Words = ({ text, className }) => (
  <span className={`dd-words ${className}`} aria-hidden="true">
    {text}
    <svg viewBox="0 0 60 6" preserveAspectRatio="none"><path {...NS} d="M1 4 Q10 1 20 4 T40 4 T59 3" /></svg>
  </span>
);

export const LeftDoodles = () => (
  <div className="doodles" data-testid="left-doodles">
    <span className="dd-at m1"><Spiral /></span>
    <span className="dd-at m2"><Star /></span>
    <span className="dd-at m3"><Words text="fr fr" className="rot-l" /></span>
    <span className="dd-at m4"><Skull /></span>
  </div>
);

export const RightDoodles = () => (
  <div className="doodles" data-testid="right-doodles">
    <span className="dd-band"><Bolt /><Words text="no cap" className="rot-r" /></span>
  </div>
);

export const EdgeDecor = ({ spread }) => (
  <div className="edge-decor" aria-hidden="true">
    <span className="peek-sticky tl" />
    {spread ? <span className="peek-washi bl" /> : <span className="peek-washi br-m" />}
    {spread && <span className="peek-sticky br" />}
  </div>
);
