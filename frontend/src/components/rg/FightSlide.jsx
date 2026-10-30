import { useEffect, useRef, useState } from "react";
import { C, CHAR_COLOR, FALLBACK, REDUCED, cleanFight, copyText, copyToClipboard, enemyHp, frameFor, hitAt, regenerate, roundLabel, slug } from "../../lib/rabe";
import { Face } from "./Faces";
import { Hud, Recap, ReplyCard, textSize } from "./FightParts";
import { Frame, MemeText, ProgressBars, Stamp } from "./Signature";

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

const Actions = ({ busy, copied, onDubara, onCopy, onShare, pills }) => (
  <p className={`slide-actions ${pills ? "pills" : ""}`}>
    <button type="button" onClick={onDubara} disabled={busy} data-testid="dubara-button">dubara</button>
    <span aria-hidden="true"> · </span>
    <button type="button" onClick={onCopy} data-testid="copy-button">copy</button>
    {copied && <span className="copied" data-testid="copied-label"> copied ✓</span>}
    <span aria-hidden="true"> · </span>
    <button type="button" onClick={onShare} data-testid="share-button">share</button>
  </p>
);

const CurrentRound = ({ round, label, i, live, refs, onPick }) => (
  <div className="cur" data-testid="current-round">
    <span className="sr-only round-label" key={`l${i}`} data-testid="round-label">{label}</span>
    <div className="say-bubble" key={`b${i}`}>
      <svg className="bubble-shake" viewBox="0 0 60 60" aria-hidden="true"><path d="M22 4 L14 22 M44 12 L26 30 M54 34 L32 40" stroke="#0D0D0D" strokeWidth="5" strokeLinecap="round" /></svg>
      <p className={`say-taunt ${textSize(round.taunt)}`} data-testid="taunt-text">{round.taunt}</p>
      <p className="chun" data-testid="chun-label">choose <mark className="hl">your answer</mark> <span className="point" aria-hidden="true">👇</span></p>
    </div>
    <div className="replies">
      {["smart", "savage"].map((k, j) => (
        <ReplyCard key={`${i}-${k}`} kind={k} text={round[k]} cardRef={refs[k]} delay={180 + j * 90} disabled={!!live} state={live ? (live.kind === k ? "chosen" : "gone") : ""} onPick={() => onPick(k)} />
      ))}
    </div>
  </div>
);

const NextButton = ({ nextName, isLast, onClick, btnRef, instant }) => (
  <button type="button" ref={btnRef} className={`next-pill ${instant ? "no-intro" : ""}`} onClick={onClick} data-primary data-testid="next-button">
    {isLast ? "RESULT DEKH 🏆 →" : (
      <>
        AGLA: <Face name={nextName} size={44} className="next-face" decorative /> {nextName.replace("Kaam Waali ", "").replace("Insta Commenter", "Insta wala").toUpperCase()} →
      </>
    )}
  </button>
);

