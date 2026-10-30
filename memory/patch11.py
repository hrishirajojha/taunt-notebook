p='/app/frontend/src/components/rg/FightSlide.jsx'
s=open(p).read()
old_cur=s[s.index('const CurrentRound = '):s.index('const NextButton = ')]
s=s.replace(old_cur,'''const CurrentRound = ({ round, label, i, live, refs, onPick }) => (
  <div className="cur" data-testid="current-round">
    <span className="pixel round-label" key={`l${i}`} data-testid="round-label">{label}</span>
    <div className="say-bubble" key={`b${i}`}>
      <p className={`say-taunt ${textSize(round.taunt)}`} data-testid="taunt-text">{round.taunt}</p>
      <p className="chun" data-testid="chun-label">tera jawab chun 👇</p>
    </div>
    <div className="replies">
      {["smart", "savage"].map((k, j) => (
        <ReplyCard key={`${i}-${k}`} kind={k} text={round[k]} cardRef={refs[k]} delay={180 + j * 90} disabled={!!live} state={live ? (live.kind === k ? "chosen" : "gone") : ""} onPick={() => onPick(k)} />
      ))}
    </div>
  </div>
);

''')
a=s.index('''    <section className={`slide fight-slide''')
b=s.index('''        <div className="rc">''')
s=s[:a]+'''    <section className={`slide fight-slide fight2 ${shake ? "shake-screen" : ""} ${shown > 0 ? "later" : ""} ${done ? "ko-mode" : ""}`} data-testid={`slide-${slug(fight.character)}`}>
      <Frame zz={C.magenta} size={zz} />
      <div className="slide-inner">
        <Hud name={name} enemy={enemy} user={user} pos={index} count={total - 2}>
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
'''+s[b:]
s=s.replace('import { Hud, KoFace, Recap, ReplyCard, textSize } from "./FightParts";','import { Hud, Recap, ReplyCard, textSize } from "./FightParts";')
s=s.replace('import { Frame, MemeText, ProgressBars } from "./Signature";','import { Frame, MemeText, ProgressBars, Stamp } from "./Signature";')
open(p,'w').write(s)

p='/app/frontend/src/components/rg/FightParts.jsx'
s=open(p).read()
s=s.replace('''    <span className="reply-tag" aria-hidden="true">{KIND_LABEL[kind]}</span>
    <span className="reply-text" aria-hidden="true">{text}</span>''','''    <span className="reply-text" aria-hidden="true">{text}</span>
    <svg className="reply-arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h14 M12 5l7 7-7 7" fill="none" stroke="currentColor" strokeWidth="2.8" strokeLinecap="round" strokeLinejoin="round" /></svg>''')
s=s.replace('''export const Hud = ({ name, enemy, user, children }) => (
  <div className="hud">
    <HealthBar label="TU" color={C.lime} value={user} testId="hud-tu" />
    <span className="pixel vs" aria-hidden="true">VS</span>
    <HealthBar label={name} color={C.marigold} value={enemy} align="right" testId="hud-enemy" />
    {children}
  </div>
);''','''const VsBurst = () => (
  <span className="vs-burst" aria-hidden="true">
    <svg viewBox="0 0 60 60"><path d="M30 2l6 12 13-5-3 13 12 5-11 8 7 11-13-1-1 13-10-8-10 8-1-13-13 1 7-11-11-8 12-5-3-13 13 5z" fill="#E4007C" stroke="#0D0D0D" strokeWidth="2.5" strokeLinejoin="round" /></svg>
    <b className="pixel">VS</b>
  </span>
);

export const Hud = ({ name, enemy, user, pos, count, children }) => (
  <div className="hud hud2">
    <HealthBar label="TU" color={C.lime} value={user} testId="hud-tu" />
    <VsBurst />
    <HealthBar label={name} color={C.magenta} value={enemy} testId="hud-enemy" />
    {count > 0 && (
      <div className="hud-pos" data-testid="hud-pos" aria-label={`fight ${pos} of ${count}`}>
        <b>{pos}/{count}</b>
        <span className="hud-dots">{Array.from({ length: count }, (_, i) => <i key={i} className={i < pos ? "on" : ""} />)}</span>
      </div>
    )}
    {children}
  </div>
);''')
s=s.replace('''export const KoFace = ({ character, lose, stamp, instant }) => (
  <div className="ko-face">
    <Face name={character} />''','''export const KoFace = ({ character, lose, stamp, instant }) => (
  <div className="ko-face">
    <Face name={character} expr={lose ? "taunt" : "ko"} />''')
open(p,'w').write(s)
print('ok')
