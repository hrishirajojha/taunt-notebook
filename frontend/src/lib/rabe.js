import axios from "axios";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export const createSession = (p) => axios.post(`${API}/session`, p, { timeout: 15000 }).then((r) => r.data);
export const fetchFight = (p) => axios.post(`${API}/fight`, p, { timeout: 17000 }).then((r) => r.data);
export const errorCode = (e) => e?.response?.data?.detail?.code || (e?.code === "ECONNABORTED" ? "CLIENT_TIMEOUT" : e?.response ? `HTTP_${e.response.status}` : "NETWORK");
export const regenerate = (p) => axios.post(`${API}/regenerate`, p, { timeout: 90000 }).then((r) => r.data);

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
export const MAX_CHARS = 4;
export const LEVELS = { 1: "pyaar se", 2: "thoda tadka", 3: "seedha seedha", 4: "full kir kir", 5: "lanka laga do 💀" };
export const VIBE_COLORS = { "desi drama": [C.magenta, C.cream], sarcasm: [C.blue, C.cream], meme: [C.lime, C.ink], "trash talk": [C.teal, C.cream] };
export const LANG_COLORS = { hinglish: [C.tangerine, C.ink], "zyada hindi": [C.lilac, C.ink], "zyada english": [C.cyan, C.ink] };
export const LOADING_LINES = [
  ["Papa", "papa ko bata rahe hain..."], ["Chacha", "chacha canada se call kar rahe hain..."], ["Sharma Ji", "sharma ji report card dhoond rahe hain..."],
  ["Rishtedaar", "rishtedaar group pe forward kar rahe hain..."], ["Mummy", "mummy chappal dhoond rahi hain..."], ["Dadi", "dadi ne chasma lagaya..."],
  ["Boss", "boss ne meeting bula li..."], ["Ex", "ex ne story dekh li 👀"], ["Dost", "dost screenshot le raha hai..."],
  ["Teacher", "teacher register khol rahi hain..."], ["Kaam Waali Didi", "didi ne earphone nikaal diye..."], ["Insta Commenter", "insta commenter typing..."],
];
export const DMG = { smart: 40, savage: 55 };
export const roundLabel = (n, i) => (n === 1 ? "EK HI VAAR" : i === n - 1 ? "AAKHRI VAAR" : "ROUND 1");
export const FALLBACK = "rishtedaar abhi busy hain, dubara try kar";
export const DEFAULT_SETTINGS = { dream: "", characters: ["Papa", "Mummy", "Dost", "Chacha"], savage_level: 3, vibe: "desi drama", language: "hinglish" };

export const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");
export const REDUCED = typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
export const noDash = (s) => String(s).replace(/\s*[\u2014\u2013]\s*/g, ", ").replace(/^,\s*/, "").trim();
export const cleanFight = (f) => ({
  ...f,
  counter: f.counter ? noDash(f.counter) : null,
  rounds: f.rounds.map((r) => ({ taunt: noDash(r.taunt), smart: noDash(r.smart), savage: noDash(r.savage) })),
});
export const shuffle = (a) => a.map((x) => [Math.random(), x]).sort((p, q) => p[0] - q[0]).map((x) => x[1]);

export const frameFor = (bg) => ({ zz: bg === C.marigold ? C.magenta : C.marigold });

export const fightDone = (fight, picks) => picks.length >= fight.rounds.length;
const hits = (fight, picks) => {
  const n = fight.rounds.length;
  let hp = 100;
  return picks.map((k, i) => {
    const d = i < n - 1 ? DMG[k] : fight.outcome === "lose" ? 0 : hp;
    hp -= d;
    return d;
  });
};
export const hitAt = (fight, picks, i) => hits(fight, picks)[i];
export const damageOf = (fight, picks) => hits(fight, picks).reduce((n, d) => n + d, 0);
export const enemyHp = (fight, picks) => (fightDone(fight, picks) && fight.outcome === "lose" ? 15 : 100 - damageOf(fight, picks));
export const mostSavage = (fights, level) =>
  fights.reduce((best, f) => {
    const score = Math.max(...f.rounds.map((r) => r.taunt.length)) * level;
    return score > best.score ? { name: f.character, score } : best;
  }, { name: fights[0]?.character, score: -1 }).name;

export const copyText = (fight, picks) => {
  const name = fight.character;
  const lines = [];
  fight.rounds.slice(0, Math.min(fight.rounds.length, picks.length + 1)).forEach((r, i) => {
    lines.push(`${name}: "${r.taunt}"`);
    if (picks[i]) lines.push(`Main: "${r[picks[i]]}"`);
  });
  if (fightDone(fight, picks)) {
    if (fight.outcome === "lose") lines.push(`${name}: "${fight.counter}"`, "TERI BOLTI BAND!");
    else lines.push("BOLTI BAND!");
  }
  lines.push("via rabe gaiter");
  return noDash(lines.join("\n")).replace(/[\u2014\u2013]/g, ",");
};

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
