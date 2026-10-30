# Iteration 18: mobile in-flow zig-zags (.home > .home-zz), keyboard-height simulation, tablet/short desktop/desktop checks + videos.
# Run via browser_automation exec wrapper: ns={'page':page}; exec('async def __run():\n'+textwrap.indent(src,'    '), ns); await ns['__run']()
import os, shutil
BASE = "https://taunt-notebook--1f1fbuvx.preview.emergentagent.com"
VID = "/tmp/vid18"
os.makedirs(VID, exist_ok=True)
res = {"pass": [], "fail": []}
def ok(c, m):
    (res["pass"] if c else res["fail"]).append(m); print(("PASS " if c else "FAIL ") + m)
UA_PIXEL = "Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Mobile Safari/537.36"
UA_IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1"
# (name, viewport, dpr, ua, keyboard height)
DEVICES = [("android", {"width": 412, "height": 915}, 2.625, UA_PIXEL, 520),
           ("iphone", {"width": 390, "height": 664}, 3, UA_IPHONE, 360)]  # Playwright 'iPhone 14' descriptor viewport 390x664
GEO = """() => { const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return {t: r.top, b: r.bottom, l: r.left, r: r.right, h: r.height}; };
 const Q = s => R(document.querySelector(s));
 const home = document.querySelector('.home'); const kids = [...home.children];
 const zt = Q('.home > .zz-top'), zb = Q('.home > .zz-bottom'), ft = Q('.home-footer');
 const content = [...document.querySelectorAll('.title-wrap, .samjhe, .rx-cloud, .rx-hero, .rx-bubble, .hiw, .home-footer, [data-testid=dream-input], .headline, .title-zone, .tb, .title, .t-say, .hand-hint')].map(e => { const r = e.getBoundingClientRect(); const n = e.className.baseVal ?? e.className; return {n: String(n).slice(0, 24), t: r.top, b: r.bottom, l: r.left, r: r.right, vis: getComputedStyle(e).display !== 'none' && getComputedStyle(e).visibility !== 'hidden' && r.height > 0}; }).filter(x => x.vis);
 const ov = []; for (const z of [zt, zb]) for (const c of content) if (z && c.l < z.r && z.l < c.r && c.t < z.b && z.t < c.b) ov.push(c.n + ':' + Math.round(Math.min(c.b, z.b) - Math.max(c.t, z.t)));
 const topMin = Math.min(...content.filter(c => /^(tb|title|samjhe|t-say|title-wrap)/.test(c.n) && !/title-zone/.test(c.n)).map(c => c.t));
 const tbTop = Math.min(...[...document.querySelectorAll('.tb, .samjhe, .title, .t-say')].map(e => e.getBoundingClientRect()).filter(r => r.height > 0).map(r => r.top));
 const se = document.scrollingElement;
 return {sy: scrollY, H: innerHeight, W: innerWidth, sh: se.scrollHeight, zt, zb, ft, ov, tbTop, gapTop: zt ? tbTop - zt.b : null,
   posT: zt && getComputedStyle(document.querySelector('.home > .zz-top')).position, posB: zb && getComputedStyle(document.querySelector('.home > .zz-bottom')).position,
   firstIsTop: kids[0]?.classList.contains('zz-top'), lastIsBottom: kids[kids.length - 1]?.classList.contains('zz-bottom'),
   bottomAfterFooter: kids.indexOf(document.querySelector('.home > .zz-bottom')) > kids.indexOf(document.querySelector('.home-footer')) || !!(document.querySelector('.home-footer').compareDocumentPosition(document.querySelector('.home > .zz-bottom')) & 4),
   homeB: R(home).b, inp: Q('[data-testid=dream-input]'), vv: visualViewport ? visualViewport.height : null, frames: document.querySelectorAll('.home .frame').length}; }"""
