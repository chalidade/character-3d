"""Village graves: a stepped tomb with offerings, one under a tiled roof, a small mausoleum, five plainer graves, and a whole cemetery to walk through.
python3 makam.py OUT.glb klasik|beratap|cungkup|kijing-semen|kijing-putih|nisan-kayu|pohon-kamboja|gapura-makam|kuburan-kampung [--ringan]"""
from tua import *

KIND = sys.argv[2]
FLOWERS = ("Bunga merah", "Bunga putih", "Bunga kuning", "Bunga ungu")


def headstone(kind="gunungan", fine=5):
    """The outline of a gravestone one metre high, its foot at 0."""
    if kind == "gunungan":                                          # the leaf-like shape of Javanese stones
        h = [(.24, 0), (.24, .10), (.21, .14), (.21, .20), (.27, .24), (.33, .32), (.36, .43), (.34, .52), (.30, .565), (.335, .60), (.33, .68), (.27, .745), (.215, .76), (.22, .82), (.17, .885), (.10, .92), (.05, .965), (0, 1)]
    elif kind == "bulat":
        h = [(.20, 0), (.20, .16), (.15, .20), (.17, .28), (.27, .36), (.32, .48), (.31, .60), (.24, .72), (.14, .80), (.08, .87), (.05, .95), (0, 1)]
    elif kind == "kayu":
        h = [(.24, 0), (.27, .78), (.25, .86), (.18, .94), (.09, .985), (0, 1)]
    else:
        h = [(.30, 0), (.30, .62), (.28, .74), (.21, .87), (.11, .97), (0, 1)]
    q = A(h); s = smooth_path(q, fine) if kind != "kayu" else q; return Polygon(np.vstack([s, (s * [-1, 1])[::-1]])).buffer(0)


