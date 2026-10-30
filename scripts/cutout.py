import numpy as np
from PIL import Image
from scipy import ndimage

INK = np.array([13, 13, 13], float)


def cutout(img, bgs, tol=58, keep="largest"):
    a = np.asarray(img.convert("RGB")).astype(float)
    near = np.zeros(a.shape[:2], bool)
    for c in bgs:
        near |= np.linalg.norm(a - np.array(c, float), axis=2) < tol
    lab, _ = ndimage.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    if keep == "center":
        bg = near
    fg = ~bg
    flab, n = ndimage.label(fg)
    if n and keep == "largest":
        sizes = ndimage.sum(fg, flab, range(1, n + 1))
        fg = flab == (int(np.argmax(sizes)) + 1)
    if n and keep == "big":
        sizes = ndimage.sum(fg, flab, range(1, n + 1))
        fg = np.isin(flab, [i + 1 for i, s in enumerate(sizes) if s > fg.size * 0.002])
    if n and keep == "center":
        h, w = fg.shape
        sizes = ndimage.sum(fg, flab, range(1, n + 1))
        cy, cx = h // 2, w // 2
        ids = [i for i in range(1, n + 1) if (flab[cy - h // 6:cy + h // 6, cx - w // 6:cx + w // 6] == i).any()]
        best = max(ids, key=lambda i: sizes[i - 1])
        fg = ndimage.binary_fill_holes(flab == best)
    bg = ~fg
    alpha = fg.astype(float)
    edge = fg & ndimage.binary_dilation(bg)
    c0 = np.array(bgs[0], float)
    d = np.linalg.norm(a - c0, axis=2) / np.linalg.norm(INK - c0)
    alpha[edge] = np.clip(d[edge] * 1.15, 0, 1)
    rgb = a.copy()
    rgb[edge] = INK
    out = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def frame(im, size=1024, fill=0.94):
    bb = im.getbbox()
    im = im.crop(bb)
    s = min(size * fill / im.width, size * fill / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    can = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    can.paste(im, ((size - im.width) // 2, size - im.height - round(size * 0.02)), im)
    return can


def corner_color(img):
    a = np.asarray(img.convert("RGB")).astype(float)
    k = 12
    px = np.concatenate([a[:k, :k].reshape(-1, 3), a[:k, -k:].reshape(-1, 3), a[-k:, :k].reshape(-1, 3), a[-k:, -k:].reshape(-1, 3)])
    return tuple(np.median(px, axis=0))
