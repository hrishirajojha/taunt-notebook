import { C, CHAR_COLOR, enemyHp, fightDone, frameFor } from "../../lib/rabe";
import { Face } from "./Faces";
import { Frame, HealthBar, MemeText, Stamp, Sticker } from "./Signature";

const KIND_LABEL = { smart: "smart jawab", savage: "savage jawab" };
export const KIND_BG = { smart: C.lime, savage: C.magenta };

export const textSize = (t) => (t.length < 45 ? "t-lg" : t.length < 80 ? "t-md" : t.length < 110 ? "t-sm" : "t-xs");

export const ReplyCard = ({ kind, text, onPick, disabled, state, cardRef, delay }) => (
  <button
    type="button"
    ref={cardRef}
    className={`reply reply-${kind} ${state || ""}`}
    style={{ "--d": `${delay}ms` }}
    onClick={onPick}
    disabled={disabled}
    aria-label={`${KIND_LABEL[kind]}: ${text}`}
    data-testid={`reply-${kind}`}
  >
    <span className="reply-tag" aria-hidden="true">{KIND_LABEL[kind]}</span>
    <span className="reply-text" aria-hidden="true">{text}</span>
  </button>
);

export const FightLog = ({ fight, picks, upto, counter, logRef }) => (
  <ol className="flog" ref={logRef} aria-label="fight log" data-testid="fight-log">
    {fight.rounds.slice(0, upto).map((r, i) => (
      <li key={i} className="flog-item" data-testid={`log-round-${i + 1}`}>
        <MemeText as="p" className="flog-taunt">{r.taunt}</MemeText>
        {picks[i] && (
          <Sticker bg={KIND_BG[picks[i]]} rot={i % 2 ? 2 : -2} className={`flog-reply ${picks[i]}`} aria-label={`mera ${KIND_LABEL[picks[i]]}: ${r[picks[i]]}`}>
            {r[picks[i]]}
          </Sticker>
        )}
      </li>
    ))}
    {counter && (
      <li className="flog-item flog-counter" data-testid="log-counter">
        <span className="pixel counter-label" data-testid="counter-label">COUNTER!</span>
        <MemeText as="p" className="flog-taunt">{fight.counter}</MemeText>
      </li>
    )}
  </ol>
);

export const Hud = ({ name, enemy, user, children }) => (
  <div className="hud">
    <HealthBar label="TU" color={C.lime} value={user} testId="hud-tu" />
    <span className="pixel vs" aria-hidden="true">VS</span>
    <HealthBar label={name} color={C.marigold} value={enemy} align="right" testId="hud-enemy" />
    {children}
  </div>
);

export const ShareCard = ({ fight, picks }) => {
  const bg = CHAR_COLOR[fight.character];
  const f = frameFor(bg);
  const done = fightDone(picks);
  const lose = done && fight.outcome === "lose";
  const name = fight.character.toUpperCase();
  return (
    <section className="slide share-card" style={{ background: bg }}>
      <Frame zz={f.zz} med={f.med} size={26} />
      <div className="slide-inner">
        <Hud name={name} enemy={enemyHp(fight, picks)} user={lose ? 0 : 100 - 10 * Math.min(3, picks.length + 1)} />
        {done && <span className={`pixel ko ${lose ? "ko-user" : ""}`}>K.O.!</span>}
        <div className="sc-face"><Face name={fight.character} /></div>
        <h2 className="kahe">~ {name} KAHE ~</h2>
        <FightLog fight={fight} picks={picks} upto={Math.min(3, picks.length + 1)} counter={lose} />
        {done && <Stamp rot={10} className={`bolti ${lose ? "bolti-lose" : ""}`}>{lose ? "TERI BOLTI BAND! 😭" : "BOLTI BAND!"}</Stamp>}
      </div>
    </section>
  );
};
