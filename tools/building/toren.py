"""Orange water tanks from the prop sheet: on a roof slab, on an iron tower, on a low stand in the alley with a tap that runs. python3 toren.py out-folder [name...]"""
import sys
from bagian import *
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "furniture"))
from scipy.ndimage import gaussian_filter
from payung import rust
from jemuran import grass

A = np.array
UP = A([0, 1., 0]); X = A([1., 0, 0]); Z = A([0, 0, 1.])


def round_off(points, r=.05):
    """A pipe's path: straight runs with short bends in the corners."""
    p = [A(q, float) for q in points]; out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, v = unit((a - b)[None])[0], unit((c - b)[None])[0]; k = min(r, np.linalg.norm(a - b) * .45, np.linalg.norm(c - b) * .45); out += [b + u * k * (1 - t) ** 2 + v * k * t ** 2 for t in np.linspace(0, 1, 6)]
    return out + [p[-1]]


class Water(Shop):
    def __init__(self, seed=3, age=.35):
        super().__init__(); n = 1024; r = np.random.default_rng(seed); y, x = np.mgrid[:n, :n] / n
        c = A((226, 92, 34), float) * (1 + noise(n, (90, .04), (12, .02), (1, .012), seed=seed))[..., None]
        streak = np.clip(gaussian_filter(r.standard_normal((n, n)), (120, 4), mode="wrap") * 38 - .5, 0, 1) * age; dust = np.clip(noise(n, (50, .7), (8, .4), seed=seed + 4) - .25 + .5 * np.clip(y - .72, 0, 1), 0, .8) * age
        scratch = np.clip(gaussian_filter(r.standard_normal((n, n)), (1.2, 26), mode="wrap") * 9 - 1.9, 0, 1) * age * .8
        for m, q in ((streak, (150, 66, 32)), (dust, (150, 112, 84)), (scratch, (246, 172, 130))): c = c * (1 - m[..., None]) + A(q) * m[..., None]
        self.M("Tank", image=Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)), rough=.42, coat=.15); self.M("Lid", (.035, .037, .042), .55); self.M("Pvc", (.66, .67, .67), .4); self.M("Joint", (.40, .42, .44), .45); self.M("Valve", (.02, .16, .50), .35, coat=.3); self.M("Brass", (.72, .46, .14), .28, .85); self.M("Bolt", (.35, .34, .33), .5, .6); self.M("Conc", image=stained((160, 157, 150), 5, 768, amount=.7), rough=.95); self.M("Iron", image=rust(6, (74, 72, 68)), rough=.65, metal=.35)

    def tank(self, y, r=.56, h=1.30, x=0, z=0, rings=5, turn=.4):
        """Belly with sunken grooves, six lugs on the shoulder, a screw lid and an air vent."""
        p = [(0, 0), (0, r * .955), (.02, r * .985), (.05, r)]; g = np.linspace(.0, h, rings + 1)
        for k in g[1:-1]: p += [(k - .030, r), (k - .016, r * .992), (k - .010, r * .974), (k + .010, r * .974), (k + .016, r * .992), (k + .030, r)]
        p += [(h - .02, r)]; t = np.linspace(0, np.pi / 2, 7)[1:]; p += [(h - .02 + .10 * np.sin(k), r - .11 * (1 - np.cos(k))) for k in t]; top = h + .08; n = r * .46
        p += [(top + .055, r * .62), (top + .075, n + .03), (top + .085, n), (top + .13, n), (top + .13, 0)]; self.turned("Tank", (x, y, z), UP, p, 72, sharp=50)
        for i in range(6):                                          # lugs, sloping like roof lights
            a = turn + i * np.pi / 3; d = A([np.sin(a), 0, np.cos(a)]); s = A([d[2], 0, -d[0]]); o = A([x, y, z]); q = lambda u, v, w: o + d * u + UP * v + s * w; w0, w1 = .085, .065
            f0 = [q(r - .004, h - .10, -w0), q(r - .004, h - .10, w0), q(r - .012, h + .070, w1), q(r - .012, h + .070, -w1)]; b0 = [q(r * .60, h + .150, -w1 * .9), q(r * .60, h + .150, w1 * .9)]
            self.quad("Tank", *f0); self.quad("Tank", f0[3], f0[2], b0[1], b0[0]); self.quad("Tank", f0[1], q(r * .8, h - .10, w0 * .9), b0[1], f0[2]); self.quad("Tank", q(r * .8, h - .10, -w0 * .9), f0[0], f0[3], b0[0])
        Y = y + top + .085; R_ = n + .035; self.turned("Lid", (x, Y, z), UP, [(0, n), (0, R_), (.012, R_ + .006), (.065, R_ + .002), (.080, R_ - .012), (.084, R_ - .035), (.074, R_ - .05), (.074, .075), (.088, .068), (.090, 0)], 60)
        for i in range(44): a = i * np.pi / 22; d = A([np.sin(a), 0, np.cos(a)]); self.rod("Lid", A([x, Y + .012, z]) + d * (R_ + .004), A([x, Y + .066, z]) + d * (R_ + .001), .0065, 5)
        for i in range(6):
            a = i * np.pi / 3; d = A([np.sin(a), 0, np.cos(a)]); s = A([d[2], 0, -d[0]]); m = A([x, Y + .082, z]) + d * (R_ * .5 + .02); e = (R_ - .10) / 2; self.solid("Lid", rect(-e, -.010, e, .010), m - UP * .010, d, np.cross(UP, d), .018)
        a = turn + .55; v = A([x + np.sin(a) * r * .74, y + h + .115, z + np.cos(a) * r * .74]); self.turned("Lid", v, UP, [(0, .016), (.022, .016), (.024, .030), (.034, .032), (.058, .030), (.064, .022), (.066, 0)], 20)

    def pipe(self, points, r=.021, mat="Pvc", joints=True):
        p = round_off(points, r * 2.6); self.bent(mat, p, r, 12, step=.03)
        if joints:
            for a, b, c in zip(points, points[1:], points[2:]):
                a, b, c = (A(v, float) for v in (a, b, c))
                for e in (a, c):
                    d = unit((e - b)[None])[0]; self.turned(mat, b + d * r * 1.9, d, [(0, r), (0, r * 1.25), (r * 1.6, r * 1.25), (r * 1.7, r)], 14)

    def flange(self, at, d, r=.021):
        """Where a pipe leaves the tank."""
        self.turned("Lid", at, d, [(-.02, r * 2.1), (.014, r * 2.1), (.016, r * 1.7), (.034, r * 1.6), (.036, r * 1.0)], 8, sharp=20)

    def valve(self, at, d, r=.021):
        """Ball valve with a blue lever lying along the pipe."""
        d = A(d, float); self.turned("Pvc", at, d, [(-.062, r), (-.062, r * 1.45), (-.034, r * 1.45), (-.028, r * 1.75), (.028, r * 1.75), (.034, r * 1.45), (.062, r * 1.45), (.062, r)], 16); at = A(at, float); up = UP if abs(d[1]) < .5 else A([0, 0, 1.]); self.turned("Valve", at, up, [(r, .011), (r * 1.75 + .020, .011), (r * 1.75 + .020, .017), (r * 1.75 + .034, .017), (r * 1.75 + .036, 0)], 12); s = np.cross(d, up); c = at + up * (r * 1.75 + .022)
        self.solid("Valve", Polygon([(-.030, -.012), (-.024, -.017), (.030, -.015), (.105, -.011), (.110, 0), (.105, .011), (.030, .015), (-.024, .017), (-.030, .012)]), c, d, np.cross(up, d), .011)

    def angle(self, p, q, w=.05, t=.007, into=None, mat="Iron"):
        """Angle iron from p to q; `into`: the way its inner corner looks."""
        p, q = A(p, float), A(q, float); d = unit((q - p)[None])[0]; i = A(into if into is not None else (0, 1, 0), float); i = unit((i - d * (i @ d))[None])[0]; j = np.cross(d, i); a, b = unit((i + j)[None])[0], unit((i - j)[None])[0]
        L_ = Polygon([(0, 0), (w, 0), (w, t), (t, t), (t, w), (0, w)]); n = np.cross(a, b)
        if n @ d < 0: a, b = b, a
        self.solid(mat, L_, p, a, b, float(np.linalg.norm(q - p)), back=True, tex=.8)

    def stand_(self, y0, y1, k0, k1, levels, w=.05, brace=True, feet=.12):
        """Four legs leaning in, rings at the levels, crosses between them."""
        k = lambda y: k0 + (k1 - k0) * (y - y0) / (y1 - y0); c = [(-1, 1), (1, 1), (1, -1), (-1, -1)]; at = lambda i, y: A([c[i % 4][0] * k(y), y, c[i % 4][1] * k(y)])
        for i in range(4):
            self.angle(at(i, y0), at(i, y1), w, into=(-c[i][0], 0, -c[i][1]))
            if feet: f = A([c[i][0] * k(y0), 0, c[i][1] * k(y0)]); lo, hi = feet + .02, feet; v = [(-1, 1), (1, 1), (1, -1), (-1, -1)]; [self.quad("Conc", *(f + A([v[(j + m) % 4][0] * s, h, v[(j + m) % 4][1] * s]) for m, s, h in ((0, lo, 0), (1, lo, 0), (1, hi, y0), (0, hi, y0)))) for j in range(4)]; self.quad("Conc", *(f + A([a * hi, y0, b * hi]) for a, b in v)); self.soft("Iron", tuple(f + UP * (y0 + .006)), (feet * 1.5, .012, feet * 1.5), .003); [self.turned("Bolt", f + A([a * feet * .58, y0 + .012, b * feet * .58]), UP, [(0, .010), (.010, .010), (.010, 0)], 6) for a, b in v]
            for y in levels: self.angle(at(i, y), at(i + 1, y), w * .8, into=(-(at(i, y) + at(i + 1, y)) * A([1, 0, 1]) - UP * .8))
            if brace:
                for a, b in zip([y0 + .04, *levels[:-1]] if levels[0] > y0 + .1 else levels, levels if levels[0] > y0 + .1 else levels[1:]):
                    o = at(i, 0) + at(i + 1, 0); o = unit(o[None])[0] * .008; self.angle(at(i, a) - o, at(i + 1, b) - o, w * .62, into=-o - UP * .01); self.angle(at(i + 1, a) - o * 2, at(i, b) - o * 2, w * .62, into=-o - UP * .01); m = (at(i, a) + at(i + 1, b)) / 2; self.turned("Bolt", m, o / .008, [(-.01, .008), (.008, .008), (.008, 0)], 6)
        return at


