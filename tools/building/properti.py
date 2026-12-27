"""Things for a street or a room: a traffic light that works, a banana tree, a suitcase with a telescopic handle and a savings tin."""
import sys
from scipy.ndimage import gaussian_filter1d as gaussian
from bagian import *

A = np.array


def lampu(out):
    """Traffic light on a pole with an arm over the road, and a street lamp behind it. .00504 m to a pixel of the drawing."""
    H = Shop(); M, box = H.M, H.box; Y = lambda v: (1405 - v) * .00504
    M("Pole", image=image((150, 156, 162), noise(256, (20, .03), (1, .012))), rough=.45, metal=.15); M("Grey", (.42, .45, .48), .5, .4); M("Black", (.035, .038, .042), .5); M("Cable", (.03, .032, .035), .6); M("Hood", (.022, .024, .027), .55, double=True); M("Foot", image=stained((158, 154, 144), 5, 512, amount=.6), rough=.95); M("Kerb", image=stained((172, 168, 158), 9, 512, amount=.5), rough=.95); M("Grass", image=image((96, 104, 52), noise(256, (9, .12), (1.2, .22))), rough=1); M("Blades", (.16, .21, .055), .9, double=True)
    n = 128; y, x = np.mgrid[:n, :n] / n * 2 - 1; r2 = x ** 2 + y ** 2; dots = .72 + .28 * np.clip(np.cos(x * 40) * np.cos(y * 40) + .5, 0, 1); lens = (dots * np.clip(1.12 - .55 * r2, 0, 1))[..., None]
    for name, off, on in (("merah", (96, 22, 20), (255, 34, 22)), ("kuning", (112, 76, 18), (255, 170, 20)), ("hijau", (16, 62, 44), (20, 235, 120))):
        H.M(name, image=Image.fromarray((A(off) * lens).astype(np.uint8)), rough=.25); g = H.B.g; m = g.g["materials"][H.B.mats[name]]; m.update(emissiveTexture=dict(index=g.texture(Image.fromarray((A(on) * lens).astype(np.uint8)), "JPEG")["index"]), emissiveFactor=[1, 1, 1], extras=dict(signal=name)); H.quiet.append(name)
    H.lamp("Lamp", (.80, .82, .80), (1, .86, .58), 2.4)

    def head(c, along, order):
        """Three lights in a row from c along a direction, facing the street."""
        c, u = A(c, float), A(along, float); s = .37; v = np.cross(F, u); H.soft("Black", c + u * s, np.abs(u) * s * 3 + np.abs(v) * .40 + A(F) * .20, .025)
        for i, name in enumerate(order):
            p = c + u * s * i; H.soft("Black", p + A(F) * .10, np.abs(u) * (s - .012) + np.abs(v) * .385 + A(F) * .03, .01); H.turned("Black", p + A(F) * .11, F, [(0, .160), (.03, .160), (.03, .143), (.012, .143)], 32)
            k = np.linspace(0, 2 * np.pi, 33)[:-1]; ring = np.stack([np.cos(k), np.sin(k)], 1); q = A([[0, 0], *ring]); d = .035 * (1 - (q ** 2).sum(1)); P = p + q[:, :1] * A(R) * .145 + q[:, 1:] * A(UP) * .145 + A(F) * (.125 + d)[:, None]; H.put(name, turn_in(P, [(0, j + 1, (j + 1) % 32 + 1) for j in range(32)], A([[a * .4, b * .4, .9] for a, b in q]), (q + 1) / 2))
            a = np.linspace(-.28, np.pi + .28, 21); H.put("Hood", loft([f(np.stack([p + A([.155 * np.cos(t), .155 * np.sin(t), .11 + z * (.10 + .13 * np.clip(np.sin(t) + .28, 0, 1))]) for z in (0, .5, 1)])) for t in a]))

    # island: kerb stones around grass
    iw = Polygon(smooth([(-1.0, -.62), (.2, -.66), (1.35, -.62), (1.72, 0), (1.35, .62), (.2, .66), (-1.0, .62), (-1.18, 0)], n=6)); H.solid("Kerb", iw.difference(iw.buffer(-.16)), (0, 0, 0), R, B, .14, tex=1.2); H.sheet("Grass", iw.buffer(-.15), (0, .12, 0), R, B, .5, .4)
    ring = A(iw.buffer(-.0).exterior.coords)[::6]
    for q in ring:
        c = A([.27, 0]); d = unit((c - q)[None])[0]; H.bar("Grey", (q[0], .1405, -q[1]), (d[0], 0, -d[1]), 0, .16, 0, .001, -.004, .004)
    plants(H, -.95, 1.4, -.42, .42, .11, 40, 3, (.03, .08), "Blades"); H.quiet.append("Blades"); H.floor(-1.1, 1.6, -.6, .6, .14); H.block(-.30, .30, -.30, .30, 6.4); H.block(.52, .98, -.33, .13, 5.2)
    # main pole
    top = Y(112); H.quad("Foot", (-.34, .1, .34), (.34, .1, .34), (.29, .30, .29), (-.29, .30, .29)); H.quad("Foot", (.34, .1, .34), (.34, .1, -.34), (.29, .30, -.29), (.29, .30, .29)); H.quad("Foot", (.34, .1, -.34), (-.34, .1, -.34), (-.29, .30, -.29), (.29, .30, -.29)); H.quad("Foot", (-.34, .1, -.34), (-.34, .1, .34), (-.29, .30, .29), (-.29, .30, -.29)); H.sheet("Foot", rect(-.29, -.29, .29, .29), (0, .30, 0), R, B)
    H.lathe("Pole", (0, .30, 0), [(0, 0), (0, .235), (.022, .235), (.022, .118), (top - .36, .088), (top - .36, .096), (top - .30, .096), (top - .30, 0)], 28)
    for k in range(8):
        t = k * np.pi / 4 + .39; d = A([np.cos(t), 0, np.sin(t)]); H.solid("Pole", Polygon([(.10, 0), (.215, 0), (.115, .26), (.09, .26)]), (0, .32, 0) - np.cross(d, UP) * .006, d, UP, .012, back=True); H.lathe("Grey", (d[0] * .20 * 1, .322, d[2] * .20) if k % 2 else (np.cos(t + .39) * .19, .322, np.sin(t + .39) * .19), [(0, 0), (0, .020), (.03, .020), (.03, 0)], 6)
    # arm
    ya = Y(338); rise = .055; arm = lambda x: A([x, ya + rise * x, 0.]); H.soft("Pole", (0, ya, 0), (.30, .30, .26), .03); H.soft("Pole", (.22, ya + .01, 0), (.20, .20, .20), .03); L_ = 5.55; H.bent("Pole", [arm(.2), arm(2.5), arm(L_)], [.082, .070, .055], 18, step=1.); u = unit(A([[1, rise, 0]]))[0]
    for x in (.86, 2.0):
        H.turned("Grey", arm(x) - u * .03, u, [(0, 0), (0, .088), (.06, .086), (.06, 0)], 20)
    H.turned("Grey", arm(L_), u, [(-.01, .058), (.02, .058), (.02, 0)], 18); H.rod("Cable", (0, Y(186), 0), arm(2.95) + A([0, .09, 0]), .012, 6); H.turned("Grey", (0, Y(186) - .04, 0), UP, [(0, 0), (0, .098), (.08, .097), (.08, 0)], 20); H.turned("Grey", arm(2.95) - u * .04, u, [(0, 0), (0, .082), (.08, .080), (.08, 0)], 18)
    c = arm(4.22) + A([0, 0, .19]); head(c, u, ("hijau", "kuning", "merah"))
    for x in (4.35, 4.85):
        H.turned("Grey", arm(x) - u * .025, u, [(0, 0), (0, .078), (.05, .078), (.05, 0)], 18); H.bar("Grey", arm(x), R, -.03, .03, -.05, .05, 0, .12)
    # the bent conduit with a camera
    H.bent("Pole", [(.16, Y(532), .02), (.17, Y(470), .02), (.25, Y(400), .02), (.50, Y(350), .02), (.86, arm(.86)[1] - .11, .02), (1.45, arm(1.45)[1] - .13, .02)], .026, 8, step=.12); H.soft("Grey", (1.60, arm(1.6)[1] - .14, .02), (.30, .11, .14), .02); H.turned("Black", (1.75, arm(1.6)[1] - .14, .02), R, [(0, .045), (.02, .045), (.02, 0)], 16)
    H.bent("Cable", [(.16, Y(530), .02), (.19, Y(585), .03), (.13, Y(612), .04), (.05, Y(600), .10), (.03, Y(560), .10)], .020, 7, step=.06)
    # boxes on the pole
    box("Pole", -.36, -.11, Y(530), Y(438), -.12, .12); box("Grey", -.35, -.12, Y(524), Y(444), .12, .128); box("Black", -.32, -.29, Y(462), Y(455), .128, .134); H.bent("Cable", [(-.24, Y(530), 0), (-.23, Y(560), 0), (-.12, Y(578), 0), (-.05, Y(585), 0)], .018, 7, step=.08)
    box("Pole", -.10, .08, Y(1206), Y(1134), .10, .20); H.turned("Black", (-.01, Y(1152), .20), F, [(0, .02), (.012, .02), (.012, 0)], 14); H.bent("Cable", [(-.02, Y(1206), .15), (-.02, Y(1240), .15), (.06, Y(1254), .10)], .014, 6, step=.06)
    for v in (460, 512, 1060, 1180, 1250):
        H.lathe("Grey", (0, Y(v) - .02, 0), [(0, 0), (0, .118 - .03 * (1405 - v) / 1290 + .004), (.04, .118 - .03 * (1405 - v) / 1290 + .004), (.04, 0)], 24)
    # lower head, for who waits at the line
    cy = Y(847); head((-.02, cy, .30), UP, ("hijau", "kuning", "merah"))
    for y_ in (cy - .27, cy + 1.01):
        box("Black", -.05, .01, y_ - .03, y_ + .03, .05, .32)
    # street lamp
    px, pz = .75, -.10; H.lathe("Foot", (px, .10, pz), [(0, 0), (0, .24), (.36, .17), (.36, 0)], 4); H.lathe("Pole", (px, .44, pz), [(0, .062), (3.4, .044), (3.4, 0)], 18); lx = lambda u_: px + (u_ - 425) * .0062; H.bent("Pole", [(px, 3.80, pz), (px, Y(560), pz), (lx(440), Y(490), pz), (lx(485), Y(430), pz), (lx(550), Y(393), pz), (lx(612), Y(377), pz)], [.044, .042, .040, .038, .036, .034], 14, step=.15)
    e = A([lx(612), Y(377), pz]); rows = []
    for t in np.linspace(0, 1, 13):
        w, h = .13 * np.sin(np.pi * (.12 + .82 * t)) ** .6, .055 * np.sin(np.pi * (.15 + .8 * t)) ** .6; k = np.linspace(0, np.pi, 13); rows.append(f(np.stack([0 * k + e[0] - .04 + .62 * t, e[1] + .012 + .05 * t + h * np.sin(k), e[2] + w * np.cos(k)], 1)))
    m = loft(rows); H.put("Pole", m if m.n[:, 1].mean() < 0 else Mesh(m.p, m.t[:, ::-1], -m.n, m.uv)); q = [r_[0] for r_ in rows] + [r_[-1] for r_ in rows[::-1]]; pl = Polygon([(-(a[0]), a[2]) for a in q]).buffer(0); H.solid("Grey", affinity.scale(pl, 1, 1), (0, e[1] + .020, 0), F, R, .015, back=True); gl = pl.intersection(rect(-9, e[0] + .16, 9, e[0] + .52)).buffer(-.015); H.sheet("Lamp", affinity.scale(gl, -1, 1, origin=(0, 0)), (0, e[1] + .016, 0), B, R)
    H.finish(out, "lampu-merah", (6.7, top, 1.35), (1.2, 0, 1.9), kind="furniture", reach=.6, use=dict(on="Ganti lampu", off="Ganti lampu"), cycle=[["merah", 12], ["hijau", 10], ["kuning", 3]])


