import { useLayoutEffect, useRef } from "react";

const canvas = document.createElement("canvas").getContext("2d");

const useAutoFit = (ref, value) => {
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return undefined;
    const fit = () => {
      el.style.fontSize = "";
      el.style.height = "auto";
      const cs = getComputedStyle(el);
      const base = parseFloat(cs.fontSize);
      const min = window.innerWidth >= 1200 ? 40 : 28;
      canvas.font = `400 ${base}px "Bowlby One"`;
      const w = canvas.measureText(value.toLowerCase()).width + 10;
      const avail = el.clientWidth;
      if (w > avail) el.style.fontSize = `${Math.max(min, Math.floor((base * avail) / w))}px`;
      el.style.height = `${el.scrollHeight + parseFloat(cs.borderTopWidth) + parseFloat(cs.borderBottomWidth)}px`;
    };
    fit();
    document.fonts.ready.then(fit);
    window.addEventListener("resize", fit);
    return () => window.removeEventListener("resize", fit);
  }, [ref, value]);
};

export const DreamInput = ({ value, onChange, slap, nudge, inputRef }) => {
  const own = useRef(null);
  const ref = inputRef || own;
  useAutoFit(ref, value);
  return (
    <label className="dream" data-testid="dream-field">
      <span className="dream-word">MUJHE</span>
      <textarea
        ref={ref}
        rows={1}
        className={`dream-input ${slap ? "slap" : ""} ${nudge ? "nudge" : ""}`}
        data-testid="dream-input"
        aria-label="mujhe kya banna hai"
        value={value}
        maxLength={40}
        autoComplete="off"
        spellCheck={false}
        enterKeyHint="go"
        onChange={(e) => onChange(e.target.value.replace(/\n/g, " "))}
        onKeyDown={(e) => {
          if (e.key === "Enter") {
            e.preventDefault();
            e.currentTarget.form?.requestSubmit();
          }
        }}
        onFocus={(e) => {
          const el = e.target;
          setTimeout(() => el.scrollIntoView({ block: "center", behavior: "smooth" }), 350);
        }}
      />
      <span className="dream-word">BANNA HAI</span>
    </label>
  );
};