export default function FightSlide({ fight, picks, onPick, index, total, settings, zz, isLast, nextName, onNext, onUpdate, onShare, onKo, roundBase = 0, roundTotal = 0 }) {
  const bg = CHAR_COLOR[fight.character];
  const frame = frameFor(bg);
  const n = fight.rounds.length;
  const lose = fight.outcome === "lose";
  const [live, setLive] = useState(null);
  const [fin, setFin] = useState(picks.length >= n ? 9 : 0);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [copied, setCopied] = useState(false);
  const timers = useRef([]);
  const faceRef = useRef(null);
  const refs = { smart: useRef(null), savage: useRef(null) };
  const nextRef = useRef(null);
  useEffect(() => () => timers.current.forEach(clearTimeout), []);

  const later = (ms, f) => timers.current.push(setTimeout(f, T(ms)));
  const shown = live ? live.i : picks.length;
  const done = shown >= n;

  const pick = (kind) => {
    const i = picks.length;
    if (live || i >= n) return;
    const last = i === n - 1;
    flyTo(refs[kind].current, faceRef.current);
    onPick(kind);
    setLive({ i, kind, stage: "throw", last });
    later(420, () => setLive((l) => l && { ...l, stage: last && lose ? "dodge" : "hit" }));
    later(1150, () => {
      setLive(null);
      if (!last) return;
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
      const f = await regenerate({ ...settings, character: fight.character, outcome, rounds: n });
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

  const hitsSoFar = live?.stage === "throw" ? picks.slice(0, -1) : picks;
  const enemy = enemyHp(fight, hitsSoFar);
  const user = done && lose && fin >= 2 ? 0 : 100 - 10 * Math.min(n, shown + 1);
  const name = fight.character.toUpperCase();
  const instant = fin === 9;
  const shake = !instant && ((!lose && fin === 1) || (lose && fin === 2));
  const ended = done && fin >= 3;
  const dmg = live?.stage === "hit" ? hitAt(fight, picks, live.i) : 0;
  const big = live?.stage === "hit" && live.last && live.kind === "savage";
  useEffect(() => {
    onKo?.(ended);
    if (ended && !instant) nextRef.current?.focus({ preventScroll: true });
  }, [ended]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <section className={`slide fight-slide fight2 ${shake ? "shake-screen" : ""} ${shown > 0 ? "later" : ""} ${done ? "ko-mode" : ""}`} data-testid={`slide-${slug(fight.character)}`}>
      <Frame zz={C.magenta} size={zz} />
      <div className="slide-inner">
        <Hud name={name} enemy={enemy} user={user} pos={roundBase + Math.min(shown, n - 1) + 1} count={roundTotal}>
          {!done && <span key={`u${shown}`} className="pixel dmg dmg-user" aria-hidden="true">-10</span>}
          {dmg > 0 && <span key={`e${live.i}`} className="pixel dmg dmg-enemy" data-testid="damage-pop">-{dmg}</span>}
          {live?.stage === "dodge" && <span className="pixel dmg dmg-enemy dodge-label" data-testid="dodge-label">DODGE!</span>}
          {done && !lose && fin >= 1 && <span className={`pixel ko ${instant ? "no-anim" : ""}`} data-testid="ko-label">K.O.!</span>}
          {done && lose && fin >= 2 && <span className={`pixel ko ko-user ${instant ? "no-anim" : ""}`} data-testid="ko-label">K.O.!</span>}
        </Hud>
        <div className="lc">
          <div className={`f2-char ${live?.stage === "hit" ? (big ? "hit big" : "hit") : ""} ${live?.stage === "dodge" ? "dodge" : ""} ${done && fin >= 1 && !lose ? "is-ko" : ""}`} ref={faceRef}>
            <Face name={fight.character} expr={done && fin >= 1 && !lose ? "ko" : "taunt"} shake />
            {ended && (
              <Stamp rot={-8} className={`bolti ${lose ? "bolti-lose" : ""} ${instant ? "no-anim" : ""}`} data-testid="bolti-stamp">
                {lose ? "TERI BOLTI BAND! 😭" : "BOLTI BAND!"}
              </Stamp>
            )}
          </div>
        </div>
        <div className="rc">
          {busy ? (
            <MemeText as="p" className="cur-taunt t-md busy-line" data-testid="busy-line">RUKO ZARA...</MemeText>
          ) : (
            <>
              {done && <Recap fight={fight} picks={picks} upto={n} counter={lose && fin >= 1} title />}
              {!done && shown > 0 && <PrevChip kind={picks[0]} text={fight.rounds[0][picks[0]]} hit={hitAt(fight, picks, 0)} />}
              {!done && <CurrentRound round={fight.rounds[shown]} label={roundLabel(n, shown)} i={shown} live={live} refs={refs} onPick={pick} />}
            </>
          )}
          {done && (
            <div className="ko-actions">
              {ended && (
                <div className="end-btns">
                  {lose ? (
                    <>
                      <button type="button" ref={nextRef} className={`next-pill ${instant ? "no-intro" : ""}`} onClick={() => redo("win")} disabled={busy} data-primary data-testid="rematch-button">REMATCH 🔁</button>
                      <button type="button" className="next-pill secondary" onClick={onNext} data-testid="next-button">{isLast ? "RESULT DEKH 🏆 →" : "AGLA KAUN? →"}</button>
                    </>
                  ) : (
                    <NextButton nextName={nextName} isLast={isLast} onClick={onNext} btnRef={nextRef} instant={instant} />
                  )}
                </div>
              )}
              <Actions pills busy={busy} copied={copied} onDubara={() => redo(fight.outcome)} onCopy={copy} onShare={onShare} />
              {msg && <p className="slide-msg" role="alert">{msg}</p>}
            </div>
          )}
          {!done && msg && <p className="slide-msg" role="alert">{msg}</p>}
        </div>
      </div>
    </section>
  );
}

const PrevChip = ({ kind, text, hit }) => (
  <p className={`prev-chip ${kind}`} data-testid="prev-round-chip">
    <b className="pixel">R1</b>
    <span>TU: {text}</span>
    <b className="pixel prev-hit">-{hit}</b>
  </p>
);

export const WaitSlide = ({ character, index, total, zz }) => {
  const bg = CHAR_COLOR[character];
  const f = frameFor(bg);
  return (
    <section className="slide wait-slide" style={{ background: bg }} data-testid={`wait-${slug(character)}`}>
      <Frame zz={f.zz} size={zz} />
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