def pisang(out):
    """Banana tree with a bunch of fruit and two young shoots."""
    H = Shop(); M = H.M; r = np.random.default_rng(12); S = .0036; P = lambda u, v, z=0: A([(u - 590) * S, (1345 - v) * S, z])

    def leaf_im(a, b, seed, burnt=0):
        """Veins run from the rib to the edge; u goes along the leaf, v from the rib outwards."""
        n = 512; g = np.random.default_rng(seed); u = np.mgrid[:n, :n][1] / n; v = np.mgrid[:n, :n][0] / n; w = gaussian(g.standard_normal(n), 1.2); w2 = gaussian(g.standard_normal(n), 9); s = .5 + .5 * np.clip(w2 / np.abs(w2).max() * 1.4, -1, 1)
        c = A(a) * (1 - s)[None, :, None] + A(b) * s[None, :, None]; c = c * (1 + .10 * (w / w.std()))[None, :, None] * (.90 + .16 * v)[..., None]
        if burnt:
            e = np.clip((u - .45) * 1.2 + noise(n, (22, .30), seed=seed), 0, 1) * np.clip(v * 1.5 - .25, 0, 1); c = c * (1 - e[..., None] * burnt) + A((196, 142, 40)) * e[..., None] * burnt
        return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
    M("LeafA", image=leaf_im((72, 122, 42), (118, 162, 56), 1), rough=.5, double=True); M("LeafB", image=leaf_im((62, 108, 48), (96, 142, 66), 2), rough=.5, double=True); M("LeafC", image=leaf_im((84, 128, 44), (138, 164, 58), 3, .9), rough=.55, double=True); M("Rib", (.36, .47, .13), .5)
    n = 512; y, x = np.mgrid[:n, :n] / n; k = np.clip(.5 + .38 * noise(n, (50, 1), (4, .35), seed=4) + .9 * (.42 - y), 0, 1)[..., None]; st = (A((118, 86, 50)) * k + A((142, 150, 72)) * (1 - k)) * (1 + .10 * gaussian(np.random.default_rng(5).standard_normal(n), 1.5)[None, :, None] / .4 * .5); M("Stem", image=Image.fromarray(np.clip(st[::-1], 0, 255).astype(np.uint8)), rough=.75)
    M("Dry", image=image((158, 116, 76), noise(256, (3, .10), (1, .06))), rough=.95, double=True); M("Fruit", image=image((120, 160, 56), noise(256, (40, .06), (2, .03))), rough=.45, coat=.1); M("Tip", (.10, .085, .035), .8); M("Flower", image=image((112, 38, 62), noise(256, (12, .10), (1, .05))), rough=.5, double=True); M("Soil", image=image((92, 64, 44), noise(512, (20, .12), (3, .14), (1, .12))), rough=1); M("Grass", (.20, .32, .07), .8, double=True)
    H.quiet += ["LeafA", "LeafB", "LeafC", "Grass"]

    def leaf(path, width, mat, face, tears=5, bare=.18, droop=.30, rib=.022):
        """A leaf along a curve: bare stalk first, then two halves that the wind has torn. face: which way its top looks."""
        q = smooth(path, False, 24); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = l / l[-1]; at = lambda s: A([np.interp(s, t, q[:, i]) for i in range(3)]); H.bent("Rib", [at(s) for s in np.linspace(0, .985, 14)], np.interp(np.linspace(0, 1, 14), [0, bare, 1], [rib * 1.5, rib, rib * .16]), 7, step=.12); tan = unit(np.gradient(q, axis=0)); face = A(face, float)
        prof = lambda s: width * np.clip(np.sin(np.pi * np.clip(s, 0, 1) ** .82), 0, 1) ** .52 * (1 - .14 * s)
        for side in (-1, 1):
            cuts = np.sort(np.r_[0, 1, np.clip((np.arange(1, tears) + r.uniform(-.38, .38, tears - 1)) / tears, .05, .96)])
            for c0, c1 in zip(cuts[:-1], cuts[1:]):
                sag = droop + r.uniform(-.10, .22); m = max(3, int(np.ceil((c1 - c0) * 26))); deep = r.uniform(.35, .85); rows = []
                for i, s in enumerate(np.linspace(c0, c1, m)):
                    tt = bare + (1 - bare) * s; o = at(tt); d = A([np.interp(tt, t, tan[:, j]) for j in range(3)]); d = unit(d[None])[0]; sd = unit(np.cross(d, face)[None])[0] * side; up = np.cross(sd, d) * side; w = prof(s) + .004; row = []
                    for v in np.linspace(0, 1, 6):
                        pinch = (min(s - c0, c1 - s) / max(c1 - c0, 1e-6) < .02) * np.clip((v - (1 - deep)) / deep, 0, 1) * .030 * (1 if i == 0 else -1) * (0 < s < 1); th = .42 - (.42 + sag * 2.4) * v ** 1.1; row.append(o + sd * w * v * np.cos(th * .8) + up * w * (.30 * v - (.30 + sag) * v ** 2) + d * (pinch + .16 * w * v))
                    rows.append(f(A(row)))
                h = loft(rows); vv = np.linspace(0, 1, 6); h.uv = np.stack([np.repeat(np.linspace(c0, c1, m), 6), np.tile(vv, m)], 1); H.put(mat, h)

    # soil
    a = np.linspace(0, 2 * np.pi, 49); rows = []
    for t in np.linspace(0, 1, 12):
        e = 1 + .10 * np.sin(3 * a + 1) + .06 * np.sin(7 * a); bump = noise(64, (3, 1), seed=8)[int(t * 50), (a / 2 / np.pi * 62).astype(int) % 62] * .016 * np.sin(np.pi * t); rows.append(f(np.stack([1.0 * t * e * np.cos(a), .13 * (1 - t ** 1.6) + bump + .004 * (t < 1), .72 * t * e * np.sin(a)], 1)))
    m = loft(rows); m = m if m.n[:, 1].mean() < 0 else Mesh(m.p, m.t[:, ::-1], -m.n, m.uv); m.uv = np.stack([m.p[:, 2], m.p[:, 0]], 1) / .7; H.put("Soil", m)
    # stem out of leaf sheaths
    stem = [P(592, 1330), P(592, 1100), P(588, 900), P(583, 760), P(580, 640), P(575, 560)]; H.bent("Stem", stem, [.150, .125, .108, .098, .085, .055], 20, step=.12)
    for v0, v1, t, w in ((1330, 1130, .9, .16), (1330, 1190, 2.4, .13), (1320, 1010, -1.0, .15), (1200, 860, -.4, .12), (1120, 880, 2.7, .11), (960, 760, .5, .11), (900, 720, 3.6, .10), (840, 700, 1.7, .09)):       # sheaths that peel off
        d = A([np.cos(t), 0, np.sin(t)]); sd = A([-np.sin(t), 0, np.cos(t)]); rows = []
        for s in np.linspace(0, 1, 9):
            c = P(590, v0 + (v1 - v0) * s); rad = np.interp(c[1], [0, .9, 1.6, 2.3], [.158, .128, .112, .10]); k = np.linspace(-1, 1, 7) * w / rad * (1 - s) ** .6; off = .05 * max(s - .72, 0) ** 2 * 14; rows.append(f(np.stack([c + (d * np.cos(e) + sd * np.sin(e)) * (rad + off) - A(UP) * max(s - .80, 0) * 1.1 for e in k])))
        H.put("Dry" if v0 < 1000 or r.random() < .6 else "Stem", loft(rows))
    # leaves: end points from the drawing, with depth added
    big = [([(575, 600, 0), (540, 480, .02), (440, 250, .05), (330, 65, .10)], .235, "LeafA", (.3, .1, 1), 7, .22), ([(580, 600, 0), (600, 470, -.03), (660, 270, -.12), (745, 95, -.22)], .215, "LeafB", (-.3, .1, 1), 6, .22), ([(590, 620, 0), (640, 510, .06), (800, 350, .22), (1010, 285, .40)], .20, "LeafA", (0, 1, .55), 6, .26), ([(595, 640, .02), (680, 540, .20), (900, 420, .60), (1130, 450, .85)], .21, "LeafC", (0, 1, .4), 7, .20), ([(570, 610, 0), (500, 500, .12), (270, 330, .40), (45, 330, .62)], .215, "LeafA", (0, 1, .5), 7, .22), ([(565, 620, 0), (470, 545, -.20), (250, 490, -.62), (40, 575, -.95)], .20, "LeafB", (0, 1, .3), 6, .20), ([(560, 650, .03), (440, 598, .16), (240, 660, .40), (75, 815, .50)], .19, "LeafC", (-.2, 1, .45), 6, .22), ([(585, 610, 0), (620, 480, -.25), (700, 340, -.80), (760, 350, -1.45)], .21, "LeafB", (0, 1, -.2), 6, .22), ([(575, 610, 0), (520, 470, -.25), (440, 330, -.70), (380, 330, -1.30)], .20, "LeafA", (0, 1, -.2), 6, .22), ([(585, 640, .05), (610, 540, .30), (650, 470, .80), (640, 600, 1.35)], .19, "LeafA", (0, 1, .1), 6, .24)]
    for pts, w, mat, face, tears, bare in big:
        leaf([P(*p) for p in pts], w * 1.32, mat, face, tears, bare)
    leaf([P(577, 600), P(575, 480, .03), P(585, 330, .02), P(600, 230, -.02)], .05, "LeafA", (1, .1, .4), 1, .3, .9, .016)       # one still rolled up
    # fruit
    rach = [P(565, 640, .05), P(535, 592, .12), P(490, 600, .19), P(464, 670, .22), P(452, 800, .23), P(440, 930, .23), P(437, 960, .23)]; H.bent("Rib", rach, [.034, .034, .032, .030, .026, .018, .016], 10, step=.05); q = smooth(rach, False, 20)
    for v0, count, big_ in ((705, 11, 1.05), (752, 12, 1.05), (800, 12, 1.0), (846, 11, .95), (885, 9, .85)):
        c = q[np.argmin(np.abs(q[:, 1] - P(0, v0)[1]) + 9 * (q[:, 0] > P(520, 0)[0]))]
        for row in range(2):
            for i in range(count):
                t = 2 * np.pi * (i + .5 * row) / count + r.uniform(-.06, .06); d = A([np.cos(t), 0, np.sin(t)]); l = .180 * big_ * r.uniform(.92, 1.06); o = c + A([0, -.035 * row, 0]); s = np.linspace(0, 1, 7); out_ = .026 + (.150 - .035 * row) * np.sin(s * np.pi * .50) ** .9; hgt = -.022 * np.sin(np.pi * np.clip(s * 1.6, 0, 1)) + l * .80 * s ** 2.1; pts = o + d * out_[:, None] + A(UP) * hgt[:, None]
                H.bent("Fruit", pts, A([.009, .014, .024, .028, .027, .018, .007]) * big_, 6, step=.06); H.rod("Tip", pts[-1], pts[-1] + (pts[-1] - pts[-2]) * .25, .0055, 5)
    e = q[-1]; H.lathe("Flower", e - A([0, .30, 0]), [(0, 0), (.02, .014), (.08, .043), (.15, .062), (.21, .064), (.26, .048), (.30, .018), (.30, 0)], 18)
    for t, op in ((.2, .75), (3.3, .8), (1.7, .22), (4.8, .3)):          # bracts, two of them lifted
        d = A([np.cos(t), 0, np.sin(t)]); sd = A([-np.sin(t), 0, np.cos(t)]); rows = []
        for s in np.linspace(0, 1, 9):
            w = .062 * np.sin(np.pi * (.18 + .82 * s)) ** .8 + .001; o = e + d * (.020 + op * .15 * s ** .9 + .05 * np.sin(np.pi * s)) - A(UP) * (.02 + (.22 - .10 * op) * s); rows.append(f(np.stack([o + sd * w * k - d * .30 * w * k * k for k in np.linspace(-1, 1, 7)])))
        H.put("Flower", loft(rows))
    # shoots
    for x0, v0, h, z, ls in ((690, 1170, .30, .16, ((620, 920, .05, .10), (752, 900, -.04, .035), (872, 945, .10, .10), (885, 1140, .32, .085), (530, 990, .36, .095))), (528, 1230, .2, .30, ((395, 1110, .34, .075), (497, 1100, .28, .02), (598, 1095, .36, .07), (415, 1250, .5, .055), (570, 1215, .55, .035)))):
        b_, c = P(x0 - (18 if x0 > 600 else -8), 1335, z), P(x0, v0, z); H.bent("Stem", [b_, (b_ + c) / 2, c], [.070 * h / .3, .052 * h / .3, .022], 12, step=.1)
        for u, v, z1, w in ls:
            e = P(u, v, z1 if x0 < 600 else z + z1); m = c * .45 + e * .55 + A([0, .16 * h / .3, 0]); g = unit((e - c)[None])[0]; leaf([c - A([0, .05, 0]), m, e], w, "LeafA" if r.random() < .6 else "LeafB", (.2, .5, 1) if abs(g[1]) > .7 else (0, 1, .5), 3, .24, .22, .010)
    plants(H, -.55, .55, -.2, .45, .05, 8, 4, (.12, .28), "Grass"); H.block(-.17, .17, -.17, .17, 4)
    H.finish(out, "pohon-pisang", (4.0, 4.7, 2.8), (1.5, 0, 1.6), kind="furniture", reach=.4, plain=("Dry",))


