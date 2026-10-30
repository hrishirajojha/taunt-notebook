# Iteration 18: Rishtedaar redesign check (art, mint halo, emerald slide/name tag colour, contrast) on the mocked flow.
# Run via exec wrapper with ns['VIEW']=(1440,900,'1440'). Order forced via Math.random: Rishtedaar, Mummy, Papa, ...
import json, os, base64
BASE = "https://taunt-notebook--1f1fbuvx.preview.emergentagent.com"
OUT = "/tmp/rish18"; os.makedirs(OUT, exist_ok=True)
W, H, TAG = VIEW
R1 = {"taunt": "Shayar banoge? Shaadi kab karoge beta, ya poori zindagi tanhaai pe hi sher likhoge?",
      "smart": "Aunty, shaadi ka card bhi main khud likhunga.", "savage": "Tanhaai manzoor hai Aunty, aap jaise rishtedaaron ki mehfil se toh behtar hai."}
def two(p):
    return [{"taunt": f"{p} R1: Shayari se ghar chalega kya beta?", "smart": "Ghar nahi, dil chalega.", "savage": "Aapke taane se toh chal hi raha hai."},
            {"taunt": f"{p} R2: Sharma ji ka beta toh engineer hai!", "smart": "Unka beta meri shayari padhta hai.", "savage": "Toh unhi ko goad le lo phir."}]
res = {"pass": [], "fail": []}
def ok(c, m):
    (res["pass"] if c else res["fail"]).append(m); print(("PASS " if c else "FAIL ") + m)
async def on_fight(route):
    b = json.loads(route.request.post_data); c = b["character"]
    d = {"character": c, "outcome": "win", "counter": None, "rounds": [R1] if c == "Rishtedaar" else two(c.upper())}
    await route.fulfill(status=200, content_type="application/json", body=json.dumps(d))
await page.route("**/api/fight", on_fight)
bad = []
page.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
FACES = """() => [...document.querySelectorAll('.face.char')].filter(e => e.getBoundingClientRect().width > 0).map(e => ({src: e.querySelector('img')?.getAttribute('src'), halo: e.querySelector('.char-halo') ? getComputedStyle(e.querySelector('.char-halo')).backgroundColor : null, w: Math.round(e.getBoundingClientRect().width), loaded: e.querySelector('img')?.naturalWidth > 0}))"""
CONTRAST = """() => { const lum = c => { const m = c.match(/[\\d.]+/g).map(Number); const [r,g,b] = m.slice(0,3).map(v => { v/=255; return v <= 0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); }); return [0.2126*r+0.7152*g+0.0722*b, m[3] ?? 1]; };
 const bgOf = el => { for (let e = el; e; e = e.parentElement) { const b = getComputedStyle(e).backgroundColor; if (b && !/rgba\\(0, 0, 0, 0\\)|transparent/.test(b)) return b; } return 'rgb(255,255,255)'; };
 const out = []; const root = document.querySelector('[data-testid=story-card]') || document.body;
 for (const el of root.querySelectorAll('*')) { const t = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(' ').trim(); if (!t) continue;
   const r = el.getBoundingClientRect(); if (r.width === 0 || getComputedStyle(el).visibility === 'hidden') continue;
   const cs = getComputedStyle(el); const fg = cs.color, bg = bgOf(el); const [l1] = lum(fg), [l2] = lum(bg); const cr = (Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);
   const stroke = cs.webkitTextStrokeWidth; out.push({t: t.slice(0, 32), cls: String(el.className).slice(0, 26), fg, bg, cr: Math.round(cr*100)/100, fs: cs.fontSize, stroke}); }
 return out; }"""
async def report(label):
    f = await page.evaluate(FACES); print(f"[{TAG}] {label} faces:", f)
    return f
async def contrast(label):
    c = await page.evaluate(CONTRAST)
    emer = [x for x in c if "14, 159, 110" in x["bg"]]
    low = [x for x in emer if x["cr"] < 4.5 and x["stroke"] in ("0px", None)]
    print(f"[{TAG}] {label} texts on emerald:", emer)
    ok(not low, f"[{TAG}] {label} text on emerald contrast >=4.5 (unstroked) low={low}")
