"""A mango tree and four plants in pots: snake plant, bougainvillea, fern and hanging pothos.
tanaman.py out_folder [pohon-mangga|lidah-mertua|bougenville|paku-hias|sirih-gading ...]"""
from umum import *

A = np.array


def blade_picture(dark, light, rib, veins=9, n=256, seed=1):
    """A leaf seen from above: u across, v from stalk to tip; paler rib and side veins."""
    y, x = np.mgrid[:n, :n] / n; e = np.abs(x - .5) * 2; k = np.clip(.5 + .22 * noise(n, (26, 1), (5, .4), seed=seed) + .25 * (y - .5), 0, 1)[..., None]; c = A(dark, float) * (1 - k) + A(light, float) * k
    v = np.exp(-(((y * veins - e * 1.6) % 1 - .5) / .09) ** 2) * (1 - e) * .5; m = np.clip(np.exp(-(e / .05) ** 2) + v * .5, 0, 1)[..., None]; c = c * (1 - m) + A(rib, float) * m; return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)[::-1])


class Garden(Public):
    def __init__(self):
        super().__init__(); M = self.M; M("Soil", image=image((78, 56, 42), noise(256, (12, .14), (2, .16), (1, .16), seed=2)), rough=1)
        for name, rgb, moss in (("Clay", (176, 100, 70), (158, 128, 104)), ("Cement", (160, 160, 152), (96, 112, 72))):
            n = 512; y = np.mgrid[:n, :n][0] / n; k = np.clip(noise(n, (30, .5), (8, .4), (2, .2), seed=len(name)) * .55 + (y - .62) * 1.5, 0, .75)[..., None]; c = np.asarray(image(rgb, noise(n, (40, .06), (5, .04), (1, .04), seed=4)), float); M(name, image=Image.fromarray((c * (1 - k) + A(moss, float) * k).clip(0, 255).astype(np.uint8)), rough=.92)

    def leaves(self, mat, o, d, up, l, w, droop=.3, cup=.25, wide=.42):
        """Many leaves at once: from the points o along d, their tops towards `up`. wide: how far along they are widest."""
        o, d, up = (np.atleast_2d(np.asarray(v, float)) for v in (o, d, up)); m = len(o); d = unit(np.broadcast_to(d, (m, 3))); s = unit(np.cross(d, np.broadcast_to(up, (m, 3)) + 1e-6)); n = np.cross(s, d); l, w = (np.broadcast_to(np.asarray(v, float), m)[:, None] for v in (l, w)); P, N, U = [], [], []
        rows = [(0, 0, 0), (wide * .55, -.40, 0), (wide * .55, 0, 1), (wide * .55, .40, 0), (wide + .25, -.46, 0), (wide + .25, 0, 1), (wide + .25, .46, 0), (1, 0, 0)]
        for t, x, mid in rows:
            y = .10 * t - droop * t * t; P.append(o + d * l * t + n * l * y + s * w * x + n * w * (cup * abs(x) * 2 * .5)); a = -droop * 2 * t; N.append(unit(n * np.cos(a) - d * np.sin(a) - s * x * cup * 1.4)); U.append(np.broadcast_to([.5 + x, t * .99 + .005], (m, 2)))
        k = len(rows); p, nn, uv = (np.stack(v, 1).reshape(m * k, -1) for v in (P, N, U)); t = A([(0, 2, 1), (0, 3, 2), (1, 2, 5), (1, 5, 4), (2, 3, 6), (2, 6, 5), (4, 5, 7), (5, 6, 7)])
        self.put(mat, turn_in(p, (t[None] + (np.arange(m) * k)[:, None, None]).reshape(-1, 3), nn, uv))

    def pot(self, r, h, mat="Clay", chip=0):
        """A flower pot with a thick rim, narrower at the foot; returns the height of its soil."""
        a = np.linspace(0, 2 * np.pi, 49); prof = [(0, .70), (.02, .72), (.74, .93), (.755, 1.02), (.77, 1.05), (.96, 1.09), (.985, 1.08), (1., 1.05), (1., .98), (.985, .955), (.80, .90)]; g = A([np.stack([r * k * np.sin(a), 0 * a + h * v, r * k * np.cos(a)], 1) for v, k in prof]); q = skin(g); fl = (q[2][:49 * 5] * q[0][:49 * 5] * [1, 0, 1]).sum(1).mean() < 0; uv = q[3] * [2, 1]; uv[:, 1] = 1 - q[0][:, 1] / h
        self.put(mat, turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], uv * [1, .99])); self.sheet(mat, Point(0, 0).buffer(r * .7, 12), (0, .001, 0), R, F, .4, .3)
        k = noise(64, (3, 1), seed=5); rows = []
        for t in np.linspace(0, 1, 8):
            i = (32 + 28 * t * np.sin(a)).astype(int), (32 + 28 * t * np.cos(a)).astype(int); rows.append(np.stack([r * .925 * t * np.sin(a), h * .86 + .012 * (1 - t) + .006 * k[i] * (t < 1), r * .925 * t * np.cos(a)], 1))
        q = skin(A(rows)); fl = q[2][:, 1].mean() < 0; self.put("Soil", turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], q[0][:, [0, 2]] / .25)); self.block(-r, r, -r, r, h); return h * .87

    def show(self, name, size, out, **more):
        self.finish(f"{out}/{name}.glb", name, size, (size[0] / 2 + .35, 0, size[2] / 2 + .2), kind="furniture", **more)


