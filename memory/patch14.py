p='/app/frontend/src/App.css'
s=open(p).read()
s+='''
/* ===== one-screen desktop home ===== */
@media (min-width: 1200px) {
  .home.home2 {
    height: 100vh; height: 100dvh; overflow: hidden; display: grid; grid-template-rows: minmax(0, 1fr) auto auto;
    padding: calc(var(--zz) + 10px) 56px calc(var(--zz) + 6px);
  }
  .home2-grid { min-height: 0; height: 100%; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); align-items: center; gap: 36px; width: 100%; }
  .home2-left { gap: 0; justify-content: center; }
  .home2 .title-wrap { padding: clamp(36px, 7vh, 64px) 0 0 72px; }
  .tb { width: clamp(52px, 6.5vh, 90px); height: clamp(52px, 6.5vh, 90px); }
  .home2 .samjhe { position: absolute; right: -8%; bottom: -14px; margin: 0; }
  .home2 .headline { margin-top: clamp(10px, 2.2vh, 16px); }
  .home2 .dream-pill { margin-top: clamp(12px, 2.8vh, 20px); padding: 4px 6px 4px 22px; }
  .home2 .dream-pill .dream-input { padding: 7px 0; }
  .home2 .hand-hint { margin-top: 10px; }
  .home2 .form-alert { margin-top: 8px; }
  .home2-right { height: 100%; min-height: 0; display: flex; align-items: flex-end; justify-content: center; }
  .rx-cloud { --h: clamp(170px, 30vh, 260px); position: relative; width: 100%; max-width: 640px; height: 100%; max-height: 560px; min-height: 0; margin: 0 auto; }
  .rx-hero { width: var(--h) !important; left: 50%; bottom: 0; translate: -50% 0; }
  .rx-bubble { width: min(240px, calc(50% - var(--h) / 2 + 8px)); padding: 10px 12px 10px 8px; gap: 8px; }
  .rx-face { width: 40px !important; }
  .rx-bubble.b1 { left: 50%; right: auto; top: auto; bottom: calc(var(--h) + 20px); translate: -50% 0; width: 250px; }
  .rx-bubble.b2 { right: calc(50% + var(--h) / 2 - 14px); left: auto; top: auto; bottom: calc(var(--h) * 0.56); }
  .rx-bubble.b3 { right: calc(50% + var(--h) / 2 - 14px); left: auto; top: auto; bottom: 0; }
  .rx-bubble.b4 { left: calc(50% + var(--h) / 2 - 14px); right: auto; top: auto; bottom: calc(var(--h) * 0.56); }
  .rx-bubble.b5 { left: calc(50% + var(--h) / 2 - 14px); right: auto; top: auto; bottom: 0; }
  .rx-bubble.b1::after { left: calc(50% - 12px); right: auto; top: auto; bottom: -15px; border-top: 0; border-left: 0; border-right: 4px solid var(--ink); border-bottom: 4px solid var(--ink); }
  .rx-bubble.b2::after, .rx-bubble.b3::after { left: auto; right: -15px; top: 40%; bottom: auto; border-left: 0; border-bottom: 0; border-top: 4px solid var(--ink); border-right: 4px solid var(--ink); }
  .rx-bubble.b4::after, .rx-bubble.b5::after { right: auto; left: -15px; top: 40%; bottom: auto; border-top: 0; border-right: 0; border-left: 4px solid var(--ink); border-bottom: 4px solid var(--ink); }
  .home2 .hiw { margin: clamp(14px, 2.6vh, 24px) 0 0; max-width: none; width: 100%; }
  .home2 .hiw-label { margin-bottom: clamp(8px, 1.6vh, 14px); }
  .home2 .hiw-step { display: grid; grid-template-columns: auto 1fr; grid-template-rows: auto auto; column-gap: 10px; row-gap: 2px; align-items: center; text-align: left; justify-items: start; }
  .home2 .hiw-top { grid-row: 1; grid-column: 1; gap: 8px; }
  .home2 .hiw-num { width: 34px; height: 34px; }
  .home2 .hiw-icon { width: 28px; height: 28px; }
  .home2 .hiw-step h3 { grid-row: 1; grid-column: 2; margin: 0; }
  .home2 .hiw-step p { grid-row: 2; grid-column: 1 / -1; margin: 0; max-width: 34ch; }
  .home2 .hiw-step + .hiw-step::before { top: 2px; left: -12px; }
  .home2 .home-footer { margin: 12px 0 0; }
}
'''
open(p,'w').write(s)
print('ok')
