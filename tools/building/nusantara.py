"""Eating houses in the old styles of the islands: a Padang house, two joglos, a rumah gadang and a thatched bamboo hall. python3 nusantara.py out-folder [name...]"""
import sys
from resto import *

ALL = {}
shop = lambda name, kind="building": (lambda fn: ALL.setdefault(name, (fn, kind)))


def ijerami(rgb, seed=5, n=768):
    """Straw or palm fibre lying straight down the slope."""
    g = np.random.default_rng(seed); a = np.zeros((n, n)); x = np.arange(n)
    for w, k in ((1, .16), (3, .13), (9, .08)):                               # stalks of three widths, each a little wavy and of its own length
        rows = np.repeat(g.normal(0, 1, (6, n // w + 1)), w, 1)[:, :n]; b = np.asarray(Image.fromarray(np.float32(rows)).resize((n, n), Image.BICUBIC)); a += k * np.clip(b, -2, 2)
    return image(rgb, a + noise(n, (60, .05), seed=seed + 1))


def ukiran(back=(112, 52, 36), ink=(196, 142, 78), n=512):
    """A carved board: vines round flowers."""
    im = Image.new("RGB", (n, n), back); q = ImageDraw.Draw(im)
    for cx in (0, 128, 256, 384, 512):
        for cy in (0, 128, 256, 384, 512):
            if (cx + cy) // 128 % 2 == 0:
                for i in range(8):
                    a = i * np.pi / 4; x, y = cx + 30 * np.cos(a), cy + 30 * np.sin(a); q.ellipse((x - 13, y - 13, x + 13, y + 13), fill=ink)
                q.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(214, 172, 96))
            else:
                for r in (52, 38, 24):
                    q.arc((cx - r, cy - r, cx + r, cy + r), r * 5, r * 5 + 270, fill=ink, width=7)
    return Image.fromarray(np.clip(np.asarray(im, float) * (1 + noise(n, (2, .06), (30, .05), seed=4))[..., None], 0, 255).astype(np.uint8))


def batik(back=(226, 200, 160), ink=(120, 66, 40), n=512):
    im = Image.new("RGB", (n, n), back); q = ImageDraw.Draw(im)
    for i in range(5):
        for j in range(5):
            x, y = i * 128 + (64 if j % 2 else 0), j * 128
            for k in range(4):
                a = k * np.pi / 2 + .785; u, v = x + 34 * np.cos(a), y + 34 * np.sin(a); q.ellipse((u - 24, v - 24, u + 24, v + 24), outline=ink, width=8); q.ellipse((u - 7, v - 7, u + 7, v + 7), fill=(160, 90, 50))
            q.ellipse((x - 9, y - 9, x + 9, y + 9), fill=ink)
    return im


LOOK["Genteng"] = lambda M, n: M(n, image=roof_tiles((190, 92, 60)), rough=.85)
LOOK["GentengJ"] = lambda M, n: M(n, image=roof_tiles((176, 88, 56)), rough=.85)
LOOK["Bubungan"] = lambda M, n: M(n, image=plaster((168, 80, 52)), rough=.85)
LOOK["Ijuk"] = lambda M, n: M(n, image=ijerami((84, 66, 56), 3), rough=.95)
LOOK["Alang"] = lambda M, n: M(n, image=ijerami((206, 172, 108), 5), rough=.95, double=True)
LOOK["Ukir"] = lambda M, n: M(n, image=ukiran(), rough=.7)
LOOK["Ukir2"] = lambda M, n: M(n, image=ukiran((92, 54, 36), (168, 116, 66)), rough=.7)
LOOK["Tanduk"] = lambda M, n: M(n, lin((186, 184, 178)), .5, .3)
LOOK["KayuTua"] = lambda M, n: M(n, image=wood((128, 78, 50), seed=21), rough=.65)
LOOK["KayuMerah"] = lambda M, n: M(n, image=wood((150, 82, 52), seed=22), rough=.6)
LOOK["Gedek"] = lambda M, n: M(n, image=weave((214, 180, 120), cells=10, dark=.45), rough=.85)
LOOK["Batik"] = lambda M, n: M(n, image=batik(), rough=.85, double=True)
LOOK["BatuKali"] = lambda M, n: M(n, image=stained((132, 130, 126), 37, amount=.5), rough=.93)
LOOK["BatuPeta"] = lambda M, n: M(n, image=flagstones(), rough=.9)
LOOK["Kolam"] = lambda M, n: M(n, lin((74, 132, 140)), .06, 0, alpha=.86, coat=1.)
LOOK["Teratai"] = lambda M, n: M(n, lin((236, 150, 184)), .6, double=True)


def flagstones(rgb=(170, 166, 156), n=768, seed=4):
    """Flat stones of any shape with dark joints."""
    g = np.random.default_rng(seed); p = np.concatenate([g.uniform(0, 1, (26, 2))]); q = np.vstack([p + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); y, x = np.mgrid[:n, :n] / n; d = np.full((n, n), 9.); e = np.full((n, n), 9.); w = np.zeros((n, n), int)
    for i, (u, v) in enumerate(q):
        r = np.hypot(x - u, y - v); m = r < d; e = np.where(m, d, np.minimum(e, r)); w = np.where(m, i % 26, w); d = np.where(m, r, d)
    t = g.normal(0, .09, 26)[w]; k = np.clip((e - d - .010) * 60, 0, 1); return image(rgb, t * k - .42 * (1 - k) + noise(n, (3, .05), (30, .04), seed=6))


# --- roofs --------------------------------------------------------------------------------------------------------------------------------------------
def kisi(H, mat, g, tex=1.36, flip=False, swap=False):
    """A smooth curved sheet through a grid of points, rows running down the slope; outside where rows x columns points."""
    g = np.array(g, float); m, n = g.shape[:2]; dv, du = np.gradient(g, axis=0), np.gradient(g, axis=1); N = np.cross(du, -dv); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-12; lu = np.concatenate([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(g, axis=1), axis=2), 1)], 1); lu = lu - lu[:, n // 2:n // 2 + 1]; lv = np.concatenate([np.zeros((1, n)), np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=2), 0)], 0)
    k = np.arange(m * n).reshape(m, n); a, b, c, d = (v.ravel() for v in (k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:])); T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    if flip:
        T, N = T[:, ::-1], -N
    H.put(mat, turn_in(g.reshape(-1, 3), T, N.reshape(-1, 3), np.stack([lu, -lv], 2).reshape(-1, 2) / tex))


def bagonjong(H, l, d, ye, yr, rise=1.3, out=.55, mat="Genteng", ends=(1, 1), gable="Ukir", edge="Tanduk", under="KayuTua", horn=.85, gx=.5, power=2.6):
    """A roof whose ridge, l long along x, sweeps up into horns; d: from the ridge to the eave on each side. ends: which ends rise."""
    us = np.linspace(-1, 1, 25); ts = np.linspace(0, 1, 9); k = lambda u: (ends[1] if u > 0 else ends[0]) * abs(u) ** power
    f = lambda u, t: np.array([u * (l / 2 + out * (1 - t) ** 1.5 * (ends[1] if u > 0 else ends[0]) * abs(u) ** 3), ye + rise * .30 * k(u) * t + ((yr + rise * k(u)) - ye) * (1 - t) ** 1.30 * 1., d * t])
    for s in (1, -1):
        g = np.array([[f(u, t) * [1, 1, s] for u in us] for t in ts]); g = g if s > 0 else g[:, ::-1]; kisi(H, mat, g); kisi(H, under, g - [0, .07, 0], 1.2, True); e = g[-1]; kisi(H, under, np.array([e, e - [0, .07, 0]]), 1.)
    H.bent("Bubungan" if mat == "Genteng" else mat, np.array([f(u, 0) + [0, .02, 0] for u in np.linspace(-1, 1, 41)]), .075, 8, step=.2)
    for s, on in ((-1, ends[0]), (1, ends[1])):
        if on is None:
            continue
        for z in (1, -1):
            H.bent(edge, np.array([f(s, t) * [1, 1, z] + [0, .015, 0] for t in np.linspace(0, 1, 14)]), .050, 7, step=.2)
        if horn and on:
            p = f(s, 0); q = f(s * .93, 0); v = (p - q) / np.linalg.norm(p - q); w = np.array([s * .10, 1, 0]); path = [p - v * .1, p + v * .08, p + v * .10 + w * horn * .35, p + v * .12 + w * horn]
            for a, b, r in ((path[0], path[2], .065), (path[2], path[3], .034)):
                H.rod(edge, a, b, r, 10)
            [H.lathe(edge, path[2] + (path[3] - path[2]) * c - [0, .03, 0], [(0, 0), (.01, .06), (.03, .075), (.05, .06), (.06, 0)], 12) for c in (.05, .35, .6)]
        u = 1 - gx / (l / 2); prof = [f(s * u, t) for t in np.linspace(0, 1, 11)]; pts = [(p[2], p[1] - .05) for p in prof] + [(-p[2], p[1] - .05) for p in prof[::-1]]; low = min(p[1] for p in pts); sh = Polygon([(a, b) for a, b in pts] + [(-d, low - .0)]).buffer(0)
        x = f(s * u, 0)[0]; a = B if s > 0 else F; sg = 1 if s < 0 else -1; H.solid(gable, affinity.scale(sh, sg, 1, origin=(0, 0)), (x, 0, 0), a, UP, .05, back=True, tex=.9, grid=.4); H.box("KayuTua", x - .05, x + .05, low - .02, low + .12, -d + .05, d - .05)


def limas(H, x, z, y0, x1, z1, y1, mat="GentengJ", row=.34, under="KayuTua", hips=True, lip=.045):
    """Four tiled slopes from the eave rectangle (half x, half z at y0) to a smaller one at y1."""
    A = [(-x, y0, z), (x, y0, z), (x, y0, -z), (-x, y0, -z)]; C = [(-x1, y1, z1), (x1, y1, z1), (x1, y1, -z1), (-x1, y1, -z1)]
    for i in range(4):
        j = (i + 1) % 4; q = [A[i], A[j], C[j], C[i]]
        if np.linalg.norm(np.array(C[i]) - C[j]) < .01:
            q = q[:3]
        H.slope(q, row, lip, mat); p = [np.array(v, float) - [0, .05, 0] for v in q]; H.quad(under, *(p[::-1] if len(p) == 4 else (p[2], p[1], p[0], p[0])), 1.) if len(p) == 4 else None
        a = np.array(A[i], float); b = np.array(A[j], float); H.quad(under, a - [0, .12, 0], b - [0, .12, 0], b + [0, .03, 0], a + [0, .03, 0], 1.); H.quad(under, a + [0, .0, 0], b + [0, .0, 0], b - [0, .12, 0], a - [0, .12, 0], 1.)
        if hips:
            H.ridge(np.array(A[i]) + [0, .04, 0], np.array(C[i]) + [0, .04, 0], .085, "Bubungan")


def mahkota(H, p, yaw, s=1.):
    """The curled leaf at the end of a hip or a ridge."""
    with H.at(*p, yaw, s, solid=False):
        t = np.linspace(0, 1, 11); H.bent("Bubungan", np.stack([0 * t, .30 * t ** .8, .16 * np.sin(t * 3.0)], 1), .045, 8, step=.05); H.lathe("Bubungan", (0, .28, .02), [(0, .055), (.05, .06), (.13, .015), (.14, 0)], 10)


def atap_joglo(H, x, z, ye, x1, z1, ym, xr, yt, mat="GentengJ"):
    """The two-step roof of a joglo: a wide low skirt, a steep crown and a short ridge."""
    limas(H, x, z, ye, x1, z1, ym, mat); limas(H, x1 * .98, z1 * .98, ym - .02, xr, .05, yt, mat); H.ridge((-xr - .1, yt + .06, 0), (xr + .1, yt + .06, 0), .12, "Bubungan")
    for s in (-1, 1):
        mahkota(H, (s * (xr + .08), yt + .10, 0), s * 90, 1.3)
        for w in (-1, 1):
            mahkota(H, (s * x, ye + .06, w * z), np.degrees(np.arctan2(s * x, w * z)), .9)
    mahkota(H, (0, yt + .10, 0), 90, .8)


def alang(H, top, low, k=5, closed=False, thick=.085, seed=1, under=True, mat="Alang", hang=.13):
    """Thatch in courses between two lines of points, left to right as seen from outside."""
    top, low = np.array(top, float), np.array(low, float); n = len(top); g = np.random.default_rng(seed); up = np.gradient(low, axis=0); nrm = np.cross(up, top - low); nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    if closed:
        nrm[0] = nrm[-1] = (nrm[0] + nrm[-1]) / 2
    f = lambda t: top + (low - top) * t
    for i in range(k):
        t0, t1 = i / k, (i + 1) / k; a, b = f(max(0, t0 - .03)), f(t1); j = g.uniform(-.02, .02, (n, 1)); j[-1] = j[0]; c = b + nrm * (thick + j); kisi(H, mat, np.array([a + nrm * .015, a + (c - a) * .5 + nrm * .01, c]), 1.1); kisi(H, mat, np.array([c, b - nrm * .0]), 1.1)
        m = max(8, int(np.linalg.norm(np.diff(low, axis=0), axis=1).sum() / .11)); s = np.linspace(0, n - 1, m + 1); at = lambda v, w: np.array([np.interp(v, np.arange(n), w[:, q]) for q in range(3)]); d = (low - top) / np.linalg.norm(low - top, axis=1)[:, None]; h = hang if i == k - 1 else hang * .55
        for u, v in zip(s, s[1:]):
            p, q, dd = at(u, c), at(v, c), at((u + v) / 2, d); e = h * g.uniform(.5, 1.25); nn = at(u, nrm) * .012; H.quad(mat, p + dd * e + nn + (q - p) * .22, p + dd * e * g.uniform(.8, 1.1) + nn + (q - p) * .78, q + nn, p + nn, 1.1)
    if under:
        kisi(H, "Bambu2", np.array([f(0), f(1)]) - nrm * .02, 1., True)


LOOK["Bambu2"] = lambda M, n: M(n, image=wood((168, 130, 78), seed=24), rough=.8)


# --- pieces --------------------------------------------------------------------------------------------------------------------------------------------
@part
def bambu_(H, p, q, r=.05, mat="Bamboo"):
    """A length of bamboo with its knots."""
    p, q = np.array(p, float), np.array(q, float); H.rod(mat, p, q, r, 9); l = np.linalg.norm(q - p); u = (q - p) / l
    for t in np.arange(.25, l - .08, .42):
        H.rod("Pale", p + u * (t - .008), p + u * (t + .008), r * 1.10, 9)


@part
def tiang_ukir(H, h, w=.18, mat="KayuMerah", base="BatuKali"):
    """A carved post on a stone foot."""
    H.solid(base, rect(-w * .95, -w * .95, w * .95, w * .95), (0, 0, 0), R, B, .06, back=False); H.lathe(base, (0, .06, 0), [(0, w * 1.25), (.10, w * .85), (.101, 0)], 4 * 4); k = w / 2; H.box(mat, -k, k, .16, h, -k, k, 1, .8)
    for y0, y1, g in ((.42, .47, 1.25), (h * .50, h * .50 + .05, 1.25), (h - .32, h - .27, 1.25), (h - .20, h, 1.5)):
        H.box(mat, -k * g, k * g, y0, y1, -k * g, k * g)
    H.box("Ukir", -k - .004, k + .004, h - .27, h - .20, -k - .004, k + .004); H.block(-k, k, -k, k, h)


@part
def lampion(H, drop=.45, r=.12, h=.30):
    """A woven lantern hanging from the origin."""
    H.rod("Dark", (0, 0, 0), (0, -drop, 0), .005, 5); H.lathe("Lampion", (0, -drop - h, 0), [(0, r * .55), (h * .25, r * .92), (h * .5, r), (h * .75, r * .92), (h, r * .5)], 16); [H.lathe("Bambu2", (0, -drop - h + h * k, 0), [(-.008, q * r * 1.03), (.008, q * r * 1.03)], 16) for k, q in ((.02, .58), (.27, .95), (.5, 1.0), (.73, .95), (.98, .55))]


@part
def kursi_rotan(H, cushion="Batik"):
    """A rattan armchair with a cushion, looking to +z."""
    a = np.linspace(-2.2, 2.2, 15); ring = lambda y, r, top: np.stack([r * np.sin(a), y + top * np.cos(a / 2) ** 2, -r * np.cos(a) * .92], 1); g = [ring(.40, .27, 0), ring(.52, .30, .06), ring(.58, .32, .20), ring(.60, .33, .30)]
    kisi(H, "RotanK", np.array(g)[::-1], .5); kisi(H, "RotanK", np.array(g)[::-1] * [.94, 1, .94], .5, True); H.bent("RotanA", g[-1], .022, 7, step=.1); H.lathe("RotanK", (0, .34, 0), [(0, .24), (.07, .29), (.075, 0)], 18); [H.rod("RotanA", (x * .8, 0, z * .8), (x, .36, z), .018, 7) for x in (-.21, .21) for z in (-.19, .19)]; H.lathe("RotanA", (0, .14, 0), [(0, .235), (.02, .235)], 16)
    H.lathe(cushion, (0, .415, .01), [(0, .24), (.03, .265), (.06, .24), (.075, 0)], 18); H.block(-.26, .26, -.26, .26, .45); H.info["seats"].append([0., .48, .03, 0.])


LOOK["RotanK"] = lambda M, n: M(n, image=weave((198, 152, 96), cells=8, dark=.6), rough=.8)


@part
def set_rotan(H, n=3, yaw=0.):
    """Rattan chairs round a low square table."""
    H.P(-.36, .36, .47, .51, -.36, .36, mat="KayuTua", bevel=.008); [H.box("KayuTua", x - .025, x + .025, 0, .47, z - .025, z + .025) for x in (-.29, .29) for z in (-.29, .29)]; H.block(-.36, .36, -.36, .36, .5)
    for i in range(n):
        a = yaw + 2 * np.pi * i / n
        with H.at(np.sin(a) * .82, 0, np.cos(a) * .82, np.degrees(a) + 180):
            H.kursi_rotan()
    for x, z in ((-.12, .10), (.14, -.08)):
        H.cup("White", x, .51, z, .024, .036, .05, .003, 12, "Soy", .8); H.lathe("White", (x, .505, z), [(.004, 0), (.006, .05), (.012, .062), (.012, .058), (.008, .04)], 14)


@part
def kolam(H, pts, seed=2, fish=5, y=.0):
    """A pond ringed with stones; pts: its outline in x, z."""
    g = np.random.default_rng(seed); p = Polygon([(a, -b) for a, b in pts]).buffer(.3).buffer(-.3); H.sheet("Kolam", p, (0, y + .05, 0), R, B, 2.); H.sheet("BatuKali", p, (0, y + .012, 0), R, B, 1.5); ring = np.array(p.exterior.coords); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))]; t = 0.
    while t < s[-1] - .12:
        r = g.uniform(.13, .24); x, z = np.interp(t + r, s, ring[:, 0]), -np.interp(t + r, s, ring[:, 1]); H.lump("BatuKali", (x, y + r * .30, z), r * 2.2, r * .85, g.uniform(0, 3), 0, .8, int(g.integers(1e6)), .16); t += r * 1.75
    c = p.buffer(-.45); b = c.bounds; i = 0
    while i < fish:
        x, z = g.uniform(b[0], b[2]), g.uniform(b[1], b[3])
        if c.contains(shapely.Point(x, z)):
            i += 1; H.lump(("Orange", "PutihM", "Red")[i % 3], (x, y + .052, -z), .34, .055, g.uniform(0, 6), 0, .35, i, .05); H.lump(("Orange", "Orange", "PutihM")[i % 3], (x + .05, y + .055, -z), .12, .04, g.uniform(0, 6), 0, .3, i + 9, .05)
    q = b = p.bounds; H.block(q[0], q[2], -q[3], -q[1], y + .3)