class Grave(Old):
    def __init__(self, seed=3):
        super().__init__(seed=seed); M = self.M; M("Dinding", image=weathered((172, 168, 158), .30, .8, 9, 41, 1024, rise=.7), rough=.95); M("Nisan", image=weathered((150, 147, 138), .22, .6, 3, 21, 512), rough=.93); M("Tanah", image=image((92, 70, 52), noise(512, (40, .10), (6, .12), (1, .14), seed=6)), rough=1); M("Putih", image=weathered((214, 212, 204), .16, .45, 3, 31, 512), rough=.9); M("Kayu tua", image=wood((128, 96, 66)), rough=.9)
        for m, c in zip(FLOWERS, ((.55, .03, .05), (.82, .80, .74), (.80, .48, .04), (.42, .08, .34))): M(m, c, .75, double=True)
        M("Kendi", image=image((152, 86, 58), noise(256, (30, .08), (2, .04), seed=33)), rough=.8); M("Tiles", image=roof_tiles((142, 104, 72)), rough=.9); M("Ridge", image=plaster((112, 78, 56)), rough=.9); self.quiet += [*FLOWERS]

    def stone(self, x, y, z, h=.6, kind="gunungan", mat="Nisan", t=.09, face=1, carve=True, turn=0., lean=0.):
        """A gravestone whose face looks along z (face 1 or -1); a second, smaller outline is carved into it."""
        s = affinity.scale(headstone(kind, 2 if self.coarse > .5 else 5), h, h, origin=(0, 0)); a = A([np.cos(turn), 0, -np.sin(turn)]) * face; b = unit(A([[np.sin(lean) * np.cos(turn), np.cos(lean), 0]]))[0]; n = np.cross(a, b); o = A([x, y, z]) - n * t / 2
        inner = s.buffer(-.045 * h / .6)
        if LIGHT or not carve or (self.coarse > .5 and face < 0): self.solid(mat, s, o, a, b, t, tex=.8, back=True); return
        self.solid(mat, s, o, a, b, t - .014, tex=.8, back=True); rim = s.buffer(-.008).difference(inner); self.solid(mat, rim, o + n * (t - .014), a, b, .014, tex=.8)
        if kind in ("gunungan", "bulat"):                            # a flower and tendrils, no words
            c = A([0, .50 * h]); r = .085 * h; [self.solid(mat, Polygon([(c[0] + np.cos(k + d) * r * q, c[1] + np.sin(k + d) * r * q) for d, q in ((-.42, .4), (-.30, 1.1), (0, 1.5), (.30, 1.1), (.42, .4))]), o + n * (t - .014), a, b, .010, tex=.8) for k in np.arange(6) * np.pi / 3 + .52]; self.solid(mat, Point(*c).buffer(r * .42, 5), o + n * (t - .014), a, b, .016, tex=.8)
            for e in (-1, 1):
                p = smooth_path([(e * .03 * h, .30 * h), (e * .12 * h, .33 * h), (e * .17 * h, .42 * h), (e * .13 * h, .47 * h)], 5); self.solid(mat, shapely.LineString(p).buffer(.011 * h, 2).intersection(inner), o + n * (t - .014), a, b, .009, tex=.8)

    def petals(self, x, z, y, w, d, n=40, seed=0):
        g = np.random.default_rng(seed); n = n // 3 if LIGHT else n
        for i in range(n):
            p = A([x + g.uniform(-w, w) / 2, y + g.uniform(.003, .014), z + g.uniform(-d, d) / 2]); t = g.uniform(0, 6.3); s = g.uniform(.011, .02); a = A([np.cos(t), g.normal(0, .25), np.sin(t)]) * s; b = A([-np.sin(t), g.normal(0, .25), np.cos(t)]) * s * .8; self.quad(FLOWERS[int(g.choice(4, p=(.42, .26, .14, .18)))], p - a, p + b, p + a, p - b, both=False)

    def jug(self, x, y, z, s=1., turn=.6):
        """An earthenware kendi with a spout and an ear."""
        self.ring("Kendi", (x, y, z), [(0, 0), (0, .055 * s), (.012 * s, .06 * s), (.05 * s, .092 * s), (.10 * s, .105 * s), (.15 * s, .085 * s), (.185 * s, .045 * s), (.20 * s, .034 * s), (.26 * s, .032 * s), (.275 * s, .048 * s), (.29 * s, .050 * s), (.29 * s, .038 * s), (.22 * s, .024 * s)], .5, 12 if LIGHT else 28); d = A([np.sin(turn), 0, np.cos(turn)]); o = A([x, y, z])
        if not LIGHT: self.bent("Kendi", [o + d * .085 * s + UPv * .11 * s, o + d * .14 * s + UPv * .15 * s, o + d * .165 * s + UPv * .20 * s], .016 * s, 8, step=.03); self.bent("Kendi", [o - d * .035 * s + UPv * .25 * s, o - d * .10 * s + UPv * .23 * s, o - d * .115 * s + UPv * .17 * s, o - d * .09 * s + UPv * .13 * s], .010 * s, 6, step=.03)

    def tomb(self, x, z, y=0., w=1.0, l=2.2, mat="Batu", stones="gunungan", steps=((1, .10), (.82, .16), (.68, .30)), soil=True, seed=0, h=.62, jug=False, flowers=30):
        """A stepped grave lying along z, its stones at both ends. steps: (share of the width, height)."""
        g = np.random.default_rng(seed); y0 = y; self.block(x - w / 2, x + w / 2, z - l / 2, z + l / 2, y + sum(q[1] for q in steps))
        for i, (k, hh) in enumerate(steps):
            ww, ll = w * k, l - w * (1 - k); self.stoneblock("Lumut" if i == 0 and mat == "Batu" else mat, x - ww / 2, x + ww / 2, y, y + hh, z - ll / 2, z + ll / 2, .016, 1.2); y += hh
            if i == len(steps) - 1 and len(steps) > 1: self.stoneblock(mat, x - ww / 2 - .03, x + ww / 2 + .03, y - .05, y + .012, z - ll / 2 - .03, z + ll / 2 + .03, .014, 1.2); y += .012
        a, b = ww / 2 - .09, ll / 2 - .30
        if soil:
            for q in ((-a - .05, -a, -b - .05, b + .05), (a, a + .05, -b - .05, b + .05), (-a, a, -b - .05, -b), (-a, a, b, b + .05)): self.stoneblock(mat, x + q[0], x + q[1], y - .01, y + .045, z + q[2], z + q[3], .01, 1.2)
            self.sheet("Tanah", rect(-a, -b, a, b), (x, y + .020, z), X, -Z, .8); self.petals(x, z, y + .02, a * 1.7, b * 1.8, flowers, seed) if flowers else None
        for e in (-1, 1): self.stone(x, y - .01, z + e * (ll / 2 - .13), h, stones, "Nisan" if mat == "Batu" else mat, .085, face=e, lean=g.normal(0, .02))
        if jug: self.jug(x + .02, y + .02, z - b * .45, 1.05)
        return y

    def mound(self, x, z, y=0., w=.7, l=1.9, seed=0, stones="kayu", frame=True, h=.5):
        """Earth in a wooden or stone frame with plain markers."""
        g = np.random.default_rng(seed); m = "Kayu tua" if stones == "kayu" else "Batu"; t = .055
        if frame:
            for q in ((-w / 2, -w / 2 + t, -l / 2, l / 2), (w / 2 - t, w / 2, -l / 2, l / 2), (-w / 2 + t, w / 2 - t, -l / 2, -l / 2 + t), (-w / 2 + t, w / 2 - t, l / 2 - t, l / 2)): self.stoneblock(m, x + q[0], x + q[1], y - .02, y + .15, z + q[2], z + q[3], .012, .8)
        i, j = 9 if LIGHT else 15, 13 if LIGHT else 31; u, v = np.meshgrid(np.linspace(-1, 1, i), np.linspace(-1, 1, j)); bump = noise(64, (9, .02), (3, .012), seed=seed + 1)[:j, :i]; q = np.stack([x + u * (w / 2 - (t if frame else 0)), y + (.05 if frame else 0) + .19 * (1 - np.abs(u) ** 2.4) * (1 - np.abs(v) ** 5) + bump, z + v * (l / 2 - (t if frame else 0))], -1); m_ = skin(q, False); s_ = -1 if (A(m_[2])[:, 1]).mean() < 0 else 1; self.put("Tanah", turn_in(m_[0], A(m_[1])[:, ::s_], A(m_[2]) * s_, q.reshape(-1, 3)[:, [0, 2]] / .8))
        self.petals(x, z, y + .235, w * .22, l * .5, 14, seed)
        for e in (-1, 1): self.stone(x, y + .02, z + e * (l / 2 - .14), h, stones, m if stones == "kayu" else "Nisan", .05 if stones == "kayu" else .07, e, stones != "kayu", lean=g.normal(0, .05))
        self.block(x - w / 2, x + w / 2, z - l / 2, z + l / 2, y + .3); [self.tuft(x + e * w * .5, z + g.uniform(-.8, .8), y, 12, .16, .08) for e in (-1, 1, 1)]

    def ironfence(self, p, q, h=.62, y=0., mat="Besi", spear=True, pitch=.12):
        p, q = A([p[0], y, p[1]], float), A([q[0], y, q[1]], float); l = float(np.linalg.norm(q - p)); a = (q - p) / l; n = max(1, round(l / (pitch * (1.5 if LIGHT else 1))))
        for k in (.12, .80): self.rod(mat, p + UPv * h * k, q + UPv * h * k, .011, 4)
        for i in range(n):
            o = p + a * l * (i + .5) / n; self.rod(mat, o + UPv * h * .04, o + UPv * h * .93, .0075, 4)
            if spear and not LIGHT: self.turned(mat, o + UPv * h * .92, UPv, [(0, .006), (.018, .017), (.06, 0)], 4, sharp=10)
        lo, hi = np.minimum(p, q), np.maximum(p, q); self.block(lo[0] - .04, hi[0] + .04, lo[2] - .04, hi[2] + .04, y + h)

    def pier(self, x, z, y=0., h=.8, w=.20, mat="Batu", cap=.035, block=True):
        self.stoneblock(mat, x - w / 2, x + w / 2, y, y + h, z - w / 2, z + w / 2, .012, 1.2); self.stoneblock(mat, x - w / 2 - cap, x + w / 2 + cap, y + h, y + h + .06, z - w / 2 - cap, z + w / 2 + cap, .012, 1.2); self.taper(mat, x, z, y + h + .055, y + h + .13, w * .95, w * .95, .02, .02, 1.2)
        if block: self.block(x - w / 2, x + w / 2, z - w / 2, z + w / 2, y + h)

    def shelter(self, x, z, y, w, d, eaves, ridge, over=.34, mat="Kayu", posts=.055, row=.22, along="z"):
        """A tiled gable roof on four posts, the ridge along z."""
        for sx in (-1, 1):
            for sz in (-1, 1):
                px, pz = x + sx * w / 2, z + sz * d / 2; self.plank(px - posts, px + posts, y, eaves + .02, pz - posts, pz + posts, mat=mat, tex=.6); self.taper("Batu", px, pz, y, y + .17, .24, .24, .17, .17); self.block(px - .1, px + .1, pz - .1, pz + .1, eaves)
                for v in (A([0, 0, -sz * .42]), A([-sx * .42, 0, 0])): self.rod(mat, (px, eaves - .42, pz), A([px, eaves - .02, pz]) + v, .032, 4)
            self.plank(x + sx * w / 2 - .05, x + sx * w / 2 + .05, eaves - .02, eaves + .09, z - d / 2 - over * .8, z + d / 2 + over * .8, "z", mat, tex=.6)
        for sz in (-1, 1): self.plank(x - w / 2, x + w / 2, eaves - .02, eaves + .09, z + sz * d / 2 - .045, z + sz * d / 2 + .045, "x", mat, tex=.6); self.plank(x - .045, x + .045, eaves + .09, ridge - .06, z + sz * d / 2 - .04, z + sz * d / 2 + .04, "y", mat, tex=.6)
        k = (ridge - eaves - .08) / (w / 2); e = w / 2 + over; ye = ridge - k * e; z0, z1 = z - d / 2 - over, z + d / 2 + over
        self.slope([(x + e, ye, z1), (x + e, ye, z0), (x, ridge, z0), (x, ridge, z1)], row, .03, tex=row * 4); self.slope([(x - e, ye, z0), (x - e, ye, z1), (x, ridge, z1), (x, ridge, z0)], row, .03, tex=row * 4); self.ridge((x, ridge + .03, z0 - .02), (x, ridge + .03, z1 + .02), .08)
        u = .035; self.quad(mat, (x + e, ye - u, z0), (x + e, ye - u, z1), (x, ridge - u, z1), (x, ridge - u, z0), .6); self.quad(mat, (x - e, ye - u, z1), (x - e, ye - u, z0), (x, ridge - u, z0), (x, ridge - u, z1), .6)
        for zz, n in ((z0, -1), (z1, 1)):
            for s in (-1, 1): self.barge((x + s * e, ye, zz), (x, ridge, zz), (0, 0, n), .10, mat)
        for i in range(int((z1 - z0) / .55) + 1):                    # rafters
            zz = z0 + .06 + i * (z1 - z0 - .12) / int((z1 - z0) / .55)
            for s in (-1, 1): self.rod(mat, (x + s * e, ye - .06, zz), (x, ridge - .06, zz), .026, 4)

    def mausoleum(self, x, z, y, w=2.5, d=2.5, h=2.35, node="Pintu cungkup", inside=True):
        """A plastered tomb house with an arched iron door and barred windows, its front along +z."""
        x0, x1, z0, z1 = x - w / 2, x + w / 2, z - d / 2, z + d / 2; t = .16; self.fl = y; dw, dh, ah = .44, 1.42, .44; arc = np.linspace(0, np.pi, 9 if LIGHT else 17)
        arch = lambda c, hw, y0, ys: Polygon([(c - hw, y0), (c + hw, y0), *[(c + hw * np.cos(k), ys + hw * np.sin(k)) for k in arc]])
        for o, a, l, hole in (((x0, y, z1), R, w, arch(w / 2, dw, 0, dh)), ((x1, y, z1), B, d, arch(d / 2, .24, .95, 1.42)), ((x1, y, z0), L, w, None), ((x0, y, z0), F, d, arch(d / 2, .24, .95, 1.42))):
            o, a = A(o, float), A(a, float); n = np.cross(a, UPv); s = rect(0, 0, l, h); s = s.difference(hole) if hole else s; self.sheet("Dinding", s, o, a, UPv, h * 1.02); self.sheet("Gelap", affinity.translate(affinity.scale(s.intersection(rect(t, 0, l - t, h)), -1, 1, origin=(0, 0)), l, 0), o + a * l - n * t, -a, UPv, 1.6)
            if hole:
                c = A(hole.exterior.coords)[::-1] if hole.exterior.is_ccw else A(hole.exterior.coords)
                for p, q in zip(c[:-1], c[1:]):
                    if max(p[1], q[1]) > .01: self.quad("Dinding", o + a * p[0] + UPv * p[1], o + a * p[0] + UPv * p[1] - n * t, o + a * q[0] + UPv * q[1] - n * t, o + a * q[0] + UPv * q[1], h)
                big = hole.buffer(.10, join_style=2); trim = big.difference(hole).intersection(rect(0, .0, l, h)); self.solid("Dinding", trim, o, a, UPv, .045, tex=h)
                if l == d and hole.bounds[1] > .5 or hole.bounds[1] > .5:
                    b0, _, b1, b3 = hole.bounds; [self.rod("Besi", o + a * k - n * .08 + UPv * .95, o + a * k - n * .08 + UPv * (1.42 + np.sqrt(max(0, .24 ** 2 - (k - l / 2) ** 2))), .010, 5) for k in np.linspace(b0 + .08, b1 - .08, 5)]; [self.rod("Besi", o + a * b0 - n * .08 + UPv * v, o + a * b1 - n * .08 + UPv * v, .010, 4) for v in (1.1, 1.42)]
        for y0, y1, k in ((0, .16, .05), (h - .32, h - .24, .05), (h - .12, h, .10), (h, h + .12, .16)): [self.stoneblock("Lumut" if y1 < .3 else "Batu", *q, .012, 1.3) for q in (((x0 - k, x1 + k, y + y0, y + y1, z0 - k, z1 + k),) if y1 > h - .2 else ((x0 - k, x + -dw - .12 if y0 < .3 else x1 + k, y + y0, y + y1, z1 - .01, z1 + k), *(((x + dw + .12, x1 + k, y + y0, y + y1, z1 - .01, z1 + k),) if y0 < .3 else ()), (x0 - k, x1 + k, y + y0, y + y1, z0 - k, z0 + .01), (x0 - k, x0 + .01, y + y0, y + y1, z0, z1), (x1 - .01, x1 + k, y + y0, y + y1, z0, z1)))]
        top = y + h + .12
        for q in ((x0 - .16, x1 + .16, z1 + .02, z1 + .16), (x0 - .16, x1 + .16, z0 - .16, z0 - .02), (x0 - .16, x0 - .02, z0 - .02, z1 + .02), (x1 + .02, x1 + .16, z0 - .02, z1 + .02)): self.stoneblock("Batu", q[0], q[1], top - .01, top + .10, q[2], q[3], .012, 1.3)
        self.sheet("Lumut", rect(x0, z0, x1, z1), (0, top + .004, 0), X, -Z, 1.5) if False else self.sheet("Lumut", rect(0, 0, w, d), (x0, top + .004, z1), X, -Z, 1.5)
        for s in (-1, 1):                                            # vents at the back
            for i in range(2): self.solid("Gelap", rect(-.16, -.045, .16, .045), (x + s * .55, y + h - .48 - i * .14, z0 + .002), L, UPv, .004, tex=1.)
        self.pivot(node, (x - dw + .02, y, z1 - .10), openAngle=-1.75); zz = z1 - .10; g_ = lambda *q: self.rod("Besi", *q, node=node); y_ = lambda k: dh + np.sqrt(max(0, (dw - .03) ** 2 - k ** 2)); n = 7 if LIGHT else 10       # iron door
        for i in range(n + 1): k = -(dw - .03) + 2 * (dw - .03) * i / n; g_((x + k, y + .04, zz), (x + k, y + max(dh + .01, y_(k)), zz), .014 if i in (0, n) else .009, 5)
        for v in (.05, .72, .80, 1.42): g_((x - dw + .03, y + v, zz), (x + dw - .03, y + v, zz), .013, 4)
        self.bent("Besi", [(x + (dw - .03) * np.cos(k), y + dh + (dw - .03) * np.sin(k), zz) for k in arc], .014, 5, node, step=.1); self.quad("Besi", (x - dw + .04, y + .06, zz), (x + dw - .04, y + .06, zz), (x + dw - .04, y + .72, zz), (x - dw + .04, y + .72, zz), node=node, both=True); self.soft("Karat", (x + dw - .10, y + .80, zz + .02), (.07, .09, .03), .008, node=node)
        for q in ((x0, x0 + t, z0, z1), (x1 - t, x1, z0, z1), (x0, x1, z0, z0 + t), (x0, x - dw, z1 - t, z1), (x + dw, x1, z1 - t, z1)): self.block(*q, y + h)
        self.block(x0, x1, z0, z1, top + .1, y + h - .1); self.info["shut"] = [[round(v, 3) for v in (x - dw, x + dw, z1 - .14, z1 - .06, y + dh)]]; self.sheet("Gelap", rect(0, 0, w - 2 * t, d - 2 * t), (x0 + t, y + .004, z1 - t), X, -Z, 1.6); self.sheet("Gelap", rect(0, 0, w - 2 * t, d - 2 * t), (x0 + t, y + h - .02, z0 + t), X, Z, 1.6)

    def bench(self, x, z, y=0., l=1.5, face=1):
        """A wooden bench whose sitters look along z (face 1 or -1)."""
        q = lambda a, b: sorted((z + a * face, z + b * face)); P = lambda x0, x1, y0, y1, a, b, k="x": self.plank(x0, x1, y + y0, y + y1, *q(a, b), k, "Kayu tua", tex=.6)
        [P(x - l / 2, x + l / 2, .42, .455, a, a + .105) for a in (-.20, -.08, .04, .16)]; [P(x - l / 2, x + l / 2, v, v + .10, -.30, -.27) for v in (.60, .76)]
        for s in (-1, 1): u = x + s * (l / 2 - .10); P(u - .03, u + .03, 0, .88, -.27, -.21, "y"); P(u - .03, u + .03, 0, .62, .18, .24, "y"); P(u - .03, u + .03, .36, .42, -.22, .24, "z"); P(u - .035, u + .035, .62, .655, -.24, .27, "z")
        self.block(x - l / 2, x + l / 2, *q(-.3, .26), y + .46); self.info.setdefault("seats", []).extend([round(x + d, 3), y, round(z + .02 * face, 3), 0. if face > 0 else 3.142] for d in (-.36, .36))

    def gateway(self, x, z, y=0., half=1.05, h=2.75, words="MAKAM UMUM KAMPUNG"):
        """Two stout piers, a beam with a name on it, and a double iron gate that swings in. Faces +z."""
        for s in (-1, 1):
            c = x + s * (half + .24); self.stoneblock("Lumut", c - .27, c + .27, y, y + .30, z - .27, z + .27, .02, 1.3); self.stoneblock("Batu", c - .23, c + .23, y + .28, y + h - .35, z - .23, z + .23, .018, 1.3); self.stoneblock("Batu", c - .29, c + .29, y + h - .36, y + h - .26, z - .29, z + .29, .014, 1.3); self.stoneblock("Batu", c - .24, c + .24, y + h - .27, y + h + .10, z - .24, z + .24, .014, 1.3); self.stoneblock("Batu", c - .31, c + .31, y + h + .09, y + h + .17, z - .31, z + .31, .014, 1.3); self.taper("Lumut", c, z, y + h + .165, y + h + .40, .56, .56, .06, .06, 1.3); self.block(c - .27, c + .27, z - .27, z + .27, y + h)
            self.pivot("GateL" if s < 0 else "GateR", (x + s * half, y, z), openAngle=1.5 if s < 0 else -1.5); n_ = "GateL" if s < 0 else "GateR"; e = lambda u: x + s * u; hh = lambda u: y + 1.45 + .32 * (1 - u / half) ** 1.5 * 1.0; m = 6 if LIGHT else 9
            for i in range(m + 1): u = .02 + (half - .06) * i / m; self.rod("Besi", (e(u), y + .08, z), (e(u), hh(u), z), .017 if i in (0, m) else .010, 5, n_); (not LIGHT) and self.turned("Besi", (e(u), hh(u) - .01, z), UPv, [(0, .008), (.02, .020), (.085, 0)], 4, n_, sharp=10)
            [self.rod("Besi", (e(.02), y + v, z), (e(half - .04), y + v, z), .015, 4, n_) for v in (.10, .55, 1.30)]; self.soft("Karat", (e(.09), y + .95, z + .025), (.08, .13, .025), .008, node=n_)
        self.stoneblock("Batu", x - half - .02, x + half + .02, y + h - .55, y + h - .02, z - .11, z + .11, .015, 1.3); W, G = 1100, 200; im = weathered((166, 162, 150), .12, .5, 2, 51, W).crop((0, 200, W, 200 + G)); q = ImageDraw.Draw(im); s_ = 96
        while f_(s_, BOLD).getlength(words) > W * .90: s_ -= 2
        q.text((W / 2 + 2, G / 2 + 3), words, (236, 232, 220), f_(s_, BOLD), "mm"); q.text((W / 2, G / 2), words, (52, 48, 42), f_(s_, BOLD), "mm"); w = 2 * half - .16
        [self.print_("Papan nama", im, A([x, y + h - .285, z]) + A(d) * .113 - A(a) * w / 2 - UPv * w * G / W / 2, a, w, w * G / W, rough=.9) if i == 0 else self.quad("Batu", *((A([x, y + h - .285, z]) + A(d) * .112 + A(a) * u + UPv * v) for u, v in ((-w / 2, -.17), (w / 2, -.17), (w / 2, .17), (-w / 2, .17)))) for i, (a, d) in enumerate(((R, F), (L, B)))]
        self.info.setdefault("shut", []).append([round(v, 3) for v in (x - half, x + half, z - .06, z + .06, y + 1.7)])

    def fenced(self, p, q, y=0., low=.42, h=1.25, step=2.4, ends=(True, True)):
        """A low wall with iron spears between piers."""
        p, q = A(p, float), A(q, float); l = np.linalg.norm(q - p); u = (q - p) / l; n = max(1, round(l / step))
        for i in range(n + 1):
            c = p + u * l * i / n
            if (i or ends[0]) and (i < n or ends[1]): self.pier(*c, y, h, .24)
            if i < n:
                a, b = p + u * l * i / n, p + u * l * (i + 1) / n; lo, hi = np.minimum(a, b), np.maximum(a, b); self.stoneblock("Lumut" if i % 2 else "Batu", lo[0] - .07, hi[0] + .07, y, y + low, lo[1] - .07, hi[1] + .07, .012, 1.4); self.ironfence(a + u * .12, b - u * .12, h - low - .02, y + low - .02)

    def solidwall_(self, p, q, y=0., h=1.15, step=2.9, seed=0, ends=(True, True)):
        """A plastered wall, here and there down to the brick, between piers."""
        g = np.random.default_rng(seed); p, q = A(p, float), A(q, float); l = np.linalg.norm(q - p); u = (q - p) / l; n = max(1, round(l / step)); a = A([u[0], 0, u[1]])
        for i in range(n + 1):
            c = p + u * l * i / n
            if (i or ends[0]) and (i < n or ends[1]): self.pier(*c, y, h + .06, .26)
        for sg in (1, -1):
            d = a * sg; m = np.cross(d, UPv); o = A([p[0], y, p[1]]) + m * .08 + (a * l if sg < 0 else 0); self.sheet("Dinding", rect(0, 0, l, h), o, d, UPv, 2.6)
            for i in range(int(l / 2.2)):
                c = A([g.uniform(.5, l - .5), g.choice([.12, h - .1, h * .5])]); k = np.linspace(0, 2 * np.pi, 26)[:-1]; e = 1 + .22 * np.sin(2 * k + g.uniform(0, 6)) + .16 * np.sin(3 * k + g.uniform(0, 6)) + g.normal(0, .06, 25); s = Polygon(np.stack([c[0] + .42 * e * np.cos(k), c[1] + .20 * e * np.sin(k)], 1)).buffer(0).intersection(rect(.1, .0, l - .1, h - .001)); [self.sheet("Bata", v, o + m * .006, d, UPv, 3.2) for v in getattr(s, "geoms", [s]) if v.area > .01]
        lo, hi = np.minimum(p, q), np.maximum(p, q); self.stoneblock("Lumut", lo[0] - .12, hi[0] + .12, y + h - .01, y + h + .07, lo[1] - .12, hi[1] + .12, .015, 1.4); self.block(lo[0] - .1, hi[0] + .1, lo[1] - .1, hi[1] + .1, y + h)

    def frangipani(self, x, z, y=0., h=2.6, seed=0, shade=False):
        """Kamboja: forked grey limbs, leaves and white flowers only at their ends."""
        g = np.random.default_rng(seed); tips = []
        if "Kulit" not in self.B.mats:
            self.M("Kulit", image=image((146, 138, 124), noise(256, (20, .10), (3, .07), seed=5)), rough=.95); self.M("Daun kamboja", image=image((86, 124, 60), noise(256, (30, .12), (3, .05), seed=31)), rough=.5, double=True); self.M("Mahkota", (.86, .84, .76), .7, double=True); self.M("Putik", (.85, .55, .08), .7, double=True); self.quiet += ["Daun kamboja", "Mahkota", "Putik"]
        def grow(p, d, l, r, k):
            m = p + d * l * .5 + g.normal(0, .04, 3) * l; e = p + d * l; self.root([p, m, e], r, r * .74, "Kulit", 8 if r > .06 else 5)
            if k == 0: tips.append((e, d)); return
            t0 = g.uniform(0, 6.3)
            for i in range(3 if k > 1 or g.random() < .5 else 2): t = t0 + i * 2.1 + g.normal(0, .3); u = A([np.cos(t), 0, np.sin(t)]); q = unit((d * .55 + u * .62 + UPv * .42)[None])[0]; grow(e, q, l * g.uniform(.62, .80), r * .72, k - 1)
        grow(A([x, y - .05, z]), unit(A([[g.normal(0, .05), 1, g.normal(0, .05)]]))[0], h * .34, h * .045, 4 if shade else 3); L, D, FL, CE = [], [], [], []
        for e, d in tips:
            for i in range((14 if LIGHT else 34) if shade else 9 if LIGHT else 15): t = i * 2.4; u = A([np.cos(t), g.uniform(-.1, .75), np.sin(t)]); L.append(e + d * g.uniform(-.06, .03) + (g.normal(0, .16, 3) * h * .30 if shade else 0)); D.append(u + d * .3)
            for _ in range(0 if shade else int(g.integers(2, 5)) if not LIGHT else 2):
                c = e + d * .10 + A([*g.normal(0, .055, 1), g.uniform(.05, .14), *g.normal(0, .055, 1)]); n = unit((d + UPv * .6 + g.normal(0, .5, 3))[None])[0]; a = unit(np.cross(n, [.3, .2, 1])[None])[0]; b = np.cross(n, a)
                for k in range(5):
                    t = k * 1.2566; u = a * np.cos(t) + b * np.sin(t); v = a * np.cos(t + .75) + b * np.sin(t + .75); FL.append((c, c + u * .040 + n * .012, c + (u + v) * .042 + n * .016, c + v * .022 + n * .010))
                CE.append((c + n * .004, a, b, n))
        L, D = A(L), unit(A(D)); m = len(L); s = h * (.075 if shade else .13) * g.uniform(.75, 1.15, m) * (1.2 if LIGHT else 1); w = unit(np.cross(D, UPv) + 1e-6); P, N, T, U = [], [], [], []
        for t, k in ((0, .0), (.30, .13), (.68, .17), (1, 0)):
            for e in ((-1, 1) if k else (0,)): P.append(L + D * (s * t)[:, None] - UPv * (s * .30 * t * t)[:, None] + w * (s * k * e)[:, None]); N.append(unit(UPv + D * .3 + w * .3 * e))
        P, N = np.stack(P, 1).reshape(-1, 3), np.stack(N, 1).reshape(-1, 3); T = (A([(0, 2, 1), (1, 2, 4), (1, 4, 3), (3, 4, 5)])[None] + np.arange(m)[:, None, None] * 6).reshape(-1, 3); c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = np.where(((c * N[T[:, 0]]).sum(1) < 0)[:, None], T[:, ::-1], T); self.put("Daun kamboja", turn_in(P, T, N, np.tile([(.5, 0), (0, .3), (1, .3), (0, .7), (1, .7), (.5, 1)], (m, 1))))
        for q in FL: self.quad("Mahkota", *q)
        for c, a, b, n in CE: self.quad("Putik", c - a * .010 + n * .012, c - b * .010 + n * .012, c + a * .010 + n * .012, c + b * .010 + n * .012)
        self.block(x - .12, x + .12, z - .12, z + .12, y + 1.6)


