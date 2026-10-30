# Iteration 16: save full-quality home PNGs (run via exec wrapper in browser_automation; copy /tmp/share-samples -> public/share-samples after)
import os
os.makedirs("/tmp/share-samples", exist_ok=True)
BASE = "https://taunt-notebook--1f1fbuvx.preview.emergentagent.com"
for (w, h, name, fp) in [(1440, 900, "home-1440", False), (1280, 720, "home-1280", False), (1920, 1080, "home-1920", False), (375, 812, "home-375", True)]:
    await page.set_viewport_size({"width": w, "height": h})
    await page.goto(BASE, wait_until="networkidle")
    await page.wait_for_timeout(7500)
    await page.screenshot(path=f"/tmp/share-samples/{name}.png", full_page=fp)
    print("saved", name)