@part
def gentong(H, r=.42, lotus=True, spout=True):
    """A stone basin with water lilies and a bamboo spout."""
    H.lathe("BatuKali", (0, 0, 0), [(0, r * .55), (.06, r * .62), (.30, r), (.42, r * 1.06), (.44, r * 1.02), (.44, r * .92), (.38, r * .90), (.36, 0)], 26); H.lathe("Kolam", (0, .385, 0), [(0, r * .91), (.001, 0)], 26); H.block(-r, r, -r, r, .45); g = np.random.default_rng(3)
    for i in range(7):
        a = i * 2.4; u = r * .62 * np.sqrt((i + .4) / 7); x, z = u * np.cos(a), u * np.sin(a); H.lathe("Leaf2" if i % 2 else "Leaf", (x, .390, z), [(0, 0), (.002, .085), (.003, .09)], 12)
        if i in (1, 4):
            for k in range(9):
                b = k * 2 * np.pi / 9; e = .55 if k % 2 else .95; d = np.array([np.cos(b) * np.cos(e), np.sin(e), np.sin(b) * np.cos(e)]); s_ = np.array([-np.sin(b), 0, np.cos(b)]) * .020; o = np.array([x, .40, z]); H.quad("Teratai", o, o + d * .055 + s_, o + d * .10, o + d * .055 - s_, both=False)
    if spout:
        H.bambu_((-r * 1.05, 0, -r * .5), (-r * 1.05, 1.0, -r * .5), .04); H.bambu_((-r * 1.15, .90, -r * .55), (-r * .1, .78, 0), .028); H.rod("Water", (-r * .1, .78, .0), (-r * .02, .39, .02), .008, 6)


