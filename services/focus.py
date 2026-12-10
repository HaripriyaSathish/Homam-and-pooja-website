"""Card photo centring.

Many service photos are wide banners with the deity / ritual at one edge. Cards show photos in a 1.8 : 1 frame,
so we find where the subject is (detail + colour) and pick a 1.8 : 1 crop around it. Nothing is cut from the
file – the crop is only a CSS window (see Service.card_img_style)."""
from PIL import Image, ImageFilter, ImageOps

FRAME = 1.8        # card photo frame (width / height)
MAX_ZOOM = 1.7     # never zoom in more than this – keeps photos sharp


def find_crop(fp):
    """Return (left, top, width, height) of the 1.8 : 1 crop, as fractions of the image's width / height."""
    im = Image.open(fp)
    im = ImageOps.exif_transpose(im).convert("RGB")
    W, H = im.size
    small = im.resize((240, max(1, round(240 * H / W))))
    w, h = small.size
    gray = small.convert("L")
    edges = gray.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(3))
    sat = small.convert("HSV").split()[1].filter(ImageFilter.GaussianBlur(3))
    e, s = edges.load(), sat.load()
    mx, my = int(w * .03), int(h * .03)                    # ignore the outer border (frames, ornaments)
    weights = [[0.0] * w for _ in range(h)]
    for y in range(my, h - my):
        for x in range(mx, w - mx):
            v = e[x, y] + 0.5 * s[x, y]
            weights[y][x] = v * v
    total = sum(map(sum, weights)) or 1.0
    cols = [sum(weights[y][x] for y in range(h)) for x in range(w)]
    rows = [sum(r) for r in weights]
    fx = sum(i * c for i, c in enumerate(cols)) / total / w
    fy = sum(i * r for i, r in enumerate(rows)) / total / h

    def span(arr, n):                                       # where the middle 80 % of the detail lies
        acc, lo, hi = 0.0, 0, n - 1
        for i, a in enumerate(arr):
            acc += a
            if acc >= total * .1 and lo == 0: lo = i
            if acc >= total * .9: hi = i; break
        return (hi - lo + 1) / n

    sw, sh = span(cols, w), span(rows, h)
    max_w = min(1.0, H * FRAME / W)                         # widest 1.8 crop that fits (fraction of W)
    want = max(sw * 1.25, sh * 1.25 * FRAME * H / W)        # subject + a margin, as fraction of W
    cw = min(max_w, max(want, max_w / MAX_ZOOM))
    ch = cw * W / FRAME / H                                 # crop height as fraction of H
    left = min(max(fx - cw / 2, 0), 1 - cw)
    top = min(max(fy - ch / 2, 0), 1 - ch)
    return round(left, 4), round(top, 4), round(cw, 4), round(ch, 4)
