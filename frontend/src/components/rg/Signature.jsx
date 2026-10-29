import { useId } from "react";

export const ZigZagBorder = ({ color, size = 26, className = "" }) => {
  const id = useId().replace(/:/g, "");
  const half = size / 2;
  return (
    <>
      {[
        ["top", `M0 0 L${size} 0 L${half} ${size} Z`],
        ["bottom", `M0 ${size} L${half} 0 L${size} ${size} Z`],
      ].map(([pos, d]) => (
        <svg key={pos} className={`zz zz-${pos} ${className}`} style={{ height: size }} aria-hidden="true" data-testid={`zigzag-${pos}`}>
          <defs>
            <pattern id={`${id}-${pos}`} width={size} height={size} patternUnits="userSpaceOnUse">
              <path d={d} fill={color} />
            </pattern>
          </defs>
          <rect width="100%" height="100%" fill={`url(#${id}-${pos})`} />
        </svg>
      ))}
    </>
  );
};

export const Medallions = ({ color, className = "" }) => (
  <>
    {["tl", "tr", "bl", "br"].map((p) => (
      <span key={p} className={`med med-${p} ${className}`} style={{ background: color }} aria-hidden="true" />
    ))}
  </>
);

export const Frame = ({ zz, med, size, fixed = false, className = "" }) => (
  <div className={`frame ${fixed ? "frame-fixed" : ""} ${className}`} aria-hidden="true">
    {zz && <ZigZagBorder color={zz} size={size} />}
    {med && <Medallions color={med} />}
  </div>
);

export const MemeText = ({ as: Tag = "span", className = "", cream = false, children, ...rest }) => (
  <Tag className={`meme ${cream ? "meme-cream" : ""} ${className}`} {...rest}>{children}</Tag>
);

export const Sticker = ({ bg, rot = 0, className = "", children, ...rest }) => (
  <span className={`stk ${className}`} style={{ "--bg": bg, "--rot": `${rot}deg` }} {...rest}>{children}</span>
);

export const Pill = ({ variant = "black", className = "", children, ...rest }) => (
  <button type="button" className={`pill pill-${variant} ${className}`} {...rest}>{children}</button>
);

export const HealthBar = ({ label, color, value = 100, align = "left", testId }) => (
  <div className={`hb hb-${align}`} data-testid={testId}>
    <span className="pixel hb-label">{label}</span>
    <div className="hb-bar" role="meter" aria-label={`${label} health`} aria-valuemin={0} aria-valuemax={100} aria-valuenow={value}>
      <i style={{ width: `${value}%`, background: color }} />
    </div>
  </div>
);

export const Stamp = ({ children, rot = 12, className = "", ...rest }) => (
  <span className={`stamp ${className}`} style={{ "--rot": `${rot}deg` }} {...rest}>{children}</span>
);

export const ProgressBars = ({ total, current }) => (
  <div className="progress" aria-label={`slide ${current + 1} of ${total}`} data-testid="story-progress">
    {Array.from({ length: total }, (_, i) => (
      <span key={i} className={i <= current ? "on" : ""} />
    ))}
  </div>
);
