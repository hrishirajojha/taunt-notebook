# Iteration 16 playwright flow (paste into browser_automation): v6 reference-match fight screen, nav removal, Enter=data-primary
# Deterministic chars via Math.random override: Rishtedaar (1R win), Mummy (2R lose -> REMATCH), Papa (2R win). /api/fight + /api/regenerate mocked.
import json, os
BASE = "https://taunt-notebook--1f1fbuvx.preview.emergentagent.com"
OUT = "/tmp/share-samples"  # copy to /app/frontend/public/share-samples afterwards: writing into public/ triggers dev-server live reload mid-test
os.makedirs(OUT, exist_ok=True)
W, H, TAG = VIEW  # set VIEW = (1440, 900, "1440") before pasting
R1 = {"taunt": "Shayar banoge? Shaadi kab karoge beta, ya poori zindagi tanhaai pe hi sher likhoge?",
      "smart": "Aunty, shaadi ka card bhi main khud likhunga.",
      "savage": "Tanhaai manzoor hai Aunty, aap jaise rishtedaaron ki mehfil se toh behtar hai."}
def two(p):
    return [{"taunt": f"{p} R1: Shayari se ghar chalega kya beta?", "smart": "Ghar nahi, dil chalega Mummy.", "savage": "Aapke taane se toh chal hi raha hai."},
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
    d = {"character": b["character"], "outcome": "win", "counter": None, "rounds": two("REMATCH")}
    await route.fulfill(status=200, content_type="application/json", body=json.dumps(d))
await page.route("**/api/fight", on_fight)
await page.route("**/api/regenerate", on_regen)
bad = []
page.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
LAY = """() => { const R = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return {t: Math.round(r.top), b: Math.round(r.bottom), l: Math.round(r.left), r: Math.round(r.right)}; };
 const parts = {hud: R('.hud2'), char: R('.f2-char'), bubble: R('.say-bubble'), smart: R('[data-testid=reply-smart]'), savage: R('[data-testid=reply-savage]'), close: R('[data-testid=close-story]'), chun: R('[data-testid=chun-label]')};
 const ov = []; const k = Object.keys(parts);
 for (let i=0;i<k.length;i++) for (let j=i+1;j<k.length;j++){const a=parts[k[i]],b=parts[k[j]]; if(k[j]!=='chun'&&a&&b&&a.l<b.r&&b.l<a.r&&a.t<b.b&&b.t<a.b) ov.push(k[i]+'/'+k[j]+':'+(Math.min(a.r,b.r)-Math.max(a.l,b.l))+'x'+(Math.min(a.b,b.b)-Math.max(a.t,b.t)));}
 const off = k.filter(x => parts[x] && (parts[x].t < 0 || parts[x].b > innerHeight || parts[x].l < 0 || parts[x].r > innerWidth));
 const clip = [...document.querySelectorAll('.reply-text, .say-taunt')].filter(t => t.scrollHeight > t.clientHeight + 1 || t.scrollWidth > t.clientWidth + 1).length;
 return {W: innerWidth, H: innerHeight, parts, overlaps: ov, offscreen: off, textClip: clip, docScroll: document.documentElement.scrollHeight > innerHeight + 1}; }"""
SLIDE = "() => document.querySelector('[data-testid=story-card] > section')?.getAttribute('data-testid')"
async def no_nav_change(label):
    s0 = await page.evaluate(SLIDE)
    print("elements at tap points:", await page.evaluate(f"[document.elementFromPoint({W*0.92},{H*0.5})?.outerHTML.slice(0,120), document.elementFromPoint({W*0.05},{H*0.5})?.outerHTML.slice(0,120)]"))
    await page.mouse.click(W * 0.92, H * 0.5); await page.wait_for_timeout(300); print("  after right tap:", await page.evaluate(SLIDE))
    await page.mouse.click(W * 0.05, H * 0.5); await page.wait_for_timeout(300); print("  after left tap:", await page.evaluate(SLIDE))
    await page.keyboard.press("ArrowRight"); await page.wait_for_timeout(300); print("  after ArrowRight:", await page.evaluate(SLIDE), await page.evaluate("document.activeElement?.outerHTML.slice(0,100)"))
    await page.mouse.move(W * 0.85, H * 0.45); await page.mouse.down(); await page.mouse.move(W * 0.1, H * 0.45, steps=8); await page.mouse.up()
    await page.evaluate("""() => { const el = document.querySelector('[data-testid=story-card]'); try { const t1 = new Touch({identifier: 1, target: el, clientX: innerWidth*0.9, clientY: 300}); const t2 = new Touch({identifier: 1, target: el, clientX: innerWidth*0.1, clientY: 300});
      el.dispatchEvent(new TouchEvent('touchstart', {touches: [t1], changedTouches: [t1], bubbles: true})); el.dispatchEvent(new TouchEvent('touchmove', {touches: [t2], changedTouches: [t2], bubbles: true})); el.dispatchEvent(new TouchEvent('touchend', {touches: [], changedTouches: [t2], bubbles: true})); } catch (e) {} }""")
    await page.wait_for_timeout(400)
    s1 = await page.evaluate(SLIDE)
    ok(s0 == s1, f"[{TAG}] {label}: tap/ArrowRight/swipe kept slide ({s0} -> {s1})")
async def hud_check(exp_pos, total):
    t = (await page.locator('[data-testid=hud-pos] b').inner_text()).strip()
    dots = await page.locator('.hud-dots i').count()
    you = await page.locator('.hud2').inner_text()
    ok(t == f"{exp_pos}/{total}" and dots == total and "YOU" in you and await page.locator('.vs-burst').count() == 1, f"[{TAG}] HUD pos={t} dots={dots} YOU={'YOU' in you}")
async def pick(kind):
    await page.click(f'[data-testid=reply-{kind}]:not([disabled])'); await page.wait_for_timeout(1700)
try:
    await page.set_viewport_size({"width": W, "height": H})
    await page.goto(BASE, wait_until="networkidle")
    await page.fill('[data-testid=dream-input]', 'I want to become a poet')
    # Math.random sequence for shuffle(CHARACTERS): Rishtedaar(6) < Mummy(1) < Papa(0) < rest
    await page.evaluate("() => { const seq = [0.03, 0.02, 0.5, 0.6, 0.7, 0.8, 0.01, 0.55, 0.65, 0.75, 0.85, 0.95]; const o = Math.random; Math.random = () => seq.length ? seq.shift() : o(); }")
    await page.click('[data-testid=generate-button]')
    await page.wait_for_selector('[data-testid=fight-button]', timeout=30000)
    ok(await page.locator('.nav-arrow, [data-testid=nav-prev], [data-testid=nav-next]').count() == 0, f"[{TAG}] no nav arrows on intro")
    await page.wait_for_timeout(1500)
    await no_nav_change("intro")
    await page.evaluate("() => document.activeElement && document.activeElement.blur()")
    await page.keyboard.press("Enter")
    await page.wait_for_selector('[data-testid=reply-smart]', timeout=30000)
    ok(True, f"[{TAG}] Enter on intro triggered FIGHT")
    await page.wait_for_selector('[data-testid=reply-smart]:not([disabled])', timeout=10000); await page.wait_for_timeout(1500)
    ok(await page.locator('.nav-arrow, [data-testid=nav-prev], [data-testid=nav-next]').count() == 0, f"[{TAG}] no nav arrows on fight")
    chun = await page.locator('[data-testid=chun-label]').inner_text()
    hl = await page.locator('[data-testid=chun-label] mark.hl').inner_text()
    hlc = await page.evaluate("getComputedStyle(document.querySelector('[data-testid=chun-label] mark.hl')).color")
    ok(" ".join(chun.split()) == "choose your answer 👇" and hl == "your answer" and hlc == "rgb(255, 255, 255)", f"[{TAG}] chun label '{chun}' hl='{hl}' color={hlc}")
    tt = await page.locator('[data-testid=taunt-text]').inner_text()
    ok(tt == R1["taunt"], f"[{TAG}] first fight taunt text")
    name = await page.locator('[data-testid=hud-enemy]').inner_text()
    print("enemy label:", name)
    await hud_check(1, 5)
    lay = await page.evaluate(LAY); print("LAYOUT R1", lay)
    ok(not lay["overlaps"] and not lay["offscreen"] and lay["textClip"] == 0, f"[{TAG}] fight R1 layout clean")
    await page.screenshot(path=f"{OUT}/fight-{TAG}.png", full_page=False)
    await no_nav_change("fight R1")
    await pick("savage"); await page.wait_for_timeout(1200)
    ko_src = await page.evaluate("document.querySelector('.f2-char img').getAttribute('src')")
    ok(ko_src.endswith("rishtedaar_ko.webp"), f"[{TAG}] KO image swap {ko_src}")
    await page.wait_for_selector('[data-testid=next-button]', timeout=8000); await page.wait_for_timeout(800)
    ok(await page.locator('[data-testid=bolti-stamp]').count() == 1, f"[{TAG}] BOLTI BAND stamp")
    nxt = await page.locator('[data-testid=next-button]').inner_text(); print("next:", nxt)
    print("KO LAYOUT", await page.evaluate(LAY))
    await page.screenshot(path=f"{OUT}/fight-ko-{TAG}.png", full_page=False)
    await no_nav_change("after KO")
    # Enter -> next-button (data-primary) ; focus is auto-placed on next button, so blur first
    await page.evaluate("() => document.activeElement && document.activeElement.blur()")
    await page.keyboard.press("Enter"); await page.wait_for_timeout(1500)
    s = await page.evaluate(SLIDE); ok(s == "slide-mummy", f"[{TAG}] Enter after win -> next fight ({s})")
    await page.wait_for_selector('[data-testid=reply-smart]:not([disabled])', timeout=10000); await page.wait_for_timeout(1200)
    await hud_check(2, 5)
    await pick("smart"); await page.wait_for_timeout(600)
    await hud_check(3, 5)
    print("LAYOUT Mummy R2", await page.evaluate(LAY))
    await pick("savage")
    await page.wait_for_selector('[data-testid=rematch-button]', timeout=8000); await page.wait_for_timeout(800)
    ko_src = await page.evaluate("document.querySelector('.f2-char img').getAttribute('src')")
    ok(ko_src.endswith("mummy_taunt.webp"), f"[{TAG}] loss keeps taunt image {ko_src}")
    ok(await page.locator('[data-testid=log-counter]').count() == 1, f"[{TAG}] counter shown on loss")
    await page.evaluate("() => document.activeElement && document.activeElement.blur()")
    await page.keyboard.press("Enter"); await page.wait_for_timeout(2500)
    t = await page.locator('[data-testid=taunt-text]').count()
    tt = await page.locator('[data-testid=taunt-text]').inner_text() if t else ""
    ok("REMATCH" in tt, f"[{TAG}] Enter after loss -> REMATCH regenerated ('{tt[:30]}')")
    await page.wait_for_selector('[data-testid=reply-smart]:not([disabled])', timeout=10000); await page.wait_for_timeout(1000)
    await pick("smart"); await page.wait_for_timeout(500); await pick("savage")
    await page.wait_for_selector('[data-testid=next-button]', timeout=8000); await page.wait_for_timeout(600)
    await page.click('[data-testid=next-button]', force=True); await page.wait_for_timeout(1500)
    s = await page.evaluate(SLIDE); ok(s == "slide-papa", f"[{TAG}] AGLA -> papa ({s})")
    await page.wait_for_selector('[data-testid=reply-smart]:not([disabled])', timeout=10000); await page.wait_for_timeout(1000)
    await hud_check(4, 5)
    await pick("savage"); await page.wait_for_timeout(500); await hud_check(5, 5); await pick("savage")
    await page.wait_for_selector('[data-testid=next-button]', timeout=8000); await page.wait_for_timeout(600)
    nxt = await page.locator('[data-testid=next-button]').inner_text()
    ok("RESULT DEKH" in nxt, f"[{TAG}] last fight next = '{nxt}'")
    await page.click('[data-testid=next-button]', force=True); await page.wait_for_timeout(1500)
    ok(await page.locator('[data-testid=slide-summary]').count() == 1, f"[{TAG}] summary shown")
    await page.click('[data-testid=share-wrapped-button]')
    await page.wait_for_selector('[data-testid=share-preview]', timeout=20000)
    src = await page.locator('[data-testid=share-preview]').get_attribute('src')
    ok(src.startswith("data:image/png") and len(src) > 50000, f"[{TAG}] share PNG generated len={len(src)}")
    async with page.expect_download(timeout=10000) as dl:
        await page.click('[data-testid=share-save]')
    d = await dl.value; ok(d.suggested_filename.endswith(".png"), f"[{TAG}] download {d.suggested_filename}")
    await page.click('[data-testid=share-close]'); await page.wait_for_timeout(500)
    await page.click('[data-testid=close-story]'); await page.wait_for_timeout(1000)
    ok(await page.locator('[data-testid=home-screen]').count() == 1, f"[{TAG}] close -> home")
except Exception as e:
    ok(False, f"[{TAG}] EXCEPTION {e}")
    await page.screenshot(path=f".screenshots/err_{TAG}.jpg", quality=40, full_page=False)
print("bad:", bad)
print(f"SUMMARY pass={len(res['pass'])} fail={len(res['fail'])}", res["fail"])
