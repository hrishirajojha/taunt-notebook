import { CHAR_COLOR } from "../../lib/rabe";

const K = "#0D0D0D";
const HAIR = "#2A1A12";
const S = { stroke: K, strokeWidth: 5, strokeLinecap: "round", strokeLinejoin: "round" };
const L = { ...S, fill: "none" };

const Head = ({ skin }) => (
  <>
    <circle cx="50" cy="112" r="12" fill={skin} {...S} />
    <circle cx="150" cy="112" r="12" fill={skin} {...S} />
    <ellipse cx="100" cy="110" rx="50" ry="54" fill={skin} {...S} />
  </>
);
const Cap = ({ d = "M48 106 C44 54 156 54 152 106 C140 82 60 82 48 106 Z", fill = HAIR }) => <path d={d} fill={fill} {...S} />;
const Dots = ({ y = 110, dx = 0 }) => (
  <>
    <circle cx={80 + dx} cy={y} r="6" fill={K} />
    <circle cx={120 + dx} cy={y} r="6" fill={K} />
  </>
);
const Closed = ({ y = 110 }) => <path d={`M70 ${y} Q80 ${y - 10} 90 ${y} M110 ${y} Q120 ${y - 10} 130 ${y}`} {...L} />;
const Round = ({ y = 110 }) => <path d={`M66 ${y} a14 14 0 1 0 28 0 a14 14 0 1 0 -28 0 M106 ${y} a14 14 0 1 0 28 0 a14 14 0 1 0 -28 0 M94 ${y} L106 ${y}`} {...L} />;
const Side = () => (
  <>
    <ellipse cx="80" cy="110" rx="10" ry="7" fill="#fff" {...S} strokeWidth="4" />
    <ellipse cx="120" cy="110" rx="10" ry="7" fill="#fff" {...S} strokeWidth="4" />
    <circle cx="85" cy="110" r="4" fill={K} />
    <circle cx="125" cy="110" r="4" fill={K} />
  </>
);
const Stache = ({ big }) => (
  <path d={big ? "M64 134 C74 118 94 122 100 130 C106 122 126 118 136 134 C122 140 110 136 100 133 C90 136 78 140 64 134 Z" : "M74 132 C82 122 94 124 100 130 C106 124 118 122 126 132 C116 137 107 134 100 132 C93 134 84 137 74 132 Z"} fill={K} />
);
const Flat = ({ y = 144 }) => <path d={`M88 ${y} L112 ${y}`} {...L} />;
const Smile = () => <path d="M80 136 Q100 154 120 136" {...L} />;
const Smirk = () => <path d="M88 142 Q106 148 118 134" {...L} />;
const Grin = ({ y = 138 }) => <path d={`M72 ${y} Q100 ${y + 30} 128 ${y} Z`} fill="#fff" {...S} />;