def koper(out):
    """Upright suitcase of ballistic cloth on four twin wheels."""
    H = Shop(); M = H.M; n = 256; y, x = np.mgrid[:n, :n]; weave = image((50, 72, 112), .10 * np.where((x // 4 + y // 4) % 2, 1, -1) * np.where((x // 4 + y // 4) % 2, np.sin(x * np.pi / 2), np.sin(y * np.pi / 2)) + noise(n, (30, .015), (1, .04)))
    M("Cloth", image=weave, rough=.8); M("Black", (.030, .032, .036), .5); M("Rubber", (.022, .023, .025), .65); M("Zip", image=image((24, 25, 28), .30 * np.where((x // 8) % 2, 1, -1)), rough=.55); M("Metal", (.60, .62, .64), .25, .9); M("Plate", (.10, .095, .085), .35, .6); W, HH, D, y0 = .46, .66, .26, .075; yc = y0 + HH / 2; H.soft("Cloth", (0, yc, 0), (W, HH, D), .035, .06)

    def loop(z, w, h, rad, c=(0, 0), k=9, open_=False):
        """A rounded rectangle round (x, y) = c at depth z."""
        a = np.linspace(0, np.pi / 2, k); q = np.vstack([np.stack([sx * (w / 2 - rad) + rad * np.cos(a + o), sy * (h / 2 - rad) + rad * np.sin(a + o)], 1) for sx, sy, o in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, np.pi * 1.5))]); q = np.vstack([q, q[:1]]); return np.stack([q[:, 0] + c[0], q[:, 1] + c[1], 0 * q[:, 0] + z], 1)
    for z in (.045, .005):                                          # two zips all the way round
        H.bent("Zip", loop(z, W + .004, HH + .004, .036, (0, yc)), .0065, 6, step=.04)
    for z in (-D / 2 + .012, D / 2 - .012):
        H.bent("Black", loop(z, W - .016, HH - .016, .030, (0, yc)), .0055, 6, step=.04)
    zf = D / 2; pw, ph = .355, .575; H.soft("Cloth", (.012, y0 + .028 + ph / 2, zf - .006), (pw, ph, .040), .018, .06); p = loop(zf + .008, pw + .004, ph, .045, (.012, y0 + .028 + ph / 2)); H.bent("Black", p, .0055, 6, step=.04); t = y0 + .028 + ph; H.soft("Cloth", (.012, y0 + .222, zf + .012), (pw - .03, .370, .022), .010, .06); H.bent("Black", [(-.155, t - .185, zf + .018), (.012, t - .182, zf + .020), (.18, t - .185, zf + .018)], .004, 5, step=.04); H.soft("Cloth", (.012, t - .172, zf + .012), (pw - .03, .022, .024), .008, .06)
    H.soft("Metal", (.145, t - .172, zf + .025), (.034, .013, .004), .0018); H.soft("Black", (.012, t - .095, zf + .015), (.072, .050, .008), .0035); H.soft("Plate", (.012, t - .095, zf + .019), (.058, .036, .005), .002)
    for s in (-1, 1):                                               # sliders at the top of the pocket
        H.soft("Metal", (.012 + s * .010, t - .004, zf + .014), (.012, .010, .008), .003); H.bent("Black", [(.012 + s * .012, t - .008, zf + .018), (.012 + s * .020, t - .024, zf + .017), (.012 + s * .024, t - .040, zf + .016)], .004, 6, step=.01)
    for sx in (-1, 1):                                              # corner guards
        for sz in (-1, 1):
            for sy in (-1, 1):
                H.soft("Black", (sx * (W / 2 - .024), yc + sy * (HH / 2 - (.030 if sy > 0 else .020)), sz * (D / 2 - .022)), (.056, .066 if sy > 0 else .048, .052), .024)
            x_, z_ = sx * (W / 2 - .045), sz * (D / 2 - .042); H.lathe("Black", (x_, .040, z_), [(0, 0), (0, .020), (.028, .024), (.042, .026), (.042, 0)], 16); H.soft("Black", (x_ + .006 * sx, .044, z_), (.018, .034, .036), .006)
            for e in (-1, 1):
                H.turned("Rubber", (x_ + e * .014 - .008, .027, z_ + .006), R, [(0, 0), (0, .018), (.002, .020), (.002, .025), (.005, .027), (.011, .027), (.014, .025), (.014, .020), (.016, .018), (.016, 0)], 24)
    top = y0 + HH; H.bent("Black", [(-.10, top - .002, .03), (-.085, top + .012, .03), (0, top + .022, .03), (.085, top + .012, .03), (.10, top - .002, .03)], .0095, 9, step=.012, flat=.6)
    for s in (-1, 1):
        H.soft("Black", (s * .098, top + .002, .03), (.034, .010, .026), .004); H.soft("Metal", (s * .02 + .06, top + .004, .046), (.022, .006, .010), .002)
    xs = -W / 2; H.bent("Black", [(xs + .002, yc - .10, -.055), (xs - .016, yc - .085, -.055), (xs - .022, yc, -.055), (xs - .016, yc + .085, -.055), (xs + .002, yc + .10, -.055)], .0095, 9, step=.012, flat=.7)
    for s in (-1, 1):
        H.soft("Black", (xs, yc + s * .100, -.055), (.010, .034, .028), .004)
    H.soft("Black", (xs - .004, top - .10, .075), (.010, .022, .016), .003); H.bent("Metal", [(xs - .008, top - .108, .075), (xs - .012, top - .120, .070), (xs - .010, top - .132, .075), (xs - .006, top - .120, .080), (xs - .008, top - .108, .075)], .0016, 5, step=.004); H.bent("Black", [(xs - .010, top - .130, .075), (xs - .010, top - .160, .075)], .005, 6, step=.01, flat=.5); H.soft("Black", (xs - .009, top - .205, .075), (.007, .098, .056), .003); H.soft("Plate", (xs - .0125, top - .200, .075), (.002, .066, .040), .0008)
    # telescopic handle: drawn pushed in, slides up
    up = .30; H.pivot("Gagang", (0, top, -.085), openShift=[0, up, 0]); N = "Gagang"
    for s in (-1, 1):
        H.soft("Black", (s * .085, top + .001, -.085), (.036, .010, .030), .004); H.rod("Metal", (s * .085, top - .42, -.085), (s * .085, top + .012, -.085), .0075, 12, N)
    H.bent("Rubber", [(-.085, top - .012, -.085), (-.086, top + .035, -.085), (-.078, top + .058, -.085), (-.055, top + .068, -.085), (0, top + .072, -.085), (.055, top + .068, -.085), (.078, top + .058, -.085), (.086, top + .035, -.085), (.085, top - .012, -.085)], .0135, 10, N, step=.012); H.soft("Black", (0, top + .083, -.085), (.030, .008, .014), .003, node=N)
    H.finish(out, "koper", (.50, top + .39, .30), (.62, 0, .32), kind="furniture", reach=.12, use=dict(on="Tarik gagang", off="Masukkan gagang"), open=True)


def celengan(out):
    """Savings tin with a wish list on its label and a banknote in the slot."""
    H = Shop(); M = H.M; RR, HH = .068, .205; w, h = 2048, 940; im = Image.new("RGB", (w, h), (250, 214, 212)); p = ImageDraw.Draw(im); g = np.random.default_rng(3); wave = lambda x0, x1, y0, y1, c: p.polygon([tuple(q) for q in smooth([(x0, y0 + 60), (x0 + (x1 - x0) * .3, y0), (x0 + (x1 - x0) * .7, y0 + 40), (x1, y0 + 10), (x1 - 10, (y0 + y1) / 2), (x1 - 40, y1), ((x0 + x1) / 2, y1 - 40), (x0 + 30, y1), (x0 - 20, (y0 + y1) / 2)])], fill=c)
    F_ = lambda f_, s: ImageFont.truetype(f_, s)
    for ox in (0, 1024):                                            # the same picture on both sides
        wave(ox + 40, ox + 980, 60, 900, (252, 246, 240)); p.ellipse((ox + 170, 190, ox + 340, 360), fill=(150, 200, 196)); p.ellipse((ox + 60, 30, ox + 150, 130), fill=(222, 110, 124)); p.line([(ox + 150, 0), (ox + 130, 60), (ox + 70, 220), (ox + 60, 420)], fill=(70, 60, 60), width=4); p.rounded_rectangle((ox + 90, 290, ox + 440, 800), 26, fill=(255, 251, 246)); p.text((ox + 112, 306), "Wishlist", (40, 42, 50), F_(BOLD, 74))
        for i in range(5):
            p.rounded_rectangle((ox + 105, 412 + i * 74, ox + 425, 468 + i * 74), 26, fill=((240, 158, 166), (240, 158, 166), (242, 170, 174), (246, 188, 186), (250, 208, 198))[i])
        p.text((ox + 480, 120), "Celengan", (206, 40, 46), F_(BLACK, 104)); t = F_(BOLD, 27)
        for i in range(12):
            for j in range(8):
                x, y = ox + 482 + j * 60, 268 + i * 50; p.rectangle((x, y, x + 52, y + 38), outline=(60, 60, 66), width=3, fill=(255, 253, 250)); p.text((x + 9, y + 4), ("2K", "5K", "10")[int(j > 4) + int(j > 6)], (50, 50, 56), t)
                if (i * 8 + j) in (0, 1, 2, 3, 5, 8, 9, 11, 17):
                    p.line((x + 6, y + 32, x + 46, y + 5), fill=(206, 40, 46), width=5)
        for cx, cy, s, c in ((40, 850, 95, (244, 190, 92)), (960, 60, 70, (244, 190, 92)), (20, 560, 70, (222, 110, 124))):
            for k in range(7):
                a = 2 * np.pi * k / 7; q = [(ox + cx + s * (l * np.cos(a) - b * np.sin(a)), cy + s * (l * np.sin(a) + b * np.cos(a))) for l, b in ((.1, 0), (.5, .2), (1, 0), (.5, -.2))]; p.polygon(q, fill=c)
        for k in range(6):
            x, y = ox + 200 + k * 34, 900 - k * 14; p.ellipse((x, y - 40, x + 22, y), fill=(236, 140, 140)); p.ellipse((x + 6, y + 4, x + 28, y + 40), fill=(236, 140, 140))
    M("Label", image=im, rough=.35, coat=.3); M("Tin", (.66, .67, .68), .28, .9); M("Dark", (.02, .02, .022), .8); n = 65; a = np.linspace(0, 2 * np.pi, n); y0, y1 = .008, HH - .010; d = np.stack([-np.sin(a), 0 * a, -np.cos(a)], 1) * [-1, 1, 1]
    P_ = np.vstack([d * RR + A([0, y, 0]) for y in (y0, y1)]); i = np.arange(n - 1); T = np.vstack([np.stack([i, i + 1, i + 1 + n], 1), np.stack([i, i + 1 + n, i + n], 1)]); uv = np.vstack([np.stack([.70 - a / 2 / np.pi, 0 * a + v], 1) for v in (.004, .996)]); c = np.cross(P_[T[0, 1]] - P_[T[0, 0]], P_[T[0, 2]] - P_[T[0, 0]]) @ d[0]; H.put("Label", turn_in(P_, T if c > 0 else T[:, ::-1], np.vstack([d, d]), uv))
    H.lathe("Tin", (0, 0, 0), [(.002, 0), (.002, RR - .004), (0, RR - .001), (.001, RR + .0022), (.004, RR + .003), (.008, RR + .002), (.009, RR)], 64); H.lathe("Tin", (0, HH - .011, 0), [(0, RR), (.002, RR + .002), (.007, RR + .003), (.010, RR + .0022), (.011, RR), (.010, RR - .003), (.004, RR - .004), (.003, RR - .010), (.005, RR - .013), (.005, 0)], 64)
    t = HH - .006; H.solid("Tin", rect(-.036, -.0055, .036, .0055).buffer(.002), (0, t, 0), R, B, .0012); H.solid("Dark", rect(-.033, -.0032, .033, .0032), (0, t, 0), R, B, .0015)
    nw, nh = 700, 360; no = Image.new("RGB", (nw, nh), (168, 206, 204)); p = ImageDraw.Draw(no); p.rectangle((12, 12, nw - 13, nh - 13), outline=(92, 142, 146), width=5)
    for k in range(9):
        p.ellipse((260 + k * 8, 60 + k * 8, 480 - k * 8, 300 - k * 8), outline=(110, 160, 162), width=2)
    p.text((40, 36), "20", (66, 118, 124), F_(BLACK, 92)); p.text((nw - 170, nh - 130), "20", (66, 118, 124), F_(BLACK, 84)); p.text((40, nh - 80), "UANG MAINAN", (66, 118, 124), F_(BOLD, 40)); M("Uang", image=no, rough=.8, double=True); H.pivot("Uang", (0, t, 0), openShift=[0, -.062, 0]); H.quiet.append("Uang")
    q = lambda x0, x1, z0, z1, u0, u1: H.put("Uang", turn_in(A([(x0, t - .012, z0 * .1), (x1, t - .012, z1 * .1), (x1 + .003, t + .052, z1), (x0 + .003, t + .058, z0)]), [(0, 1, 2), (0, 2, 3)], np.tile([0, 0, 1.], (4, 1)), [(u0, .02), (u1, .02), (u1, .98), (u0, .98)]), node="Uang"); q(-.030, .026, .010, .002, .02, .52); q(-.022, .026, -.012, .002, .98, .52)
    H.finish(out, "celengan", (.142, HH + .055, .142), (.45, 0, .1), kind="furniture", reach=.05, use=dict(on="Masukkan uang", off="Keluarkan uang"))


ALL = {"lampu-merah": lampu, "pohon-pisang": pisang, "koper": koper, "celengan": celengan}
if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](f"{sys.argv[1]}/{n}.glb")