def pohon_mangga(out):
    """.0175 m to a pixel of the drawing: 5.4 m high, a round crown on a short trunk that forks low."""
    H = Garden(); M = H.M; r = np.random.default_rng(5); n = 512; y, x = np.mgrid[:n, :n]
    bark = noise(n, (30, .10), (6, .10), (1, .05), seed=2); s = noise(n, (2, 1), seed=3); s = np.asarray(Image.fromarray(s[: n // 6]).resize((n, n), Image.BICUBIC)); M("Bark", image=image((112, 92, 74), bark + .16 * s), rough=.95); M("LeafTop", image=blade_picture((70, 116, 40), (118, 164, 62), (176, 200, 108), seed=1), rough=.42, double=True); M("LeafMid", image=blade_picture((48, 90, 34), (84, 132, 48), (140, 172, 84), seed=2), rough=.45, double=True); M("LeafDark", image=blade_picture((26, 54, 24), (44, 80, 32), (70, 104, 48), seed=3), rough=.6, double=True)
    y_ = np.mgrid[:128, :128][0] / 128; k = np.clip(1.2 - y_ * 1.9 + .2 * noise(128, (12, 1)), 0, 1)[..., None]; M("Mango", image=Image.fromarray((A([112, 158, 52]) * (1 - .55 * k) + A([206, 178, 70]) * .55 * k + 6 * noise(128, (1, .6))[..., None]).clip(0, 255).astype(np.uint8)), rough=.35, coat=.2); H.quiet += ["LeafTop", "LeafMid", "LeafDark", "Grass"]; M("Grass", (.20, .34, .08), .8, double=True)
    from perabot import tube
    def limb(path, r_, seg, step):
        m = tube(f(A(path, float)), r_, seg, 1, None, step=step); m.uv = np.stack([(m.p[:, 0] - .4 * m.p[:, 2]) * 1.6, (m.p[:, 1] + m.p[:, 2]) * 1.6], 1); H.put("Bark", m)
    # trunk: roots that spread, bumps, then forks into the crown
    a = np.linspace(0, 2 * np.pi, 33); rows = []; lump = noise(64, (4, 1), seed=9)
    def axis(v):
        return A([.05 * np.sin(v * 2.2), v, .04 * np.sin(v * 1.7 + 1)])
    for v in np.r_[0, .04, .10, .18, .30, .45, .65, .9, 1.2, 1.5, 1.75, 1.95]:
        rr = .215 + .06 * max(0, v - 1.2) - .26 * max(0, v - 1.6) + .36 * np.exp(-v / .13) * (.45 + .55 * np.clip(np.sin(3 * a + 1.1) + .5 * np.sin(5 * a), -.2, 1)) + .018 * lump[int(v * 28), (a / 2 / np.pi * 63).astype(int) % 63]; rows.append(axis(v) + np.stack([rr * np.sin(a), 0 * a, rr * np.cos(a)], 1))
    q = skin(A(rows)); fl = (q[2] * q[0] * [1, 0, 1]).sum(1).mean() < 0; H.put("Bark", turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], q[3] * [2, 2.4])); fork = axis(1.88)
    # the crown: tufts on lumps that together make a dome
    blobs = []
    for ring, (el, m) in enumerate(((-.42, 8), (-.05, 11), (.36, 10), (.76, 7), (1.15, 4))):
        for i in range(m):
            t = 2 * np.pi * (i + .5 * (ring % 2)) / m + r.normal(0, .10); e = el + r.normal(0, .05); s_ = r.uniform(.92, 1.06); blobs.append(A([0, 3.30, 0]) + A([2.02 * np.cos(e) * np.cos(t), 1.62 * np.sin(e), 1.95 * np.cos(e) * np.sin(t)]) * s_)
    blobs = A(blobs); limbs = 6; ang = np.arctan2(blobs[:, 2], blobs[:, 0]); knots = []
    for i in range(limbs):
        t = 2 * np.pi * i / limbs + .3; e = A([.95 * np.cos(t), 2.75 + .22 * (i % 2), .90 * np.sin(t)]); m = fork * .55 + e * .45 + A([.05 * np.cos(t * 3), -.10, .05 * np.sin(t * 2)]); limb([fork - A([0, .25, 0]), m, e], [.15, .115, .082], 12, .12); knots.append(e)
    e = A([.05, 3.5, 0]); limb([fork - A([0, .2, 0]), A([-.10, 2.7, .08]), e], [.15, .11, .07], 12, .12); knots.append(e); knots = A(knots)
    O, D, UPS, Z = [], [], [], []
    for b_ in blobs:
        k = knots[np.argmin(np.linalg.norm((knots - b_) * [1, .8, 1], axis=1) + 9 * (knots[:, 1] > b_[1] + .6))]; c = A([0, 3.0, 0]); m = (k + b_) / 2 + A([0, .10, 0]) + r.normal(0, .06, 3); H.bent("Bark", [k, m, b_], [.055, .038, .020], 7, step=.16); out_ = unit((b_ - c)[None])[0]
        for _ in range(23):
            d = unit((r.normal(0, 1, 3) + out_ * 1.05)[None])[0]; p = b_ + d * A([.70, .52, .70]) * r.uniform(.72, 1.05); O.append(p); D.append(unit((d * .7 + out_ * .5 + A([0, .35, 0]))[None])[0]); Z.append(np.linalg.norm((p - A([0, 3.2, 0])) / [2.7, 2.05, 2.65]))
            if r.random() < .30:
                H.bent("Bark", [b_, (b_ + p) / 2 + r.normal(0, .04, 3), p], [.014, .010, .006], 4, step=.3)
        O.append(b_); D.append(A([0, 1., 0])); Z.append(0)
    O, D, Z = A(O), A(D), A(Z); per = 9
    for lo, hi, mat in ((0, .74, "LeafDark"), (.74, .93, "LeafMid"), (.93, 9, "LeafTop")):
        keep = np.where((Z >= lo) & (Z < hi))[0]; o, d, up, l = [], [], [], []
        for i in keep:
            u = unit(np.cross(D[i], [.3, .1, 1])[None])[0]; v = np.cross(D[i], u); t0 = r.uniform(0, 6.28)
            for j in range(per):
                t = t0 + 2 * np.pi * j / per + r.normal(0, .12); rise = .25 + .75 * (j % 3 == 0) * r.random(); f_ = u * np.cos(t) + v * np.sin(t) + D[i] * rise; o.append(O[i] + D[i] * r.uniform(-.05, .02)); d.append(f_); up.append(D[i]); l.append(r.uniform(.30, .44))
        l = A(l); H.leaves(mat, o, d, up, l, l * .27, .34, .22, .40)
    # fruit on long stalks
    for t, y0, rr in ((.2, 2.45, 2.35), (1.0, 2.2, 2.2), (1.25, 2.3, 2.45), (2.2, 2.5, 2.3), (3.0, 2.3, 2.5), (3.2, 2.15, 2.35), (4.1, 2.4, 2.4), (5.2, 2.35, 2.3), (5.5, 2.2, 2.45), (.75, 3.1, 2.72), (1.9, 3.3, 2.70), (2.6, 3.0, 2.78), (1.45, 3.9, 2.35), (5.9, 3.2, 2.72)):
        p = A([rr * np.cos(t), y0, rr * np.sin(t)]); l = r.uniform(.30, .45); e = p - A([0, l, 0]); H.bent("Bark", [p + A([-.1 * np.cos(t), .15, -.1 * np.sin(t)]), p, e], .006, 5, step=.1); yaw = r.uniform(0, 6.28); g = []
        for u_ in np.linspace(0, 1, 11):
            w = .066 * np.sin(np.pi * u_ ** .82) ** .72; q_ = np.linspace(0, 2 * np.pi, 15); c_ = A([.022 * np.sin(u_ * 2.6) * np.cos(yaw), -u_ * .165, .022 * np.sin(u_ * 2.6) * np.sin(yaw)]); g.append(e + c_ + np.stack([w * np.sin(q_), 0 * q_, w * .86 * np.cos(q_)], 1))
        q = skin(A(g)); fl = (q[2] * (q[0] - e + A([0, .08, 0]))).sum(1).mean() < 0; H.put("Mango", turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], q[3] * [1, .98] + [0, .01]))
    # ferns that live on the trunk, soil and grass at its foot
    for t, v, s_ in ((2.4, 1.15, 1), (.3, .85, .8), (-1.2, 1.45, .9), (3.5, 1.6, .8), (1.2, 1.7, .7)):
        o_ = axis(v) + A([.20 * np.cos(t), 0, .20 * np.sin(t)]); m = 14; b_ = t + r.uniform(-1.2, 1.2, m); d = np.stack([np.cos(b_), r.uniform(.1, 1.3, m), np.sin(b_)], 1); H.leaves("LeafTop", np.tile(o_, (m, 1)), d, A([0, 1, 0]), r.uniform(.24, .38, m) * s_, .045, .55, .2)
    a = np.linspace(0, 2 * np.pi, 41)[:-1]; g = A([np.stack([t * (1.10 + .08 * np.sin(3 * np.r_[a, 0]) + .05 * np.sin(7 * np.r_[a, 0])) * np.cos(np.r_[a, 0]), .07 * (1 - t ** 2) + .002 + .012 * np.sin(9 * np.r_[a, 0] + 5 * t) * t * (1 - t), t * (.98 + .08 * np.sin(4 * np.r_[a, 0])) * np.sin(np.r_[a, 0])], 1) for t in np.linspace(0, 1, 9)]); q = skin(g); fl = q[2][:, 1].mean() < 0; H.put("Soil", turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], q[0][:, [0, 2]] / .6))
    m = 160; t = r.uniform(0, 6.28, m); d_ = r.uniform(.55, 1.05, m); H.leaves("Grass", np.stack([d_ * np.cos(t), 0 * t + .015, d_ * .92 * np.sin(t)], 1), np.stack([r.normal(0, .5, m), 1 + 0 * t, r.normal(0, .5, m)], 1), np.stack([np.cos(t), 0 * t, np.sin(t)], 1), r.uniform(.07, .17, m), .012, .3)
    H.block(-.3, .3, -.3, .3, 5.2); H.finish(f"{out}/pohon-mangga.glb", "pohon-mangga", (5.6, 5.5, 5.5), (1.6, 0, 2.2), kind="furniture", reach=.6, plain=("Mango",))


