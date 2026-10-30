p='/app/frontend/src/components/rg/Title.jsx'
s=open(p).read()
s=s.replace('''    <div className="title-wrap">
      <h1 className={`title''','''    <div className="title-wrap">
      <span className="title-box">
      <TitleBurst side="left" on={phase >= 8} />
      <TitleBurst side="right" on={phase >= 8} />
      <h1 className={`title''')
s=s.replace('''      </h1>
''','''      </h1>
      </span>
''',1)
s=s.replace('''      {done && <Sticker bg={C.magenta} rot={-6} className="samjhe pop" data-testid="samjhe-sticker">samjhe samjhe? 😏</Sticker>}''','''      <Sticker bg={C.magenta} rot={-6} className={`samjhe ${done ? "pop" : "pre"}`} aria-hidden={!done || undefined} data-testid={done ? "samjhe-sticker" : undefined}>samjhe samjhe? 😏</Sticker>''')
s=s.replace('''const useTitleTimeline = () => {''','''const R0 = 20;
const LEN = [48, 58, 48];
const burstLines = (side) => [-60, -35, -10].map((deg, i) => {
  const a = ((side === "left" ? deg : -deg) * Math.PI) / 180;
  const ox = side === "left" ? 90 : 0;
  const dx = Math.sin(a);
  const dy = -Math.cos(a);
  return [ox + dx * R0, 90 + dy * R0, ox + dx * (R0 + LEN[i]), 90 + dy * (R0 + LEN[i])].map((v) => +v.toFixed(1));
});

const TitleBurst = ({ side, on }) => (
  <svg className={`tb tb-${side} ${on ? "on" : ""}`} viewBox="0 0 90 90" aria-hidden="true" data-testid={`title-burst-${side}`}>
    {burstLines(side).map(([x1, y1, x2, y2], i) => (
      <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={C.ink} strokeWidth="8" strokeLinecap="round" />
    ))}
  </svg>
);

const useTitleTimeline = () => {''')
open(p,'w').write(s)

p='/app/frontend/src/components/rg/Home.jsx'
s=open(p).read()
s=s.replace('''          <div className="title-zone">
            <ShakeLines className="title-shake" />
            <Title />
          </div>''','''          <div className="title-zone">
            <Title />
          </div>''')
s=s.replace('import { Face, ShakeLines } from "./Faces";','import { Face } from "./Faces";')
open(p,'w').write(s)

p='/app/frontend/src/App.css'
s=open(p).read()
s+='''
/* title burst lines */
.title-box { position: relative; display: inline-block; }
.tb { position: absolute; bottom: 100%; width: 56px; height: 56px; overflow: visible; pointer-events: none; transform: scale(0); }
.tb-left { right: 100%; transform-origin: 100% 100%; }
.tb-right { left: 100%; transform-origin: 0% 100%; }
.tb line { stroke-width: 8px; vector-effect: non-scaling-stroke; }
@media (max-width: 1099px) { .tb line { stroke-width: 5px; } }
.tb.on { animation: tbpop 0.3s var(--spring) forwards, tbpulse 3s ease-in-out 0.6s infinite; }
@keyframes tbpop { from { transform: scale(0); } to { transform: scale(1); } }
@keyframes tbpulse { 0%, 88%, 100% { transform: scale(1); } 94% { transform: scale(1.12); } }
@media (prefers-reduced-motion: reduce) { .tb, .tb.on { animation: none; transform: scale(1); } }
.home2 .title-wrap { padding-top: 40px; padding-left: 34px; }
.samjhe.pre { visibility: hidden; }
@media (min-width: 1100px) {
  .tb { width: 90px; height: 90px; }
  .home2 .title-wrap { padding-top: 70px; padding-left: 72px; }
}

/* reaction cloud: evenly around Mummy */
.home2-right { min-width: 0; }
@media (min-width: 1100px) {
  .rx-cloud { width: 100%; max-width: 700px; margin: 0 auto; height: 600px; min-height: 0; }
  .rx-hero { width: 38%; bottom: 0; }
  .rx-bubble { width: 31%; padding: 12px 12px 12px 8px; }
  .rx-bubble p { font-size: 16px; }
  .rx-face { width: 46px !important; }
  .rx-bubble.b1 { left: 4%; right: auto; top: 3%; } .rx-bubble.b2 { right: 4%; left: auto; top: 3%; }
  .rx-bubble.b3 { left: 0; right: auto; top: 40%; } .rx-bubble.b4 { right: 0; left: auto; top: 40%; }
  .rx-bubble.b5 { left: 2%; right: auto; top: 76%; }
  .rx-bubble.b1::after { left: auto; right: 22px; }
  .rx-bubble.b2::after { right: auto; left: 22px; }
  .rx-bubble.b3::after, .rx-bubble.b5::after { bottom: auto; top: 42%; left: auto; right: -15px; border-bottom: 0; border-top: 4px solid var(--ink); }
  .rx-bubble.b4::after { bottom: auto; top: 42%; right: auto; left: -15px; border-right: 0; border-left: 4px solid var(--ink); }
}
@media (max-width: 400px) { .dream-pill .dream-input { font-size: 16px; } }
.fight2.ko-mode .rc { overflow: visible; padding-left: 8px; }
'''
open(p,'w').write(s)
print('ok')
