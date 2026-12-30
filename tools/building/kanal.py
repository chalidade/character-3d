"""City canal modules on a concrete slab: straight, bend, storm drain outlet, sluice, steps with a quay, service ledge. python3 kanal.py out-folder [name...]
All share one cross-section (T street, W water), so their edges line up. x to the right, z towards the viewer."""
from lapangan import *
from lapangan import _grain
from PIL import ImageFilter
from scipy.ndimage import gaussian_filter

ALL = {}; S0, T, W, WALL = .30, 3.0, 1.62, -1.2          # top of the slab, street, water; z of the wall in straight pieces
UPV = np.array(UP, float)


def modul(name, **k):
    def deco(fn):
        def make(out, n=name):
            H = Lapak(); H.quiet += ["AirKanal", "AirSisi", "Busa", "Arus", "TanahKanal", "BatuTanah", "Lumpur"]; more = fn(H) or {}; more.setdefault("kind", "building"); more.setdefault("reach", .8); H.done(out, n, **more)
        ALL[name] = make; return fn
    return deco


# --- pictures ---------------------------------------------------------------------------------------------------------------------------------
def dinding(rgb=(168, 164, 154), n=1024, seed=3, basah=.62, panel=0):
    """A canal wall from the slab (bottom) to the street (top): rain runs from above, a dark wet belt with moss at the water; `panel`: joints to a picture."""
    y, x = np.mgrid[:n, :n] / n; v = 1 - y; w = (W - S0) / (T - S0); r = np.random.default_rng(seed); wave = noise(n, (30, 1), seed=seed)[0] * .018 + noise(n, (7, 1), seed=seed + 4)[3] * .010; line = w + .13 + wave
    drip = np.clip(noise(n, (2.5, 1), seed=seed + 1)[0] + .5 * noise(n, (8, 1), seed=seed + 2)[1], 0, 3) * (.25 + .75 * v ** 2); blot = np.clip(noise(n, (40, 1), (14, .5), seed=seed) - .7, 0, 2)
    a = np.asarray(image(rgb, noise(n, (50, .03), (10, .02), (1, .022), seed=seed)), float); d = np.clip(.10 * drip + .07 * blot, 0, .6)[..., None]; a = a * (1 - d) + np.array((92, 84, 68)) * d
    wet = np.clip((line - v) * 26, 0, 1)[..., None]; moss = np.clip(1 - np.abs(v - line + .035) * 16, 0, 1)[..., None] * np.clip(.62 + .5 * noise(n, (9, 1), seed=seed + 6), 0, 1)[..., None]
    a = a * (1 - wet) + (a * .52 + np.array((40, 46, 30)) * .30) * wet; a = a * (1 - .72 * moss) + np.array((84, 104, 48)) * .72 * moss; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); q = ImageDraw.Draw(im)
    for i in range(panel):
        X = int(n * i / panel); q.line((X, 0, X, n), fill=(86, 82, 74), width=5); q.line((X + 4, 0, X + 4, n), fill=(196, 192, 182), width=2)
    if panel:
        q.line((0, int(n * .40), n, int(n * .40)), fill=(120, 116, 106), width=3)
    return im


def tanah(rgb, batu, seed=1, n=768):
    """Cut earth with pebbles in it."""
    r = np.random.default_rng(seed); im = image(rgb, noise(n, (60, .07), (14, .05), (2, .05), seed=seed)); d = ImageDraw.Draw(im)
    for _ in range(170):
        x, y, a, b, t = r.uniform(0, n), r.uniform(0, n), r.uniform(3, 13), r.uniform(3, 9), r.uniform(0, 6.3); c = tuple(int(k * r.uniform(.72, 1.25)) for k in batu); s = np.linspace(0, 2 * np.pi, 11)[:-1]; e = r.uniform(.75, 1.15, 10)
        for u in (-n, 0, n):
            for v in (-n, 0, n):
                if -20 < x + u < n + 20 and -20 < y + v < n + 20:
                    d.polygon([(x + u + a * k * np.cos(q) * np.cos(t) - b * k * np.sin(q) * np.sin(t), y + v + a * k * np.cos(q) * np.sin(t) + b * k * np.sin(q) * np.cos(t)) for q, k in zip(s, e)], fill=c, outline=tuple(int(k * .6) for k in c))
    return im


def air(n=1024, seed=5):
    """Murky green water: soft swell and thin light streaks."""
    r = np.random.default_rng(seed); im = image((72, 104, 88), noise(n, (70, .10), (24, .06), seed=seed)).convert("RGB"); d = ImageDraw.Draw(im)
    for _ in range(110):
        x, y, l, b = r.uniform(0, n), r.uniform(0, n), r.uniform(26, 110), r.uniform(-9, 9); t = np.linspace(0, 1, 12); k = r.uniform(.35, 1); c = tuple(int(p + (q - p) * .85 * k) for p, q in zip((72, 104, 88), (222, 240, 232)))
        for u in (-n, 0, n):
            for v in (-n, 0, n):
                if -130 < x + u < n + 130 and -30 < y + v < n + 30:
                    d.line([(x + u + l * a, y + v + b * np.sin(np.pi * a) + 3 * np.sin(9 * a)) for a in t], fill=c, width=int(r.choice([2, 3, 5])))
    return im.filter(ImageFilter.GaussianBlur(.9))


def arus(n=512):
    """Falling water: long white threads on blue-green, clear between them."""
    a = noise(n, (2.2, 1), seed=8).mean(0, keepdims=True) * 7 + .6 * gaussian_filter(np.random.default_rng(4).standard_normal((n, n)), (40, 2), mode="wrap") * 18; k = np.clip(.50 + .22 * a, 0, 1)[..., None]
    c = np.array((126, 168, 168)) * (1 - k) + np.array((244, 250, 250)) * k; return Image.fromarray(np.concatenate([c, 255 * np.clip(.42 + .6 * k, 0, 1)], 2).astype(np.uint8))


def busa(rings=5, n=512, seed=2, pusat=.20):
    """Rings and foam where water falls into water, clear outside."""
    y, x = np.mgrid[:n, :n] / n * 2 - 1; r = np.hypot(x, y) + noise(n, (22, .012), seed=seed); a = np.zeros((n, n))
    for i in range(rings):
        c = pusat + (.94 - pusat) * ((i + .6) / rings) ** 1.1; g = np.clip(.55 + .7 * noise(n, (30, 1), seed=seed + 5 + i), 0, 1); a = np.maximum(a, np.clip(1 - np.abs(r - c) * 46, 0, 1) * g * (1 - .11 * i))
    a = np.maximum(a, np.clip((pusat * 1.15 - r) * 9, 0, 1) * np.clip(.75 + .5 * noise(n, (6, 1), (2, .6), seed=seed + 3), 0, 1)); return Image.fromarray(np.dstack([np.full((n, n, 3), 244, np.uint8), (255 * np.clip(a, 0, 1)).astype(np.uint8)]))


def bata(n=1024, cols=10, rows=20, rgb=(176, 142, 122)):
    """Paving bricks in rows, 2 m to a picture."""
    y, x = np.mgrid[:n, :n] / n; j = (y * rows).astype(int); u = (x * cols + .5 * (j % 2)) % cols; i = u.astype(int); r = np.random.default_rng(4); t = r.normal(0, .075, (rows, cols))[j, i]; e = np.minimum(np.minimum(u % 1, 1 - u % 1) * n / cols, np.minimum((y * rows) % 1, 1 - (y * rows) % 1) * n / rows); k = np.clip((e - 1.6) / 2, 0, 1)
    return image(rgb, t * k - .34 * (1 - k) + noise(n, (60, .05), (10, .03), (1, .03), seed=3))