@part
def pagar_bambu(H, l, h=.95, n=None):
    """A bamboo fence along x."""
    n = n or max(3, round(l / .15)); [H.rod("Bamboo", (x, 0, 0), (x, h + .05 * (i % 2), 0), .026, 7) for i, x in enumerate(np.linspace(-l / 2, l / 2, n))]; [H.rod("Bambu2", (-l / 2 - .04, y, .035), (l / 2 + .04, y, .035), .024, 7) for y in (h * .3, h * .78)]; H.block(-l / 2, l / 2, -.04, .06, h)


@part
def saung(H, w=2.3, seed=1):
    """A thatched bamboo shelter with a raised floor, a low table and cushions."""
    k = w / 2; f = .52; yt = 2.15
    for x in (-k + .08, k - .08):
        for z in (-k + .08, k - .08):
            H.bambu_((x, 0, z), (x, yt, z), .055)
    H.box("Bambu2", -k, k, f - .10, f - .04, -k, k); n = 16; [H.rod("Bamboo", (-k, f - .02, -k + w * (i + .5) / n), (k, f - .02, -k + w * (i + .5) / n), w / n * .48, 6) for i in range(n)]; H.floor(-k, k, -k, k, f + .04); H.block(-k, k, -k, k, f)
    for z in (-k + .08,):
        for y in (f + .30, f + .55):
            H.bambu_((-k, y, z), (k, y, z), .028)
    for x in (-k + .08, k - .08):
        for y in (f + .30, f + .55):
            H.bambu_((x, y, -k), (x, y, k), .028)
    H.P(-.48, .48, f + .30, f + .34, -.32, .32, mat="Jati", bevel=.006); [H.box("Jati", x - .03, x + .03, f, f + .30, z - .03, z + .03) for x in (-.40, .40) for z in (-.25, .25)]
    for x, z in ((-.35, .62), (.35, .62), (-.35, -.62), (.35, -.62)):
        H.P(x - .21, x + .21, f + .03, f + .09, z - .20, z + .20, mat="Batik", bevel=.02); H.info["seats"].append([x, f + .1, z, np.pi if z > 0 else 0.])
    [H.bambu_((-k - .1, yt - .02, z), (k + .1, yt - .02, z), .04) for z in (-k + .08, k - .08)]; [H.bambu_((x, yt + .05, -k - .1), (x, yt + .05, k + .1), .04) for x in (-k + .08, k - .08)]
    a = np.linspace(0, 2 * np.pi, 33); sq = lambda r, y: np.stack([r * np.sin(a) / np.maximum(abs(np.sin(a)), abs(np.cos(a))) ** .75, 0 * a + y, r * np.cos(a) / np.maximum(abs(np.sin(a)), abs(np.cos(a))) ** .75], 1); alang(H, sq(.05, yt + 1.35), sq(k + .42, yt - .18), 5, True, .08, seed); H.lathe("Alang", (0, yt + 1.26, 0), [(0, .17), (.12, .12), (.30, .05), (.34, 0)], 12)


@part
def lampu_batu(H, h=1.05):
    """A stone garden lantern."""
    H.solid("BatuKali", rect(-.20, -.20, .20, .20), (0, 0, 0), R, B, .10); H.lathe("BatuKali", (0, .10, 0), [(0, .13), (.06, .09), (h * .45, .08), (h * .50, .17), (h * .55, .17), (h * .551, 0)], 14); [H.box("BatuKali", x - .025, x + .025, h * .64, h * .85, z - .025, z + .025) for x in (-.11, .11) for z in (-.11, .11)]; H.box("Lampion", -.09, .09, h * .65, h * .84, -.09, .09); H.lathe("BatuKali", (0, h * .85, 0), [(0, .24), (.03, .24), (.14, .08), (.19, .05), (.24, 0)], 4 * 4); H.block(-.18, .18, -.18, .18, h)


