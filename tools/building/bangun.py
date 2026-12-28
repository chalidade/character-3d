"""Walls, windows, floors, a tree and larger workshop furniture for small shops, on top of struktur.py."""
from importlib import import_module
from struktur import *

P_ = import_module("pohon-peneduh")
for _n in ("foliage", "card", "grow", "limb", "trunk"):
    setattr(Lapak, _n, vars(P_.Tree)[_n])
LOOK["Bark"] = lambda M, n: M(n, image=wood((112, 92, 74), seed=9), rough=.95)
LOOK["Terpal2"] = lambda M, n: M(n, image=tarp([(58, 104, 168)]), rough=.55, double=True)
LOOK["Batako"] = lambda M, n: M(n, image=Image.merge("RGB", [bricks((158, 156, 150), (134, 132, 126), 768, 6, 12, 5).convert("L").point(lambda v, k=k: int(min(255, (150 + (v - 150) * .55) * k))) for k in (1.02, 1.01, .97)]), rough=.95)
LOOK["Bata"] = lambda M, n: M(n, image=bricks((162, 88, 64), (176, 164, 150), 1024, 12, 36, 3), rough=.92)
LOOK["Tripleks"] = lambda M, n: M(n, image=paint((196, 152, 98), 6, .45), rough=.8)
LOOK["Semen"] = lambda M, n: M(n, image=stained((160, 160, 154), 9, amount=.45), rough=.93)
LOOK["Genangan"] = lambda M, n: M(n, lin((92, 112, 124)), .06, 0, alpha=.42, coat=1.)
LOOK["Baja"] = lambda M, n: M(n, lin((104, 112, 122)), .5, .3)
LOOK["Oranye4"] = lambda M, n: M(n, lin((214, 92, 40)), .4)


from masakan import WAVE as ZIG


# --- shell -------------------------------------------------------------------------------------------------------------------------------------
@part
def tembok(H, mat, o, a, w, h, holes=(), t=.12, inner=None, tex=1.6, block=True):
    """A wall seen from both sides. o: its lower corner on the outside, a: along it, the outside at a x UP. holes: (x0, y0, x1, y1)."""
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, HIGH); s = rect(0, 0, w, h)
    for q in holes:
        s = s.difference(rect(*q))
    H.solid(mat, s, o - n * t + HIGH * .012, a, UP, t, back=True, tex=tex, grid=.36)
    if inner:
        q = affinity.scale(s, -1, 1, origin=(w / 2, 0)); H.sheet(inner, q, o - n * (t + .003) + a * w + HIGH * .012, -a, UP, tex, .36)
    if block:
        doors = sorted((q[0], q[2]) for q in holes if q[1] < .5 and q[3] > 1.7); x = 0.
        for u, v in doors + [(w, w)]:
            if u - x > .03:
                p, r = o + a * x, o + a * u - n * t; H.block(min(p[0], r[0]), max(p[0], r[0]), min(p[2], r[2]), max(p[2], r[2]), h)
            x = max(x, v)


@part
def jendela(H, o, a, x0, y0, x1, y1, panes=2, frame="Frame", deep=.05, top=0, doors=False, t=.05, block=True):
    """Glass in a frame within an opening of tembok."""
    H.window(o, a, x0, y0, x1, y1, panes, top, frame, deep, t, doors=doors)
    if block:
        o, a = np.array(o, float), np.array(a, float); n = np.cross(a, HIGH); p, r = o + a * x0, o + a * x1 - n * .10; H.block(min(p[0], r[0]), max(p[0], r[0]), min(p[2], r[2]), max(p[2], r[2]), y1)


@part
def seng_dinding(H, o, a, w, h, mat="Zinc", block=True):
    """A wall of corrugated sheets."""
    o, a = np.array(o, float), np.array(a, float); H.ribbed(mat, o + HIGH * .015, a, np.array(UP, float), w, h - .015, ZIG, .085, 1.6, step=.36, both=True, smooth_=True)
    if block:
        n = np.cross(a, HIGH); p, r = o, o + a * w - n * .05; H.block(min(p[0], r[0]) - .01, max(p[0], r[0]) + .01, min(p[2], r[2]) - .01, max(p[2], r[2]) + .01, h)


@part
def lantai(H, x0, x1, z0, z1, h=.12, mat="Slab", skirt=None):
    """A raised floor one can walk on."""
    H.solid(mat, rect(x0, -z1, x1, -z0), (0, 0, 0), R, B, h, tex=2., grid=.7); H.floor(x0, x1, z0, z1, h)