async def sweep(p, tag, both=True, step=120):
    g = await p.evaluate(GEO); maxy = g["sh"] - g["H"]
    ys = list(range(0, max(maxy, 0) + 1, step)) + [max(maxy, 0)]
    order = ys + ys[::-1] if both else ys
    bad = []
    for y in order:
        await p.evaluate(f"window.scrollTo(0, {y})"); await p.wait_for_timeout(50)
        g = await p.evaluate(GEO); sy = g["sy"]; at_end = sy >= g["sh"] - g["H"] - 1
        if abs(g["zt"]["t"] + sy) > 1: bad.append(f"y={sy} zz-top.top={g['zt']['t']:.1f}")
        if g["zb"]["t"] < g["ft"]["b"] - 0.5: bad.append(f"y={sy} zz-bottom above footer")
        if abs(g["zb"]["b"] - (g["sh"] - sy)) > 1.5: bad.append(f"y={sy} zz-bottom not at doc end ({g['zb']['b']:.0f} vs {g['sh'] - sy})")
        if not at_end and g["zb"]["t"] < g["H"] - 0.5: bad.append(f"y={sy} zz-bottom visible mid-scroll top={g['zb']['t']:.0f}")
        if g["ov"]: bad.append(f"y={sy} overlap {g['ov']}")
    ok(not bad, f"[{tag}] {len(order)} scroll steps (maxy={maxy}) no overlap, zz only at doc edges" + ("" if not bad else f" issues={bad[:6]}"))
async def run_device(name, vp, dpr, ua, kbh):
    os.makedirs(f"{VID}/{name}", exist_ok=True)
    ctx = await page.context.browser.new_context(viewport=vp, device_scale_factor=dpr, is_mobile=True, has_touch=True, user_agent=ua, record_video_dir=f"{VID}/{name}", record_video_size=vp)
    p = await ctx.new_page()
    try:
        await p.goto(BASE, wait_until="networkidle")
        # title animation gap sampling (top zig-zag vs burst/title/sticker)
        gaps = []
        for i in range(30):
            g = await p.evaluate(GEO); gaps.append(round(g["gapTop"], 1)); await p.wait_for_timeout(120)
        ok(min(gaps) >= 16, f"[{name}] title/tb/sticker top - zz-top bottom >= 16 during anim (min={min(gaps)} final={gaps[-1]})")
        g = await p.evaluate(GEO)
        print(f"[{name}] struct posT={g['posT']} posB={g['posB']} first={g['firstIsTop']} last={g['lastIsBottom']} afterFooter={g['bottomAfterFooter']} frames={g['frames']} sh={g['sh']} H={g['H']}")
        ok(g["firstIsTop"] and g["lastIsBottom"] and g["bottomAfterFooter"], f"[{name}] zz-top first child, zz-bottom last child after footer")
        ok(g["posT"] == "relative" and g["posB"] == "relative", f"[{name}] zz position top={g['posT']} bottom={g['posB']}")
        await sweep(p, name, True)
        # keyboard simulation
        await p.evaluate("window.scrollTo(0,0)"); await p.wait_for_timeout(300)
        await p.tap('[data-testid=dream-input]'); await p.wait_for_timeout(100)
        await p.set_viewport_size({"width": vp["width"], "height": kbh}); await p.wait_for_timeout(900)
        g = await p.evaluate(GEO)
        ratio = g["inp"]["t"] / g["H"]
        print(f"[{name}] kb: H={g['H']} vv={g['vv']} sy={g['sy']} inputTop={g['inp']['t']:.0f} ratio={ratio:.2f} zbTop={g['zb']['t']:.0f}")
        ok(0.2 <= ratio <= 0.45, f"[{name}] keyboard open: input top at {ratio:.2f} of innerHeight (~1/3)")
        ok(g["zb"]["t"] >= g["H"] and abs(g["zb"]["b"] - (g["sh"] - g["sy"])) < 1.5 and not g["ov"], f"[{name}] keyboard open: zz-bottom at doc end, not near input (zbTop={g['zb']['t']:.0f}, H={g['H']}) ov={g['ov']}")
        await p.screenshot(path=f"{VID}/{name}-kb.jpg", quality=40, type="jpeg")
        await p.keyboard.type("I want to become a poet", delay=60); await p.wait_for_timeout(400)
        v = await p.input_value('[data-testid=dream-input]'); ok(v == "I want to become a poet", f"[{name}] typed '{v}'")
        g = await p.evaluate(GEO); ok(not g["ov"] and g["zb"]["t"] >= g["H"], f"[{name}] after typing no zz near input ov={g['ov']}")
        await p.evaluate("document.activeElement.blur()"); await p.wait_for_timeout(200)
        await p.set_viewport_size(vp); await p.wait_for_timeout(600)
        await sweep(p, f"{name}-after-kb", True)
        # late keyboard variant: shrink after the 350ms onFocus timer already fired
        await p.evaluate("window.scrollTo(0,0)"); await p.wait_for_timeout(300)
        await p.tap('[data-testid=dream-input]'); await p.wait_for_timeout(500)
        await p.set_viewport_size({"width": vp["width"], "height": kbh}); await p.wait_for_timeout(800)
        g = await p.evaluate(GEO); r2 = g["inp"]["t"] / g["H"]
        print(f"[{name}] LATE keyboard (resize after 500ms): inputTop={g['inp']['t']:.0f} H={g['H']} ratio={r2:.2f} visible={0 <= g['inp']['t'] < g['H']}")
        await p.evaluate("document.activeElement.blur()"); await p.set_viewport_size(vp); await p.wait_for_timeout(500)
        # slow video sweep
        await p.evaluate("window.scrollTo(0,0)"); await p.wait_for_timeout(600)
        g = await p.evaluate(GEO); maxy = g["sh"] - g["H"]; n = 40
        for i in range(1, n + 1):
            await p.evaluate(f"window.scrollTo(0, {round(maxy * i / n)})"); await p.wait_for_timeout(90)
        await p.wait_for_timeout(600)
        await p.screenshot(path=f"{VID}/{name}-bottom.jpg", quality=40, type="jpeg")
        for i in range(n - 1, -1, -1):
            await p.evaluate(f"window.scrollTo(0, {round(maxy * i / n)})"); await p.wait_for_timeout(90)
        await p.wait_for_timeout(600)
        await p.screenshot(path=f"{VID}/{name}-top.jpg", quality=40, type="jpeg")
    except Exception as e:
        ok(False, f"[{name}] EXCEPTION {e}")
    vpath = await p.video.path(); await ctx.close()
    dst = f"{VID}/mobile-keyboard-{name}.webm"; shutil.copy(vpath, dst); print("video", dst, os.path.getsize(dst))