@part
def papan_ukir(H, key, words, w=1.6, h=.5, sub=None, hang=.30, both=False):
    """A carved wooden sign hanging from two chains; the chains start at the origin's height."""
    H.papan_dalam(key, words, w, h, sub, -hang - h); [H.rod("Dark", (x, 0, 0), (x, -hang, 0), .008, 5) for x in (-w * .38, w * .38)]


@part
def papan_dalam(H, key, words, w, h, sub=None, y=0.):
    H.solid("KayuTua", rect(-w / 2, y, w / 2, y + h).buffer(.05), (0, 0, -.04), R, UP, .06, back=True, tex=.9)
    def draw():
        im = Image.new("RGB", (900, int(900 * h / w)), (150, 96, 58)); a = np.asarray(wood((150, 96, 58), seed=9).resize(im.size), np.uint8); im = Image.fromarray(a); q = ImageDraw.Draw(im); q.rectangle((14, 14, im.width - 14, im.height - 14), outline=(226, 184, 110), width=8); s = int(im.height * (.42 if sub else .5))
        while q.textlength(words, pt(s, BLACK)) > 780:
            s -= 3
        q.text((450, im.height * (.38 if sub else .5)), words, (250, 228, 176), pt(s, BLACK), "mm")
        if sub:
            s = int(im.height * .2)
            while q.textlength(sub, pt(s)) > 780:
                s -= 2
            q.text((450, im.height * .75), sub, (250, 228, 176), pt(s), "mm")
        return im
    H.pic(key, draw, (-w / 2, y, .023), R, w, h)


@part
def piring_isi(H, k):
    """A plate with a dish of the Padang kitchen."""
    H.lathe("White", (0, 0, 0), [(0, .05), (.012, .10), (.020, .115), (.020, .108), (.010, .06), (.010, 0)], 14); H.lump(("Chicken", "Chilli", "Leaf2", "Brown", "Mustard", "Coal", "Bread")[k % 7], (0, .028, 0), .16, .065, k, 0, .5, k, .2)


@part
def etalase_padang(H, w, h=1.75, d=.62, levels=5):
    """The stepped shelves of plates in the window of a Padang house, seen from +z; the glass stands in front."""
    for i in range(levels):
        y = .35 + i * (h - .35) / levels; z0 = -d + .02 + 0 * i; z1 = -i * d * .12; H.box("Steel", -w / 2, w / 2, y - .02, y, z0, z1); n = max(3, int(w / .27))
        for j in range(n):
            with H.at(-w / 2 + w * (j + .5) / n, y, z1 - .13, solid=False):
                H.piring_isi(i * 3 + j)
                if i == 0 and j % 2:
                    with H.at(0, .05, 0):
                        H.piring_isi(j + 2)
    [H.box("Steel", x - .012, x + .012, 0, h, -d + .02, -d + .045) for x in np.linspace(-w / 2, w / 2, 4)]


def gedek(H, o, a, w, h, holes=(), frame="KayuTua", mat="Gedek", t=.08, step=1.0):
    """A wall of woven bamboo between timbers."""
    H.tembok(mat, o, a, w, h, holes, t, mat, .9); n = max(1, round(w / step))
    for i in range(n + 1):
        x = w * i / n
        if not any(q[0] - .02 < x < q[2] + .02 for q in holes):
            H.bar(frame, o, a, x - .04, x + .04, 0, h, -t - .02, .025)
    [H.bar(frame, o, a, 0, w, y, y + .08, -t - .02, .025) for y in ((0, h - .08) if any(q[1] < .5 for q in holes) else (0, h * .33, h - .08)) if not (y == 0 and any(q[1] < .3 for q in holes))]
    for q in holes:
        for v in ((q[0] - .05, q[0], q[1], q[3]), (q[2], q[2] + .05, q[1], q[3]), (q[0] - .05, q[2] + .05, q[3], q[3] + .06), *(((q[0] - .05, q[2] + .05, q[1] - .06, q[1]),) if q[1] > .2 else ())):
            H.bar(frame, o, a, *v, -t - .02, .035)


def daun_jendela(H, o, a, x0, y0, x1, y1, mat="KayuTua"):
    """Shutters standing open at both sides of a window."""
    w = (x1 - x0) / 2; o, a = np.array(o, float), np.array(a, float); n = np.cross(a, HIGH)
    for e, s in ((x0, -1), (x1, 1)):
        d = a * s * .55 + n * .83; p = o + a * e + n * .04
        for u, v, y, z in ((0, w, y0, y0 + .05), (0, w, y1 - .05, y1), (0, .05, y0, y1), (w - .05, w, y0, y1)):
            c0, c1 = p + d * u + HIGH * (y + z) / 2, p + d * v + HIGH * (y + z) / 2; H.balok(mat, c0, c1, .03, z - y, np.cross(d, HIGH))
        [H.balok(mat, p + d * .05 + HIGH * y, p + d * (w - .05) + HIGH * y, .02, .05, np.cross(d, HIGH)) for y in np.arange(y0 + .1, y1 - .06, .085)]