def solo():
    H = Grave(dict(klasik=3, beratap=5, cungkup=8).get(KIND, 11)); size, stand, use = None, (0, 0, 2.6), None
    if KIND == "klasik":
        y = H.tomb(0, 0, 0, 1.5, 2.7, steps=((1, .10), (.76, .20), (.60, .30)), h=.68, seed=2, jug=True, flowers=80); [H.tuft(a, b, 0, 14, .14, .08) for a, b in ((-.76, .9), (.77, -.6), (.5, 1.37), (-.4, -1.37), (.76, 1.0))]; size = (1.5, 1.35, 2.7)
    elif KIND == "beratap":
        w, d = 2.5, 3.1; H.stoneblock("Batu", -w / 2, w / 2, 0, .16, -d / 2, d / 2, .025, 1.6); H.floor(-w / 2, w / 2, -d / 2, d / 2, .16); H.stoneblock("Lumut", -.45, .45, 0, .08, d / 2, d / 2 + .34, .02, 1.2); H.floor(-.45, .45, d / 2, d / 2 + .34, .08); H.tomb(0, -.05, .16, 1.0, 2.1, steps=((1, .08), (.78, .20), (.62, .16)), h=.46, seed=4, jug=True, flowers=50); H.shelter(0, 0, .16, 2.05, 2.65, 2.02, 2.72)
        M = H.M; a, b = 1.02, 1.32
        def rail(p, q):
            p, q = A([p[0], .16, p[1]]), A([q[0], .16, q[1]]); l = np.linalg.norm(q - p); u = (q - p) / l; [H.rod("Karat", p + UPv * k, q + UPv * k, .014, 5) for k in (.10, .60, .74)]; n = max(2, round(l / (.2 if LIGHT else .12)))
            for i in range(n):
                o = p + u * l * (i + .5) / n; H.rod("Karat", o + UPv * .10, o + UPv * .60, .008, 4)
                if not LIGHT: t = np.linspace(0, 2 * np.pi, 9); H.bent("Karat", [o + UPv * (.67 + .05 * np.sin(k)) + u * .045 * np.cos(k) for k in t], .005, 4, step=.1)
            lo, hi = np.minimum(p, q), np.maximum(p, q); H.block(lo[0] - .04, hi[0] + .04, lo[2] - .04, hi[2] + .04, .9)
        rail((-a, -b), (a, -b)); rail((-a, -b), (-a, b)); rail((a, -b), (a, b)); rail((-a, b), (-.42, b)); rail((.42, b), (a, b))
        for s in (-1, 1): H.pivot("DoorL" if s < 0 else "DoorR", (s * .42, .16, b), openAngle=s * -1.6 * -1 if s < 0 else 1.6 * -1 * -1); H.info.setdefault("shut", []).append([min(0, s * .42), max(0, s * .42), b - .04, b + .04, .9]); [H.rod("Karat", (s * .42, .16 + k, b), (s * .02, .16 + k, b), .014, 5, "DoorL" if s < 0 else "DoorR") for k in (.10, .60, .74)]; [H.rod("Karat", (s * u, .26, b), (s * u, .90, b), .008 if 0 < i < 4 else .014, 4, "DoorL" if s < 0 else "DoorR") for i, u in enumerate(np.linspace(.02, .42, 5))]
        [H.tuft(x, z, 0, 16, .2, .1) for x, z in ((-1.3, 1.2), (1.3, .4), (-1.28, -1.0), (.8, -1.6), (1.3, -1.4), (-.8, 1.6))]; size, use = (2.8, 2.8, 3.8), dict(on="Buka pagar", off="Tutup pagar"); stand = (0, 0, 2.7)
    elif KIND == "cungkup":
        w, d = 3.7, 4.3; H.stoneblock("Batu", -w / 2, w / 2, 0, .18, -d / 2, d / 2, .03, 1.7); H.floor(-w / 2, w / 2, -d / 2, d / 2, .18); H.stoneblock("Lumut", -.55, .55, 0, .09, d / 2, d / 2 + .36, .02, 1.2); H.floor(-.55, .55, d / 2, d / 2 + .36, .09); H.mausoleum(0, -.45, .18); H.tomb(0, -.55, .18, .95, 1.75, "Putih", steps=((1, .10), (.80, .30)), h=.42, seed=5, flowers=30)
        a, b = w / 2 - .14, d / 2 - .14; P = [(-a, -b), (a, -b), (a, b), (-a, b), (-a, 0), (a, 0), (-.60, b), (.60, b), (0, -b)]; [H.pier(x, z, .18, .74) for x, z in P]
        for p, q in (((-a, -b), (0, -b)), ((0, -b), (a, -b)), ((-a, -b), (-a, 0)), ((-a, 0), (-a, b)), ((a, -b), (a, 0)), ((a, 0), (a, b)), ((-a, b), (-.6, b)), ((.6, b), (a, b))): p, q = A(p), A(q); u = (q - p) / np.linalg.norm(q - p) * .10; H.ironfence(p + u, q - u, .66, .18)
        [H.tuft(x, z, 0, 18, .22, .12) for x, z in ((-1.9, 1.5), (1.9, .4), (-1.88, -1.0), (1.2, -2.2), (1.9, -1.8), (-.9, 2.22), (1.1, 2.2))]; H.creeper((1.25, .18, .8), B, [(1.9, 0), (1.8, .8), (2.0, 1.5), (1.7, 2.2)], 5, .012, .08, 22, 3); size, use = (3.7, 2.85, 4.7), dict(on="Buka pintu", off="Tutup pintu"); stand = (0, 0, 2.9)
    elif KIND == "kijing-semen": H.tomb(0, 0, 0, .95, 2.1, steps=((1, .12), (.80, .22)), h=.50, stones="bulat", seed=7, flowers=26); [H.tuft(a, b, 0, 12, .14, .08) for a, b in ((-.5, .6), (.5, -.7), (.3, 1.07))]; size = (.95, .9, 2.1)
    elif KIND == "kijing-putih": H.tomb(0, 0, 0, .90, 2.0, "Putih", steps=((1, .10), (.84, .16)), h=.52, stones="polos", seed=9, flowers=40); size = (.9, .8, 2.)
    else: H.mound(0, 0, 0, .75, 2.0, 3); size = (.8, .55, 2.)
    H.finish(sys.argv[1], ("makam-" if KIND in ("klasik", "beratap", "cungkup") else "") + KIND, size, stand, kind="building" if use else "furniture", reach=.7, **(dict(use=use) if use else {}))