try:
    await page.set_viewport_size({"width": W, "height": H})
    await page.goto(BASE, wait_until="networkidle")
    await page.fill('[data-testid=dream-input]', 'I want to become a poet')
    await page.evaluate("() => { const seq = [0.03, 0.02, 0.5, 0.6, 0.7, 0.8, 0.01, 0.55, 0.65, 0.75, 0.85, 0.95]; const o = Math.random; Math.random = () => seq.length ? seq.shift() : o(); }")
    await page.click('[data-testid=generate-button]')
    await page.wait_for_selector('[data-testid=fight-button]', timeout=30000); await page.wait_for_timeout(1500)
    f = await report("intro")
    ri = [x for x in f if x["src"] and "rishtedaar" in x["src"]]
    mi = [x for x in f if x["src"] and "mummy" in x["src"]]
    ok(ri and ri[0]["src"].endswith("rishtedaar_taunt.webp") and ri[0]["halo"] == "rgb(205, 239, 221)" and ri[0]["loaded"], f"[{TAG}] intro Rishtedaar taunt art + mint halo {ri[:1]}")
    ok(mi and mi[0]["halo"] == "rgb(255, 231, 163)", f"[{TAG}] intro Mummy pale yellow halo {mi[:1]}")
    await page.screenshot(path=f"{OUT}/intro-{TAG}.jpg", quality=40, type="jpeg")
    iov = await page.evaluate("""() => { const zs = [...document.querySelectorAll('.story-frame .zz')].map(z => z.getBoundingClientRect());
      const els = [...document.querySelectorAll('[data-testid=story-card] *')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) || e.tagName === 'BUTTON');
      const o = []; for (const e of els) { const r = e.getBoundingClientRect(); if (!r.height) continue; for (const z of zs) if (r.left < z.right && z.left < r.right && r.top < z.bottom && z.top < r.bottom) o.push((e.dataset.testid || e.className || e.tagName) + ' "' + e.textContent.trim().slice(0, 30) + '" ' + Math.round(Math.min(r.bottom, z.bottom) - Math.max(r.top, z.top)) + 'px'); }
      return {o, H: innerHeight, sh: document.scrollingElement.scrollHeight}; }""")
    ok(not iov["o"], f"[{TAG}] intro text/buttons clear of zig-zags {iov}")
    await page.click('[data-testid=fight-button]')
    await page.wait_for_selector('[data-testid=reply-smart]:not([disabled])', timeout=30000); await page.wait_for_timeout(1500)
    f = await report("fight")
    main = await page.evaluate("(() => { const e = document.querySelector('.f2-char'); return {src: e.querySelector('img').getAttribute('src'), halo: e.querySelector('.char-halo') && getComputedStyle(e.querySelector('.char-halo')).backgroundColor, slideBg: getComputedStyle(document.querySelector('[data-testid=story-card] > section')).backgroundColor, cardBg: getComputedStyle(document.querySelector('[data-testid=story-screen]')).backgroundColor, enemy: document.querySelector('[data-testid=hud-enemy]')?.innerText}; })()")
    print(f"[{TAG}] fight main:", main)
    ok(main["src"].endswith("rishtedaar_taunt.webp") and main["halo"] == "rgb(205, 239, 221)", f"[{TAG}] fight taunt art + mint halo")
    ok("14, 159, 110" in main["slideBg"] or "14, 159, 110" in main["cardBg"], f"[{TAG}] slide colour emerald {main['slideBg']} / {main['cardBg']}")
    await contrast("fight")
    await page.screenshot(path=f"{OUT}/fight-rishtedaar-{TAG}.png", full_page=False)
    await page.click('[data-testid=reply-savage]'); await page.wait_for_timeout(2500)
    await page.wait_for_selector('[data-testid=next-button]', timeout=8000); await page.wait_for_timeout(900)
    ko = await page.evaluate("document.querySelector('.f2-char img').getAttribute('src')")
    ok(ko.endswith("rishtedaar_ko.webp"), f"[{TAG}] KO art {ko}")
    await contrast("ko")
    await page.screenshot(path=f"{OUT}/ko-rishtedaar-{TAG}.jpg", quality=40, type="jpeg")
    if await page.locator('[data-testid=share-button]').count():
        await page.click('[data-testid=share-button]', force=True)
        await page.wait_for_selector('[data-testid=share-preview]', timeout=20000); await page.wait_for_timeout(500)
        src = await page.locator('[data-testid=share-preview]').get_attribute('src')
        open(f"{OUT}/share-rishtedaar-{TAG}.png", "wb").write(base64.b64decode(src.split(",")[1]))
        ok(src.startswith("data:image/png"), f"[{TAG}] Rishtedaar share card PNG len={len(src)}")
        await page.click('[data-testid=share-close]'); await page.wait_for_timeout(600)
    else:
        ok(False, f"[{TAG}] no share-button on KO")
    # Mummy fight
    await page.click('[data-testid=next-button]', force=True); await page.wait_for_timeout(1500)
    await page.wait_for_selector('[data-testid=reply-smart]:not([disabled])', timeout=15000); await page.wait_for_timeout(1000)
    mm = await page.evaluate("(() => { const e = document.querySelector('.f2-char'); return {src: e.querySelector('img').getAttribute('src'), halo: e.querySelector('.char-halo') && getComputedStyle(e.querySelector('.char-halo')).backgroundColor}; })()")
    ok(mm["src"].endswith("mummy_taunt.webp") and mm["halo"] == "rgb(255, 231, 163)", f"[{TAG}] Mummy fight art + pale yellow halo {mm}")
    await page.screenshot(path=f"{OUT}/fight-mummy-{TAG}.jpg", quality=40, type="jpeg")
    for k in ("smart", "savage"):
        await page.click(f'[data-testid=reply-{k}]:not([disabled])'); await page.wait_for_timeout(1800)
    await page.wait_for_selector('[data-testid=next-button]', timeout=8000); await page.wait_for_timeout(600)
    # skip remaining fights quickly
    for _ in range(4):
        if await page.locator('[data-testid=slide-summary]').count(): break
        await page.click('[data-testid=next-button]', force=True); await page.wait_for_timeout(1500)
        if await page.locator('[data-testid=slide-summary]').count(): break
        await page.wait_for_selector('[data-testid=reply-smart]:not([disabled])', timeout=15000); await page.wait_for_timeout(800)
        for k in ("smart", "savage"):
            if await page.locator(f'[data-testid=reply-{k}]:not([disabled])').count():
                await page.click(f'[data-testid=reply-{k}]:not([disabled])'); await page.wait_for_timeout(1800)
        await page.wait_for_selector('[data-testid=next-button]', timeout=8000); await page.wait_for_timeout(600)
    ok(await page.locator('[data-testid=slide-summary]').count() == 1, f"[{TAG}] summary shown")
    f = await report("summary")
    rs = [x for x in f if x["src"] and "rishtedaar" in x["src"]]
    ok(bool(rs) and all(x["loaded"] for x in rs), f"[{TAG}] summary Rishtedaar art {rs}")
    await page.screenshot(path=f"{OUT}/summary-{TAG}.jpg", quality=40, type="jpeg")
    await page.click('[data-testid=share-wrapped-button]')
    await page.wait_for_selector('[data-testid=share-preview]', timeout=20000); await page.wait_for_timeout(500)
    src = await page.locator('[data-testid=share-preview]').get_attribute('src')
    open(f"{OUT}/share-wrapped-{TAG}.png", "wb").write(base64.b64decode(src.split(",")[1]))
    ok(src.startswith("data:image/png"), f"[{TAG}] wrapped share PNG len={len(src)}")
    await page.click('[data-testid=share-close]'); await page.wait_for_timeout(500)
    # per-fight share card for Rishtedaar, if a share button exists on the summary
    btns = await page.evaluate("[...document.querySelectorAll('[data-testid]')].map(e => e.dataset.testid).filter(t => /share/.test(t))")
    print(f"[{TAG}] share testids on summary:", btns)
except Exception as e:
    ok(False, f"[{TAG}] EXCEPTION {e}")
    await page.screenshot(path=f"{OUT}/err-{TAG}.jpg", quality=40, type="jpeg")
print("bad:", bad)
print(f"SUMMARY pass={len(res['pass'])} fail={len(res['fail'])}", res["fail"])
