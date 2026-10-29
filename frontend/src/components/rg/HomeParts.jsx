import { C, PICKS, PICK_COLORS, VIBES, slug } from "../../lib/rabe";
import { Sticker } from "./Signature";

export { Title } from "./Title";

export const QuickPicks = ({ onPick }) => (
  <div className="qp" data-testid="quick-picks">
    {PICKS.map((p, i) => (
      <button key={p} type="button" className="qp-pill" style={{ "--bg": PICK_COLORS[i % 4], "--fg": PICK_COLORS[i % 4] === C.lime ? C.ink : "#fff" }} onClick={() => onPick(p)} data-testid={`pick-${slug(p)}`}>
        {p}
      </button>
    ))}
  </div>
);

export const FormAlert = ({ text, testId }) => (
  <div className="form-alert" role="alert" data-testid={testId}>
    <svg className="fa-arrow" viewBox="0 0 60 70" aria-hidden="true">
      <path d="M38 66 C 18 56, 14 36, 26 10" fill="none" stroke={C.ink} strokeWidth="5" strokeLinecap="round" />
      <path d="M12 20 L26 6 L36 24" fill="none" stroke={C.ink} strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
    <span className="stk fa-stk" style={{ "--bg": C.magenta, "--rot": "-4deg" }}>{text}</span>
  </div>
);

export const PillGroup = ({ label, name, options, colors, value, onChange }) => (
  <div className="pg" role="radiogroup" aria-label={label}>
    <span className="h-label pg-label">{label} <span className="hint">(ek chun)</span></span>
    <div className="pg-row">
      {options.map((o) => {
        const sel = value === o;
        return (
          <button key={o} type="button" role="radio" aria-checked={sel} className={`pg-pill ${sel ? "sel" : ""}`} style={{ "--c": colors[o][0], "--fg": colors[o][1] }} onClick={() => onChange(o)} data-testid={`${name}-${slug(o)}`}>
            <span key={sel ? "s" : "u"} className="pg-in">{sel && <span aria-hidden="true">✓ </span>}{o}</span>
          </button>
        );
      })}
    </div>
  </div>
);

export const HomeFooter = () => (
  <p className="home-footer" data-testid="home-footer">
    made by <a href="https://www.instagram.com/iamparitoshanand/" target="_blank" rel="noopener noreferrer" data-testid="footer-instagram">paritosh</a>
    {" · "}built with <a href="https://emergent.sh" target="_blank" rel="noopener noreferrer" data-testid="footer-emergent">emergent</a>
  </p>
);

export { VIBES };
