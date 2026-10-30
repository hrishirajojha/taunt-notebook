p='/app/frontend/src/App.css'
s=open(p).read()
s+='''
/* ===== v5: illustrated characters ===== */
.char { position: relative; display: inline-block; aspect-ratio: 1 / 1; vertical-align: middle; flex-shrink: 0; }
.char img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; object-position: 50% 100%; z-index: 1; user-select: none; }
.char-halo { position: absolute; inset: 6% 6% 4%; border-radius: 50%; background: #FFE7A3; }
.shake-lines { position: absolute; left: -8%; top: -4%; width: 116%; height: 56%; z-index: 2; pointer-events: none; overflow: visible; }

/* ===== v5 home ===== */
.home2 { padding: calc(var(--zz, 18px) + 26px) 18px calc(var(--zz, 18px) + 26px); }
.home2-grid { position: relative; z-index: 1; display: grid; grid-template-columns: minmax(0, 1fr); gap: 20px; max-width: 1480px; margin: 0 auto; }
.home2-left { display: flex; flex-direction: column; gap: 16px; min-width: 0; }
.home2 .title-wrap { position: relative; padding: 10px 12px 34px; }
.headline { margin: 6px 0 0; font-family: var(--body); font-weight: 800; font-size: clamp(23px, 6.6vw, 30px); line-height: 1.16; color: var(--ink); text-wrap: balance; }
.scribble { display: inline-block; width: 86px; height: 16px; margin-left: 10px; vertical-align: middle; }
.dream-pill { display: flex; align-items: center; gap: 10px; background: var(--cream); border: 4px solid var(--ink); border-radius: 36px; padding: 7px 7px 7px 22px; margin-top: 6px; transition: border-color 0.15s ease; }
.dream-pill:focus-within { border-color: var(--magenta); }
.dream-pill.nudge { animation: pillnudge 0.38s ease 2; border-color: var(--magenta); }
@keyframes pillnudge { 0%, 100% { translate: 0 0; } 25% { translate: -7px 0; } 75% { translate: 7px 0; } }
.dream-pill .dream-input {
  flex: 1; min-width: 0; min-height: 0; margin: 0; padding: 10px 0; border: 0; border-radius: 0; background: transparent; outline: none;
  font-family: var(--body); font-weight: 700; font-size: 19px; line-height: 1.25; color: var(--ink); text-transform: none; text-shadow: none;
  -webkit-text-stroke: 0; resize: none; overflow: hidden; white-space: pre-wrap; overflow-wrap: anywhere; caret-color: var(--magenta); height: auto;
}
.dream-pill .dream-input::placeholder { color: rgba(13, 13, 13, 0.42); }
.dream-go { flex: none; width: 54px; height: 54px; border-radius: 50%; display: grid; place-items: center; background: var(--magenta); color: var(--cream); border: 3px solid var(--ink); cursor: pointer; transition: scale 0.15s var(--spring); }
.dream-go svg { width: 26px; height: 26px; }
.dream-go:hover { scale: 1.08; }
.dream-go:active { scale: 0.92; }
.dream-go:focus-visible { outline: 3px solid var(--ink); outline-offset: 3px; }
.hand-hint { display: flex; align-items: center; gap: 10px; margin: 2px 0 0 14px; font-family: "Gochi Hand", cursive; font-size: 20px; color: var(--ink); }
.hand-hint svg { width: 34px; height: 26px; flex: none; }
.home2 .form-alert { margin: 4px 0 0 18px; }

.rx-cloud { position: relative; height: 540px; max-width: 520px; width: 100%; margin: 6px auto 0; }
.rx-hero { position: absolute !important; left: 50%; bottom: 0; width: 56%; translate: -50% 0; }
.rx-bubble {
  position: absolute; z-index: 3; width: 64%; display: flex; align-items: center; gap: 10px; background: var(--cream); border: 4px solid var(--ink);
  border-radius: 26px; padding: 14px 16px 14px 10px; animation: bubblein 0.35s var(--spring) var(--d) backwards, floaty var(--f) ease-in-out calc(var(--d) + 0.4s) infinite alternate;
}
.rx-bubble p { margin: 0; font-family: var(--body); font-weight: 800; font-size: 16px; line-height: 1.22; color: var(--ink); }
.rx-tag { position: absolute; top: -17px; left: 22px; font-family: var(--body); font-weight: 800; font-size: 13px; letter-spacing: 0.04em; padding: 3px 10px; border: 3px solid var(--ink); border-radius: 9px; rotate: -3deg; }
.rx-face { width: 54px !important; }
.rx-bubble::after { content: ""; position: absolute; bottom: -15px; width: 24px; height: 24px; background: var(--cream); border-right: 4px solid var(--ink); border-bottom: 4px solid var(--ink); transform: rotate(45deg) skew(10deg, 10deg); }
.rx-bubble.b1, .rx-bubble.b3 { left: 0; } .rx-bubble.b1::after, .rx-bubble.b3::after { right: 30px; }
.rx-bubble.b2, .rx-bubble.b4, .rx-bubble.b5 { right: 0; } .rx-bubble.b2::after, .rx-bubble.b4::after, .rx-bubble.b5::after { left: 30px; }
.rx-bubble.b1 { top: 14px; } .rx-bubble.b2 { top: 128px; } .rx-bubble.b3 { top: 242px; }
.rx-bubble.b4, .rx-bubble.b5 { display: none; }
@keyframes bubblein { from { opacity: 0; scale: 0.4; } 70% { scale: 1.06; } }
@keyframes floaty { from { translate: 0 0; } to { translate: 0 -7px; } }

.hiw { position: relative; z-index: 1; max-width: 1400px; margin: 44px auto 0; padding: 0 4px; }
.hiw-label { display: flex; align-items: center; gap: 16px; margin: 0 0 24px; font-family: var(--body); font-weight: 800; font-size: 14px; letter-spacing: 0.26em; }
.hiw-label::before, .hiw-label::after { content: ""; flex: 1; height: 2px; background: var(--ink); }
.hiw-steps { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: 1fr 1fr; gap: 26px 16px; }
.hiw-step { position: relative; display: flex; flex-direction: column; align-items: center; text-align: center; gap: 6px; }
.hiw-top { display: flex; align-items: center; gap: 12px; }
.hiw-num { width: 40px; height: 40px; border-radius: 50%; display: grid; place-items: center; border: 3px solid var(--ink); color: var(--cream); font-family: var(--body); font-weight: 800; font-size: 18px; }
.hiw-icon { width: 36px; height: 36px; }
.hiw-step h3 { margin: 4px 0 0; font-family: var(--body); font-weight: 800; font-size: 18px; line-height: 1.15; }
.hiw-step p { margin: 0; font-family: var(--body); font-weight: 600; font-size: 14px; line-height: 1.3; max-width: 26ch; }
.home2-footer, .home2 .home-footer { position: relative; z-index: 1; text-align: center; margin: 30px 0 0; }

@media (min-width: 1100px) {
  .home2 { padding: calc(var(--zz, 26px) + 34px) 56px calc(var(--zz, 26px) + 20px); }
  .home2-grid { grid-template-columns: minmax(0, 0.95fr) minmax(0, 1.05fr); gap: 40px; align-items: center; }
  .headline { font-size: clamp(30px, 2.7vw, 42px); }
  .dream-pill .dream-input { font-size: 22px; }
  .dream-go { width: 60px; height: 60px; }
  .hand-hint { font-size: 23px; }
  .rx-cloud { height: min(620px, 64vh); min-height: 520px; max-width: none; margin: 0; }
  .rx-hero { width: 42%; }
  .rx-bubble { width: 37%; }
  .rx-bubble p { font-size: 18px; }
  .rx-bubble.b4, .rx-bubble.b5 { display: flex; }
  .rx-bubble.b1 { left: 4%; top: 4%; } .rx-bubble.b2 { right: 2%; top: 0; }
  .rx-bubble.b3 { left: 0; top: 40%; } .rx-bubble.b4 { right: 0; top: 34%; } .rx-bubble.b5 { right: 3%; top: 68%; }
  .hiw { margin-top: 36px; }
  .hiw-steps { grid-template-columns: repeat(4, 1fr); gap: 20px; }
  .hiw-step + .hiw-step::before { content: "→"; position: absolute; left: -16px; top: 8px; font-family: var(--body); font-weight: 800; font-size: 26px; translate: -50% 0; }
}
@media (prefers-reduced-motion: reduce) { .rx-bubble { animation: none; } }

/* ===== v5 fight ===== */
.fight2 { background: var(--marigold); }
.fight2 .hud2 {
  grid-column: 1 / -1; display: flex; align-items: center; gap: 12px; width: calc(100% - 60px); max-width: 1120px; margin: 4px 0 0; justify-self: start;
  background: var(--cream); border: 4px solid var(--ink); border-radius: 20px; padding: 9px 12px;
}
.hud2 .hb { flex: 1; align-items: stretch; }
.hud2 .hb-label { color: var(--ink); -webkit-text-stroke: 0; font-size: 9px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hud2 .hb-bar { height: 16px; border: 3px solid var(--ink); outline: none; border-radius: 9px; background: #fff; overflow: hidden; justify-content: flex-start !important; }
.hud2 .hb:first-child .hb-bar { background: var(--ink); }
.hud2 .hb-bar i { border-radius: 0 5px 5px 0; }
.vs-burst { position: relative; width: 44px; height: 44px; flex: none; display: grid; place-items: center; }
.vs-burst svg { position: absolute; inset: 0; width: 100%; height: 100%; }
.vs-burst b { position: relative; font-size: 10px; color: var(--cream); -webkit-text-stroke: 3px var(--ink); paint-order: stroke fill; }
.hud-pos { display: flex; flex-direction: column; gap: 5px; padding-left: 10px; border-left: 2px solid var(--ink); font-family: var(--body); font-weight: 800; font-size: 13px; }
.hud-dots { display: flex; gap: 4px; }
.hud-dots i { width: 11px; height: 11px; border-radius: 50%; border: 2px solid var(--ink); background: #fff; }
.hud-dots i.on { background: var(--magenta); } .hud-dots i.done { background: var(--ink); }
.fight2 .dmg-enemy { left: auto; right: 34%; top: -6px; }
.fight2 .ko { top: calc(100% + 6px); right: 30%; }
.fight2 .ko.ko-user { right: auto; left: 8%; }
.f2-char { position: relative; width: min(64cqw, 34cqh); margin: 1.4cqh auto 0; }
.f2-char .face { width: 100%; display: block; }
.later .f2-char { width: min(46cqw, 24cqh); }
.ko-mode .f2-char { width: min(54cqw, 27cqh); }
.f2-char.hit .face { animation: facehit 0.45s ease; }
.f2-char.dodge .face { animation: dodge 0.6s var(--spring); }
.f2-char .bolti, .f2-char .bolti-lose { position: absolute; left: 50%; bottom: 10%; translate: -50% 0; margin: 0; z-index: 4; font-size: 24px; white-space: nowrap; align-self: auto; }
.f2-char .bolti-lose { font-size: 18px; }
.fight2 .kahe { display: none; }
.fight2 .round-label { align-self: flex-start; font-size: 9px; color: var(--ink); -webkit-text-stroke: 0; background: var(--cream); border: 3px solid var(--ink); border-radius: 999px; padding: 6px 10px; }
.say-bubble { position: relative; width: 100%; background: var(--cream); border: 4px solid var(--ink); border-radius: 26px; padding: 16px 18px 12px; animation: bubblein 0.35s var(--spring) both; }
.say-bubble::after { content: ""; position: absolute; left: 46%; top: -15px; width: 24px; height: 24px; background: var(--cream); border-left: 4px solid var(--ink); border-top: 4px solid var(--ink); transform: rotate(45deg) skew(8deg, 8deg); }
.say-taunt { margin: 0; font-family: var(--body); font-weight: 800; color: var(--ink); line-height: 1.16; font-size: calc(var(--k, 1) * min(6cqw, 3.1cqh)); text-transform: none; -webkit-text-stroke: 0; }
.say-taunt.t-md { --k: 0.92; } .say-taunt.t-sm { --k: 0.84; } .say-taunt.t-xs { --k: 0.76; }
.fight2 .chun { margin: 8px 0 0; font-family: var(--body); font-weight: 700; font-size: 14px; color: #6E6250; -webkit-text-stroke: 0; text-shadow: none; }
.fight2 .cur { gap: 1.2cqh; align-items: stretch; }
.fight2 .replies { display: flex; flex-direction: column; gap: 10px; width: 100%; }
.fight2 .reply {
  display: flex; align-items: center; justify-content: space-between; gap: 14px; width: 100%; min-height: 58px; padding: 10px 16px 10px 20px;
  border: 4px solid var(--ink); outline: none; border-radius: 20px; rotate: 0deg; text-align: left; box-shadow: 0 5px 0 var(--ink);
  font-family: var(--body); font-weight: 800; font-size: 16px; line-height: 1.2;
}
.fight2 .reply-smart { background: var(--lime); color: var(--ink); }
.fight2 .reply-savage { background: var(--magenta); color: #fff; }
.fight2 .reply-text { font: inherit; color: inherit; -webkit-text-stroke: 0; text-shadow: none; }
.reply-arrow { width: 26px; height: 26px; flex: none; }
@media (hover: hover) { .fight2 .reply:hover:not(:disabled) { translate: 0 -3px; box-shadow: 0 8px 0 var(--ink); } }
.fight2 .rb-taunt { display: inline-block; background: var(--cream); color: var(--ink); -webkit-text-stroke: 0; border: 3px solid var(--ink); border-radius: 16px; padding: 7px 12px; font-weight: 700; }
.fight2 .rb-who { color: var(--magenta); -webkit-text-stroke: 0; }
.fight2 .rb-reply > .rb-who { color: var(--ink); -webkit-text-stroke: 0; }
.fight2 .rb-face { display: none !important; }
.fight2 .rb-label, .fight2 .recap-title { color: var(--ink); -webkit-text-stroke: 0; }
.fight2 .slide-actions:not(.pills) { color: var(--ink); -webkit-text-stroke: 0; }
@container (min-aspect-ratio: 1/1) {
  .fight2 .slide-inner { grid-template-columns: minmax(0, 0.4fr) minmax(0, 0.6fr); column-gap: 4cqw; }
  .fight2 .hud2 { justify-self: center; width: min(1120px, 80cqw); padding: 12px 22px; gap: 20px; margin-top: 10px; }
  .hud2 .hb-label { font-size: 12px; }
  .hud2 .hb-bar { height: 22px; }
  .vs-burst { width: 62px; height: 62px; } .vs-burst b { font-size: 14px; }
  .hud-pos { font-size: 18px; padding-left: 18px; } .hud-dots i { width: 16px; height: 16px; }
  .f2-char, .later .f2-char, .ko-mode .f2-char { width: min(100%, 56cqh); margin: 0 auto; }
  .f2-char .bolti { font-size: 38px; } .f2-char .bolti-lose { font-size: 28px; }
  .say-bubble { padding: 30px 34px 18px; border-radius: 34px; }
  .say-bubble::after { left: -16px; top: 44%; border-top: 0; border-bottom: 4px solid var(--ink); }
  .say-taunt { font-size: calc(var(--k, 1) * min(3.2cqw, 5.6cqh)); }
  .fight2 .chun { font-size: 17px; margin-top: 12px; }
  .fight2 .replies { gap: 16px; }
  .fight2 .reply { min-height: 84px; font-size: min(1.8cqw, 26px); padding: 14px 26px 14px 30px; border-radius: 24px; }
  .reply-arrow { width: 34px; height: 34px; }
  .fight2 .rb-taunt { font-size: 18px; }
}
'''
open(p,'w').write(s)
print('ok')
