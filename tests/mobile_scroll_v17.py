# Iteration 17: mobile home zig-zag scroll behaviour (Frame absolute <768, fixed >=768) + videos.
# Run via browser_automation exec wrapper: ns={'page':page}; exec('async def __run():\n'+textwrap.indent(src,'    '), ns); await ns['__run']()
import os, shutil
BASE = "https://taunt-notebook--1f1fbuvx.preview.emergentagent.com"
VID = "/tmp/vid17"
res = {"pass": [], "fail": []}
def ok(c, m):
    (res["pass"] if c else res["fail"]).append(m); print(("PASS " if c else "FAIL ") + m)
UA_PIXEL = "Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Mobile Safari/537.36"
UA_IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1"
DEVICES = [("android", {"width": 412, "height": 915}, 2.625, UA_PIXEL), ("iphone", {"width": 390, "height": 844}, 3, UA_IPHONE)]
GEO = """() => { const R = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return {t: r.top, b: r.bottom, l: r.left, r: r.right}; };
 const zt = R('.home .zz-top'), zb = R('.home .zz-bottom'), ft = R('.home-footer');
 const content = [...document.querySelectorAll('.rx-cloud, .rx-hero, .rx-bubble, .hiw, .home-footer, [data-testid=dream-input], .headline, .title-zone')].map(e => { const r = e.getBoundingClientRect(); return {n: e.className.baseVal ?? e.className, t: r.top, b: r.bottom, l: r.left, r: r.right, vis: getComputedStyle(e).display !== 'none' && r.height > 0}; }).filter(x => x.vis);
 const ov = []; for (const z of [zt, zb]) for (const c of content) if (z && c.l < z.r && z.l < c.r && c.t < z.b && z.t < c.b) ov.push(String(c.n).slice(0, 30) + ':' + Math.round(Math.min(c.b, z.b) - Math.max(c.t, z.t)));
 const se = document.scrollingElement;
 return {sy: scrollY, H: innerHeight, W: innerWidth, sh: se.scrollHeight, zt, zb, ft, ov, pos: getComputedStyle(document.querySelector('.home .frame')).position, homeH: document.querySelector('.home').getBoundingClientRect().height}; }"""
async def check_steps(p, tag, sweep):
    g = await p.evaluate(GEO)
    maxy = g["sh"] - g["H"]
    ok(g["pos"] == "absolute", f"[{tag}] .home .frame position={g['pos']}")
    ok(maxy > 0, f"[{tag}] home is scrollable (scrollHeight={g['sh']} H={g['H']})")
    ys = list(range(0, maxy + 1, 150)) + [maxy]
    order = ys + ys[::-1] if sweep else ys
    bad = []
    for y in order:
        await p.evaluate(f"window.scrollTo(0, {y})"); await p.wait_for_timeout(60)
        g = await p.evaluate(GEO); sy = g["sy"]; at_end = sy >= g["sh"] - g["H"] - 1
        zb, zt, ft = g["zb"], g["zt"], g["ft"]
        if abs(zt["t"] + sy) > 1: bad.append(f"y={sy} zz-top.top={zt['t']:.1f}")
        if zb["t"] < ft["b"] - 0.5: bad.append(f"y={sy} zz-bottom above footer ({zb['t']:.1f}<{ft['b']:.1f})")
        if not at_end and zb["t"] < g["H"] - 0.5: bad.append(f"y={sy} zz-bottom in viewport top={zb['t']:.1f} H={g['H']} distFromEnd={g['sh'] - g['H'] - sy}")
        if at_end and abs(zb["b"] - g["H"]) > 1: bad.append(f"y={sy} at end zz-bottom.bottom={zb['b']:.1f} != H")
        if g["ov"]: bad.append(f"y={sy} overlap {g['ov']}")
    ok(not bad, f"[{tag}] {len(order)} scroll steps clean" + ("" if not bad else f" issues={bad[:6]}"))
    return maxy