def slab(H, w, h, seed=2):
    """A cast slab with a chamfered, slightly chipped rim."""
    r = np.random.default_rng(seed); n = 9; e = []
    for i in range(4):
        for t in np.linspace(-1, 1, n)[:-1]: a = i * np.pi / 2; x, z = t, 1.; e.append((x * np.cos(a) + z * np.sin(a), -x * np.sin(a) + z * np.cos(a)))
    e = A(e); m = len(e); j = r.uniform(0, .014, m); lo = [A([p[0] * w / 2, 0, p[1] * w / 2]) for p in e]; mid = [A([p[0] * (w / 2 - .004), h - .018 - q, p[1] * (w / 2 - .004)]) for p, q in zip(e, j)]; hi = [A([p[0] * (w / 2 - .02 - q), h, p[1] * (w / 2 - .02 - q)]) for p, q in zip(e, j)]
    for i in range(m): k = (i + 1) % m; H.quad("Conc", lo[i], lo[k], mid[k], mid[i], 1.2); H.quad("Conc", mid[i], mid[k], hi[k], hi[i], 1.2)
    H.sheet("Conc", Polygon([(p[0], -p[2]) for p in hi]), (0, h, 0), X, -Z, 1.2)


def atap(out):
    """On a concrete slab, pipes with ball valves on all sides."""
    H = Water(3, .40); s, r = .20, .56; slab(H, 1.55, s); H.tank(s, r); y = s + .12
    for d in (A([-1., 0, 0]), A([0, 0, 1.])):                       # two outlets with valves
        q = lambda u, h: d * u + UP * h; H.flange(q(r, y), d); H.valve(q(r + .17, y), d); H.pipe([q(r + .02, y), q(r + .42, y), q(r + .42, .0)], joints=True); H.turned("Joint", q(r + .42, 0), UP, [(0, .045), (.012, .045), (.016, .03), (.03, .028), (.03, 0)], 16)
    d = X; H.flange((r * .985, y, 0), d); H.pipe([(r + .02, y, 0), (r + .40, y, 0), (r + .40, .0, 0)], mat="Joint"); H.turned("Joint", (r + .40, 0, 0), UP, [(0, .045), (.012, .045), (.016, .03), (.03, .028)], 16)
    a = .75; o = A([np.sin(a), 0, np.cos(a)]); h = s + 1.30; H.flange(o * r * .93 + UP * (h + .03), o); H.pipe([o * r * .90 + UP * (h + .03), o * (r + .09) + UP * (h + .03), o * (r + .09) + UP * .05 + UP * s, o * (r + .30) + UP * .05 + UP * s, o * (r + .30) + UP * (s + .05) + X * .22])
    for v in (.45, .95): H.turned("Lid", o * (r + .09) + UP * (s + v), UP, [(-.011, .021), (-.011, .027), (.011, .027), (.011, .021)], 14); H.rod("Lid", o * (r - .02) + UP * (s + v), o * (r + .07) + UP * (s + v), .006, 6)
    H.M("Pipa besi", image=rust(9, (120, 82, 66)), rough=.6, metal=.4); H.flange((0, y + .10, -r), -Z); H.pipe([(0, y + .10, -r), (0, y + .10, -r - .32), (0, .0, -r - .32)], .018, "Pipa besi")
    H.block(-.775, .775, -.775, .775, s); H.block(-r * .85, r * .85, -r * .85, r * .85, 1.8); H.finish(out, "toren-atap", (2.0, 1.85, 2.0), (1.4, 0, 1.4), kind="furniture", reach=.45)


