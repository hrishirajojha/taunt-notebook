import axios from "axios";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export const generate = (p) => axios.post(`${API}/generate`, p, { timeout: 120000 }).then((r) => r.data);
export const regenerate = (p) => axios.post(`${API}/regenerate`, p, { timeout: 120000 }).then((r) => r.data);

export const C = { yellow: "#FFF04D", pink: "#FF5FB8", green: "#7DFF6A", orange: "#FFA53D", cyan: "#6FE3FF", purple: "#7B3FE4", red: "#D2261E", ink: "#1F3A93" };
export const CHARACTERS = ["Papa", "Mummy", "Dost", "Chacha", "Sharma Ji", "Kaam Waali Didi", "Rishtedaar", "Ex", "Boss", "Dadi", "Teacher", "Insta Commenter"];
export const CHAR_COLOR = {
  Papa: C.yellow, Mummy: C.pink, Dost: C.green, Chacha: C.orange, "Sharma Ji": C.cyan, "Kaam Waali Didi": C.yellow,
  Rishtedaar: C.green, Ex: C.pink, Boss: C.orange, Dadi: C.cyan, Teacher: C.yellow, "Insta Commenter": C.pink,
};
export const TAPE_FOR = { [C.yellow]: C.pink, [C.pink]: C.cyan, [C.green]: C.pink, [C.orange]: C.cyan, [C.cyan]: C.pink };
export const PALETTE = [C.yellow, C.pink, C.green, C.orange, C.cyan];
export const TILT = [-3, 2.5, -1.5, 3.5, -4, 1.5, 3, -2.5, 4, -2, 1, -3.5];
export const PICKS = ["shayar", "youtuber", "startup founder", "singer", "filmmaker", "stand-up comedian", "influencer", "artist", "gamer"];
export const LANGS = ["hinglish", "zyada hindi", "zyada english"];
export const VIBES = ["desi drama", "dry sarcasm", "filmy", "passive aggressive"];
export const LANG_COLOR = [C.yellow, C.green, C.cyan];
export const VIBE_COLOR = [C.pink, C.orange, C.green, C.cyan];
export const SAVAGE = { 1: "pyaar se", 2: "halka sa", 3: "seedha seedha", 4: "tez mirchi", 5: "lanka laga do" };
export const MARGIN_NAMES = { "Kaam Waali Didi": "Didi", Rishtedaar: "Rishte-daar", "Insta Commenter": "Insta wala" };
export const FALLBACK = "rishtedaar abhi busy hain, dubara try kar";
export const DEFAULT_FORM = { dream: "", characters: ["Papa", "Mummy", "Dost", "Chacha"], savage_level: 3, language: "hinglish", vibe: "desi drama" };
export const EXAMPLE = [
  { character: "Dost", line: "Ae majnu, kaun kaat ke gayi re tera ab?" },
  { character: "Papa", line: "Ye sab toh theek hai, par paisa?" },
  { character: "Chacha", line: "Arey mera beta toh Canada jaa raha hai higher studies ke liye, hahaha." },
  { character: "Kaam Waali Didi", line: "Mere liye likh raha hai na tu?" },
];

export const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");
export const REDUCED = typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
export const today = () => new Date().toLocaleDateString("en-GB", { day: "2-digit", month: "2-digit", year: "2-digit" });

export const splitHalf = (line) => {
  const w = line.split(" ");
  const k = Math.ceil(w.length / 2);
  return [w.slice(0, k).join(" "), w.slice(k).join(" ")];
};

export const asComeback = (c) => (c.startsWith("...") || c.startsWith("…") ? c : `...${c}`);
export const noDash = (s) => s.replace(/\s*[\u2014\u2013]\s*/g, ", ").replace(/^,\s*/, "").trim();
export const cleanReaction = (r) => ({ ...r, line: noDash(r.line), comeback: noDash(r.comeback) });

export const copyText = (e) =>
  `${e.character}: "${e.line}"${e.cut ? `\nMera jawab: "${asComeback(e.comeback)}"` : ""}\nvia rabe gaiter`;

export async function copyToClipboard(text) {
  try {
    await navigator.clipboard.writeText(text);
  } catch {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    ta.remove();
  }
}
