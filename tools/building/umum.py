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

    # --- offices and clinics -------------------------------------------------------------------------------------------------------------------------------
    def hip(self, x0, x1, z0, z1, ye, sl, gablet=0, fascia="White", h=.18, vent="Wall"):
        """A hipped roof on a rectangle (z0 behind, z1 in front) with the slope `sl`. gablet: how far below the ridge small upright gables cut the two ends."""
        d = (z1 - z0) / 2; zm, yr = (z0 + z1) / 2, ye + d * sl; g = d - gablet / sl; yg = ye + g * sl
        for s in (1, -1):
            a, b = (x0, x1) if s > 0 else (x1, x0); z = z1 if s > 0 else z0; p = [(a, ye, z), (b, ye, z)]; q = s * g; e = z - s * g
            self.slope(p + ([(b - q, yg, e), (b - q, yr, zm), (a + q, yr, zm), (a + q, yg, e)] if gablet else [(b - s * d, yr, zm), (a + s * d, yr, zm)]))
        for x, s in ((x0, 1), (x1, -1)):
            za, zb = (z0, z1) if s > 0 else (z1, z0); q = s * g; e = 1 if s > 0 else -1; self.slope([(x, ye, za), (x, ye, zb)] + ([(x + q, yg, zb - e * g), (x + q, yg, za + e * g)] if gablet else [(x + q, yr, zm)]))
            for z, k in ((z0, 1), (z1, -1)):
                self.ridge((x, ye + .05, z), (x + q, yg + .05, z + k * g))
                if gablet:
                    self.ridge((x + q - s * .03, yg + .06, z + k * g), (x + q - s * .03, yr + .05, zm), .09)
            if gablet:
                n = (-s, 0, 0); o = np.array([x + q + s * .10, 0, zm]); a = F if s > 0 else B; w = d - g; self.solid(vent, Polygon([(-w, yg), (w, yg), (0, yr)]), o, a, UP, .02, back=True); self.louvre(o - np.array([s * .03, 0, 0]), a, -w * .42, w * .42, yg + .08, yg + (yr - yg) * .5, "Dark", pitch=.10)
                [self.barge((x + q, yg, zm + k * w), (x + q, yr, zm), n, .14, fascia) for k in (-1, 1)]
        self.ridge((x0 + g, yr + .06, zm), (x1 - g, yr + .06, zm), .12)
        for o, a, w in (((x0, 0, z1), R, x1 - x0), ((x1, 0, z1), B, z1 - z0), ((x1, 0, z0), L, x1 - x0), ((x0, 0, z0), F, z1 - z0)):
            self.bar(fascia, o, a, 0, w, ye - h, ye + .02, -.03, 0)
        self.quad(fascia, (x0, ye - h + .02, z0), (x1, ye - h + .02, z0), (x1, ye - h + .02, z1), (x0, ye - h + .02, z1)); return yr

    def cross(self, x, w, ye, sl, ze, zr, reach, main, fascia="White", h=.18, wall=None, face="Gable", out=1):
        """A gabled roof w wide on each side of x that runs from `reach` (its front edge) into a main roof: main(y) gives the z where that roof has the height y."""
        yr = ye + w * sl; o = out; gz = main(yr); rs = [(x + w, ye, reach), (x + w, ye, main(ye)), (x, yr, gz), (x, yr, reach)]
        m = [(2 * x - a, b, c) for a, b, c in (rs[1], rs[0], rs[3], rs[2])]; self.slope(rs if o > 0 else [rs[1], rs[0], rs[3], rs[2]]); self.slope(m if o > 0 else [m[1], m[0], m[3], m[2]]); self.ridge((x, yr + .05, reach + o * .02), (x, yr + .05, gz), .11)
        for s in (-1, 1):
            self.barge((x + s * w, ye, reach), (x, yr, reach), (0, 0, o), h, fascia); self.ridge((x + s * w, ye + .05, main(ye)), (x, yr + .03, gz), .07); a, b = sorted((reach, main(ye))); self.box(fascia, x + s * w - .02, x + s * w + .02, ye - h, ye + .02, a, b)
            c = [np.array(v) for v in ((x + s * w, ye - .02, reach), (x + s * w, ye - .02, ze), (x, yr - .02, ze), (x, yr - .02, reach))]; self.quad(fascia, *(c[::-1] if s * o > 0 else c))
        if wall:
            u = w - .14; self.sheet(face, Polygon([(-u, wall), (u, wall), (u, ye - .02), (0, yr - .11), (-u, ye - .02)]), (x, 0, zr), R if o > 0 else L, UP, 3.4)
        return yr

    def rail(self, path, h=.92, posts=1.0, mid=2, r=.021, mat="Rail", foot=True):
        """A steel handrail along points on the floor."""
        p = [np.array(q, float) for q in path]; up = np.array(UP)
        for a, b in zip(p[:-1], p[1:]):
            for k in range(mid + 1):
                y = h * (1 - k / (mid + 1)); self.rod(mat, a + up * y, b + up * y, r if k == 0 else r * .7, 8)
            n = max(1, round(np.linalg.norm(b - a) / posts))
            for i in range(n + 1):
                q = a + (b - a) * i / n; self.rod(mat, q, q + up * h, r, 8); self.turned(mat, q, UP, [(0, .045), (.012, .045), (.012, 0)], 10) if foot else None
            lo, hi = np.minimum(a, b), np.maximum(a, b); self.block(lo[0] - .04, hi[0] + .04, lo[2] - .04, hi[2] + .04, max(a[1], b[1]) + h)

    def seats(self, x, z, y, face, n=3, mat="Seat"):
        """A row of perforated steel seats on one beam, as in every waiting room; face: the way they look."""
        d = np.array(face, float); s = np.array([d[2], 0, -d[0]]); at = lambda u, v, h: np.array([x, y + h, z]) + s * u + d * v; w = .53; l = n * w
        if mat not in self.B.mats:
            im = image((176, 180, 184), noise(256, (30, .03), seed=4)).resize((512, 512)); q = ImageDraw.Draw(im); [q.ellipse((i * 32 + 9, j * 32 + 9, i * 32 + 23, j * 32 + 23), fill=(74, 78, 84)) for i in range(16) for j in range(16)]; self.M(mat, image=im, rough=.35, metal=.6, double=True)
        prof = [(.25, .415), (.23, .445), (.14, .45), (-.02, .43), (-.14, .43), (-.19, .47), (-.24, .62), (-.30, .84), (-.32, .86)]
        for i in range(n):
            u = -l / 2 + w * (i + .5); g = np.array([[at(u + e * (w / 2 - .02), v, h) for e in (-1, 0, 1)] for v, h in prof]); self.sheetgrid(mat, g)
            c = at(u, 0, 0); self.info["seats"].append([round(float(c[0]), 3), y, round(float(c[2]), 3), round(float(np.arctan2(d[0], d[2])), 3)])
        a, b = at(-l / 2 + .12, -.02, .36), at(l / 2 - .12, -.02, .36); self.rod("Black", a, b, .028, 8)
        for e in (-1, 1):
            u = e * (l / 2 - .28); self.bent("Rail", [at(u, .24, .01), at(u, .10, .10), at(u, -.02, .34)], .018, 7, step=.1); self.bent("Rail", [at(u, -.30, .01), at(u, -.14, .10), at(u, -.02, .34)], .018, 7, step=.1); k = e * l / 2
            self.bent("Rail", [at(k, -.18, .46), at(k, -.12, .64), at(k, .12, .66), at(k, .22, .60), at(k, .20, .45)], .015, 7, step=.08)
        p, q = at(-l / 2, -.32, 0), at(l / 2, .22, 0); self.block(p[0], q[0], p[2], q[2], y + S)

    def sheetgrid(self, mat, g, rep=1.):
        """A bent sheet through a grid of points, its picture once over it."""
        p, t, n = skin(g, False)[:3]; m, k = g.shape[:2]; u, v = np.meshgrid(np.linspace(0, rep, k), np.linspace(0, rep * 2, m)); self.put(mat, turn_in(p, t, n, np.stack([u.ravel(), v.ravel()], 1)))

    def basin(self, x, z, y, face, post=True):
        """A wash basin with a tap."""
        d = np.array(face, float); s = np.array([d[2], 0, -d[0]]); c = np.array([x, y, z])
        self.lathe("White", c, [(0, .13), (.04, .12), (.10, .07), (.60, .07), (.66, .13)], 20) if post else None
        self.lathe("White", c + [0, .62, 0], [(0, 0), (.0, .10), (.08, .19), (.17, .235), (.19, .235), (.185, .215), (.11, .16), (.08, .05), (.08, 0)], 28); a = c - d * .19 + np.array(UP) * .80; self.bent("Rail", [a, a + np.array(UP) * .20, a + np.array(UP) * .24 + d * .08, a + np.array(UP) * .18 + d * .13], .013, 8, step=.03); self.rod("Rail", a + np.array(UP) * .10 - s * .05, a + np.array(UP) * .10 + s * .05, .010, 6)
        self.block(x - .22, x + .22, z - .22, z + .22, y + .85)

    def parking(self, xs, z0, z1, y=.012, stop="Concrete"):
        """White lines between parking places, with a stop at the head of each."""
        for x in xs:
            self.quad("Line", (x - .05, y, z1), (x + .05, y, z1), (x + .05, y, z0), (x - .05, y, z0))
        for a, b in zip(xs[:-1], xs[1:]):
            m = (a + b) / 2; c = [(m - .55, z0 + .10), (m + .55, z0 + .24)]; self.plank(c[0][0], c[1][0], 0, .11, c[0][1], c[1][1], "x", stop, .02); [self.box("Yellow", m + k - .05, m + k + .05, .03, .114, z0 + .095, z0 + .245) for k in (-.36, .36)] if stop == "Black" else None; self.block(c[0][0], c[1][0], c[0][1], c[1][1], .11)

    def slab(self, o, a, x0, x1, y, d=.45, mat="White", t=.07):
        """A flat concrete canopy over a window."""
        self.bar(mat, o, a, x0, x1, y, y + t, 0, d)

    def triple(self, o, a, x0, x1, y0, y1, node=None):
        """A window with a row of small panes on top, framed on both sides."""
        cols = max(2, round((x1 - x0) / .62)); self.panes(o, a, x0, x1, y0, y1, cols, (y1 - y0) * .28, .055)
        for i in range(cols):
            x = x0 + (x1 - x0) * (i + .5) / cols; self.bar("Metal", o, a, x - .05, x + .05, y0 + .065, y0 + .08, -.04, -.01)

    def poster(self, name, o, a, x, y, w, h, title, colour, lines=4, picture_=True, seed=1):
        """A framed poster with a heading, a drawing of nothing in particular, and lines of small print."""
        r = np.random.default_rng(seed); W, G = 420, int(420 * h / w); im = Image.new("RGB", (W, G), (250, 250, 246)); q = ImageDraw.Draw(im); t = max(46, int(G * .17)); q.rectangle((0, 0, W, t), fill=colour); s = 40
        while f_(s, BLACK).getlength(title) > W - 30:
            s -= 2
        q.text((W / 2, t / 2), title, (255, 255, 255), f_(s, BLACK), "mm"); y_ = t + 14
        if picture_:
            e = int(G * .34); q.rounded_rectangle((30, y_, W - 30, y_ + e), 14, fill=tuple(int(255 - (255 - c) * .25) for c in colour)); [q.ellipse((60 + i * 105, y_ + e * .2, 60 + i * 105 + e * .55, y_ + e * .75), fill=tuple(int(v) for v in r.integers(90, 230, 3))) for i in range(3)]; y_ += e + 14
        k = (G - y_ - 10) / lines; [q.line((40, y_ + k * (i + .5), W * r.uniform(.7, .92), y_ + k * (i + .5)), fill=(150, 154, 158), width=max(3, int(k * .22))) for i in range(lines)]
        o_, a_ = np.array(o, float), np.array(a, float); n = np.cross(a_, UP); self.bar("White", o, a, x - .025, x + w + .025, y - .025, y + h + .025, 0, .018); self.print_(name, im, o_ + a_ * x + UP * np.array(y) + n * .020, a, w, h)

    def counter(self, x0, x1, z, y, names, mat="White", top="Top", d=.62, h=1.05, face=1):
        """A service counter along x with name plates, its public side towards +z (face 1)."""
        a, b = (z - d, z) if face > 0 else (z, z + d); self.box(mat, x0, x1, y, y + h, a, b, 3.); self.plank(x0 - .04, x1 + .04, y + h, y + h + .045, a - .05, b + .05, "x", top, .01); self.block(x0, x1, a, b, y + h); w = (x1 - x0) / len(names); o, a_ = ((x0, 0, z), R) if face > 0 else ((x1, 0, z), L)
        for i, t in enumerate(names):
            im = Image.new("RGB", (460, 110), (26, 92, 62)); q = ImageDraw.Draw(im); s = 54
            while f_(s, BOLD).getlength(t) > 430:
                s -= 2
            q.text((230, 55), t, (255, 255, 255), f_(s, BOLD), "mm"); c = np.array(o, float) + np.array(a_) * w * (i + .5); self.print_("Loket" + t.replace(" ", ""), im, c - np.array(a_) * .42 + np.array(UP) * (y + h * .55) + np.cross(a_, UP) * .006, a_, .84, .20)

    def computer(self, x, z, y, face=(0, 0, -1)):
        """A screen, keyboard and mouse; face: the way the screen looks."""
        d = np.array(face, float); s = np.array([d[2], 0, -d[0]]); c = np.array([x, y, z]); self.turned("Black", c, UP, [(0, .09), (.012, .09), (.014, .02), (.12, .018), (.12, 0)], 14); o = np.array([x, 0, z]) - s * .24; self.bar("Black", o, s, 0, .48, y + .12, y + .42, -.02, .015); self.bar("Screen", o, s, .012, .468, y + .135, y + .408, .015, .017); self.bar("Black", o, s, .06, .40, y, y + .018, .14, .27)

    def bed(self, x0, x1, z0, z1, y, head=1, sheet="Sheet"):
        """An examination bed along z; head: +1 or -1, the end with the pillow."""
        self.box("Rail", x0, x1, y + .50, y + .55, z0, z1); self.soft("White", np.array([(x0 + x1) / 2, y + .61, (z0 + z1) / 2]), np.array([x1 - x0, .11, z1 - z0]), .03); e = (z0 + .35 if head < 0 else z1 - .35); self.soft("White", np.array([(x0 + x1) / 2, y + .70, e]), np.array([(x1 - x0) * .72, .10, .34]), .045)
        a, b = (z0 + .75, z1 + .01) if head < 0 else (z0 - .01, z1 - .75); self.box(sheet, x0 - .012, x1 + .012, y + .56, y + .675, a, b, 1); [self.rod("Rail", (x, y, z), (x, y + .52, z), .02, 8) for x in (x0 + .05, x1 - .05) for z in (z0 + .08, z1 - .08)]
        for z, h in ((z0, .95), (z1, .95)):
            self.bent("Rail", [(x0, y + .5, z), (x0, y + h - .06, z), (x0 + .07, y + h, z), (x1 - .07, y + h, z), (x1, y + h - .06, z), (x1, y + .5, z)], .018, 8, step=.08)
        self.block(x0, x1, z0, z1, y + .66)

    def emblem(self, o, k, kind):
        """Our own badges: a green cross in a hexagon, or a shield with hills and a rice stalk."""
        o = np.array(o, float); s = lambda m, g, z, d=.008: self.solid(m, g, o + [0, 0, z], R, UP, d)
        if kind == "sehat":
            t = np.arange(6) * np.pi / 3 + np.pi / 2; p = Polygon(np.stack([np.cos(t), np.sin(t)], 1) * k); s("Green", p.buffer(k * .10), 0, .02); s("White", p, .02); c = unary_union([rect(-.20 * k, -.62 * k, .20 * k, .62 * k), rect(-.62 * k, -.20 * k, .62 * k, .20 * k)]); s("Green", c, .028)
        else:
            p = Polygon([(-.8 * k, .85 * k), (.8 * k, .85 * k), (.8 * k, -.15 * k), (.45 * k, -.70 * k), (0, -k), (-.45 * k, -.70 * k), (-.8 * k, -.15 * k)]); s("Gold", p.buffer(k * .09), 0, .02); s("Green", p, .02); s("Gold", Polygon([(-.62 * k, -.10 * k), (-.2 * k, .34 * k), (.04 * k, .08 * k), (.26 * k, .26 * k), (.62 * k, -.10 * k)]), .028); s("White", unary_union([Polygon([(-.62 * k, y0 * k), (-.3 * k, (y0 + .09) * k), (0, y0 * k), (.3 * k, (y0 + .09) * k), (.62 * k, y0 * k), (.62 * k, (y0 - .08) * k), (.3 * k, (y0 + .01) * k), (0, (y0 - .08) * k), (-.3 * k, (y0 + .01) * k), (-.62 * k, (y0 - .08) * k)]).buffer(0) for y0 in (-.22, -.40)]), .028)
            a = np.arange(10) * np.pi / 5 + np.pi / 2; q = np.where(np.arange(10) % 2, .09, .21) * k; s("White", Polygon(np.stack([q * np.cos(a), q * np.sin(a) + .58 * k], 1)), .028)

    def office_looks(self):
        """Materials the parts above need, unless the building has its own."""
        for m, v in dict(Rail=((.70, .72, .74), .3, .8), Line=((.86, .86, .84), .8), Seat=None, Green=((.03, .26, .10), .5), Gold=((.80, .58, .16), .45), Yellow=((.82, .56, .06), .6), Sheet=((.30, .55, .38), .85), Screen=((.03, .10, .18), .15), Dark=((.05, .05, .055), .5), Metal=((.62, .62, .62), .35, .7)).items():
            self.M(m, *v) if v and m not in self.B.mats else None

    def solidwall(self, o, a, w, doors, top, deep=.14):
        """What one bumps into: a wall from o along a, open at the doors (x0, x1)."""
        o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); e = [0] + [v for d in sorted(doors) for v in d] + [w]
        for u0, u1 in zip(e[::2], e[1::2]):
            p, q = o + a * u0, o + a * u1 - n * deep; self.block(min(p[0], q[0]), max(p[0], q[0]), min(p[2], q[2]), max(p[2], q[2]), top)

    def shut(self, o, a, x0, x1, top, deep=.14):
        """A door that is in the way while it is closed."""
        o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); p, q = o + a * x0 - n * .03, o + a * x1 - n * (deep - .02); self.info.setdefault("shut", []).append([round(float(v), 3) for v in (min(p[0], q[0]), max(p[0], q[0]), min(p[2], q[2]), max(p[2], q[2]), top)])

    def partition(self, o, a, w, doors, y, top, tex, mat="Door", tall=2.2, inner="Inner", t=.10, glass=False):
        """An inner wall with doors (node, x0, x1, angle, hinge), standing on the floor height y."""
        self.shell(inner, inner, np.array(o, float) + np.array(a) * .05, a, w - .10, [(d[1] - .05, d[2] - .05, y, y + tall) for d in doors], .10, top, t, tex); self.solidwall(o, a, w, [d[1:3] for d in doors], top, t)
        for node, x0, x1, ang, h in doors:
            self.opening(o, a, x0, x1, y, y + tall, 0, node=node, angle=ang, hinge=h, mat=mat, panels=1 if mat == "White" else 2, inside=t); self.shut(o, a, x0, x1, y + tall, t)

    def plate(self, name, text_, o, a, x, y, w=.56, h=.17, colour=(24, 92, 62), ink=(255, 255, 255), glow=0, z=.012, sub=None):
        """A name plate on a wall, its middle at x, y."""
        W = 900; G = int(W * h / w); im = Image.new("RGB", (W, G), colour); q = ImageDraw.Draw(im); rows = [(text_, .62 if not sub else .46)] + ([(sub, .24)] if sub else []); y_ = G * (.5 if not sub else .36)
        for t, k in rows:
            s = int(G * k)
            while f_(s, BLACK).getlength(t) > W * .92:
                s -= 2
            q.text((W / 2, y_), t, ink, f_(s, BLACK), "mm"); y_ = G * .76
        o_, a_ = np.array(o, float), np.array(a, float); n = np.cross(a_, UP); self.bar("White", o, a, x - w / 2 - .015, x + w / 2 + .015, y - h / 2 - .015, y + h / 2 + .015, 0, z); self.print_(name, im, o_ + a_ * (x - w / 2) + UP * np.array(y - h / 2) + n * (z + .003), a, w, h, glow=glow)

    def pair(self, nodes, o, a, x0, x1, y, h, reach=1.45, mat="Frame"):
        """Two glass doors in a wall that does not face the street."""
        m = (x0 + x1) / 2; o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP)
        for node, u0, u1, hinge, ang in ((nodes[0], x0, m - .004, x0, reach), (nodes[1], m + .004, x1, x1, -reach)):
            self.pivot(node, o + a * hinge - n * .07 + UP * np.array(y), openAngle=ang); t = .07
            for q in ((u0, u0 + t, y + .02, y + h), (u1 - t, u1, y + .02, y + h), (u0 + t, u1 - t, y + .02, y + .2), (u0 + t, u1 - t, y + h - t, y + h)):
                self.bar(mat, o, a, *q, -.095, -.045, node=node)
            p = lambda u, v: o + a * u + UP * np.array(v) - n * .07; self.quad("Glass", p(u0 + t, y + .2), p(u1 - t, y + .2), p(u1 - t, y + h - t), p(u0 + t, y + h - t), node=node); k = u1 - .035 if node == nodes[0] else u0 + .035
            for s in (1, -1):
                self.bent("Rail", [o + a * k + UP * np.array(y + v) - n * (.07 - s * e) for v, e in ((.75, .025), (.80, .07), (1.30, .07), (1.35, .025))], .014, 8, node, step=.08)
        self.shut(o, a, x0, x1, y + h)

    def ramp(self, x0, x1, z0, z1, along, h0, h1, mat="Concrete"):
        """A slope to walk on; along x or z it goes from the height h0 to h1."""
        c = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]; h = [(h0 if x == x0 else h1) if along == "x" else (h0 if z == z0 else h1) for x, z in c]; t = [np.array([x, v, z]) for (x, z), v in zip(c, h)]; self.quad(mat, *t, 3); self.floor(x0, x1, z0, z1, h0, h1, along)
        for i in range(4):
            j = (i + 1) % 4; self.quad(mat, np.array([c[i][0], 0, c[i][1]]), np.array([c[j][0], 0, c[j][1]]), t[j], t[i], 3)
