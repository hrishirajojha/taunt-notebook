p='/app/frontend/src/components/rg/FightSlide.jsx'
s=open(p).read()
s=s.replace('''const Actions = ({ busy, copied, onDubara, onCopy, onShare }) => (
  <p className="slide-actions">''','''const Actions = ({ busy, copied, onDubara, onCopy, onShare, pills }) => (
  <p className={`slide-actions ${pills ? "pills" : ""}`}>''')
s=s.replace('''export default function FightSlide({ fight, picks, onPick, index, total, settings, zz, isLast, onNext, onUpdate, onShare }) {''','''const NextButton = ({ nextName, isLast, onClick, btnRef, instant }) => (
  <button type="button" ref={btnRef} className={`next-pill ${instant ? "no-intro" : ""}`} onClick={onClick} data-testid="next-button">
    {isLast ? "RESULT DEKH 🏆 →" : (
      <>
        AGLA: <Face name={nextName} size={44} className="next-face" decorative /> {nextName.toUpperCase()} →
      </>
    )}
  </button>
);

export default function FightSlide({ fight, picks, onPick, index, total, settings, zz, isLast, nextName, onNext, onUpdate, onShare, onKo }) {''')
s=s.replace('''  const refs = { smart: useRef(null), savage: useRef(null) };''','''  const refs = { smart: useRef(null), savage: useRef(null) };
  const nextRef = useRef(null);''')
s=s.replace('''  const big = live?.stage === "hit" && live.last && live.kind === "savage";''','''  const big = live?.stage === "hit" && live.last && live.kind === "savage";
  useEffect(() => {
    onKo?.(ended);
    if (ended && !instant) nextRef.current?.focus({ preventScroll: true });
  }, [ended]); // eslint-disable-line react-hooks/exhaustive-deps''')
old_lc='''          <h2 className="kahe" data-testid="kahe-header">{done ? `~ ${name} ~` : `~ ${name} KAHE ~`}</h2>
          {done && (
            <div className="ko-actions">
              {ended && (
                <div className="end-btns">
                  <Pill className="pill-xl" onClick={onNext} data-testid="next-button">{isLast ? "RESULT DEKH →" : "AGLA KAUN? →"}</Pill>
                  {lose && <Pill variant="cream" className="pill-xl" onClick={() => redo("win")} disabled={busy} data-testid="rematch-button">REMATCH 🔁</Pill>}
                </div>
              )}
              <Actions busy={busy} copied={copied} onDubara={() => redo(fight.outcome)} onCopy={copy} onShare={onShare} />
              {msg && <p className="slide-msg" role="alert">{msg}</p>}
            </div>
          )}
        </div>'''
assert old_lc in s
s=s.replace(old_lc,'''          <h2 className="kahe" data-testid="kahe-header">{done ? `~ ${name} ~` : `~ ${name} KAHE ~`}</h2>
        </div>''')
s=s.replace('''          {!done && <Actions busy={busy || !!live} copied={copied} onDubara={() => redo(fight.outcome)} onCopy={copy} onShare={onShare} />}''','''          {done && (
            <div className="ko-actions">
              {ended && (
                <div className="end-btns">
                  {lose ? (
                    <>
                      <button type="button" ref={nextRef} className={`next-pill ${instant ? "no-intro" : ""}`} onClick={() => redo("win")} disabled={busy} data-testid="rematch-button">REMATCH 🔁</button>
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
          {!done && <Actions busy={busy || !!live} copied={copied} onDubara={() => redo(fight.outcome)} onCopy={copy} onShare={onShare} />}''')
s=s.replace('import { Frame, MemeText, Pill, ProgressBars } from "./Signature";','import { Frame, MemeText, ProgressBars } from "./Signature";')
open(p,'w').write(s)

p='/app/frontend/src/components/rg/Story.jsx'
s=open(p).read()
s=s.replace('''  const [share, setShare] = useState(null);''','''  const [share, setShare] = useState(null);
  const [hot, setHot] = useState(false);''')
