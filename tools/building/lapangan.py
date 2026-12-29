"""Three football pitches: on the village green, caged turf, a small-town stadium. python3 lapangan.py out-folder [name...]"""
from nusantara import *
from olahraga import *
from olahraga import _flat, _grain, _wood, jala, bola
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
from pajang import pajang

ALL = {}
def rumput_(rgb, seed=1, n=1024, amp=1.):
    """Short grass from above: thousands of blades."""
    g = np.random.default_rng(seed); im = Image.new("RGB", (n, n), tuple(int(v * .72) for v in rgb)); d = ImageDraw.Draw(im)
    for _ in range(26000):
        x, y, a, l = g.uniform(0, n), g.uniform(0, n), g.uniform(0, 2 * np.pi), g.uniform(8, 22); k = g.uniform(.72, 1.22); c = tuple(int(min(255, v * k * f)) for v, f in zip(rgb, (g.uniform(.9, 1.15), 1, .9)))
        for u in (-n, 0, n):
            if -30 < x + u < n + 30:
                d.line((x + u, y, x + u + l * np.cos(a), y + l * np.sin(a)), fill=c, width=2)
    return Image.fromarray(np.clip(np.asarray(im, float) * (1 + amp * noise(n, (120, .08), (30, .06), seed=seed))[..., None], 0, 255).astype(np.uint8))
g_ = lambda rgb, **k: (lambda M, n: M(n, image=rumput_(rgb, **k), rough=.95))
LOOK.update(RumputDesa=g_((112, 138, 62), seed=2, amp=1.6), SintetA=g_((62, 128, 58), seed=3, amp=.5), SintetB=g_((82, 150, 70), seed=4, amp=.5), StadA=g_((74, 126, 54), seed=5, amp=.8), StadB=g_((94, 148, 66), seed=6, amp=.8), TanahMerah=_grain((168, 112, 76), (60, .08), (9, .06), (2, .05), seed=4), TanahSisi=_grain((122, 82, 58), (40, .10), (6, .08), seed=9), Kapur=_flat((240, 240, 232), .9), GarisT=_flat((240, 242, 240), .85), KawatPagar=jala((150, 156, 160), dia=True, w=.055), PipaPagar=_flat((142, 148, 154), .45, .5), LintasMerah=_grain((178, 92, 74), (40, .05), (3, .05), seed=8), KursiBiru=_flat((36, 86, 176), .45), KursiMerah=_flat((190, 44, 42), .45), AtapBening=_flat((190, 214, 226), .12, 0, alpha=.40, double=True), BetonS=_grain((178, 178, 172), (50, .04), (5, .03), seed=3), SorotPutih=lambda M, n: M(n, (.98, .97, .92), .2, glow=(1.6, 1.55, 1.4)), AtapGal=lambda M, n: M(n, lin((176, 188, 200)), .45, .4, double=True))


def lapangan(name):
    def deco(fn):
        def make(out, n=name):
            H = Lapak(); H.isi = []; H.quiet += ["KawatPagar", "AtapBening", "SorotPutih", "SintetA", "SintetB", "StadA", "StadB", "GarisT", "Kapur"]; more = fn(H) or {}; more.setdefault("kind", "building"); more.setdefault("reach", .7); H.done(out, n, **more)
            if H.isi:
                pajang(f"{out}/{n}.glb", H.isi)
        ALL[name] = make; return fn
    return deco


def garis(L, W, w=.10, kotak=(6, 13), kecil=(2.4, 7), r=3.2, titik=4.4, busur=True):
    """All the lines of a pitch, L along x and W along z."""
    X, Z = L / 2, W / 2; ln = lambda *p: LineString(p).buffer(w / 2, cap_style=3, join_style=2); s = [box(-X, -Z, X, Z).difference(box(-X + w, -Z + w, X - w, Z - w)), ln((0, -Z), (0, Z)), Point(0, 0).buffer(r, 32).difference(Point(0, 0).buffer(r - w, 32)), Point(0, 0).buffer(.14)]
    for e in (-1, 1):
        for d, b in (kotak, kecil):
            if d:
                s.append(ln((e * X, -b / 2), (e * (X - d), -b / 2), (e * (X - d), b / 2), (e * X, b / 2)))
        s.append(Point(e * (X - titik), 0).buffer(.12))
        if busur:
            s.append(Point(e * (X - titik), 0).buffer(r, 32).difference(Point(e * (X - titik), 0).buffer(r - w, 32)).difference(box(min(e * X, e * (X - kotak[0])), -Z, max(e * X, e * (X - kotak[0])), Z)))
        s += [Point(e * X, k * Z).buffer(.7).difference(Point(e * X, k * Z).buffer(.7 - w)).intersection(box(-X, -Z, X, Z)) for k in (-1, 1)]
    return unary_union(s)