def menara(out):
    """High on an iron tower, with a fenced platform and a ladder."""
    H = Water(8, .30); y0, y1 = .16, 2.75; k0, k1 = .86, .60; r = .52; at = H.stand_(y0, y1, k0, k1, [.95, 1.80, y1 - .06], .06, feet=.14); H.M("Plat", image=rust(12, (86, 84, 80)), rough=.7, metal=.3); p = .78
    H.box("Plat", -p, p, y1, y1 + .03, -p, p, .9)
    for i in range(4):                                              # frame and railing
        a = i * np.pi / 2; d = A([np.sin(a), 0, np.cos(a)]); s = A([d[2], 0, -d[0]]); q = lambda u, h, o=0: d * (p - .02 + o) + s * u + UP * (y1 + h); H.angle(q(-p, -.03), q(p, -.03), .055, into=-d - UP)
        door = i == 0; runs = [(-p, p)] if not door else [(-p, -.02)] + [(.44, p)]
        for u0, u1 in runs:
            for h in (.42, .78): H.rod("Iron", q(u0, h), q(u1, h), .014, 8)
            H.soft("Iron", tuple(q((u0 + u1) / 2, .055)), tuple(np.abs(s) * (u1 - u0) + np.abs(d) * .006 + UP * .07), .002)
        for u in ((-p + .02, 0) if not door else (-p + .02, -.02, .44)): H.angle(q(u, .02), q(u, .80), .035, into=-d + s)
    H.tank(y1 + .03, r, 1.16)
    lx = .21; zf = lambda y: k0 + (k1 - k0) * (y - y0) / (y1 - y0) + .11 + .10 * (y1 - y) / y1        # ladder
    for s in (-1, 1): H.rod("Iron", (lx + s * .19, 0, zf(0)), (lx + s * .19, y1 + .82, zf(y1) + .02), .017, 8); H.rod("Iron", (lx + s * .19, y1 + .40, zf(y1) + .01), (lx + s * .19, y1 + .40, p - .02), .010, 6)
    for i in range(1, 11): y = i * .27; H.rod("Iron", (lx - .19, y, zf(y)), (lx + .19, y, zf(y)), .012, 8)
    for dx, rr in ((0, .021), (.075, .021)):                         # supply and outlet run down the side
        o = A([p + .10, 0, -.10 + dx * 1.6]); hi = y1 + .03 + (1.19 if dx == 0 else .14); a = A([r * .93 if dx == 0 else r, hi, o[2]]); H.flange(a, X); H.pipe([a, (o[0], hi, o[2]), (o[0], .30 if dx else .12, o[2]), (o[0] + .55, .30 if dx else .12, o[2]), *([(o[0] + .55, 0., o[2])] if dx else [])], rr)
        for h in (.7, 1.6, 2.5): xk = k0 + (k1 - k0) * (h - y0) / (y1 - y0); H.turned("Lid", o + UP * h, UP, [(-.012, .021), (-.012, .028), (.012, .028), (.012, .021)], 14); H.rod("Iron", (xk - .02, h, o[2]), (o[0], h, o[2]), .008, 6)
        H.valve((o[0] + .27, .30 if dx else .12, o[2]), X); dx and H.valve((o[0], 1.15, o[2]), UP)
    # float switch on the lid, its wire down with the pipes
    H.soft("Pvc", (-.10, y1 + 1.50, .06), (.10, .085, .07), .012); w = [(-.05, y1 + 1.50, .06), (.12, y1 + 1.56, .02), (.36, y1 + 1.36, -.10), (.60, y1 + 1.24, -.16), (p + .06, y1 + 1.0, -.15), (p + .07, y1 * .5, -.15), (p + .07, .25, -.15)]; H.bent("Lid", w, .006, 6, step=.05)
    for s in (-1, 1):
        for t in (-1, 1): H.block(*sorted((s * k0 - .14, s * k0 + .14)), *sorted((t * k0 - .14, t * k0 + .14)), 2.7)
    H.block(-p, p, -p, p, 4.4, y1 - .1); H.block(lx - .2, lx + .2, .75, 1.0, 2.7); [grass(H, (sx * k0, 0, sz * k0), 22, i, .22) for i, (sx, sz) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1)))]; H.finish(out, "toren-menara", (2.4, 4.45, 2.1), (0, 0, 2.2), kind="furniture", reach=.45)


