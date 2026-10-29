import { useEffect, useRef, useState } from "react";
import { C, CHAR_COLOR, DMG, FALLBACK, REDUCED, ROUND_LABELS, cleanFight, copyText, copyToClipboard, enemyHp, frameFor, regenerate, slug } from "../../lib/rabe";
import { Face } from "./Faces";
import { FightLog, Hud, ReplyCard, textSize } from "./FightParts";
import { Frame, MemeText, Pill, ProgressBars, Stamp } from "./Signature";

const T = (ms) => (REDUCED ? 0 : ms);

const flyTo = (card, face) => {
  if (!card || !face || REDUCED) return;
  const a = card.getBoundingClientRect();
  const b = face.getBoundingClientRect();
  const dx = b.left + b.width / 2 - (a.left + a.width / 2);
  const dy = b.top + b.height / 2 - (a.top + a.height / 2);
  card.animate(
    [{ transform: "none", opacity: 1 }, { transform: `translate(${dx}px, ${dy}px) scale(0.25) rotate(-24deg)`, opacity: 0.9 }],
    { duration: 420, easing: "cubic-bezier(.5,0,.8,.4)", fill: "forwards" },
  );
};

const Actions = ({ busy, copied, onDubara, onCopy, onShare }) => (
  <p className="slide-actions">
    <button type="button" onClick={onDubara} disabled={busy} data-testid="dubara-button">dubara</button>
    <span aria-hidden="true"> · </span>
    <button type="button" onClick={onCopy} data-testid="copy-button">copy</button>
    {copied && <span className="copied" data-testid="copied-label"> copied ✓</span>}
    <span aria-hidden="true"> · </span>
    <button type="button" onClick={onShare} data-testid="share-button">share</button>
  </p>
);

const CurrentRound = ({ round, i, live, refs, onPick }) => (
  <div className="cur" data-testid="current-round">
    <span className="pixel round-label" key={`l${i}`} data-testid="round-label">{ROUND_LABELS[i]}</span>
    <MemeText as="p" className={`cur-taunt ${textSize(round.taunt)}`} key={`t${i}`} data-testid="taunt-text">{round.taunt}</MemeText>
    <p className="chun" data-testid="chun-label">tera jawab chun 👇</p>
    <div className="replies">
      {["smart", "savage"].map((k, j) => (
        <ReplyCard
          key={`${i}-${k}`}
          kind={k}
          text={round[k]}
          cardRef={refs[k]}
          delay={180 + j * 90}
          disabled={!!live}
          state={live ? (live.kind === k ? "chosen" : "gone") : ""}
          onPick={() => onPick(k)}
        />
      ))}
    </div>
  </div>
);