def ratakan(H, mat, s, y, t=.004, tex=1., grid=1.5):
    """A flat shape lying on the ground; s in (x, -z)."""
    H.solid(mat, s, (0, y, 0), R, B, t, tex=tex, grid=grid)


def alas(H, x0, x1, z0, z1, h, mat, sisi, tex=2.):
    s = box(x0, -z1, x1, -z0); H.sheet(mat, s, (0, h, 0), R, B, tex, .9)
    for o, a, w in (((x0, 0, z1), R, x1 - x0), ((x1, 0, z0), L, x1 - x0), ((x0, 0, z0), F, z1 - z0), ((x1, 0, z1), B, z1 - z0)):
        H.sheet(sisi, box(0, 0, w, h), o, a, UP, 1.5, .9)
    H.floor(x0, x1, z0, z1, h)


def belang(H, A, B_, L, W, n, y, lebih=0., tex=3.):
    """Mown stripes across the length."""
    X, Z = L / 2 + lebih, W / 2 + lebih; e = np.linspace(-X, X, n + 1)
    for i in range(n):
        H.sheet(A if i % 2 else B_, box(e[i], -Z, e[i + 1], Z), (0, y, 0), R, B, tex, 1.2)


def lubang(rng, n, x0, x1, z0, z1, r0, r1):
    """Blots with ragged edges: worn grass, bare earth."""
    out = []
    for _ in range(n):
        cx, cz, r = rng.uniform(x0, x1), rng.uniform(z0, z1), rng.uniform(r0, r1); out.append(noda(rng, cx, cz, r, r * rng.uniform(.5, 1)))
    return unary_union(out)


def noda(rng, cx, cz, a, b, n=90):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); k = 1 + sum(rng.uniform(.03, .16) / (1 + i * .25) * np.sin(i * t + rng.uniform(0, 7)) for i in range(2, 14)); k += rng.uniform(-.05, .05, n); return Polygon(np.stack([cx + a * k * np.cos(t), cz + b * k * np.sin(t)], 1)).buffer(0)


def pagar_kawat(H, p, q, h, y=0., step=3., cell=.16, tengah=True):
    """A chain-link fence between two corners (x, z)."""
    p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); u = (q - p) / l; a = np.array([u[0], 0, u[1]]); o = np.array([p[0], y, p[1]]); n = max(1, round(l / step)); H.sheet("KawatPagar", box(0, .04, l, h - .02), o, a, UP, cell, 3.)
    [H.rod("PipaPagar", o + a * l * i / n, o + a * l * i / n + np.array([0, h + .04, 0]), .035, 8) for i in range(n + 1)]; [H.rod("PipaPagar", o + np.array([0, k, 0]), o + a * l + np.array([0, k, 0]), .022, 6) for k in ((.05, h * .5, h) if tengah else (.05, h))]; c = .04; H.block(min(p[0], q[0]) - c, max(p[0], q[0]) + c, min(p[1], q[1]) - c, max(p[1], q[1]) + c, y + h)


def lampu_sorot(H, h=8., nx=3, ny=2, menara=False):
    """A floodlight mast shining towards +z."""
    H.box("BetonS", -.35, .35, 0, .30, -.35, .35); H.block(-.35, .35, -.35, .35, h); y = h
    if menara:
        c = lambda t: .30 * (1 - t) + .16 * t; pt = lambda t, i: np.array([c(t) * (1, 1, -1, -1)[i % 4], .3 + (h - .3) * t, c(t) * (1, -1, -1, 1)[i % 4]]); m = 9; [H.rod("PipaPagar", pt(0, i), pt(1, i), .035, 6) for i in range(4)]
        for j in range(m):
            [(H.rod("PipaPagar", pt(j / m, i), pt((j + 1) / m, i + 1), .014, 5), H.rod("PipaPagar", pt(j / m, i), pt(j / m, i + 1), .014, 5)) for i in range(4)]
    else:
        H.turned("PipaPagar", (0, .3, 0), UP, [(0, 0), (0, .16), (.03, .16), (.03, .09), (h - .3, .055), (h - .3, 0)], 14)
    w = nx * .52; [H.box("PipaPagar", -w / 2, w / 2, y + j * .50 - .03, y + j * .50 + .03, -.03, .03) for j in range(ny)]; [H.box("PipaPagar", x - .03, x + .03, y - .2, y + (ny - 1) * .5 + .05, -.09, -.03) for x in (-w * .3, w * .3)]
    for j in range(ny):
        for i in range(nx):
            with H.at((i - (nx - 1) / 2) * .52, y + j * .50 + .02, .14, pitch=32, solid=False):
                H.box("Hitam3", -.19, .19, -.15, .15, -.05, .05); H.box("SorotPutih", -.165, .165, -.125, .125, .05, .054); [H.box("Hitam3", x - .008, x + .008, -.14, .14, -.10, -.05) for x in np.linspace(-.16, .16, 7)]