def lempeng(n=1024, k=2, rgb=(176, 171, 160), seed=6, hijau=.5):
    """Concrete slabs seen from above, moss in the joints."""
    y, x = np.mgrid[:n, :n] / n; e = np.minimum(np.minimum(x * k % 1, 1 - x * k % 1), np.minimum(y * k % 1, 1 - y * k % 1)) * n / k; a = np.asarray(stained(rgb, seed, n, amount=.35), float); j = np.clip(1 - e / 4, 0, 1)[..., None]; g = np.clip(1 - e / 26, 0, 1)[..., None] * np.clip(noise(n, (14, 1), (4, .5), seed=seed) - .5, 0, 1)[..., None] * hijau
    a = a * (1 - g) + np.array((112, 124, 62)) * g; return Image.fromarray(np.clip(a * (1 - .5 * j), 0, 255).astype(np.uint8))


def ukur(n=8):
    """The flood gauge: numbers in decimetres, red and white."""
    im = Image.new("RGB", (160, 160 * n // 2), (242, 240, 234)); d = ImageDraw.Draw(im); h = 80
    for i in range(n):
        y = (n - 1 - i) * h; c = (196, 34, 36) if i >= n // 2 else (34, 40, 52); [d.rectangle((0, y + 8 + 14 * k, (64, 36, 50, 36, 64)[k], y + 15 + 14 * k), fill=c) for k in range(5)]; d.text((116, y + h / 2), str(i + 1), c, f_(58, BOLD), anchor="mm")
    return im


g2 = lambda im, r=.92, **k: (lambda M, n: M(n, image=im() if callable(im) else im, rough=r, **k))
LOOK.update(TanahKanal=g2(lambda: tanah((152, 118, 88), (132, 104, 82))), BatuTanah=g2(lambda: tanah((96, 100, 106), (82, 86, 92), 4)), Lumpur=g2(lambda: tanah((104, 88, 62), (128, 116, 96), 7)), PilBeton=g2(lambda: dinding()), DindingKanal=g2(lambda: dinding((172, 168, 158), seed=9, panel=2)),
            Lantai=g2(lempeng), LantaiBata=g2(bata), BetonK=g2(lambda: stained((176, 172, 162), 12, amount=.45)), AlasK=g2(lambda: stained((188, 187, 182), 15, amount=.2)), RumputK=g_((122, 136, 74), seed=5, amp=1.5), Galvan=lambda M, n: M(n, lin((172, 176, 178)), .5, .3), Karat=g2(lambda: image((86, 50, 38), noise(512, (20, .14), (5, .10), (1, .07), seed=3)), .85, metal=.2), KaratG=g2(lambda: image((62, 40, 32), noise(512, (20, .16), (5, .12), (1, .08), seed=6)), .85, metal=.2),
            AirKanal=lambda M, n: M(n, image=air(), rough=.12, alpha=.80, coat=.5), AirSisi=lambda M, n: M(n, lin((78, 136, 124)), .08, 0, alpha=.46, coat=1.), Busa=g2(busa, .4, alpha=1.), Arus=g2(arus, .15, alpha=1., double=True), Garis=lambda M, n: M(n, lin((206, 236, 238)), .2), KuningK=g2(lambda: stained((222, 178, 48), 5, amount=.5)), Pelampung=lambda M, n: M(n, lin((222, 104, 62)), .45, coat=.3), BatuBulat=g2(lambda: image((112, 106, 96), noise(512, (40, .10), (6, .06), (1, .05), seed=9))), Bening=lambda M, n: M(n, lin((214, 226, 224)), .1, 0, alpha=.4, coat=1.), TulisK=lambda M, n: M(n, lin((64, 62, 58)), .9), TulisM=lambda M, n: M(n, lin((176, 58, 44)), .9), LampuK=lambda M, n: M(n, lin((240, 236, 220)), .3))


# --- the ground ---------------------------------------------------------------------------------------------------------------------------------
lapis = lambda x, z: S0 + (T - S0) * .52 + .16 * np.sin(x * .9 + z * .7) + .07 * np.sin(x * 2.3 - z * 1.7 + 1)          # where rock turns into earth
dasar = lambda x, z: S0 + .42 + .10 * np.sin(x * 1.1 + z * .8 + .4) + .05 * np.sin(x * 2.9 - z * 2.1)                    # the bed


def strip(H, mat, P, lo, hi, tex=2., out=None):
    """A standing band along the points P (x, z) from the height lo to hi; seen from `out` = the side to the right of the way P runs."""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; f = lambda h: np.broadcast_to(h(P[:, 0], P[:, 1]) if callable(h) else np.asarray(h, float), len(P)); a, b = f(lo), f(hi); b = np.maximum(a, b)
    g = np.stack([np.stack([P[:, 0], h, P[:, 1]], 1) for h in (a, b)]); p, t, n, _ = skin(g, False); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.tile(np.stack([-d[:, 1], 0 * d[:, 0], d[:, 0]], 1), (2, 1)); w = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); t = np.where(((w * n[t[:, 0]]).sum(1) < 0)[:, None], t[:, ::-1], t)
    keep = np.linalg.norm(w, axis=1) > 1e-9; H.put(mat, turn_in(p, t[keep], n, np.stack([np.tile(s, 2), np.r_[a, b]], 1) / tex))


def potong(p, q, step=.16):
    n = max(2, int(np.hypot(q[0] - p[0], q[1] - p[1]) / step) + 1); return np.linspace(p, q, n)


def alas_modul(H, x, z, lebih=.45, bulat=None):
    """The concrete slab all stands on; bulat: its outline as a shape."""
    s = bulat if bulat is not None else rect(-x - lebih, -z - lebih, x + lebih, z + lebih); H.solid("AlasK", s, (0, 0, 0), R, B, S0, tex=3.2)


def tepi(H, p, q, atas=T, P=None):
    """The cut through the ground between two corners (x, z), seen from the right of p to q; atas: its height, a number or a function."""
    P = potong(p, q) if P is None else P; top = atas if callable(atas) else lambda x, z: np.full(np.shape(x), float(atas)); mid = lambda x, z: np.minimum(lapis(x, z), top(x, z) - .12)
    strip(H, "BatuTanah", P, S0, mid, 2.); strip(H, "TanahKanal", P, mid, lambda x, z: top(x, z) - .12, 2.); strip(H, "BetonK", P, lambda x, z: top(x, z) - .12, top, 2.)


def kolam_air(H, area, cuts, bed=dasar, step=.25, y=W):
    """Water over a bed of mud: area in (x, -z); cuts: pairs of corners where the water is cut through."""
    a = area.bounds; H.block(a[0], a[2], -a[3], -a[1], y); xs, zs = np.arange(a[0], a[2] + step, step), np.arange(a[1], a[3] + step, step); r = np.random.default_rng(3)
    P, Tt, k = [], [], 0
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            c = rect(xs[i], zs[j], xs[i + 1], zs[j + 1]).intersection(area)
            for g in getattr(c, "geoms", [c]):
                if g.geom_type == "Polygon" and g.area > 1e-6:
                    for t in shapely.constrained_delaunay_triangles(g).geoms:
                        q = np.array(t.exterior.coords)[:3]; P.append(q if t.exterior.is_ccw else q[::-1]); Tt.append((k, k + 1, k + 2)); k += 3
    q = np.vstack(P); h = bed(q[:, 0], -q[:, 1]); e = .02; n = unit(np.stack([-(bed(q[:, 0] + e, -q[:, 1]) - h) / e, np.ones(len(q)), -(bed(q[:, 0], -q[:, 1] + e) - h) / e], 1)); H.put("Lumpur", turn_in(np.stack([q[:, 0], h, -q[:, 1]], 1), Tt, n, q / 2.4)); H.sheet("AirKanal", area, (0, y, 0), R, B, 3.2, .5)
    for p, q in cuts:
        P = potong(p, q); strip(H, "BatuTanah", P, S0, lambda x, z: S0 + (bed(x, z) - S0) * .45, 2.); strip(H, "Lumpur", P, lambda x, z: S0 + (bed(x, z) - S0) * .45, bed, 2.); strip(H, "AirSisi", P, bed, y, 2.); d = unit(np.array([[q[0] - p[0], q[1] - p[1]]]))[0]; o = np.array([-d[1], d[0]]) * .004; H.rod("Garis", (p[0] + o[0], y, p[1] + o[1]), (q[0] + o[0], y, q[1] + o[1]), .010, 5)


# --- walls along a path ------------------------------------------------------------------------------------------------------------------------------
def jalur(P, step=.1):
    """Points at even distance along a path (x, z), with the way it runs and the side to its right (the water)."""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(2, int(round(s[-1] / step)) + 1); u = np.linspace(0, s[-1], n); p = np.stack([np.interp(u, s, P[:, i]) for i in (0, 1)], 1); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; return u, p, np.stack([-d[:, 1], d[:, 0]], 1)


def busur_(c, r, a0, a1, n=60):
    a = np.radians(np.linspace(a0, a1, n)); return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


def turap(H, P, y0=S0, y1=T - .22, mat="PilBeton", pitch=.56, deep=.13, miring=.12):
    """Sheet piles: the wall runs in and out; it leans back a little towards the top."""
    u, _, _ = jalur(P); l = u[-1]; k = max(1, round(l / pitch)); z = np.array([(0, 0), (.30, 0), (.40, 1), (.80, 1), (.90, 0)]); s = np.concatenate([(z[:, 0] + i) / k * l for i in range(k)] + [[l]]); f = np.concatenate([z[:, 1]] * k + [[0.]]); uu, pp, nn = jalur(P, .02); at = lambda q: np.stack([np.interp(s, uu, q[:, i]) for i in (0, 1)], 1); c, o = at(pp), at(nn); ys = np.linspace(y0, y1, 5)
    for i in range(len(s) - 1):
        g = np.stack([np.stack([c[i:i + 2, 0] + o[i:i + 2, 0] * w, np.full(2, y), c[i:i + 2, 1] + o[i:i + 2, 1] * w], 1) for y in ys for w in [deep * f[i:i + 2] + miring * (y1 - y) / (y1 - y0)]]); p, t, n, _ = skin(g[::-1], False); d = n[0] @ np.array([o[i, 0], 0, o[i, 1]]); t, n = (t, n) if d > 0 else (t[:, ::-1], -n)
        H.put(mat, turn_in(p, t, n, np.stack([np.interp(np.tile([s[i], s[i + 1]], 5), [0, 1e3], [0, 1e3 / 4]), (p[:, 1] - S0) / (T - S0)], 1)))


def tembok(H, P, y0=S0, y1=T - .22, mat="DindingKanal", miring=.12, tex=4.):
    """A smooth concrete wall along a path."""
    u, p, n = jalur(P, .25); ys = np.linspace(y0, y1, 9); g = np.stack([np.stack([p[:, 0] + n[:, 0] * w, np.full(len(p), y), p[:, 1] + n[:, 1] * w], 1) for y in ys[::-1] for w in [miring * (y1 - y) / max(.1, y1 - y0)]]); q, t, m, _ = skin(g, False); d = m[0] @ np.array([n[0, 0], 0, n[0, 1]]); t, m = (t, m) if d > 0 else (t[:, ::-1], -m); H.put(mat, turn_in(q, t, m, np.stack([np.tile(u, 9) / tex, (q[:, 1] - S0) / (T - S0)], 1)))


def balok(H, P, d0, d1, y0, y1, mat="BetonK", b=.02, tex=2., tutup=True):
    """A beam along a path: from d0 to d1 (to the water side), bevelled above."""
    u, p, n = jalur(P, .25); prof = [(d1, y0), (d1, y1 - b), (d1, y1 - b), (d1 - b, y1), (d1 - b, y1), (d0 + b, y1), (d0 + b, y1), (d0, y1 - b), (d0, y1 - b), (d0, y0), (d0, y0), (d1, y0)]
    for a, c in zip(prof[::2], prof[1::2]):
        g = np.stack([np.stack([p[:, 0] + n[:, 0] * d, np.full(len(p), y), p[:, 1] + n[:, 1] * d], 1) for d, y in (a, c)]); q, t, m, _ = skin(g, False); w = np.array([(a[0] + c[0]) / 2 - (d0 + d1) / 2, (a[1] + c[1]) / 2 - (y0 + y1) / 2]); mid = len(p) // 2; o = np.array([n[mid, 0] * w[0], w[1], n[mid, 1] * w[0]]); t, m = (t, m) if m[mid] @ o > 0 else (t[:, ::-1], -m); H.put(mat, turn_in(q, t, m, np.stack([np.tile(u, 2), np.repeat([a[0] + a[1], c[0] + c[1]], len(p))], 1) / tex))
    if tutup:
        for i, s in ((0, -1), (-1, 1)):
            t_ = np.array([-n[i, 1], n[i, 0]]) * -1.; e = np.array([n[i, 0], 0, n[i, 1]]); f = np.array([p[i, 0], 0, p[i, 1]]); a, c = (d0, d1); q = [f + e * a + UPV * y0, f + e * c + UPV * y0, f + e * c + UPV * y1, f + e * a + UPV * y1]; out = np.array([n[i, 1], 0, -n[i, 0]]) * s; q = q if np.cross(q[1] - q[0], q[3] - q[0]) @ out > 0 else [q[1], q[0], q[3], q[2]]; H.quad(mat, *q, tex)


def pagar(H, P, y=T, h=.95, step=1.25, mat="Galvan", d=-.12, ujung=(.08, .08)):
    """Square posts and two rails along a path."""
    u, p, n = jalur(P, .05); k = max(1, round((u[-1] - sum(ujung)) / step)); s = np.linspace(ujung[0], u[-1] - ujung[1], k + 1); at = lambda v: np.array([np.interp(v, u, p[:, i] + n[:, i] * d) for i in (0, 1)]); w = lambda v: np.array([np.interp(v, u, n[:, i]) for i in (0, 1)])
    for v in s:
        x, z = at(v); yaw = np.degrees(np.arctan2(*w(v)))
        with H.at(x, y, z, yaw, solid=False):
            H.box(mat, -.032, .032, 0, h + .05, -.032, .032, 1., 1.); H.box(mat, -.07, .07, 0, .015, -.07, .07); [H.lathe("Steel", (a, .015, b), [(0, .011), (.010, .011), (.010, 0)], 6) for a in (-.05, .05) for b in (-.05, .05)]
    v = np.linspace(s[0], s[-1], max(2, int((s[-1] - s[0]) / .35) + 1)) if np.ptp(n, axis=0).max() > .01 else s[[0, -1]]
    for r, yy in ((.026, h), (.020, h * .52)):
        H.bent(mat, [(*at(q)[:1], y + yy, at(q)[1]) for q in v], r, 8)
    c = np.array([at(q) for q in s]); [H.block(min(a[0], b[0]) - .05, max(a[0], b[0]) + .05, min(a[1], b[1]) - .05, max(a[1], b[1]) + .05, y + h, y) for a, b in zip(c[:-1], c[1:])]


def tangga_besi(H, x, z, y0, y1, yaw=0, w=.42, mat="Karat", lengkung=.75):
    """A rusty ladder on a wall that faces `yaw`; its hoops bend over the edge."""
    with H.at(x, 0, z, yaw, solid=False):
        for s in (-1, 1):
            H.bent(mat, [(s * w / 2, y0, .16), (s * w / 2, y1 + lengkung * .75, .16), (s * w / 2, y1 + lengkung, .06), (s * w / 2, y1 + lengkung, -.14), (s * w / 2, y1 + lengkung * .72, -.26), (s * w / 2, y1, -.28)], .024, 9, step=.08)
            [H.rod(mat, (s * w / 2, y, -.02), (s * w / 2, y, .16), .014, 6) for y in np.linspace(y0 + .4, y1 - .25, 3)]
        [H.rod(mat, (-w / 2, y, .16), (w / 2, y, .16), .016, 7) for y in np.arange(y0 + .12, y1 + .05, .27)]


def lampu_jalan(H, x, z, y=T, yaw=0, h=3.6):
    with H.at(x, y, z, yaw, solid=False):
        H.box("BetonK", -.14, .14, 0, .06, -.14, .14); H.lathe("Galvan", (0, .06, 0), [(0, .085), (.55, .075), (.58, .055), (h - .5, .036), (h - .5, 0)], 14); H.bent("Galvan", [(0, h - .6, 0), (0, h - .15, 0), (0, h + .05, .12), (0, h + .10, .40), (0, h + .08, .72)], .030, 10, step=.06); H.lump("Galvan", (0, h + .085, .92), .52, .19, 0, 0, .42, 1, .0); H.box("Lamp", -.055, .055, h + .030, h + .046, .78, 1.06)
    H.block(x - .09, x + .09, z - .09, z + .09, y + h, y)


def rumput(H, x0, x1, z0, z1, n, y=T, seed=0, l=(.10, .24)):
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, z = r.uniform(x0, x1), r.uniform(z0, z1)
        for i in range(int(r.integers(5, 10))):
            H.blade("Leaf2" if r.random() < .5 else "Leaf", (x + r.normal(0, .03), y, z + r.normal(0, .03)), r.uniform(0, 6.3), r.uniform(*l), .012, r.uniform(.6, .95), .25, 4)


def batu(H, x, y, z, s, seed, mat="BatuBulat", flat=.75):
    H.lump(mat, (x, y, z), s, s * .42, seed * 1.7, 0, flat, seed, .055)


def cincin(H, x, z, r, key=5):
    n = f"Busa{key}"; LOOK.setdefault(n, g2(lambda: busa(key, seed=key + 1, pusat=.26 if key < 6 else .16), .4, alpha=1.)); H.quiet.append(n) if n not in H.quiet else 0; H.put(n, turn_in([(x - r, W + .012, z + r), (x + r, W + .012, z + r), (x + r, W + .012, z - r), (x - r, W + .012, z - r)], [(0, 1, 2), (0, 2, 3)], np.tile(UPV, (4, 1)), [(.002, .002), (.998, .002), (.998, .998), (.002, .998)]))


def curahan(H, p, q, w0, w1, lengkung=.5, lapis_=3, seed=1):
    """Water falling from p to q (towards +z), w0 wide above and w1 below, in a few skins."""
    p, q = np.array(p, float), np.array(q, float); t = np.linspace(0, 1, 14); r = np.random.default_rng(seed)
    for k in range(lapis_):
        u = np.linspace(-1, 1, 13); g = []
        for v in t:
            c = p + (q - p) * np.array([v, v ** 1.9, v ** (1 - .35 * lengkung)]); w = (w0 + (w1 - w0) * v ** 1.4) * (1 - .16 * k); g.append(np.stack([c[0] + u * w, c[1] - .30 * w0 * (1 - u ** 2) * (1 - v) + .05 * k + .02 * np.sin(u * 7 + k), c[2] + .30 * w * (1 - u ** 2) * v ** .5 - .06 * k + .02 * np.sin(u * 9 + 5 * v + k)], 1))
        a, b, n, uv = skin(np.array(g), False); H.put("Arus", turn_in(a, b, n, uv * [1, .8] + [.27 * k, .1 * k]))


def sampah(H, items):
    """Things that float: plank, bottle, box, coconut, leaf."""
    for k, x, z, yaw in items:
        with H.at(x, W, z, yaw, solid=False):
            if k == "papan": H.P(-.42, .42, -.02, .03, -.07, .07)
            if k == "botol": H.lump("Bening", (0, .015, 0), .26, .042, 0, 0, 1., 2, .0); H.rod("Red", (0, .015, .125), (0, .015, .150), .016, 8)
            if k == "kotak": H.box("Cardboard" if "Cardboard" in LOOK else "Card", -.17, .17, -.05, .09, -.11, .11)
            if k == "kelapa": H.lump("KayuTua", (0, .02, 0), .24, .11, 0, 0, .9, 4, .06)
            if k == "daun": [H.blade("Leaf2", (0, .008, 0), a, .22, .10, .02, .02, 5, .04) for a in (0, 2.3)]
            if k == "gabus": H.box("White", -.15, .15, -.02, .08, -.10, .10)


def trotoar(H, area, mat="Lantai", y=T, tex=3.):
    H.sheet(mat, area, (0, y, 0), R, B, tex, .8)


def kerb(H, P, celah=None):
    """The low wall between the footpath and the grass, with a gap closed by a pipe rail."""
    u, p, _ = jalur(P, .1); cut = lambda a, b: p[(u >= a - 1e-6) & (u <= b + 1e-6)]
    parts = [(0, u[-1])] if not celah else [(0, celah[0]), (celah[1], u[-1])]
    for a, b in parts:
        balok(H, cut(a, b), -.11, .11, T, T + .30)
    if celah:
        a, b = (np.array([np.interp(v, u, p[:, i]) for i in (0, 1)]) for v in celah); [H.rod("Galvan", (a[0], T + h, a[1]), (b[0], T + h, b[1]), .020, 8) for h in (.10, .22)]


def lantai_atas(H, x0, x1, z0, z1, y=T):
    H.floor(x0, x1, z0, z1, y); H.block(x0, x1, z0, z1, y - .02)


# --- the modules ------------------------------------------------------------------------------------------------------------------------------------------
def tanggul(H, X=4., Z=4., wall=turap, kiri=True, kanan=True):
    """The street side that straight pieces share: footpath, kerb, grass, coping, wall, and the cuts at both ends."""
    trotoar(H, rect(-X, -(WALL + .02), X, 2.62)); H.sheet("RumputK", rect(-X, 2.62, X, Z), (0, T, 0), R, B, 2.2, .8); trotoar(H, rect(-X, 3.35, X, Z), y=T + .012); P = [(-X, WALL), (X, WALL)]
    wall(H, P); balok(H, P, -.34, .20, T - .22, T + .03); tepi(H, (-X, -Z), (-X, WALL + .02)) if kiri else 0; tepi(H, (X, WALL + .02), (X, -Z)) if kanan else 0; tepi(H, (X, -Z), (-X, -Z)); lantai_atas(H, -X, X, -Z, WALL + .18)
    for x, s in ((-X, -1), (X, 1)):                                    # the wall in section
        q = Polygon([(-(WALL - .16), S0), (-(WALL + .13), S0), (-(WALL + .01), T - .22), (-(WALL - .16), T - .22)]); H.sheet("BetonK", q if s > 0 else affinity.scale(q, -1, 1, origin=(0, 0)), (x + s * .006, 0, 0), B if s > 0 else F, UP, 2.)


@modul("kanal-lurus")
def lurus(H):
    X = Z = 4.; alas_modul(H, X, Z); tanggul(H); water = rect(-X, -Z, X, -WALL).difference(rect(.9, -Z, X, -2.75)); kolam_air(H, water, [((-X, WALL + .12), (-X, Z)), ((-X, Z), (.9, Z)), ((X, 2.75), (X, WALL + .12))])
    turap(H, [(X, 2.75), (.9, 2.75)]); turap(H, [(.9, 2.75), (.9, Z)], miring=.0, deep=.08); balok(H, [(X, 2.75), (.78, 2.75)], -.34, .20, T - .22, T + .03); balok(H, [(.9, 3.09), (.9, Z)], -.34, .12, T - .22, T + .03); trotoar(H, rect(.9, -Z, X, -2.75)); tepi(H, (.9, Z), (X, Z)); tepi(H, (X, Z), (X, 2.75)); lantai_atas(H, .9, X, 2.6, Z)
    pagar(H, [(1.55, WALL), (X, WALL)]); pagar(H, [(-X, WALL), (.75, WALL)]); pagar(H, [(X, 2.75), (1., 2.75)]); kerb(H, [(-X, -2.62), (X, -2.62)], (3.0, 4.6)); rumput(H, -X, X, -3.3, -2.8, 46, seed=2)
    tangga_besi(H, 1.15, WALL + .12, S0 + .7, T, 0); lampu_jalan(H, 0.2, -1.62)
    c = np.array([-2.35, 2.12]); H.put("BetonK", turn_in(*skin(np.array([[(c[0] + r * np.cos(a), c[1] + r * np.sin(a), z) for a in np.linspace(0, 2 * np.pi, 29)] for z, r in ((WALL - .1, .34), (WALL + .42, .34), (WALL + .42, .37), (WALL + .52, .37), (WALL + .52, .37), (WALL + .52, .28), (WALL + .52, .28), (WALL - .1, .28))][::-1]), False, True)))
    H.solid("Black", Point(0, 0).buffer(.28, 16), (c[0], c[1], WALL + .16), R, UP, .01); curahan(H, (c[0], c[1] - .13, WALL + .46), (c[0], W, WALL + 1.02), .20, .24); cincin(H, c[0], WALL + 1.05, .95)
    a, b = np.array([-.35, WALL + .22]), np.array([.95, 3.3]); t = np.linspace(0, 1, 60); m = a + (b - a) * t[:, None] + np.array([-1.05, .55]) * (np.sin(np.pi * t) * (1 - .35 * t))[:, None]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(m, axis=0).T))]; at = lambda v: np.array([np.interp(v, s, m[:, i]) for i in (0, 1)]); H.bent("Black", [(x, W + .03, z) for x, z in m[::3]], .012, 6); k = int(s[-1] / .46)
    for i in range(k):                                                                                 # the floating boom
        v = (i + .5) * s[-1] / k; p0, p1 = at(v - .18), at(v + .18); q0, q1 = np.array([p0[0], W + .035, p0[1]]), np.array([p1[0], W + .035, p1[1]]); H.turned("Pelampung", q0, unit((q1 - q0)[None])[0], [(0, 0), (.0, .055), (.03, .088), (.33, .088), (.36, .055), (.36, 0)], 14)
    r = np.random.default_rng(5)
    for i in range(9):
        x, z = r.uniform(.4, 3.4), r.uniform(.2, 1.9); batu(H, x, W - .04 if i < 5 else dasar(x, z) + .05, z, r.uniform(.25, .55), i)
    sampah(H, [("papan", .1, 1.4, 60), ("botol", .5, 1.0, 20), ("gabus", -.1, 1.9, 35), ("daun", -2.6, 2.4, 0), ("kelapa", .2, 2.35, 0), ("daun", 2.6, .1, 80)])


