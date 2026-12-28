"""Neighbourhood shops and eating houses: warung Madura, kelontong, penyetan, warteg. python3 warung.py out-folder [name...]"""
import sys
from tenda import *
from bangun import *

ALL = {}
shop = lambda name, kind="building": (lambda fn: ALL.setdefault(name, (fn, kind)))
LOOK["Gulung"] = lambda M, n: M(n, image=paint((74, 112, 156), 5, .3), rough=.5, metal=.2, double=True)
LOOK["Krem2"] = lambda M, n: M(n, image=stained((222, 212, 188), 4, amount=.5), rough=.93)
LOOK["Hijau2"] = lambda M, n: M(n, image=stained((186, 194, 166), 6, amount=.6), rough=.93)
LOOK["Papan2"] = lambda M, n: M(n, image=wood((206, 200, 188), seed=12), rough=.8)
LOOK["Kawat"] = lambda M, n: M(n, lin((120, 124, 128)), .5, .4)
LOOK["Abu2"] = lambda M, n: M(n, image=stained((178, 180, 180), 8, amount=.25), rough=.8)
LOOK["Bawang"] = lambda M, n: M(n, lin((150, 62, 88)), .5)
LOOK["KuningW"] = lambda M, n: M(n, image=stained((232, 184, 72), 5, amount=.25), rough=.85)
LOOK["BiruW"] = lambda M, n: M(n, image=stained((74, 134, 176), 7, amount=.3), rough=.8)


# --- parts -----------------------------------------------------------------------------------------------------------------------------------------
@part
def sisi(H, mat, x, z0, z1, y0, ya, yb, holes=(), out=-1, t=.10, inner=None, block=True):
    """A side wall at x whose top slopes from ya (at z0, the back) to yb (at z1). holes: (z0, y0, z1, y1), heights over the floor. out: -1 left, 1 right."""
    q = Polygon([(z0, 0), (z1, 0), (z1, yb - y0), (z0, ya - y0)])
    for h in holes:
        q = q.difference(rect(*h))
    y = y0 + .012; g = affinity.scale(q, -1, 1, origin=(0, 0))
    if out < 0:
        H.solid(mat, q, (x + t, y, 0), F, UP, t, back=True, tex=1.6, grid=.36)
        if inner:
            H.sheet(inner, g, (x + t + .003, y, 0), B, UP, 1.6, .36)
    else:
        H.solid(mat, g, (x - t, y, 0), B, UP, t, back=True, tex=1.6, grid=.36)
        if inner:
            H.sheet(inner, q, (x - t - .003, y, 0), F, UP, 1.6, .36)
    if block:
        a, b = sorted((x, x - out * t)); c = z0
        for u, v in sorted((h[0], h[2]) for h in holes if h[1] < .5 and h[3] > 1.7) + [(z1, z1)]:
            if u - c > .03:
                H.block(a, b, c, u, min(ya, yb))
            c = max(c, v)


@part
def kanopi(H, o, a, w, l=.8, drop=.26, mat="Zinc", wood="Panel", arms=3, strut=.55):
    """A sheet roof on struts along a wall, hinged at o."""
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, HIGH); d = n * l - HIGH * drop; k = np.linalg.norm(d); H.zinc(o + d, a, -d / k, w, k, mat) if mat.startswith(("Zinc", "Seng")) else H.terpal([[o + a * w * u + d * v + [0, .055, 0] for u in np.linspace(0, 1, 5)] for v in (0, .5, 1)] + [[o + a * w * u + d + [0, -.12, 0] for u in np.linspace(0, 1, 5)]], mat, 1., .03, 3)
    for s in np.linspace(.08, w - .08, arms):
        H.beam(wood, o + a * s - HIGH * .03, o + a * s + d - HIGH * .03, .045, .05, a)
        if strut:
            H.beam(wood, o + a * s - HIGH * strut, o + a * s + d * .75 - HIGH * .04, .04, .04, a)
    H.beam(wood, o + d - HIGH * .035 + a * .02, o + d - HIGH * .035 + a * (w - .02), .04, .045, HIGH)


@part
def rak(H, w, levels=(.10, .48, .86, 1.24, 1.62), top=1.98, d=.34):
    """A shop shelf full of packets, its back at z = 0."""
    H.rack(-w / 2, w / 2, 0, d, 0, (0, 0, 1), levels, top); H.block(-w / 2, w / 2, 0, d, top)


@part
def rak_kayu(H, w, h=.90, n=3, d=.36, mat="Panel", tilt=True):
    """The wooden front of a shop: open shelves with packets under a counter; its back at z = 0, the counter's top at h."""
    H.box(mat, -w / 2, w / 2, 0, h - .04, 0, .02); [H.box(mat, x - .02, x + .02, 0, h - .04, 0, d) for x in np.linspace(-w / 2 + .02, w / 2 - .02, max(2, round(w / .9) + 1))]; H.box("Wood", -w / 2 - .03, w / 2 + .03, h - .04, h, -.05, d + .05)
    for i in range(n):
        y = .05 + i * (h - .10) / n; g = (h - .10) / n; H.box(mat, -w / 2, w / 2, y - .02, y, 0, d); H.box(mat, -w / 2, w / 2, y, y + .045, d - .014, d); H.row((-w / 2 + .03, d - .05), (w / 2 - .03, d - .05), (0, 0, 1), y, g - .05, .20)
    H.block(-w / 2, w / 2, 0, d, h)


@part
def lemari_dingin(H, w=.75, h=1.95):
    """A drinks cooler with a lit head, its back at z = 0."""
    H.chiller(-w / 2, w / 2, 0, 0, h, .58, 4)
    im = lambda: nama("SEGERA", None, w=512, h=140, back=(40, 96, 170), ink=(250, 250, 250)); H.pic("Kepala kulkas", im, (-w / 2, h + .02, .582), R, w, .19, glow=.5); H.box("Rack", -w / 2, w / 2, h, h + .22, .02, .58)


@part
def pom_mini(H, big=False):
    """A small petrol pump with a screen and one nozzle (big: two)."""
    w, h, d = (.62, 1.95, .46) if big else (.44, 1.42, .36); X, Z = w / 2, d / 2; H.box("Dark", -X - .02, X + .02, 0, .06, -Z - .02, Z + .02); H.soft("Red", (0, .06 + h * .20, 0), (w, h * .40, d), .02, .5); H.soft("White", (0, .06 + h * .66, 0), (w, h * .53, d), .03, .5); H.block(-X, X, -Z, Z, h)
    def screen():
        im = Image.new("RGB", (400, 260), (34, 40, 44)); q = ImageDraw.Draw(im)
        for i, (a, b) in enumerate((("RUPIAH", "10.000"), ("LITER", "0,82"))):
            y = 22 + i * 118; q.rectangle((24, y, 376, y + 96), fill=(196, 214, 170)); q.text((40, y + 14), a, (40, 50, 40), pt(22, BLACK)); q.text((362, y + 58), b, (24, 32, 24), pt(56, BLACK), "rm")
        return im
    H.pic("Layar pom", screen, (-X * .72, h * .70, Z + .001), R, w * .72, h * .18, glow=.6); H.pic("Nama pom", lambda: nama("BENSIN", None, w=512, h=110, back=(196, 44, 40), ink=(250, 250, 246)), (-X * .8, h * .93, Z + .001), R, w * .8, h * .065, glow=.4); [H.box("Dark", -X * .3 + i * .04, -X * .3 + i * .04 + .026, h * .60 - j * .04, h * .60 - j * .04 + .026, Z, Z + .006) for i in range(4) for j in range(2)]
    if big:
        H.box("Red", -X, X, h + .04, h + .24, -Z, Z); H.pic("Nama pom", None, (-X * .9, h + .08, Z + .001), R, w * .9, .12)
    for s in ((-1, 1) if big else (1,)):
        x = s * (X + .02); H.box("Dark", x - .025, x + .025, h * .52, h * .66, -.05, .08); H.beam("Red", (x + s * .03, h * .55, .10), (x + s * .03, h * .64, -.02), .035, .05, R); H.rod("Steel", (x + s * .03, h * .64, -.02), (x + s * .03, h * .60, -.12), .009, 8); H.hose("Black", [(x + s * .03, h * .55, .11), (x + s * .12, h * .30, .16), (x + s * .10, h * .12, .10), (x + s * .05, h * .35, 0), (x, h * .80, -.02)], .012)


