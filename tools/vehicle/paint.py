"""Pictures drawn for the vehicles: batik cloth and wood."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter


def wood(size=(512, 512), seed=2):
    """Red-brown varnished planks, grain running across."""
    w, h = size
    r = np.random.default_rng(seed)
    n = lambda s: (lambda a: a / a.std())(gaussian_filter(r.normal(size=(h, w)), s))
    y = np.linspace(0, 1, h)[:, None]
    ring = np.sin(2 * np.pi * (y * 9 + .35 * n((18, 90))))
    v = 1 + .10 * ring + .05 * n((1.2, 40)) + .05 * n((30, 60))
    c = np.array([.50, .235, .125]) * v[..., None]
    return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))


def batik(size=(1024, 512), seed=4):
    """Our own pattern in the manner of a parang batik: slanted navy fields with cream strokes, golden bands, red rim."""
    k = 2; w, h = size[0] * k, size[1] * k
    r = np.random.default_rng(seed)
    im = Image.new("RGB", (w, h), (30, 44, 74)); d = ImageDraw.Draw(im)
    lean = .16 * h
    step = w / 5.2
    x = lambda i, t: i * step + lean * (1 - t) - lean
    for i in range(-1, 8):
        for t in np.linspace(-.05, 1.05, 13):                     # leaf strokes in the blue
            for q in (.30, .62):
                cx, cy = x(i + q, t) + r.normal(0, 6), t * h + q * 40
                L = h * .05; a = np.radians(58 + r.normal(0, 6))
                p = [(cx + np.cos(a) * L * u, cy - np.sin(a) * L * u) for u in (-1, 1)]
                d.line(p, fill=(222, 204, 160), width=5 * k); d.ellipse([p[1][0] - 5 * k, p[1][1] - 5 * k, p[1][0] + 5 * k, p[1][1] + 5 * k], fill=(222, 204, 160))
                d.line([(p[0][0] + 10 * k, p[0][1]), (p[1][0] + 10 * k, p[1][1] + 6 * k)], fill=(120, 134, 150), width=2 * k)
        edge = [(x(i, t) + np.sin(t * 40) * 9 * k, t * h) for t in np.linspace(-.05, 1.05, 80)]
        for off, wd, c in ((0, 62, (212, 158, 62)), (0, 50, (142, 74, 34)),):
            d.line([(a + off, b) for a, b in edge], fill=c, width=wd * k, joint="curve")
        for t in np.linspace(-.03, 1.03, 17):                     # flowers along the band
            cx, cy = x(i, t) + np.sin(t * 40) * 9 * k, t * h
            for a in np.arange(6) * np.pi / 3:
                q = (cx + np.cos(a) * 11 * k, cy + np.sin(a) * 11 * k); d.ellipse([q[0] - 7 * k, q[1] - 7 * k, q[0] + 7 * k, q[1] + 7 * k], fill=(226, 176, 80), outline=(110, 52, 24), width=k)
            d.ellipse([cx - 7 * k, cy - 7 * k, cx + 7 * k, cy + 7 * k], fill=(176, 58, 40))
    im = im.resize(size, Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    n = gaussian_filter(r.normal(size=a.shape[:2]), 1.2); a *= (1 + .035 * n / n.std())[..., None]
    X, Y = np.meshgrid(np.linspace(-1, 1, size[0]), np.linspace(0, 1, size[1]))
    rim = np.clip((np.hypot(X, 1 - Y) - .86) / .10, 0, 1)[..., None]            # towards the edge of the mudguard it turns red
    l = a.mean(-1, keepdims=True) / 110
    a = a * (1 - .85 * rim) + np.clip(np.array([176, 44, 52]) * (.55 + .55 * l), 0, 255) * .85 * rim
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def srgb(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def worn(colour, dirt=.5, rust=.5, size=(1024, 512), seed=1):
    """Old paint: `colour` (linear) dulled by dust, with chips that show rust and streaks running down from them."""
    w, h = size
    r = np.random.default_rng(seed)
    n = lambda s: (lambda a: a / a.std())(gaussian_filter(r.normal(size=(h, w)), s, mode="wrap"))
    a = np.ones((h, w, 3)) * srgb(colour)
    lay = lambda a, m, c: a * (1 - m[..., None]) + np.array(c) * m[..., None]
    a = a * (1 + .035 * n(30) + .015 * n(1))[..., None]
    a = lay(a, np.clip(.10 + .13 * n((26, 10)), 0, .5) * dirt, (.47, .40, .32))
    chips = np.clip((n(3.2) + .9 * n(38) - (4.1 - 1.5 * rust)) * 2.2, 0, 1)
    streak = np.clip(gaussian_filter(np.roll(chips, 9, 0), (13, 1.6)) * 1.9, 0, .55)
    a = lay(a, streak * rust, (.45, .25, .13)); a = lay(a, chips * .92, (.36, .19, .11)); a = lay(a, np.clip(chips * 2 - 1.2, 0, 1) * .5, (.20, .11, .08))
    thin = np.clip((n((.8, 7)) + .7 * n(30) - 3.5) * 2, 0, 1); a = lay(a, thin * .5 * dirt, (.62, .57, .50))
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def weave(size=(512, 512), rows=18, cols=26, seed=3):
    """Split bamboo woven over and under, for baskets."""
    w, h = size
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w]
    i, j = (y * rows // h), (x * cols // w)
    fy, fx = y * rows / h % 1, x * cols / w % 1
    over = (i + j // 2) % 2 == 0
    tone = np.where(over, r.uniform(.86, 1.08, (rows, cols))[i, j], r.uniform(.72, .90, (rows, cols))[i, j])
    edge = np.where(over, np.clip(np.minimum(fy, 1 - fy) * 7, .45, 1), np.clip(np.minimum(fx, 1 - fx) * 6, .35, 1) * np.clip(np.minimum(fy, 1 - fy) * 9, .5, 1))
    g = gaussian_filter(r.normal(size=(h, w)), (.7, 9)); g /= g.std()
    c = np.array([.76, .58, .33]) * (tone * edge * (1 + .05 * g))[..., None]
    return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))


def plate(text, size=(480, 190)):
    """Old black number plate with white characters."""
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 90)
    f = f.font_variant(size=min(90, 90 * (size[0] - 64) / f.getlength(text)))
    im = Image.new("RGB", size, (20, 20, 22)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((7, 7, size[0] - 8, size[1] - 8), 16, outline=(212, 212, 206), width=5)
    d.text((size[0] / 2, size[1] / 2 - 14), text, font=f, fill=(226, 226, 220), anchor="mm")
    d.text((size[0] / 2, size[1] - 34), "05 . 31", font=f.font_variant(size=32), fill=(206, 206, 200), anchor="mm")
    return im
