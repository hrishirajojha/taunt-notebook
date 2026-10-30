# Iteration 17: mobile story screens (intro, fight, KO, loss, summary) - no page scroll, zig-zags at edges and not over content.
# Same /api/fight mock + Math.random char-order override as flow_v16. Exec-wrapper: ns={'page':page,'VIEW':(390,844,'390')}
import json
BASE = "https://taunt-notebook--1f1fbuvx.preview.emergentagent.com"
W, H, TAG = VIEW
R1 = {"taunt": "Shayar banoge? Shaadi kab karoge beta, ya poori zindagi tanhaai pe hi sher likhoge?",
      "smart": "Aunty, shaadi ka card bhi main khud likhunga.",
      "savage": "Tanhaai manzoor hai Aunty, aap jaise rishtedaaron ki mehfil se toh behtar hai."}
def two(p):
    return [{"taunt": f"{p} R1: Shayari se ghar chalega kya beta? paisa?", "smart": "Ghar nahi, dil chalega Mummy.", "savage": "Aapke taane se toh chal hi raha hai."},
            {"taunt": f"{p} R2: Sharma ji ka beta toh engineer hai!", "smart": "Unka beta meri shayari padhta hai.", "savage": "Toh unhi ko goad le lo phir."}]
FIGHTS = {"Rishtedaar": {"outcome": "win", "counter": None, "rounds": [R1]},
          "Mummy": {"outcome": "lose", "counter": "Pehle khaana kha le, phir shayari karna.", "rounds": two("MUMMY")},
          "Papa": {"outcome": "win", "counter": None, "rounds": two("PAPA")}}
res = {"pass": [], "fail": []}
def ok(c, m):
    (res["pass"] if c else res["fail"]).append(m); print(("PASS " if c else "FAIL ") + m)
async def on_fight(route):
    b = json.loads(route.request.post_data); d = dict(FIGHTS[b["character"]]); d["character"] = b["character"]
    await route.fulfill(status=200, content_type="application/json", body=json.dumps(d))
async def on_regen(route):
    b = json.loads(route.request.post_data)
    await route.fulfill(status=200, content_type="application/json", body=json.dumps({"character": b["character"], "outcome": "win", "counter": None, "rounds": two("REMATCH")}))
await page.route("**/api/fight", on_fight)
await page.route("**/api/regenerate", on_regen)
CHK = """() => { const vis = e => { const r = e.getBoundingClientRect(); if (!(r.width > 0 && r.height > 0)) return false; for (let a = e; a; a = a.parentElement) { const s = getComputedStyle(a); if (s.display === 'none' || s.visibility === 'hidden') return false; } return true; };
 const slide = document.querySelector('[data-testid=story-card] > section');
 const zz = [...document.querySelectorAll('.zz')].filter(vis).map(e => { const r = e.getBoundingClientRect(); return {cls: e.getAttribute('class'), t: r.top, b: r.bottom, l: r.left, r: r.right, inSlide: slide ? slide.contains(e) : false}; });
 const sels = ['.hud2', '.f2-char', '.say-bubble', '[data-testid=reply-smart]', '[data-testid=reply-savage]', '[data-testid=next-button]', '[data-testid=rematch-button]', '[data-testid=close-story]', '[data-testid=fight-button]', '[data-testid=intro-dream]', '[data-testid=intro-round-label]', '[data-testid=ready-sticker]', '[data-testid=intro-help]', '.stats > *', '[data-testid=victory-label]', '.sum-title', '[data-testid=share-wrapped-button]', '.sum-links', '[data-testid=story-progress]', '[data-testid=bolti-stamp]', '[data-testid=fight-log]', '[data-testid=log-counter]'];
 const content = []; for (const s of sels) for (const e of document.querySelectorAll(s)) { const r = e.getBoundingClientRect(); if (r.height > 0 && getComputedStyle(e).display !== 'none') content.push({s, t: r.top, b: r.bottom, l: r.left, r: r.right}); }
 const ov = []; for (const z of zz) for (const c of content) if (c.l < z.r && z.l < c.r && c.t < z.b && z.t < c.b) ov.push(c.s + '/' + z.cls + ':' + Math.round(Math.min(c.b, z.b) - Math.max(c.t, z.t)));
 const edge = zz.filter(z => !(Math.abs(z.t) < 1.5 || Math.abs(z.b - innerHeight) < 1.5)).map(z => z.cls + '@' + Math.round(z.t));
 const off = content.filter(c => c.t < -1 || c.b > innerHeight + 1).map(c => c.s + ':' + Math.round(c.t) + '-' + Math.round(c.b));
 return {slide: slide?.getAttribute('data-testid'), sh: document.scrollingElement.scrollHeight, H: innerHeight, zzCount: zz.length, zz: zz.map(z => z.cls.replace('zz ', '') + '@' + Math.round(z.t) + '-' + Math.round(z.b)), ov, edge, off}; }"""