for d in DEVICES:
    await run_device(*d)
# tablet / short desktop / desktop on the tool page
for (w, h) in [(768, 1024), (1024, 768), (1280, 600), (1440, 900), (1920, 1080)]:
    try:
        await page.set_viewport_size({"width": w, "height": h})
        await page.goto(BASE, wait_until="networkidle"); await page.wait_for_timeout(2500)
        g = await page.evaluate(GEO)
        print(f"[{w}x{h}] sh={g['sh']} H={g['H']} posT={g['posT']} posB={g['posB']} gapTop={g['gapTop']:.0f} zt.t={g['zt']['t']:.0f} zb.b={g['zb']['b']:.0f} homeB={g['homeB']:.0f}")
        if w >= 1440:
            ok(g["sh"] == g["H"] and abs(g["zt"]["t"]) < 1 and abs(g["zb"]["b"] - g["H"]) < 1 and not g["ov"], f"[{w}x{h}] one screen, zz at window edges, ov={g['ov']}")
            await page.screenshot(path=f"{VID}/home-{w}.jpg", quality=40, type="jpeg")
        else:
            ok(g["posB"] == "absolute", f"[{w}x{h}] zz-bottom absolute")
            await sweep(page, f"{w}x{h}", True, 100)
            await page.evaluate("window.scrollTo(0, 400)"); await page.wait_for_timeout(200)
            await page.screenshot(path=f"{VID}/home-{w}x{h}-mid.jpg", quality=40, type="jpeg")
    except Exception as e:
        ok(False, f"[{w}x{h}] EXCEPTION {e}")
print(f"SUMMARY pass={len(res['pass'])} fail={len(res['fail'])}", res["fail"])
