"""Clothing edits: rolled sleeves, belt, and colours sampled from the sheet."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter


def ring(center, axis, ref, pts, near, profile, segs=28, max_ratio=9.0):
    """Loft a closed band around `pts` near a plane.

    profile: [(along, out)] offsets; radius per angle is the local extent of pts.
    Returns verts, uvs and faces.
    """
    axis = axis / np.linalg.norm(axis)
    u = ref - axis * (ref @ axis); u /= np.linalg.norm(u)
    w = np.cross(axis, u)
    d = pts - center
    keep = np.abs(d @ axis) < near
    d = d[keep]
    ang, rad = np.arctan2(d @ w, d @ u), np.hypot(d @ u, d @ w)
    r = []
    for s in range(segs):
        t = 2 * np.pi * s / segs
        diff = np.abs((ang - t + np.pi) % (2 * np.pi) - np.pi)
        near_a = np.argsort(diff)[:6]
        r.append(rad[near_a].max())
    r = np.minimum(np.array(r), np.median(r) * max_ratio)
    r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2)
    v, uv, f = [], [], []
    for i, (al, out) in enumerate(profile):
        for s in range(segs):
            t = 2 * np.pi * s / segs
            v.append(center + axis * al + (u * np.cos(t) + w * np.sin(t)) * (r[s] + out))
            uv.append((s / segs * 4, i / len(profile)))
    for i in range(len(profile) - 1):
        for s in range(segs):
            a, b = i * segs + s, i * segs + (s + 1) % segs
            f.append([a, b, b + segs, a + segs])
    return np.array(v), np.array(uv), f


def nearest_weights(v, pts, weights):
    return weights[((v[:, None] - pts[None]) ** 2).sum(-1).argmin(1)]


def lum(im):
    return np.asarray(im.convert("L")).astype(np.float32) / 255


def recolour_suit(diffuse, ao, size, shirt_rgb, jeans_rgb, jeans_mask, seed=3, denim=1):
    """Plain charcoal shirt and dark navy jeans, keeping folds, seams and denim grain."""
    d = lum(diffuse.resize((size, size), Image.LANCZOS))
    a = lum(ao.resize((size, size), Image.LANCZOS))
    rng = np.random.default_rng(seed)
    n = rng.normal(size=(size, size)).astype(np.float32)
    weave = gaussian_filter(n, (0.5, 2.5)) + gaussian_filter(n.T, (2.5, 0.5))
    weave *= .035 / weave.std()
    cloud = gaussian_filter(n, 14); cloud *= .008 / cloud.std()
    fold = .55 + .5 * a
    shirt = (.72 + .30 * a) * (1 + weave + cloud)
    fine = d - gaussian_filter(d, 9)
    wide = gaussian_filter(d, 9)
    jeans = fold * (1 + denim * (fine * 1.5 + (wide - .4) * .55))
    m = np.asarray(jeans_mask.resize((size, size))).astype(np.float32)[..., None] / 255
    out = shirt[..., None] * np.array(shirt_rgb) * (1 - m) + jeans[..., None] * np.array(jeans_rgb) * m
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def stitch(im, P, N, on_arm, belt, pocket=True, button=(20, 20, 19), yoke=None, crease=1):
    """Draw placket, buttons, the chest pocket and the sleeve seams using the shirt's position map."""
    s = im.size[0]
    P, N = (np.repeat(np.repeat(a, s // len(a), 0), s // len(a), 1) for a in (P, N))
    P = gaussian_filter(P, (1, 1, 0)) if s != 1024 else P
    x, y = P[..., 0], P[..., 1]
    front = N[..., 2] > .25
    line = lambda d, w=.016: np.clip(1 - np.abs(d) / w, 0, 1)
    k = np.ones(x.shape, np.float32)
    up = front & (y > belt) & (y < 4.9)
    k -= .28 * crease * (line(x - .17) + line(x + .17)) * up
    g = gaussian_filter(np.repeat(np.repeat(on_arm, s // len(on_arm), 0), s // len(on_arm), 1), 4)
    slope = np.maximum(np.hypot(*np.gradient(g)), 2e-4)          # distance to the armhole in texels
    away = (g - .5) / slope
    if yoke:
        k -= .22 * line(y - yoke) * (N[..., 2] < -.2)
    k -= .15 * np.exp(-(away / 2) ** 2) * (y > 1.5)
    px, py, w, h = .95, 3.35, .42, .5                      # pocket on his left chest
    dx, dy = np.abs(x - px) - w, np.abs(y - py) - h
    edge = np.maximum(dx, dy)
    if pocket:
        k -= .4 * line(edge) * front + .16 * line(edge + .05) * front
        k -= .22 * line(y - (py + h - .16), .012) * (dx < 0) * front
    a = np.asarray(im).astype(np.float32) * k[..., None]
    for by in np.arange(belt + .45, 4.7, .62):
        d = np.hypot(x, y - by)
        b = np.clip((.062 - d) / .012, 0, 1) * front
        a = a * (1 - .8 * b[..., None]) + np.array(button) * .8 * b[..., None]
        a += (np.clip(1 - np.abs(d - .05) / .012, 0, 1) * front)[..., None] * 38
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def paint_shoes(l, height):
    """Dark canvas uppers with a pale rubber sole."""
    c = np.clip(.10 + .30 * l + .5 * (l - gaussian_filter(l, 6)), 0, 1)[..., None] * np.array([1, .99, .96])
    sole = np.clip((.30 - height) / .02, 0, 1)[..., None]
    groove = np.clip(1 - np.abs(height - .30) / .025, 0, 1)[..., None]
    c = c * (1 - sole) + np.array([.46, .45, .43]) * sole
    return Image.fromarray((np.clip(c * (1 - .7 * groove), 0, 1) * 255).astype(np.uint8))


def buckle(c, w=.22, h=.16, t=.045, d=.05):
    """Rectangular frame buckle facing +z."""
    v, f = [], []
    for x0, x1, y0, y1 in ((-w, w, h - t, h), (-w, w, -h, t - h), (-w, t - w, -h, h), (w - t, w, -h, h), (-.05, w - t, -.015, .015)):
        k = len(v)
        v += [(x, y, z) for z in (-d, d * .3) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        f += [[k + i for i in q] for q in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    return np.array(v) + c, f
