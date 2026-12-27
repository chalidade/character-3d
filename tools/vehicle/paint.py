"""Pictures drawn for the vehicles: batik cloth and wood."""
import numpy as np
from PIL import Image, ImageDraw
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