def tulisan(H, key, baris, o, w, h, warna, a=R, miring=0., wh=(900, 420), size=150):
    """Words painted on a wall, worn by rain."""
    im = Image.new("L", wh, 0); d = ImageDraw.Draw(im); k = len(baris)
    for i, t in enumerate(baris):
        d.text((wh[0] / 2, wh[1] * (i + .5) / k), t, 255, f_(size, BOLD), anchor="mm")
    m = np.asarray(im, float) * np.clip(.86 + .30 * noise(1200, (5, 1), (1.2, .6), seed=len(key))[:wh[1], :wh[0]], .15, 1); im = Image.fromarray(np.dstack([np.full((*m.shape, 3), warna, np.uint8), m.astype(np.uint8)]), "RGBA"); H.pic(key, im, o, a, w, h, unit(np.array([[0, 1, -miring]], float))[0], rough=.9)


@modul("kanal-tikungan")
def tikungan(H):
    C, r0, r1 = (4., 4.), 4. - WALL, 8.; kotak = rect(-4, -4, 4, 4); luar = Point(4, -4).buffer(r1, 48).intersection(kotak); cincin_ = lambda a, b: Point(4, -4).buffer(b, 48).difference(Point(4, -4).buffer(a, 48)).intersection(kotak)
    alas_modul(H, 0, 0, bulat=luar.buffer(.45, join_style=2)); trotoar(H, cincin_(r0 + .02, r0 + 1.42)); H.sheet("RumputK", cincin_(r0 + 1.42, r0 + 2.15), (0, T, 0), R, B, 2.2, .8); trotoar(H, cincin_(r0 + 2.15, r1), y=T + .012); P = busur_(C, r0, 180, 270)
    turap(H, P); balok(H, P, -.34, .20, T - .22, T + .03); pagar(H, P); kerb(H, busur_(C, r0 + 1.42, 180, 270)); kolam_air(H, Point(4, -4).buffer(r0, 48).intersection(kotak), [((WALL + .12, 4), (4, 4)), ((4, 4), (4, WALL + .12))])
    tepi(H, (4, WALL + .02), (4, -4)); tepi(H, (-4, 4), (WALL + .02, 4)); tepi(H, 0, 0, P=busur_(C, r1, 270, 180, 80)); r = np.random.default_rng(4)
    for _ in range(46):
        a, q = np.radians(r.uniform(181, 269)), r0 + r.uniform(1.6, 2.1); x, z = C[0] + q * np.cos(a), C[1] + q * np.sin(a); rumput(H, x, x + .01, z, z + .01, 1, seed=int(r.integers(1e6)))
    for x in np.arange(-4, 4, .5):
        z0 = max(-4, 4 - np.sqrt(max(0, r1 ** 2 - (4 - x - .5) ** 2))); z1 = 4 if x + .5 <= WALL else 4 - np.sqrt(max(0, r0 ** 2 - (4 - x - .25) ** 2)); lantai_atas(H, x, x + .5, z0, z1)
    for w in ((WALL, 4, 1), (4, WALL, 0)):
        q = Polygon([(-.16, S0), (.13, S0), (.01, T - .22), (-.16, T - .22)]); H.sheet("BetonK", q, (WALL, 0, 4.006), R, UP, 2.) if w[2] else H.sheet("BetonK", affinity.scale(q, -1, 1, origin=(0, 0)), (4.006, 0, WALL), B, UP, 2.)
    batu(H, 1.6, W - .05, 1.0, .42, 1); batu(H, 2.0, W - .07, 1.25, .30, 2); sampah(H, [("botol", .6, 2.2, 40), ("daun", 2.6, 2.6, 0), ("daun", 1.0, 3.1, 70), ("kelapa", 3.1, .6, 0)])