def lidah_mertua(out):
    H = Garden(); r = np.random.default_rng(4); n = 512; y, x = np.mgrid[:n, :n] / n; e = np.abs(x - .5) * 2; wob = noise(n, (18, .5), (5, .3), seed=2); b = np.clip(.5 + .9 * np.sin((y * 15 + wob * .9) * 2 * np.pi / 1.6 + 1.2 * np.sin(x * 9)) + .3 * noise(n, (2, 1), seed=3), 0, 1)[..., None]; c = A([44, 88, 46]) * (1 - b) + A([112, 150, 92]) * b; m = np.clip((e + .03 * wob - .76) / .05, 0, 1)[..., None]; c = c * (1 - m) + A([222, 208, 112]) * (1 + .05 * wob[..., None]) * m
    H.M("Snake", image=Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)), rough=.42, double=True); H.quiet += ["Snake"]; top = H.pot(.165, .27)
    for i in range(13):
        t = i * 2.4; rr = .085 * np.sqrt(i / 12); h = [.52, .47, .50, .42, .44, .36, .39, .33, .30, .35, .26, .23, .28][i]; o = A([rr * np.cos(t), top - .02, rr * np.sin(t)]); d = A([np.cos(t), 0, np.sin(t)]); lean = .02 + .19 * (i / 12) ** 1.1; tw = t + np.pi / 2 + r.normal(0, .5); rows = []; W = .070 * (.80 + .3 * r.random())
        for s in np.linspace(0, 1, 15):
            w = W * (.55 + .60 * np.sin(np.pi * min(1, .12 + s * .72))) * np.clip((1 - s) / .30, 0, 1) ** .75 * .9 + .0004; a_ = tw + .7 * s * (1 if i % 2 else -1); u = A([np.cos(a_), 0, np.sin(a_)]); v = np.cross(u, UP); k = np.linspace(-1, 1, 7); rows.append(o + d * lean * s ** 1.5 + A(UP) * h * s + k[:, None] * u * w / 2 + (k ** 2)[:, None] * v * w * .22)
        q = skin(A(rows), False); H.put("Snake", turn_in(*q[:3], q[3] * [1, h / .52 * .98] + [0, .01]))
    H.show("lidah-mertua", (.44, .76, .44), out, reach=.12)