def bangku_cadangan(H, l=4.2, kursi="KursiBiru"):
    """The dugout: a curved clear shell on steel hoops, a row of seats; it looks towards +z."""
    t = np.linspace(0, 1, 15); a = np.radians(8 + 108 * t); arc = np.stack([.72 - 1.30 * np.cos(a * .82), .0 + 2.12 * np.sin(np.clip(a * .95, 0, np.pi / 2)) ** .75], 1); arc = np.concatenate([[[-.56, .05]], arc]); arc[:, 0] = np.maximum(arc[:, 0], -.56)
    H.put("AtapBening", turn_in(*skin(np.array([[(x, y, z) for x in np.linspace(-l / 2, l / 2, 9)] for z, y in arc]), False, True)))
    for x in np.linspace(-l / 2, l / 2, 4):
        H.bent("BesiPutih", [(x, y, z) for z, y in arc], .024, 8, step=.10)
    for x in (-l / 2, l / 2):                                       # end walls
        H.sheet("AtapBening", Polygon([(z, y) for z, y in arc] + [(arc[-1][0], arc[-1][1]), (.35, .9), (.10, .05)]).buffer(0), (x, 0, 0), F, UP, 1., .6)
    H.box("PipaPagar", -l / 2, l / 2, .30, .35, -.22, -.17); [H.box("PipaPagar", x - .02, x + .02, .0, .30, -.22, -.17) for x in np.linspace(-l / 2 + .3, l / 2 - .3, 4)]; n = int(l / .52)
    for i in range(n):
        with H.at(-l / 2 + (i + .5) * l / n, .35, -.18):
            kursi_tribun(H, kursi)
    H.block(-l / 2, l / 2, -.58, -.42, 2.1); [H.block(x - .03, x + .03, -.5, .2, 2.) for x in (-l / 2, l / 2)]


def kursi_tribun(H, mat="KursiBiru"):
    """A moulded seat shell; its foot at the origin."""
    p = [(.24, .035), (.20, .065), (.02, .05), (-.12, .055), (-.17, .11), (-.20, .26), (-.215, .36)]; g = np.array([[(x * (1 - .10 * (j > 4)), y + .10 * abs(x) ** 1.5, z) for x in np.linspace(-.21, .21, 5)] for j, (z, y) in enumerate(p)]); q, t, n = skin(g)[:3]; H.put(mat, turn_in(q, t, n, q[:, [0, 2]])); q2 = q - n * .016; H.put(mat, turn_in(q2, t[:, ::-1], -n, q[:, [0, 2]])); H.box("Hitam3", -.05, .05, 0, .05, -.10, .10)
    H.info["seats"].append([0, .07, .03, 0])


def angka7(d, x, y, w, h, n, c, off=(56, 30, 26)):
    """A seven-segment digit on a picture."""
    on = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg"}[n]; t = w * .17; m = y + h / 2
    for k, r in dict(a=(x + t, y, x + w - t, y + t), g=(x + t, m - t / 2, x + w - t, m + t / 2), d=(x + t, y + h - t, x + w - t, y + h), f=(x, y + t, x + t, m - t / 2), b=(x + w - t, y + t, x + w, m - t / 2), e=(x, m + t / 2, x + t, y + h - t), c=(x + w - t, m + t / 2, x + w, y + h - t)).items():
        d.rectangle(r, fill=c if k in on else off)


