# Iteration 13 playwright flow (paste into browser_automation): long-text (109/110-char taunt, 80-char replies) 2R loss + 2R win
# Measures fight R1/R2 layout (HUD vs chip/label, replies, actions vs bottom zig-zag) and K.O. recap (top/scroll/fade)
import json
VIEWS = [(1280, 720), (1366, 768), (1440, 900), (1920, 1080), (390, 844)]
TL = 109
def fix(s, n):
    s = (s + " yeh sab sun sun ke mera dimaag kharab ho gaya hai beta ab toh sudhar ja zara warna main bhi kuch bolunga sach mein")
    return s[:n]
state = {"chars": []}
def mk(i):
    r = lambda k: {"taunt": fix(f"R{k} TAUNT Beta itna bada sapna dekhoge toh neend kaise aayegi", TL),
                   "smart": fix(f"R{k} SMART Neend toh aapki baaton se pehle hi udd gayi thi", 80),
                   "savage": fix(f"R{k} SAVAGE Aap apna sapna dekho mera main khud dekh lunga", 80)}
    if i == 0:
        return {"rounds": [r(1), r(2)], "outcome": "lose", "counter": fix("COUNTER Beta pehle naukri dhoondh phir sapne dekh warna sapne mein hi naukri milegi", 110)}
    return {"rounds": [r(1), r(2)], "outcome": "win", "counter": None}
async def on_session(route):
    resp = await route.fetch(); data = await resp.json(); state["chars"] = data["characters"]
    await route.fulfill(response=resp, json=data)
async def on_fight(route):
    body = json.loads(route.request.post_data); i = state["chars"].index(body["character"])
    d = mk(i); d["character"] = body["character"]
    await route.fulfill(status=200, content_type="application/json", body=json.dumps(d))
MEASURE = """() => { const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom)]; };
  const s = [...document.querySelectorAll('.fight2')].find(x => { const r = x.getBoundingClientRect(); return r.left >= -2 && r.left < innerWidth/2 && r.width > 0; }) || document.querySelector('.fight2');
  const q = sel => s && s.querySelector(sel);
  const zzs = s ? [...s.querySelectorAll('.zz-bottom')].map(R) : [];
  const rw = q('.recap-wrap');
  return {H: innerHeight, hud: R(q('.hud2')), chip: R(q('[data-testid=prev-round-chip]')), label: R(q('[data-testid=round-label]')), taunt: R(q('[data-testid=taunt-text]')),
    smart: R(q('[data-testid=reply-smart]')), savage: R(q('[data-testid=reply-savage]')), actions: R(q('.slide-actions')), zz: zzs[0], zzTop: R(q('.zz-top')),
    replyClip: [...(s ? s.querySelectorAll('.reply-text') : [])].map(t => t.scrollHeight > t.clientHeight + 1),
    recapTitle: R(q('.recap-title')), r1: R(q('[data-testid=log-round-1]')), r2: R(q('[data-testid=log-round-2]')), counter: R(q('[data-testid=log-counter]')),
    rw: rw ? {box: R(rw), st: Math.round(rw.scrollTop), sh: rw.scrollHeight, ch: rw.clientHeight, mask: getComputedStyle(rw).maskImage || getComputedStyle(rw).webkitMaskImage} : null,
    stamp: R(q('[data-testid=bolti-stamp]')), endBtns: R(q('.end-btns')), koActions: R(q('.ko-actions')), docScroll: document.documentElement.scrollHeight > innerHeight + 1}; }"""
async def run_view(w, h):
    await page.set_viewport_size({"width": w, "height": h})
    await page.goto(BASE, wait_until="networkidle")
    await page.fill('[data-testid=dream-input]', 'Mujhe astronaut banna hai')
    await page.click('[data-testid=generate-button]')
    await page.wait_for_selector('[data-testid=fight-button]', timeout=30000)
    await page.wait_for_timeout(800)
    await page.evaluate("document.querySelector('[data-testid=fight-button]').click()")
    for f in range(2):
        await page.wait_for_selector('[data-testid=reply-smart]:not([disabled])', timeout=30000)
        await page.wait_for_timeout(1200)
        print(f"[{w}x{h}] F{f} R1", await page.evaluate(MEASURE))
        await page.screenshot(path=f".screenshots/v13_{w}_f{f}_r1.jpg", quality=40, full_page=False)
        await page.evaluate("document.querySelector('[data-testid=reply-smart]:not([disabled])').click()")
        await page.wait_for_timeout(2200)
        print(f"[{w}x{h}] F{f} R2", await page.evaluate(MEASURE))
        await page.screenshot(path=f".screenshots/v13_{w}_f{f}_r2.jpg", quality=40, full_page=False)
        await page.evaluate("document.querySelector('[data-testid=reply-savage]:not([disabled])').click()")
        await page.wait_for_timeout(4500)
        print(f"[{w}x{h}] F{f} KO", await page.evaluate(MEASURE))
        await page.screenshot(path=f".screenshots/v13_{w}_f{f}_ko.jpg", quality=40, full_page=False)
        await page.evaluate("[...document.querySelectorAll('[data-testid=next-button]')].filter(b => b.offsetParent).pop().click()")
        await page.wait_for_timeout(1500)
