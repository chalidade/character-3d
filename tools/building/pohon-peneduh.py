"""Two shade trees of Indonesian roads: angsana with yellow flowers over an iron grate, and ketapang kencana in tiers over a square of grass.
.0155 m to a pixel of the drawing. Leaves are cards with a picture of a whole twig. pohon-peneduh.py out_folder [angsana|ketapang-kencana ...]"""
from tanaman import *
from perabot import tube


LIGHT = False                                                            # light copies: fewer, larger cards and no thin twigs


def twig(kind, tone, n=512, seed=1, flowers=False):
    """A flat twig on a clear ground, its stalk at the bottom; painted at double size."""
    r = np.random.default_rng(seed); N = n * 2; im = Image.new("RGBA", (N, N), (*tone[0], 0)); d = ImageDraw.Draw(im); wood_ = (96, 78, 54, 255); col = lambda: tuple(int(v) for v in A(tone[0]) + (A(tone[1]) - A(tone[0])) * r.random()) + (255,)
    def leaf(p, t, l, w, c):
        u, v = A([np.sin(t), -np.cos(t)]), A([np.cos(t), np.sin(t)]); s = np.linspace(0, 1, 12); b = w * np.sin(np.pi * s ** (.85 if kind == "angsana" else 1.35)) ** .8; q = [tuple(p + u * l * a + v * e) for a, e in zip(s, b)] + [tuple(p + u * l * a - v * e) for a, e in zip(s[::-1], b[::-1])]; d.polygon(q, fill=c); k = tuple(int(x * .80) for x in c[:3]) + (255,); d.polygon([tuple(p + u * l * a - v * e) for a, e in zip(s, b)] + [tuple(p + u * l)], fill=tuple(int(x * .90) for x in c[:3]) + (255,)); d.line([tuple(p), tuple(p + u * l * .93)], fill=tuple(min(255, int(x * 1.22)) for x in c[:3]) + (255,), width=3)
    def side(p, t, l, m, big):
        u = A([np.sin(t), -np.cos(t)]); d.line([tuple(p), tuple(p + u * l)], fill=wood_, width=7)
        for i in range(m):
            for e in (-1, 1):
                leaf(p + u * l * (i + .7 + .12 * e) / m, t + e * r.uniform(.85, 1.15), big * r.uniform(.82, 1.08) * (1 - .25 * i / m), big * .20, col())
        leaf(p + u * l, t, big, big * .21, col())
    base = A([N / 2, N * .99]); d.line([tuple(base), (N / 2, N * .30)], fill=wood_, width=12)
    if kind == "angsana":
        for y, t, l in ((.86, -1.15, .32), (.80, 1.1, .33), (.64, -.95, .33), (.58, .92, .32), (.42, -.62, .28), (.38, .60, .28), (.32, 0, .24)):
            side(A([N / 2, N * y]), t, N * l, 5, N * .130)
    else:
        for y, t, l in ((.90, -1.25, .30), (.86, 1.2, .32), (.72, -1.05, .36), (.68, 1.0, .35), (.52, -.85, .32), (.48, .82, .32), (.36, -.4, .27), (.34, .42, .27), (.32, 0, .24)):
            side(A([N / 2, N * y]), t, N * l, 7, N * .078)
    if flowers:
        for _ in range(15):
            c = A([N * r.uniform(.2, .8), N * r.uniform(.12, .62)])
            for _ in range(7):
                p = c + r.normal(0, N * .024, 2); R_ = N * .016; [d.ellipse((*(p + R_ * .9 * A([np.cos(a), np.sin(a)]) - R_ * .72), *(p + R_ * .9 * A([np.cos(a), np.sin(a)]) + R_ * .72)), fill=(250, 200 + int(r.integers(-14, 14)), 44, 255)) for a in np.arange(5) * 1.2566 + r.random()]; d.ellipse((*(p - R_ * .4), *(p + R_ * .4)), fill=(206, 130, 24, 255))
    return im.resize((n, n), Image.LANCZOS)