export default function FightSlide({ fight, picks, onPick, index, total, settings, zz, isLast, onNext, onUpdate, onShare }) {
  const bg = CHAR_COLOR[fight.character];
  const frame = frameFor(bg);
  const lose = fight.outcome === "lose";
  const [live, setLive] = useState(null);
  const [fin, setFin] = useState(picks.length >= 3 ? 9 : 0);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [copied, setCopied] = useState(false);
  const timers = useRef([]);
  const faceRef = useRef(null);
  const logRef = useRef(null);
  const refs = { smart: useRef(null), savage: useRef(null) };
  useEffect(() => () => timers.current.forEach(clearTimeout), []);

  const later = (ms, f) => timers.current.push(setTimeout(f, T(ms)));
  const shown = live ? live.i : picks.length;
  const done = shown >= 3;
  useEffect(() => {
    if (logRef.current) logRef.current.scrollTop = logRef.current.scrollHeight;
  }, [shown, fin]);

  const pick = (kind) => {
    const i = picks.length;
    if (live || i >= 3) return;
    flyTo(refs[kind].current, faceRef.current);
    onPick(kind);
    setLive({ i, kind, stage: "throw" });
    later(420, () => setLive((l) => l && { ...l, stage: i === 2 && lose ? "dodge" : "hit" }));
    later(1150, () => {
      setLive(null);
      if (i !== 2) return;
      setFin(1);
      if (lose) {
        later(900, () => setFin(2));
        later(1500, () => setFin(3));
      } else later(450, () => setFin(3));
    });
  };

  const redo = async (outcome) => {
    setBusy(true);
    setMsg("");
    try {
      const f = await regenerate({ ...settings, character: fight.character, outcome });
      onUpdate(cleanFight(f));
    } catch {
      setMsg(FALLBACK);
      setBusy(false);
    }
  };
  const copy = async () => {
    await copyToClipboard(copyText(fight, picks));
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  const hits = live?.stage === "throw" ? picks.slice(0, -1) : picks;
  const enemy = enemyHp(fight, hits);
  const user = done && lose && fin >= 2 ? 0 : 100 - 10 * Math.min(3, shown + 1);
  const name = fight.character.toUpperCase();
  const instant = fin === 9;
  const shake = !instant && ((!lose && fin === 1) || (lose && fin === 2));
  const ended = done && fin >= 3;

  return (
    <section className={`slide fight-slide ${shake ? "shake-screen" : ""} ${shown > 0 ? "later" : ""}`} style={{ background: bg }} data-testid={`slide-${slug(fight.character)}`}>
      <Frame zz={frame.zz} med={frame.med} size={zz} />
      <div className="slide-inner">
        <ProgressBars total={total} current={index} />
        <Hud name={name} enemy={enemy} user={user}>
          {!done && <span key={`u${shown}`} className="pixel dmg dmg-user" aria-hidden="true">-10</span>}
          {live?.stage === "hit" && <span key={`e${live.i}`} className="pixel dmg dmg-enemy" data-testid="damage-pop">-{DMG[live.kind]}</span>}
          {live?.stage === "dodge" && <span className="pixel dmg dmg-enemy dodge-label" data-testid="dodge-label">DODGE!</span>}
          {done && !lose && fin >= 1 && <span className={`pixel ko ${instant ? "no-anim" : ""}`} data-testid="ko-label">K.O.!</span>}
          {done && lose && fin >= 2 && <span className={`pixel ko ko-user ${instant ? "no-anim" : ""}`} data-testid="ko-label">K.O.!</span>}
        </Hud>
        <div className="lc">
          <div className={`slide-face ${shown > 0 ? "small" : ""} ${live?.stage === "hit" ? "hit" : ""} ${live?.stage === "dodge" ? "dodge" : ""}`} ref={faceRef}>
            <Face name={fight.character} />
          </div>
          <h2 className="kahe" data-testid="kahe-header">~ {name} KAHE ~</h2>
        </div>
        <div className="rc">
          {busy ? (
            <MemeText as="p" className="cur-taunt t-md busy-line" data-testid="busy-line">RUKO ZARA...</MemeText>
          ) : (
            <>
              <FightLog fight={fight} picks={picks} upto={done ? 3 : shown} counter={done && lose && fin >= 1} logRef={logRef} />
              {!done && <CurrentRound round={fight.rounds[shown]} i={shown} live={live} refs={refs} onPick={pick} />}
              {ended && (
                <Stamp rot={10} className={`bolti ${lose ? "bolti-lose" : ""} ${instant ? "no-anim" : ""}`} data-testid="bolti-stamp">
                  {lose ? "TERI BOLTI BAND! 😭" : "BOLTI BAND!"}
                </Stamp>
              )}
            </>
          )}
          <Actions busy={busy || !!live} copied={copied} onDubara={() => redo(fight.outcome)} onCopy={copy} onShare={onShare} />
          {msg && <p className="slide-msg" role="alert">{msg}</p>}
          {ended && (
            <div className="end-btns">
              {lose && <Pill variant="cream" className="pill-xl" onClick={() => redo("win")} disabled={busy} data-testid="rematch-button">REMATCH 🔁</Pill>}
              <Pill className="pill-xl" onClick={onNext} data-testid="next-button">{isLast ? "RESULT DEKH →" : "AGLA KAUN? →"}</Pill>
            </div>
          )}
        </div>
      </div>
    </section>
  );
}

export const WaitSlide = ({ character, index, total, zz }) => {
  const bg = CHAR_COLOR[character];
  const f = frameFor(bg);
  return (
    <section className="slide wait-slide" style={{ background: bg }} data-testid={`wait-${slug(character)}`}>
      <Frame zz={f.zz} med={f.med} size={zz} />
      <div className="slide-inner">
        <ProgressBars total={total} current={index} />
        <div className="wait-body" aria-live="polite">
          <div className="wait-face"><Face name={character} /></div>
          <MemeText as="p" className="wait-line">{character.toUpperCase()} abhi soch rahe hain...</MemeText>
          <span className="pixel wait-pixel" style={{ color: C.cream }}>WAIT...</span>
        </div>
      </div>
    </section>
  );
};