@part
def tanjakan(H, x0, x1, z0, z1, h, mat="Slab"):
    """A ramp up to a floor: h at z0, zero at z1."""
    H.quad(mat, (x0, 0.004, z1), (x1, 0.004, z1), (x1, h, z0), (x0, h, z0), 2.); [H.solid(mat, Polygon([(z1, 0), (z0, 0), (z0, h)]), (x, 0, 0), F, UP, .004, back=True, grid=.12) for x in (x0, x1)]
    for i in range(4):
        H.floor(x0, x1, z0 + (z1 - z0) * i / 4, z0 + (z1 - z0) * (i + 1) / 4, h * (1 - (i + .5) / 4))


@part
def got(H, x0, x1, z0, z1, y):
    """A drain with an iron grille, let into the floor."""
    H.box("Black", x0, x1, y + .001, y + .003, z0, z1); long = x1 - x0 > z1 - z0
    for u in (np.arange(x0, x1, .045) if long else np.arange(z0, z1, .045)):
        H.box("Iron", u, u + .016, y + .003, y + .010, z0, z1) if long else H.box("Iron", x0, x1, y + .003, y + .010, u, u + .016)
    for a in ((x0, x1, z0, z0 + .02), (x0, x1, z1 - .02, z1), (x0, x0 + .02, z0, z1), (x1 - .02, x1, z0, z1)):
        H.box("Iron", a[0], a[1], y + .001, y + .012, a[2], a[3])


@part
def genangan(H, x, z, y, r=.35, seed=1):
    """A puddle."""
    g = np.random.default_rng(seed); t = np.linspace(0, 2 * np.pi, 13)[:-1]; H.sheet("Genangan", Polygon(smooth([(r * g.uniform(.6, 1.15) * np.cos(a) * 1.4, r * g.uniform(.6, 1.1) * np.sin(a)) for a in t], n=4)), (x, y + .003, z), R, B)


# --- a tree ------------------------------------------------------------------------------------------------------------------------------------
@part
def pohon(H, h=4.6, r=1.9, trunk=.24, seed=3, cards=46):
    """A shade tree with leaves of flat twigs."""
    g = np.random.default_rng(seed); P_.LIGHT = True; H.foliage("angsana", (((86, 128, 56), (132, 168, 76)), ((64, 104, 46), (98, 138, 60)), ((50, 86, 40), (78, 116, 52))), seed); P_.LIGHT = False
    b = h - r * 1.05; axis = lambda v: np.array([.07 * np.sin(v * 1.2), v, .05 * np.sin(v * 1.0 + 1)]); H.trunk(trunk, trunk * .80, b, axis, trunk * 1.2, 5, seed); top = axis(b - .1); mid = np.array([0, h - r * .55, 0]); C = [(np.array([0, h - r * .30, 0]), r * .55)]
    for ring, m, y, k in ((.62, 6, h - r * .55, .52), (.60, 5, h - r * .95, .44)):
        for i in range(m):
            t = 2 * np.pi * i / m + ring * 3 + (m == 5) * .5; C.append((np.array([r * ring * np.cos(t), y + g.uniform(-.1, .1), r * ring * np.sin(t)]), r * k * g.uniform(.92, 1.1)))
    for c, s in C:
        m = top * .5 + c * .5 + [0, -.10, 0] + g.normal(0, .06, 3); H.limb([top - [0, .25, 0], m, c - [0, s * .2, 0]], [trunk * .5, trunk * .3, .03], 9); o = unit((c - mid + 1e-6)[None])[0]
        for j in range(4):
            d = unit((g.normal(0, 1, 3) + o * .6)[None])[0]; H.limb([c - [0, s * .2, 0], c + d * s * .6], [.03, .01], 5, .4)
        for j in range(cards):
            d = unit((g.normal(0, 1, 3) + o * .35 + [0, .25, 0])[None])[0]; q = c + d * [1., .72, 1.] * s * g.uniform(.55, .95); low = d[1] < -.25 or d @ o < -.35; w = unit((d * .8 + g.normal(0, .45, 3) + [0, -.15, 0])[None])[0]; l = r * g.uniform(.30, .42); H.card(q - w * l * .4, w, unit((d + [0, .5, 0])[None])[0], l, l * .95, unit((d + [0, .35, 0])[None])[0], 2 if low else (0 if d[1] > .15 or g.random() < .4 else 1))
    H.grow(); H.block(-trunk * 1.1, trunk * 1.1, -trunk * 1.1, trunk * 1.1, 3.)


