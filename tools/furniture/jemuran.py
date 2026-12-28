"""Clotheslines and drying racks from the prop sheet, with the washing on them. python3 jemuran.py out-folder [name...]
The folding ones carry both states, `use()` shows one or the other."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "building"))
from bagian import *
from shape import fill, lathe

A = np.array
X, UP = A([1., 0, 0]), A([0, 1., 0])
PEGS = {"PegR": (.62, .05, .05), "PegB": (.04, .20, .55), "PegG": (.06, .36, .08), "PegY": (.75, .48, .04)}


# ---- cloth pictures: u across the piece, v from its lowest to its highest point
def weave(rgb, seed, n=512):
    y, x = np.mgrid[:n, :n]; a = noise(n, (60, .03), (14, .02), (1, .025), seed=seed) + .012 * np.sin(x * np.pi / 2) * np.sin(y * np.pi / 2)
    return np.clip(A(rgb, float) * (1 + a)[..., None], 0, 255)


def pic(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def towel(rgb, seed, band=(244, 244, 240)):
    n = 512; a = weave(rgb, seed); a *= (1 + noise(n, (1.2, .05), seed=seed + 1))[..., None]
    for y0, y1 in ((.05, .062), (.075, .115), (.128, .14)):
        for k in (slice(int(y0 * n), int(y1 * n)), slice(int((1 - y1) * n), int((1 - y0) * n))): a[k] = a[k] * .25 + A(band) * .75
    return pic(a)


def batik(seed=3, n=768):
    """Slanting bands of curled blades between thin lines, brown on cream."""
    y, x = np.mgrid[:n, :n] / n; u, v = (x + y) * 5 % 1, (x - y) * 11; row = np.floor((x + y) * 5); w = v + row * .5
    s = np.sin(2 * np.pi * (w + .22 * np.sin(2 * np.pi * u))); c = np.where((s > .1)[..., None], A((92, 52, 24)), A((206, 158, 92))).astype(float); c[(np.abs(s) < .16)] = (46, 26, 14)
    d = np.hypot(((w + .25) % 1 - .5) * .5, (u - .5) * .9); c[d < .075] = (232, 204, 150); c[d < .035] = (60, 32, 16); e = np.minimum(u, 1 - u); c[e < .10] = (70, 38, 18); c[(e > .035) & (e < .06)] = (226, 190, 128)
    b = np.minimum(y, 1 - y) < .035; c[b] = (62, 34, 18); return pic(c * (1 + noise(n, (30, .05), (1, .04), seed=seed))[..., None])


def flowers(base, seed, colours, n=512, many=46):
    im = pic(weave(base, seed)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for _ in range(many):
        x, y, s, c, t = r.uniform(0, n), r.uniform(0, n), r.uniform(9, 19), colours[r.integers(len(colours))], r.uniform(0, 6)
        for k in (.6, 2.9): q = t + k; d.ellipse([x + np.cos(q) * s * 1.5 - s * .45, y + np.sin(q) * s * 1.5 - s * .45, x + np.cos(q) * s * 1.5 + s * .45, y + np.sin(q) * s * 1.5 + s * .45], fill=(104, 148, 92))
        for k in range(5): q = t + k * 1.2566; a, b = x + np.cos(q) * s * .75, y + np.sin(q) * s * .75; d.ellipse([a - s * .62, b - s * .62, a + s * .62, b + s * .62], fill=c)
        d.ellipse([x - s * .38, y - s * .38, x + s * .38, y + s * .38], fill=(246, 214, 110))
    return im


def shirt(rgb, seed, mark=None, im=None):
    """Tee: collar rib and seams drawn where `tee()` has them."""
    a = np.asarray(im, float) if im is not None else weave(rgb, seed); q = pic(a); d = ImageDraw.Draw(q); n = 512; dark = tuple(int(v * .72) for v in a.mean((0, 1)))
    d.line([(0, n - 14), (n, n - 14)], fill=dark, width=2)
    if mark: mark(d, q)
    return q


def sunny(d, q):
    """Our own print: a sun over two hills."""
    d.rounded_rectangle([186, 176, 326, 300], 8, fill=(250, 226, 170)); d.ellipse([226, 188, 286, 248], fill=(228, 92, 44)); d.polygon([(186, 292), (236, 226), (278, 292)], fill=(44, 112, 120)); d.polygon([(238, 292), (290, 238), (326, 280), (326, 292)], fill=(30, 78, 96)); d.rectangle([186, 284, 326, 300], fill=(30, 78, 96)); t = ImageFont.truetype(FONT_, 34); d.text((256, 322), "SANTAI", (44, 60, 72), t, anchor="mm")


FONT_ = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"


def denim():
    a = weave((58, 86, 128), 9); y, x = np.mgrid[:512, :512]; a *= (1 + .07 * np.sin((x + y) * 1.3) + .16 * np.exp(-(((np.abs(x - 256) - 118) / 60) ** 2 + ((y - 280) / 120) ** 2)))[..., None]; q = pic(a); d = ImageDraw.Draw(q); g = (196, 146, 78)
    d.line([(0, 62), (512, 62)], fill=g, width=2); d.line([(256, 62), (256, 300)], fill=(34, 52, 82), width=3); d.arc([232, 180, 284, 300], 0, 90, fill=g, width=2); d.line([(284, 62), (284, 240)], fill=g, width=2); d.ellipse([249, 26, 267, 44], fill=(190, 160, 96))
    for s in (-1, 1): d.arc([256 + s * 216 - 90, -30, 256 + s * 216 + 90, 150], *((90, 180) if s > 0 else (0, 90)), fill=g, width=2)
    d.line([(0, 494), (512, 494)], fill=g, width=2); return q


# ---- pieces of clothing, flat outlines in metres; the hanging line is y = 0
def tee(w=.44, l=.60, sleeve=.17, neck=.085, drop=.035):
    """Returns the back outline and the front one with its deeper neck."""
    def out(dip):
        t = np.linspace(0, np.pi, 13); n = [(neck * np.cos(k), -dip * np.sin(k)) for k in t]; h = w / 2
        return Polygon(n + [(-h, -drop), (-h - sleeve * .62, -drop - sleeve * .86), (-h - sleeve * .10, -drop - sleeve * 1.24), (-h + .012, -drop - sleeve * .92), (-h + .02, -l), (0, -l - .008), (h - .02, -l), (h - .012, -drop - sleeve * .92), (h + sleeve * .10, -drop - sleeve * 1.24), (h + sleeve * .62, -drop - sleeve * .86), (h, -drop)]).buffer(.006).buffer(-.006)
    return out(.018), out(.075)


def pants(w=.40, l=.40):
    h = w / 2; p = Polygon([(-h * .88, 0), (h * .88, 0), (h * 1.12, -l), (.018, -l - .012), (0, -l * .60), (-.018, -l - .012), (-h * 1.12, -l)]); return p, p


def flat(w, l, sag=.012, pegs=2):
    t = np.linspace(-1, 1, 25); top = [(k * w / 2, -sag * np.sin(np.pi * (k + 1) / 2 * max(pegs - 1, 1)) ** 2) for k in t]; p = Polygon(top + [(w / 2, -l), (-w / 2, -l + .01)]); return p, p


def sock(s=1.):
    p = Polygon(smooth([(-.038, 0), (.038, 0), (.040, -.06), (.040, -.13), (.062, -.165), (.090, -.200), (.082, -.238), (.040, -.236), (-.010, -.205), (-.034, -.160), (-.038, -.08)], n=4)); p = affinity.scale(p, s, s, origin=(0, 0)); return p, p


def hanky(w=.20, l=.24):
    """Held by one corner region: narrow at the peg, two points below."""
    p = Polygon([(-.016, 0), (.016, 0), (.05, -.06), (w / 2, -l * .72), (w * .22, -l * .86), (.0, -l), (-w * .26, -l * .84), (-w / 2, -l * .70), (-.05, -.06)]); return p, p


class Washing(Shop):
    def __init__(self):
        super().__init__(); self.M("Alu", (.66, .67, .69), .32, .75); self.M("Joint", (.03, .16, .52), .4, coat=.2); self.M("Black", (.05, .05, .055), .6); self.M("Steel", (.70, .70, .70), .3, .8); [self.M(k, c, .4, coat=.15) for k, c in PEGS.items()]; self.count = 0

    def cloth(self, name, im, shapes, at, ax=X, fold=.012, puff=.010, waves=3., seed=1, sway=.0, node="Building", h=.022, rough=.85, pinch=0.):
        """Two skins from flat outlines, folds deepening away from the line."""
        if name not in self.B.mats: self.M(name, image=im, rough=rough, double=True); self.quiet.append(name)
        ax = A(ax, float); ax /= np.linalg.norm(ax); nz = np.cross(ax, UP); back, front = shapes; x0, y0, x1, y1 = back.bounds; r = np.random.default_rng(seed); ph = r.uniform(0, 6.3, 4); w = x1 - x0
        def z(p, side):
            u, d = (p[:, 0] - x0) / w, -p[:, 1]; k = np.clip(d / .22, 0, 1) ** 1.2; k = k * (1 - pinch) + pinch
            q = np.sin(2 * np.pi * waves * u + ph[0] + d * 1.6) + .55 * np.sin(2 * np.pi * waves * 1.73 * u + ph[1] - d * 3.1) + .35 * np.sin(9 * d + 4 * u + ph[2]); e = shapely.distance(back.boundary, shapely.points(p)); return fold * k * q + sway * d ** 2 / .5 + side * puff * (1 - np.exp(-e / .03)) * (1 + .35 * np.sin(5 * d + ph[3])) + side * .0012
        for side, s in ((1, front), (-1, back)):
            p, t, _ = fill(affinity.scale(s, 1000, 1000, origin=(0, 0)), h * 1000, rings=(5,)); p = p / 1000; e = 1e-3; Z = z(p, side); gx, gy = ((z(p + A(q) * e, side) - z(p - A(q) * e, side)) / (2 * e) for q in ((1, 0), (0, 1))); gx, gy = np.clip(gx, -1.2, 1.2), np.clip(gy, -1.2, 1.2)
            P = A(at) + ax * p[:, :1] + UP * p[:, 1:] + nz * Z[:, None]; N = unit((nz - ax * gx[:, None] - UP * gy[:, None])) * side; self.put(name, turn_in(P, t, N, np.stack([(p[:, 0] - x0) / w, (p[:, 1] - y0) / (y1 - y0)], 1)), node=node)

    def over(self, name, im, at, w, l1, l2, ax=X, r=.012, seed=1, node="Building", fold=.010):
        """A towel laid over a bar, l1 in front and l2 behind."""
        if name not in self.B.mats: self.M(name, image=im, rough=.95, double=True); self.quiet.append(name)
        ax = A(ax, float); nz = np.cross(ax, UP); g = np.random.default_rng(seed); ph = g.uniform(0, 6, 3); u = np.linspace(0, 1, 27); arc = np.pi * r; S = np.r_[np.linspace(-l1, 0, 15), np.linspace(0, arc, 7)[1:], np.linspace(arc, arc + l2, 13)[1:]]; P = []
        for s in S:
            if s <= 0: y, z, d, o = s, r, -s, 1
            elif s < arc: y, z, d, o = r * np.sin(s / r), r * np.cos(s / r), 0, 0
            else: y, z, d, o = arc - s, -r, s - arc, -1
            k = min(d / .25, 1); q = np.sin(2 * np.pi * 2.6 * u + ph[0] + d * 2) + .5 * np.sin(2 * np.pi * 4.3 * u + ph[1]); P.append(A(at) + ax * ((u - .5) * w * (1 - .05 * k))[:, None] + UP * y + nz * (z + o * .004 + fold * k * q + o * fold * k)[:, None])
        P = A(P); m, n = P.shape[:2]; du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = unit(np.cross(du, dv).reshape(-1, 3)); i, j = (q.ravel() for q in np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing="ij")); c = i * n + j; v = (S - S[0]) / (S[-1] - S[0])
        t = np.vstack([np.stack([c, c + 1, c + n + 1], 1), np.stack([c, c + n + 1, c + n], 1)]); self.put(name, turn_in(P.reshape(-1, 3), t, N, np.stack([np.tile(u, m), np.repeat(v, n)], 1)), node=node)

    def peg(self, at, ax=X, mat=None, node="Building", up=1):
        """A plastic peg over the line at `at`, jaws down (up=1) or hanging from above (up=-1)."""
        mat = mat or list(PEGS)[self.count % 4]; self.count += 1; ax = A(ax, float); nz = np.cross(ax, UP); at = A(at, float)
        for s in (-1, 1):
            q = lambda z, y: tuple((z, y)); sh = Polygon([q(s * .0025, -.032), q(s * .009, -.028), q(s * .0105, .004), q(s * .017, .044), q(s * .012, .046), q(s * .003, .006)]); self.solid(mat, shapely.geometry.polygon.orient(sh), at - ax * .0055, nz, UP * up, .011, node=node, back=True) if up > 0 else self.solid(mat, shapely.geometry.polygon.orient(affinity.scale(sh, 1, -1, origin=(0, 0))), at - ax * .0055, nz, UP, .011, node=node, back=True)
        self.turned("Steel", at + UP * .008 * up - ax * .0075, ax, [(0, .0), (0, .0052), (.015, .0052), (.015, 0)], 8, node)

    def hanger(self, at, ax, mat, w=.40, node="Building", bar=0.):
        """Hook over the bar at `at`; returns where the collar of a shirt goes."""
        ax = A(ax, float); g = A(at, float) - UP * .012; neck = g - UP * .085
        self.bent(mat, [neck, neck + UP * .03, *[g + ax * .021 * np.cos(k) + UP * (.021 * np.sin(k) + .010) for k in np.linspace(-.42, 1.05, 10) * np.pi]], .0034, 6, node, step=.012)
        h = w / 2; self.bent(mat, [neck, neck + ax * h * .5 - UP * .038, neck + ax * h - UP * .088, neck + ax * (h - .012) - UP * .108, neck - UP * .112, neck - ax * (h - .012) - UP * .108, neck - ax * h - UP * .088, neck - ax * h * .5 - UP * .038, neck], .0052, 7, node, step=.02); return neck - UP * .012


def lipat(out):
    """Aluminium folding rack on castors."""
    H = Washing(); H.pivot("Buka", (0, 0, 0), shown="shut"); H.pivot("Lipat", (0, 0, 0), shown="open"); L, T = .62, 1.12
    def castor(x, z, n): H.turned("Alu", (x, .035, z), UP, [(0, .006), (.05, .006)], 8, n); [H.turned("Black", (x + s * .008, .026, z), X * s, [(0, 0), (0, .026), (.010, .026), (.013, .020), (.013, 0)], 20, n) for s in (-1, 1)]; H.soft("Joint", (x, .044, z), (.026, .026, .030), .006, node=n)
    def frame(n, s, hi):
        for x in (-L, L):
            i = -np.sign(x); H.rod("Alu", (x, .075, -s), (x, hi, s), .0125, 12, n); H.rod("Alu", (x + i * .030, .075, s), (x + i * .030, hi, -s), .0125, 12, n); m = (hi + .075) / 2; H.turned("Joint", (x - i * .018, m, 0), X * i, [(0, 0), (0, .014), (.066, .014), (.066, 0)], 16, n)
            for zz, xx in ((s, x), (-s, x + i * .030)): H.soft("Joint", (xx, hi + .006, zz), (.034, .046, .034), .008, node=n); castor(xx, -zz, n); H.soft("Joint", (xx, .085, -zz), (.031, .034, .031), .007, node=n)
        zq = lambda y: s - 2 * s * (hi - y) / (hi - .075)
        for a, b in (((-L, .52), (L, .17)), ((-L, .17), (L, .52))): H.rod("Alu", (a[0], a[1], zq(a[1]) + .012), (b[0], b[1], zq(b[1]) + .012), .0085, 10, n)
        H.turned("Joint", (0, .345, zq(.345) + .016), F, [(0, .011), (.012, .011), (.012, 0)], 12, n); H.rod("Alu", (-L + .03, .20, -zq(.20)), (L - .03, .20, -zq(.20)), .0095, 10, n)
    frame("Buka", .31, T); y = T + .004; Z = np.linspace(-.31, .31, 7)
    for z in Z: H.rod("Alu", (-L, y, z), (L, y, z), .0085 if abs(z) < .3 else .0115, 10, "Buka")
    for x in (-L + .014, L - .044 + .03): H.soft("Alu", (x, y, 0), (.012, .024, .60), .003, node="Buka")
    frame("Lipat", .045, T + .02)
    for k, y2 in enumerate(np.linspace(T + .02, T - .42, 7)): H.rod("Alu", (-L, y2, .058 if k else .045), (L, y2, .058 if k else .045), .0085, 10, "Lipat")
    for x in (-L + .02, L - .02): H.soft("Alu", (x, T - .20, .056), (.012, .46, .020), .003, node="Lipat")
    N = "Buka"; q = H.hanger((-.39, y, Z[6]), X, "PegR", .33, N); H.cloth("Kaos merah", shirt((186, 52, 50), 1), tee(.36, .50, .13, .07), q, seed=1, node=N, puff=.02)
    H.over("Handuk biru", towel((70, 128, 190), 2), (-.03, y, Z[5]), .34, .50, .40, seed=2, node=N)
    q = H.hanger((.34, y, Z[6]), X, "PegB", .33, N); H.cloth("Kaos kuning", shirt((240, 190, 50), 3), tee(.36, .52, .13, .07), q, seed=3, node=N, puff=.02)
    q = H.hanger((-.30, y, Z[0]), X, "PegG", .34, N); H.cloth("Kaos hijau", shirt((112, 158, 78), 4), tee(.38, .54, .14, .075), q, seed=5, node=N, puff=.02)
    q = H.hanger((.30, y, Z[0]), X, "PegR", .33, N); H.cloth("Blus bunga", shirt(None, 5, im=flowers((248, 240, 228), 5, [(226, 104, 120), (238, 150, 160), (214, 70, 92)])), tee(.36, .56, .12, .085), q, seed=6, node=N, puff=.02)
    q = H.hanger((.05, y, Z[2]), A([.55, 0, .84]), "PegY", .30, N); H.cloth("Kaos langit", shirt((112, 168, 210), 6), tee(.32, .44, .12, .065), q, A([.55, 0, .84]), seed=8, node=N, puff=.018)
    H.block(-.66, .66, -.34, .34, 1.12); H.finish(out, "jemuran-lipat", (1.32, 1.18, .72), (0, 0, 1.2), kind="furniture", reach=.25, use=dict(on="Lipat jemuran", off="Buka jemuran"), pace=9)


def grass(H, at, n=34, seed=1, r=.13):
    H.M("Grass", (.14, .26, .06), .9, double=True); g = np.random.default_rng(seed); H.quiet.append("Grass")
    for _ in range(n):
        a, d, t, h = g.uniform(0, 6.3), g.uniform(.05, r), g.uniform(0, 6.3), g.uniform(.05, .15); p = A(at) + A([np.sin(a) * d, 0, np.cos(a) * d]); s = A([np.cos(t), 0, np.sin(t)]) * .006; l = A([np.sin(a), 0, np.cos(a)]) * h * .5; m = p + UP * h * .6 + l * .35; e = p + UP * h + l; H.quad("Grass", p - s, p + s, m + s * .8, m - s * .8); H.quad("Grass", m - s * .8, m + s * .8, e + s * .05, e - s * .05)


def tali(out):
    """Four lines across the alley between a wooden and a concrete post."""
    H = Washing(); from perabot import wood; H.M("Wood", image=wood((112, 84, 60)), rough=.85); H.M("Bamboo", (.52, .36, .16), .55); H.M("BambooD", (.30, .19, .08), .6); H.M("Conc", image=stained((150, 148, 142), 5, 512), rough=.95); H.M("Line", (.05, .18, .42), .5); W, Y = 2.15, 1.98; Z = (-.40, -.14, .14, .40)
    H.plank(-W - .055, -W + .055, 0, 2.12, -.055, .055, tex=.6); H.plank(-W + .055, -W + .105, Y - .07, Y + .03, -.50, .50, along="z", tex=.6); grass(H, (-W, 0, 0))
    for s in (-1, 1): H.rod("Wood", (-W + .08, Y - .34, 0), (-W + .08, Y - .07, s * .28), .024, 6)
    x = W; H.solid("Conc", rect(-.06, -.06, .06, .06), (x, 0, 0), X, B, 2.30, tex=1.); H.plank(x - .105, x - .055, Y - .07, Y + .03, -.50, .50, along="z", tex=.6)
    lo, hi = [(-.19, -.19), (.19, -.19), (.19, .19), (-.19, .19)], [(-.12, -.12), (.12, -.12), (.12, .12), (-.12, .12)]; at = lambda q, y: A([x + q[0], y, -q[1]]); [H.quad("Conc", at(lo[i], 0), at(lo[(i + 1) % 4], 0), at(hi[(i + 1) % 4], .20), at(hi[i], .20)) for i in range(4)]; H.quad("Conc", *[at(q, .20) for q in hi]); grass(H, (x, 0, 0), 20, 4, .24)
    for e in (-W + .108, x - .108):
        for z in (0,): H.turned("Steel", (e, Y - .02, z), X * np.sign(-e), [(0, .012), (.008, .012), (.008, 0)], 6)
    sag = lambda x_, d=.10: Y - .02 - d * (1 - (x_ / (W - .1)) ** 2)
    for z in Z:
        t = np.linspace(-W + .1, W - .1, 25); H.bent("Line", [(k, sag(k), z) for k in t], .0032, 5, step=.2)
        for e in (-1, 1): H.bent("Line", [(e * (W - .1), Y - .02, z), (e * (W - .1), Y + .036, z), (e * (W - .04), Y + .036, z), (e * (W - .04), Y - .075, z), (e * (W - .1), Y - .075, z), (e * (W - .1), Y - .02, z)], .0032, 5, step=.05)
    def hang(name, im, shapes, x_, z, off, **k):
        o = sag(x_); H.cloth(name, im, shapes, (x_, o - .003, z), A([1, (sag(x_ + .1) - sag(x_ - .1)) / .2 * 0, 0]), **k)
        for d in off: H.peg((x_ + d, sag(x_ + d) - .002, z))
    a, b = Z[3], Z[0]
    hang("Batik", batik(), flat(.72, .98, .02, 3), -1.38, a, (-.33, 0, .33), seed=2, fold=.016, sway=.03); hang("Kaos putih", shirt((238, 238, 234), 2, sunny), tee(.46, .62, .16), -.44, a, (-.15, .15), seed=3, fold=.012, puff=.016, sway=.05); hang("Celana jin", denim(), pants(.42, .42), .72, a, (-.15, .15), seed=4, fold=.006, puff=.022, sway=.04, waves=2)
    hang("Handuk pink", towel((232, 142, 164), 5), flat(.44, .74, .014), 1.42, a, (-.19, .19), seed=5, sway=.04); hang("Kaos hijau", shirt((126, 172, 84), 6), tee(.44, .60, .16), -1.50, b, (-.15, .15), seed=6, puff=.016, sway=.05); hang("Kaos biru", shirt((92, 146, 196), 7), tee(.44, .60, .16), -.62, b, (-.15, .15), seed=7, puff=.016, sway=.03)
    hang("Kaos oranye", shirt((226, 124, 62), 8), tee(.46, .62, .16), .26, b, (-.15, .15), seed=8, puff=.016, sway=.05); hang("Kain langit", flowers((132, 176, 206), 9, [(230, 238, 244), (206, 224, 238)]), flat(.62, .92, .016), 1.26, b, (-.28, .28), seed=9, fold=.016, sway=.03)
    x1, foot = .14, A([.38, 0, .62]); top = A([x1, sag(x1) + .10, a + .012]); d = top - foot; n = 7; H.rod("Bamboo", foot, top, .017, 12)      # the bamboo that holds the line up
    for k in range(1, n): p = foot + d * k / n; H.turned("BambooD", p, d / np.linalg.norm(d), [(-.004, .017), (0, .0205), (.004, .017)], 12)
    for s in (-1, 1): H.rod("Bamboo", top - d * .03, top + A([s * .03, .05, 0]), .008, 7)
    H.block(-W - .06, -W + .06, -.06, .06, 2.1); H.block(x - .19, x + .19, -.19, .19, .2); H.block(x - .06, x + .06, -.06, .06, 2.3); H.finish(out, "jemuran-tali", (4.7, 2.3, 1.1), (0, 0, 1.7), kind="furniture", reach=.35)


def bulat(out):
    """Round peg hanger under a hook in the ceiling."""
    H = Washing(); H.M("Blue", (.05, .30, .60), .35, coat=.3); Y, R1, R2 = -.44, .215, .095; ring = lambda y, r, t, w: H.put("Blue", lathe([(t * np.cos(k), r + w * np.sin(k)) for k in np.linspace(0, 2 * np.pi, 9)[::-1]], f((0, y, 0))[0], f(UP)[0], 56, 80))
    ring(Y, R1, .011, .008); ring(Y, R2, .009, .007); H.turned("Steel", (0, 0, 0), (0, -1, 0), [(0, .018), (.004, .018), (.004, 0)], 16); H.bent("Steel", [(0, 0, 0), (0, -.03, 0), (.016, -.045, 0), (.012, -.065, 0), (-.004, -.070, 0), (-.016, -.058, 0)], .0028, 7, step=.01)
    H.bent("Blue", [(0, -.215, 0), (0, -.150, 0), (.012, -.128, 0), (.030, -.100, 0), (.026, -.066, 0), (.0, -.050, 0), (-.026, -.064, 0), (-.030, -.088, 0)], .0058, 9, step=.012); H.turned("Blue", (0, -.215, 0), UP, [(-.016, 0), (-.012, .016), (.006, .014), (.014, .006)], 16)
    for i in range(6): t = i * np.pi / 3; d = A([np.sin(t), 0, np.cos(t)]); H.rod("Blue", d * R2 + UP * Y, d * R1 + UP * Y, .0062, 8)
    for i in range(4):
        t = i * np.pi / 2 + .4; d = A([np.sin(t), 0, np.cos(t)]); p, q = A([0, -.222, 0]) + d * .01, d * R1 + UP * (Y + .010); v = q - p; n = 17; e = v / np.linalg.norm(v); s = np.cross(e, UP); s /= np.linalg.norm(s); u = np.cross(s, e)
        for k in range(n): c = p + v * (k + .5) / n; o = s if k % 2 else u; H.bent("Blue", [c + e * .0105 * np.cos(g) + o * .0048 * np.sin(g) for g in np.linspace(0, 2 * np.pi, 9)], .0016, 4, step=.01)
    ims = dict(putih=((240, 238, 232), (206, 70, 66)), biru=((232, 236, 240), (56, 120, 186)), kuning=((244, 226, 178), (230, 160, 60)), merah=((226, 150, 160), (244, 240, 236)))
    def sk(c):
        a = weave(c[0], 3); a[:70] = c[1]; a[86:104] = c[1]; y, x = np.mgrid[:512, :512]; a[np.hypot(x - 480, y - 500) < 120] = c[1]; a[np.hypot(x - 130, y - 440) < 74] = c[1]; return pic(a)
    socks = {k: sk(v) for k, v in ims.items()}; han = [("Saputangan biru", towel((150, 196, 224), 4)), ("Saputangan krem", towel((240, 212, 160), 5, (214, 150, 80))), ("Saputangan pink", flowers((240, 176, 192), 6, [(255, 246, 246), (226, 110, 140)])), ("Saputangan hijau", towel((170, 206, 160), 7))]
    order = ["s:putih", "s:putih", "h1", "s:biru", "s:biru", "h0", "h2", "s:kuning", "s:kuning", "h3", "s:merah", "s:merah"]
    for i, o in enumerate(order):
        t = 2 * np.pi * i / 12 + .26; d = A([np.sin(t), 0, np.cos(t)]); ax = A([d[2], 0, -d[0]]); p = d * R1 + UP * (Y - .012); H.rod("Steel", p + UP * .006, p - UP * .022, .0018, 5); H.peg(p - UP * .062, ax, up=1)
        c = p - UP * .080
        if o[0] == "s": H.cloth("Kaus kaki " + o[2:], socks[o[2:]], sock(.95), c, ax * (1 if i % 2 else -1), fold=.003, puff=.011, waves=1, seed=i, h=.014)
        else: H.cloth(*han[int(o[1])], hanky(.19, .25), c, ax, fold=.013, puff=.006, waves=2.4, seed=i, h=.014, pinch=.3)
    H.finish(out, "jemuran-bulat", (.52, .80, .52), (.6, 0, .6), kind="furniture", reach=.12, hang="plafon", high=2.45)


def tarik(out):
    """Scissor rack on the wall, pulled out or pushed back."""
    H = Washing(); H.pivot("Buka", (0, 0, 0), shown="shut"); H.pivot("Lipat", (0, 0, 0), shown="open"); L = .40
    for x in (-L, L):
        H.soft("Alu", (x, 0, .006), (.045, .34, .012), .003)
        for y in (-.14, .14): H.turned("Steel", (x, y, .012), F, [(0, .008), (.004, .007), (.005, 0)], 12); H.turned("Black", (x, y, .0165), F, [(0, .003), (.001, 0)], 6)
        H.soft("Alu", (x, 0, .020), (.016, .27, .018), .003)
    n = 4
    for node, d, h in (("Buka", .145, .20), ("Lipat", .026, .255)):
        for x in (-L, L):
            for k in range(n):
                z0, z1 = .026 + k * d, .026 + (k + 1) * d
                for s, o in ((1, -.006), (-1, .006)): H.rod("Alu", (x + o, -s * h / 2, z0), (x + o, s * h / 2, z1), .0065, 8, node)
                H.turned("Steel", (x - .014, 0, (z0 + z1) / 2), X, [(0, 0), (0, .007), (.028, .007), (.028, 0)], 10, node)
        for k in range(n + 1):
            z = .026 + k * d
            for y in ((h / 2, -h / 2) if k in (0, n) else (h / 2,)): H.rod("Alu", (-L - .012, y, z), (L + .012, y, z), .0085, 12, node); [H.turned("Black", (s * (L + .012), y, z), X * s, [(0, .0098), (.010, .0098), (.012, 0)], 12, node) for s in (-1, 1)]
    z = lambda k: .026 + k * .145
    H.over("Handuk hijau", towel((120, 172, 150), 3), (-.17, .10, z(4)), .36, .52, .42, seed=4, node="Buka", r=.0105); H.over("Lap kotak", flowers((244, 236, 214), 8, [(222, 120, 60), (236, 168, 80)]), (.20, .10, z(3)), .30, .36, .32, seed=6, node="Buka", r=.0105)
    H.finish(out, "jemuran-tarik", (.90, .72, .64), (.2, 0, 1.2), kind="furniture", reach=.2, hang="dinding", high=1.65, use=dict(on="Lipat jemuran", off="Tarik jemuran"), pace=9)


ALL = {"jemuran-lipat": lipat, "jemuran-tali": tali, "jemuran-bulat": bulat, "jemuran-tarik": tarik}
if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](f"{sys.argv[1]}/{n}.glb")