@modul("kanal-outlet")
def outlet(H):
    X = Z = 4.; alas_modul(H, X, Z); tanggul(H, wall=tembok); gunduk = lambda x, z: sum(1.62 * np.exp(-((x - e * 4.) / 1.25) ** 2) for e in (-1, 1)) * np.clip(1 - (z - WALL) / 2.7, 0, 1); bed = lambda x, z: dasar(x, z) + gunduk(x, z)
    kolam_air(H, rect(-X, -Z, X, -WALL), [((-X, WALL + .12), (-X, Z)), ((-X, Z), (X, Z)), ((X, Z), (X, WALL + .12))], bed); g = np.random.default_rng(3); k = 0
    for x in np.arange(-3.86, 3.9, .335):                             # heaps of river stones on both sides
        for j, z in enumerate(np.arange(WALL + .16, 1.6, .31)):
            q = x + (.17 if j % 2 else 0); h = gunduk(q, z)
            if h > .34 and abs(q) < 3.86:
                k += 1; batu(H, q + g.normal(0, .02), bed(q, z) + .06, z + g.normal(0, .02), g.uniform(.36, .46), k, flat=.8)
    c, y, z1 = -.35, 1.98, WALL + 1.0; k = .78
    with H.at(c * (1 - k), 2.17 - y * k, WALL * (1 - k), 0, k, solid=False):
        ring = lambda prof: turn_in(*skin(np.array([[(c + r * np.cos(a), y + r * np.sin(a), z) for a in np.linspace(0, 2 * np.pi, 41)] for z, r in prof][::-1]), False, True)); H.put("BetonK", ring([(WALL - .1, .74), (z1 - .16, .74), (z1 - .16, .74), (z1 - .16, .79), (z1 - .16, .79), (z1, .79), (z1, .79), (z1, .60), (z1, .60), (WALL - .1, .60)])); H.put("Karat", ring([(z1, .80), (z1 + .05, .80), (z1 + .05, .80), (z1 + .05, .585), (z1 + .05, .585), (z1 - .3, .585)]))
        H.solid("Black", Point(0, 0).buffer(.62, 24), (c, y, WALL + .13), R, UP, .01); [H.rod("KaratG", (c + v, y - np.sqrt(.36 - v * v), WALL + .42), (c + v, y + np.sqrt(.36 - v * v), WALL + .42), .016, 6) for v in np.linspace(-.48, .48, 9)]
        with H.at(c, y + .80, z1 + .08, 0, pitch=-76, solid=False):         # the flap valve, pushed open by the water
            H.solid("Karat", Point(0, -.80).buffer(.74, 28), (0, 0, -.025), R, UP, .05, back=True); [H.box("KaratG", v - .035, v + .035, -1.46, .05, .025, .065) for v in (-.30, .30)]; H.box("KaratG", -.62, .62, -.86, -.78, .025, .055); H.rod("KaratG", (-.44, .02, 0), (.44, .02, 0), .035, 10);
            for a in np.linspace(0, 2 * np.pi, 17)[:-1]: H.turned("KaratG", (.69 * np.cos(a), -.80 + .69 * np.sin(a), .025), (0, 0, 1), [(0, .026), (.016, .022), (.020, 0)], 8)
        [H.box("KaratG", c + v - .05, c + v + .05, y + .70, y + .86, z1 - .04, z1 + .10) for v in (-.44, .44)]
    curahan(H, (c, 1.93, WALL + .80), (c, W - .02, WALL + 1.42), .36, .44, seed=3); cincin(H, c, WALL + 1.6, 1.6, 7); m = .12 / (T - .22 - S0); tulisan(H, "outlet", ("OUTLET", "DRAINASE"), (-3.0, 1.98, WALL + .12 * (T - .22 - 1.98) / (T - .22 - S0) + .012), 1.35, .62, (58, 56, 52), miring=m)
    tangga_besi(H, 1.75, WALL + .10, W - .3, T, 0); pagar(H, [(-X, WALL), (1.38, WALL)]); pagar(H, [(2.12, WALL), (X, WALL)]); kerb(H, [(-X, -2.62), (X, -2.62)], (3.4, 5.)); rumput(H, -X, X, -3.3, -2.8, 46, seed=6); batu(H, -1.3, W - .06, 2.7, .42, 91); batu(H, 1.9, W - .08, 2.1, .36, 92); batu(H, 2.5, W - .10, 1.7, .44, 93); sampah(H, [("daun", -2.2, 3.1, 30), ("botol", 1.2, 3.0, 70)])