def papan_elektronik(H, w=2.6, h=1.6, y=2.2, judul="LAPANGAN MERDEKA"):
    """An electronic scoreboard on two posts."""
    def gambar():
        W, K = 1024, int(1024 * h / w); im = Image.new("RGB", (W, K), (22, 24, 28)); d = ImageDraw.Draw(im); d.text((W / 2, K * .10), judul, (240, 240, 236), next(pt(q, BLACK) for q in range(90, 10, -2) if d.textlength(judul, font=pt(q, BLACK)) < W * .86), "mm"); d.text((W * .22, K * .26), "TUAN RUMAH", (240, 200, 60), pt(int(K * .075), BLACK), "mm"); d.text((W * .78, K * .26), "TAMU", (240, 200, 60), pt(int(K * .075), BLACK), "mm")
        angka7(d, W * .15, K * .36, W * .14, K * .36, 2, (255, 70, 40)); angka7(d, W * .71, K * .36, W * .14, K * .36, 1, (255, 70, 40)); [angka7(d, W * x, K * .40, W * .075, K * .22, n, (90, 230, 110), (28, 44, 30)) for x, n in ((.345, 6), (.43, 7), (.525, 1), (.61, 5))]; [d.ellipse((W * .512 - 6, K * q - 6, W * .512 + 6, K * q + 6), fill=(90, 230, 110)) for q in (.47, .55)]; d.text((W / 2, K * .74), "BABAK 2", (240, 240, 236), pt(int(K * .08), BLACK), "mm")
        [d.rectangle((W * .10 + i * W * .84 / 14, K * .85, W * .10 + i * W * .84 / 14 + 22, K * .85 + 22), fill=(255, 70, 40) if i in (0, 1, 9) else (56, 30, 26)) for i in range(14)]; return im
    [H.box("PipaPagar", x - .05, x + .05, 0, y + h, -.12, -.02) for x in (-w * .32, w * .32)]; H.box("Hitam3", -w / 2, w / 2, y, y + h, -.06, .06); H.pic(f"papan {judul}", gambar, (-w / 2 + .05, y + .05, .062), R, w - .1, h - .1, glow=.6); H.block(-w * .36, w * .36, -.12, 0, y + h)


def papan_iklan(H, w, h, words, back, ink):
    H.box("Hitam3", -w / 2, w / 2, 0, h, -.04, 0); H.pic("iklan " + words, lambda: nama(words, None, w=1024, h=int(1024 * h / w), back=back, ink=ink), (-w / 2, 0, .002), R, w, h); [H.beam("PipaPagar", (x, h * .9, -.04), (x, 0, -.5), .03, .03, R) for x in (-w * .35, w * .35)]; H.block(-w / 2, w / 2, -.1, .02, h)


# ----------------------------------------------------------------------------------------------------------------------------------------
@lapangan("lapangan-bola-kampung")
def _(H):
    L_, W = 34., 21.; X, Z = L_ / 2 + 3.0, W / 2 + 3.0; f = .30; rng = np.random.default_rng(5); alas(H, -X, X, -Z, Z, f, "RumputDesa", "TanahSisi", 2.6); H.tanjakan(6.2, 8.6, Z, Z + 1.0, f)
    tanah = unary_union([noda(rng, 0, 0, 5.2, 3.6), noda(rng, -14.6, 0, 3.4, 4.4), noda(rng, 14.6, .4, 3.6, 4.2), noda(rng, -7, 3.4, 3.2, 1.8), noda(rng, 7.6, -3.2, 3.4, 1.7), lubang(rng, 16, -15, 15, -9, 9, .5, 1.5), noda(rng, 7.4, -W / 2 - 1.9, 2.0, 1.6)]).difference(lubang(rng, 30, -15, 15, -9, 9, .15, .55)).intersection(box(-X + .3, -Z + .1, X - .3, Z - .3)); ratakan(H, "TanahMerah", tanah, f, .006, 1.6, .8)
    g = garis(L_, W, .10, (5.2, 11.5), (0, 0), 2.6, 4.2).difference(lubang(rng, 130, -17.5, 17.5, -11, 11, .08, .42)); ratakan(H, "Kapur", g, f + .006, .004, 1., 1.5)
    with H.at(-L_ / 2, f, 0, 90):
        gawang_bambu(H, 4.6, 2.1, 1.3)
    with H.at(L_ / 2, f, 0, -90):
        gawang_bambu(H, 4.6, 2.1, 1.3)
    for x in (-1, 1):
        for z in (-1, 1):
            with H.at(x * L_ / 2, f, z * W / 2, 20 * x):
                bendera_sudut(H, 1.45, True)
    for x, z, l, yaw in ((-13.5, -Z + .35, 7, 0), (6.4, -Z + .35, 5.5, 0), (14.5, -Z + .35, 6, 0), (-X + .35, 5.5, 6, 90), (-X + .35, -7.5, 5, 90), (X - .35, -6, 7, 90), (X - .35, 6.5, 6.5, 90), (-12, Z - .35, 7, 0), (13.5, Z - .35, 6.5, 0)):
        with H.at(x, f, z, yaw, solid=False):
            pagar_rel(H, l)
        a, b = (l / 2, .06) if yaw == 0 else (.06, l / 2); H.block(x - a, x + a, z - b, z + b, f + .95)
    with H.at(-3.2, f, -Z + 1.5):
        gubuk(H)
    with H.at(-8.0, f, -Z + .9, 8):
        papan_kayu(H)
    H.isi += [("Sepeda parkir 1", "sepeda-jengki", 2.6, f, Z - 1.1, 70, {}), ("Sepeda parkir 2", "sepeda-onthel", 3.5, f, Z - 1.15, 76, {})]; H.block(1.9, 4.2, Z - 1.8, Z - .4, f + 1.0)
    with H.at(1.8, f, .9, solid=False):
        bola(H)
    pts = [(rng.uniform(-X + .2, X - .2), rng.choice([-1, 1]) * rng.uniform(Z - 1.6, Z - .1), f) for _ in range(70)] + [(rng.choice([-1, 1]) * rng.uniform(X - 1.5, X - .1), rng.uniform(-Z, Z), f) for _ in range(44)]; gulma(H, [p for p in pts if not (5.8 < p[0] < 9 and p[2] and p[1] > 0) and not (-5.2 < p[0] < -1.2 and p[1] < -Z + 3)], .75, 4)
    return dict(stand=(4.9, 0, Z + 1.6))