# --- a Padang house --------------------------------------------------------------------------------------------------------------------------------------
@shop("rumah-makan-padang")
def padang_(H):
    W, D, f, h = 10.0, 5.6, .18, 3.05; X, Z = W / 2, D / 2; H.lantai(-X - 1.3, X + 1.0, -Z - 2.2, Z + 3.0, f, "Slab")
    fr = ((.45, .55, 3.35, 2.45), (4.05, 0, 5.95, 2.35), (6.6, .75, 9.5, 2.35)); L_ = ((2.2, .55, 5.0, 2.45),); bk = ((3.9, .95, 6.2, 1.95), (7.6, 0, 8.5, 2.05)); H.tembok("Tembok", (-X, f, Z), R, W, h - f, fr, .14, "Inner"); H.tembok("Tembok", (X, f, -Z), L, W, h - f, bk, .14, "Inner"); H.tembok("Tembok", (-X, f, -Z + .14), F, D - .28, h - f, L_, .14, "Inner"); H.tembok("Tembok", (X, f, Z - .14), B, D - .28, h - f, ((1.6, .9, 3.6, 2.2),), .14, "Inner")
    o, l = (-X, f, Z), (-X, f, -Z + .14); H.jendela(o, R, *fr[0], 2, "KayuMerah", .04); H.jendela(l, F, *L_[0], 2, "KayuMerah", .04); H.jendela(o, R, *fr[2], 4, "KayuMerah", .05, .22); H.jendela((X, f, Z - .14), B, 1.6, .9, 3.6, 2.2, 3, "KayuMerah", .05, .22); pintu_ganda(H, -.95, .95, Z - .07, f, 2.24, "KayuMerah")
    for w_, a, x0, x1 in ((o, R, .0, W), (l, F, 0, D - .28)):                       # panelling under the windows
        for p, q in (((.0, 4.0), (6.0, W)) if w_ is o else ((.0, D - .28),)):
            H.bar("KayuMerah", w_, a, p, q, .0, .50, 0, .05); [H.bar("KayuTua", w_, a, x - .03, x + .03, .05, .45, .05, .065) for x in np.arange(p + .25, q - .1, .5)]; H.bar("KayuTua", w_, a, p, q, .50, .56, 0, .075)
    H.bar("Ukir", o, R, 0, W, h - f - .30, h - f, 0, .05); H.bar("Ukir", l, F, 0, D - .28, h - f - .30, h - f, 0, .05)
    for x in (-X + .02, -1.25, 1.25, X - .02):
        H.box("KayuMerah", x - .09, x + .09, f, h, Z, Z + .09)
    H.sheet("PutihM", rect(-X + .14, -Z + .14, X - .14, Z - .14), (0, h - .01, 0), R, F, 2., .8)
    bagonjong(H, W + 1.0, D / 2 + .75, h - .10, 5.05, 1.35, .7); H_ = 0
    with H.at(0, .42, 0, solid=False):                                                # the higher roof in the middle
        bagonjong(H, W * .56, 1.55, 4.15, 5.05, 1.35, .55, gx=.35)
    # the porch
    for x in (-1.35, 1.35):
        with H.at(x, f, Z + 1.75):
            H.tiang_ukir(2.62, .17)
    H.box("Ukir", -1.5, 1.5, 2.72, 3.0, Z + 1.70, Z + 1.80); [H.box("KayuMerah", x - .05, x + .05, 2.72, 3.0, Z, Z + 1.75) for x in (-1.35, 1.35)]
    with H.at(0, 0, Z + .65, -90, solid=False):
        bagonjong(H, 3.3, 1.75, 2.95, 4.25, .95, .5, ends=(0, 1), gx=.42)
    with H.at(0, 3.12, Z + 2.24, solid=False):
        H.papan_dalam("rumah makan padang", "RUMAH MAKAN", 1.75, .62, "MASAKAN PADANG")
    # food in the window, tables, pots, a wash basin
    with H.at(-X + 1.9, f, Z - .16):
        H.etalase_padang(2.7, 2.15, .62, 5)
    with H.at(-X + .16, f, 1.35 - .5 + .0, -90):
        H.etalase_padang(2.5, 2.15, .62, 5)
    for x, z, w in ((2.7, Z + 1.0, 90), (4.3, Z + 1.0, 90)):
        with H.at(x, f, z, w):
            H.meja_makan(1.2, .70, 4, "KayuMerah")
    for x, z, s in ((-1.7, Z + .55, 1), (1.65, Z + 2.2, 2), (X + .45, Z + .5, 3), (-1.7, Z + 2.2, 5), (-X + .3, Z + .5, 7)):
        pot_besar(H, x, z, f, 1.05, s, "Clay")
    H.box("Tembok", X + .72, X + .86, f, 1.15, -.5, Z + 2.8, 1.6, .5); H.box("Slab", X + .69, X + .89, 1.15, 1.2, -.53, Z + 2.83); H.block(X + .72, X + .86, -.5, Z + 2.8, 1.2)
    with H.at(-X - .28, f, .1, -90):
        H.box("PutihM", -.28, .28, .72, .90, -.20, .24); H.lathe("Dark", (0, .895, .04), [(0, 0), (.008, .14)], 16); H.box("Tembok2", -.10, .10, 0, .72, -.16, .06); H.bent("Chrome", bend([(0, .9, -.14), (0, 1.12, -.14), (0, 1.12, .0), (0, 1.04, .02)], .05), .012, 7, step=.05); H.block(-.28, .28, -.2, .24, .9)
    with H.at(-X, 2.05, -1.65, -90, solid=False):
        H.ac_luar()
    isi_resto(H, -X + .14, X - .14, -Z + .14, Z - .14, f, h, "Ubin", ((.0, .4, 4, 90), (2.4, 1.2, 4, 90), (4.0, 1.2, 4, 90), (2.4, -.9, 4, 90), (4.0, -.9, 4, 90)), (), ((0, .6), (3.2, .2)))
    H.box("Ash", -1.3, 1.3, f, f + .88, -Z + .14, -Z + .74); H.box("Steel", -1.33, 1.33, f + .88, f + .92, -Z + .14, -Z + .78); H.block(-1.3, 1.3, -Z + .14, -Z + .74, 1.1)
    for x, k in ((-.9, "wajan"), (0, 0), (.8, 0)):
        with H.at(x, f + .92, -Z + .45, solid=False):
            H.pot(0, 0, 0, .19, .24, "Steel", True)
    # kitchen at the back under a low roof
    H.tembok("Tembok2", (X - .6, f, -Z - 1.8), L, 5.2, 2.0, ((.7, 0, 1.6, 1.9), (2.4, .9, 4.6, 1.8)), .12, "Inner"); H.tembok("Tembok2", (X - .6, f, -Z), B, 1.8, 2.25, (), .12, "Inner"); H.tembok("Tembok2", (X - 5.8, f, -Z - 1.68), F, 1.68, 2.25, (), .12, "Inner"); H.slope([(X - .35, 2.28, -Z - 2.1), (X - 6.05, 2.28, -Z - 2.1), (X - 6.05, 3.0, -Z + .02), (X - .35, 3.0, -Z + .02)], .34, .045, "GentengJ"); H.quad("KayuTua", (X - .35, 2.95, -Z + .02), (X - 6.05, 2.95, -Z + .02), (X - 6.05, 2.23, -Z - 2.1), (X - .35, 2.23, -Z - 2.1))
    H.box("Baja", X - 8.5, X - 7.6, f + .01, f + 2.05, -Z + .04, -Z + .08)
    H.lathe("Ash", (X - 1.4, 2.6, -Z - 1.0), [(0, .13), (1.5, .13), (1.52, .20), (1.60, .20), (1.74, .03), (1.75, 0)], 16); H.box("Baja", X - 2.2, X - 1.3, f + .01, f + 1.9, -Z - 1.80, -Z - 1.76)
    for i in range(3):
        with H.at(X - 4.0 + i * .42, f, -Z - 1.0):
            H.gas(0, 0, 0)
    return (0, 0, Z + 4.0)


# --- joglos ---------------------------------------------------------------------------------------------------------------------------------------------
def pendopo(H, X, Z, f, ye, floor="KayuMerah", x1=1.7, z1=1.45, ym=1.15, yt=3.1, xr=.75, over=.95, edge="BatuKali", posts=None):
    """A raised floor, carved posts and the two-step roof. Heights ym, yt above the eave ye."""
    H.solid(edge, rect(-X, -Z, X, Z), (0, 0, 0), R, B, f - .02, tex=1.4, grid=.7); H.solid(floor, rect(-X + .02, -Z + .02, X - .02, Z - .02), (0, f - .03, 0), R, B, .03, tex=1.5, grid=.7); H.floor(-X, X, -Z, Z, f)
    p = posts or [(x, z) for x in (-X + .3, -x1, x1, X - .3) for z in (-Z + .3, -z1, z1, Z - .3)]
    slope = ym / (X + over - x1)
    for x, z in p:
        inner = abs(x) <= x1 + .01 and abs(z) <= z1 + .01; top = ye + (ym if inner else slope * over) - .12
        with H.at(x, f, z):
            H.tiang_ukir(top - f, .20 if inner else .17, "KayuTua")
    for z in (-Z + .3, Z - .3):
        H.box("Ukir2", -X + .3, X - .3, ye - .02, ye + .20, z - .05, z + .05)
    for x in (-X + .3, X - .3):
        H.box("Ukir2", x - .05, x + .05, ye - .02, ye + .20, -Z + .3, Z - .3)
    for s in (-1, 1):
        H.box("KayuTua", -x1, x1, ye + ym - .28, ye + ym - .08, s * z1 - .07, s * z1 + .07); H.box("KayuTua", s * x1 - .07, s * x1 + .07, ye + ym - .28, ye + ym - .08, -z1, z1)
    atap_joglo(H, X + over, Z + over, ye, x1 + .15, z1 + .15, ye + ym, xr, ye + yt)