def gang(out):
    """On a low stand by the house: brass tap that runs, basin, pump."""
    H = Water(14, .45); r, y1, k = .52, .62, .50; H.M("Brick", image=bricks(n=512, cols=3, rows=9), rough=.9); H.M("Pump", (.03, .13, .36), .4, coat=.3); H.M("Cast", (.60, .52, .36), .5, .2); H.M("Hose", (.03, .20, .10), .45); H.M("Air", (.62, .80, .90), .08, alpha=.5, double=True); H.M("Basah", (.30, .36, .38), .08, alpha=.75)
    at = H.stand_(.03, y1, k, k, [y1 - .05], .055, brace=False, feet=.07)
    for i in range(4):                                              # knees
        a, b = at(i, y1 - .06), at(i + 1, y1 - .06); d = b - a
        for p, q in ((a, .30), (b, -.30)): H.angle(p - UP * .30, p + d * q, .032, into=-(a + b) * A([1, 0, 1]))
    H.box("Iron", -k - .03, k + .03, y1 - .01, y1 + .02, -k - .03, k + .03, .8); y = y1 + .02; H.tank(y, r, 1.20)
    t = A([0, y + .13, r]); H.flange(t, Z); H.turned("Brass", t, Z, [(0, .013), (.07, .013), (.075, .020), (.115, .022), (.125, .016), (.125, 0)], 16); H.bent("Brass", [t + Z * .11, t + Z * .155 + UP * .002, t + Z * .180 - UP * .025, t + Z * .183 - UP * .060], .012, 10, step=.01); H.turned("Brass", t + Z * .183 - UP * .072, UP, [(0, .009), (0, .015), (.014, .015), (.016, .012)], 14); H.turned("Brass", t + Z * .095, UP, [(.018, .012), (.040, .011), (.044, .007), (.062, .007)], 12)
    H.pivot("Putaran", t + Z * .095 + UP * .062, openAngle=1.4, axis="y"); H.soft("Brass", tuple(t + Z * .095 + UP * .066), (.085, .010, .016), .004, node="Putaran")
    bz = .95; H.pivot("Air mengalir", (0, 0, 0), shown="open"); s = t + Z * .183 - UP * .070; H.turned("Air", (s[0], .085, s[2]), UP, [(0, .017), (.05, .010), (.25, .0085), (s[1] - .085, .0095)], 12, "Air mengalir"); g = np.random.default_rng(3)
    for _ in range(22): a, e, h = g.uniform(0, 6.3), g.uniform(.015, .10), g.uniform(.0, .06); H.turned("Air", (s[0] + np.sin(a) * e, .09 + h * (1 - e / .12), s[2] + np.cos(a) * e), UP, [(-.004, 0), (0, .0045), (.005, 0)], 6, "Air mengalir")
    for rr in (.05, .10, .16): H.put("Air", lathe_ring(.088, rr, (s[0], s[2])), node="Air mengalir")
    w, d, h = .34, .27, .15; c = s[2] + .06; H.box("Conc", -w, w, 0, .05, c - d, c + d, 1.); [H.box("Conc", *q, 1.) for q in ((-w, w, 0, h, c - d, c - d + .05), (-w, w, 0, h, c + d - .05, c + d), (-w, -w + .05, 0, h, c - d + .05, c + d - .05), (w - .05, w, 0, h, c - d + .05, c + d - .05))]; H.sheet("Basah", rect(-w + .05, -d + .05, w - .05, d - .05), (0, .085, c), X, -Z)
    px, pz = .86, .12; H.box("Brick", px - .19, px + .19, 0, .26, pz - .15, pz + .15, .55, skip="d"); H.box("Conc", px - .20, px + .20, .26, .285, pz - .16, pz + .16, 1.); m = A([px + .02, .385, pz]); H.turned("Pump", m, X, [(-.02, 0), (-.02, .072), (.15, .072), (.155, .066), (.17, .064), (.175, 0)], 28)
    for i in range(18): a = i * np.pi / 9; e = A([0, np.cos(a), np.sin(a)]); H.rod("Pump", m + e * .072 - X * .01, m + e * .072 + X * .145, .004, 5)
    H.soft("Pump", tuple(m + X * .06 + UP * .085), (.075, .045, .06), .006); H.turned("Cast", m, X, [(-.115, 0), (-.115, .045), (-.105, .060), (-.075, .078), (-.035, .080), (-.02, .074), (-.02, 0)], 28); H.soft("Cast", tuple(m - X * .068 + UP * .085), (.045, .05, .045), .008); [H.soft("Cast", (px + q, .295, pz), (.045, .020, .15), .004) for q in (-.05, .10)]
    out_ = m - X * .068 + UP * .10; top = y + 1.23; yw = .24; H.pipe([m - X * .11, m - X * .24, m - X * .24 - UP * (.385 - .03) + 0 * Z, (px - .22, .03, pz - .75)], .017); H.pipe([out_, (out_[0], top, pz), (r * .90, top, pz * .9)], .019); H.flange((r * .90, top, pz * .9), X); H.valve((out_[0], .78, pz), UP, .019)
    for h_ in (.95, 1.45): H.turned("Lid", (out_[0], h_, pz), UP, [(-.011, .019), (-.011, .025), (.011, .025), (.011, .019)], 14); H.rod("Lid", (r - .02, h_, pz), (out_[0] - .015, h_, pz), .006, 6)
    gx = A([out_[0], .60, pz]); H.rod("Brass", gx, gx + Z * .05, .007, 8); H.turned("Bolt", gx + Z * .05, Z, [(0, 0), (0, .034), (.020, .034), (.022, .031), (.017, .030)], 28); im = Image.new("RGB", (128, 128), (244, 244, 240)); q = ImageDraw.Draw(im); [q.line([(64 + 44 * np.cos(v), 64 + 44 * np.sin(v)), (64 + 54 * np.cos(v), 64 + 54 * np.sin(v))], fill=(30, 30, 34), width=3) for v in np.linspace(2.4, 7.0, 10)]; q.line([(64, 64), (92, 34)], fill=(200, 40, 30), width=5); q.ellipse([57, 57, 71, 71], fill=(30, 30, 34)); H.M("Jarum", image=im, rough=.3); H.solid("Jarum", rect(.0005, .0005, .0415, .0415), gx + Z * .067 - X * .021 - UP * .021, X, UP, .0002, tex=.042)
    hk = A([-k - .02, y1 + .02, .30]); coil = [hk + A([-.035 - .012 * np.sin(q * 1.7), -.13 - .13 * np.cos(q) , .115 * np.sin(q)]) for q in np.linspace(0, 6 * np.pi, 70)]; H.bent("Hose", [*coil, coil[-1] + A([-.02, -.12, .10]), coil[-1] + A([-.04, -.32, .13]), A([hk[0] - .06, .02, hk[2] + .22]), A([hk[0] - .02, .014, hk[2] + .46])], .010, 8, step=.03); H.rod("Iron", hk + UP * .005, hk + A([-.075, .005, 0]), .006, 6); H.rod("Iron", hk + A([-.075, .005, 0]), hk + A([-.080, .04, 0]), .006, 6)
    H.block(-k - .05, k + .05, -k - .05, k + .05, 2.0); H.block(-w, w, c - d, c + d, h); H.block(px - .2, px + .2, pz - .16, pz + .16, .48); H.finish(out, "toren-gang", (1.8, 2.05, 1.9), (0, 0, 1.75), kind="furniture", reach=.4, use=dict(on="Buka keran", off="Tutup keran"), pace=5)


def lathe_ring(y, r, c):
    from shape import lathe
    return lathe([(0, r - .004), (.0015, r), (0, r + .004)], (-c[1], -y, c[0]), (0, -1, 0), 28)


ALL = {"toren-atap": atap, "toren-menara": menara, "toren-gang": gang}
if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](f"{sys.argv[1]}/{n}.glb")