@part
def terpal_gantung(H, corners, sag=.25, mat="Terpal2", poles=(), lean=.10, ropes=True, r=.036):
    """A tarpaulin tied to poles at its corners (given in order round it: front left, front right, back right, back left)."""
    c = np.array(corners, float); u = np.linspace(0, 1, 5); g = []
    for v in u:
        row = []
        for w in u:
            p = (c[0] * (1 - w) + c[1] * w) * (1 - v) + (c[3] * (1 - w) + c[2] * w) * v; k = 16 * w * (1 - w) * v * (1 - v); e = 4 * (w * (1 - w) * (abs(v - .5) * 2) + v * (1 - v) * (abs(w - .5) * 2)); m = c.mean(0); p = p + (m - p) * [.10, 0, .10] * e; p[1] -= sag * k + sag * .35 * e; row.append(p)
        g.append(row)
    H.terpal(g, mat, 1., 0, 3)
    for i in poles:
        d = np.sign(c[i] - c.mean(0)) * [1, 0, 1]; q = c[i] + d * .03; S_ = import_module("stand-umkm"); S_.pole(H, (q[0] + d[0] * lean, 0, q[2] + d[2] * lean), (q[0] - d[0] * .02, q[1] + .16, q[2] - d[2] * .02), r); S_.lash(H, (q[0], q[1] - .02, q[2]), r * 1.2); H.block(q[0] - .06 + d[0] * lean / 2, q[0] + .06 + d[0] * lean / 2, q[2] - .06 + d[2] * lean / 2, q[2] + .06 + d[2] * lean / 2, 2)
        if ropes:
            e = q + d * [.75, 0, .45]; H.rod("String", (q[0], q[1] + .05, q[2]), (e[0], .05, e[2]), .005, 5); H.rod("Iron", (e[0], .12, e[2]), (e[0] - d[0] * .04, 0, e[2]), .009, 6)


# --- workshop ------------------------------------------------------------------------------------------------------------------------------------
@part
def pres_ban(H, api=True):
    """The vulcanising press: an iron arch with a screw, a hot plate and a small flame under it."""
    H.box("CastIron", -.17, .17, .10, .125, -.11, .11); [H.box("CastIron", s * .15 - .014, s * .15 + .014, 0, .10, z - .014, z + .014) for s in (-1, 1) for z in (-.09, .09)]; H.bent("CastIron", [(-.14, .12, 0), (-.14, .34, 0), (-.10, .42, 0), (0, .45, 0), (.10, .42, 0), (.14, .34, 0), (.14, .12, 0)], .020, 9, step=.03)
    H.turned("CastIron", (0, .43, 0), UP, [(0, .036), (.05, .036)], 16); H.rod("Steel", (0, .22, 0), (0, .60, 0), .012, 10); H.rod("Iron", (-.13, .59, 0), (.13, .59, 0), .009, 8); [H.lump("Iron", (s * .13, .59, 0), .034, .034, 0, 0, 1, 1, 0) for s in (-1, 1)]; H.box("CastIron", -.10, .10, .195, .225, -.08, .08); H.box("Rubber", -.13, .13, .125, .145, -.05, .05); H.box("Tin", -.09, .09, .145, .195, -.07, .07)
    if api:
        H.lathe("Tin", (0, 0, 0), [(0, 0), (0, .045), (.03, .045), (.035, .02), (.035, 0)], 18); H.lathe("Ember", (0, .035, 0), [(0, .012), (.018, .020), (.045, .008), (.060, 0)], 10)


def spanner(H, x, y, l, z=.006):
    """A flat spanner upright on a wall."""
    r = l * .115; H.solid("Steel", Point(0, 0).buffer(r, 8).difference(rect(-r * .45, 0, r * .45, r * 1.4)).union(rect(-r * .38, -l + r * 2, r * .38, -r * .6)).union(Point(0, -l + r * 2).buffer(r * .9, 8).difference(Point(0, -l + r * 2).buffer(r * .45, 8))), (x, y, z), R, UP, .005, back=True)


