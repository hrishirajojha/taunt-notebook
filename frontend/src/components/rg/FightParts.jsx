import { C, CHAR_COLOR, enemyHp, fightDone, frameFor, hitAt, roundLabel } from "../../lib/rabe";
import { Face } from "./Faces";
import { Frame, HealthBar, Stamp, Sticker } from "./Signature";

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
    <span className="reply-text" aria-hidden="true">{text}</span>
    <svg className="reply-arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h14 M12 5l7 7-7 7" fill="none" stroke="currentColor" strokeWidth="2.8" strokeLinecap="round" strokeLinejoin="round" /></svg>
  </button>
);

const Line = ({ face, who, children }) => (
  <p className="rb-taunt">
    {face && <Face name={face} size={32} className="rb-face" decorative />}
    <b className="rb-who">{who}:</b> {children}
  </p>
);

export const Recap = ({ fight, picks, upto, counter, logRef, title }) => {
  const n = fight.rounds.length;
  const name = fight.character.toUpperCase();
  const done = fightDone(fight, picks);
  return (
    <div className="recap-wrap" ref={logRef}>
      {title && <p className="pixel recap-title">FIGHT RECAP</p>}
      <ol className="recap" aria-label="fight log" data-testid="fight-log">
        {fight.rounds.slice(0, upto).map((r, i) => {
          const k = picks[i];
          const fin = done && i === n - 1;
          return (
            <li key={i} className="rb" data-testid={`log-round-${i + 1}`}>
              <span className="pixel rb-label">{roundLabel(n, i)}</span>
              <Line face={fight.character} who={name}>{r.taunt}</Line>
              {k && (
                <p className="rb-reply">
                  <b className="rb-who">TU:</b>
                  <Sticker bg={KIND_BG[k]} rot={i % 2 ? 1.5 : -1.5} className={`rb-stk ${k}`} aria-label={`mera ${KIND_LABEL[k]}: ${r[k]}`}>{r[k]}</Sticker>
                  {fin && <span className="pixel rb-dmg" data-testid="finisher-damage">{fight.outcome === "lose" ? "DODGE!" : `-${hitAt(fight, picks, i)}`}</span>}
                </p>
              )}
            </li>
          );
        })}
        {counter && (
          <li className="rb rb-counter" data-testid="log-counter">
            <span className="pixel rb-label counter-label" data-testid="counter-label">COUNTER!</span>
            <Line face={fight.character} who={name}>{fight.counter}</Line>
          </li>
        )}
      </ol>
    </div>
  );
};

const VsBurst = () => (
  <span className="vs-burst" aria-hidden="true">
    <svg viewBox="0 0 60 60"><path d="M30 2l6 12 13-5-3 13 12 5-11 8 7 11-13-1-1 13-10-8-10 8-1-13-13 1 7-11-11-8 12-5-3-13 13 5z" fill="#E4007C" stroke="#0D0D0D" strokeWidth="2.5" strokeLinejoin="round" /></svg>
    <b className="pixel">VS</b>
  </span>
);

export const Hud = ({ name, enemy, user, pos, count, children }) => (
  <div className="hud hud2">
    <HealthBar label="YOU" color={C.lime} value={user} testId="hud-tu" />
    <VsBurst />
    <HealthBar label={name} color={C.magenta} value={enemy} testId="hud-enemy" />
    {count > 0 && (
      <div className="hud-pos" data-testid="hud-pos" aria-label={`round ${pos} of ${count}`}>
        <b>{pos}/{count}</b>
        <span className="hud-dots">{Array.from({ length: count }, (_, i) => <i key={i} className={i === pos - 1 ? "on" : i < pos - 1 ? "done" : ""} />)}</span>
      </div>
    )}
    {children}
  </div>
);

export const KoFace = ({ character, lose, stamp, instant }) => (
  <div className="ko-face">
    <Face name={character} expr={lose ? "taunt" : "ko"} />
    {stamp && (
      <Stamp rot={-8} className={`bolti ${lose ? "bolti-lose" : ""} ${instant ? "no-anim" : ""}`} data-testid="bolti-stamp">
        {lose ? "TERI BOLTI BAND! 😭" : "BOLTI BAND!"}
      </Stamp>
    )}
  </div>
);

export const ShareCard = ({ fight, picks }) => {
  const bg = CHAR_COLOR[fight.character];
  const f = frameFor(bg);
  const n = fight.rounds.length;
  const done = fightDone(fight, picks);
  const lose = done && fight.outcome === "lose";
  const name = fight.character.toUpperCase();
  return (
    <section className="slide share-card" style={{ background: bg }}>
      <Frame zz={f.zz} size={26} />
      <div className="slide-inner">
        <Hud name={name} enemy={enemyHp(fight, picks)} user={lose ? 0 : 100 - 10 * Math.min(n, picks.length + 1)}>
          {done && <span className={`pixel ko ${lose ? "ko-user" : ""}`}>K.O.!</span>}
        </Hud>
        {done ? <KoFace character={fight.character} lose={lose} stamp /> : <div className="ko-face"><Face name={fight.character} /></div>}
        <h2 className="kahe">~ {name} ~</h2>
        <Recap fight={fight} picks={picks} upto={Math.min(n, picks.length + 1)} counter={lose} />
      </div>
    </section>
  );
};