@modul("kanal-pintu-air")
def pintu_air(H):
    X = 3.; k = -1.4; m = .30; alas_modul(H, X, X); darat = rect(-X, -X, X, X).difference(rect(k, -X, X, -k)); trotoar(H, darat, tex=2.4); e = 1.75; water = rect(k, -X, X, -k).difference(rect(e, -X, X, -e)); y0 = W + .26
    tembok(H, [(k, k), (X, k)], miring=m, y1=T - .16); tembok(H, [(k, X), (k, k)], miring=m, y1=T - .16); balok(H, [(k, k), (X, k)], -.26, .10, T - .16, T + .03); balok(H, [(k, X), (k, k)], -.26, .10, T - .16, T + .03)
    kolam_air(H, water, [((k + m, X), (e, X)), ((X, e), (X, k + m))]); tepi(H, (-X, -X), (-X, X)); tepi(H, (-X, X), (k + .02, X)); tepi(H, (X, k + .02), (X, -X)); tepi(H, (X, -X), (-X, -X)); q = Polygon([(-.16, S0), (m, S0), (.0, T - .16), (-.16, T - .16)]); H.sheet("BetonK", q, (k, 0, X + .006), R, UP, 2.); H.sheet("BetonK", affinity.scale(q, -1, 1, origin=(0, 0)), (X + .006, 0, k), B, UP, 2.)
    H.box("BetonK", e, X, y0 - .22, y0, e, X, 2.); H.box("BetonK", e - .10, X, y0, y0 + .07, e - .10, e + .22, 2.); H.box("BetonK", e - .10, e + .22, y0, y0 + .07, e + .22, X, 2.); tembok(H, [(X, e), (e, e)], y1=y0 - .2, miring=.1); tembok(H, [(e, e), (e, X)], y1=y0 - .2, miring=.1); tepi(H, (e, X), (X, X), y0 - .1); tepi(H, (X, X), (X, e), y0 - .1); H.block(e, X, e, X, y0)
    lantai_atas(H, -X, k + .1, -X, X); lantai_atas(H, k + .1, X, -X, k + .1); c, w, zf = .75, .68, k + m + .10; H.solid("Black", rect(-w + .1, S0, w - .1, W + .55), (c, 0, k + .16), R, UP, .02)            # the gate: channel posts, a rusty leaf on a screw, a hand wheel
    for s in (-1, 1):
        H.box("Galvan", c + s * w - .09, c + s * w + .09, S0, T + .95, zf - .30, zf - .22); H.box("Galvan", c + s * w - .09, c + s * w + .09, S0, T + .95, zf - .02, zf + .05); H.box("Galvan", c + s * (w + .06) - .03, c + s * (w + .06) + .03, S0, T + .95, zf - .22, zf - .02); [H.box("KaratG", c + s * w - .12, c + s * w + .12, v, v + .05, zf + .05, zf + .06) for v in (T - .5, T + .4)]
    H.box("Galvan", c - w - .12, c + w + .12, T + .95, T + 1.12, zf - .33, zf + .08); H.box("Galvan", c - w + .09, c + w - .09, T + .15, T + .22, zf - .26, zf - .20); H.lathe("KaratG", (c, T + 1.12, zf - .12), [(0, .11), (.05, .11), (.06, .06), (.16, .05), (.16, 0)], 16); H.rod("Steel", (c, T + 1.2, zf - .12), (c, T + 1.72, zf - .12), .020, 10)
    ring = np.array([(c + .30 * np.cos(a), T + 1.34, zf - .12 + .30 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 33)]); H.bent("KaratG", ring, .024, 8, step=.05); [H.rod("KaratG", (c, T + 1.31, zf - .12), ring[i], .015, 7) for i in range(0, 32, 5)]; H.lathe("KaratG", (c, T + 1.27, zf - .12), [(0, .055), (.10, .055), (.11, 0)], 14)
    H.pivot("Daun", (c, 0, zf - .12), openShift=[0, .95, 0]); old = H.into; H.into = "Daun"; H.box("Karat", c - w + .06, c + w - .06, S0 + .5, W + .72, zf - .15, zf - .11, 1.); [H.box("KaratG", c - w + .06, c + w - .06, v, v + .07, zf - .11, zf - .05) for v in (S0 + .55, W - .1, W + .30, W + .65)]; [H.box("KaratG", v - .03, v + .03, S0 + .5, W + .70, zf - .11, zf - .06) for v in (c - .3, c + .3)]; H.rod("Steel", (c, W + .70, zf - .12), (c, T + 1.1, zf - .12), .020, 10); H.box("KaratG", c - .09, c + .09, W + .66, W + .84, zf - .15, zf - .07); H.into = old
    at = lambda y: k + m * (T - .16 - y) / (T - .16 - S0) + .02; yy = S0 + .95; H.pic("ukur", ukur, (2.1, yy, at(yy)), R, .34, 1.44, unit(np.array([[0, 1, -m / (T - .16 - S0)]]))[0], rough=.5, frame="White", deep=.012)
    tangga_besi(H, k + .16, .55, S0 + .6, T, 90, lengkung=.55); lx, lz = k - .30, 1.75; H.lathe("Galvan", (lx, T, lz), [(0, .09), (.02, .09), (.03, .035), (.42, .035), (.44, .10), (.48, .10), (.48, 0)], 18); H.lump("LampuK", (lx, T + .62, lz), .24, .10, 0, 0, 1.2, 1, .0); H.lathe("Lamp", (lx, T + .50, lz), [(0, .03), (.10, .045), (.16, 0)], 10)
    for i in range(6):
        a = i * np.pi / 6; t = np.linspace(-.12, np.pi + .12, 13); H.bent("KaratG", [(lx + .15 * np.cos(v) * np.cos(a), T + .60 + .20 * np.sin(v), lz + .15 * np.cos(v) * np.sin(a)) for v in t], .007, 5, step=.05)
    for h, r_ in ((.60, .15), (.70, .13)): H.bent("KaratG", [(lx + r_ * np.cos(a), T + h, lz + r_ * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 19)], .007, 5, step=.05)
    H.block(lx - .12, lx + .12, lz - .12, lz + .12, T + .8, T); sampah(H, [("daun", -.2, 1.6, 0), ("botol", .7, .9, 60)]); return dict(use=dict(on="Buka pintu air", off="Tutup pintu air"))