const FACES = {
  Papa: (s) => (
    <>
      <Head skin={s} />
      <path d="M50 104 C52 80 148 80 150 104 C138 92 62 92 50 104 Z" fill={HAIR} {...S} />
      <ellipse cx="100" cy="68" rx="24" ry="14" fill={s} {...S} />
      <path d="M68 92 L90 92 M110 92 L132 92" {...L} />
      <Round />
      <circle cx="80" cy="110" r="4" fill={K} /><circle cx="120" cy="110" r="4" fill={K} />
      <Stache />
      <Flat y={148} />
    </>
  ),
  Mummy: (s) => (
    <>
      <circle cx="100" cy="50" r="22" fill={HAIR} {...S} />
      <Head skin={s} />
      <Cap />
      <circle cx="100" cy="94" r="5" fill="#FF3B2F" />
      <path d="M70 98 L90 98 M110 94 Q120 86 130 94" {...L} />
      <Dots y={112} />
      <Flat y={142} />
    </>
  ),
  Dost: (s) => (
    <>
      <Head skin={s} />
      <path d="M48 100 L50 52 L62 78 L70 46 L80 76 L90 44 L100 74 L110 44 L120 76 L130 46 L138 78 L150 52 L152 100 C140 84 60 84 48 100 Z" fill={HAIR} {...S} />
      <path d="M62 100 L96 100 L94 118 L64 118 Z M104 100 L138 100 L136 118 L106 118 Z" fill={K} {...S} strokeWidth="3" />
      <path d="M96 104 L104 104" {...L} />
      <path d="M70 105 L78 105 M112 105 L120 105" stroke="#fff" strokeWidth="3" strokeLinecap="round" />
      <Smirk />
    </>
  ),
  Chacha: (s) => (
    <>
      <Head skin={s} />
      <path d="M50 122 L50 92 C54 80 64 78 66 84 L66 118 Z M150 122 L150 92 C146 80 136 78 134 84 L134 118 Z" fill={HAIR} {...S} />
      <path d="M70 94 L88 90 M112 90 L130 94" {...L} />
      <Closed y={110} />
      <Stache big />
      <Grin y={142} />
      <path d="M150 140 L154 150 L164 146 L160 156 L170 160 L158 164 L160 172 L150 166 L140 172 L142 164 L130 160 L140 156 L136 146 L146 150 Z" fill="#FF3B2F" {...S} strokeWidth="3" />
    </>
  ),
  "Sharma Ji": (s) => (
    <>
      <Head skin={s} />
      <Cap d="M48 104 C44 54 156 54 152 104 C146 84 98 76 88 74 C80 82 60 88 48 104 Z" />
      <path d="M90 64 L84 84" stroke="#E8C9A8" strokeWidth="4" strokeLinecap="round" />
      <Round />
      <path d="M72 112 Q80 104 88 112 M112 112 Q120 104 128 112" {...L} strokeWidth="4" />
      <Smile />
    </>
  ),
  "Kaam Waali Didi": (s) => (
    <>
      <rect x="136" y="118" width="16" height="74" rx="6" fill={HAIR} {...S} />
      <Head skin={s} />
      <Cap />
      <path d="M52 114 L50 180" stroke={K} strokeWidth="3" />
      <ellipse cx="50" cy="112" rx="6" ry="9" fill="#fff" {...S} strokeWidth="3" />
      <ellipse cx="150" cy="112" rx="6" ry="9" fill="#fff" {...S} strokeWidth="3" />
      <Side />
      <Smirk />
    </>
  ),
  Rishtedaar: (s) => (
    <>
      <path d="M36 118 C20 44 180 44 164 118 C154 84 46 84 36 118 Z" fill={HAIR} {...S} />
      <Head skin={s} />
      <path d="M50 104 C50 70 150 70 150 104 C138 88 62 88 50 104 Z" fill={HAIR} {...S} />
      <circle cx="100" cy="96" r="5" fill="#E4007C" />
      <path d="M70 96 L88 92 M112 92 L130 96" {...L} />
      <Closed y={112} />
      <Grin y={134} />
      <circle cx="48" cy="134" r="8" fill="none" stroke="#F2C230" strokeWidth="5" />
      <circle cx="152" cy="134" r="8" fill="none" stroke="#F2C230" strokeWidth="5" />
    </>
  ),
  Ex: (s) => (
    <>
      <path d="M46 132 C36 56 164 56 154 132 L146 96 C128 80 72 80 54 96 Z" fill={HAIR} {...S} />
      <Head skin={s} />
      <path d="M52 104 C52 68 148 68 148 104 C132 90 68 90 52 104 Z" fill={HAIR} {...S} />
      <Side />
      <Smirk />
      <path d="M150 176 C132 164 126 152 132 144 C138 136 148 140 150 148 C152 140 162 136 168 144 C174 152 168 164 150 176 Z" fill="#FF3E9A" {...S} strokeWidth="4" />
      <path d="M150 148 L145 158 L153 162 L148 172" fill="none" stroke={K} strokeWidth="3" strokeLinejoin="round" />
    </>
  ),
  Boss: (s) => (
    <>
      <Head skin={s} />
      <path d="M66 92 L90 102 M134 92 L110 102" {...L} />
      <Dots y={112} />
      <path d="M82 150 Q100 134 118 150" {...L} />
      <path d="M140 80 C136 90 138 96 143 96 C148 96 149 90 140 80 Z" fill="#6FE3FF" {...S} strokeWidth="3" />
      <rect x="132" y="142" width="28" height="32" rx="3" fill="#fff" {...S} />
      <path d="M160 150 C170 150 170 166 160 166" {...L} strokeWidth="4" />
    </>
  ),
  Dadi: (s) => (
    <>
      <circle cx="100" cy="52" r="20" fill="#EDEDED" {...S} />
      <Head skin={s} />
      <Cap fill="#EDEDED" />
      <Round y={112} />
      <path d="M72 114 Q80 106 88 114 M112 114 Q120 106 128 114" {...L} strokeWidth="4" />
      <path d="M68 132 Q72 136 76 132 M124 132 Q128 136 132 132" {...L} strokeWidth="3" />
      <Smile />
    </>
  ),
  Teacher: (s) => (
    <>
      <circle cx="100" cy="50" r="20" fill={HAIR} {...S} />
      <Head skin={s} />
      <Cap />
      <path d="M68 96 L90 102 M132 96 L110 102" {...L} />
      <path d="M64 104 L94 104 L94 120 L64 120 Z M106 104 L136 104 L136 120 L106 120 Z M94 110 L106 110" {...L} strokeWidth="4" />
      <circle cx="80" cy="113" r="3.5" fill={K} /><circle cx="120" cy="113" r="3.5" fill={K} />
      <Flat y={146} />
    </>
  ),
  "Insta Commenter": (s) => (
    <>
      <Head skin={s} />
      <path d="M46 98 C46 52 154 52 154 98 Z" fill={K} {...S} />
      <path d="M40 98 L160 98" {...L} strokeWidth="7" />
      <path d="M70 114 Q80 106 90 114 M110 114 Q120 106 130 114" {...L} strokeWidth="4" />
      <path d="M68 108 L92 108 M108 108 L132 108" {...L} strokeWidth="3" />
      <Smirk />
      <rect x="78" y="150" width="44" height="44" rx="5" fill="#BFF3FF" {...S} />
    </>
  ),
};

