import { C, CHAR_COLOR, TAPE_FOR } from "../../lib/rabe";
import { Washi } from "./Marks";

const NS = { vectorEffect: "non-scaling-stroke" };
const eyes = (a, b, y) => (
  <>
    <circle className="fill" cx={a} cy={y} r="1.5" />
    <circle className="fill" cx={b} cy={y} r="1.5" />
  </>
);

const DOODLES = {
  Papa: (
    <>
      <circle cx="26" cy="25" r="13" />
      {eyes(21, 31, 22)}
      <path className="fill" d="M17 31 C20 28 23 29 26 31 C29 29 32 28 35 31 C32 34 29 33 26 32 C23 33 20 34 17 31 Z" />
      <path d="M33 37 L58 35 L60 58 L35 60 Z" />
      <path d="M38 42 L55 41 M38 47 L55 46 M38 52 L49 51" />
    </>
  ),
  Mummy: (
    <>
      <circle cx="25" cy="31" r="13" />
      <circle className="fill-red" cx="25" cy="23" r="1.9" />
      <path d="M18 27 L23 29 M27 29 L32 27" />
      {eyes(20.5, 29.5, 31)}
      <path d="M21 38 Q25 35 29 38" />
      <path d="M37 30 L46 17" />
      <path className="fill-purple" d="M44 3 C52 2 56 7 55 15 C54 21 47 22 45 17 C43 12 40 4 44 3 Z" />
      <path d="M58 6 L61 4 M59 12 L63 12" />
    </>
  ),
  Dost: (
    <>
      <circle cx="32" cy="33" r="14" />
      <path d="M21 21 L25 15 L28 19 L32 12 L35 19 L39 15 L43 21" />
      <path className="fill" d="M19 29 L30 29 L30 33 Q25 38 19 33 Z" />
      <path className="fill" d="M34 29 L45 29 L45 33 Q39 38 34 33 Z" />
      <path d="M30 30 L34 30" />
      <path d="M25 40 Q32 46 39 40" />
    </>
  ),
  Chacha: (
    <>
      <circle cx="20" cy="36" r="12" />
      {eyes(16, 24, 33)}
      <path d="M15 39 Q20 45 25 39 Z" />
      <path d="M32 39 L44 33 M44 26 L44 60" />
      <path d="M31 6 L61 5 L61 27 L31 28 Z" />
      <path className="fill-purple" d="M46 9 L47.5 12.5 L51 11.5 L49.5 15 L52 16.5 L47.5 17 L47 20 L45 20 L44.5 17 L40 16.5 L42.5 15 L41 11.5 L44.5 12.5 Z" />
      <text x="46" y="25.5" textAnchor="middle" fontSize="5.5">CANADA</text>
    </>
  ),
  "Sharma Ji": (
    <>
      <circle cx="21" cy="31" r="12" />
      <circle cx="16.5" cy="29" r="3.6" />
      <circle cx="25.5" cy="29" r="3.6" />
      <path d="M20 29 L22 29 M16 37 Q21 40 26 35" />
      <path d="M33 16 L60 14 L61 50 L34 52 Z" />
      <text x="47.5" y="35" textAnchor="middle" fontSize="8">100/100</text>
      <path d="M38 22 L55 21 M38 44 L55 43" />
    </>
  ),
  "Kaam Waali Didi": (
    <>
      <circle cx="30" cy="30" r="13" />
      <circle cx="25" cy="28" r="3" />
      <circle cx="35" cy="28" r="3" />
      <circle className="fill" cx="27" cy="28" r="1.4" />
      <circle className="fill" cx="37" cy="28" r="1.4" />
      <path d="M21 23 L28 22.5 M32 20 L39 23" />
      <path d="M26 37 Q31 38 35 35" />
      <circle className="fill-purple" cx="17" cy="31" r="2.6" />
      <circle className="fill-purple" cx="43" cy="31" r="2.6" />
      <path d="M17 33 C16 44 24 50 30 54 M43 33 C44 44 36 50 30 54 L30 61" />
    </>
  ),
  Rishtedaar: (
    <>
      <circle cx="19" cy="36" r="12" />
      {eyes(15, 23, 33)}
      <path d="M14 40 Q19 44 24 40" />
      <circle className="fill-orange" cx="40" cy="54" r="6" />
      <path d="M37 52 L37.5 52.5 M41 51 L41.5 51.5 M39 56 L39.5 56.5 M43 55 L43.5 55.5 M29 42 L36 50" />
      <path d="M28 5 L62 5 L62 24 L41 24 L34 31 L36 24 L28 24 Z" />
      <text x="45" y="17.5" textAnchor="middle" fontSize="6.8">shaadi kab?</text>
    </>
  ),
  Ex: (
    <>
      <path d="M32 54 C14 42 6 32 10 22 C14 12 26 12 32 22 C38 12 50 12 54 22 C58 32 50 42 32 54 Z" />
      <path d="M32 22 L27 30 L35 36 L28 44 L32 54" />
      <path d="M53 45 Q56 50 53 52 Q50 50 53 45 Z" />
    </>
  ),
  Boss: (
    <>
      <path d="M6 14 L42 14 L42 38 L6 38 Z" />
      <path d="M2 38 L46 38 L50 46 L-1 46 Z" />
      <path d="M11 32 L18 26 L25 30 L35 20" />
      <path d="M47 28 L59 28 L58 46 L48 46 Z" />
      <path d="M59 32 C64 32 64 40 58 40" />
      <path d="M51 24 C49 20 53 18 51 14 M55 24 C53 20 57 18 55 14" />
    </>
  ),
  Dadi: (
    <>
      <circle cx="32" cy="35" r="13" />
      <circle cx="32" cy="18" r="5" />
      <circle cx="26" cy="33" r="5" />
      <circle cx="38" cy="33" r="5" />
      <path d="M31 33 L33 33" />
      {eyes(26, 38, 33)}
      <path d="M27 42 Q32 46 37 42 M20 39 L22 40 M44 39 L42 40" />
    </>
  ),
  Teacher: (
    <>
      <circle cx="21" cy="36" r="12" />
      <path d="M14 31 L19 33 M23 33 L28 31" />
      {eyes(17, 25, 36)}
      <path d="M17 42 L25 42" />
      <path d="M33 38 L44 30" />
      <path d="M43 27 L50 22 L52 25 L45 30 Z" />
      <text x="45" y="14" textAnchor="middle" fontSize="9">silence!</text>
      <path d="M30 17 L60 16" />
    </>
  ),
  "Insta Commenter": (
    <>
      <path d="M17 3 L47 3 L47 61 L17 61 Z" />
      <path d="M28 7 L36 7" />
      <text x="32" y="22" textAnchor="middle" fontSize="7.5">bro</text>
      <text x="32" y="31" textAnchor="middle" fontSize="7.5">thinks...</text>
      <path d="M21 40 L43 40 M21 46 L37 46" />
      <path d="M32 56 C30 53 26 54 27 51 C28 49 31 50 32 52 C33 50 36 49 37 51 C38 54 34 53 32 56 Z" />
    </>
  ),
};

export const CharDoodle = ({ name }) => (
  <svg className="doodle" viewBox="0 0 64 64" aria-hidden="true">
    <g {...NS}>{DOODLES[name]}</g>
  </svg>
);

export const CharSticker = ({ name, tilt = 0, taped = false, className = "" }) => {
  const c = CHAR_COLOR[name];
  return (
    <span className={`sticker-card ${className}`} style={{ "--c": c, "--r": `${tilt}deg` }}>
      {taped && <Washi c={TAPE_FOR[c] || C.pink} r={tilt > 0 ? -6 : 5} />}
      <CharDoodle name={name} />
    </span>
  );
};
