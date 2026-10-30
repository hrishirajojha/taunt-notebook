import io, sys, urllib.request
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

BASE = "https://static.prod-images.emergentagent.com/jobs/f5ecc67c-bd6b-41c7-89a9-efb9e8ba7b08/images/"
IMGS = {
 "papa_taunt": "c47bf8281b6f75a61b9d70687287a91cdc6048060c35a22ed00235c5d55cf02c", "papa_ko": "9f37e018a6ffe22d760bb1b7515b024f4e0dee9423ac9b7011c5ebde7c7fbb87",
 "mummy_taunt": "7d4dfc2e41a2fd58fe9becfeb2dbddf92f4ae6c81e2c9b3e2b135f359aec7dfb", "mummy_ko": "c0e60a570795170da1578e5a25b4869bcf73f9d982763feff0fa3799ef410445",
 "dost_taunt": "eb345b99fdf8125f55dd605c39d67b5164731ca876e671050e0f25298e9516df", "dost_ko": "ec185775b5cd874fa0f935e3b1857dbc3f7fcec616970c016904f612b6142d7f",
 "chacha_taunt": "436d703f51208256333b9f8907a6be96f3e8d2892a288fba7ac5540a2c6c133b", "chacha_ko": "cd4de6e68be95fc1059b0e4ed1e84662c79251f36a7291c0cf295677fd82829b",
 "sharmaji_taunt": "fe20d456d0f2af80270047965cbee783e12615d9d2cb775d06042b9d3ac3feea", "sharmaji_ko": "0e3d8f2f7414e8e1c956ffb66a988b7027909dc0113e6399f308c4ce83ffc4df",
 "didi_taunt": "6e5265ee4e5407234bc14ea2e681ec1316adb5a04109843766a03f66696bff19", "didi_ko": "68dc73f0b9f8734e43964ca35ec91ce566e74680d3c045fb2878866dd31fab5c",
 "rishtedaar_taunt": "72f468ffeebbf332ee8c2fe966eb2cd9e7d3bf4a355f101b16b8dfb11f24e7d5", "rishtedaar_ko": "12d9e7365551149b4281fbf0bef23af8006654db1751beed52243cec6cedb013",
 "ex_taunt": "f1bf4614d7761ff4f0553054347137c97e59e1798ddac04d8b880c0ab2951cce", "ex_ko": "5676be0ac32f914922004a0ec9a3c11eeb151618c896e6e53670f200e0d431e4",
 "boss_taunt": "aab227cecdf6be423a0a1dcd715634f50e812527690b3293a50f88fcefa75471", "boss_ko": "fd3c80b38cb50e61962ec6b865b9df590243754300f9a11698730a878e3f1b45",
 "dadi_taunt": "c8754fb4eefe69b0cba717885e4cd58aa306ce4312b54652aa28647b7db2d266", "dadi_ko": "18b08e5b554dd0bfcaaa1adf26a461ab3c7d8b1c68cbfbec9f0df3d24ce17a77",
 "teacher_taunt": "c604126480727174771adec5d739d60c565f1681709d174180476ab351957201", "teacher_ko": "6f59766ae5303a4a3a5b13ba72695e120d57c2a0cde10b4c5bbc61ed30212cb2",
 "insta_taunt": "74aa8f692f137236e2bb9be777d06f56ee18fb4bef2484a7725ec1a66fbd2a8f", "insta_ko": "edaf96367b6d9298fe7510e14b1cc2a262f61b2196943df1c29c1b925f91c2ca",
}
OUT = "/app/frontend/public/chars/"
RAW = "/app/memory/chars_raw/"
import os
os.makedirs(OUT, exist_ok=True); os.makedirs(RAW, exist_ok=True)
only = sys.argv[1:]
for name, h in IMGS.items():
    if only and name not in only:
        continue
    raw = RAW + name + ".jpeg"
    if not os.path.exists(raw):
        urllib.request.urlretrieve(BASE + h + ".jpeg", raw)
    im = Image.open(raw).convert("RGB")
    a = np.asarray(im).astype(int)
    mn, mx = a.min(2), a.max(2)
    light = (mn > (90 if name == "boss_ko" else 140)) & (mx - mn < 30)
    lab, _ = ndimage.label(light)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    bg = ndimage.binary_opening(bg, iterations=1)
    fg = ~bg
    lab2, n2 = ndimage.label(fg)
    if n2 > 1:
        sizes = ndimage.sum(fg, lab2, range(1, n2 + 1))
        keep = [i + 1 for i, s in enumerate(sizes) if s > 0.02 * sizes.max()]
        fg = np.isin(lab2, keep)
    alpha = Image.fromarray((fg * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.8))
    rgba = im.convert("RGBA"); rgba.putalpha(alpha)
    bbox = Image.fromarray((fg * 255).astype("uint8")).getbbox()
    rgba = rgba.crop(bbox)
    w, hh = rgba.size
    s = 640 / max(w, hh)
    rgba = rgba.resize((int(w * s), int(hh * s)), Image.LANCZOS)
    rgba.save(OUT + name + ".webp", "WEBP", quality=86, method=6)
    print(name, rgba.size, round(fg.mean(), 2))