async def run_device(name, vp, dpr, ua):
    os.makedirs(f"{VID}/{name}", exist_ok=True)
    ctx = await page.context.browser.new_context(viewport=vp, device_scale_factor=dpr, is_mobile=True, has_touch=True, user_agent=ua, record_video_dir=f"{VID}/{name}", record_video_size=vp)
    p = await ctx.new_page()
    try:
        await p.goto(BASE, wait_until="networkidle"); await p.wait_for_timeout(1200)
        maxy = await check_steps(p, name, True)
        g = await p.evaluate(GEO); print(f"[{name}] geo top", {k: g[k] for k in ('sh', 'H', 'homeH', 'pos')}, "footer", g["ft"])
        # address-bar simulation: resize height while mid-scrolled
        await p.evaluate(f"window.scrollTo(0, {maxy // 2})"); await p.wait_for_timeout(200)
        for h in (vp["height"] - 84, vp["height"]):
            await p.set_viewport_size({"width": vp["width"], "height": h}); await p.wait_for_timeout(300)
            g = await p.evaluate(GEO)
            docbot = g["sh"] - g["sy"]  # document end in viewport coords
            ok(abs(g["zb"]["b"] - docbot) <= 1.5 and g["zb"]["t"] >= g["ft"]["b"] - 0.5 and not g["ov"] and (g["zb"]["t"] >= g["H"] or g["sy"] >= g["sh"] - g["H"] - 1),
               f"[{name}] resize H={h} sy={g['sy']}: zz-bottom at doc end ({g['zb']['b']:.0f} vs {docbot}) ov={g['ov']}")
        await check_steps(p, f"{name}-after-resize", False)
        # slow video sweep ~9s
        await p.evaluate("window.scrollTo(0,0)"); await p.wait_for_timeout(700)
        g = await p.evaluate(GEO); maxy = g["sh"] - g["H"]; n = 45
        for i in range(1, n + 1):
            await p.evaluate(f"window.scrollTo(0, {round(maxy * i / n)})"); await p.wait_for_timeout(90)
        await p.wait_for_timeout(700)
        await p.screenshot(path=f"/tmp/vid17/{name}-bottom.jpg", quality=40, type="jpeg")
        for i in range(n - 1, -1, -1):
            await p.evaluate(f"window.scrollTo(0, {round(maxy * i / n)})"); await p.wait_for_timeout(90)
        await p.wait_for_timeout(700)
    except Exception as e:
        ok(False, f"[{name}] EXCEPTION {e}")
    vpath = await p.video.path(); await ctx.close()
    dst = f"/tmp/vid17/mobile-scroll-{name}.webm"; shutil.copy(vpath, dst); print("video", dst, os.path.getsize(dst))
for d in DEVICES:
    await run_device(*d)
# desktop 1440x900 on the tool page
try:
    await page.set_viewport_size({"width": 1440, "height": 900})
    await page.goto(BASE, wait_until="networkidle"); await page.wait_for_timeout(1000)
    g = await page.evaluate(GEO)
    ok(g["sh"] == g["H"], f"[1440] one screen scrollHeight={g['sh']} H={g['H']}")
    ok(g["pos"] == "fixed", f"[1440] frame position={g['pos']}")
    ok(abs(g["zt"]["t"]) < 1 and abs(g["zb"]["b"] - g["H"]) < 1 and not g["ov"], f"[1440] zigzags at edges zt={g['zt']['t']} zb.b={g['zb']['b']} ov={g['ov']}")
    await page.set_viewport_size({"width": 767, "height": 1024}); await page.wait_for_timeout(300)
    g = await page.evaluate(GEO); ok(g["pos"] == "absolute", f"[767] frame position={g['pos']}")
    await page.set_viewport_size({"width": 768, "height": 1024}); await page.wait_for_timeout(300)
    g = await page.evaluate(GEO); print("[768] pos", g["pos"], "sh", g["sh"], "H", g["H"], "ov", g["ov"])
except Exception as e:
    ok(False, f"[desktop] EXCEPTION {e}")
print(f"SUMMARY pass={len(res['pass'])} fail={len(res['fail'])}", res["fail"])