async def check(label, expect_zz=None):
    await page.wait_for_timeout(500)
    g = await page.evaluate(CHK); print(f"[{TAG}] {label}:", g)
    ok(g["sh"] <= g["H"] + 1, f"[{TAG}] {label}: no page scroll sh={g['sh']} H={g['H']}")
    ok(not g["ov"] and not g["edge"], f"[{TAG}] {label}: zz at edges & no overlap zz={g['zz']} ov={g['ov']} edge={g['edge']}")
    ok(not g["off"], f"[{TAG}] {label}: content on-screen off={g['off']}")
    if expect_zz is not None:
        ok((g["zzCount"] > 0) == expect_zz, f"[{TAG}] {label}: zig-zag present={g['zzCount'] > 0} expected={expect_zz}")
    await page.screenshot(path=f".screenshots/v17_{TAG}_{label}.jpg", quality=40, full_page=False)
async def pick(kind):
    await page.wait_for_selector(f'[data-testid=reply-{kind}]:not([disabled])', timeout=10000)
    await page.click(f'[data-testid=reply-{kind}]:not([disabled])'); await page.wait_for_timeout(1700)
try:
    await page.set_viewport_size({"width": W, "height": H})
    await page.goto(BASE, wait_until="networkidle")
    await page.fill('[data-testid=dream-input]', 'I want to become a poet')
    await page.evaluate("() => { const seq = [0.03, 0.02, 0.5, 0.6, 0.7, 0.8, 0.01, 0.55, 0.65, 0.75, 0.85, 0.95]; const o = Math.random; Math.random = () => seq.length ? seq.shift() : o(); }")
    await page.click('[data-testid=generate-button]')
    await page.wait_for_selector('[data-testid=fight-button]', timeout=30000); await page.wait_for_timeout(1500)
    await check("intro", True)
    await page.click('[data-testid=fight-button]')
    await page.wait_for_selector('[data-testid=reply-smart]:not([disabled])', timeout=15000); await page.wait_for_timeout(1500)
    await check("fight_r1", False)
    await pick("savage"); await page.wait_for_selector('[data-testid=next-button]', timeout=8000); await page.wait_for_timeout(1200)
    await check("ko")
    await page.click('[data-testid=next-button]', force=True); await page.wait_for_timeout(1500)
    await pick("smart"); await pick("savage")
    await page.wait_for_selector('[data-testid=rematch-button]', timeout=8000); await page.wait_for_timeout(1200)
    await check("loss")
    await page.click('[data-testid=rematch-button]', force=True); await page.wait_for_timeout(2500)
    await pick("smart"); await pick("savage")
    await page.wait_for_selector('[data-testid=next-button]', timeout=8000); await page.wait_for_timeout(600)
    await page.click('[data-testid=next-button]', force=True); await page.wait_for_timeout(1500)
    await pick("savage"); await pick("savage")
    await page.wait_for_selector('[data-testid=next-button]', timeout=8000); await page.wait_for_timeout(600)
    await page.click('[data-testid=next-button]', force=True); await page.wait_for_timeout(1800)
    ok(await page.locator('[data-testid=slide-summary]').count() == 1, f"[{TAG}] summary reached")
    await check("summary", True)
except Exception as e:
    ok(False, f"[{TAG}] EXCEPTION {e}")
    await page.screenshot(path=f".screenshots/v17_err_{TAG}.jpg", quality=40, full_page=False)
print(f"SUMMARY pass={len(res['pass'])} fail={len(res['fail'])}", res["fail"])