def complex_():
    """The whole cemetery: 17 by 13 metres, its gate towards +z."""
    H = Grave(23); H.coarse = .6; M = H.M; W, D = 8.6, 6.6; M("Biru tua", image=weathered((66, 112, 142), 0, .5, 0, 8, 256), rough=.8)
    n = 1024; y, x = np.mgrid[:n, :n] / n; grass_ = np.asarray(image((98, 112, 62), noise(n, (60, .10), (12, .10), (2, .12), (1, .10), seed=8)), float); soil = np.asarray(image((142, 118, 86), noise(n, (40, .08), (5, .08), (1, .08), seed=9)), float); u, v = (x - .5) * 2 * W, (.5 - y) * -2 * D; wob = noise(n, (30, .22), (8, .10), seed=4)
    path = np.minimum.reduce([np.where(v > -1.2, np.abs(u + 3.4) - .85, 9), np.where(np.abs(u) < 7.4, np.abs(v - .55) - .80, 9), np.where((v < .6) & (v > -5), np.abs(u - .6 + .0 * v) - .75, 9)]); k = np.clip(.5 - (path + wob) / .35, 0, 1); k = np.maximum(k, np.clip(noise(n, (34, 1), (9, .5), seed=12) - 1.5, 0, .55)); M("Tanah makam", image=Image.fromarray((grass_ * (1 - k[..., None]) + soil * k[..., None]).clip(0, 255).astype(np.uint8)), rough=1); H.quiet += ["Tanah makam"]
    p = lambda a, b: (a, .03, b); H.put("Tanah makam", turn_in([p(-W, D), p(W, D), p(W, -D), p(-W, -D)], [(0, 1, 2), (0, 2, 3)], np.tile(UPv, (4, 1)), [(0, 0), (1, 0), (1, 1), (0, 1)])); [H.quad("Tanah", *q, 1.) for q in (((-W, -.02, D), (W, -.02, D), (W, .03, D), (-W, .03, D)), ((W, -.02, D), (W, -.02, -D), (W, .03, -D), (W, .03, D)), ((-W, -.02, -D), (-W, -.02, D), (-W, .03, D), (-W, .03, -D)))]; H.floor(-W, W, -D, D, .03); y0 = .03; a, b = W - .3, D - .3; gx = -3.4
    H.gateway(gx, b, y0); H.fenced((-a, b), (gx - 1.56, b), y0, ends=(True, False)); H.fenced((gx + 1.56, b), (a, b), y0, ends=(False, True)); H.fenced((-a, b), (-a, -b), y0, ends=(False, True)); H.solidwall_((-a, -b), (a, -b), y0, seed=3, ends=(False, True)); H.solidwall_((a, -b), (a, b), y0, seed=6, ends=(False, False))
    # graves in rows, each row its own mix; heads to the back wall
    g = np.random.default_rng(6); kinds = [dict(steps=((1, .10), (.80, .18), (.64, .16)), h=.50), dict(steps=((1, .12), (.80, .20)), h=.48, stones="bulat"), dict(mat="Putih", steps=((1, .10), (.84, .16)), h=.50, stones="polos"), None, dict(steps=((1, .14),), h=.52)]
    places = [(-1.15, 3.55), (.15, 3.60), (1.45, 3.5), (2.75, 3.6), (4.05, 3.5), (2.35, -2.35), (3.65, -2.4), (4.95, -2.3), (6.25, -2.4), (2.35, -4.85), (3.65, -4.9), (4.95, -4.8), (6.25, -4.9), (-6.9, 3.6), (-5.7, 3.5), (-7.2, -2.0)]
    for i, (gx_, gz) in enumerate(places):
        kd = kinds[(i * 2 + i // 5) % 5]; j = g.uniform(-.06, .06, 2)
        H.mound(gx_ + j[0], gz + j[1], y0, .75, 1.9, i) if kd is None else H.tomb(gx_ + j[0], gz + j[1], y0, .92, 2.0, seed=i, jug=i in (2, 9), flowers=0 if LIGHT else 16, **kd)
        [H.tuft(gx_ + s * .52, gz + g.uniform(-.9, .9), y0, 12, .18, .10) for s in (-1, 1)]
    cx, cz = -5.2, -4.0; H.stoneblock("Batu", cx - 1.35, cx + 1.35, 0, .16, cz - 1.6, cz + 1.6, .025, 1.6); H.floor(cx - 1.35, cx + 1.35, cz - 1.6, cz + 1.6, .16); H.shelter(cx, cz, .16, 2.2, 2.7, 2.05, 2.78, mat="Biru tua"); H.tomb(cx, cz, .16, .95, 1.95, "Putih", steps=((1, .08), (.82, .18)), h=.44, seed=40, flowers=0 if LIGHT else 30)
    H.stoneblock("Batu", -1.35 - .65, 1.35 - .65 + .0, 0, .14, -5.75, -3.0, .03, 1.7); H.floor(-2.0, .70, -5.75, -3.0, .14); H.stoneblock("Lumut", -1.15, -.15, 0, .08, -3.0, -2.70, .02, 1.2); H.mausoleum(-.65, -4.45, .14, 2.2, 2.2, 2.25); H.tomb(-.65, -4.55, .14, .85, 1.6, "Putih", steps=((1, .10), (.80, .26)), h=.40, seed=41, flowers=0)
    # water: a small well with a hand pump, and jars to carry it in
    M("Pompa", image=weathered((62, 88, 80), 0, .7, 0, 11, 256), rough=.5, metal=.35); M("Seng", image=weathered((120, 134, 146), 0, .5, 0, 9, 256), rough=.45, metal=.5); wx, wz = 6.9, 1.9; sg = 16 if LIGHT else 36; H.ring("Lumut", (wx, y0, wz), [(0, .48), (.02, .47), (.14, .455)], 1.1, sg); H.ring("Batu", (wx, y0, wz), [(.14, .455), (.52, .45), (.52, .48), (.60, .48), (.61, .46), (.61, .35), (.60, .34)], 1.1, sg); H.ring("Gelap", (wx, y0, wz), [(.60, .34), (.05, .34)], 1.1, sg); H.ring("Air", (wx, y0 + .40, wz), [(0, .34), (0, 0)], 1., 20); H.block(wx - .42, wx + .42, wz - .42, wz + .42, .62)
    b_ = A([wx + .10, y0, wz - .66]); H.ring("Pompa", b_, [(0, 0), (0, .10), (.03, .05), (.62, .045), (.63, .075), (.66, .075), (.90, .07), (.91, .09), (.94, .09), (.97, .05), (1.02, .02), (1.02, 0)], .5, 12 if LIGHT else 24); H.bent("Pompa", [b_ + A([0, .78, .05]), b_ + A([0, .80, .22]), b_ + A([0, .74, .32]), b_ + A([0, .66, .33])], .028, 8, step=.03); H.bent("Pompa", [b_ + A([0, 1.02, 0]), b_ + A([0, 1.08, -.10]), b_ + A([0, 1.02, -.26]), b_ + A([0, .80, -.34]), b_ + A([0, .62, -.36])], .014, 7, step=.04); H.bucket((wx - .62, y0, wz + .25), .14, .26, "Seng", metal=True, water=.7, lean=1.2); H.puddle(wx - .4, wz + .5, y0, .5, .3, 5)
    for i, (jx, jz, s) in enumerate(((5.95, 1.45, 1.), (5.6, 1.85, .72))): H.ring("Kendi", (jx, y0, jz), [(0, 0), (0, .13 * s), (.10 * s, .20 * s), (.26 * s, .245 * s), (.40 * s, .20 * s), (.48 * s, .13 * s), (.53 * s, .155 * s), (.56 * s, .155 * s), (.55 * s, .125 * s), (.40 * s, .10 * s)], .6, sg); H.block(jx - .2, jx + .2, jz - .2, jz + .2, .5)
    H.bench(3.2, 1.75, y0, 1.5, -1); H.bench(.6, 1.75, y0, 1.5, -1); H.frangipani(-7.2, 1.2, y0, 3.0, 3); H.frangipani(5.4, 3.9, y0, 2.9, 8); H.frangipani(1.1, -5.6, y0, 2.6, 12)
    H.frangipani(7.3, -.6, y0, 4.6, 21, shade=True); H.frangipani(-7.4, -5.4, y0, 4.8, 25, shade=True)
    for _ in range(46):
        q = g.uniform((-a + .3, -b + .3), (a - .3, b - .3)); c = np.abs(q) / (a, b)
        if c.max() > .90 or g.random() < .3: H.tuft(q[0], q[1], y0, 16, .24, .16)
    size = (2 * W, 3.7, 2 * D); H.finish(sys.argv[1], KIND, size, (gx, 0, D + 1.6), kind="building", reach=1.1, use=dict(on="Buka gerbang", off="Tutup gerbang"))


def single():
    H = Grave(9)
    if KIND == "pohon-kamboja": H.frangipani(0, 0, 0, 3.0, 3); [H.tuft(np.cos(t) * .25, np.sin(t) * .25, 0, 14, .18, .1) for t in range(4)]; H.finish(sys.argv[1], KIND, (2.6, 3.0, 2.6), (0, 0, 2.4), kind="furniture", reach=.8)
    else:
        H.gateway(0, 0, 0); H.fenced((-4.0, 0), (-1.56, 0), ends=(True, False)); H.fenced((1.56, 0), (4.0, 0), ends=(False, True)); [H.tuft(x, .3, 0, 16, .2, .1) for x in (-3.8, -2.6, -1.6, 1.7, 2.9, 3.9)]; H.finish(sys.argv[1], KIND, (8.4, 3.2, .7), (0, 0, 2.6), kind="building", reach=.8, use=dict(on="Buka gerbang", off="Tutup gerbang"))


if __name__ == "__main__":
    {"kuburan-kampung": complex_, "pohon-kamboja": single, "gapura-makam": single}.get(KIND, solo)()