def bougenville(out):
    H = Garden(); M = H.M; r = np.random.default_rng(8); top = H.pot(.165, .27); M("Bark", image=image((124, 98, 74), noise(256, (8, .12), (1, .08))), rough=.95); M("Leaf1", image=blade_picture((58, 104, 40), (100, 146, 58), (150, 184, 96)), rough=.5, double=True)
    n = 256; y, x = np.mgrid[:n, :n] / n; e = np.abs(x - .5) * 2; k = np.clip(noise(n, (20, .3), (3, .15)) + .5 + .3 * y, 0, 1)[..., None]; c = A([198, 36, 108]) * (1 - k) + A([238, 88, 156]) * k; v = np.exp(-(((y * 7 - e * 1.4) % 1 - .5) / .08) ** 2) * (1 - e) * .5 + np.exp(-(e / .04) ** 2); c = c * (1 - .25 * v[..., None]); M("Petal", image=Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)), rough=.6, double=True); M("Bloom", (.93, .90, .74), .6); H.quiet += ["Leaf1", "Petal", "Bloom"]
    tips = []
    def grow(p, d, l, w, depth):
        d = unit(d[None])[0]; q = p + d * l; m = (p + q) / 2 + r.normal(0, l * .10, 3); H.bent("Bark", [p, m, q], [w, w * .82, w * .66], 7 if depth < 2 else 5, step=.05); tips.append((depth, q, d)); 
        if depth < 3:
            for i in range(3 if depth else 2):
                t = r.uniform(0, 6.28) if depth else i * np.pi + .3; grow(q, d + .72 * A([np.cos(t), .22, np.sin(t)]), l * r.uniform(.66, .86), w * .62, depth + 1)
    for t in (.5, 2.6, 4.7):
        grow(A([.02 * np.cos(t), top - .01, .02 * np.sin(t)]), A([.55 * np.cos(t), 1, .55 * np.sin(t)]), .125, .011, 0)
    tips = [(k, q * [1, 1, 1], d) for k, q, d in tips if k >= 2]; P, D, U = [], [], []; L_, LD = [], []
    for k, q, d in tips:
        for _ in range(2 if k == 3 else 1):                     # a bloom: three papery bracts round tiny flowers
            c_ = q + r.normal(0, .022, 3) + d * .01; f_ = unit((d + r.normal(0, .5, 3) + A([0, .25, .0]))[None])[0]; u = unit(np.cross(f_, [.2, .3, 1])[None])[0]; v = np.cross(f_, u); t0 = r.uniform(0, 6)
            if r.random() < .84:
                for j in range(3):
                    t = t0 + j * 2.094; P.append(c_); D.append(f_ * .75 + u * np.cos(t) + v * np.sin(t)); U.append(f_)
                [H.rod("Bloom", c_, c_ + f_ * .020 + (u * np.cos(t0 + j * 2) + v * np.sin(t0 + j * 2)) * .006, .0016, 4) for j in range(3)]
        for _ in range(5):
            t = r.uniform(0, 6.28); L_.append(q - d * r.uniform(0, .08) + r.normal(0, .008, 3)); LD.append(A([np.cos(t), r.uniform(-.2, .5), np.sin(t)]))
    H.leaves("Petal", P, D, U, r.uniform(.038, .050, len(P)), .040, .10, .5, .30); H.leaves("Leaf1", L_, LD, A([0, 1, 0]), r.uniform(.035, .058, len(L_)), .030, .25, .25, .34); H.show("bougenville", (.66, .78, .66), out, reach=.12)


