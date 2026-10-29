import axios from "axios";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export const generate = (p) => axios.post(`${API}/generate`, p, { timeout: 120000 }).then((r) => r.data);
export const regenerate = (p) => axios.post(`${API}/regenerate`, p, { timeout: 120000 }).then((r) => r.data);

export const C = {
  marigold: "#FFB400", magenta: "#E4007C", teal: "#00A19A", lime: "#D4FF3A", blue: "#2F5BFF", tomato: "#FF3B2F",
  ink: "#0D0D0D", cream: "#FFF7E8", pink: "#FF3E9A", tangerine: "#FF7A1A", lilac: "#C9A7FF", cyan: "#6FE3FF",
};

export const CHARACTERS = ["Papa", "Mummy", "Dost", "Chacha", "Sharma Ji", "Kaam Waali Didi", "Rishtedaar", "Ex", "Boss", "Dadi", "Teacher", "Insta Commenter"];
export const SHORT = { "Kaam Waali Didi": "didi", "Insta Commenter": "insta wala" };
export const CHAR_COLOR = {
  Papa: C.blue, Mummy: C.pink, Dost: C.lime, Chacha: C.tangerine, "Sharma Ji": C.lilac, "Kaam Waali Didi": C.tomato,
  Rishtedaar: C.marigold, Ex: C.pink, Boss: C.blue, Dadi: C.lilac, Teacher: C.lime, "Insta Commenter": C.cyan,
};
export const TILT = { Papa: -4, Mummy: 3, Dost: -2, Chacha: 5, "Sharma Ji": -5, "Kaam Waali Didi": 2, Rishtedaar: -3, Ex: 4, Boss: -1, Dadi: 3, Teacher: -4, "Insta Commenter": 2 };
export const PICKS = ["shayar", "youtuber", "startup founder", "singer", "filmmaker", "stand-up comedian", "influencer", "artist", "gamer"];
export const PICK_COLORS = [C.magenta, C.blue, C.teal, C.lime];
export const VIBES = ["desi drama", "sarcasm", "meme", "trash talk"];
export const LANGS = ["hinglish", "zyada hindi", "zyada english"];
export const LEVELS = { 1: "pyaar se", 2: "thoda thoda", 3: "seedha seedha", 4: "full kir kir", 5: "lanka laga do 💀" };
export const LOADING_LINES = ["PAPA KO BATA RAHE HAIN...", "CHACHA CANADA SE CALL KAR RAHE HAIN...", "SHARMA JI REPORT CARD DHOOND RAHE HAIN...", "RISHTEDAAR GROUP PE FORWARD KAR RAHE HAIN..."];
export const FALLBACK = "rishtedaar abhi busy hain, dubara try kar";
export const DEFAULT_SETTINGS = { dream: "", characters: ["Papa", "Mummy", "Dost", "Chacha"], savage_level: 3, vibe: "desi drama", language: "hinglish" };

export const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");
export const REDUCED = typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
export const noDash = (s) => String(s).replace(/\s*[\u2014\u2013]\s*/g, ", ").replace(/^,\s*/, "").trim();
export const cleanReaction = (r) => ({ ...r, line: noDash(r.line), comeback: noDash(r.comeback) });

// background colour -> zig-zag + medallion colours
export const frameFor = (bg) => ({
  zz: bg === C.marigold ? C.magenta : C.marigold,
  med: bg === C.magenta || bg === C.pink ? C.teal : C.magenta,
});

export const splitHalf = (line) => {
  const w = line.split(" ");
  const k = Math.ceil(w.length / 2);
  return [w.slice(0, k), w.slice(k)];
};

export const parseLikes = (s) => {
  const m = String(s).match(/^([\d.]+)\s*([kKmM]?)/);
  if (!m) return 0;
  return parseFloat(m[1]) * ({ k: 1e3, m: 1e6 }[m[2].toLowerCase()] || 1);
};
export const fmtLikes = (n) => (n >= 1e6 ? `${(n / 1e6).toFixed(1)}m` : n >= 1e3 ? `${(n / 1e3).toFixed(1)}k` : `${Math.round(n)}`).replace(".0", "");

export const copyText = (r, revealed) =>
  `${r.character}: "${r.line}"${revealed ? `\nMera jawab: "${r.comeback}"` : ""}\nvia rabe gaiter`;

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