LOOK["Ilalang"] = _flat((118, 146, 66), .85, double=True)


def gulma(H, pts, s=1., seed=1):
    g = np.random.default_rng(seed)
    for x, z, y in pts:
        for i in range(7):
            H.blade("Ilalang", np.array([x + g.uniform(-.10, .10), y, z + g.uniform(-.10, .10)]), g.uniform(0, 2 * np.pi), s * g.uniform(.18, .48), .020, g.uniform(.9, 1.3), g.uniform(.5, 1.2), 4, .2)


def pagar_rel(H, l, h=.95):
    """A low bamboo rail fence."""
    n = max(2, round(l / 1.5)); g = np.random.default_rng(int(l * 10))
    for i in range(n + 1):
        x = -l / 2 + l * i / n; bambu_(H, np.array([x, 0, 0]), np.array([x + g.uniform(-.03, .03), h + g.uniform(-.04, .08), g.uniform(-.03, .03)]), .045, "Bamboo"); [H.coil("Rope", x, y, .03, .062, .008, .05, 3) for y in ()]
    for y in (.38, .76):
        bambu_(H, np.array([-l / 2 - .15, y + g.uniform(-.03, .03), .055]), np.array([l / 2 + .15, y + g.uniform(-.03, .03), .055]), .036, "Bambu2")


def gubuk(H):
    """A thatched shelter with a bench for whoever waits to play."""
    w, d = 1.75, .85
    for x in (-w, w):
        bambu_(H, np.array([x, 0, -d]), np.array([x, 2.75, -d]), .055, "Bamboo"); bambu_(H, np.array([x, 0, d]), np.array([x, 2.35, d]), .055, "Bamboo"); bambu_(H, np.array([x, 2.80, -d - .35]), np.array([x, 2.27, d + .45]), .04, "Bambu2"); [H.block(x - .06, x + .06, z - .06, z + .06, 2.4) for z in (-d, d)]
    [bambu_(H, np.array([-w - .3, y, z]), np.array([w + .3, y, z]), .04, "Bambu2") for y, z in ((2.76, -d), (2.36, d), (2.56, 0))]
    top = [np.array([x, 2.98, -d - .45]) for x in np.linspace(-w - .4, w + .4, 9)]; low = [np.array([x, 2.33, d + .55]) for x in np.linspace(-w - .4, w + .4, 9)]; alang(H, top, low, 6, seed=3)
    [H.rod("Bamboo", (-w + .1, .47, z), (w - .1, .47, z), .024, 7) for z in np.arange(-d + .10, -d + .56, .052)]; [H.rod("Bambu2", (x, 0, z), (x, .45, z), .035, 8) for x in (-w + .3, 0, w - .3) for z in (-d + .14, -d + .50)]; [H.rod("Bambu2", (x, .43, -d + .06), (x, .43, -d + .60), .026, 7) for x in (-w + .3, 0, w - .3)]
    [bambu_(H, np.array([-w, y, -d]), np.array([w, y, -d]), .032, "Bambu2") for y in (.95, 1.3)]; H.block(-w + .1, w - .1, -d, -d + .58, .5); H.info["seats"] += [[x, .49, -d + .36, 0] for x in (-1.1, 0, 1.1)]
    with H.at(1.2, 0, .1, solid=False):
        krat_air(H)