@part
def papan_alat(H, w=1.0, h=.70, board="Oak", seed=2):
    """Tools on nails, its back at z = 0."""
    if board:
        H.box(board, -w / 2, w / 2, 0, h, 0, .014)
    n = max(3, int(w / .085)); q = .016
    for i in range(n):
        spanner(H, -w / 2 + .05 + i * (w - .1) / (n - 1), h - .07, .24 - .11 * i / n, q)
    for i in range(int(w / .16)):
        x = -w / 2 + .09 + i * .16; k = (i + seed) % 4; y = h * .52
        if k == 0:
            H.rod("Red", (x, y - .12, q + .012), (x, y, q + .012), .014, 8); H.rod("Steel", (x, y - .26, q + .012), (x, y - .12, q + .012), .005, 6)
        elif k == 1:
            [H.beam("Blue", (x + s * .035, y - .24, q + .010), (x + s * .008, y - .08, q + .010), .016, .012, F) for s in (-1, 1)]; H.solid("Iron", Polygon([(-.022, -.08), (.022, -.08), (.010, 0), (-.010, 0)]), (x, y, q), R, UP, .012, back=True)
        elif k == 2:
            H.beam("Wood", (x, y - .26, q + .014), (x, y - .03, q + .014), .024, .018, F); H.box("Iron", x - .055, x + .055, y - .04, y, q, q + .030)
        else:
            H.rod("Iron", (x - .02, y - .24, q + .01), (x - .02, y, q + .01), .009, 7); H.rod("Iron", (x - .06, y, q + .01), (x + .04, y, q + .01), .009, 7)


@part
def rak_ban(H, w=1.3, levels=3, h=1.9, n=9):
    """Tyres upright side by side on a steel rack; its back at z = 0."""
    d = .46
    for s in (-1, 1):
        for z in (.02, d):
            H.box("Red", s * w / 2 - .018, s * w / 2 + .018, 0, h, z - .015, z + .015)
    for i in range(levels):
        y = .10 + i * (h - .1) / levels
        for z in (.12, d - .10):
            H.rod("Iron", (-w / 2, y, z), (w / 2, y, z), .014, 7)
        with H.at(0, y - .02, d / 2, 90, solid=False, s=.88):
            H.ban_polos(int(n), w / .88 - .12)
    H.block(-w / 2, w / 2, 0, d, h)


@part
def ban_polos(H, n, l, r=.29, w=.085, lie=False):
    """Plain tyres in a row along z (or a pile, lying), without tread blocks: for racks."""
    q = [(-w * .42, r * .64), (-w * .5, r * .78), (-w * .44, r * .94), (-w * .2, r), (w * .2, r), (w * .44, r * .94), (w * .5, r * .78), (w * .42, r * .64), (w * .30, r * .66), (0, r * .90), (-w * .30, r * .66), (-w * .42, r * .64)]
    for i in range(n):
        H.turned("Tyre", (H.r.uniform(-.02, .02), i * w + w / 2, H.r.uniform(-.02, .02)) if lie else (0, r, (i - (n - 1) / 2) * l / max(1, n)), UP if lie else F, q, 26)
    if lie:
        H.block(-r, r, -r, r, n * w)


@part
def tumpuk_ban(H, n=4, r=.30):
    H.ban_polos(n, 0, r, .115, True)


@part
def bak_air(H, w=1.0, d=.55, h=.46, mat="Semen"):
    """A trough of water."""
    t = .06; H.solid(mat, rect(-w / 2, -d / 2, w / 2, d / 2).difference(rect(-w / 2 + t, -d / 2 + t, w / 2 - t, d / 2 - t)), (0, 0, 0), R, B, h, tex=1.2); H.box("WaterBlue", -w / 2 + t, w / 2 - t, .05, h - .09, -d / 2 + t, d / 2 - t); H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def lift_motor(H, h=.52, l=1.95, w=.62):
    """The red scissor lift for a motorbike, along x."""
    for y in (.0, h - .06):
        for z in (-1, 1):
            H.box("Red", -l / 2 + .12, l / 2 - .12, y, y + .05, z * w * .42 - .025, z * w * .42 + .025)
        for x in (-l / 2 + .14, l / 2 - .14):
            H.box("Red", x - .025, x + .025, y, y + .05, -w * .42, w * .42)
    for z in (-1, 1):
        for s in (-1, 1):
            H.beam("Red", (-s * l * .30, .045, z * w * .34 + s * .015), (s * l * .30, h - .05, z * w * .34 + s * .015), .05, .022, F)
    H.rod("Steel", (0, h / 2, -w * .4), (0, h / 2, w * .4), .018, 10); H.rod("Steel", (-l * .12, .06, 0), (l * .16, h - .12, 0), .026, 12); H.rod("Red", (-l * .12, .06, 0), (l * .02, h * .45, 0), .038, 12)
    H.soft("Red", (0, h + .012, 0), (l, .045, w * .62), .008, .7); [H.box("Tin", x, x + .012, h + .034, h + .040, -w * .28, w * .28) for x in np.arange(-l / 2 + .10, l / 2 - .08, .11)]
    for z in (-1, 1):
        H.box("Red", -l / 2 + .02, -l / 2 + .30, h + .034, h + .16, z * .055 - .008, z * .055 + .008)
    H.block(-l / 2, l / 2, -w / 2, w / 2, h)