@part
def bensin_kaca(H, w=.62, h=1.35):
    """A glass cabinet with bottles of petrol on two shelves."""
    for m, c in (("Fuel1", (218, 190, 70)), ("Fuel2", (206, 112, 54))):
        if m not in H.B.mats:
            H.M(m, lin(c), .12, 0, alpha=.82, coat=.6)
    for n, l in (("Cork", "Card"), ("Cloth", "Beige")):
        if n not in H.B.mats:
            LOOK[l](H.M, n)
    H.legs("Steel", w - .04, .36, .22, .014)
    with H.at(0, .22, 0, solid=False):
        H.etalase(w, .40, h - .22, 2)
        for j in range(2):
            for i in range(4):
                H.fuel((i - 1.5) * w * .22, .02, .02 + j * (h - .24) / 2, "Fuel1" if i % 2 == j else "Fuel2")
    H.block(-w / 2, w / 2, -.2, .2, h)


@part
def galon_banyak(H, n=3, gap=.30):
    for i in range(n):
        with H.at((i % 3) * gap, 0, (i // 3) * gap):
            H.galon()


@part
def gas_banyak(H, n=2):
    for i in range(n):
        with H.at((i % 2) * .31, (i // 4) * .40, (i // 2 % 2) * .30):
            H.tabung()


@part
def beras(H, n=4):
    """Sacks of rice, lying in a pile."""
    for i in range(n):
        with H.at((i % 2) * .05 - .02, .02 + i * .135, 0, (i % 2) * 8, solid=False):
            H.soft("Karung2", (0, .065, 0), (.62, .14, .38), .06, .6); H.soft("Green", (0, .137, 0), (.24, .006, .20), .002, .3)
    H.block(-.32, .32, -.2, .2, n * .135)


LOOK["Karung2"] = lambda M, n: M(n, image=weave((226, 218, 198), cells=40, dark=.8), rough=.85)


@part
def keranjang_isi(H, mat="Bawang", r=.20, h=.24):
    """A wicker basket heaped with onions, garlic or eggs."""
    H.lathe("Rattan", (0, 0, 0), [(0, 0), (0, r * .74), (h, r), (h, r * .93), (.03, r * .70), (.03, 0)], 26); H.lathe("Dark", (0, h * .8, 0), [(0, r * .9), (.02, 0)], 18)
    for i in range(34):
        k = np.sqrt((i + .5) / 34) * r * .86; a = i * 2.4; H.lump(mat, (k * np.cos(a), h * .86 + .06 * (1 - (k / r) ** 2) + .012, k * np.sin(a)), .062, .054, a, .2, .9, i, .06)
    H.block(-r, r, -r, r, h)


@part
def pisang(H, n=8):
    """A hand of bananas hanging from the origin."""
    H.rod("String", (0, 0, 0), (0, -.10, 0), .004, 4)
    for j in range(2):
        for i in range(n):
            a = 2 * np.pi * i / n + j * .4; d = np.array([np.cos(a), 0, np.sin(a)]); y = -.10 - j * .09; H.bent("Pisang", [np.array([0, y, 0]) + d * .015, np.array([0, y - .03, 0]) + d * .07, np.array([0, y - .11, 0]) + d * .10, np.array([0, y - .17, 0]) + d * .085], .018, 6, step=.05)


LOOK["Pisang"] = lambda M, n: M(n, lin((228, 188, 62)), .5)


@part
def pintu_gulung(H, o, a, w, h, up=.75, mat="Gulung"):
    """A rolling door, open for the share `up`, with its box and rails; o: the lower left corner of the opening."""
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, HIGH); y = h * up; H.ribbed(mat, o + HIGH * h - n * .04, -HIGH, a, h - y, w, [(0, 0), (.35, .014), (.65, .014), (1, 0)], .075, 1., both=True) if up < 1 else None
    H.bar(mat, o, a, -.04, w + .04, h, h + .26, -.06, .16); [H.bar("Dark", o, a, x, x + .04, 0, h, -.06, .0) for x in (0, w - .04)]; H.bar("Dark", o, a, 0, w, y - .05, y, -.055, -.02)


@part
def rak_camilan(H, w=.50, h=1.25, mat="Red"):
    """A wire stand with snacks on slanting shelves."""
    for s in (-1, 1):
        H.rod(mat, (s * w / 2, 0, .16), (s * w / 2, h, -.10), .010, 6); H.rod(mat, (s * w / 2, 0, -.16), (s * w / 2, h, -.12), .010, 6); H.rod(mat, (s * w / 2, 0, -.16), (s * w / 2, 0, .16), .010, 6)
    for i in range(4):
        y = .14 + i * .28; z = .14 - i * .055; H.box("Kawat", -w / 2, w / 2, y - .008, y, -.12, z); H.rod(mat, (-w / 2, y + .05, z), (w / 2, y + .05, z), .006, 5); H.row((-w / 2 + .01, z - .02), (w / 2 - .01, z - .02), (0, 0, 1), y, .27, .10)
    H.block(-w / 2, w / 2, -.16, .16, h)


@part
def toples_deret(H, n=5, gap=.17, r=.062, h=.18):
    for i in range(n):
        with H.at((i - (n - 1) / 2) * gap, 0, 0, solid=False):
            H.toples(("Cracker", "Nuts", "Bread", "Ginger", "Choc")[i % 5], r, h, ("Red", "Tin")[i % 2])


@part
def renceng(H, w, n=5, k=0, gap=.098):
    """A whole row of sachet strips along x, hanging from a rail at the origin."""
    c = int(w / gap); H.rod("Wood", (-w / 2, 0, -.004), (w / 2, 0, -.004), .010, 6)
    for i in range(c):
        H.strip((i - (c - 1) / 2) * gap, 0, -.005, i // 2 + k, n - (i * 7 % 3 == 0))


def belakang(H, X, Z, f, door=-.9, mat="Panel"):
    """Behind the shop: a door, a vent and the meter."""
    H.box("Panel", -door - .46, -door + .46, f, f + 2.02, -Z - .03, -Z + .0); H.box(mat, -door - .41, -door + .41, f + .02, f + 1.97, -Z - .045, -Z - .03); H.turned("Steel", (-door + .33, f + 1.0, -Z - .045), B, [(0, .02), (.03, .02), (.031, 0)], 10); H.box("Dark", .55, .95, 1.95, 2.15, -Z - .02, -Z + .0)
    for i in range(4):
        H.box("Wood", .55, .95, 1.96 + i * .048, 1.975 + i * .048, -Z - .035, -Z - .01)


def rumah_miring(H, W, D, f, yb, yf, wall, side=None, holes=(), right=(), roof="Zinc", ox=.22, of=.34, ob=.20, t=.10, inner="Inner"):
    """Back and side walls under a lean-to roof that rises towards the street."""
    X, Z = W / 2, D / 2; H.tembok(wall, (X, f, -Z), L, W, yb - f, (), t, inner); H.sisi(side or wall, -X, -Z + t, Z, f, yb + (yf - yb) * t / D, yf, holes, -1, t, inner); H.sisi(side or wall, X, -Z + t, Z, f, yb + (yf - yb) * t / D, yf, right, 1, t, inner); H.miring(W, D, yb + .04, yf + .04, roof, ox, ob, of, "Panel", 5)
    return X, Z


# --- warung Madura -----------------------------------------------------------------------------------------------------------------------------------
@shop("warung-madura")
def madura(H):
    W, D, f, yb, yf = 3.70, 2.60, .14, 2.65, 3.25; H.lantai(-2.75, 2.75, -1.65, 2.55, f, "Pave")
    X, Z = rumah_miring(H, W, D, f, yb, yf, "Krem2", None, ((-.30, .95, 1.12, 2.10),)); belakang(H, X, Z, f)
    H.box("Panel", -X, X, 2.55, yf, Z - .10, Z - .06); H.panel("Panel", (-X, 2.55, Z - .02), R, W, yf - 2.55, True, .03, .16)
    for x in (-X + .06, .10, X - .06):
        H.box("Wood", x - .072, x + .072, f, 2.58, Z - .11, Z + .012); H.block(x - .06, x + .06, Z - .11, Z, 2.5)
    H.kanopi((-X - .15, 2.58, Z), R, W + .30, .95, .28); H.kanopi((-X, 2.45, -.55), F, 1.85, .75, .22)
    with H.at(.05, 2.55, Z + .12, solid=False):
        H.papan("warung madura", "WARUNG MADURA", 2.30, .62, "BUKA 24 JAM - SEMBAKO & BENSIN", back=(238, 206, 128), ink=(168, 40, 36), frame="Wood")
    with H.at(X - .92, f, Z - .10):
        H.rak_kayu(1.60, .92, 3, .38)
        with H.at(-.45, .92, .16, solid=False):
            H.etalase(.55, .34, .34, 2, (nampan("Bread", 2), nampan("Tofu", 2)))
        with H.at(.35, .92, .18, solid=False):
            H.toples_deret(4, .17)
    with H.at(-X + .95, f, Z + .34):
        H.bensin_kaca(.68, 1.42)
    with H.at(X + .42, f, Z + .30):
        H.pom_mini()
    with H.at(0, f, -Z + .12):
        H.rak(W - .30)
    with H.at(X - .12, f, -.15, -90):
        H.rak(1.60)
    H.box("Wood", -X - .24, -X + .22, 1.04, 1.08, -.40, 1.16)
    with H.at(-X - .02, 1.08, .40, -90, solid=False):
        H.toples_deret(4, .16)
        with H.at(.52, 0, 0, solid=False):
            H.kotak_isi(.26, .20, .16, 2)
    with H.at(-X + .20, 2.05, .42, -90, solid=False):
        H.renceng(1.35, 5)
    with H.at(X - .92, 2.42, Z + .10, solid=False):
        H.renceng(1.65, 6, 2)
    with H.at(-X + .95, 2.42, Z - .20, solid=False):
        H.renceng(1.3, 5, 5)
    with H.at(-X - .55, f, .30, 90):
        H.bangku_panjang(1.25, .30, .45, "Wood", (np.pi / 2,), 2)
    with H.at(-X - .60, f, -1.30):
        H.galon_banyak(2)
    with H.at(-X - .60, f, -.80):
        H.galon()
    with H.at(X + .38, f, -.30):
        H.gas_banyak(3)
    for x in (-X + .40, X - .10):
        with H.at(x, 2.30, Z + .70, solid=False):
            H.bohlam(.16, 1.5)
    with H.at(X - .5, 1.5, -Z - .01, 180, solid=False):
        H.kotak_listrik()


@shop("warung-madura-pom")
def madura_pom(H):
    W, D, f, h = 3.50, 2.70, .16, 2.75; X, Z = W / 2, D / 2; m = "Abu2"; H.lantai(-X - .65, X + .85, -Z - .25, Z + .95, f, "Pave")
    H.tembok(m, (X, f, -Z), L, W, h - f, (), .10, "Inner"); H.tembok(m, (-X, f, -Z + .10), F, D - .10, h - f, ((.55, .90, 2.05, 2.10),), .10, "Inner"); H.tembok(m, (X, f, Z), B, .55, h - f, (), .10, "Inner"); H.tembok(m, (X, f, Z - .55), B, D - .65, h - f, (), .10, "Inner")
    for x in (-X, X - .14):
        H.box(m, x, x + .14, f, h, Z - .14, Z); H.block(x, x + .14, Z - .14, Z, h)
    H.box("Slab", -X, X, h, h + .08, -Z, Z); H.box("Inner", -X + .1, X - .1, h - .02, h, -Z + .1, Z - .02)
    for a in ((-X - .06, X + .06, Z, Z + .10), (-X - .06, X + .06, -Z - .06, -Z + .04), (-X - .06, -X + .04, -Z + .04, Z), (X - .04, X + .06, -Z + .04, Z)):
        H.box("Red", a[0], a[1], h + .12, h + .50, a[2], a[3]); H.box("White", a[0], a[1], h, h + .12, a[2], a[3]); H.box("White", a[0], a[1], h + .50, h + .56, a[2], a[3])
    with H.at(.55, h + .02, Z + .11, solid=False):
        H.papan("warung madura pom", "WARUNG MADURA", 2.0, .66, "BUKA 24 JAM - BENSIN MINI", back=(240, 208, 128), ink=(168, 40, 36), frame="Wood", depth=.05)
    H.kanopi((-X - .10, h - .10, Z), R, W + .20, .85, .20, "ZincBaru", "Baja"); H.kanopi((-X, h - .10, -Z + .35), F, 2.0, .70, .18, "ZincBaru", "Baja")
    with H.at(-X + .42, f, Z + .30, -14, s=1.02):
        H.pom_mini(True)
    # wire mesh over the hatch on the left
    for u in np.arange(-Z + .65, -Z + 2.15, .11):
        for s in (-1, 1):
            a, b = np.array([-X + .03, 1.08, u]), np.array([-X + .03, 2.24, u + s * .62]); k = np.clip(((-Z + .65 if s < 0 else -Z + 2.15) - u) / (s * .62), 0, 1); H.rod("Kawat", a, a + (b - a) * k, .0035, 4)
    H.box("Wood", -X - .24, -X + .16, 1.02, 1.06, -Z + .60, -Z + 2.20)
    with H.at(-X - .08, 1.06, -.10, -90, solid=False):
        H.kotak_isi(.34, .22, .18, 2)
    with H.at(.50, f, Z - .42):
        H.badan(1.55, .50, 0, .10, "Dark", "Dark", False, None)
        with H.at(0, .10, 0):
            H.etalase(1.55, .50, .95, 3, (jejer(5, lambda H: H.kotak_isi(.24, .22, .16, 1)), None, None), back=True); H.block(-.78, .78, -.25, .25, 1.05)
            for y in (.33, .64):
                H.row((-.74, .19), (.74, .19), (0, 0, 1), y, .26, .22)
        with H.at(.35, 1.06, 0, solid=False):
            H.telur(2, 5)
        with H.at(-.30, 1.06, 0, solid=False):
            H.toples_deret(4, .16)
    with H.at(X - .52, f, Z - .72):
        H.lemari_dingin(.68, 1.75)
    with H.at(-.30, f, -Z + .12):
        H.rak(2.5)
    with H.at(.40, 2.32, Z - .06, solid=False):
        H.renceng(2.3, 6)
    with H.at(X - .15, f, Z + .42):
        H.beras(4)
    with H.at(X + .42, f, Z + .10, 6):
        H.kotak_isi(.46, .36, .34, 1)
        with H.at(0, .36, 0, solid=False):
            H.kotak_isi(.42, .34, .30, 1)
            with H.at(0, .32, 0, solid=False):
                H.telur(4, 5)
    belakang(H, X, Z, f, .5, "Hitam3")
    with H.at(X - .6, 1.4, -Z - .01, 180, solid=False):
        H.kotak_listrik()


@shop("warung-madura-gubuk")
def madura_gubuk(H):
    W, D, f, yb, yf = 3.10, 2.10, .14, 2.30, 2.75; X, Z = W / 2, D / 2; H.lantai(-X - .75, X + .75, -Z - .25, Z + .95, f, "Pave"); m = "Zinc"
    H.seng_dinding((X, f, -Z), L, W, yb - f, m); H.seng_dinding((-X, f, -Z), F, .85, yb - f + .1, m); H.seng_dinding((X, f, Z), B, D, yb - f + .1, m)
    for x, z, y in ((-X, -Z, yb), (X, -Z, yb), (-X, Z, yf), (X, Z, yf), (-X, -.2, 2.48)):
        H.box("Wood", x - .05, x + .05, f, y, z - .05, z + .05); H.block(x - .05, x + .05, z - .05, z + .05, y)
    for s in (-1, 1):
        H.solid("Panel", Polygon([(-Z, 0), (Z, 0), (Z, yf - yb - .06), (-Z, .02)]), (s * X, yb + .02, 0), F, UP, .02, back=True, grid=.4)
    H.miring(W, D, yb + .04, yf + .04, "ZincOld", .22, .20, .30, "Panel", 4); H.kanopi((-X - .10, 2.42, Z), R, W + .20, .75, .20, "ZincOld"); H.kanopi((-X, 2.38, -.95), F, 1.95, .80, .22, "Terpal2", strut=.6)
    H.panel("Panel", (-X, 2.42, Z - .0), R, W, .28, True, .02, .16)
    with H.at(.35, 2.08, Z + .80, solid=False):
        H.papan("warung madura gubuk", "WARUNG MADURA", 1.60, .40, "BENSIN ECERAN - BUKA 24 JAM", back=(236, 206, 132), ink=(168, 40, 36), frame="Wood"); [H.rod("Iron", (x, .39, .01), (x, .50, -.05), .005, 5) for x in (-.7, .7)]
    with H.at(.08, f, Z - .12):
        H.rak_kayu(W - .30, .92, 3, .38)
        with H.at(.75, .92, .18, solid=False):
            H.etalase(.55, .34, .36, 2, (nampan("Bread", 2), nampan("Cracker", 1)))
        with H.at(-.55, .92, .18, solid=False):
            H.toples_deret(6, .16)
        with H.at(.25, .92, .14, solid=False):
            H.telur(2, 5)
    with H.at(-X + .10, f, .45, -90):
        H.rak_kayu(1.05, .92, 3, .34)
    with H.at(0, f, -Z + .06):
        H.rak(W - .2, (.10, .48, .86, 1.24), 1.6)
    with H.at(.0, 2.22, Z - .02, solid=False):
        H.renceng(W - .3, 5)
    with H.at(-X + .06, 2.20, .42, -90, solid=False):
        H.renceng(1.1, 5, 3)
    with H.at(-X - .28, f, Z + .30, -24):
        H.rak_bensin(.72, 1)
    with H.at(-X - .42, f, .10, 80):
        H.krat_botol("Green", "Teh", 1)
        with H.at(.02, .27, 0, solid=False):
            H.krat_botol("Red", "Cola", 1)
    with H.at(-X + .30, f, Z + .55):
        H.gas_banyak(2)
    with H.at(X - .35, f, Z + .50, -8, s=1.15):
        H.boks_es(.46, .30, .27, "Blue", 0)
    with H.at(X + .15, f, Z + .15):
        H.galon_banyak(2)
        with H.at(.12, 0, -.32):
            H.galon()
    with H.at(X + .10, 2.12, Z + .55, solid=False):
        H.pisang()
        with H.at(-.26, .05, .05, solid=False):
            H.kerupuk_gantung(3)
    with H.at(-.7, 2.18, Z + .40, solid=False):
        H.bohlam(.14, 1.5)


# --- kelontong -----------------------------------------------------------------------------------------------------------------------------------------
@shop("warung-kelontong")
def kelontong(H):
    W, D, f, ye, yr = 3.90, 3.00, .12, 2.55, 3.45; X, Z = W / 2, D / 2; H.lantai(-X - .75, X + .75, -Z - .25, Z + .95, f, "Semen"); bh = .85
    def dinding(o, a, w, holes=()):                                   # brick below, white boards above
        H.tembok("Bata", o, a, w, bh, [(q[0], q[1], q[2], min(bh, q[3])) for q in holes if q[1] < bh], .12); o = np.array(o, float) + [0, bh, 0]; up = [(q[0], max(0, q[1] - bh), q[2], q[3] - bh) for q in holes if q[3] > bh]; h = ye - f - bh; k = int(h / .18)
        for i in range(k):
            s = rect(0, i * h / k + .004, w, (i + 1) * h / k)
            for q in up:
                s = s.difference(rect(*q))
            n = np.cross(np.array(a, float), HIGH); [H.solid("Papan2", g, o - n * .07, a, UP, .05, back=True, tex=1.2, grid=.5) for g in (getattr(s, "geoms", [s])) if g.area > 1e-4]
    dinding((X, f, -Z), L, W, ((1.5, 1.05, 2.1, 1.95),)); dinding((-X, f, -Z + .12), F, D - .12, ((1.05, .85, D - .25, 2.15),)); dinding((X, f, Z), B, D - .12)
    H.box("Panel", X - 2.12, X - 1.48, f + 1.02, f + 1.98, -Z - .03, -Z + .0); [H.box("Wood", X - 2.09 + i * .30, X - 1.81 + i * .30, f + 1.05, f + 1.95, -Z - .045, -Z - .03) for i in range(2)]
    for x in (-X + .07, -.15, X - .07):
        H.box("Wood", x - .082, x + .082, f, ye, Z - .14, Z + .012); H.block(x - .07, x + .07, Z - .14, Z, ye)
    H.pelana(W, D, ye, yr, "ZincOld", .32, .28, "Panel", "Panel"); H.kanopi((-X - .25, 2.42, Z + .08), R, W + .50, .95, .30, "ZincOld"); H.kanopi((-X, 2.42, -.40), F, 1.95, .85, .26, "ZincOld")
    with H.at(.55, 2.62, Z + .46, solid=False):
        H.papan("warung kelontong", "WARUNG KELONTONG", 2.10, .60, "SEMBAKO & KEBUTUHAN SEHARI-HARI", back=(238, 230, 208), ink=(160, 46, 38), frame="Panel", depth=.04)
    H.tembok("Bata", (-X, f, Z), R, 1.95, bh, (), .12); T = f + bh + .04
    H.box("Wood", -X - .24, .05, T - .04, T, Z - .36, Z + .26); H.box("Wood", -X - .26, -X + .30, T - .04, T, -.42, Z - .36)
    with H.at(-.95, T, Z - .02, solid=False):
        H.toples_deret(8, .20, .075, .21)
    with H.at(-X - .02, T, .30, -90, solid=False):
        H.toples_deret(5, .20, .075, .21)
    with H.at(1.10, f, .55, 0):
        H.badan(1.15, .50, 0, .82, "Wood", "Panel", True, "tutup"); H.meja(1.2, .56, .855, mat="Wood")
        with H.at(-.25, .855, 0, solid=False):
            H.timbangan()
        with H.at(.30, .855, 0, solid=False):
            H.beras(2)
    with H.at(-.10, f, -Z + .14):
        H.rak(W - .5)
    with H.at(X - .14, f, -.35, -90):
        H.rak(1.6)
    with H.at(-.95, 2.24, Z + .02, solid=False):
        H.renceng(1.75, 6)
    with H.at(.95, 2.24, Z + .02, solid=False):
        H.renceng(1.6, 5, 3)
    with H.at(-X + .04, 2.24, .40, -90, solid=False):
        H.renceng(1.5, 6, 5)
    for x, m in ((-X + .10, "Bawang"), (-X + .56, "Card"), (-.55, "White")):
        with H.at(x, f, Z + .48):
            H.keranjang_isi(m) if m != "Card" else H.keranjang_isi("Onion")
    with H.at(-.98, f, Z + .50):
        H.peti_kayu(.44, .32, .26); [H.lump("Egg", (H.r.uniform(-.16, .16), .27, H.r.uniform(-.10, .10)), .06, .045, i, 0, 1, i, 0) for i in range(12)]
    with H.at(.18, f, Z + .52):
        H.stol_bar(.50, .16, "Wood", face=np.pi)
    with H.at(X + .15, f, Z + .15):
        H.gas_banyak(2)
        with H.at(.05, 0, -.36):
            H.galon()
        with H.at(.37, 0, -.36):
            H.galon()
    with H.at(-X - .45, f, -.95):
        H.gas_banyak(2)
    with H.at(-X - .50, f, -1.35):
        H.galon()
    with H.at(X - .1, 2.10, Z + .80, solid=False):
        H.bohlam(.18, 1.6)
    with H.at(-1.3, 1.6, -Z - .01, 180, solid=False):
        H.kotak_listrik()


@shop("toko-kelontong-pojok")
def pojok(H):
    W, D, f, h = 4.10, 3.80, .16, 3.00; X, Z = W / 2, D / 2; m = "Hijau2"; H.lantai(-X - 1.05, X + .85, -Z - .2, Z + 1.05, f, "Semen"); H.box("Semen", .55, 1.65, 0, .08, Z + 1.05, Z + 1.35)
    H.tembok(m, (X, f, -Z), L, W, h - f + .55, (), .12, "Inner"); H.tembok(m, (-X, f, -Z + .12), F, D - .12, h - f + .55, ((.75, 0, 2.95, 2.25),), .12, "Inner"); H.tembok(m, (X, f, Z), B, D - .12, h - f + .55, (), .12, "Inner"); H.tembok(m, (-X + .12, f, Z), R, W - .24, h - f + .55, ((1.10, 0, 3.45, 2.25),), .12, "Inner")
    H.box("Slab", -X + .1, X - .1, h, h + .10, -Z + .1, Z - .1); H.box("Inner", -X + .12, X - .12, h - .02, h, -Z + .12, Z - .12); [H.box("Semen", a[0], a[1], h + .55, h + .61, a[2], a[3]) for a in ((-X - .03, X + .03, Z - .15, Z + .03), (-X - .03, X + .03, -Z - .03, -Z + .15), (-X - .03, -X + .15, -Z + .15, Z - .15), (X - .15, X + .03, -Z + .15, Z - .15))]
    H.pintu_gulung((-X + 1.22, f, Z), R, 2.35, 2.25, .86); H.pintu_gulung((-X, f, -Z + .87), F, 2.20, 2.25, .86); H.kanopi((-X + .30, 2.86, Z), R, W - .1, .95, .26, "ZincBaru"); H.kanopi((-X, 2.86, -Z + .45), F, 3.0, .85, .24, "ZincBaru")
    with H.at(.95, h - .02, Z + .16, solid=False):
        H.papan("toko kelontong", "TOKO KELONTONG", 1.85, .70, "SEMBAKO & MINUMAN DINGIN", back=(240, 232, 210), ink=(160, 46, 38), frame="Wood", depth=.05)
    with H.at(.45, f, -Z + .14):
        H.rak(W - 1.1)
    with H.at(X - .14, f, .1, -90):
        H.rak(2.6)
    with H.at(-X + .62, f, -Z + .62 + .32, -90):
        H.lemari_dingin(.75, 1.95)
    with H.at(-X + .50, f, .70, -90):
        H.badan(1.0, .50, 0, .82, "Wood", "Panel", True, "tutup"); H.meja(1.06, .56, .855, mat="Wood")
        with H.at(0, .855, 0, solid=False):
            H.timbangan()
    with H.at(.75, f, .35):
        H.beras(4)
        with H.at(.50, 0, .1):
            H.karung(None, "Rice", .36, .40, .30)
    with H.at(-X - .55, f, -Z + .55, -90):
        H.rak_camilan(.60, 1.30, "Red")
    with H.at(-X - .22, f, Z + .30, -20):
        H.rak_camilan(.60, 1.20, "Kawat")
    with H.at(-X + .72, f, Z + .42, 8):
        H.krat_botol("Red", "Cola", 3)
    with H.at(X - .05, f, Z + .42):
        H.box("Kawat", -.36, .36, .50, .515, -.18, .18); H.box("Kawat", -.36, .36, .10, .115, -.18, .18); [H.box("Kawat", x - .012, x + .012, 0, 1.0, z - .012, z + .012) for x in (-.36, .36) for z in (-.18, .18)]; H.block(-.36, .36, -.18, .18, 1.)
        for y in (.115, .515):
            for x in (-.17, .17):
                with H.at(x, y, 0, solid=False):
                    H.galon(.38, .13) if y < .5 else H.galon()
    for x, z in ((X - .15, 2.35),):
        for i, c in enumerate(("Red", "Green", "Blue")):
            with H.at(x + .10 + i * .20, 2.18 - i * .05, Z + .55, solid=False):
                H.rod("String", (0, .10, 0), (0, .55, 0), .003, 4); H.tub(c, 0, 0, 0, .18, .14, .11, .85, .004)
    for i, (x, t) in enumerate(((-X + .55, "PULSA"),)):
        H.pic("Poster pulsa", lambda: nama(["PULSA", "TOKEN", "LISTRIK"], None, w=300, h=420, back=(236, 226, 196), ink=(178, 50, 42)), (x, f + 1.25, Z + .006), R, .34, .46)
    belakang(H, X, Z, f, 1.1, "Gulung")
    with H.at(-1.3, 1.6, -Z - .01, 180, solid=False):
        H.kotak_listrik()
    with H.at(0, h - .02, .2, solid=False):
        H.lampu_neon(1.3)


@shop("warung-teras")
def teras(H):
    W, D, f, yb, yf = 4.40, 3.10, .14, 2.60, 3.00; X, Z = W / 2, D / 2; H.lantai(-X - .95, X + .55, -Z - .15, Z + 1.05, f, "Semen"); H.box("Semen", .75, 1.65, 0, .07, Z + 1.05, Z + 1.35); m = "Krem2"
    H.tembok(m, (X, f, -Z), L, W, yb - f, ((2.6, 1.0, 3.6, 2.0), (.55, 0, 1.35, 2.0)), .12, "Inner"); H.jendela((X, f, -Z), L, 2.6, 1.0, 3.6, 2.0, 2, "Wood", .06); H.box("Wood", X - 1.33, X - .57, f, f + 1.98, -Z + .03, -Z + .07); H.block(X - 1.35, X - .55, -Z, -Z + .1, 2)
    H.sisi(m, -X, -Z + .12, -.45, f, yb + .02, yb + .14, (), -1, .12, "Inner"); H.sisi(m, X, -Z + .12, Z, f, yb + .02, yf, (), 1, .12, "Inner"); H.tembok(m, (.95, f, Z), R, X - .95 - .12, yf - f - .06, ((.45, 1.05, .95, 2.05),), .12, "Inner"); H.jendela((.95, f, Z), R, .45, 1.05, .95, 2.05, 1, "Wood", .05)
    H.box("Panel", -X, .95, 2.50, 2.60, Z - .10, Z); H.panel("Panel", (-X, 2.60, Z - .01), R, X + .95, yf - 2.60 - .03, True, .02, .18); H.sisi("Panel", -X, -.45, Z, 2.50, 2.70 + .06, yf - .02, (), -1, .04, None, False)
    for x, z in ((-X + .06, Z - .06), (.98, Z - .06), (-X + .06, -.45)):
        H.box("Wood", x - .072, x + .072, f, 2.9 if z > 0 else 2.75, z - .072, z + .072); H.block(x - .06, x + .06, z - .06, z + .06, 2.5)
    H.miring(W, D, yb + .04, yf + .04, "ZincOld", .26, .20, .36, "Panel", 5); H.kanopi((-X - .08, 2.48, Z), R, X + 1.05, .95, .24, "Canvas3", strut=.6); H.kanopi((-X, 2.48, -.75), F, 2.30, .85, .22, "ZincOld", strut=.6)
    with H.at(.40, 2.62, Z + .42, solid=False):
        H.papan("warung teras", "WARUNG KELONTONG", 1.60, .58, "TERAS RUMAH", back=(240, 230, 208), ink=(160, 46, 38), frame="Wood", depth=.04)
    T = f + .92
    with H.at(-.60, f, Z - .24):
        H.badan(X + 1.35 - .3 + .0, .46, 0, .885, "Panel", "Panel", True, "rak")
    with H.at(-X + .24, f, .28, -90):
        H.badan(1.45, .46, 0, .885, "Panel", "Panel", True, "rak")
    H.box("Wood", -X - .20, .92, T - .04, T, Z - .50, Z + .20); H.box("Wood", -X - .20, -X + .50, T - .04, T, -.45, Z - .50)
    with H.at(-1.35, T, Z - .14, solid=False):
        H.toples_deret(5, .20, .078, .21)
    with H.at(-.40, T, Z - .14, solid=False):
        H.timbangan(.10)
    with H.at(.02, T, Z - .12, solid=False):
        H.buku()
    with H.at(.48, T, Z - .14, solid=False):
        H.telur(3, 5)
    with H.at(-X + .10, T, .35, -90, solid=False):
        H.toples_deret(4, .20, .078, .21)
    with H.at(-.45, f, -Z + .14):
        H.rak(2.2)
    with H.at(1.05, f, -.45):
        H.lemari_dingin(.70, 1.85)
    with H.at(-.65, 2.38, Z + .02, solid=False):
        H.renceng(2.7, 6)
    with H.at(-X + .02, 2.38, .45, -90, solid=False):
        H.renceng(1.7, 6, 4)
    for x, m_ in ((-1.35, "Red"), (-.70, "Blue"), (.05, "Red")):
        with H.at(x, f, Z + .55, s=1.1):
            H.bakso(m_, 1, np.pi)
    for z, m_ in ((.75, "Blue"), (.05, "Blue")):
        with H.at(-X - .52, f, z, s=1.1):
            H.bakso(m_, 1, np.pi / 2)
    with H.at(1.62, f, Z + .02):
        H.rak_kayu(1.0, .86, 3, .30)
    H.tembok(m, (-X - .90, f, -.70), R, .92, 1.05, (), .12)
    with H.at(-X - .58, f, -.42):
        H.galon()
    with H.at(-X - .26, f, -.40):
        H.galon()
    with H.at(-X - .62, 2.10, -.35, solid=False):
        H.kerupuk_gantung(3)
    with H.at(-.2, 2.2, .3, solid=False):
        H.bohlam(.18, 1.5)


LOOK["Canvas3"] = lambda M, n: M(n, image=tarp([(150, 164, 160)]), rough=.8, double=True)


# --- fried chicken and catfish ---------------------------------------------------------------------------------------------------------------------------
def lukisan(words, w=1600, h=440, kinds=("lele", "piring", "ayam", "jago", "bebek"), back=(236, 228, 206)):
    """A hand-painted cloth banner: words above, animals in a row below."""
    im = Image.new("RGB", (w, h), back); d = ImageDraw.Draw(im); ink = (66, 48, 40); s = 120
    while d.textlength(words, pt(s, BLACK)) > w * .92:
        s -= 3
    d.text((w / 2, h * .22), words, (176, 40, 38), pt(s, BLACK), "mm")
    def poly(o, k, pts, c, ow=5):
        q = smooth([(o[0] + x * k, o[1] + y * k) for x, y in pts], n=6); q = [tuple(p) for p in q]; d.polygon(q, fill=c); d.line(q + q[:1], fill=ink, width=ow, joint="curve")
    def bird(o, k, body, wing, comb=True, neck=0., bill=(228, 160, 60), tail=(60, 84, 80)):
        for a in (-.10, .10):
            d.line([(o[0] + a * k, o[1] + .40 * k), (o[0] + (a + .03) * k, o[1] + .74 * k)], fill=bill, width=int(k * .05)); d.line([(o[0] + (a - .07) * k, o[1] + .76 * k), (o[0] + (a + .12) * k, o[1] + .74 * k)], fill=bill, width=int(k * .04))
        poly(o, k, [(.36, .02), (.60, -.38), (.80, -.42), (.78, -.10), (.58, .20), (.40, .26)], tail) if tail else None
        poly(o, k, [(-.42, .0), (-.46, -.44 - neck), (-.28, -.50 - neck), (-.18, -.10), (.20, -.10), (.48, .0), (.36, .34), (0, .48), (-.30, .34)], body); poly(o, k, [(-.12, .02), (.22, -.02), (.40, .14), (.18, .28), (-.06, .22)], wing, 4)
        c = (o[0] - .37 * k, o[1] - (.52 + neck) * k); d.ellipse((c[0] - .15 * k, c[1] - .15 * k, c[0] + .15 * k, c[1] + .15 * k), fill=body, outline=ink, width=5); d.polygon([(c[0] - .13 * k, c[1] - .04 * k), (c[0] - .34 * k, c[1] + .03 * k), (c[0] - .13 * k, c[1] + .08 * k)], fill=bill, outline=ink); d.ellipse((c[0] - .07 * k, c[1] - .07 * k, c[0] - .01 * k, c[1] - .01 * k), fill=(20, 20, 20))
        if comb:
            [d.ellipse((c[0] + (-.13 + i * .09) * k, c[1] - .26 * k, c[0] + (-.01 + i * .09) * k, c[1] - .10 * k), fill=(200, 40, 40)) for i in range(3)]; d.ellipse((c[0] - .14 * k, c[1] + .08 * k, c[0] - .04 * k, c[1] + .24 * k), fill=(200, 40, 40))
    n = len(kinds); k = min(h * .30, w / n * .52)
    for i, q in enumerate(kinds):
        o = (w * (i + .5) / n, h * .66)
        if q == "lele":
            poly(o, k, [(-.80, .05), (-.60, -.20), (-.20, -.26), (.40, -.12), (.80, -.05), (1.02, -.26), (1.0, .26), (.80, .10), (.30, .22), (-.30, .28), (-.68, .22)], (92, 100, 104)); d.ellipse((o[0] - .66 * k, o[1] - .10 * k, o[0] - .58 * k, o[1] - .02 * k), fill=(250, 250, 240)); [d.line([(o[0] - .74 * k, o[1] + .06 * k), (o[0] - 1.0 * k, o[1] + (.06 + a) * k)], fill=ink, width=4) for a in (-.24, -.06, .12, .28)]; poly(o, k, [(-.20, -.24), (.05, -.46), (.35, -.14)], (72, 80, 86), 4)
        elif q == "piring":
            d.ellipse((o[0] - k, o[1] - .30 * k, o[0] + k, o[1] + .58 * k), fill=(250, 250, 246), outline=ink, width=5); poly(o, k * .8, [(-.6, .1), (-.2, -.28), (.4, -.22), (.7, .12), (.3, .36), (-.3, .34)], (196, 96, 44)); [d.ellipse((o[0] + a * k - 14, o[1] + b * k - 14, o[0] + a * k + 14, o[1] + b * k + 14), fill=c) for a, b, c in ((-.62, .22, (70, 140, 60)), (.66, .20, (204, 50, 40)), (-.45, .36, (70, 140, 60)), (.5, .34, (204, 50, 40)))]
        elif q == "ayam":
            bird(o, k, (206, 126, 58), (170, 84, 40), True, 0, tail=(150, 74, 36))
        elif q == "jago":
            bird(o, k, (188, 70, 40), (110, 48, 34), True, .08)
        else:
            bird(o, k, (240, 236, 222), (214, 206, 186), False, .14, (234, 150, 50), None)
    a = np.asarray(im, float) * (1 + noise(512, (60, .05), (2, .02), seed=4)[: min(512, h), :][:, np.arange(w) % 512][..., None]) if h <= 512 else im
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


@part
def kain_lukis(H, key, words, w, h, kinds=("lele", "piring", "ayam", "jago", "bebek")):
    """The painted cloth, its upper edge at y = 0, tied at both ends."""
    m = f"Kain {key}"
    if m not in H.B.mats:
        H.M(m, image=lukisan(words, int(440 * w / h) // 2 * 2, 440, kinds), rough=.9, double=True)
    x = np.linspace(-w / 2, w / 2, 9); H.terpal([[(u, -v * h - .04 * np.sin(np.pi * (u / w + .5)) * (1 - v * .3), .03 * np.sin(i * 1.7) * v) for i, u in enumerate(x)] for v in (0, .5, 1)][::-1], m, 1., 0, 2); [H.rod("String", (s * w / 2, 0, 0), (s * (w / 2 + .12), .06, 0), .005, 4) for s in (-1, 1)]


def tenda_makan(H, key, words):
    W, D, ye, yr = 4.60, 3.20, 2.25, 2.95; X, Z = W / 2, D / 2
    H.rangka(W, D, ye, yr, "Tin", .034); H.atap_terpal(W, D, ye + .12, yr + .10, "TarpBlue", .16, .22, .16, .04, bays=5)
    with H.at(-W / 4, .02, -Z - .04):
        H.dinding_terpal(W / 2, ye - .02, "TarpBlue")
    with H.at(W / 4, .02, -Z - .035):
        H.dinding_terpal(W / 2, ye - .02, "TarpOrange", 5)
    H.block(-X, X, -Z - .07, -Z, 2.)
    with H.at(.15, ye - .20, Z + .20, solid=False):
        H.kain_lukis(key, words, W - .35, .66)
    with H.at(-X - .15, ye - .16, 0, -90, solid=False):
        H.kain_lukis(key, words, D - .3, .56)
    with H.at(-X + .42, 0, Z - .55):
        H.talang_kompor(.55, .50, 1, .74, ("wajan",), False)
    with H.at(-X + .92, 0, Z - .30):
        H.tabung([(-.05, .40, -.05), (-.20, .55, -.15), (-.32, .66, -.20)])
    with H.at(-X + .42, 0, -.25):
        H.galon()
    with H.at(-X + .75, 0, -.55, -90):
        H.meja_baja(1.35, .55, .84)
        with H.at(-.35, .84, 0, solid=False):
            H.piring("White", 12)
        with H.at(-.02, .84, 0, solid=False):
            H.piring("White", 9)
        with H.at(.40, .84, 0, solid=False):
            H.ulekan_daun(8, .40)
    with H.at(.35, 0, -Z + .42):
        H.meja_baja(1.7, .50, .90)
        for x in (-.6, -.42):
            with H.at(x, .90, 0, solid=False):
                H.toples("Chilisauce", .06, .15, "Red")
        with H.at(-.10, .90, 0, solid=False):
            H.cobek(.15)
        with H.at(.45, .90, 0, solid=False):
            H.dandang(.15, .22, 1)
    with H.at(X - .72, 0, .05):
        H.meja_baja(1.15, .56, .84)
        with H.at(.05, .84, 0, solid=False):
            H.etalase(.95, .46, .55, 2, (nampan("Drum", 3), nampan("Tofu", 3)))
            with H.at(-.15, .56, 0, solid=False):
                H.ulekan_daun(4, .30)
    for x, z in ((.10, Z - .52), (X - .75, Z - .30)):
        k = 1.7 if x < .5 else 1.05
        with H.at(x, 0, z - (.0 if x < .5 else .30)):
            if x < .5:
                H.meja(k, .66, .74, mat="Wood"); [H.box("Wood", a * (k / 2 - .07) - .03, a * (k / 2 - .07) + .03, 0, .70, b * .26 - .03, b * .26 + .03) for a in (-1, 1) for b in (-1, 1)]; [H.box("Wood", -k / 2 + .06, k / 2 - .06, .60, .70, b * .26 - .012, b * .26 + .012) for b in (-1, 1)]; H.block(-k / 2, k / 2, -.33, .33, .74)
                with H.at(-.35, .74, 0, solid=False):
                    H.saus_meja()
                with H.at(.05, .74, 0, solid=False):
                    H.tisu()
                with H.at(.45, .74, .05, solid=False):
                    H.cobek(.09)
                for s in (-1, 1):
                    with H.at(0, 0, s * .60):
                        H.bangku_panjang(k - .1, .26, .45, "Wood", (np.pi if s > 0 else 0.,), 3)
            else:
                with H.at(0, 0, .46):
                    H.bangku_panjang(k, .26, .45, "Wood", (np.pi,), 2)
    for x, z in ((-1.0, .6), (.9, .6), (-.2, -.6)):
        with H.at(x, ye + .25, z * .4, solid=False):
            H.bohlam(.55, 1.6)


@shop("tenda-penyetan", "furniture")
def tenda_penyetan(H):
    tenda_makan(H, "penyetan", "PENYETAN KHAS LAMONGAN - SAMBAL COBEK")


@shop("tenda-pecel-lele", "furniture")
def tenda_lele(H):
    tenda_makan(H, "pecel lele", "PECEL LELE - SEAFOOD - AYAM GORENG")


@shop("stand-penyetan", "furniture")
def stand_penyetan(H):
    W, D, y0, h = 1.60, .80, .14, .74; T = y0 + h + .035; X, Z = W / 2, D / 2
    H.badan(W, D, y0, h, "Panel", "Panel", True, "rak", inner="Panel"); H.meja(W + .24, D + .20, T, mat="Wood"); H.tiang4(W - .04, D - .04, T, 2.10, "Panel", .055); H.pelana_kain(W, D + .20, 2.08, 2.46, "Pelangi", .24, .16, "Panel", .10)
    H.kanopi((-X - .10, 2.08, -Z - .1), F, D + .20, .62, .16, "Pelangi", "Panel", 2, .55)
    with H.at(.05, 1.52, Z + .29, solid=False):
        H.papan("penyetan kekinian", ["PENYETAN KEKINIAN", "SAMBAL PEDAS"], 1.25, .34, back=(238, 228, 204), ink=(166, 48, 38), frame="Panel")
    with H.at(-X + .02, 1.30, Z + .04, solid=False):
        H.menu_gantung("menu penyetan", .24, .36, False, title="MENU", rows=("Ayam|15", "Lele|13", "Bebek|22", "Tempe|8", "Nasi|4"))
    with H.at(.42, T, .0, solid=False):
        H.etalase(.72, .52, .52, 2, (nampan("Drum", 2), nampan("Tofu", 2)))
        with H.at(.10, .53, 0, solid=False):
            H.kotak_martabak(3)
    with H.at(-.16, T, .12, solid=False):
        H.cobek(.13)
    with H.at(-.52, T, .05, solid=False):
        H.kotak_martabak(4)
    with H.at(-.20, T, -.22, solid=False):
        H.saus_meja()
    H.box("Wood", X + .12, X + .42, T - .04, T - .005, -.30, .30)
    with H.at(X + .27, T - .005, 0, solid=False):
        H.keranjang("Cracker", .14, .08)
    with H.at(-X - .55, 0, .0):
        H.talang_kompor(.50, .46, 1, .72, ("wajan",), False)
    with H.at(-X - .22, 0, Z + .10):
        H.tabung([(-.05, .42, -.10), (-.15, .56, -.2), (-.25, .66, -.3)])
    for x in (-X + .08, X - .08):
        for z in (-Z + .08, Z - .08):
            H.kastor(x, y0, z, .055)
    for x, z, a in ((.30, Z + .50, np.pi), (.85, Z + .38, np.pi)):
        with H.at(x, 0, z, s=1.05):
            H.bakso("LightGrey", 1, a)
    H.bent("Iron", [(X + .05, 2.05, Z), (X + .20, 2.10, Z + .05), (X + .30, 2.02, Z + .08)], .008, 6)
    with H.at(X + .30, 2.60, Z + .08, solid=False):
        H.lathe("Dark", (0, -.70, 0), [(0, .12), (.03, .11), (.08, .05), (.12, .02), (.13, 0)], 20); H.lathe("Lamp", (0, -.73, 0), [(0, 0), (.02, .03), (.05, .035), (.08, .01)], 12)


LOOK["Pelangi"] = lambda M, n: M(n, image=tarp([(66, 128, 172), (222, 108, 58), (92, 158, 120)]), rough=.75, double=True)


@shop("warung-penyetan")
def warung_penyetan(H):
    W, D, f, ye, yr = 5.00, 3.60, .15, 2.60, 3.45; X, Z = W / 2, D / 2; m = "Krem2"; H.lantai(-X - .70, X + .55, -Z - .2, Z + 1.05, f, "Semen")
    H.tembok(m, (X, f, -Z), L, W, ye - f, ((.6, 0, 1.4, 2.0), (2.4, 1.2, 3.1, 1.95)), .12, "Inner"); H.jendela((X, f, -Z), L, 2.4, 1.2, 3.1, 1.95, 2, "Wood", .05); H.box("Panel", X - 1.38, X - .62, f, f + 1.98, -Z + .03, -Z + .07); H.block(X - 1.4, X - .6, -Z, -Z + .1, 2)
    H.tembok(m, (-X, f, -Z + .12), F, 1.30, ye - f, (), .12, "Inner"); H.tembok(m, (X, f, Z), B, D - .12, ye - f, ((.7, .95, 1.9, 2.0),), .12, "Inner")
    for x, z in ((-X + .07, Z - .07), (-.95, Z - .07), (X - .07, Z - .07), (-X + .07, -.42)):
        H.box("Wood", x - .082, x + .082, f, ye, z - .082, z + .082); H.block(x - .07, x + .07, z - .07, z + .07, ye)
    H.box("Panel", -X, X, ye - .14, ye, Z - .12, Z - .02); H.pelana(W, D, ye, yr, "ZincBaru", .28, .50, "Panel", m, boards=False); H.kanopi((-X, 2.55, -Z + .9), F, D - .85, .70, .20, "ZincBaru")
    with H.at(.55, ye + .12, Z + .52, solid=False):
        H.papan("warung penyetan", ["WARUNG PENYETAN", "SAMBAL ULEK", "AYAM & BEBEK GORENG"], 1.9, .85, back=(240, 230, 206), ink=(170, 44, 38), frame="Wood", depth=.05)
    T = f + .92
    with H.at(.75, f, Z - .10):
        H.badan(3.2, .50, 0, .885, "Wood", "Panel", True, "rak"); H.meja(3.35, .66, .92, mat="Wood")
        with H.at(-.95, .92, 0, solid=False):
            H.etalase(1.05, .50, .52, 2, (nampan("Drum", 3), nampan("Tofu", 3)))
            with H.at(.1, .53, 0, solid=False):
                H.ulekan_daun(4, .34)
        with H.at(.05, .92, .1, solid=False):
            H.saus_meja()
        with H.at(.45, .92, 0, solid=False):
            H.tempat_sendok("Red")
        with H.at(1.30, .92, -.05, solid=False):
            H.soft("White", (0, .17, 0), (.30, .34, .30), .02, .4)
            with H.at(0, .34, 0, solid=False):
                H.galon(.36, .13)
    with H.at(-X + .62, f, Z - .30):
        H.badan(1.05, .85, 0, .80, "Wood", "Panel", True, "rak"); H.meja(1.12, .92, .835, mat="Wood")
        with H.at(-.22, .835, .12, solid=False):
            H.cobek(.17)
        with H.at(.22, .835, .10, solid=False):
            H.cobek(.13)
        with H.at(.05, .835, -.25, solid=False):
            H.talenan(.36, .24, food="Tomato")
    with H.at(-X + .55, f, -.10, -90):
        H.talang_kompor(1.15, .55, 2, .74, ("wajan", "wajan"), False)
    H.solid("Ash", Polygon([(-.62, 0), (.62, 0), (.20, .42), (-.20, .42)]), (-X + .92, 1.72, -.10), F, UP, .74, back=True)
    with H.at(-X + .55, 2.14, -.10, solid=False):
        H.rod("Tin", (0, 0, 0), (0, 1.30, 0), .09, 18)
        with H.at(0, 1.30, 0, solid=False):
            H.cerobong(.05, .09)
    with H.at(-.35, f, -Z + .45):
        H.meja_baja(1.9, .52, .86)
        with H.at(-.5, .86, 0, solid=False):
            H.piring("White", 12)
        with H.at(-.15, .86, 0, solid=False):
            H.piring("White", 10)
        with H.at(.45, .86, 0, solid=False):
            H.dandang(.17, .26, 1)
    with H.at(.55, 1.65, -Z + .14, solid=False):
        H.menu_gantung("menu warung penyetan", .60, .52, True, rows=("Ayam penyet|15", "Bebek|23", "Lele|13", "Tahu tempe|8", "Es teh|3"), size=(480, 420))
    for i in range(5):
        with H.at(-.45 + i * .56, f, Z + .58, s=1.1):
            H.bakso("Blue", 1, np.pi)
    with H.at(-X + 1.30, f, Z + .50, 6):
        H.krat_botol("Red", "Cola", 2)
    with H.at(X - .05, f, Z + .40):
        H.krat_botol("Yellow", "Teh", 2)
    with H.at(-X - .42, f, -1.35):
        H.gas_banyak(8)
    with H.at(-X - .25, f, Z - .35):
        H.lathe("Dark", (0, 0, 0), [(0, 0), (0, .15), (.22, .22), (.42, .19), (.46, .15), (.50, .16), (.50, .13), (.45, 0)], 26); H.block(-.2, .2, -.2, .2, .5)
    for x in (-1.6, .1, 1.6):
        with H.at(x, 2.55, Z - .5 + .0, solid=False):
            H.bohlam(.30, 1.7)
    with H.at(-1.6, 1.6, -Z - .01, 180, solid=False):
        H.kotak_listrik()


@shop("warteg-bahari")
def bahari(H):
    W, D, f, yb, yf = 5.00, 3.70, .16, 2.70, 3.30; X, Z = W / 2, D / 2; H.lantai(-X - 1.0, X + .45, -Z - .15, Z + 1.15, f, "Semen"); bh = .92; T = f + .98
    def dua(o, a, w, holes=(), top="KuningW", h=yb - f):                # blue below, yellow above
        H.tembok("BiruW", o, a, w, bh, [(q[0], q[1], q[2], min(bh, q[3])) for q in holes if q[1] < bh], .12, "Inner"); H.tembok(top, np.array(o, float) + [0, bh, 0], a, w, h - bh, [(q[0], max(0, q[1] - bh), q[2], q[3] - bh) for q in holes if q[3] > bh], .12, "Inner", block=False)
    dua((X, f, -Z), L, W, ((2.6, 0, 3.4, 2.0),), "Krem2"); H.box("Panel", X - 3.38, X - 2.62, f, f + 1.98, -Z + .03, -Z + .07); H.block(X - 3.4, X - 2.6, -Z, -Z + .1, 2)
    dua((-X, f, -Z + .12), F, 1.75, ((.45, .95, 1.40, 2.05),)); H.jendela((-X, f, -Z + .12), F, .45, .95, 1.40, 2.05, 2, "Baja", .05); dua((X, f, Z), B, D - .12, (), "KuningW"); H.sisi("KuningW", -X, -Z + .12, Z, yb - .06, yb + .02, yf - .03, (), -1, .10, None, False); H.sisi("KuningW", X, -Z + .12, Z, yb - .06, yb + .02, yf - .03, (), 1, .10, None, False)
    for x, z in ((-X + .10, Z - .10), (.95, Z - .10), (X - .10, Z - .10), (-X + .10, -Z + 1.95)):
        H.box("KuningW", x - .112, x + .112, f, 2.72, z - .112, z + .112); H.block(x - .1, x + .1, z - .1, z + .1, 2.7)
    H.box("KuningW", -X, X, 2.55, yf - .06, Z - .20, Z - .02); H.miring(W, D, yb + .04, yf + .04, "ZincBaru", .28, .25, .85, "Panel", 6); H.kanopi((-X, 2.55, -Z + .5), F, D - .45, .90, .24, "ZincBaru")
    with H.at(1.35, 2.42, Z + .10, solid=False):
        H.papan("warteg bahari", "WARTEG BAHARI", 1.9, .56, "SEDIA MASAKAN KHAS TEGAL", back=(248, 214, 92), ink=(176, 40, 38), frame="BiruW", depth=.05)
    # the counter in an L, tiled blue, with the glass case on it
    H.tembok("BiruW", (-X, f, Z), R, X + .95, T - f - .05, (), .12); H.tembok("BiruW", (-X, f, -Z + 1.87), F, D - 1.87 - .12, T - f - .05, (), .12); H.box("Wood", -X - .26, .95, T - .05, T, Z - .42, Z + .28); H.box("Wood", -X - .26, -X + .42, T - .05, T, -Z + 1.87, Z - .42)
    food = lambda *k: bowls_of(*k); q = (food("Noodle", "Meat", "Scallion", "Tofu", "Chilli", "Egg"), food("Tomato", "Bihun", "Meat", "Butter", "Cracker", "Scallion"))
    with H.at(-.80, T, Z - .16, solid=False):
        H.etalase(2.6, .46, .56, 2, q)
    with H.at(-X + .20, T, .55, -90, solid=False):
        H.etalase(1.10, .42, .56, 2, tuple(food("Noodle", "Tofu", "Chilli") if i else food("Meat", "Scallion", "Egg") for i in range(2)))
    with H.at(-.2, T + .57, Z - .16, solid=False):
        H.piring("White", 9)
    with H.at(.72, T, Z - .16, solid=False):
        H.lathe("White", (0, 0, 0), [(0, 0), (0, .12), (.20, .14), (.26, .12), (.29, .03), (.31, .03), (.315, 0)], 26); H.lathe("Tin", (0, .19, 0), [(0, .143), (.02, .143)], 26)
    for i in range(4):
        with H.at(-1.7 + i * .72, f, Z + .66, s=1.1):
            H.bakso("Blue", 1, np.pi)
    for z in (.95, .30):
        with H.at(-X - .62, f, z, s=1.1):
            H.bakso("Blue", 1, np.pi / 2)
    with H.at(-X - .55, f, -.95, -90):
        H.box("White", -.17, .17, 0, .92, -.16, .16); H.box("Dark", -.11, .11, .60, .78, .16, .165); H.block(-.17, .17, -.16, .16, 1.3)
        with H.at(0, .92, 0, solid=False):
            H.galon()
        with H.at(.40, 0, 0):
            H.ember("Red", .13, .24)
    with H.at(X + .02, f, Z + .42):
        H.bin(0, 0, 0, "Grey", .55, .16)
    H.pintu_gulung((1.05, f, Z - .04), R, X - 1.25, 2.30, .80, "Hijau3")
    with H.at(.3, f, -Z + .45):
        H.meja_baja(2.2, .52, .86)
        with H.at(-.6, .86, 0, solid=False):
            H.kompor(2, .7)
            with H.at(.165, .165, 0):
                H.wajan(.18, True)
            with H.at(-.165, .165, 0):
                H.dandang(.14, .18, 1)
        with H.at(.6, .86, 0, solid=False):
            H.rak_piring()
    with H.at(1.75, f, -.4):
        H.meja_lipat(.9, .6, .74, "Wood")
        with H.at(0, 0, .52):
            H.bakso("Blue", 1, np.pi)
    for x in (-1.5, .6):
        with H.at(x, 2.62, 0, solid=False):
            H.lampu_neon(1.2)
    with H.at(-1.6, 1.6, -Z - .01, 180, solid=False):
        H.kotak_listrik()


LOOK["Hijau3"] = lambda M, n: M(n, image=paint((66, 128, 98), 5, .3), rough=.5, metal=.2, double=True)


@shop("angkringan-tikar", "furniture")
def tikar(H):
    H.lantai(-2.3, 2.3, -1.6, 1.9, .05, "Pave")
    with H.at(0, .05, -.45):
        W, D, T = H.gerobak_angkring(); ye = 2.0; H.tiang4(W - .06, D - .06, T, ye, "Panel", .06); H.pelana_kain(W + .10, D + .35, ye, ye + .36, "Canvas", .24, .14); [H.box("Panel", -W / 2, W / 2, ye - .28, ye - .02, z - .012, z + .012) for z in (-D / 2 + .03, D / 2 - .03)]
        for x, z in ((W / 2 + .22, D / 2 + .1),):
            with H.at(x, ye - .36, z, solid=False):
                H.lentera(.24); H.rod("Iron", (0, .2, 0), (0, .38, 0), .004, 5)
    for x, z, a in ((-1.55, .95, 0), (1.50, .95, 0)):
        with H.at(x, .05, z, a):
            H.tikar(1.35, 1.25)
            with H.at(0, .008, 0):
                H.meja_rendah(.78, .50)
                with H.at(.15, .30, 0, solid=False):
                    H.tisu() if x < 0 else H.gelas("Tea")
    with H.at(-.45, .05, .45, 8):
        H.peti_kayu(.46, .34, .30)
        with H.at(0, .29, 0, solid=False):
            H.nasi_kucing(9, .15)
    with H.at(1.35, .05, -.35, -10):
        H.peti_kayu(.42, .32, .28)
        [H.lump("Card", (H.r.uniform(-.14, .14), .30, H.r.uniform(-.09, .09)), .09, .07, i, 0, .9, i, .1) for i in range(9)]


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        H = Lapak(); fn, kind = ALL[n]; fn(H); H.done(sys.argv[1], n, kind=kind)