def papan_kayu(H):
    """The village scoreboard: chalk on planks."""
    def gambar():
        im = wood((92, 66, 44), seed=4).convert("RGB").resize((900, 560)); d = ImageDraw.Draw(im); c = (240, 238, 226); d.text((450, 70), "SKOR HARI INI", c, pt(70, BLACK), "mm"); d.text((230, 190), "RT 03", c, pt(76, BLACK), "mm"); d.text((670, 190), "RT 05", c, pt(76, BLACK), "mm"); d.text((230, 380), "2", c, pt(240, BLACK), "mm"); d.text((670, 380), "1", c, pt(240, BLACK), "mm"); d.line((450, 140, 450, 520), fill=c, width=8); return im
    for x in (-.85, .85):
        bambu_(H, np.array([x, 0, -.06]), np.array([x, 2.25, -.06]), .05, "Bamboo"); H.block(x - .06, x + .06, -.12, 0, 2.2)
    H.box("Teak", -1.0, 1.0, .95, 2.15, -.012, .02); H.pic("skor kampung", gambar, (-.95, 1.0, .021), R, 1.90, 1.10); [H.box("Teak", *q) for q in ((-1.05, 1.05, 2.12, 2.20, -.02, .04), (-1.05, 1.05, .90, .98, -.02, .04), (-1.05, -.97, .9, 2.2, -.02, .04), (.97, 1.05, .9, 2.2, -.02, .04))]


@lapangan("lapangan-mini-soccer")
def _(H):
    L_, W = 34., 19.; X, Z = L_ / 2 + 2.6, W / 2 + 3.4; f = .20; fx, fz = L_ / 2 + 1.6, W / 2 + 1.4; alas(H, -X, X, -Z, Z, f, "BetonS", "BetonS", 3.); H.tanjakan(-1.4, 1.4, Z, Z + .8, f)
    belang(H, "SintetA", "SintetB", L_, W, 14, f + .012, 1.3); s = box(-L_ / 2 - 1.3, -W / 2 - 1.3, L_ / 2 + 1.3, W / 2 + 1.3); ratakan(H, "SintetA", s.buffer(.03, join_style=2).difference(s), f, .013); ratakan(H, "GarisT", garis(L_, W, .10, (5.4, 11.), (0, 0), 2.6, 4.4), f + .012, .003, 1., 2.)
    h = 4.0; pagar_kawat(H, (-fx, -fz), (fx, -fz), h, f); pagar_kawat(H, (-fx, fz), (-fx, -fz), h, f); pagar_kawat(H, (fx, -fz), (fx, fz), h, f)
    for a, b, hh in ((-fx, -11.6, h), (-11.6, -1.2, 1.1), (1.2, 11.6, 1.1), (11.6, fx, h)):
        pagar_kawat(H, (a, fz), (b, fz), hh, f)
    for x, yaw in ((-L_ / 2, 90), (L_ / 2, -90)):
        with H.at(x, f + .012, 0, yaw):
            gawang(H, 5., 2.1, 1.3, pegs=False)
        for z in (-1, 1):
            with H.at(x, f + .012, z * W / 2, 25 * z):
                bendera_sudut(H, 1.4, True)
    for x in (-5.6, 5.6):
        with H.at(x, f, fz + .85, 180):
            bangku_cadangan(H, 4.4)
    for x, yaw, z in ((-fx - .4, 0, -fz - .4), (0, 0, -fz - .55), (fx + .4, 0, -fz - .4)):
        with H.at(x, f, z, (35, 0, -35)[int(np.sign(x)) + 1]):
            lampu_sorot(H, 7.5, 3, 2)
    for x, yaw in ((-fx - .4, 145), (fx + .4, -145)):
        with H.at(x, f, fz + .4, yaw):
            lampu_sorot(H, 7.5, 3, 2)
    with H.at(4.2, f, -fz + .35):
        papan_elektronik(H, 2.6, 1.55, 1.9, "MINI SOCCER KAMPUNG KITA")
    for x in (-9.5, -4.5, 9.2):
        with H.at(x, f, -fz + .40):
            bangku_pemain(H, 1.8)
    for x in (-9.4, 9.4):
        with H.at(x, f, fz + .7):
            tong_sampah(H)
    for x in (-2.6, 2.6):
        with H.at(x, f, fz + .7, solid=False):
            krat_air(H)
    with H.at(.4, f + .015, .3, solid=False):
        bola(H)
    return dict(stand=(0, 0, Z + 1.8))


def tong_sampah(H, mat="HijauTua"):
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, .20), (.70, .25), (.72, .265), (.75, .265), (.75, .22)], 24); H.lathe("Hitam3", (0, .75, 0), [(0, .26), (.03, .27), (.12, .20), (.16, .06), (.16, 0)], 24); H.block(-.25, .25, -.25, .25, .9)