@shop("restoran-joglo-saung")
def joglo_saung(H):
    X, Z, f, ye = 3.9, 3.4, .55, 2.75; gx, gz0, gz1 = 7.4, -5.6, 6.4; H.solid("BatuKali", rect(-gx - .08, -gz1 - .08, gx + .08, -gz0 + .08), (0, 0, 0), R, B, .06, grid=1.); H.solid("Rumput", rect(-gx, -gz1, gx, -gz0), (0, .05, 0), R, B, .02, tex=1.4, grid=.7); pendopo(H, X, Z, f, ye)
    with H.at(0, 0, Z):
        with H.at(0, .06, .64):
            H.tangga(2, .165, .32, 2.2, "BatuKali")
    H.pagar([(-X + .1, Z - .1), (-1.2, Z - .1)], f, .62, "kayu", "KayuMerah", .16); H.pagar([(1.2, Z - .1), (X - .1, Z - .1), (X - .1, -Z + .1)], f, .62, "kayu", "KayuMerah", .16); H.pagar([(-X + .1, Z - .1), (-X + .1, -Z + .1)], f, .62, "kayu", "KayuMerah", .16)
    H.box("KayuTua", -X + .3, X - .3, f, f + 2.0, -Z + .26, -Z + .34); H.block(-X + .3, X - .3, -Z + .2, -Z + .4, 2.5); H.box("Ukir2", -1.6, 1.6, f + .5, f + 1.8, -Z + .34, -Z + .36)
    for x, z in ((-2.6, 1.9), (2.6, 1.9), (0, .2), (-2.6, -.6), (2.6, -.6)):
        with H.at(x, f, z, 0):
            H.meja_makan(1.2, .70, 4, "KayuMerah")
    with H.at(0, f, -Z + 1.45):
        H.bar_kopi(2.4, "KayuTua")
    for x in (-X + .3, 0, X - .3):
        for z in (Z - .3,):
            with H.at(x * .97, ye + .02, z + .22, solid=False):
                H.lampion(.18)
    with H.at(0, ye + 1.5, 0, solid=False):
        H.lampion(.9, .24, .55)
    for x, z, s in ((-5.6, -1.7, 1), (5.6, .2, 2)):
        with H.at(x, .06, z, 90 if x > 0 else -90):
            H.saung(2.4, s)
    H.kolam([(2.0, 4.3), (3.3, 4.1), (4.9, 4.0), (6.2, 4.4), (6.0, 5.4), (4.6, 5.7), (3.2, 5.9), (2.1, 5.3)], 2, 7, .06)
    batu_pijak(H, [(0, 6.0), (.1, 5.3), (-.1, 4.6), (-1.5, 4.5), (-2.6, 4.2), (-3.9, 3.6), (-4.7, 2.4), (-5.2, 1.2), (4.9, 3.0), (5.3, 2.3)], .06, .38)
    # the gate with its little roof
    for x in (-1.25, 1.25):
        with H.at(x, .06, gz1 - .35):
            H.tiang_ukir(2.35, .16, "KayuTua")
    with H.at(0, 2.35, gz1 - .35, solid=False):
        limas(H, 1.75, .62, 0, 1.45, .02, .55, "GentengJ", .3); H.ridge((-1.5, .60, 0), (1.5, .60, 0), .09, "Bubungan"); H.box("KayuTua", -1.4, 1.4, -.10, .02, -.07, .07)
        with H.at(0, -.08, 0, solid=False):
            H.papan_ukir("saung joglo", "SAUNG & JOGLO", 1.7, .46, "RESTORAN KELUARGA", .10)
        for x in (-1.45, 1.45):
            with H.at(x, 0, .30, solid=False):
                H.lampion(.12, .10, .26)
    for x, z, l, w in ((-4.3, gz1 - .15, 5.7, 0), (4.3, gz1 - .15, 5.7, 0), (-gx + .12, .4, 11.6, 90), (gx - .12, .4, 11.6, 90), (0, gz0 + .12, 14.4, 0)):
        with H.at(x, .06, z, w):
            H.pagar_bambu(l, .85, round(l / .24))
    for x, z in ((-1.9, gz1 - .9), (6.5, 3.2), (-2.6, 3.9)):
        with H.at(x, .06, z):
            H.lampu_batu()
    n = 0
    for x, z in ((-3.6, 5.5), (-5.3, 5.2), (-6.4, 3.2), (6.6, 2.4), (6.5, -2.3), (-6.5, -4.2), (-3.5, -4.6), (3.2, -4.6), (6.2, -4.6), (1.4, 4.1), (-4.5, 2.5 + .6)):
        n += 1
        with H.at(x, .06, z):
            H.tanaman_rimbun(3, .35, (.9, .6, 1.1)[n % 3], n) if n % 3 else H.bush(0, 0, 0, .36, n, 34)
    for x, z, s in ((-6.6, -4.9, 2), (6.7, -5.0, 4)):
        with H.at(x, .06, z):
            H.palem(3.0, s)
    H.tembok("Tembok2", (2.6, .06, -Z - 1.7), L, 5.2, 2.1, ((.7, 0, 1.6, 1.95), (2.5, .9, 4.4, 1.7)), .12, "Inner"); H.tembok("Tembok2", (2.6, .06, -Z - .05), B, 1.65, 2.1, (), .12, "Inner"); H.tembok("Tembok2", (-2.6, .06, -Z - 1.58), F, 1.53, 2.1, (), .12, "Inner"); H.slope([(2.9, 2.12, -Z - 2.0), (-2.9, 2.12, -Z - 2.0), (-2.9, 2.62, -Z - .02), (2.9, 2.62, -Z - .02)], .34, .045, "GentengJ")
    return (0, 0, gz1 + 1.2)


@shop("kafe-joglo")
def kafe_joglo(H):
    X, Z, f, ye = 4.1, 3.6, .42, 2.80; H.solid("BatuPeta", rect(-X - 2.9, -Z - 2.3, X + 1.8, Z + 1.0), (0, 0, 0), R, B, .06, tex=2.2, grid=.8); H.floor(-X - 2.9, X + 1.8, -Z - 1.0, Z + 2.3, .06); pendopo(H, X, Z, f, ye, "Dek", 1.8, 1.5, 1.2, 3.35)
    for x, z, w, k in ((-1.0, Z, 2.4, 0), (-X, .2, 2.4, -90)):
        with H.at(x, .06, z + (.64 if k == 0 else 0), k) if k == 0 else H.at(x - .64, .06, z, k):
            H.tangga(2, .12, .32, w, "BatuKali")
    # a bar at the right front, a wall behind it and at the back
    H.box("KayuTua", -X + .3, X - .3, f, f + 2.25, -Z + .26, -Z + .34); H.block(-X + .3, X - .3, -Z + .2, -Z + .4, 2.6); [H.box("Ukir2", x - .7, x + .7, f + .6, f + 1.95, -Z + .34, -Z + .36) for x in (-2.7, -.9)]
    with H.at(2.35, f, 1.75):
        H.bar_kopi(2.6, "KayuTua", "Top")
    with H.at(2.4, f, -Z + .42):
        H.rak_dapur(2.6)
    with H.at(X - .95, f, .3, -90):
        H.mesin_sangrai()
    for x, z, k in ((-2.7, 2.2, .3), (-2.8, -.6, 1.2), (.2, .2, .7), (-.2, -2.2, .2)):
        with H.at(x, f, z):
            H.set_rotan(3, k)
    for x, z, k in ((-X - 1.6, 1.9, .5), (-X - 1.6, -.9, 1.5), (-2.6, Z + 1.25, .2), (2.7, Z + 1.25, 1.0)):
        with H.at(x, .06, z):
            H.set_rotan(3, k)
    # a batik awning at the left
    for z in (-2.2, 3.2):
        H.box("KayuTua", -X - 2.75, -X - 2.65, .06, 2.45, z - .05, z + .05); H.block(-X - 2.75, -X - 2.65, z - .05, z + .05, 2.4)
    H.box("KayuTua", -X - 2.75, -X - 2.65, 2.42, 2.52, -2.3, 3.3); H.terpal([[(-X - 2.75 + 2.6 * u, 2.55 + .38 * u - .14 * np.sin(np.pi * u), z) for u in np.linspace(0, 1, 7)][::-1] for z in np.linspace(-2.25, 3.25, 8)], "Batik", 1.4, .02, 3); H.terpal([[(-X - 2.77, 2.55 - .30 * v, z) for z in np.linspace(-2.25, 3.25, 12)] for v in (0, .5, 1)], "Batik", 1.4, .02, 4)
    for x, z in ((-X + .3, Z - .3), (0, Z - .3), (X - .3, Z - .3), (-X + .3, 0), (X - .3, 0)):
        with H.at(x * 1.04, ye + .02, z + (.24 if z > 1 else 0), solid=False):
            H.lampion(.20, .11, .28)
    for x, z in ((-1.2, .8), (1.0, -.8)):
        with H.at(x, ye + .9, z, solid=False):
            H.lampion(.7, .20, .46)
    with H.at(.55, ye - .30, Z - .14, solid=False):
        H.papan_ukir("kafe joglo", "KAFE JOGLO", 1.7, .42, None, .08)
    with H.at(-X - .02, 0, 0):
        pass
    # jars on a small shelf at the right
    with H.at(X + 1.15, .06, 1.6, -30):
        [H.box("KayuTua", x - .04, x + .04, 0, 1.75, -.04, .04) for x in (-.55, .55)]; H.box("KayuTua", -.55, .55, 1.0, 1.05, -.16, .16); limas(H, .85, .36, 1.75, .6, .02, 2.05, "GentengJ", .2, hips=False); H.block(-.6, .6, -.2, .2, 1.8)
        for i, x in enumerate((-.36, 0, .36)):
            H.lathe("Clay", (x, 1.05, 0), [(0, .06), (.08, .12), (.17, .11), (.23, .06), (.27, .075), (.27, .06), (.20, 0)], 16)
        for x in (-.75, -.3):
            H.lathe("Clay", (x, 0, .42), [(0, .10), (.15, .20), (.34, .19), (.46, .11), (.52, .13), (.52, .11), (.40, 0)], 18)
    for x, z, s in ((-X + .35, Z + .55, 1), (.75, Z + .45, 2), (X + .5, Z + .4, 3), (-X - .55, Z - .2, 4), (X + .5, -1.4, 5), (-X - 2.4, 3.5 - .1, 6)):
        pot_besar(H, x, z, .06, 1.15, s, "Clay")
    H.tembok("BatuKali", (X - .6, .06, -Z - 1.0 + .02), L, 0.01, .1) if 0 else None
    return (0, 0, Z + 3.4)