def pelampung(H, x, y, z, r=.27):
    """A lifebuoy hung on a wall."""
    for i in range(8):
        a = np.linspace(i * np.pi / 4, (i + 1) * np.pi / 4, 7) + np.pi / 8; H.bent("White" if i % 2 else "Red", [(x + r * np.cos(v), y + r * np.sin(v), z) for v in a], .062, 12, step=.06)
    H.bent("Rope", [(x + (r + .07 + .02 * np.sin(4 * v)) * np.cos(v), y + (r + .07 + .02 * np.sin(4 * v)) * np.sin(v), z + .03) for v in np.linspace(0, 2 * np.pi, 33)], .009, 6, step=.05); H.rod("Steel", (x, y + r - .02, z - .08), (x, y + r - .02, z + .04), .012, 6)


def bolder(H, x, y, z):
    H.lathe("KaratG", (x, y, z), [(0, .16), (.03, .16), (.04, .10), (.20, .085), (.23, .15), (.29, .16), (.31, .12), (.32, 0)], 20); H.block(x - .13, x + .13, z - .13, z + .13, y + .32, y)


def tangga_beton(H, x0, x1, za, zb, ya, yb, n):
    """Steps down from the height ya at za to yb at zb (towards the viewer)."""
    H.box("BetonK", x0, x1, yb - .1, ya, za - .06, za, 2., skip="db")
    for i in range(1, n):
        y = ya + (yb - ya) * i / n; z = za + (zb - za) * (i - 1) / (n - 1); H.box("BetonK", x0, x1, yb - .1, y, z, zb if i == n - 1 else z + (zb - za) / (n - 1), 2., skip="dblr"); H.box("Lantai", x0, x1, y - .035, y + .002, z - .0, z + (zb - za) / (n - 1) + .025, 3., skip="d")


