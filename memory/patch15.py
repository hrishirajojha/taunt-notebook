p='/app/frontend/src/App.css'
s=open(p).read()
s+='''
/* ===== desktop home alignment v2 ===== */
@media (min-width: 1200px) {
  .home.home2 { padding: calc(var(--zz) + 8px) 56px calc(var(--zz) + 6px); }
  .home2-grid { height: auto; align-self: center; align-items: stretch; max-width: 1440px; width: 100%; margin: 0 auto; grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr); }
  .home2-left { justify-content: center; }
  .home2 .title-zone { align-self: flex-start; }
  .home2 .title-wrap { display: inline-flex; flex-direction: column; align-items: flex-end; padding: clamp(32px, 4.8vh, 80px) 0 0 72px; }
  .home2 .title-box { align-self: flex-start; }
  .tb { width: clamp(44px, 6vh, 90px); height: clamp(44px, 6vh, 90px); }
  .home2 .samjhe { position: relative; left: auto; right: auto; top: auto; bottom: auto; margin: 6px -4px 16px 0; }
  .home2 .headline { margin-top: 0; }
  .home2-right { height: auto; align-self: stretch; display: block; }
  .rx-cloud { container-type: size; height: 100%; max-height: none; width: 100%; max-width: 660px; }
  .rx-cloud { --h: min(56cqh, calc(100cqh - 118px), 300px); }
  .rx-bubble { width: min(250px, calc(50cqw - var(--h) / 2 + 8px)); }
  .home2 .hiw { max-width: 1440px; width: 100%; margin: clamp(10px, 2vh, 24px) auto 0; }
  .home2 .hiw-steps { grid-template-columns: repeat(4, minmax(0, 1fr)); column-gap: 48px; align-items: start; }
  .home2 .hiw-step { grid-template-columns: auto minmax(0, 1fr); align-items: center; align-content: start; }
  .home2 .hiw-step p { grid-column: 2; }
  .home2 .hiw-step + .hiw-step::before { left: -24px; top: 0; height: 34px; display: flex; align-items: center; line-height: 1; }
  .home2 .home-footer { margin-top: clamp(6px, 1.2vh, 12px); }
}
'''
open(p,'w').write(s)
print('ok')