@part
def paddock(H):
    """The red service stand with a pole."""
    H.box("Red", -.26, .26, 0, .04, -.20, -.16); H.box("Red", -.26, .26, 0, .04, .16, .20); H.box("Red", -.03, .03, 0, .05, -.18, .18); H.box("Red", -.035, .035, .04, .78, -.035, .035); H.beam("Red", (-.22, .04, 0), (0, .42, 0), .035, .035, F); H.beam("Red", (.22, .04, 0), (0, .42, 0), .035, .035, F); H.box("Iron", -.20, .20, .56, .60, -.025, .025); H.rod("Steel", (0, .78, 0), (0, .92, 0), .014, 8); H.rod("Steel", (-.12, .92, 0), (.12, .92, 0), .012, 8); H.block(-.26, .26, -.2, .2, .6)


# --- the barber --------------------------------------------------------------------------------------------------------------------------------------
@part
def tiang_cukur(H, h=.72):
    """The turning pole, on a wall behind it at z = 0."""
    if "Cukur" not in H.B.mats:
        im = Image.new("RGB", (240, 480), (240, 238, 232)); d = ImageDraw.Draw(im)
        for k in range(-3, 6):
            for c, o in (((196, 44, 44), 0), ((52, 92, 168), 120)):
                y = k * 240 + o; d.polygon([(0, y), (240, y - 240), (240, y - 180), (0, y + 60)], fill=c)
        H.M("Cukur", image=im, rough=.35, coat=.5)
    r = .085; z = .15; b = h * .18; t = np.linspace(0, 2 * np.pi, 25); g = np.array([[(r * np.cos(a), y, z - r * np.sin(a)) for y in (b, h - b)] for a in t]); p, q, n, _ = skin(g, False); uv = np.array([(a / 2 / np.pi, v) for a in t for v in (0, 1)], float); n_ = p - [0, 0, z]; n_[:, 1] = 0; bad = ((n * n_).sum(1) < 0).mean() > .5; H.put("Cukur", turn_in(p, q[:, ::-1] if bad else q, -n if bad else n, uv), node="Tiang cukur" if H.into == "Building" and len(H.T) == 1 else "Building")
    for y, s in ((b, -1), (h - b, 1)):
        H.turned("Chrome", (0, y, z), (0, s, 0), [(0, r + .012), (.02, r + .016), (.05, r + .004), (.075, r * .7), (.10, r * .5), (.105, 0)], 24)
    for y in (b * .8, h - b * .8):
        H.box("Iron", -.02, .02, y - .012, y + .012, 0, z)


@part
def kursi_cukur(H, mat="Red", face=0.):
    """The barber's hydraulic chair, looking to +z."""
    H.lathe("Chrome", (0, 0, 0), [(0, 0), (0, .29), (.02, .29), (.045, .10), (.06, .055), (.30, .052)], 32); H.lathe("Dark", (0, .28, 0), [(0, .075), (.07, .075), (.08, 0)], 20); H.soft(mat, (0, .43, .02), (.50, .14, .50), .045, .4); H.soft("Dark", (0, .35, .0), (.44, .04, .44), .01, .4)
    with H.at(0, .48, -.21, pitch=-12):
        H.soft(mat, (0, .30, 0), (.48, .56, .12), .045, .4); H.soft(mat, (0, .70, .01), (.28, .16, .09), .035, .4); [H.rod("Chrome", (x, .55, 0), (x, .66, 0), .010, 7) for x in (-.07, .07)]
    for s in (-1, 1):
        H.bent("Chrome", bend([(s * .28, .38, -.16), (s * .28, .62, -.16), (s * .28, .62, .20), (s * .28, .38, .20)], .05), .017, 8, step=.05); H.soft(mat, (s * .28, .65, .02), (.075, .045, .34), .018, .3)
    H.beam("Chrome", (0, .36, .26), (0, .16, .46), .05, .02, R); H.box("Chrome", -.19, .19, .13, .15, .40, .54); [H.box("Dark", x, x + .02, .15, .156, .41, .53) for x in np.arange(-.17, .17, .05)]; H.rod("Chrome", (.06, .28, -.05), (.30, .22, -.24), .009, 7); H.block(-.32, .32, -.32, .34, .5); H.info["seats"].append([0., .50, .02, face])


