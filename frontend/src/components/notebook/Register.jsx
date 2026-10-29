import { useRef, useState } from "react";
import { REDUCED, cleanReaction, regenerate } from "../../lib/rabe";
import { shareCard } from "../../lib/share";
import { Entry } from "./Entry";
import { StampTick, Writing } from "./Marks";
import { ShareCard } from "./ShareCard";

const BottomActions = ({ onNew, onRegenAll, onShare }) => (
  <p className="row bottom-actions">
    <button type="button" className="link tap" onClick={onNew} data-testid="naya-panna-button">naya panna</button>
    <span className="sep"> / </span>
    <button type="button" className="link tap" onClick={onRegenAll} data-testid="aur-tippadi-button">aur tippadi</button>
    <span className="sep"> / </span>
    <button type="button" className="link tap" onClick={onShare} data-testid="photo-kheencho-button">photo kheencho</button>
  </p>
);

export default function Register({ result, panna, busyAll, allError, onNew, onRegenAll }) {
  const [entries, setEntries] = useState(() => result.reactions.map((r) => ({ ...r, cut: false, retype: false, busy: false, err: false })));
  const [revealIdx, setRevealIdx] = useState(REDUCED ? result.reactions.length : 0);
  const [shareNote, setShareNote] = useState("");
  const cardRef = useRef(null);
  const done = revealIdx >= entries.length;

  const patch = (i, p) => setEntries((es) => es.map((e, j) => (j === i ? { ...e, ...p } : e)));
  const onTyped = (i, wasRetype) => {
    if (wasRetype) patch(i, { retype: false });
    else setTimeout(() => setRevealIdx((x) => Math.max(x, i + 1)), 350);
  };
  const regenOne = async (i) => {
    patch(i, { busy: true, err: false });
    try {
      const d = cleanReaction(await regenerate({ ...result.settings, character: entries[i].character }));
      patch(i, { line: d.line, comeback: d.comeback, cut: false, busy: false, retype: true });
    } catch {
      patch(i, { busy: false, err: true });
    }
  };
  const share = async () => {
    setShareNote("ruk, photo kheench raha hu...");
    try {
      const r = await shareCard(cardRef.current, result.settings.dream);
      setShareNote(r === "aborted" ? "" : "photo ready ✓");
    } catch {
      setShareNote("photo nahi aayi, dubara try kar");
    }
  };

  return (
    <div className="register" data-testid="register">
      <p className="row" data-testid="register-dream">Sapna: {result.settings.dream}</p>
      <div className="gap" />
      {entries.slice(0, revealIdx + 1).map((e, i) => (
        <Entry key={e.character} e={e} i={i} typing={i === revealIdx || e.retype} onTyped={onTyped} onCut={(k) => patch(k, { cut: true })} onRegen={regenOne} />
      ))}
      <div className="stamp-row">
        {done && <div className="stamp" data-testid="noted-stamp">NOTED <StampTick /></div>}
      </div>
      <BottomActions onNew={onNew} onRegenAll={onRegenAll} onShare={share} />
      {busyAll ? <Writing text="ruk, naye taane likh raha hu..." testId="regen-all-loading" /> : <p className="row" data-testid="register-note">{allError || shareNote}</p>}
      <ShareCard ref={cardRef} dream={result.settings.dream} entries={entries} panna={panna} />
    </div>
  );
}