@modul("kanal-tangga")
def tangga(H):
    X = Z = 4.; Q = W + .28; zq, zw, xr, s0, s1, st = -1.6, .20, 1.9, -3.76, -2.2, -3.2; alas_modul(H, X, Z); atas = unary_union([rect(-X, -zq, X, Z), rect(xr, -Z, X, -zq)]).difference(rect(-X, -zq, s1, -st)); trotoar(H, atas, "LantaiBata", tex=2.); trotoar(H, rect(-X, -zw, xr, -zq), y=Q, tex=2.4)
    lereng = lambda x, z: np.interp(z, [st, zq], [T, Q]); wall = dict(miring=.05); tembok(H, [(s1, zq), (xr, zq)], **wall); balok(H, [(s1 - .0, zq), (xr, zq)], -.30, .14, T - .2, T + .03); tembok(H, [(xr, zq), (xr, Z)], **wall); balok(H, [(xr, zq + .0), (xr, Z)], -.30, .14, T - .2, T + .03); tembok(H, [(s1, st), (s1, zq)], y1=T, miring=0.); balok(H, [(s1, st), (s1, zq)], -.30, .0, T - .1, T + .03); H.sheet("BetonK", rect(0, .0, .30, .03), (xr, T, zq), R, UP)
    tangga_beton(H, s0, s1, st, zq, T, Q, 8); H.solid("BetonK", Polygon([(-st, S0 + .8), (-st + .30, S0 + .8), (-st + .30, T + .10), (-st, T + .10), (-zq - .06, Q + .16), (-zq - .06, Q - .3)]), (-X, 0, 0), B, UP, s0 + X, tex=2.)
    tembok(H, [(-X, zw), (xr, zw)], y1=Q - .16, miring=.10); balok(H, [(-X, zw), (xr, zw)], -.34, .10, Q - .18, Q + .02); H.sheet("KuningK", rect(-X, -zw - .06, xr, -zw + .12), (0, Q + .024, 0), R, B, 1.5, .5); kolam_air(H, rect(-X, -Z, xr, -zw), [((-X, zw + .10), (-X, Z)), ((-X, Z), (xr - .05, Z))])
    tepi(H, (-X, -Z), (-X, st)); tepi(H, (-X, st), (-X, zq), lereng); tepi(H, (-X, zq), (-X, zw + .01), Q); tepi(H, (xr + .01, Z), (X, Z)); tepi(H, (X, Z), (X, -Z)); tepi(H, (X, -Z), (-X, -Z)); H.sheet("BetonK", Polygon([(-.16, S0), (.10, S0), (.0, Q - .16), (-.16, Q - .16)]), (-X - .006, 0, zw), F, UP, 2.)
    H.box("BetonK", xr, X, T, T + .012, zq - .34, zq - .12, 2.); pagar(H, [(s1, zq), (xr, zq)], ujung=(.1, .0)); pagar(H, [(xr, zq + .1), (xr, Z)]); lampu_jalan(H, xr + .42, zq - .5, yaw=-45); [bolder(H, x, Q, zw - .62) for x in (-3.1, .2)]; [tangga_besi(H, x, zw + .06, W - .6, Q, 0, lengkung=.38, mat="KaratG") for x in (-1.5, 1.05)]
    pelampung(H, -1.0, 2.42, zq + .13); tulisan(H, "awas", ("HATI-HATI,", "TEPI KANAL LICIN"), (-.35, 2.18, zq + .045), 1.5, .44, (172, 48, 38), wh=(1100, 320), size=118)
    p = [(xr - .22, W - .5, 1.0), (xr - .22, 2.42, 1.0), (xr - .22, 2.42, Z + .16), (X + .12, 2.42, Z + .16)]; H.bent("Karat", bend(p, .16, 8), .095, 14, step=.06)
    for q, d in (((xr - .22, 2.0, 1.0), UP), ((xr - .22, 2.42, 1.7), F), ((xr - .22, 2.42, 2.7), F), ((xr - .22, 2.42, 3.6), F), ((2.4, 2.42, Z + .16), R), ((3.5, 2.42, Z + .16), R)): H.turned("KaratG", np.array(q) - np.array(d, float) * .035, d, [(0, 0), (0, .125), (.07, .125), (.07, 0)], 16)
    H.turned("KaratG", (X + .06, 2.42, Z + .16), R, [(0, 0), (0, .14), (.07, .14), (.07, .08), (.03, .08), (.03, 0)], 16); [H.box("KaratG", xr - .22, xr - .02, 2.40, 2.44, z - .03, z + .03) for z in (1.75, 2.75, 3.65)]
    lantai_atas(H, -X, X, -Z, st); lantai_atas(H, s1, X, st, zq + .1); lantai_atas(H, xr - .1, X, zq, Z); lantai_atas(H, -X, xr, zq, zw + .1, Q); H.floor(s0, s1, st, zq, T, Q, "z"); H.block(-X, s0, st, zq, T); sampah(H, [("papan", -1.0, 1.7, 15), ("gabus", .1, 2.3, 40), ("kotak", -1.5, 3.0, 65), ("daun", -2.8, 1.2, 0), ("daun", .8, 3.2, 60), ("botol", -3.1, 2.6, 20), ("kelapa", 1.0, 1.5, 0)])