# --- a rumah gadang ---------------------------------------------------------------------------------------------------------------------------------------
@shop("kafe-rumah-gadang")
def gadang(H):
    W, D, f, h = 8.6, 4.0, .85, 3.35; X, Z = W / 2, D / 2; cz = -1.6; zf = cz + Z; G = (-6.2, 6.0, -4.6, 5.0); H.solid("KayuTua", rect(G[0] - .1, -G[3] - .1, G[1] + .1, -G[2] + .1), (0, 0, 0), R, B, .06, grid=1.); H.solid("Rumput", rect(G[0], -G[3], G[1], -G[2]), (0, .05, 0), R, B, .02, tex=1.4, grid=.7)
    # floor on stilts, deck in front
    dx0, dx1, dz = -X - .9, 3.2, 3.2
    H.box("KayuTua", -X, X, f - .16, f, cz - Z, zf, 1.4, .7); H.floor(-X, X, cz - Z, zf, f); H.box("KayuTua", dx0, dx1, f - .16, f - .03, zf, dz, 1.4, .7); dek(H, dx0, dx1, zf, dz, f, f)
    for x in np.linspace(-X + .2, X - .2, 5):
        for z in (cz - Z + .2, zf - .2):
            H.box("KayuTua", x - .08, x + .08, .16, f - .1, z - .08, z + .08); H.box("BatuKali", x - .15, x + .15, .05, .18, z - .15, z + .15)
    for x in np.linspace(dx0 + .15, dx1 - .15, 4):
        H.box("KayuTua", x - .07, x + .07, .16, f - .1, dz - .3, dz - .16); H.box("BatuKali", x - .14, x + .14, .05, .18, dz - .37, dz - .09)
    H.block(-X, X, cz - Z, zf, f - .05); H.block(dx0, dx1, zf, dz, f - .05)
    hh = h - f; gedek(H, (-X, f, zf), R, W, hh, ((.6, .8, 1.7, 1.95), (2.4, 0, 4.4, 2.15), (4.9, 1.0, 7.0, 2.1), (7.3, .8, 8.3, 1.95)), step=.96); gedek(H, (X, f, cz - Z), L, W, hh, ((.8, 0, 1.7, 2.05), (2.5, .8, 3.7, 1.9), (5.4, .8, 6.6, 1.9)), step=1.2); gedek(H, (-X, f, cz - Z + .08), F, D - .16, hh, ((1.3, .8, 2.6, 1.95),)); gedek(H, (X, f, zf - .08), B, D - .16, hh, ((1.3, .8, 2.6, 1.95),)); H.box("KayuTua", X - 1.7, X - .8, f, f + 2.05, cz - Z + .02, cz - Z + .06)
    daun_jendela(H, (-X, f, zf), R, .6, .8, 1.7, 1.95); daun_jendela(H, (X, f, zf - .08), B, 1.3, .8, 2.6, 1.95); daun_jendela(H, (-X, f, cz - Z + .08), F, 1.3, .8, 2.6, 1.95); daun_jendela(H, (X, f, cz - Z), L, 5.4, .8, 6.6, 1.9)
    H.bar("Ukir2", (-X, 0, zf), R, 0, W, h - .02, h + .22, -.05, .05)
    with H.at(0, 0, cz, solid=False):
        bagonjong(H, W + .9, Z + .65, h + .02, 5.15, 1.5, .75, "Ijuk", gable="Ukir2")
        with H.at(0, .40, 0, solid=False):
            bagonjong(H, W * .52, 1.35, 4.35, 5.20, 1.35, .55, "Ijuk", gable="Ukir2", gx=.35)
    # the porch roof over the deck
    px = -1.3; pz = dz - .75
    for x in (px - 1.75, px + 1.75):
        for z in (dz - .30,):
            with H.at(x, f, z):
                H.tiang_ukir(2.5, .15, "KayuTua")
    H.box("Ukir2", px - 1.9, px + 1.9, h - .02, h + .22, dz - .35, dz - .25); [H.box("KayuTua", x - .05, x + .05, h - .02, h + .16, zf, dz - .3) for x in (px - 1.75, px + 1.75)]
    with H.at(px, 0, (zf + dz) / 2 + .15, -90, solid=False):
        bagonjong(H, dz - zf + 1.0, 2.25, h + .12, 4.55, 1.1, .55, "Ijuk", ends=(0, 1), gable="Ukir2", gx=.45)
    with H.at(px, h + .02, dz - .12, solid=False):
        H.papan_ukir("kafe gadang", "KAFE RUMAH GADANG", 2.1, .40, None, .04)
    for x in np.linspace(px - 1.4, px + 1.4, 4):
        with H.at(x, h, dz - .9, solid=False):
            H.lampion(.25 if abs(x - px) > 1 else .62, .12, .30)
    for x in (2.0, 2.7):
        with H.at(x, h, zf + .35, solid=False):
            H.lampion(.30, .11, .28)
    # stairs with rails, railings round the deck
    sx = px
    with H.at(sx, .06, dz + 1.28):
        H.tangga(4, .198, .32, 2.2, "Dek")
    for x in (sx - 1.15, sx + 1.15):
        H.balok("KayuTua", (x, .95, dz + 1.3), (x, f + .85, dz), .07, .06); [H.box("KayuTua", x - .045, x + .045, .06 if z > dz + .5 else .4, y, z - .045, z + .045) for z, y in ((dz + 1.25, 1.0), (dz + .62, 1.36))]; H.balok("KayuTua", (x, .35, dz + 1.3), (x, f, dz), .05, .22)
    H.pagar([(sx - 1.15, dz - .06), (dx0 + .06, dz - .06), (dx0 + .06, zf + .1)], f, .85, "kayu", "KayuTua", .17); H.pagar([(sx + 1.15, dz - .06), (dx1 - .06, dz - .06), (dx1 - .06, zf + .1)], f, .85, "kayu", "KayuTua", .17)
    with H.at(1.9, f, zf + .75):
        H.bar_kopi(2.2, "Bambu2", "KayuTua")
    for x, z, k in ((-4.0, 1.55, .5), (-1.9, 1.75, 1.2), (1.9, 2.35 + .05, .0)):
        with H.at(x, f, z):
            H.set_rotan(3 if x < 0 else 2, k)
    for x in (-3.0, -1.0, 2.9):
        with H.at(x, f, cz - .3):
            H.set_rotan(2, .3)
    for x in (dx0 + .06,):
        H.box("KayuTua", x - .04, x + .04, f, f + 2.2, dz - .10, dz - .02); H.bohlam_deret((x, f + 2.15, dz - .06), (px - 1.9, h, dz - .3), 5); H.bohlam_deret((x, f + 2.15, dz - .06), (-X, h - .1, zf + .1), 7)
    n = 0
    for x, z in ((-5.7, 4.2), (-5.6, 1.2), (-3.6, 4.4), (.6, 4.3), (2.2, 4.0), (3.8, 3.3), (4.9, 4.3), (5.3, 1.4), (4.2, 1.2), (5.4, -3.8), (-5.6, -3.8), (0, -4.2)):
        n += 1
        with H.at(x, .06, z):
            H.tanaman_rimbun(3, .32, (.8, .55, .95)[n % 3], n) if n % 4 else H.bush(0, 0, 0, .32, n, 34)
    for x, z, s in ((-5.6, -1.6, 2), (5.3, -1.0, 5)):
        with H.at(x, .06, z):
            H.palem(2.8, s)
    for x, z, s in ((3.4, 4.3, 1), (-.0 + .25, 3.85, 3)):
        pot_besar(H, x, z, .06, 1.15, s, "Clay")
    return (px, 0, dz + 3.4)