class Tree(Garden):
    def foliage(self, kind, tones, seed=1):
        """One picture with four twigs: sunlit, middle, shaded, and in flower."""
        n = 512; im = Image.new("RGBA", (2 * n, 2 * n)); [im.paste(twig(kind, tones[min(k, 2) if k < 3 else 0], n, seed + k, k == 3 and kind == "angsana"), ((k % 2) * n, (k // 2) * n)) for k in range(4)]
        im = im.resize((n, n), Image.LANCZOS) if LIGHT else im; self.M("Leaves", image=im, rough=.62); m = self.B.g.g["materials"][self.B.mats["Leaves"]]; m.update(alphaMode="MASK", alphaCutoff=.38); self.quiet += ["Leaves"]; self.cards = []

    def card(self, o, d, up, l, w, n, cell, bow=.12):
        self.cards.append((o, d, up, l, w, n, cell, bow))

    def grow(self):
        """All cards become one mesh, each seen from both sides with the same light."""
        if LIGHT:
            self.cards = [(o, d, u, l * 1.45, w * 1.45, n, c, b) for i, (o, d, u, l, w, n, c, b) in enumerate(self.cards) if i % 5 in (0, 2)]
        O, D, U, l, w, N, C, W = (A([c[i] for c in self.cards], float) for i in range(8)); D = unit(D); S_ = unit(np.cross(D, U)); T = np.cross(S_, D); P, NN, UV = [], [], []; e = 2 / 1024
        for t, x in ((0, -.5), (0, .5), (.55, -.5), (.55, .5), (1, -.5), (1, .5)):
            P.append(O + D * (l * t)[:, None] + S_ * (w * x)[:, None] + T * (l * W * (4 * t * (1 - t) - 1.3 * t * t))[:, None]); NN.append(unit(N + .25 * S_ * x + .15 * D * (t - .5))); UV.append(np.stack([(C % 2) * .5 + e + (x + .5) * (.5 - 2 * e), 1 - ((C // 2) * .5 + e + (1 - t) * (.5 - 2 * e))], 1))
        m = len(O); p, nn, uv = (np.stack(v, 1).reshape(m * 6, -1) for v in (P, NN, UV)); t = A([(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)]); t = np.vstack([t, t[:, ::-1]]); self.put("Leaves", turn_in(p, (t[None] + (np.arange(m) * 6)[:, None, None]).reshape(-1, 3), nn, uv))

    def limb(self, path, r_, seg=9, step=.18):
        if LIGHT and max(r_) < .05:
            return
        q = smooth([tuple(v) for v in path], False, 3 if LIGHT else 6) if len(path) > 2 else A(path, float); seg = 6 if LIGHT else seg; w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(r_)), r_); d = unit(np.gradient(q, axis=0)); u = unit(np.cross(d, [.31, .17, 1.])); v = np.cross(d, u); a = np.linspace(0, 2 * np.pi, seg + 1); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        g = q[:, None] + w[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None]); p, t, n = skin(g)[:3]
        if np.einsum("ij,ij->i", n, p - np.repeat(q, seg + 1, 0)).mean() < 0:
            t, n = t[:, ::-1], -n
        self.put("Bark", turn_in(p, t, n, np.stack([np.tile(a / 2 / np.pi, len(q)) * max(1, round(max(r_) * 7)), np.repeat(k, seg + 1) * .8], 1)))

    def trunk(self, r0, r1, h, axis, flare, waves, seed, tex=(3, .8)):
        a = np.linspace(0, 2 * np.pi, 41); lump = noise(64, (5, 1), seed=seed); rows = []
        for v in np.r_[0, .05, .12, .22, .36, .55, .8, np.linspace(1.1, h, 7)]:
            rr = r0 + (r1 - r0) * v / h + flare * np.exp(-v / .22) * (.40 + .6 * np.clip(np.sin(waves * a + 1) + .4 * np.sin((waves + 2) * a), -.3, 1.1)) + r0 * .05 * lump[int(v * 16) % 64, (a / 2 / np.pi * 63).astype(int) % 63]; rows.append(axis(v) + np.stack([rr * np.sin(a), 0 * a, rr * np.cos(a)], 1))
        rows += [axis(h + dy) + (rows[-1] - axis(h)) * k for dy, k in ((r1 * .35, .86), (r1 * .62, .60), (r1 * .75, .25))]; q = skin(A(rows)); fl = (q[2] * (q[0] - A([axis(y) for y in q[0][:, 1]])) * [1, 0, 1]).sum(1).mean() < 0; self.put("Bark", turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], np.stack([q[3][:, 0] * tex[0], q[0][:, 1] * tex[1]], 1)))

    def looks(self, bark, seed=2):
        n = 1024; s = noise(n, (3, 1), seed=seed); s = s[: n // 18]; s = np.asarray(Image.fromarray(np.vstack([s, s[::-1]])).resize((n, n), Image.BICUBIC)); g = noise(n, (9, 1), seed=seed + 1); g = g[: n // 10]; g = np.asarray(Image.fromarray(np.vstack([g, g[::-1]])).resize((n, n), Image.BICUBIC)); self.M("Bark", image=image(bark, .13 * s - .26 * np.exp(-(g / .16) ** 2) + noise(n, (60, .06), (2, .05), seed=seed)), rough=.95)
        self.M("Kerb", image=image((168, 168, 162), noise(512, (40, .06), (6, .05), (1, .05), seed=5)), rough=.93); self.M("Joint", (.16, .16, .15), .9); self.M("Iron", image=image((92, 96, 98), noise(256, (20, .10), (2, .06), seed=7)), rough=.55, metal=.6); self.M("Grass", (.16, .30, .06), .85, double=True); self.quiet += ["Grass"]

    def frame(self, w, t=.24, h=.15):
        """A square of kerb stones."""
        k = w / 2
        for x0, x1, z0, z1 in ((-k, k, k - t, k), (-k, k, -k, -k + t), (-k, -k + t, -k + t, k - t), (k - t, k, -k + t, k - t)):
            self.soft("Kerb", ((x0 + x1) / 2, h / 2 - .02, (z0 + z1) / 2), (x1 - x0, h + .04, z1 - z0), .018, 1.4)
        for s in (-1, 1):
            self.box("Joint", -.004, .004, 0, h + .001, s * (k - t / 2) - t / 2 - .001, s * (k - t / 2) + t / 2 + .001, skip="d"); self.box("Joint", s * (k - t / 2) - t / 2 - .001, s * (k - t / 2) + t / 2 + .001, 0, h + .001, -.004, .004, skip="d")
        self.block(-k, k, k - t, k, h); self.block(-k, k, -k, -k + t, h); self.block(-k, -k + t, -k, k, h); self.block(k - t, k, -k, k, h)


def angsana(out):
    H = Tree(); r = np.random.default_rng(3); H.looks((116, 98, 80)); H.foliage("angsana", (((86, 138, 48), (140, 186, 74)), ((58, 106, 40), (100, 148, 58)), ((46, 88, 36), (76, 122, 48))))
    axis = lambda v: A([.10 * np.sin(v * 1.1), v, .07 * np.sin(v * .9 + 1)]); H.trunk(.39, .37, 2.75, axis, .62, 5, 4); top = axis(2.6)
    X, Y = lambda u: (u - 398) * .0155, lambda v: (930 - v) * .0155; blobs = []                 # lumps of leaves: x, y, z, size
    for u, v, z, s in ((400, 392, 0, 1.25), (305, 420, .9, 1.05), (520, 425, .7, 1.05), (210, 480, .3, 1.1), (365, 478, 2.0, 1.15), (495, 465, 2.0, 1.15), (605, 495, .3, 1.1), (160, 590, .4, 1.1), (300, 595, 2.6, 1.15), (450, 550, 3.1, 1.15), (545, 600, 2.6, 1.15), (645, 590, .5, 1.1), (235, 685, 1.7, .95), (590, 682, 1.6, .95), (410, 650, 3.4, .9),
                       (320, 425, -1.5, 1.1), (480, 430, -1.6, 1.1), (240, 500, -1.9, 1.1), (560, 500, -1.9, 1.1), (400, 500, -2.7, 1.2), (190, 610, -1.9, 1.1), (610, 610, -1.9, 1.1), (300, 600, -3.2, 1.15), (500, 600, -3.2, 1.15), (400, 680, -3.4, .95), (260, 690, -2.2, .9), (550, 690, -2.2, .9)):
        blobs.append((A([X(u), Y(v), z]), s * 1.12))
    knots = []
    for i in range(7):
        t = 2 * np.pi * i / 7 + .25; e = A([1.75 * np.cos(t), 4.35 + .35 * (i % 2), 1.65 * np.sin(t)]); m = top * .5 + e * .5 + A([.12 * np.cos(t * 2), -.22, .1 * np.sin(t * 3)]); H.limb([top - A([0, .45, 0]), m, e], [.25, .19, .125], 12); knots.append(e)
    e = A([.1, 5.3, 0]); H.limb([top - A([0, .4, 0]), A([-.15, 4.0, .1]), e], [.27, .20, .12], 12); knots.append(e); knots = A(knots); mid = A([0, 4.6, 0])
    for c, s in blobs:
        k = knots[np.argmin(np.linalg.norm(knots - c, axis=1) + 9 * (knots[:, 1] > c[1] + .9))]; ce = c - A([0, .30 * s, 0]); H.limb([k, (k + ce) / 2 + A([0, -.05, 0]) + r.normal(0, .10, 3), ce], [.105, .07, .035], 8, .25)
        for _ in range(5):
            d = unit((r.normal(0, 1, 3) * [1, .5, 1] + A([0, .3, 0]))[None])[0]; e = ce + d * s * .75; H.limb([ce, (ce + e) / 2 + r.normal(0, .06, 3), e], [.032, .012], 5, .4)
        out_ = unit((c - mid)[None])[0]
        for j in range(92):
            d = unit((r.normal(0, 1, 3) + out_ * .30 + A([0, .30, 0]))[None])[0]; q = c + d * A([1.0, .62, 1.0]) * s * r.uniform(.55, .92); under = d[1] < -.25; deep = (d @ out_) < -.35; cell = 2 if deep or under else (3 if r.random() < .16 and d[1] > .1 else 0 if d[1] > .15 or r.random() < .35 else 1); g = unit((d * .9 + r.normal(0, .55, 3) + A([0, -.25, 0]))[None])[0]; l = r.uniform(.62, .88); H.card(q - g * l * .45, g, d + r.normal(0, .25, 3), l, l * .95, unit((d + A([0, .75, 0]) + out_ * .4)[None])[0], cell)
    H.grow()
    # square of kerb stones round an iron grate with two rings of slots
    H.frame(2.7, .22, .15); w = 2.7 / 2 - .22; plate = rect(-w, -w, w, w).difference(Point(0, 0).buffer(.64, 24)); cuts = []
    for i in range(0 if LIGHT else 44):
        for a0, a1, wd in ((.70, .84, .016), (.88, 1.06, .021)):
            cuts.append(affinity.rotate(rect(a0, -wd, a1, wd), i * 360 / 44 + (4 if a0 > .8 else 0), origin=(0, 0)))
    H.solid("Iron", plate.difference(unary_union(cuts) if cuts else Polygon()), (0, .095, 0), R, B, .025, tex=.6, grid=.6); H.sheet("Joint", rect(-w, -w, w, w), (0, .03, 0), R, B, 1); H.lathe("Soil", (0, 0, 0), [(.075, .66), (.10, .62), (.14, .3), (.16, 0)], 24)
    H.turned("Iron", (0, .118, 0), UP, [(0, .675), (.012, .672), (.012, .645), (0, .642)], 40); H.floor(-w, w, -w, w, .12); H.block(-.40, .40, -.40, .40, 9)
    H.finish(f"{out}/angsana.glb", "angsana", (10.2, 9.3, 9.6), (1.9, 0, 2.4), kind="furniture", reach=1.2)


def ketapang(out):
    H = Tree(); r = np.random.default_rng(9); H.looks((132, 116, 96), 6); H.foliage("ketapang", (((104, 152, 56), (156, 196, 84)), ((70, 122, 50), (114, 162, 66)), ((54, 100, 44), (88, 136, 58))), 11)
    axis = lambda v: A([.05 * np.sin(v * 1.0), v, .04 * np.sin(v * .8 + 1)]); H.trunk(.225, .18, 3.0, axis, .34, 5, 8, (2, .9)); H.limb([axis(v) for v in (2.9, 4.2, 5.6, 7.0, 8.2, 8.9)], [.182, .165, .13, .09, .05, .02], 12)
    for y, rad_, arms, up_, low in ((3.75, 3.7, 9, .95, 0), (4.75, 2.2, 6, .6, 1), (5.75, 4.3, 10, 1.05, 0), (6.6, 2.4, 6, .55, 1), (7.55, 3.05, 8, .75, 0), (8.35, 1.6, 6, .45, 0), (8.85, .8, 5, .25, 0)):
        t0 = r.uniform(0, 6)
        for i in range(arms):
            t = t0 + 2 * np.pi * i / arms + r.normal(0, .08); d = A([np.cos(t), 0, np.sin(t)]); sd = A([-d[2], 0, d[0]]); L_ = rad_ * r.uniform(.86, 1.05); o = axis(y - up_); at = lambda s: o + d * L_ * s + A(UP) * (up_ * (1 - (1 - s) ** 2.4) + .05 * np.sin(s * 5)); H.limb([at(s) for s in (0, .25, .5, .75, .97)], [.028 * rad_ ** .6 + .012, .03, .010], 7, .3); tw = []
            for s in np.linspace(.30, 1, max(4, int(L_ * 2.2))):
                w = L_ * .36 * np.sin(np.pi * min(1, .12 + s * .80)) ** .8
                for e in (-1, 1):
                    q = at(s); z = q + sd * e * w + d * w * .5 + A([0, r.uniform(-.02, .10), 0]); H.limb([q, z], [.012, .004], 4, .5) if s < .95 else None; tw += [(q + (z - q) * k, sd * e * .8 + d * .8) for k in np.linspace(.25, 1, max(2, int(w / .30)))]
                tw.append((at(s), d + sd * r.normal(0, .3)))
            for q, g in tw:
                for j in range(2):
                    g_ = unit((g + r.normal(0, .35, 3) * [1, .35, 1] + A([0, .02 - .12 * j, 0]))[None])[0]; l = r.uniform(.50, .74); edge = np.linalg.norm((q - o)[[0, 2]]) / rad_; cell = 2 if (j and r.random() < .75) or low else (0 if edge > .45 or r.random() < .5 else 1); H.card(q - g_ * l * .30 - A([0, .07 * j, 0]), g_, A([0, 1, 0]) + r.normal(0, .22, 3), l, l * .95, unit((A([0, 1, 0]) + d * .35)[None])[0], cell, .06)
    H.grow(); H.frame(2.3, .20, .15); w = 2.3 / 2 - .20; g = A([[(x, .10 + .035 * np.exp(-(x * x + z * z) * 2) + .006 * np.sin(9 * x + 7 * z), z) for x in np.linspace(-w, w, 15)] for z in np.linspace(w, -w, 15)]); im = noise(512, (24, 1), seed=3)[..., None]; k = np.clip(.62 + .35 * im + .15 * noise(512, (2, 1), seed=4)[..., None], 0, 1); H.M("Turf", image=Image.fromarray((A([104, 82, 58]) * (1 - k) + A([92, 116, 48]) * k + 7 * noise(512, (1, 1))[..., None]).clip(0, 255).astype(np.uint8)), rough=1)
    q = skin(g, False); fl = q[2][:, 1].mean() < 0; H.put("Turf", turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], q[3] * 1.4)); m = 60 if LIGHT else 420; x, z = r.uniform(-w + .05, w - .05, (2, m)); keep = np.hypot(x, z) > .34; x, z = x[keep], z[keep]; m = len(x); H.leaves("Grass", np.stack([x, 0 * x + .095, z], 1), np.stack([r.normal(0, .4, m), 1 + 0 * x, r.normal(0, .4, m)], 1), np.stack([r.normal(0, 1, m), 0 * x, r.normal(0, 1, m)], 1), r.uniform(.06, .20, m), .010, .3)
    H.floor(-w, w, -w, w, .10); H.block(-.24, .24, -.24, .24, 9); H.finish(f"{out}/ketapang-kencana.glb", "ketapang-kencana", (8.9, 9.3, 8.9), (1.7, 0, 2.2), kind="furniture", reach=1.2)


ALL = {"angsana": angsana, "ketapang-kencana": ketapang}
if __name__ == "__main__":
    LIGHT = "--ringan" in sys.argv; names = [a for a in sys.argv[2:] if a != "--ringan"]
    for n_ in names or ALL:
        ALL[n_](sys.argv[1])
