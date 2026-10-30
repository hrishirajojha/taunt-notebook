import os
from PIL import Image
from cutout import cutout, frame, corner_color

RAW = "/app/scripts/raw"
OUT = "/app/frontend/public/chars"
HALO = (253, 224, 156)
os.makedirs(f"{OUT}/faces", exist_ok=True)

for f in sorted(os.listdir(RAW)):
    cid, expr = f[:-4].rsplit("_", 1)
    if expr == "taunt" and cid in ("mummy", "rishtedaar"):
        im = Image.open(f"/app/scripts/out/{cid}_taunt.png")
    else:
        src = Image.open(f"{RAW}/{f}").convert("RGB")
        bgs = [corner_color(src)] + ([HALO, (254, 212, 80)] if cid == "rishtedaar" else [])
        im = frame(cutout(src, bgs, tol=45 if cid == "rishtedaar" else 58))
    im.save(f"{OUT}/{cid}_{expr}.webp", quality=90, method=6)
    print(cid, expr)

for n in ["mom", "dad", "friend", "uncle", "colleague"]:
    Image.open(f"/app/scripts/out/face_{n}.png").save(f"{OUT}/faces/{n}.webp", quality=92, method=6)