@lapangan("stadion-lokal")
def _(H):
    L_, W = 52., 32.; X, Z0, Z1 = L_ / 2 + 6.5, -W / 2 - 15.0, W / 2 + 6.5; f = .20; alas(H, -X, X, Z0, Z1, f, "BetonS", "TanahSisi", 3.); fx, fz = L_ / 2 + 4.0, W / 2 + 4.0; H.tanjakan(-2.0, 2.0, Z1, Z1 + .8, f)
    belang(H, "StadA", "StadB", L_, W, 16, f + .012, 1.6); a = box(-L_ / 2 - 1.6, -W / 2 - 1.6, L_ / 2 + 1.6, W / 2 + 1.6); ratakan(H, "LintasMerah", box(-fx + .1, -fz + .1, fx - .1, fz - .1).difference(a), f, .012, 2., 1.2); ratakan(H, "GarisT", garis(L_, W, .12, (8.2, 18.), (2.8, 9.), 4.6, 5.6), f + .012, .003, 1., 3.)
    for p, q in (((-fx, fz), (-2.0, fz)), ((2.0, fz), (fx, fz)), ((-fx, fz), (-fx, -fz)), ((fx, -fz), (fx, fz)), ((-fx, -fz), (-14.2, -fz)), ((14.2, -fz), (fx, -fz))):
        pagar_kawat(H, p, q, 1.25, f, 2.6)
    for x, yaw in ((-L_ / 2, 90), (L_ / 2, -90)):
        with H.at(x, f + .012, 0, yaw):
            gawang(H, 6.4, 2.35, 1.7, .8, .06)
        for z in (-1, 1):
            with H.at(x, f + .012, z * W / 2, 25 * z):
                bendera_sudut(H, 1.5)
    for x in (-7.2, 7.2):
        with H.at(x, f, fz - 1.3, 180):
            bangku_cadangan(H, 5.2, "KursiMerah")
    for x, z, y in ((-X + .8, Z0 + .8, 40), (X - .8, Z0 + .8, -40), (-X + .8, Z1 - .8, 140), (X - .8, Z1 - .8, -140)):
        with H.at(x, f, z, y):
            lampu_sorot(H, 12.5, 4, 3, True)
    with H.at(X - 1.3, f, -5., -90):
        papan_elektronik(H, 4.2, 2.5, 3.0, "STADION BINA RAGA")
    iklan = (("KOPI MAHAL DIKIT", (120, 40, 30), (255, 236, 200)), ("NUSA MOTOR", (246, 246, 244), (196, 26, 32)), ("SEBELAH MART", (30, 90, 160), (255, 255, 255)), ("KOTA GOWES", (32, 36, 42), (246, 246, 240)))
    for i, x in enumerate((-19.4, 19.4)):
        with H.at(x, f, -fz + .35):
            papan_iklan(H, 5.6, .85, *iklan[i])
    for i, x in enumerate((-17.5, 17.5)):
        with H.at(x, f, fz - .35, 180):
            papan_iklan(H, 5.6, .85, *iklan[i + 2])
    for x in (-10.9, 10.9):
        with H.at(x, f, fz - .7):
            tong_sampah(H, "BiruTong")
    with H.at(0, f, -fz - .2):
        tribun(H)
    with H.at(-.9, f + .015, .5, solid=False):
        bola(H)
    return dict(stand=(0, 0, Z1 + 2.2))


LOOK["BajaPintu"] = _flat((128, 136, 144), .5, .4); LOOK["BiruTong"] = _flat((36, 78, 130), .5); LOOK["CatKrem"] = _grain((222, 214, 194), (50, .04), (4, .02), seed=11)