const SKIN = {
  Papa: "#D9A07A", Mummy: "#F3CBA5", Dost: "#B77B52", Chacha: "#D9A07A", "Sharma Ji": "#F2C9A0", "Kaam Waali Didi": "#8A5634",
  Rishtedaar: "#E8B48A", Ex: "#A8704A", Boss: "#B77B52", Dadi: "#F3CBA5", Teacher: "#E8B48A", "Insta Commenter": "#7A4A2C",
};

export const Face = ({ name, size = 80, className = "", decorative = false }) => (
  <svg
    className={`face ${className}`}
    viewBox="0 0 200 200"
    width={size}
    height={size}
    role={decorative ? undefined : "img"}
    aria-hidden={decorative || undefined}
    aria-label={decorative ? undefined : `${name} face sticker`}
  >
    <defs>
      <clipPath id={`clip-${name.replace(/\s/g, "")}`}>
        <circle cx="100" cy="100" r="84" />
      </clipPath>
    </defs>
    <circle cx="100" cy="100" r="98" fill={K} />
    <circle cx="100" cy="100" r="92" fill="#FFF7E8" />
    <circle cx="100" cy="100" r="84" fill={CHAR_COLOR[name]} />
    <g clipPath={`url(#clip-${name.replace(/\s/g, "")})`}>{FACES[name](SKIN[name])}</g>
    <circle cx="100" cy="100" r="84" fill="none" stroke={K} strokeWidth="4" />
  </svg>
);