def paku_hias(out):
    H = Garden(); r = np.random.default_rng(6); top = H.pot(.150, .215, "Cement"); H.M("Fern", image=blade_picture((82, 134, 44), (142, 188, 78), (186, 212, 122), 16), rough=.5, double=True); H.quiet += ["Fern"]
    for i in range(34):
        u = i / 33; t = i * 2.4 + r.normal(0, .15); l = r.uniform(.25, .34) * (.82 + .3 * u); s = np.linspace(0, 1, 17); d = A([np.cos(t), 0, np.sin(t)]); sd = A([-d[2], 0, d[0]]); rise = 1.10 - .62 * u; dr = .22 + .55 * u; c = A([.05 * u * d[0], top - .01, .05 * u * d[2]]) + d * (l * (.28 + .68 * u) * s ** 1.15)[:, None] + A(UP) * (l * (rise * s - dr * s ** 2.4))[:, None]; w = .056 * np.sin(np.pi * np.clip(s * .93 + .05, 0, 1)) ** .7; ph = r.uniform(0, 6); rows = []
        for j, q in enumerate(s):
            k = np.linspace(-1, 1, 5); rows.append(c[j] + (k * w[j] / 2 * (1 + .16 * np.sin(q * 34 + ph)))[:, None] * sd + (np.abs(k) * w[j] * .12 + k ** 2 * np.sign(k) * .010 * np.sin(q * 34 + ph) * (w[j] / .056))[:, None] * A(UP))
        q = skin(A(rows), False); H.put("Fern", turn_in(*q[:3], q[3] * .98 + .01))
    H.show("paku-hias", (.62, .52, .62), out, reach=.10)