def tribun(H, w=27., n=7, rise=.38, run=.82, y0=1.0):
    """A covered stand looking towards +z, its front edge at z = 0."""
    X = w / 2; lorong = (-X * .5, X * .5); lw = .65; d = n * run + 1.3; prof = [(0, 0), (0, y0)]
    for i in range(n):
        prof += [(-1.3 - i * run, y0 + i * rise), (-1.3 - i * run, y0 + (i + 1) * rise)]
    yt = y0 + n * rise; prof += [(-d, yt), (-d, 0)]; H.solid("BetonS", Polygon([(-z, y) for z, y in prof]), (-X, 0, 0), B, UP, w, tex=2.2, grid=1.2, back=True)
    H.floor(-X, X, -1.3, 0, y0); [H.floor(-X, X, -1.3 - (i + 1) * run, -1.3 - i * run, y0 + (i + 1) * rise) for i in range(n)]
    for i in range(1, n):
        y, z = y0 + i * rise, -1.3 - i * run + run * .42; m = int((w - 2.0) / .55)
        for j in range(m):
            x = -X + 1.0 + (j + .5) * (w - 2.0) / m
            if min(abs(x - c) for c in lorong) > lw + .25:
                with H.at(x, y, z, solid=False):
                    kursi_tribun(H, "KursiBiru" if abs(x) > X * .5 else "KursiMerah")
    for c in lorong:                                                # half steps in the aisles, and stairs up from the field
        [H.box("BetonS", c - lw, c + lw, y0 + i * rise, y0 + (i + .5) * rise, -1.3 - i * run, -1.3 - i * run + .36, 1.5) for i in range(n)]
        for i in range(5):
            H.box("BetonS", c - lw, c + lw, 0, y0 * (i + 1) / 5 - .001, 0, 1.45 - i * .29, 1.5)
        [H.floor(c - lw, c + lw, 1.45 - (i + 1) * .29, 1.45 - i * .29, y0 * (i + 1) / 5) for i in range(5)]
        [H.bent("PipaPagar", [(c + s * lw, .0, 1.5), (c + s * lw, .95, 1.48), (c + s * lw, y0 + .95, .0), (c + s * lw, y0 + .95, -.1)], .022, 7, step=.4) for s in (-1, 1)]
    e = [-X] + [v for c in lorong for v in (c - lw, c + lw)] + [X]
    for a, b in zip(e[::2], e[1::2]):                              # the rail along the front
        [H.rod("PipaPagar", (a, y0 + k, -.06), (b, y0 + k, -.06), .022, 7) for k in (.35, .65, .95)]; [H.rod("PipaPagar", (x, y0, -.06), (x, y0 + .95, -.06), .024, 7) for x in np.linspace(a, b, max(2, round((b - a) / 1.6) + 1))]; H.block(a, b, -.10, 0, y0 + .95)
    yb = yt + 2.9; zb = -d                                           # back wall with windows, doors below
    lub = [(1.2 + i * 3.1, 2.55, 2.9 + i * 3.1, 3.35) for i in range(8)] ; pintu = [(3.4, 0, 4.6, 2.1), (w / 2 - 1.5, 0, w / 2 + 1.5, 2.3), (w - 4.6, 0, w - 3.4, 2.1)]
    H.solid("CatKrem", box(0, 0, w, yt + 1.1).difference(unary_union([box(*q) for q in lub + pintu])), (X, 0, zb - .06), L, UP, .14, tex=2., grid=.9, back=True)
    for a, u, b, v in lub:
        H.jendela((X, 0, zb - .06), L, a, u, b, v, 2, "Hitam3", .05, .0); H.box("Dark", X - b, X - a, u, v, zb - .05, zb - .03)
    for a, u, b, v in pintu:
        H.box("BajaPintu", X - b, X - a, 0, v, zb - .09, zb - .05); [H.box("Hitam3", X - b, X - a, k, k + .02, zb - .095, zb - .088) for k in np.arange(.15, v, .16)]
    with H.at(0, yt + .45, zb - .21, 180, solid=False):
        H.merek("stadion", "STADION BINA RAGA", 7.5, .9, (222, 214, 194), (34, 60, 110), None, "Hitam3")
    for s in (-1, 1):                                               # end walls
        H.solid("CatKrem", Polygon([(0, 0), (1.3, 0), (d, 0), (d, yt + 1.1), (1.3, y0 + 1.0), (0, y0 + 1.0)]), (s * X + (0 if s > 0 else 0), 0, 0), B, UP, .14 , tex=2., grid=.9, back=True); H.block(s * X - .1, s * X + .1, -d, 0, y0 + 1.0)
    H.block(-X, X, -d - .1, -d + .1, yb); tiang = np.linspace(-X + .3, X - .3, 7); zf = 1.0; yf = yb + 1.15; ys = lambda z: yb + (yf - yb) * (z - (zb - .8)) / (zf - zb + .8)
    for x in tiang:                                                  # steel frames: a back post, a raking strut, a tapering beam
        H.box("PipaPagar", x - .09, x + .09, yt, ys(zb) - .05, zb + .12, zb + .32); H.beam("PipaPagar", (x, ys(zb - .8) - .16, zb - .8), (x, ys(zf) - .10, zf), .12, .14, R); H.beam("PipaPagar", (x, yt + .5, zb + .3), (x, ys(zb + 3.6) - .16, zb + 3.6), .10, .10, R)
        [H.beam("PipaPagar", (x, ys(z) - .18, z), (x, ys(z2) - .62 * (1 - (z2 - zb) / (zf - zb)) - .18, z2), .05, .05, R) for z, z2 in ((zb + .3, zb + 1.4), (zb + 1.4, zb + 2.5))]
    [H.box("PipaPagar", -X - .4, X + .4, ys(z) - .08, ys(z), z - .03, z + .03) for z in np.linspace(zb - .7, zf - .1, 8)]
    q = unit(np.array([[0, ys(zf) - ys(zb - .8), zf - zb + .8]]))[0]; l = np.hypot(ys(zf) - ys(zb - .8), zf - zb + .8); H.zinc((X + .5, ys(zb - .8) + .01, zb - .8), L, q, w + 1.0, l, "AtapGal"); H.box("Hitam3", -X - .5, X + .5, ys(zf) - .16, ys(zf) + .08, zf, zf + .04)


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