@part
def meja_cukur(H, w=1.1, mat="Oak", h=.82):
    """The barber's shelf: clippers, bottles, brush and combs. Its back at z = 0."""
    H.box(mat, -w / 2, w / 2, h - .035, h, 0, .34); [H.box(mat, x - .02, x + .02, 0 if h > .5 else 0, h - .035, .02, .32) for x in (-w / 2 + .03, w / 2 - .03)]; H.block(-w / 2, w / 2, 0, .34, h)
    k = [lambda: H.clipper(), lambda: H.bedak(), lambda: H.semprotan(), lambda: H.rak_sisir(), lambda: H.botol("Green"), lambda: H.kuas_leher(), lambda: H.botol("Blue", h=.17), lambda: H.pomade(), lambda: H.botol("Orange", h=.12)]
    for i in range(int(w / .12)):
        with H.at(-w / 2 + .08 + i * .12, h, .16 + (i % 2) * .06, solid=False):
            k[i % len(k)]()


@part
def lampu_gantung(H, drop=.7, mat="Black"):
    """A pendant lamp hanging from the origin."""
    H.rod("Black", (0, 0, 0), (0, -drop, 0), .004, 5); H.lathe(mat, (0, -drop - .16, 0), [(0, .15), (.03, .14), (.09, .08), (.13, .035), (.17, .03), (.175, 0)], 24); H.lathe("Lamp", (0, -drop - .19, 0), [(0, 0), (.02, .035), (.05, .045), (.09, .02)], 14)


@part
def sofa(H, w=1.3, mat="Dark"):
    """A bench with a back, looking to +z."""
    H.soft(mat, (0, .40, .04), (w, .14, .56), .045, .5)
    with H.at(0, .44, -.24, pitch=-10):
        H.soft(mat, (0, .24, 0), (w, .44, .12), .045, .5)
    for s in (-1, 1):
        [H.beam("Wood", (s * (w / 2 - .06), .34, z), (s * (w / 2 - .02), 0, z * 1.2), .04, .04) for z in (-.20, .24)]; H.box("Wood", s * (w / 2 + .02) - .025, s * (w / 2 + .02) + .025, .56, .60, -.24, .28); H.box("Wood", s * (w / 2 + .02) - .02, s * (w / 2 + .02) + .02, .32, .56, .20, .25)
    H.block(-w / 2, w / 2, -.3, .3, .46); [H.info["seats"].append([x, .47, .06, 0.]) for x in ((-w / 4, w / 4) if w > .9 else (0.,))]


@part
def kotak_listrik(H, w=.20, h=.30):
    H.box("LightGrey", -w / 2, w / 2, 0, h, 0, .10); H.box("Dark", -w * .3, w * .3, h * .55, h * .82, .10, .104); H.rod("Black", (0, h, .05), (0, h + .45, .05), .010, 7); H.box("Red", -w * .1, w * .1, h * .2, h * .32, .10, .115)


@part
def lampu_neon(H, l=1.2):
    """A strip light under a ceiling at the origin."""
    H.box("White", -l / 2, l / 2, -.05, 0, -.03, .03); H.rod("Lamp", (-l / 2 + .03, -.065, 0), (l / 2 - .03, -.065, 0), .014, 8)


@part
def pelana_kain(H, w, d, ye, yr, mat="Canvas", ox=.20, oz=.14, wood="Panel", hem=.12):
    """A canvas roof over wooden rafters."""
    H.atap_terpal(w, d, ye + .06, yr + .05, mat, ox, oz, hem, .02, bays=3); s = (yr - ye) / (d / 2)
    for x in (-w / 2, 0, w / 2):
        [H.beam(wood, (x, ye - oz * s, e * (d / 2 + oz)), (x, yr, 0), .035, .035, R) for e in (-1, 1)]
    for z, y in ((-d / 2, ye), (d / 2, ye), (0, yr)):
        H.box(wood, -w / 2 - ox + .03, w / 2 + ox - .03, y - .035, y, z - .018, z + .018)
