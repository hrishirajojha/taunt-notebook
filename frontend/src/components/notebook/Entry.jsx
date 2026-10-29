import { useState } from "react";
import { C, CHAR_COLOR, FALLBACK, TAPE_FOR, asComeback, copyText, copyToClipboard, slug, splitHalf } from "../../lib/rabe";
import { useTypewriter } from "../../lib/hooks";
import { Hl, Washi } from "./Marks";
import { CharSticker } from "./Characters";

const ComebackNote = ({ text, id, color, i }) => {
  const typed = useTypewriter(text, true, null, 550);
  return (
    <div className="cb-note" style={{ "--c": color, "--r": `${i % 2 ? 1.6 : -1.4}deg` }} data-testid={`comeback-note-${id}`}>
      <Washi c={TAPE_FOR[color] || C.pink} r={i % 2 ? 4 : -4} />
      <p className="comeback" data-testid={`comeback-${id}`}>
        {typed}
        <span className="ghost">{text.slice(typed.length)}</span>
      </p>
    </div>
  );
};

const Actions = ({ e, id, onCut, onRegen }) => {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    await copyToClipboard(copyText(e));
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };
  return (
    <p className="actions">
      {!e.cut && <button type="button" className="act act-red tap" onClick={onCut} data-testid={`kaat-do-${id}`}>kaat do</button>}
      <button type="button" className="act tap" onClick={onRegen} data-testid={`dubara-${id}`}>dubara</button>
      <span className="copy-wrap">
        <button type="button" className="act tap" onClick={copy} data-testid={`copy-${id}`}>copy</button>
        {copied && <span className="copied" data-testid={`copied-${id}`}> copied ✓</span>}
      </span>
      {e.err && <span className="small" data-testid={`entry-error-${id}`}>{FALLBACK}</span>}
    </p>
  );
};

export const Entry = ({ e, i, typing, onTyped, onCut, onRegen }) => {
  const id = slug(e.character);
  const color = CHAR_COLOR[e.character];
  const retype = e.retype;
  const typed = useTypewriter(e.line, typing, () => onTyped(i, retype));
  const [a, b] = splitHalf(e.line);
  return (
    <div className="entry" data-testid={`entry-${id}`}>
      <div className="entry-mark" data-testid={`entry-sticker-${id}`}><CharSticker name={e.character} tilt={i % 2 ? 4 : -4} /></div>
      <div className="entry-body">
        <p className="entry-line" data-testid={`entry-line-${id}`}>
          <Hl c={color} testId={`entry-name-${id}`}>{e.character}:</Hl>{" "}
          {e.busy ? (
            <span className="faint">ruk, soch rahe hain...</span>
          ) : typing ? (
            typed
          ) : (
            <>
              {a}{b && " "}
              <span className={e.cut ? "strike" : ""} data-testid={`strike-${id}`}>{b}</span>
            </>
          )}
        </p>
        {e.cut && !e.busy && <ComebackNote text={asComeback(e.comeback)} id={id} color={color} i={i} />}
        {!typing && !e.busy && <Actions e={e} id={id} onCut={() => onCut(i)} onRegen={() => onRegen(i)} />}
      </div>
    </div>
  );
};