def sirih_gading(out):
    """Hangs from its hook at 1.85 m; the stand is a part of its own (node Tiang) that a game may hide."""
    H = Garden(); M = H.M; r = np.random.default_rng(9); T = 1.85; M("White", image=image((226, 226, 220), noise(256, (30, .04), (1, .02))), rough=.45); M("Metal", (.62, .64, .65), .35, .8); M("Iron", (.03, .032, .035), .5, .4); n = 256; k = np.clip(noise(n, (14, .8), (4, .5), seed=3) * 1.4 - .9, 0, .8)[..., None]; c = np.asarray(blade_picture((62, 122, 46), (112, 168, 70), (170, 206, 120), 6), float); M("Pothos", image=Image.fromarray((c * (1 - k) + A([214, 222, 140]) * k).clip(0, 255).astype(np.uint8)), rough=.35, coat=.1, double=True); M("Vine", (.20, .32, .09), .6); H.quiet += ["Pothos"]
    y0 = T - .62; rp, hp = .125, .15; H.lathe("White", (0, y0, 0), [(0, 0), (0, .085), (.010, .092), (.115, .118), (.118, .128), (.150, .131), (.153, .124), (.150, .118), (.125, .112)], 40); H.lathe("Soil", (0, y0 + .128, 0), [(0, .115), (.010, 0)], 24)
    for i in range(3):
        t = 2 * np.pi * i / 3 + .5; H.rod("Metal", (.124 * np.cos(t), y0 + .145, .124 * np.sin(t)), (.004 * np.cos(t), T - .125, .004 * np.sin(t)), .0022, 6); H.turned("Metal", (.124 * np.cos(t), y0 + .138, .124 * np.sin(t)), UP, [(0, .005), (.012, .005), (.014, 0)], 8)
    H.turned("Metal", (0, T - .135, 0), UP, [(0, .003), (0, .010), (.022, .010), (.028, .005), (.03, 0)], 14); H.bent("Metal", [(0, T - .112, 0), (0, T - .075, 0), (.022, T - .055, 0), (.030, T - .028, 0), (.018, T - .006, 0), (-.004, T - .002, 0), (-.022, T - .014, 0), (-.026, T - .030, 0)], .0042, 9, step=.006)
    O, D, U, S = [], [], [], []
    for i in range(46):                                         # the bush on top
        t = r.uniform(0, 6.28); d = A([np.cos(t), 0, np.sin(t)]); q = A([0, y0 + .13, 0]) + d * r.uniform(.02, .10); e = q + d * r.uniform(.02, .10) + A([0, r.uniform(.04, .15), 0]); H.bent("Vine", [q, (q + e) / 2 + A([0, .02, 0]), e], .0018, 4, step=.05); O.append(e); D.append(d + A([r.normal(0, .3), r.uniform(-.7, .1), r.normal(0, .3)])); U.append(A([0, 1, 0]) + d * .6); S.append(r.uniform(.055, .085))
    for i, l in enumerate((.62, .30, .48, .22, .55, .36, .26, .44, .20, .33, .50, .24)):
        t = 2 * np.pi * i / 12 + r.normal(0, .12); d = A([np.cos(t), 0, np.sin(t)]); sd = A([-d[2], 0, d[0]]); s = np.linspace(0, 1, 9); ph = r.uniform(0, 6); p = [A([0, y0 + .14, 0]) + d * .07, A([0, y0 + .185, 0]) + d * .125] + [A([0, y0 + .15, 0]) + d * (.155 + .045 * np.sin(q * 2.6)) + sd * .028 * np.sin(q * 5 + ph) - A(UP) * l * q for q in s[1:]]; H.bent("Vine", p, .0022, 5, step=.03); q = smooth(p, False, 10); m = max(4, int(l / .042))
        for j in range(m + 1):
            z = q[min(len(q) - 1, int((j + .6) / (m + 1) * len(q)))]; side = 1 if j % 2 else -1; dd = d * .55 + sd * side * r.uniform(.5, 1) - A(UP) * r.uniform(.35, .9); e = z + dd * .022; H.rod("Vine", z, e, .0012, 4); O.append(e); D.append(dd); U.append(d + A([0, .5, 0])); S.append(r.uniform(.050, .078) * (1 - .35 * j / m))
    S = A(S); H.leaves("Pothos", O, D, U, S, S * .82, .25, .22, .20)
    H.pivot("Tiang", (0, 0, 0)); N = "Tiang"; z = -.34; H.bent("Iron", smooth([(0, .02, z), (0, .9, z), (0, T + .06, z), (0, T + .22, z * .72), (0, T + .20, z * .28), (0, T + .05, 0), (0, T - .003, 0), (0, T + .022, .025)], False, 10), .009, 9, N, step=.03)
    for t in (.52, 2.62, 4.71):
        H.bent("Iron", [(0, .16, z), (.10 * np.cos(t), .06, z + .10 * np.sin(t)), (.24 * np.cos(t), .008, z + .24 * np.sin(t))], .008, 8, N, step=.03)
    H.info["hang"] = [0, T, 0]; H.block(-.05, .05, z - .05, z + .05, T); H.show("sirih-gading", (.52, 2.1, .80), out, reach=.10)


ALL = {"pohon-mangga": pohon_mangga, "lidah-mertua": lidah_mertua, "bougenville": bougenville, "paku-hias": paku_hias, "sirih-gading": sirih_gading}
if __name__ == "__main__":
    for n_ in sys.argv[2:] or ALL:
        ALL[n_](sys.argv[1])
