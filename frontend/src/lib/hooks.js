import { useEffect, useRef, useState } from "react";
import { REDUCED } from "./rabe";

const ruleFor = (w) => (w >= 1200 ? 48 : w >= 768 ? 36 : 32);

export function useViewport() {
  const read = () => ({ w: window.innerWidth, h: window.innerHeight });
  const [s, setS] = useState(read);
  useEffect(() => {
    const f = () => setS(read());
    window.addEventListener("resize", f);
    return () => window.removeEventListener("resize", f);
  }, []);
  const rule = ruleFor(s.w);
  const isSpread = s.w >= 1200;
  const band = rule * (isSpread ? 6 : 5.5);
  const minRows = Math.max(8, Math.floor((s.h - band - rule * 0.5) / rule));
  return { ...s, rule, minRows, isSpread };
}

export function useTypewriter(text, active, onDone, delay = 0) {
  const [n, setN] = useState(active && !REDUCED ? 0 : text.length);
  const done = useRef(onDone);
  done.current = onDone;
  useEffect(() => {
    if (!active) {
      setN(text.length);
      return undefined;
    }
    if (REDUCED) {
      setN(text.length);
      done.current?.();
      return undefined;
    }
    setN(0);
    let i = 0;
    let iv;
    const t = setTimeout(() => {
      iv = setInterval(() => {
        i += 1;
        setN(i);
        if (i >= text.length) {
          clearInterval(iv);
          done.current?.();
        }
      }, 25);
    }, delay);
    return () => {
      clearTimeout(t);
      clearInterval(iv);
    };
  }, [text, active, delay]);
  return text.slice(0, n);
}
