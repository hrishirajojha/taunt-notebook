const FILE = {
  Papa: "papa", Mummy: "mummy", Dost: "dost", Chacha: "chacha", "Sharma Ji": "sharmaji", "Kaam Waali Didi": "didi",
  Rishtedaar: "rishtedaar", Ex: "ex", Boss: "boss", Dadi: "dadi", Teacher: "teacher", "Insta Commenter": "insta",
};

export const charSrc = (name, expr = "taunt") => `/chars/${FILE[name] || "papa"}_${expr}.webp`;

export const ShakeLines = ({ className = "" }) => (
  <svg className={`shake-lines ${className}`} viewBox="0 0 100 100" aria-hidden="true" preserveAspectRatio="none">
    <path d="M14 22 L22 31 M8 38 L19 41 M86 22 L78 31 M92 38 L81 41 M20 8 L25 18 M80 8 L75 18" stroke="#0D0D0D" strokeWidth="3.2" strokeLinecap="round" />
  </svg>
);

const HALO = { Rishtedaar: "#CDEFDD" };

export const Face = ({ name, size, className = "", decorative = false, expr = "taunt", halo = true, shake = false }) => (
  <span
    className={`face char ${halo ? "haloed" : ""} ${className}`}
    style={size ? { width: size } : undefined}
    role={decorative ? undefined : "img"}
    aria-label={decorative ? undefined : `${name}${expr === "ko" ? ", knocked out" : ""}`}
    aria-hidden={decorative || undefined}
  >
    {halo && <span className="char-halo" style={HALO[name] && { background: HALO[name] }} />}
    <img src={charSrc(name, expr)} alt="" draggable={false} />
    {shake && <ShakeLines />}
  </span>
);
