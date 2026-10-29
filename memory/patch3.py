p='/app/frontend/src/components/rg/HomeParts.jsx'
s=open(p).read()
a=s.index('const Tile = '); b=s.index('export const DreamInput')
s=s[:a]+'export { Title } from "./Title";\n\n'+s[b:]
s=s.replace('import { useEffect, useLayoutEffect, useRef, useState } from "react";','import { useEffect, useRef, useState } from "react";')
open(p,'w').write(s)

p='/app/frontend/src/App.css'
s=open(p).read()
s=s.replace('.t-tile.flip { animation: tileflip 0.42s var(--spring) both; }\n','')
s=s.replace('@keyframes tileflip { from { transform: rotate(var(--rot)) rotateY(90deg) scale(1.15); } to { transform: rotate(var(--rot)) rotateY(0) scale(1); } }\n','')
s+='''
/* title timeline */
.title { cursor: pointer; }
.t-slot { position: relative; display: inline-flex; }
.t-tile.jiggle { animation: jiggle 0.13s ease-in-out 3; }
@keyframes jiggle { 0%, 100% { rotate: 0deg; } 50% { rotate: 7deg; } }
.t-tile.slam { animation: tslam 0.3s var(--spring); }
@keyframes tslam { from { scale: 1.3; } to { scale: 1; } }
.t-tile.shoved { animation: shoved 0.42s ease-in forwards; }
@keyframes shoved { to { translate: -1.6em 0.35em; rotate: -260deg; opacity: 0; } }
.t-ga { position: absolute; left: 0; top: 0; z-index: 3; }
.t-ga.drop { animation: gadrop 0.4s var(--spring) both; translate: 0 -0.62em; }
@keyframes gadrop { from { translate: 0 -2.4em; opacity: 0; } }
.t-ga.in { animation: gain 0.4s ease-out forwards; translate: 0 -0.62em; }
@keyframes gain { to { translate: 0 0; } }
.t-burst { position: absolute; width: 0.42em; height: 0.42em; left: -0.18em; top: -0.18em; z-index: 4; animation: pop2 0.25s var(--spring) both; }
.t-say { position: absolute; right: 4px; top: 0; font-size: clamp(11px, 2.6vw, 18px); color: var(--ink); animation: pop2 0.2s var(--spring) both; }
.t-jaiter { top: 42%; }
.t-dhakka { right: auto; left: 0; top: 46%; color: var(--ink); }

/* intro centered */
.intro-body, .intro-body * { text-align: center; }
@container (min-aspect-ratio: 1/1) {
  .intro-body { align-items: center; padding-left: 0; gap: 2.2cqh; }
  .intro-dream { text-align: center; font-size: clamp(64px, min(9cqw, calc(70cqw / var(--lw))), 220px); max-width: 80cqw; --meme-stroke: 12px; line-height: 1; }
  .intro-faces { flex-direction: column; gap: 10px; }
  .face-row .face { width: min(110px, 13cqh); margin-left: -18px; }
  .ready { transform: rotate(4deg); }
  .intro-cta { align-items: center; }
  .intro-pill { width: 360px; min-width: 0; }
}

/* fight recap */
.recap-wrap { width: 100%; flex: 0 1 auto; min-height: 0; overflow-y: auto; padding: 4px 6px 6px; overscroll-behavior: contain; }
.recap-title { margin: 0 0 10px; font-size: 11px; color: var(--cream); -webkit-text-stroke: 4px var(--ink); paint-order: stroke fill; }
.recap { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 18px; }
.rb { display: flex; flex-direction: column; gap: 6px; align-items: flex-start; max-width: 620px; }
.rb-label { font-size: 10px; color: var(--marigold); -webkit-text-stroke: 4px var(--ink); paint-order: stroke fill; }
.rb-taunt { margin: 0; font-weight: 700; font-size: 16px; line-height: 1.3; color: #fff; -webkit-text-stroke: 3px var(--ink); paint-order: stroke fill; text-align: left; }
.rb-face { width: 26px; height: 26px; vertical-align: -7px; margin-right: 6px; }
.rb-who { font-weight: 800; color: var(--marigold); margin-right: 4px; }
.rb-reply { margin: 0 0 0 30px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; text-align: left; }
.rb-reply > .rb-who { color: var(--lime); -webkit-text-stroke: 3px var(--ink); paint-order: stroke fill; }
.rb-stk { font-weight: 700; font-size: 15px; line-height: 1.3; padding: 5px 10px; border-width: 3px; outline-width: 2px; max-width: calc(100% - 50px); }
.rb-stk.smart { color: var(--ink); }
.rb-dmg { font-size: 12px; color: var(--cream); background: var(--tomato); border: 2px solid var(--ink); padding: 4px 6px; }
.rb-counter .rb-taunt { font-size: 18px; }
.ko-face { position: relative; width: min(140px, 18cqh); margin-top: 1cqh; transform: rotate(-12deg); flex: none; animation: slapin 0.4s var(--spring) both; }
.ko-face .face { display: block; width: 100%; height: auto; }
.ko-face .bolti { position: absolute; left: 50%; bottom: -6%; translate: -50% 0; margin: 0; font-size: 22px; white-space: nowrap; z-index: 3; transform: rotate(4deg); }
.ko-face .bolti-lose { font-size: 17px; }
.ko-mode .kahe { margin: 2cqh 0 1cqh; }
.ko-actions { order: 5; width: 100%; display: flex; flex-direction: column; align-items: center; gap: 4px; margin-top: auto; }
.ko-mode .recap-wrap { order: 4; margin-top: 1cqh; }
.err-code { margin: 0; font-family: var(--body); font-size: 12px; color: rgba(13, 13, 13, 0.55); }
@container (min-aspect-ratio: 1/1) {
  .fight-slide .slide-inner { grid-template-columns: minmax(0, 0.4fr) minmax(0, 0.6fr); grid-template-rows: auto auto minmax(0, 1fr); align-content: stretch; }
  .fight-slide .lc, .fight-slide .rc { align-self: center; max-height: 100%; }
  .fight-slide .rc { justify-content: center; overflow: hidden; padding-top: 18px; }
  .rb-label { font-size: 12px; }
  .rb-taunt { font-size: 22px; }
  .rb-face { width: 32px; height: 32px; vertical-align: -8px; }
  .rb-reply { margin-left: 40px; }
  .rb-stk { font-size: 20px; }
  .recap { gap: 28px; }
  .recap-title { font-size: 14px; }
  .rb-counter .rb-taunt { font-size: 24px; }
  .later .recap { gap: 16px; } .later .rb-taunt { font-size: 18px; } .later .rb-stk { font-size: 17px; }
  .ko-mode .recap { gap: 28px; } .ko-mode .rb-taunt { font-size: 22px; } .ko-mode .rb-stk { font-size: 20px; }
  .ko-face { width: min(30cqh, 20cqw); margin-top: 0; }
  .ko-face .bolti { font-size: 34px; } .ko-face .bolti-lose { font-size: 26px; }
  .ko-actions { margin-top: 10px; }
  .ko-actions .end-btns { flex-direction: column; align-items: center; }
  .ko-actions .end-btns .pill-xl { min-width: 300px; }
}
'''
open(p,'w').write(s)
print('ok')