# --- bamboo and thatch -------------------------------------------------------------------------------------------------------------------------------------
@shop("kafe-bambu")
def kafe_bambu(H):
    X, Z, f = 3.9, 2.9, .45; G = (-5.8, 5.6, -4.2, 5.2); H.solid("BatuKali", rect(G[0] - .1, -G[3] - .1, G[1] + .1, -G[2] + .1), (0, 0, 0), R, B, .06, grid=1.); H.solid("Rumput", rect(G[0], -G[3], G[1], -G[2]), (0, .05, 0), R, B, .02, tex=1.4, grid=.7); H.solid("BatuPeta", Polygon([(-5.6, -5.0), (.6, -5.0), (1.2, -3.0), (-3.9, -2.7), (-5.6, -.6)]).buffer(-.2).buffer(.2), (0, .065, 0), R, B, .02, tex=2., grid=.7)
    H.solid("BatuKali", rect(-X, -Z, X, Z), (0, 0, 0), R, B, f - .04, tex=1.3, grid=.7); dek(H, -X - .05, X + .05, -Z - .05, Z + .05, f, f); H.solid("BatuKali", rect(-1.9, -Z - 1.3, 1.9, -Z), (0, 0, 0), R, B, f - .04, tex=1.3, grid=.7); dek(H, -1.95, 1.95, Z + .05, Z + 1.35, f, f)
    ye, yr = 2.45, 5.0; ox, oz = .75, .85; sag = lambda v, d: np.array([0, d * v ** 2, 0]); u = np.linspace(-1, 1, 17)
    ridge = lambda s=1: [np.array([t * (X + ox + .25) * s, yr + .42 * t * t, 0]) for t in u]
    for s in (1, -1):                                                          # the long roof
        top = ridge(s); low = [np.array([t * (X + ox) * s, ye + .10 * t * t, s * (Z + oz)]) for t in u]; alang(H, top, low, 6, seed=3 + s)
    for x in (np.linspace(-X - ox + .1, X + ox - .1, 9)):
        H.lathe("Alang", (x, yr + .42 * (x / (X + ox)) ** 2 - .10, 0), [(0, 0), (.0, .24), (.14, .20), (.26, .05), (.27, 0)], 10)
    H.bent("Bambu2", np.array(ridge()) + [0, .16, 0], .07, 8, step=.5)
    fz = Z + 1.35 + .75; v = np.linspace(0, 1, 9); w = 2.75                                 # the gable towards the street
    for s in (1, -1):
        top = [np.array([0, yr - .15 + .30 * t * t, .3 + (fz + .2 - .3) * t]) for t in v]; low = [np.array([s * w, ye - .0, Z * .35 + (fz - Z * .35) * t]) for t in v]; alang(H, top[::-1] if s > 0 else top, low[::-1] if s > 0 else low, 6, seed=8 + s)
    H.bent("Bambu2", np.array([[0, yr + .02 + .30 * t * t, .3 + (fz - .1) * t] for t in v]), .07, 8, step=.5)
    # bamboo frame: posts, plates, arches at the ends and at the front
    for x in (-X + .15, X - .15):
        for z in (-Z + .15, 0, Z - .15):
            H.bambu_((x, .1, z), (x, ye + .30 + (1.6 if z == 0 else 0), z), .075); H.block(x - .08, x + .08, z - .08, z + .08, 2.5)
        H.bambu_((x, ye + .28, -Z - .2), (x, ye + .28, Z + .2), .06)
        for s in (-1, 1):
            t = np.linspace(0, 1, 13); H.bent("Bamboo", np.stack([0 * t + x + np.sign(x) * .10, f + 1.0 + (yr - .9 - f - .6) * np.sin(t * np.pi / 2), s * (Z - .15) * (1 - t ** 1.7)], 1), .045, 8, step=.25); H.bambu_((x, ye + .28, s * Z * .92), (x, yr - .10, 0), .055)
    for z in (-Z + .15, Z - .15):
        H.bambu_((-X - .3, ye + .34, z), (X + .3, ye + .34, z), .06)
    for x in (-1.8, 1.8):
        H.bambu_((x, .1, Z + 1.2), (x, ye + .75, Z + 1.2), .075); H.block(x - .08, x + .08, Z + 1.12, Z + 1.28, 2.5); H.bambu_((x, ye + .70, Z - .2), (x, ye + .70, fz - .2), .055)
        t = np.linspace(0, 1, 13); H.bent("Bamboo", np.stack([x * (1 - t ** 1.7), f + 1.1 + (yr - .9 - f - .7) * np.sin(t * np.pi / 2), 0 * t + Z + 1.30], 1), .045, 8, step=.25); H.bambu_((x * 1.42, ye + .05, fz - .30), (0, yr + .06, fz - .30), .055)
    H.bambu_((-1.95, ye + .72, Z + 1.2), (1.95, ye + .72, Z + 1.2), .06); H.bambu_((0, ye + .75, Z + 1.2), (0, yr, Z + 1.2), .05)
    # woven gables and back wall
    for s in (-1, 1):
        x = s * (X - .22); q = Polygon([(-Z * .62, ye + 1.05), (Z * .62, ye + 1.05), (0, yr - .20)]); H.solid("Gedek", q, (x, 0, 0), F if s < 0 else B, UP, .03, back=True, tex=.9, grid=.5)
    gedek(H, (X - .15, f, -Z + .10), L, 2 * X - .3, 2.25, ((.9, 0, 1.8, 2.0), (4.2, .9, 5.8, 1.9)), "Bambu2", step=1.2); H.box("Bambu2", X - 1.95, X - 1.05, f, f + 2.0, -Z + .12, -Z + .15)
    # low rails
    for p, q in (((-X + .1, Z - .05), (-1.95, Z - .05)), ((1.95, Z - .05), (X - .1, Z - .05)), ((-X + .1, -Z + .2), (-X + .1, Z - .05)), ((X - .1, -Z + .2), (X - .1, Z - .05)), ((-1.88, Z), (-1.88, Z + 1.25)), ((1.88, Z), (1.88, Z + 1.25))):
        c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); l = float(np.hypot(q[0] - p[0], q[1] - p[1]))
        with H.at(c[0], f, c[1], 0 if p[1] == q[1] else 90, solid=True):
            H.pagar_bambu(l - .1, .72, max(4, round(l / .2)))
    with H.at(0, .06, Z + 1.35 + .62):
        H.tangga(2, .13, .32, 2.2, "BatuKali")
    with H.at(0, ye + .68, Z + 1.36, solid=False):
        H.papan_ukir("kopi bambu", "KOPI BAMBU", 1.7, .42, "SANGRAI SENDIRI", .10)
    with H.at(2.35, f, 1.55):
        H.bar_kopi(2.2, "Bambu2", "KayuTua")
    with H.at(X - .75, f, -.55, -90):
        H.mesin_sangrai()
    for x, z, n, k in ((-2.6, 1.3, 4, 0), (-2.6, -1.2, 4, 0), (0, -1.0, 4, 0), (0, 1.7, 2, 0)):
        with H.at(x, f, z, k):
            H.meja_makan(1.1 if n == 4 else .7, .70, n, "Bambu2")
    for x, z, k in ((-4.4, 3.3, 20), (3.5, Z + 1.4, -10)):
        with H.at(x, .08, z, k):
            H.meja_makan(1.1, .70, 4, "Bambu2")
    for x, z in ((-2.6, 1.3), (-2.6, -1.2), (0, -1.0), (1.8, 1.9), (2.9, 1.9)):
        with H.at(x, ye + .55, z, solid=False):
            H.lampion(.45, .16, .38)
    for x in (-1.1, 1.1):
        with H.at(x, ye + .68, Z + 1.2, solid=False):
            H.lampion(.18, .13, .32)
    with H.at(2.0, .06, 4.55):
        H.gentong(.46)
    n = 0
    for x, z in ((-5.2, 1.4), (-5.2, -1.5), (-3.2, 4.8), (1.2, 4.7), (2.9, 4.8), (4.9, 4.6), (5.0, 2.3), (4.8, .2), (4.9, -2.4), (-5.1, -3.5), (1.5, -3.7), (-2.0, -3.7)):
        n += 1
        with H.at(x, .06, z):
            H.tanaman_rimbun(3, .32, (.8, .55, 1.0)[n % 3], n) if n % 4 else H.bush(0, 0, 0, .32, n, 34)
    for x, z, s in ((5.0, 1.2, 2), (-5.2, -2.6, 4), (4.9, -3.5, 6)):
        with H.at(x, .06, z):
            H.palem(3.2, s)
    for x, z, s in ((-2.35, Z + .5, 1), (2.35, Z + .45, 3), (-4.6, 2.2, 5)):
        pot_besar(H, x, z, .06, 1.1, s, "Clay")
    return (0, 0, G[3] + 1.2)


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        H = Lapak(); fn, kind = ALL[n]; st = fn(H); H.done(sys.argv[1], n, st, kind, **(dict(use=dict(on="Buka pintu", off="Tutup pintu")) if n == "rumah-makan-padang" else {}))
