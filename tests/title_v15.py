# Title animation timeline test (iteration 15): MutationObserver timeline, DHAKKA geometry, shoved tile motion, JAITER placement
INIT = r"""
window.__log = [];
const L = (k) => window.__log.push([k, Math.round(performance.now())]);
const st = {};
Promise.resolve().then(() => document.fonts.ready.then(() => L('fonts.ready')));
const chk = () => {
  const q = {
    jaiter: '[data-testid=title-jaiter]', drop: '.t-ga.drop', impact_in: '.t-ga.in', dhakka: '[data-testid=title-dhakka]',
    shake: '.title-box.impact', shoved: '.t-tile.shoved', settle: '.t-tile.settle', done: '.title.done', wait: '.t-wait'
  };
  for (const k in q) {
    const on = !!document.querySelector(q[k]);
    if (on !== !!st[k]) { st[k] = on; L(k + (on ? '+' : '-')); }
  }
};
window.__fr = [];
const fr = () => {
  const d = document.querySelector('[data-testid=title-dhakka]');
  const s = document.querySelector('.t-tile.shoved');
  if (d || s) {
    const o = { t: Math.round(performance.now()) };
    if (d) { const b = d.getBoundingClientRect(); const cs = getComputedStyle(d); o.d = [Math.round(b.x), Math.round(b.y), Math.round(b.right), Math.round(b.bottom), +(+cs.opacity).toFixed(2), cs.scale]; }
    if (s) { const b = s.getBoundingClientRect(); const cs = getComputedStyle(s); o.s = [Math.round(b.x), Math.round(b.y), cs.translate, cs.rotate]; }
    window.__fr.push(o);
  }
  requestAnimationFrame(fr);
};
requestAnimationFrame(fr);
new MutationObserver(chk).observe(document, { subtree: true, childList: true, attributes: true, attributeFilter: ['class'] });
"""

SAMPLE = r"""() => {
  const r = (s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height), r: Math.round(b.right), b: Math.round(b.bottom)}; };
  const d = document.querySelector('[data-testid=title-dhakka]');
  const sh = document.querySelector('.t-tile.shoved');
  let dk = null;
  if (d) {
    const cs = getComputedStyle(d); const bb = getComputedStyle(d.querySelector('b'));
    const c = d.getBoundingClientRect();
    const top = document.elementFromPoint(c.x + c.width / 2, c.y + c.height / 2);
    dk = { rect: r('[data-testid=title-dhakka]'), rotate: cs.rotate, opacity: cs.opacity, scale: cs.scale, z: cs.zIndex, font: bb.fontFamily, color: bb.color, text: d.textContent,
           topEl: top ? (top.closest('[data-testid=title-dhakka]') ? 'DHAKKA' : top.tagName + '.' + top.className) : null };
  }
  return { t: Math.round(performance.now()), dk, ga: r('.t-ga'), shoved: sh ? { rect: r('.t-tile.shoved'), tr: getComputedStyle(sh).translate, rot: getComputedStyle(sh).rotate } : null,
           jaiter: r('[data-testid=title-jaiter]'), title: r('[data-testid=app-title]'), lines: [...document.querySelectorAll('.t-line')].map(e => { const b = e.getBoundingClientRect(); return [Math.round(b.x), Math.round(b.y), Math.round(b.right), Math.round(b.bottom)]; }),
           vw: innerWidth, vh: innerHeight, sh: document.documentElement.scrollHeight };
}"""
