
# Reference copy of the playwright flow script used in iteration 11 (run via browser_automation tool)
import json, base64
BASE = "https://taunt-notebook--1f1fbuvx.preview.emergentagent.com"
OUT = "/app/frontend/public/share-samples"
state = {"chars": [], "regen": 0, "copied": []}


async def on_session(route):
    resp = await route.fetch()
    data = await resp.json()
    state["chars"] = data["characters"]
    await route.fulfill(response=resp, json=data)

async def on_fight(route):
    body = json.loads(route.request.post_data)
    resp = await route.fetch()
    data = await resp.json()
    idx = state["chars"].index(body["character"])
    r = data["rounds"]
    while len(r) < 2:
        r.append(dict(r[0]))
    if idx == 0:
        data["rounds"] = r[:1]; data["outcome"] = "win"; data["counter"] = None
    elif idx == 1:
        data["rounds"] = r[:2]; data["outcome"] = "win"; data["counter"] = None
    else:
        data["rounds"] = r[:2]; data["outcome"] = "lose"; data["counter"] = data.get("counter") or "Beta, pehle naukri dhoondh, phir sapne dekh."
    await route.fulfill(response=resp, json=data)

def on_req(req):
    if "/api/regenerate" in req.url:
        state["regen"] += 1
        print("REGEN BODY", req.post_data)

async def setup():
    page.on("request", on_req)
    await page.add_init_script("""(() => { window.__copied = []; try { Object.defineProperty(navigator, 'clipboard', {value: {writeText: async t => { window.__copied.push(t); }}, configurable: true}); } catch(e) {} })()""")
    await page.route("**/api/session", on_session)
    await page.route("**/api/fight", on_fight)

async def overflow_check(tag):
    r = await page.evaluate("""() => { const W = innerWidth, H = innerHeight; const bad = [];
      document.querySelectorAll('[data-testid=story-card] *').forEach(e => { const r = e.getBoundingClientRect(); if (!r.width) return;
        if (e.closest('.export-wrap')) return;
        if (r.right > W + 1 || r.left < -1) bad.push((e.className||e.tagName)+':x'+Math.round(r.left)+'-'+Math.round(r.right)); });
      const rep = [...document.querySelectorAll('[data-testid^=reply-]')].map(b => { const r = b.getBoundingClientRect(); const t=b.querySelector('.reply-text');
        return {k: b.dataset.testid, top: Math.round(r.top), bottom: Math.round(r.bottom), vis: r.bottom <= H && r.top >= 0, clipped: t.scrollHeight > t.clientHeight + 1 || t.scrollWidth > t.clientWidth + 1}; });
      return {docW: document.documentElement.scrollWidth, W, H, docH: document.documentElement.scrollHeight, bad: bad.slice(0, 8), rep}; }""")
    print(f"[{tag}] layout", r)

async def fight_state(tag):
    s = await page.evaluate("""() => { const q = s => document.querySelector(s); const t = s => q(s) ? q(s).textContent.trim() : null;
      return {round: t('[data-testid=round-label]'), taunt: t('[data-testid=taunt-text]'), tu: q('[data-testid=hud-tu]') && q('[data-testid=hud-tu]').textContent, enemy: q('[data-testid=hud-enemy]') && q('[data-testid=hud-enemy]').getAttribute('aria-valuenow') || t('[data-testid=hud-enemy]'),
       img: q('.f2-char img') && q('.f2-char img').getAttribute('src'), ko: !!q('[data-testid=ko-label]'), stamp: t('[data-testid=bolti-stamp]'), counter: t('[data-testid=counter-label]'),
       dodge: t('[data-testid=finisher-damage]'), rematch: !!q('[data-testid=rematch-button]'), next: t('[data-testid=next-button]')}; }""")
    print(f"[{tag}]", s)
    return s

async def save_share(name):
    await page.click('[data-testid=share-button]', force=True)
    await page.wait_for_selector('[data-testid=share-preview]', timeout=30000)
    info = await page.evaluate("""() => { const i = document.querySelector('[data-testid=share-preview]'); return {w: i.naturalWidth, h: i.naturalHeight, src: i.src}; }""")
    print(f"SHARE {name}: {info['w']}x{info['h']}")
    b = base64.b64decode(info["src"].split(",", 1)[1])
    with open(f"{OUT}/{name}.png", "wb") as fh:
        fh.write(b)
    await page.screenshot(path=f".screenshots/share_{name}.jpg", quality=40, full_page=False)
    await page.click('[data-testid=share-close]', force=True)
    await page.wait_for_timeout(400)

async def play(picks, tag):
    for k in picks:
        await page.wait_for_selector(f'[data-testid=reply-{k}]:not([disabled])', timeout=15000)
        await fight_state(f"{tag} before {k}")
        await page.click(f'[data-testid=reply-{k}]')
        await page.wait_for_timeout(700)
        await fight_state(f"{tag} mid {k}")
        await page.wait_for_timeout(1200)
    await page.wait_for_selector('[data-testid=next-button]', timeout=10000)
    await page.wait_for_timeout(600)
    return await fight_state(f"{tag} END")

async def wait_fight(i):
    c = state["chars"][i]
    await page.wait_for_selector('[data-testid=current-round], [data-testid=next-button]', timeout=90000)
    print("FIGHT", i, c)