s=s.replace('''  const go = useCallback((d) => setIdx((i) => Math.min(total - 1, Math.max(0, i + d))), [total]);''','''  const go = useCallback((d) => {
    setHot(false);
    setIdx((i) => Math.min(total - 1, Math.max(0, i + d)));
  }, [total]);''')
s=s.replace('''        isLast={idx === total - 2}''','''        isLast={idx === total - 2}
        nextName={list[idx]?.character}
        onKo={setHot}''')
s=s.replace('''className="nav-arrow nav-next"''','''className={`nav-arrow nav-next ${hot ? "hot" : ""}`}''')
open(p,'w').write(s)

p='/app/frontend/src/App.css'
s=open(p).read()
s+='''
/* K.O. next step */
.next-pill {
  display: inline-flex; align-items: center; justify-content: center; gap: 10px; width: 100%; min-height: 72px; padding: 6px 26px;
  background: var(--lime); color: var(--ink); font-family: var(--display); font-size: 23px; line-height: 1; white-space: nowrap;
  border: 4px solid var(--ink); border-radius: 999px; box-shadow: 6px 6px 0 var(--ink); cursor: pointer;
  animation: nextin 0.45s var(--spring) 0.6s backwards, nextpulse 1.5s ease-in-out 1.05s infinite;
  transition: translate 0.15s var(--spring), box-shadow 0.15s ease;
}
.next-pill.no-intro { animation: nextpulse 1.5s ease-in-out infinite; }
.next-pill .next-face { width: 40px !important; height: 40px !important; flex: none; }
.next-pill:focus-visible { outline: 3px solid var(--cream); outline-offset: 4px; }
.next-pill:disabled { opacity: 0.5; cursor: not-allowed; }
.next-pill.secondary { background: var(--cream); min-height: 60px; font-size: 19px; box-shadow: 4px 4px 0 var(--ink); animation: nextin 0.45s var(--spring) 0.7s backwards; }
@keyframes nextin { from { opacity: 0; scale: 0.6; } 70% { scale: 1.06; } }
@keyframes nextpulse { 0%, 100% { scale: 1; } 50% { scale: 1.04; } }
@media (hover: hover) { .next-pill:hover:not(:disabled) { translate: 0 -4px; box-shadow: 9px 10px 0 var(--ink); } }
.ko-actions .end-btns { width: 100%; display: flex; flex-direction: column; gap: 12px; }
.slide-actions.pills { display: flex; justify-content: center; gap: 8px; flex-wrap: wrap; margin: 10px 0 4px; -webkit-text-stroke: 0; }
.slide-actions.pills > span[aria-hidden] { display: none; }
.slide-actions.pills button { background: var(--cream); color: var(--ink); border: 3px solid var(--ink); border-radius: 999px; min-height: 40px; padding: 0 16px; font-family: var(--body); font-weight: 700; font-size: 15px; -webkit-text-stroke: 0; }
.slide-actions.pills .copied { -webkit-text-stroke: 3px var(--ink); paint-order: stroke fill; align-self: center; }
@media (hover: hover) { .slide-actions.pills button:hover { text-decoration: none; translate: 0 -2px; } }
.nav-arrow.hot { background: var(--lime); animation: nextpulse 1.5s ease-in-out infinite; }
@container (min-aspect-ratio: 1/1) {
  .ko-mode .rc { justify-content: center; }
  .ko-actions { align-items: flex-start; margin-top: 22px; padding-top: 0; }
  .ko-actions .end-btns { flex-direction: row; align-items: center; flex-wrap: wrap; gap: 18px; }
  .next-pill { width: auto; min-width: 420px; min-height: 84px; font-size: 28px; padding: 6px 34px; }
  .next-pill.secondary { min-width: 0; min-height: 64px; font-size: 20px; }
  .slide-actions.pills { justify-content: flex-start; }
}
'''
open(p,'w').write(s)
print('ok')
