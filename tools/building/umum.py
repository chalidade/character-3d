"""What schools, clinics and village offices share: two-tone walls, louvres, tiled gable roofs, a flagpole, notice boards, planters, classroom furniture."""
from build import roof_tiles
from barang import *

FLAG = Image.fromarray(np.repeat(np.repeat(np.array([[[200, 24, 34]], [[240, 240, 240]]], np.uint8), 32, 0), 64, 1))


def two_tone(top, low, at, tall, n=768, seed=2, line=None):
    """Old plaster painted in two colours: `low` up to the height `at`. The picture is `tall` metres high and wide; use tex=tall with y counted from the ground."""
    a, b = (np.asarray(stained(c, s, n, amount=.35)).copy() for c, s in ((top, seed), (low, seed + 5))); k = n - int(n * at / tall); a[k:] = b[k:]
    if line is not None:
        a[max(0, k - 5):k] = np.array(line, np.uint8)
    return Image.fromarray(a)


class Public(Store):
    def finish(self, *a, **k):
        for m, v in dict(Dark=((.05, .05, .055), .5), Metal=((.62, .62, .62), .35, .7)).items():
            self.M(m, *v) if m not in self.B.mats else None
        lost = {(k[1] if isinstance(k, tuple) else k) for k in self.B.parts} - set(self.B.mats); assert not lost, lost
        super().finish(*a, **k)

    def louvre(self, o, a, x0, x1, y0, y1, mat="Frame", back="Black", t=.045, deep=.10, pitch=.075):
        """Slanted slats in a frame."""
        o_, a_ = np.array(o, float), np.array(a, float); n = np.cross(a_, UP); p = lambda u, y, z: o_ + a_ * u + UP * np.array(y) + n * z
        self.quad(back, p(x0, y0, -deep), p(x1, y0, -deep), p(x1, y1, -deep), p(x0, y1, -deep))
        for q in ((x0, x0 + t, y0, y1), (x1 - t, x1, y0, y1), (x0 + t, x1 - t, y0, y0 + t), (x0 + t, x1 - t, y1 - t, y1)):
            self.bar(mat, o, a, *q, -deep, .02)
        k = max(2, round((y1 - y0 - 2 * t) / pitch)); h = (y1 - y0 - 2 * t) / k
        for i in range(k):
            y = y0 + t + i * h; self.quad(mat, p(x0 + t, y, .0), p(x1 - t, y, .0), p(x1 - t, y + h * .95, -.07), p(x0 + t, y + h * .95, -.07)); self.quad(mat, p(x0 + t, y - .012, .0), p(x1 - t, y - .012, .0), p(x1 - t, y, .0), p(x0 + t, y, .0))

    def opening(self, o, a, x0, x1, y0, y1, vent, cols=0, node=None, angle=0, hinge=0, mat="Door", panels=2, inside=.14, plain=False):
        """A door (cols 0) or a window with `cols` panes, a louvre of height `vent` above it, and painted boards round the hole on both sides."""
        t = .06; top = y1 - vent
        for z0, z1 in ((0, .025), (-inside - .025, -inside)):
            for q in ((x0 - t, x0, y0, y1 + t), (x1, x1 + t, y0, y1 + t), (x0, x1, y1, y1 + t)) + (((x0 - t, x1 + t, y0 - t, y0),) if cols else ()):
                self.bar("Frame", o, a, *q, z0, z1)
        for q in ((x0, x0 + .005), (x1 - .005, x1)):
            self.bar("Frame", o, a, *q, y0, y1, -inside, 0)
        if vent:
            self.louvre(o, a, x0, x1, top, y1)
        if cols:
            self.bar("Frame", o, a, x0, x1, y0, y0 + .005, -inside, 0); self.panes(o, a, x0, x1, y0, top, cols, 0, .05, False)
            for i in range(cols):
                x = x0 + (x1 - x0) * (i + .5) / cols; self.bar("Metal", o, a, x - .05, x + .05, y0 + .055, y0 + .07, -.04, -.01)
        else:
            self.door(o, a, x0, y0, x1, top, mat, "Frame", node, angle, hinge, .08, panels)

    def gable(self, x0, x1, zf, zb, ye, yr, rz, ov=0, fascia="White", h=.16, thick=.10):
        """A long tiled roof whose ridge runs along x: eaves at zf and zb on the height ye, barge boards at both ends."""
        a, b = x0 - ov, x1 + ov; self.slope([(a, ye, zf), (b, ye, zf), (b, yr, rz), (a, yr, rz)]); self.slope([(b, ye, zb), (a, ye, zb), (a, yr, rz), (b, yr, rz)]); self.ridge((a - .02, yr + .05, rz), (b + .02, yr + .05, rz), .12)
        for z, s in ((zf, 1), (zb, -1)):
            self.bar(fascia, (a, 0, z), R, 0, b - a, ye - h, ye + .02, -.03 if s > 0 else -.0, .0 if s > 0 else .03) if s > 0 else self.bar(fascia, (b, 0, z), L, 0, b - a, ye - h, ye + .02, -.03, 0)
            p, q = np.array([0, ye, z]), np.array([0, yr, rz])
            for x, e in ((a, -1), (b, 1)):
                self.barge(p + [x, 0, 0], q + [x, 0, 0], (e, 0, 0), h, fascia)
            c = [np.array([x, ye - .02, z]) for x in (a, b)] + [np.array([x, yr - .02, rz]) for x in (b, a)]; self.quad(fascia, *(c[::-1] if s > 0 else c))         # the underside

    def barge(self, p, q, out, h=.16, mat="White", t=.03):
        """The board that closes a roof's edge from the eave p up to the ridge q, seen from `out`."""
        p, q, n = (np.asarray(v, float) for v in (p, q, out)); up = np.array(UP) * h; lift = np.array(UP) * .05; c = [p + n * t - up, q + n * t - up, q + n * t + lift, p + n * t + lift]
        if np.cross(c[1] - c[0], c[3] - c[0]) @ n < 0:
            c = [c[1], c[0], c[3], c[2]]
        self.quad(mat, *c); self.quad(mat, *(v - n * 2 * t for v in (c[1], c[0], c[3], c[2]))); self.quad(mat, c[3], c[2], c[2] - n * 2 * t, c[3] - n * 2 * t, both=True); self.quad(mat, c[0], c[1], c[1] - n * 2 * t, c[0] - n * 2 * t, both=True)

    def flagpole(self, x, z, h=6.2, w=1.25, y=0.):
        """A white pole on a stepped base with the red and white flag flying to the right."""
        for r_, y0, y1 in ((.62, 0, .12), (.40, .12, .26), (.20, .26, .60)):
            self.box("Concrete", x - r_, x + r_, y + y0, y + y1, z - r_, z + r_, 2.6, skip="d")
        self.block(x - .40, x + .40, z - .40, z + .40, y + 1.5); self.floor(x - .62, x + .62, z - .62, z + .62, y + .12)
        self.lathe("White", (x, y + .6, z), [(0, .045), (h - .7, .028), (h - .7, .05), (h - .62, .06), (h - .54, .03), (h - .52, 0)], 14); self.rod("Metal", (x + .05, y + 1.2, z), (x + .035, y + h - .2, z), .004, 4)
        self.M("Flag", image=FLAG, rough=.8, double=True); self.B.node("Flag", (-z, -(y + h - .4), x), None); n = 24; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, 9)); fh = w * 2 / 3
        p = np.stack([x + .04 + w * u, y + h - .12 - fh * (1 - v) - .12 * w * u ** 1.5, z + .08 * w * u ** .6 * np.sin(u * 8 + v * .8)], -1); du, dv = np.gradient(p, axis=1), np.gradient(p, axis=0); N = np.cross(du, dv).reshape(-1, 3); N /= np.linalg.norm(N, axis=1, keepdims=True)
        i, j = (q.ravel() for q in np.meshgrid(np.arange(8), np.arange(n - 1), indexing="ij")); a = i * n + j
        self.put("Flag", turn_in(p.reshape(-1, 3), np.vstack([np.stack([a, a + 1, a + n + 1], 1), np.stack([a, a + n + 1, a + n], 1)]), N, np.stack([u.ravel(), v.ravel()], 1)), node="Flag")

    def papers(self, w, h, seed=1, back=(196, 160, 112), n=420):
        """Cork with sheets of paper pinned on it."""
        r = np.random.default_rng(seed); im = image(back, noise(n, (2, .06), (30, .03), seed=seed)).resize((n, int(n * h / w))); q = ImageDraw.Draw(im); W, Hh = im.size; k = max(2, round(w / .32)); m = max(1, round(h / .42))
        for i in range(k):
            for j in range(m):
                a, b = W / k * .66 * r.uniform(.8, 1.1), Hh / m * .74 * r.uniform(.75, 1.05); x, y = W / k * (i + .5) - a / 2 + r.uniform(-5, 5), Hh / m * (j + .5) - b / 2 + r.uniform(-6, 6); c = [(250, 249, 244), (250, 249, 244), (252, 236, 170), (206, 228, 246), (250, 214, 214)][int(r.integers(5))]
                q.rectangle((x + 2, y + 3, x + a + 2, y + b + 3), fill=(120, 96, 66)); q.rectangle((x, y, x + a, y + b), fill=c); q.rectangle((x + a * .15, y + b * .08, x + a * .85, y + b * .17), fill=[(196, 44, 50), (40, 84, 150), (52, 120, 72)][int(r.integers(3))])
                if r.random() < .4:
                    q.rectangle((x + a * .15, y + b * .24, x + a * .85, y + b * .56), fill=tuple(int(v) for v in r.integers(110, 220, 3)))
                [q.line((x + a * .14, y + b * v, x + a * r.uniform(.6, .88), y + b * v), fill=(128, 128, 130), width=2) for v in np.arange(.64, .92, .07)]; q.ellipse((x + a / 2 - 4, y - 1, x + a / 2 + 4, y + 7), fill=(206, 40, 44))
        return im

    def noticeboard(self, name, x, z, y, w=1.5, h=.85, low=.95, seed=1, mat="Wood"):
        """A wooden board with a little roof and two glass doors, on posts, facing the street."""
        for s in (-1, 1):
            self.P(x + s * w / 2 - .04, x + s * w / 2 + .04, y, y + low + h + .12, z - .05, z + .05, along="y", mat=mat)
        self.P(x - w / 2, x + w / 2, y + low, y + low + h, z - .05, z - .02, mat=mat); im = self.papers(w - .16, h - .14, seed); self.print_(name, im, (x - w / 2 + .08, y + low + .07, z - .018), R, w - .16, h - .14)
        for q in ((-w / 2 + .04, w / 2 - .04, 0, .07), (-w / 2 + .04, w / 2 - .04, h - .07, h), (-w / 2 + .04, -w / 2 + .10, 0, h), (w / 2 - .10, w / 2 - .04, 0, h), (-.045, .045, 0, h)):
            self.P(x + q[0], x + q[1], y + low + q[2], y + low + q[3], z - .02, z + .03, along="y" if q[1] - q[0] < .2 else "x", mat=mat)
        self.quad("Glass", (x - w / 2 + .1, y + low + .07, z + .012), (x + w / 2 - .1, y + low + .07, z + .012), (x + w / 2 - .1, y + low + h - .07, z + .012), (x - w / 2 + .1, y + low + h - .07, z + .012)); t = y + low + h + .10
        for s in (-1, 1):
            a, b = np.array([0, t, z + s * .26]), np.array([0, t + .16, z]); X = np.array([w / 2 + .14, 0, 0]); c = [a - X * s, a + X * s, b + X * s, b - X * s]; self.quad(mat, *(v + [x, 0, 0] for v in c), .42); self.quad(mat, *(v + [x, -.025, 0] for v in c[::-1]), .42); self.quad(mat, c[0] + [x, -.025, 0], c[1] + [x, -.025, 0], c[1] + [x, 0, 0], c[0] + [x, 0, 0], .42)
        self.block(x - w / 2 - .06, x + w / 2 + .06, z - .1, z + .1, y + 2)

    def bin(self, x, z, y, mat="Blue", h=.72, r=.20):
        """A dustbin with a slanted lid."""
        w = r; v = lambda k, yy, s=1.: [np.array([x + a * k, y + yy, z + b * k * s]) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        lo, hi = v(w * .80, .02), v(w, h * .80); hi2 = v(w * 1.08, h * .80); top = [np.array([x + a * w * 1.08, y + (h * .86 if b > 0 else h), z + b * w * 1.08]) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        for i in range(4):
            j = (i + 1) % 4; self.quad(mat, lo[i], lo[j], hi[j], hi[i]); self.quad("Black", hi2[i], hi2[j], top[j], top[i])
        self.quad("Black", top[0], top[1], top[2], top[3]); self.quad(mat, hi2[3], hi2[2], hi2[1], hi2[0]); c = (np.array(top[0]) + top[1]) / 2; self.box(mat, x - w * .7, x + w * .7, y + h * .885, y + h * .90, z + w * .1, z + w * .8); self.block(x - w, x + w, z - w, z + w, y + h)

    def bush(self, x, z, y, rad=.24, seed=0, n=70):
        """A clipped shrub: a dark core under a coat of small leaves."""
        if "Core" not in self.B.mats:
            r = np.random.default_rng(3); im = Image.new("RGB", (512, 512), (34, 58, 22)); q = ImageDraw.Draw(im)
            for i in range(2600):                                    # leaves over leaves, the last ones lightest
                x, y, t, l = r.uniform(0, 512), r.uniform(0, 512), r.uniform(0, 6.3), r.uniform(9, 17); d, e = np.array([np.cos(t), np.sin(t)]) * l, np.array([-np.sin(t), np.cos(t)]) * l * .38; k = (.45 + .55 * i / 2600) * r.uniform(.85, 1.15); c = np.array([(92, 132, 52), (74, 118, 44), (116, 148, 66)][int(r.integers(3))]) * k
                [q.polygon([tuple(np.array([x + m, y + n]) + v) for v in (-d, e, d, -e)], fill=tuple(int(v) for v in c)) for m in (-512, 0, 512) for n in (-512, 0, 512) if -20 < x + m < 532 and -20 < y + n < 532]
            self.M("Core", image=im, rough=.85)
        r = np.random.default_rng(seed)
        for i in range(5):                                           # a few clumps grown together
            t = i * 2.4 + seed; u = 0 if i == 0 else rad * .50; self.lump("Core", (x + u * np.cos(t), y + rad * r.uniform(.50, .75), z + u * np.sin(t) * .8), rad * 1.7, rad * .80, r.uniform(0, 3), 0, .95, int(r.integers(1e6)), .22)
        for i in range(n):
            t = i * 2.4; c = 1 - (i + .5) / n * 1.15; s = np.sqrt(max(0, 1 - c * c)); d = np.array([s * np.sin(t), c, s * np.cos(t)]); self.blade("Leaf2" if r.random() < .4 else "Leaf", np.array([x, y + rad * .60, z]) + d * rad * [1.02, .74, .92], t + r.normal(0, .5), rad * r.uniform(.34, .5), rad * .24, np.clip(.35 + c * .5, .05, .9), .25, 4, .1)

    def planter(self, x0, x1, z0, z1, y0, y1, seed=1, mat="Red", ends=True, step=.44):
        """A brick trough with shrubs, and a taller spiky plant at each end."""
        t = .09; self.box(mat, x0, x1, y0, y1, z1 - t, z1, 3.2); self.box(mat, x0, x1, y0, y1, z0, z0 + t, 3.2); self.box(mat, x0, x0 + t, y0, y1, z0 + t, z1 - t, 3.2, skip="fb"); self.box(mat, x1 - t, x1, y0, y1, z0 + t, z1 - t, 3.2, skip="fb")
        self.quad("Soil", (x0 + t, y1 - .06, z1 - t), (x1 - t, y1 - .06, z1 - t), (x1 - t, y1 - .06, z0 + t), (x0 + t, y1 - .06, z0 + t)); zc = (z0 + z1) / 2; r = np.random.default_rng(seed); a, b = (x0 + .62, x1 - .62) if ends else (x0 + .3, x1 - .3); k = max(1, int((b - a) / step))
        for i in range(k + 1):
            self.bush(a + (b - a) * i / k, zc + r.uniform(-.04, .04), y1 - .08, r.uniform(.20, .27), seed * 50 + i, 54)
        for x in (x0 + .28, x1 - .28) if ends else ():
            for i in range(15):
                u = i / 15; self.blade("Leaf2" if i % 3 == 0 else "Leaf", (x, y1 - .06, zc), i * 2.4 + r.normal(0, .2), r.uniform(.55, .75), .065, .45 + .5 * u, .30 * (1 - u) + .06)
        self.block(x0, x1, z0, z1, y1 + .25)

    # --- inside --------------------------------------------------------------------------------------------------------------------------------------------
    def desk(self, x, z, y, face=(0, 0, -1), w=1.12, seats=2, mat="Top"):
        """A school desk for two with a bench behind it; face: the way the pupils look."""
        d = np.array(face, float); s = np.array([-d[2], 0, d[0]]); at = lambda u, v, h: np.array([x, y + h, z]) + s * u + d * v; k = "x" if abs(s[0]) > .5 else "z"
        def slab(u, v0, v1, h0, h1, m=mat):
            p, q = at(-u, v0, h0), at(u, v1, h1); self.plank(min(p[0], q[0]), max(p[0], q[0]), y + h0, y + h1, min(p[2], q[2]), max(p[2], q[2]), k, m, .006)
        slab(w / 2, .10, .55, .69, .72); slab(w / 2 - .04, .50, .52, .42, .69, "Wood"); slab(w / 2 - .06, .14, .48, .52, .535, "Wood"); slab(w / 2, -.42, -.12, S - .03, S); slab(w / 2, -.45, -.425, S + .22, S + .40)
        for e in (-1, 1):
            u = e * (w / 2 - .07)
            for v0, v1, h in ((.14, .14, .69), (.50, .50, .69), (-.16, -.16, S - .03), (-.40, -.44, S + .38)):
                self.bent("Black", [at(u, v0, 0), at(u, (v0 + v1) / 2, h / 2), at(u, v1, h)], .014, 5, step=.5)
            self.bent("Black", [at(u, -.40, .12), at(u, .05, .12), at(u, .50, .12)], .012, 5, step=.6)
        p, q = at(-w / 2, .10, 0), at(w / 2, .55, 0); self.block(p[0], q[0], p[2], q[2], y + .72); p, q = at(-w / 2, -.45, 0), at(w / 2, -.12, 0); self.block(p[0], q[0], p[2], q[2], y + S); yaw = float(np.arctan2(d[0], d[2]))
        for u in np.linspace(-w / 4, w / 4, seats) if seats > 1 else (0,):
            c = at(u, -.26, 0); self.info["seats"].append([round(float(c[0]), 3), y, round(float(c[2]), 3), round(yaw, 3)])

    def bureau(self, x, z, y, face=(0, 0, 1), w=1.2, d=.6, mat="Top"):
        """An office desk with drawers; face: the way the one behind it looks."""
        f_d = np.array(face, float); s = np.array([f_d[2], 0, -f_d[0]]); hx, hz = abs(s[0]) * w / 2 + abs(f_d[0]) * d / 2, abs(s[2]) * w / 2 + abs(f_d[2]) * d / 2; k = "x" if abs(s[0]) > .5 else "z"
        self.plank(x - hx, x + hx, y + .72, y + .75, z - hz, z + hz, k, mat, .008); c = np.array([x, 0, z])
        for e in (-1, 1):
            m = c + s * e * (w / 2 - .20); a, b = abs(s[0]) * .17 + abs(f_d[0]) * (d / 2 - .03), abs(s[2]) * .17 + abs(f_d[2]) * (d / 2 - .03); self.plank(m[0] - a, m[0] + a, y + .04, y + .72, m[2] - b, m[2] + b, "y", "Wood", .006)
            for i in range(3):
                q = m - f_d * (d / 2 - .02) + np.array(UP) * (y + .16 + i * .21); self.rod("Metal", q - s * .05, q + s * .05, .009, 6)
        m = c + f_d * (d / 2 - .06); a, b = abs(s[0]) * (w / 2 - .36) + abs(f_d[0]) * .012, abs(s[2]) * (w / 2 - .36) + abs(f_d[2]) * .012; self.plank(m[0] - a, m[0] + a, y + .20, y + .72, m[2] - b, m[2] + b, k, "Wood", .004); self.block(x - hx, x + hx, z - hz, z + hz, y + .75)

    def cabinet(self, x0, x1, z0, z1, y, h, face=(0, 0, 1), mat="Wood", doors=2, glass=False):
        """A cupboard with doors on the side `face`."""
        self.box(mat, x0, x1, y + .05, y + h, z0, z1, .42); self.box("Black", x0 + .03, x1 - .03, y, y + .05, z0 + .03, z1 - .03); self.block(x0, x1, z0, z1, y + h); fz = np.array(face, float); a = np.array([fz[2], 0, -fz[0]]); w = (x1 - x0) if abs(a[0]) else (z1 - z0)
        o = np.array([(x0 + x1) / 2, 0, (z0 + z1) / 2]) + fz * ((z1 - z0) / 2 if abs(fz[2]) else (x1 - x0) / 2) - a * w / 2
        for i in range(doors):
            u0, u1 = w * i / doors + .015, w * (i + 1) / doors - .015
            for q in ((u0, u1, y + .08, y + .14), (u0, u1, y + h - .09, y + h - .03), (u0, u0 + .06, y + .14, y + h - .09), (u1 - .06, u1, y + .14, y + h - .09)):
                self.bar(mat, o, a, *q, 0, .02)
            if glass:
                self.bar("Black", o, a, u0 + .06, u1 - .06, y + .14, y + h - .09, 0, .004); self.bar("Glass", o, a, u0 + .06, u1 - .06, y + .14, y + h - .09, .008, .012)
            k = u1 - .04 if i % 2 == 0 else u0 + .03; self.bar("Metal", o, a, k, k + .012, y + h * .5, y + h * .5 + .12, .02, .045)

    def blackboard(self, name, o, a, x, y, w, h, lines, green=(66, 104, 86)):
        """A chalkboard on a wall."""
        im = image(green, noise(512, (40, .10), (9, .05), (1, .03), seed=8)).resize((1200, int(1200 * h / w))); q = ImageDraw.Draw(im); fit = min(1, (im.size[1] - 60) / sum(v * 1.35 for _, v in lines)); lines = [(t, int(v * fit)) for t, v in lines]
        for i, (t, s) in enumerate(lines):
            q.text((50, 28 + sum(int(v * 1.35) for _, v in lines[:i])), t, (250, 250, 244), f_(s, MEDIUM))
        o_, a_ = np.array(o, float), np.array(a, float); n = np.cross(a_, UP); self.print_(name, im, o_ + a_ * x + UP * np.array(y) + n * .03, a, w, h, rough=.9)
        for e in ((x - .05, x, y - .05, y + h + .05), (x + w, x + w + .05, y - .05, y + h + .05), (x, x + w, y - .05, y), (x, x + w, y + h, y + h + .05)):
            self.bar("Wood", o, a, *e, 0, .045)
        self.bar("Wood", o, a, x + .1, x + w - .1, y - .07, y - .05, 0, .11); [self.bar("White", o, a, x + .3 + i * .12, x + .37 + i * .12, y - .05, y - .036, .05, .064) for i in range(3)]

    def tube(self, x, z, y, l=1.1, along="x"):
        """A fluorescent lamp under a ceiling at height y."""
        a, b = (l / 2, .035) if along == "x" else (.035, l / 2); self.box("Lamp", x - a, x + a, y - .075, y - .04, z - b, z + b, 1, 3); self.box("White", x - a - .03, x + a + .03, y - .04, y, z - b - .02, z + b + .02, 1, 3)

    def crest(self, o, size, book=True):
        """Our own school badge: a blue shield with an open book under a star."""
        o = np.array(o, float); t = np.linspace(0, 2 * np.pi, 6)[:-1] + np.pi / 2; p = Polygon(np.stack([np.cos(t), np.sin(t)], 1) * size); self.solid("Gold", p.buffer(size * .08), o, R, UP, .02); self.solid("Badge", p, o + [0, 0, .02], R, UP, .008); k = size
        if book:
            for s in (-1, 1):
                self.solid("White", Polygon([(0, -.36 * k), (s * .52 * k, -.24 * k), (s * .52 * k, .10 * k), (0, -.04 * k)]).buffer(0), o + [0, 0, .028], R, UP, .008)
        a = np.arange(10) * np.pi / 5 + np.pi / 2; q = np.where(np.arange(10) % 2, .11, .26) * k; self.solid("Gold", Polygon(np.stack([q * np.cos(a), q * np.sin(a) + .42 * k], 1)), o + [0, 0, .028], R, UP, .008)