@modul("kanal-dok")
def dok(H):
    X = 3.; Q = W + .45; zu, zw, a, b, zn = -1.3, .9, .3, 1.5, .02; alas_modul(H, X, X); trotoar(H, rect(-X, -zu, X, X)); trotoar(H, rect(-X, -zw, X, -zu).difference(rect(a, -zw, b, -zn)), y=Q, tex=2.6); tembok(H, [(-X, zu), (X, zu)], miring=.04, y1=T - .18); balok(H, [(-X, zu), (X, zu)], -.40, .08, T - .18, T + .03)
    for p, q in (((-X, zw), (a, zw)), ((b, zw), (X, zw))): tembok(H, [p, q], y1=Q - .14, miring=.16); balok(H, [p, q], -.30, .06, Q - .16, Q + .02)
    for p, q in (((a, zw), (a, zn)), ((a, zn), (b, zn)), ((b, zn), (b, zw))): tembok(H, [p, q], y1=Q, miring=0.)
    tangga_beton(H, a, b, zn, zw + .12, Q, W + .02, 5); kolam_air(H, rect(-X, -X, X, -zw).union(rect(a, -zw, b, -zn)), [((-X, zw + .16), (-X, X)), ((-X, X), (X, X)), ((X, X), (X, zw + .16))])
    tepi(H, (-X, -X), (-X, zu)); tepi(H, (-X, zu), (-X, zw), Q); tepi(H, (X, zw), (X, zu), Q); tepi(H, (X, zu), (X, -X)); tepi(H, (X, -X), (-X, -X)); q = Polygon([(-.16, S0), (.16, S0), (.0, Q - .14), (-.16, Q - .14)]); H.sheet("BetonK", q, (-X - .006, 0, zw), F, UP, 2.); H.sheet("BetonK", affinity.scale(q, -1, 1, origin=(0, 0)), (X + .006, 0, zw), B, UP, 2.)
    tangga_besi(H, -1.7, zu + .06, Q + .02, T, 0, lengkung=.62)
    for x in (-.75, 2.25):                                              # mooring rings on their plates
        with H.at(x, Q, .28, 20, solid=False):
            H.box("KaratG", -.15, .15, 0, .025, -.11, .11); H.bent("KaratG", [(-.07, .02, 0), (-.06, .11, 0), (0, .14, 0), (.06, .11, 0), (.07, .02, 0)], .020, 8, step=.03); H.bent("KaratG", [(.0 + .012 * np.sin(v), .10 + .13 * np.sin(v) * .35 - .02, .13 + .13 * np.cos(v)) for v in np.linspace(0, 2 * np.pi, 25)], .018, 8, step=.03); [H.lathe("Steel", (u, .025, v), [(0, .018), (.012, 0)], 6) for u in (-.12, .12) for v in (-.08, .08)]
    batu(H, -.9, W - .05, 2.0, .40, 4); batu(H, 1.7, W - .05, 1.7, .34, 6); batu(H, 1.35, W - .08, 1.95, .26, 7); sampah(H, [("daun", .4, 2.4, 0), ("botol", -2.0, 1.7, 50)]); lantai_atas(H, -X, X, -X, zu + .06); lantai_atas(H, -X, a, zu, zw, Q); lantai_atas(H, b, X, zu, zw, Q); lantai_atas(H, a, b, zu, zn, Q); H.floor(a, b, zn, zw + .1, Q, W, "z")


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
