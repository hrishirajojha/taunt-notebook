p='/app/frontend/src/App.css'
s=open(p).read()
s+='''@media (min-width: 1200px) {
  .home.home2 { padding-top: calc(var(--zz) + 2px); padding-bottom: calc(var(--zz) + 2px); }
  .tb { width: clamp(34px, 5vh, 90px); height: clamp(34px, 5vh, 90px); }
  .home2 .title-wrap { padding-top: calc(clamp(34px, 5vh, 90px) + 2px); }
  .home2 .samjhe { margin-top: 0; }
  .home2 .dream-pill { padding-top: 2px; padding-bottom: 2px; }
  .home2 .dream-pill .dream-input { padding: 5px 0; }
  .home2 .hiw-label { margin-bottom: clamp(6px, 1.4vh, 14px); }
  .rx-cloud { --h: min(46cqh, 42cqw, 300px); }
  .rx-bubble { width: min(250px, calc(50cqw - var(--h) / 2 + 14px)); }
  .rx-face { width: 36px !important; }
}
'''
open(p,'w').write(s)
print('ok')
