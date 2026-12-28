"""Restaurants and cafes of the city: a brick bistro, glass and timber, a diner with a lane for cars, a roastery, a greenhouse and a shophouse cafe.
python3 resto.py out-folder [name...]"""
import sys
from mini import *

ALL = {}
shop = lambda name, kind="building": (lambda fn: ALL.setdefault(name, (fn, kind)))
LOOK["Beton"] = lambda M, n: M(n, image=stained((198, 196, 190), 31, amount=.28), rough=.9)
LOOK["Beton2"] = lambda M, n: M(n, image=stained((160, 160, 158), 32, amount=.3), rough=.9)
LOOK["BataR"] = lambda M, n: M(n, image=bricks((168, 96, 70), (178, 164, 150), 1024, 12, 36, 7), rough=.92)
LOOK["Jati"] = lambda M, n: M(n, image=wood((170, 118, 72), seed=18), rough=.6)
LOOK["Kulit"] = lambda M, n: M(n, lin((176, 98, 58)), .55, coat=.1)
LOOK["Kerikil"] = lambda M, n: M(n, image=image((196, 188, 172), noise(256, (2, .12), (5, .06), (40, .03), seed=6)), rough=.95)
LOOK["Rumput"] = lambda M, n: M(n, image=image((112, 144, 74), noise(256, (2, .16), (16, .10), (60, .08), seed=8)), rough=.95)
LOOK["Surya"] = lambda M, n: M(n, lin((30, 50, 92)), .15, .3, coat=.6)
LOOK["HijauTua"] = lambda M, n: M(n, lin((52, 92, 88)), .55, double=True)
LOOK["RotanA"] = lambda M, n: M(n, lin((196, 148, 92)), .7)
LOOK["Batu"] = lambda M, n: M(n, image=stained((150, 148, 142), 35, amount=.5), rough=.92)


@part
def balok(H, mat, p, q, w, d, a=None, tex=.6):
    """A plain straight stick with sharp edges, much lighter than `beam`. a: the way its width w points."""
    p, q = np.array(p, float), np.array(q, float); k = q - p; l = np.linalg.norm(k); k = k / l; a = np.array(R if a is None else a, float)
    if abs(a @ k) > .95:
        a = np.array(UP if abs(k[1]) < .9 else F, float)
    n = np.cross(a, k); n /= np.linalg.norm(n); a = np.cross(k, n); c = [a * x * w / 2 + n * y * d / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        u, v = c[i], c[(i + 1) % 4]; H.quad(mat, p + v, p + u, q + u, q + v, tex)
    H.quad(mat, p + c[0], p + c[1], p + c[2], p + c[3], tex); H.quad(mat, q + c[3], q + c[2], q + c[1], q + c[0], tex)


# --- furniture ----------------------------------------------------------------------------------------------------------------------------------------
@part
def kursi_kayu(H, mat="Jati", face=0., pad=None, arms=False):
    """A dining chair, looking to +z."""
    b = lambda *q, m=mat: H.box(m, *q, 1, .5); h = .45
    for s in (-1, 1):
        b(s * .19 - .018, s * .19 + .018, 0, h, .165, .20); H.balok(mat, (s * .19, 0, -.19), (s * .19, h, -.18), .036, .036); H.balok(mat, (s * .19, h, -.18), (s * .19, .90, -.235), .034, .034)
        if arms:
            b(s * .21 - .02, s * .21 + .02, .64, .665, -.20, .20); b(s * .21 - .015, s * .21 + .015, h, .64, .16, .19)
    H.P(-.215, .215, h - .02, h + .012, -.20, .215, mat=mat, bevel=.006); H.balok(mat, (-.19, .87, -.232), (.19, .87, -.232), .02, .07); [H.balok(mat, (x, h + .02, -.183), (x, .85, -.230), .035, .012) for x in (-.09, 0, .09)]
    if pad:
        H.P(-.19, .19, h + .012, h + .045, -.17, .19, mat=pad, bevel=.012)
    H.block(-.2, .2, -.2, .2, h); H.info["seats"].append([0., h + .02, .02, face])


@part
def meja_makan(H, l=1.2, w=.70, n=4, mat="Jati", pad=None, top=True, arms=False):
    """A table with chairs on both sides (n: 2, 4 or 6), and a few things on it."""
    H.P(-l / 2, l / 2, .715, .75, -w / 2, w / 2, mat=mat, bevel=.008); H.box(mat, -l / 2 + .06, l / 2 - .06, .64, .715, -w / 2 + .06, w / 2 - .06); [H.box(mat, x - .028, x + .028, 0, .66, z - .028, z + .028) for x in (-l / 2 + .08, l / 2 - .08) for z in (-w / 2 + .08, w / 2 - .08)]; H.block(-l / 2, l / 2, -w / 2, w / 2, .75)
    for x in np.linspace(-l / 2 + l / n, l / 2 - l / n, max(1, n // 2)):
        for s in (1, -1):
            with H.at(x, 0, s * (w / 2 + .20), 180 if s > 0 else 0):
                H.kursi_kayu(mat, 0., pad, arms)
    if top:
        with H.at(-.10, .75, 0, 15, solid=False):
            H.tisu()
        with H.at(.12, .75, .02, solid=False):
            H.saus_meja(("Soy", "Chilisauce"))


@part
def bilik(H, w=1.15, mat="Kulit"):
    """Two padded benches with a table between them, its end at z = 0 against the wall."""
    for s in (-1, 1):
        with H.at(s * .82, 0, w / 2, -s * 90):
            H.box("Dark", -w / 2, w / 2, 0, .12, -.22, .24); H.P(-w / 2, w / 2, .12, .46, -.24, .26, mat=mat, bevel=.03); H.P(-w / 2, w / 2, .40, 1.05, -.34, -.16, mat=mat, bevel=.03); [H.box("Dark", x - .003, x + .003, .5, 1.0, -.162, -.157) for x in np.linspace(-w / 2, w / 2, 7)[1:-1]]; H.block(-w / 2, w / 2, -.34, .26, .46); [H.info["seats"].append([x, .47, .04, 0.]) for x in (-w * .24, w * .24)]
    H.P(-.36, .36, .715, .755, .02, w, mat="Jati", bevel=.008); H.lathe("Dark", (0, 0, w * .55), [(0, 0), (0, .20), (.02, .20), (.04, .035), (.715, .035)], 14); H.block(-.36, .36, 0, w, .75)


@part
def bar_kopi(H, l=2.6, body="Jati", top="Dark", bands=False):
    """An espresso bar; guests stand at +z."""
    H.box(body, -l / 2, l / 2, 0, 1.0, -.30, .26, 1.2); H.box(top, -l / 2 - .04, l / 2 + .04, 1.0, 1.05, -.36, .34); H.block(-l / 2, l / 2, -.36, .34, 1.05); [H.box("Teak", x - .006, x + .006, .06, .98, .26, .266) for x in np.arange(-l / 2 + .12, l / 2, .16)]
    with H.at(-l * .22, 1.05, -.06, 180, solid=False):
        H.mesin_kopi(.62)
    with H.at(l * .10, 1.05, -.06, 180, solid=False):
        H.kasir()
    with H.at(-l * .42, 1.05, .12, solid=False):
        H.gelas_kopi(5, .038)
    def roti(H, w, d):
        for i in range(4):
            H.lump("Bread", ((i - 1.5) * w * .24, .02, (i % 2 - .5) * d * .3), .11, .045, i * .7, 0, .6, i, .1)
    with H.at(l * .34, 1.05, 0, solid=False):
        H.etalase(.62, .40, .38, 2, (roti, roti), "Black")


@part
def rak_dapur(H, l=2.6, menu_=True):
    """The wall behind the bar: a worktop, shelves with jars and the menu on a blackboard."""
    H.box("Ash", -l / 2, l / 2, 0, .88, 0, .50); H.box("Steel", -l / 2, l / 2, .88, .91, 0, .54); H.block(-l / 2, l / 2, 0, .54, .9)
    for y in (1.40, 1.75):
        H.box("Jati", -l / 2, l / 2 if y > 1.5 else l / 2, y, y + .03, 0, .24)
        for i, x in enumerate(np.arange(-l / 2 + .14, l / 2 - .08, .21)):
            if (i * 7 + int(y * 10)) % 5 < 4:
                H.lathe(("White", "Clay", "Brown", "Ash")[(i + int(y * 9)) % 4], (x, y + .03, .12), [(0, .055), (.14, .055), (.17, .035), (.175, 0)], 12)
    if menu_:
        H.papan_menu(1.4, .62, 2.36)


@part
def papan_menu(H, w=1.4, h=.62, y=2.2):
    H.box("Panel", -w / 2 - .03, w / 2 + .03, y - h / 2 - .03, y + h / 2 + .03, 0, .03)
    def draw():
        im = Image.new("RGB", (840, 372), (44, 46, 46)); q = ImageDraw.Draw(im); q.text((420, 44), "MENU HARI INI", (250, 226, 160), pt(44), "mm")
        for i, (a, b) in enumerate((("Kopi susu", "18"), ("Americano", "15"), ("Cappuccino", "22"), ("Teh lemon", "12"), ("Nasi goreng", "28"), ("Roti bakar", "20"), ("Mi goreng", "25"), ("Pisang keju", "17"))):
            x, yy = 40 + i // 4 * 410, 116 + i % 4 * 64; q.text((x, yy), a, (240, 238, 230), pt(36, MEDIUM), "lm"); q.text((x + 350, yy), b, (250, 226, 160), pt(36), "rm")
        return im
    H.pic("menu papan tulis", draw, (-w / 2, y - h / 2, .033), R, w, h)


@part
def pagar(H, pts, y, h=.95, kind="besi", mat="Hitam3", step=.13):
    """A railing along (x, z) points: iron bars, glass, or wood."""
    for p, q in zip(pts, pts[1:]):
        p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); a = np.array([q[0] - p[0], 0, q[1] - p[1]]) / l; v = lambda s, u: np.array([p[0], y + u, p[1]]) + a * s; n = np.cross(a, HIGH)
        H.balok(mat, v(0, h), v(l, h), .05, .04); k = max(1, round(l / 1.3))
        for i in range(k + 1):
            H.balok(mat, v(l * i / k, 0), v(l * i / k, h), .04, .04, a)
        if kind == "kaca":
            H.sheet("Clear", rect(.03, .08, l - .03, h - .06), v(0, 0), a, UP); H.sheet("Clear", rect(.03, .08, l - .03, h - .06), v(l, 0), -a, UP)
        else:
            H.balok(mat, v(0, .10), v(l, .10), .03, .03); m = max(2, round(l / step)); [H.balok(mat, v(l * i / m, .10), v(l * i / m, h), *((.014, .014) if kind == "besi" else (.035, .022)), a) for i in range(1, m)]
        w = v(0, 0), v(l, 0); H.block(min(w[0][0], w[1][0]) - .03, max(w[0][0], w[1][0]) + .03, min(w[0][2], w[1][2]) - .03, max(w[0][2], w[1][2]) + .03, y + h, y)


@part
def lampu_leher(H):
    """A lamp on a bent arm on a wall; the wall is z = 0."""
    H.turned("Hitam3", (0, 0, 0), F, [(0, .05), (.02, .05), (.021, 0)], 12); H.bent("Hitam3", bend([(0, 0, 0), (0, .02, .16), (0, .24, .26), (0, .22, .46), (0, .06, .50)], .08), .012, 7, step=.06); H.lathe("Hitam3", (0, -.10, .50), [(0, .15), (.02, .145), (.12, .05), (.17, .03), (.172, 0)], 18); H.lathe("Lamp", (0, -.10, .50), [(0, 0), (.0, .10), (.03, .06)], 12)


@part
def cerobong_kotak(H, h=1.0):
    """A bent duct on a roof."""
    H.box("Slab", -.26, .26, 0, .08, -.26, .26); H.turned("Ash", (0, .08, 0), UP, [(0, .17), (h * .55, .17)], 18); a = np.linspace(0, np.pi / 2, 7); H.bent("Ash", np.stack([.30 * (1 - np.cos(a)), .08 + h * .55 + .30 * np.sin(a), a * 0], 1), .17, 16, step=.09); H.turned("Dark", (.30, .08 + h * .55 + .30, 0), R, [(0, .185), (.10, .185), (.101, .15), (.02, .15), (.02, 0)], 18)


@part
def mesin_atap(H, w=1.1, d=.8, h=.62):
    """A large cooling unit with a fan on top."""
    H.box("Slab", -w / 2, w / 2, 0, .08, -d / 2 + .06, d / 2 - .06); H.soft("LightGrey", (0, .08 + h / 2, 0), (w, h, d), .015, .6); [H.box("Grey", -w / 2 + .08, w / 2 - .08, y, y + .012, d / 2, d / 2 + .006) for y in np.arange(.18, h, .055)]; H.turned("Dark", (0, .08 + h, 0), UP, [(0, .28), (.03, .28), (.031, .25), (.01, .25), (.01, 0)], 26); [H.box("Grey", -.26, .26, .08 + h + .024, .08 + h + .032, z - .008, z + .008) for z in (-.16, -.08, 0, .08, .16)]


@part
def mesin_sangrai(H):
    """A drum coffee roaster with its cooling tray."""
    H.box("Hitam3", -.30, .30, .0, .46, -.26, .26); H.turned("Ash", (-.34, .78, 0), R, [(0, 0), (0, .27), (.02, .29), (.66, .29), (.68, .27), (.68, 0)], 28); H.turned("Brass", (-.36, .78, 0), L, [(0, .12), (.02, .12), (.03, 0)], 18); H.lathe("Ash", (.10, 1.05, 0), [(0, .07), (.12, .08), (.36, .22), (.40, .22), (.40, .20), (.14, .06)], 22); H.lathe("Coal", (.10, 1.36, 0), [(0, 0), (0, .17), (.001, .17)], 16)
    H.lathe("Steel", (0, .42, .50), [(0, 0), (0, .30), (.12, .31), (.12, .295), (.03, .285), (.03, 0)], 28); H.lathe("Coal", (0, .47, .50), [(0, .28), (.02, .26), (.035, 0)], 22); H.balok("Steel", (-.25, .53, .50), (.25, .53, .50), .02, .03); [H.rod("Hitam3", (x, 0, z), (x, .44, z), .018, 7) for x in (-.18, .18) for z in (.40, .66)]
    H.bent("Ash", [(-.12, 1.02, -.16), (-.12, 1.7, -.22), (-.12, 2.5, -.22)], .07, 12, step=.3); H.block(-.4, .4, -.28, .82, 1.3)


@part
def tanaman_rimbun(H, n=5, r=.55, h=.9, seed=1):
    """Tropical leaves growing out of the ground round the origin."""
    g = np.random.default_rng(seed)
    for i in range(n):
        a = i * 2.4 + seed; u = r * np.sqrt(i / n); x, z = u * np.cos(a), u * np.sin(a); k = g.uniform(.75, 1.1) * h
        for j in range(9):
            t = j * 2.4 + i; H.blade("Leaf2" if (i + j) % 3 == 0 else "Leaf", (x, .0, z), t, k * g.uniform(.7, 1.05), k * .15, .45 + .45 * (j % 3) / 2, .35, 7, .15)


@part
def palem(H, h=2.6, seed=1, pot=None):
    """A palm with a stem and drooping feathered leaves."""
    g = np.random.default_rng(seed); p = np.array([[0, 0, 0], [.04, h * .3, .02], [.10, h * .65, .03], [.12, h, .02]]) * [1, 1, 1]; H.bent("Bark", p, .055, 8, step=.25); top = p[-1]
    for i in range(11):
        a = i * 2.4 + seed; e = .62 - .75 * (i % 4) / 3; l = h * g.uniform(.42, .52); d = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); s = np.array([np.cos(a), 0, -np.sin(a)]); u = np.linspace(0, 1, 9); m = top + np.outer(u * l, d) - np.outer(u ** 2 * l * .62, HIGH); H.bent("Leaf", m, .010, 4, step=.3)
        for w in (1, -1):
            for j in range(1, 9):
                q = m[j]; f = m[j] - m[j - 1]; f = f / np.linalg.norm(f); t = l * .34 * (1 - (u[j] - .4) ** 2 * 1.4); tip = q + (s * w * .86 + f * .55) * t - HIGH * t * .42; k = f * .035; H.quad("Leaf2" if j % 3 == 0 else "Leaf", q - k, q + k, tip + k * .15, tip - k * .15, both=True)


@part
def tangga(H, n, rise, run, w, mat="Slab", side=None):
    """Steps climbing towards -z from the origin; w wide."""
    for i in range(n):
        H.box(mat, -w / 2, w / 2, 0 if side is None else (i + 1) * rise - .05, (i + 1) * rise, -(i + 1) * run, -i * run + (.02 if side else 0))
        H.floor(-w / 2, w / 2, -(i + 1) * run, -i * run, (i + 1) * rise)


@part
def tangga_besi(H, n=16, rise=.19, run=.25, w=.9):
    """An iron stair climbing towards +x from the origin, with rails."""
    for i in range(n):
        H.box("Hitam3", i * run, (i + 1) * run + .03, (i + 1) * rise - .035, (i + 1) * rise, 0, w)
    for z in (0, w):
        H.balok("Hitam3", (0, 0, z), (n * run, n * rise, z), .22, .04); H.balok("Hitam3", (0, .95, z), (n * run, n * rise + .95, z), .045, .04); [H.balok("Hitam3", (i * run, i * rise, z), (i * run, i * rise + .95, z), .02, .02, R) for i in range(0, n + 1, 2)]


@part
def panel_surya(H, n=3):
    for i in range(n):
        with H.at(i * 1.06, .12, 0, pitch=22, solid=False):
            H.box("Steel", -.5, .5, 0, .03, -.8, .8); H.box("Surya", -.48, .48, .03, .036, -.78, .78); [H.box("LightGrey", -.48, .48, .036, .038, z - .004, z + .004) for z in np.linspace(-.78, .78, 7)[1:-1]]; [H.box("LightGrey", x - .004, x + .004, .036, .038, -.78, .78) for x in (-.16, .16)]


def kaca_petak(H, o, a, x0, y0, x1, y1, nx=4, ny=4, frame="Hitam3"):
    """A factory window of many small panes."""
    H.jendela(o, a, x0, y0, x1, y1, nx, frame, .06); [H.bar(frame, o, a, x0, x1, y - .015, y + .015, -.06, -.02) for y in np.linspace(y0, y1, ny + 1)[1:-1]]


def bilah(H, o, a, x0, x1, y0, y1, mat="Jati", pitch=.15, w=.07, d=.06, back=None):
    """Upright battens on a wall."""
    n = max(1, round((x1 - x0) / pitch)); g = (x1 - x0) / n
    if back:
        H.bar(back, o, a, x0, x1, y0, y1, 0, .012)
    [H.bar(mat, o, a, x0 + g * (i + .5) - w / 2, x0 + g * (i + .5) + w / 2, y0, y1, 0, d) for i in range(n)]


def papan(H, o, a, x0, x1, y0, y1, mat="Jati", pitch=.13, d=.04):
    """Boards laid along a wall."""
    H.bar(mat, o, a, x0, x1, y0, y1, 0, d, grid=.5); [H.bar("Teak", o, a, x0, x1, y, y + .012, d - .01, d + .003) for y in np.arange(y0 + pitch, y1 - .03, pitch)]


def rangka_pergola(H, x0, x1, z0, z1, y0, y1, f, roof="Glass", mat="Hitam3", posts=3, side="x"):
    """A flat roof on posts at x0, falling from y1 at x1 (the wall) to y0."""
    zs = np.linspace(z0 + .06, z1 - .06, posts)
    for z in zs:
        H.box(mat, x0, x0 + .11, f, y0, z - .055, z + .055); H.block(x0, x0 + .11, z - .06, z + .06, y0)
    H.box(mat, x0 - .02, x0 + .13, y0, y0 + .14, z0, z1); H.box(mat, x1 - .08, x1, y1, y1 + .14, z0, z1); H_ = np.array([x0, y0 + .14, 0]), np.array([x1, y1 + .14, 0])
    for z in np.linspace(z0 + .05, z1 - .05, 2 * posts):
        H.balok(mat, (x0, y0 + .10, z), (x1, y1 + .10, z), .10, .06)
    p, q = [x0 - .08, y0 + .165, 0], [x1, y1 + .165, 0]; v = lambda c, z: np.array([c[0], c[1], z]); H.quad(roof, v(p, z1 + .05), v(q, z1 + .05), v(q, z0 - .05), v(p, z0 - .05), both=roof != "Glass")


def isi_resto(H, x0, x1, z0, z1, f, h, floor="Dek", tables=(), booths=(), lamps=(), bar=None, body="Jati"):
    """The inside of a restaurant: floor, a bar before the back wall, tables, booths along the right wall and lamps."""
    H.solid(floor, rect(x0, -z1, x1, -z0), (0, f, 0), R, B, .006, tex=1.6, grid=.8)
    if bar is not None:
        with H.at(bar[0], f, z0 + 1.55):
            H.bar_kopi(bar[1], body)
        with H.at(bar[0], f, z0 + .02):
            H.rak_dapur(bar[1])
    for x, z, n, yaw in tables:
        with H.at(x, f, z, yaw):
            H.meja_makan(.70 if n == 2 else 1.2, .70, n, "Jati", None, True)
    for z in booths:
        with H.at(x1 - .02, f, z, -90):
            H.bilik(1.15)
    for x, z in lamps:
        with H.at(x, h - .02, z, solid=False):
            H.lampu_gantung(.75)


def pot_besar(H, x, z, f, h=1.35, s=1, pot="Grey"):
    with H.at(x, f, z):
        H.pot_tanaman(h, pot, s)


def pintu_ganda(H, x0, x1, z, f, h=2.3, frame="Hitam3", top=None):
    """Two glass doors that open, with glass above up to `top`."""
    H.leaves(x0 + .06, x1 - .06, f, h, z, frame, "Steel"); [H.box(frame, *q, z - .05, z + .05) for q in ((x0, x0 + .058, f, f + (top or h) + .06), (x1 - .058, x1, f, f + (top or h) + .06), (x0, x1, f + h + .003, f + h + .063))]
    if top:
        H.sheet("Glass", rect(x0 + .06, h + .06, x1 - .06, top), (0, f, z), R, UP); H.box(frame, x0, x1, f + top, f + top + .06, z - .05, z + .05)


# --- a brick bistro -------------------------------------------------------------------------------------------------------------------------------------
@shop("restoran-bistro-industrial")
def bistro(H):
    W, D, f, h = 8.6, 7.0, .15, 3.75; X, Z = W / 2, D / 2; tx = -X - 3.0; H.lantai(tx - .25, X + .9, -Z - .7, Z + 1.9, f, "Paving"); H.parkir(-X, X + .9, Z + 1.9, Z + 5.6, (-X + .2, X + .7, 3))
    wh = 2.75; L_ = ((1.1, .02, 3.5, wh), (4.1, .02, 6.5, wh)); fr = ((.55, .45, 2.35, wh), (3.05, 0, 4.95, wh), (5.6, .45, 8.15, wh)); kotak(H, W, D, f, h, "BataR", fr, L_, ((1.2, .9, 3.4, wh),), top=.55, frontmat="BataR", cap="Hitam3")
    o, l = (-X, f, Z), (-X, f, -Z + .14)
    for q in L_:
        kaca_petak(H, l, F, *q, 4, 5)
    kaca_petak(H, o, R, *fr[0], 4, 4); kaca_petak(H, o, R, *fr[2], 5, 4); kaca_petak(H, (X, f, Z - .14), B, 1.2, .9, 3.4, wh, 4, 3); pintu_ganda(H, fr[1][0] - X, fr[1][2] - X, Z - .07, f, 2.2, top=wh - .06)
    for x in (-X + .02, -1.62, 1.02, X - .02):                                     # the steel frame on the brick
        H.box("Hitam3", x - .10, x + .10, f, h + .5, Z, Z + .06)
    for z in (-Z + .1, -Z + 3.95, Z - .06):
        H.box("Hitam3", -X - .06, -X, f, h + .5, z - .10, z + .10); H.box("Hitam3", X, X + .06, f, h + .5, z - .10, z + .10)
    for y in (f + wh + .12, h - .02):
        H.bar("Hitam3", (-X, 0, Z), R, 0, W, y, y + .16, 0, .07); H.bar("Hitam3", (-X, 0, -Z), F, 0, D, y, y + .16, 0, .07); H.bar("Hitam3", (X, 0, Z), B, 0, D, y, y + .16, 0, .07)
    H.ribbed("Gelombang", (-1.52, h + .14 - 1.0, Z + .03), R, UP, X + 1.42, 1.28, ZIG, .14, 1., step=.4)
    with H.at(.0, h + .02, Z + .20, solid=False):
        H.merek("neon bistro", "BISTRO KAWAN", 2.3, .84, (36, 44, 66), (255, 122, 96), "KOPI & MAKAN", "Hitam3", 1.4); [H.box("Neon", *q, .004, .02) for q in ((-1.17, 1.17, .40, .42), (-1.17, 1.17, -.42, -.40), (-1.17, -1.15, -.42, .42), (1.15, 1.17, -.42, .42))]
    # terrace
    dek(H, tx, -X - .02, -Z + .1, Z + .9, f + .08); rangka_pergola(H, tx, -X, -Z + .1, Z + .9, 2.75, 3.25, f + .08, "Clear"); H.pagar([(-X - .1, Z + .84), (tx + 1.5, Z + .84)], f + .08, .85); H.pagar([(tx + .06, Z + .84), (tx + .06, -Z + .15), (-X - .1, -Z + .15)], f + .08, .85)
    for z, k in ((-2.1, .4), (.35, 1.3), (2.8, .8)):
        with H.at(tx + 1.5, f + .08, z):
            H.meja_teras((), .38, 3, ("Krem3",), k, True)
    for z in (-1.0, 1.6):
        with H.at(-X - .04, 2.95, z + .3, -90, solid=False):
            H.lampu_leher()
    for x, z, s in ((tx + .40, Z + .45, 1), (-X - .42, Z + .42, 2), (tx + .4, -Z + .5, 3), (-1.55, Z + .42, 4), (1.35, Z + .42, 5)):
        pot_besar(H, x, z, f + (.08 if x < -X else 0), 1.35 if x < -X else 1.0, s, "Dark" if x > -X else "Grey")
    with H.at(-X + 1.3, f, Z + 1.55):
        H.bak_semak(2.2, .42, .42, "Hitam3", 3)
    H.kanopi((-1.30, 2.98, Z + .06), R, 2.06, .8, .10, "ZincDark", "Hitam3", 2, .0)
    isi_resto(H, -X + .14, X - .14, -Z + .14, Z - .14, f, h, "Dek", ((-2.6, 1.6, 4, 90), (-2.6, -.4, 4, 90), (.1, .7, 2, 0)), (.15, 1.75 + .55), ((-2.6, 1.6), (-2.6, -.4), (.1, .7), (3.1, 1.2)), (-.4, 3.4)); [H.block(X - 1.4, X - .1, z - .6, z + .6, .7) for z in ()]
    for x, z in ((-2.6, -1.2), (-1.0, -1.6)):
        with H.at(x, h + .10, z, solid=False):
            H.mesin_atap()
    with H.at(1.8, h + .10, -1.6, 0, solid=False):
        H.cerobong_kotak(1.0)
    dinding_belakang(H, X, Z, f, h, 1.6, False); H.bent("Ash", bend([(-2.2, 1.6, -Z - .22), (-2.2, h - .4, -Z - .22), (-.2, h - .4, -Z - .22), (-.2, h + .9, -Z - .22)], .2), .16, 14, step=.12)
    return (-1.2, 0, Z + 4)


# --- two storeys of brick with a balcony in the middle -----------------------------------------------------------------------------------------------------
@shop("restoran-nusantara")
def nusantara(H):
    W, D, f, h, h2 = 8.8, 6.8, .15, 3.30, 6.35; X, Z = W / 2, D / 2; H.lantai(-X - 3.3, X + 1.0, -Z - .7, Z + 2.9, f, "Paving"); wh = 2.75; fr = ((.25, .06, 3.0, wh), (3.4, 0, 5.4, wh), (5.8, .06, 8.55, wh)); L_ = ((4.3, .06, 6.4, wh),)
    kotak(H, W, D, f, h, "BataR", fr, L_, (), frontmat="Hitam2", roof=False); o = (-X, f, Z)
    for q in (fr[0], fr[2]):
        H.jendela(o, R, *q, 3, "Hitam3", .06, .2)
    H.jendela((-X, f, -Z + .14), F, *L_[0], 2, "Hitam3", .06, .2); pintu_ganda(H, fr[1][0] - X, fr[1][2] - X, Z - .07, f, 2.2, top=wh - .06); H.solid("Beton2", rect(-X, -Z, X, Z), (0, h, 0), R, B, .16, back=True, tex=2., grid=.7); y = h + .16; H.floor(-X, X, -Z, Z, y)
    s = rect(-X, -Z, X, Z); s = s.buffer(.14, join_style=2).difference(s.buffer(-.1, join_style=2)); H.solid("Hitam2", s, (0, h - .24, 0), R, B, .52, back=True, grid=.8)
    with H.at(.0, h + .02, Z + .165, solid=False):
        H.merek("restoran nusantara", "RESTORAN NUSANTARA - MASAKAN RUMAH", 6.6, .36, (40, 42, 46), (250, 220, 160), frame="Hitam2", glow=1.0)
    # above: brick at both ends, a covered balcony between them
    a, b, bz = -2.35, 2.35, Z - 2.7; g = h2 - y; q = (.55, .75, 1.75, 2.15); H.tembok("BataR", (-X, y, Z), R, a + X, g, (q,), .14, "Inner"); H.jendela((-X, y, Z), R, *q, 2, "Hitam3", .06); H.tembok("BataR", (b, y, Z), R, X - b, g, ((.30, .45, 1.75, 2.45),), .14, "Inner"); H.jendela((b, y, Z), R, .30, .45, 1.75, 2.45, 2, "Hitam3", .06, .25)
    q = (3.9, .75, 5.4, 2.15); H.tembok("BataR", (-X, y, -Z + .14), F, D - .28, g, (q,), .14, "Inner"); H.jendela((-X, y, -Z + .14), F, *q, 2, "Hitam3", .06); H.tembok("BataR", (X, y, Z - .14), B, D - .28, g, (), .14, "Inner"); H.tembok("Tembok2", (X, y, -Z), L, W, g, ((2.0, .0, 2.9, 2.05), (4.6, .9, 6.2, 1.9)), .14, "Inner"); H.jendela((X, y, -Z), L, 4.6, .9, 6.2, 1.9, 2, "Hitam3", .06); H.box("Baja", X - 2.9, X - 2.0, y + .01, y + 2.05, -Z + .04, -Z + .08)
    H.tembok("Inner", (a + .0, y, Z - .14), B, 2.56, g, (), .10); H.tembok("Inner", (b, y, bz), F, 2.56, g, (), .10); H.tembok("Hitam2", (a, y, bz), R, b - a, g, ((.12, 0, 4.58, 2.5),), .10); H.jendela((a, y, bz), R, .12, 0, 4.58, 2.5, 5, "Hitam3", .05, .18)
    H.solid("Slab", rect(-X, -Z, X, Z), (0, h2, 0), R, B, .10, tex=2., grid=.7, back=True); s = rect(-X, -Z, X, Z); H.solid("Hitam2", s.buffer(.10, join_style=2).difference(s.buffer(-.2, join_style=2)), (0, h2, 0), R, B, .50, back=True, grid=.8); H.pagar([(a + .02, Z + .02), (b - .02, Z + .02)], y, .98); dek(H, a, b, bz, Z, y + .02, y); H.kanopi((a, h2 - .06, Z + .06), R, b - a, 1.0, .18, "ZincDark", "Hitam3", 4, .0)
    for x in (-1.45, 0, 1.45):
        with H.at(x, h2 - .02, bz + 1.35, solid=False):
            H.lampu_gantung(.55)
    for x in (-1.35, 1.35):
        with H.at(x, y + .02, bz + 1.35, 0):
            H.meja_makan(1.15, .70, 4)
    # left: a brick wing under a low sheet roof, tables, planters and a parasol
    H.kanopi((-X - .02, 2.75, -2.4), F, 4.9, 2.5, .30, "ZincDark", "Jati", 5, .0)
    for z in (-2.3, 2.4):
        H.box("Jati", -X - 2.45, -X - 2.33, f, 2.42, z - .06, z + .06); H.block(-X - 2.45, -X - 2.33, z - .06, z + .06, 2.4)
    for x, z, n, w in ((-X - 1.3, -1.2, 4, 90), (-X - 1.3, 1.2, 4, 90), (-X - .9, Z + 1.4, 4, 0), (-2.6, Z + 1.35, 4, 0)):
        with H.at(x, f, z, w):
            H.meja_makan(1.2, .70, n)
    with H.at(3.15, f, Z + 1.35):
        H.meja_teras((), .40, 3, ("Krem3",), .5, True)
    for x, z, l, w, s in ((-.0 - 1.7, Z + 2.5, 2.2, 0, 3), (X + .55, Z + 1.0, 2.0, 90, 5), (-X - 2.9, -.2, 2.4, 90, 7)):
        with H.at(x, f, z, w):
            H.bak_semak(l, .46, .42, "Beton2", s)
    for x, z, s in ((-X - 2.8, 2.2, 2), (X + .5, Z - .5, 4), (-X - 2.8, -2.7, 6), (1.35, Z + .45, 7), (-1.4, Z + .45, 8)):
        pot_besar(H, x, z, f, 1.5 if abs(x) > 3 else .95, s, "Grey")
    for x in (-1.22, 1.22):
        with H.at(x, 2.55, Z + .01, solid=False):
            H.lentera_led()
    with H.at(0, f, Z + .55):
        H.keset(1.6, .7)
    isi_resto(H, -X + .14, X - .14, -Z + .14, Z - .14, f, h, "Ubin", ((-3.0, 1.7, 4, 90), (2.9, 1.7, 4, 90), (-3.0, -.6, 4, 90), (2.9, -.6, 4, 90)), (), ((-3.0, 1.7), (2.9, 1.7), (0, .6)), (0, 3.4))
    for x in (.6, 1.9):
        ac_atap(H, x, -1.2, h2 + .20)
    with H.at(-X + .9, 0, -Z - 1.0):                                      # the stair at the back up to the kitchen door
        H.tangga_besi(17, .2, .25, .85)
    H.box("Hitam3", -X + .9 + 4.25, X - 1.9, y - .05, y, -Z - 1.05, -Z); H.box("Baja", -1.0, -.1, f + .01, f + 2.05, -Z - .03, -Z)
    return (0, 0, Z + 4.0)


# --- glass and timber with a roof terrace -----------------------------------------------------------------------------------------------------------------
@shop("restoran-kaca-kayu")
def selera(H):
    W, D, f, h, h2 = 10.4, 7.0, .30, 3.55, 6.85; X, Z = W / 2, D / 2; H.lantai(-X - 1.5, X + 1.5, -Z - 1.0, Z + 1.2, .15, "Paving"); H.lantai(-X - .1, X + .1, -Z - .1, Z + .1, f, "Beton2"); H.parkir(-X + 2.2, X + 1.5, Z + 1.2, Z + 4.8, (-X + 3.6, X - 2.2, 2), False); H.lantai(-X - 1.5, -X + 2.2, Z + 1.2, Z + 2.6, .15, "Paving"); ux = 1.6
    wh = 2.65; fr = ((.35, .35, 6.35, wh), (7.4, 0, 9.6, wh)); L_ = ((2.4, .35, 6.6, wh),); kotak(H, W, D, f, h, "Beton", fr, L_, ((.3, .35, 3.2, wh),), roof=False, frontmat="Beton"); o, l = (-X, f, Z), (-X, f, -Z + .14)
    H.jendela(o, R, *fr[0], 6, "Hitam3", .06, .2); H.jendela(l, F, *L_[0], 4, "Hitam3", .06, .2); H.jendela((X, f, Z - .14), B, .3, .35, 3.2, wh, 3, "Hitam3", .06, .2); pintu_ganda(H, fr[1][0] - X, fr[1][2] - X, Z - .07, f, 2.2, top=wh - .06)
    papan(H, (-X, 0, Z), R, 0, 6.75, f + wh, h + .18, "Jati"); papan(H, (-X, 0, -Z), F, 0, D + .04, f + wh, h + .18, "Jati"); bilah(H, (-X, 0, -Z), F, 0, 2.45, f, f + wh, "Jati", .15, .08, .07, "Teak"); bilah(H, (-X, 0, Z), R, 6.40, 7.38, f, h + .2, "Jati", .14, .07, .07, "Teak"); bilah(H, (-X, 0, Z), R, 9.65, W, f, h2, "Jati", .14, .07, .07, "Teak")
    [H.box("Jati", x - .07, x + .07, f, f + wh, Z, Z + .06) for x in (-X + .18, -X + 2.35, -X + 4.35)]
    H.solid("Beton2", rect(-X, -Z, X, Z), (0, h, 0), R, B, .18, back=True, tex=2., grid=.7); y = h + .18; H.floor(-X, X, -Z, Z, y); dek(H, -X + .12, ux - .02, -Z + .12, Z - .12, y + .03, y)
    H.pagar([(ux, Z - .06), (-X + .06, Z - .06), (-X + .06, -Z + .06), (ux, -Z + .06)], y, 1.0, "kaca")
    # the upper room, tall glass towards the street and the terrace
    g = h2 - y; x0 = ux; w = X - x0; H.tembok("Beton", (x0, y, Z), R, w, g, ((.2, .1, 2.9, g - .3),), .14, "Inner"); H.jendela((x0, y, Z), R, .2, .1, 2.9, g - .3, 3, "Hitam3", .06, .25); bilah(H, (x0, 0, Z), R, 2.95, w - .02, y, h2, "Jati", .14, .07, .07, "Teak"); q = (1.0, 0, 4.6, g - .4); H.tembok("Beton", (x0, y, -Z + .14), F, D - .28, g, (q,), .14, "Inner"); H.jendela((x0, y, -Z + .14), F, *q, 4, "Hitam3", .06, .2, True)
    H.tembok("Beton", (X, y, Z - .14), B, D - .28, g, ((.8, .6, 3.4, g - .5),), .14, "Inner"); H.jendela((X, y, Z - .14), B, .8, .6, 3.4, g - .5, 3, "Hitam3", .06); H.tembok("Beton", (X, y, -Z), L, w, g, ((1.6, 0, 2.5, 2.05),), .14, "Inner"); H.box("Baja", X - 2.5, X - 1.6, y + .01, y + 2.05, -Z + .04, -Z + .08)
    H.solid("Hitam2", rect(x0 - .55, -Z - .35, X + .45, Z + .75), (0, h2, 0), R, B, .22, back=True, grid=.8); H.sheet("Jati", rect(x0 - .5, -Z - .3, X + .4, Z + .7), (0, h2 - .003, 0), R, F, 1.4)
    H.box("Jati", 1.95, 4.75, 2.96, 3.14, Z, Z + 1.35); [H.box("Jati", x - .06, x + .06, .15, 2.96, Z + 1.18, Z + 1.30) for x in (2.08, 4.62)]
    with H.at(3.3, .15, Z + .10 + .6):
        H.tangga(1, .15, .32, 3.0, "Beton2")
    for i, (x, z, k) in enumerate(((-3.9, 1.9, 0), (-1.2, 1.9, 0), (-3.9, -1.0, 90), (-1.2, -1.0, 90))):
        with H.at(x, y + .03, z, k):
            H.meja_makan(1.15, .72, 4)
    for p, q in (((-X + .1, y + 2.5, Z - .1), (x0, h2 - .3, Z - .4)), ((-X + .1, y + 2.5, -Z + .1), (x0, h2 - .3, 0)), ((-X + .1, y + 2.5, Z - .1), (-X + .1, y + 2.5, -Z + .1))):
        H.bohlam_deret(p, q, 8)
    for z in (Z - .1, -Z + .1):
        H.box("Hitam3", -X + .07, -X + .13, y, y + 2.55, z - .03, z + .03)
    for x, z, s in ((-X + .55, Z - .55, 1), (-X + .55, -Z + .6, 3), (x0 - .5, Z - .55, 5), (x0 - .5, -Z + .6, 2)):
        pot_besar(H, x, z, y + .03, 1.35, s, "Beton2" if 0 else "Grey")
    for x, z, l_, k, s in ((-X + 1.9, Z + .55, 3.4, 0, 2), (-X - .55, -.3, 4.6, 90, 4), (X + .75, 0, 3.0, 90, 6), (.7, Z + .55, 1.2, 0, 8)):
        with H.at(x, .15, z, k):
            H.bak_semak(l_, .5, .42, "Beton2", s)
    for x, z, s in ((-X - .9, -Z + .1, 3), (X + .95, Z - .9, 5)):
        with H.at(x, .15, z):
            H.pohon(3.6, 1.15, .09, s, 26)
    with H.at(X + .55, .15, Z + .85, -14):
        H.box("Hitam2", -.95, .95, 0, .82, -.14, .14); H.block(-.95, .95, -.14, .14, .8)
        with H.at(0, .42, .145, solid=False):
            H.merek("selera", "SELERA", 1.7, .62, (58, 60, 62), (250, 226, 170), "MASAKAN NUSANTARA", "Hitam2", 1.)
    isi_resto(H, -X + .14, X - .14, -Z + .14, Z - .14, f, h, "Dek", ((-4.1, 1.8, 4, 90), (-1.9, 1.8, 4, 90), (.2, 1.8, 4, 90), (-4.1, -.5, 4, 90)), (), ((-4.1, 1.8), (-1.9, 1.8), (.2, 1.8), (3.3, 1.0)), (-.2, 3.4))
    with H.at((x0 + X) / 2, y, .2, 90):
        H.meja_makan(1.6, .8, 6)
    with H.at((x0 + X) / 2, h2 - .02, .2, solid=False):
        H.lampu_gantung(.9)
    with H.at(X - 5.3, .15, -Z - 1.0):
        H.tangga_besi(18, .199, .25, .85)
    H.box("Hitam3", X - .85, X, y - .05, y, -Z - 1.0, -Z); H.pagar([(X - .02, -Z), (X - .02, -Z - 1.0)], y, .95); H.box("Baja", -3.4, -2.5, f + .01, f + 2.05, -Z - .03, -Z)
    with H.at(-1.0, 2.55, -Z, 180, 1.2, solid=False):
        H.ac_luar()
    return (1, 0, Z + 3.6)


# --- a diner one can drive past ----------------------------------------------------------------------------------------------------------------------------
def panah(H, x, z, yaw=0):
    a = np.radians(yaw); c, s = np.cos(a), np.sin(a); H.solid("Garis", Polygon([(x + c * u - s * v, -z + s * u + c * v) for u, v in ((-.09, -1.0), (.09, -1.0), (.09, .1), (.30, .1), (0, .75), (-.30, .1), (-.09, .1))]), (0, .02, 0), R, B, .006)


@shop("restoran-lantatur")
def diner(H):
    W, D, f, h = 9.6, 7.0, .15, 3.55; X, Z = W / 2, D / 2; pave = 2.9; x0, x1 = -X - .9, X + 1.0; lx = x0 - 3.0; H.lantai(x0, x1, -Z - .8, Z + pave, f, "Paving"); H.solid("Aspal", rect(lx, -Z - pave - 1.4, x0, Z + .8), (0, 0, 0), R, B, .02, tex=2.4, grid=.5)
    wh = 2.6; fr = ((.4, .35, 3.0, wh), (3.6, 0, 5.9, wh), (6.4, .35, 9.2, wh)); L_ = ((1.9, .95, 3.3, 1.95), (4.4, .35, 6.4, wh)); kotak(H, W, D, f, h, "Beton", fr, L_, ((.4, .35, 2.8, wh),), top=.50); o, l = (-X, f, Z), (-X, f, -Z + .14)
    for q in (fr[0], fr[2]):
        H.jendela(o, R, *q, 3, "Hitam3", .06, .2)
    H.jendela(l, F, *L_[0], 2, "Hitam3", .04); H.jendela(l, F, *L_[1], 2, "Hitam3", .06, .2); H.jendela((X, f, Z - .14), B, .4, .35, 2.8, wh, 2, "Hitam3", .06, .2); pintu_ganda(H, fr[1][0] - X, fr[1][2] - X, Z - .07, f, 2.2, top=wh - .06)
    # timber boxes, a tall concrete slab and the thin dark roof edge
    H.box("Jati", -X - .22, -X + 1.7, f + wh + .2, h + 1.05, -1.75, .30, 1.2); papan(H, (-X - .22, 0, -1.75), F, 0, 2.05, h, h + 1.05); H.bar("Jati", (-X, 0, -Z), F, 1.75, 2.04, f, 2.78, 0, .16); H.bar("Jati", (-X, 0, -Z), F, 3.44, 3.80, f, 2.78, 0, .16); H.bar("Jati", (-X, 0, -Z), F, 2.04, 3.44, f, 1.08, 0, .16); H.bar("Jati", (-X, 0, -Z), F, 2.04, 3.44, 2.12, 2.78, 0, .16); H.box("Steel", -X - .42, -X - .02, 1.06, 1.10, -Z + 2.0, -Z + 3.5)
    H.box("Beton", -X + 1.0, -X + 3.9, h - .25, h + 1.0, Z - .5, Z + .32, 1.6, .5); papan(H, (-X + 3.9, 0, Z), R, 0, W - 3.9 + .02, h - .15, h + .56); papan(H, (X, 0, Z), B, 0, 3.0, h - .15, h + .56)
    H.box("Hitam2", -X + .3, X + .7, 2.90, 3.10, Z, Z + 1.35); H.box("Hitam2", X, X + .7, 2.90, 3.10, Z - 3.2, Z); H.box("Hitam2", lx + .5, -X - .02, 2.92, 3.12, -2.6, .9); [H.box("Hitam2", lx + .62, lx + .76, .02, 2.92, z - .07, z + .07) for z in (-2.3, .6)]; [H.block(lx + .6, lx + .8, z - .1, z + .1, 2.9) for z in (-2.3, .6)]; H.box("Lamp", lx + 1.2, x0 - .4, 2.905, 2.918, -.9, -.8)
    with H.at(2.0, h + .20, Z + .16, solid=False):
        H.merek("diner", "LAYANAN TANPA TURUN", 4.2, .42, (150, 102, 62), (255, 250, 236), frame="Jati", glow=1.)
    with H.at(-X + 2.45, h + .42, Z + .35, solid=False):
        H.merek("diner besar", "DAPUR CEPAT", 2.5, .60, (204, 202, 196), (58, 60, 64), frame="Beton", glow=.6)
    H.kerb([(x0 + .02, Z + pave), (x0 + .02, -Z - .8)], ("Beton2",), .10, .17, .6); panah(H, (lx + x0) / 2, Z + 1.2); panah(H, (lx + x0) / 2, -.5); [H.box("KuningM", lx + .12, lx + .20, .02, .026, z, z + 1.0) for z in np.arange(-Z - .5, Z + 3.2, 1.7)]; [H.box("Garis", lx + .35 + i * .48, lx + .60 + i * .48, .02, .026, Z + 2.9, Z + 4.1) for i in range(6)]
    # the menu board for drivers in a strip of green
    H.solid("Beton2", rect(lx - 1.1, -Z - 3.4, lx - .02, Z + .8), (0, 0, 0), R, B, .15, tex=2., grid=.7); H.solid("Rumput", rect(lx - 1.0, -Z - 3.3, lx - .14, Z + .7), (0, .15, 0), R, B, .02, tex=1.5, grid=.7)
    for z, s in ((-3.2, 1), (-1.9, 2), (-.7, 3), (3.0, 4), (4.6, 5), (6.0, 6)):
        with H.at(lx - .55, .17, z):
            H.bush(0, 0, 0, .30, s, 30)
    with H.at(lx - .52, .17, 1.35, 40):
        H.box("Hitam3", -.42, .42, .25, 1.95, -.08, .08); H.box("Hitam3", -.30, .30, 0, .25, -.05, .05); H.block(-.42, .42, -.1, .1, 1.95)
        def daftar():
            im = Image.new("RGB", (520, 1000), (250, 246, 236)); q = ImageDraw.Draw(im); q.rectangle((0, 0, 520, 130), fill=(206, 84, 44)); q.text((260, 66), "MENU MOBIL", (255, 255, 255), pt(66, BLACK), "mm")
            for i, (a, b, c) in enumerate((("Paket ayam", "25", (226, 150, 70)), ("Burger sapi", "30", (170, 96, 56)), ("Kentang", "15", (244, 200, 90)), ("Es kopi", "18", (120, 78, 50)), ("Es krim", "8", (240, 180, 196)))):
                y = 180 + i * 160; q.rounded_rectangle((26, y, 146, y + 120), 16, fill=c); q.text((170, y + 40), a, (50, 48, 46), pt(46), "lm"); q.text((170, y + 92), b + " ribu", (206, 84, 44), pt(42), "lm")
            return im
        H.pic("menu mobil", daftar, (-.37, .33, .083), R, .74, 1.42 * 1.05, glow=.9)
    # outside seats between planters
    for x in (-3.4, 1.55 + 1.4):
        with H.at(x - .1, f, Z + 2.55):
            H.bak_semak(2.6, .46, .42, "Beton2", int(x * 3) + 20)
        with H.at(x, f, Z + .55, 0):
            H.bilik(1.15)
        with H.at(x, f, Z + 1.35):
            H.payung_lapak(("Krem3",), 1.35, 2.6, 8, False, .42)
    with H.at(X + .55, f, Z + 1.3, 90):
        H.bak_semak(2.3, .46, .42, "Beton2", 9)
    with H.at(-X - .45, f, 2.3, 90):
        H.bak_semak(2.0, .4, .32, "Beton2", 12)
    with H.at(x0 + .30, f, -2.9, 0):
        H.patok()
    with H.at(-.05, f, Z + .55):
        H.keset(1.7, .7)
    isi_resto(H, -X + .14, X - .14, -Z + .14, Z - .14, f, h, "Ubin", ((-3.1, 1.9, 4, 90), (-1.2, .5, 2, 0), (1.2, .9, 2, 0)), (.0, 1.3, 2.7 - .1), ((-3.1, 1.9), (1.2, .9), (3.6, 1.0)), (.3, 3.4), "Kulit")
    with H.at(.6, h + .10, -.8, solid=False):
        H.mesin_atap(1.4, 1.0, .7)
    dinding_belakang(H, X, Z, f, h, 1.4, False)
    for x in (-2.3, -1.2):
        with H.at(x, f, -Z - .02, 180):
            H.box("Ash", -.45, .45, .1, 1.75, 0, .5); H.box("Grey", -.005, .005, .15, 1.7, .5, .505); H.block(-.45, .45, 0, .5, 1.75)
    return (0, 0, Z + 4.2)


# --- a roastery in an old brick works ------------------------------------------------------------------------------------------------------------------------
@shop("kafe-sangrai")
def roastery(H):
    W, D, f, h = 8.6, 7.6, .15, 4.55; X, Z = W / 2, D / 2; tx = -X - 3.4; H.lantai(tx - .3, X + 1.9, -Z - .7, Z + 2.0, f, "Beton2"); wh = 2.75; c0, c1 = 3.15, 4.05
    fr = ((.5, .45, 2.6, wh), (3.35, 0, 5.25, wh), (6.0, .45, 8.1, wh), *((x, c0, x + 2.1, c1) for x in (.5, 3.25, 6.0))); L_ = ((.8, .45, 2.4, wh), (3.0, 0, 5.0, wh), (5.4, .45, 7.0, wh), *((x, c0, x + 1.9, c1) for x in (.5, 2.75, 5.0))); r_ = ((.7, .45, 2.6, wh), (4.4, .45, 6.3, wh), (.7, c0, 2.6, c1), (4.4, c0, 6.3, c1))
    kotak(H, W, D, f, h, "BataR", fr, L_, r_, top=.45, cap="Hitam3"); o, l, r = (-X, f, Z), (-X, f, -Z + .14), (X, f, Z - .14)
    for w, a, qs in ((o, R, fr), (l, F, L_), (r, B, r_)):
        for q in qs:
            if q[1] > .1:
                kaca_petak(H, w, a, *q, 4, 5 if q[1] < 1 else 2)
    pintu_ganda(H, fr[1][0] - X, fr[1][2] - X, Z - .07, f, 2.2, top=wh - .06)
    for q in ((3.0, 3.06, 0, wh), (4.94, 5.0, 0, wh), (3.0, 5.0, wh - .06, wh), (3.0, 5.0, 2.2, 2.26)):
        H.bar("Hitam3", l, F, *q, -.10, -.03)
    H.sheet("Glass", rect(3.06, 2.26, 4.94, wh - .06), (-X + .06, f, -Z + .14), F, UP)
    for x in (-X, -1.62, 1.35, X):
        H.box("Hitam3", x - .10, x + .10, f, h + .4, Z, Z + .07)
    for z in (-Z, -Z + 2.75, -Z + 5.25, Z):
        [H.box("Hitam3", *sorted((s * X, s * (X + .07))), f, h + .4, z - .10, z + .10) for s in (-1, 1)]
    for y in (f + wh + .10, h - .10):
        H.bar("Hitam3", (-X, 0, Z), R, 0, W, y, y + .16, 0, .08); H.bar("Hitam3", (-X, 0, -Z), F, 0, D, y, y + .16, 0, .08); H.bar("Hitam3", (X, 0, Z), B, 0, D, y, y + .16, 0, .08)
    with H.at(-.0, f + wh + .52 - .30, Z + .22, solid=False):
        H.merek("sangrai", "SANGRAI KOPI & BISTRO", 2.9, .48, (206, 170, 118), (56, 40, 30), frame="Wood", glow=.4)
    for x in (-2.0, 1.75):
        with H.at(x, 2.9, Z + .07, solid=False):
            H.lampu_leher()
    with H.at(X + .07, 3.0, Z - .55, 90, solid=False):
        H.lampu_leher()
    # deck and dark roof at the left
    dek(H, tx, -X - .02, -Z + .1, Z + 1.0, f + .12); rangka_pergola(H, tx + .5, -X, -Z + .1, Z - .2, 2.80, 3.20, f + .12, "ZincDark"); H.zinc(np.array([tx + .35, 2.98, Z - .1]), np.array(B, float), np.array([-X - tx - .35, .42, 0]) / np.hypot(-X - tx - .35, .42), D - .4, np.hypot(-X - tx - .35, .42), "ZincDark")
    [H.balok("Hitam3", (tx + 1.6, 2.98, z), (-X, 4.25, z), .035, .035) for z in (-Z + .3, -.2, Z - .3)]
    for z, k in ((-2.4, .3), (.0, 1.0), (2.5, .6)):
        with H.at(tx + 1.25, f + .12, z):
            H.meja_teras((), .38, 3, ("Krem3",) if z > 2 else None, k, True)
    with H.at(-X - .75, f + .12, Z + .15, -20):
        H.mesin_sangrai()
    for x, z, s, y in ((tx + .4, Z + .55, 2, .12), (tx + .4, -Z + .55, 4, .12), (-X - .4, Z + .75, 3, .12), (-1.35, Z + .42, 7, 0), (1.25, Z + .42, 8, 0)):
        pot_besar(H, x, z, f + y, 1.25, s, "Clay")
    with H.at(-2.75, f, Z + .50):
        H.bangku_panjang(1.7, .40, .45, "Jati", (0,), 2)
    with H.at(2.9, f, Z + .50):
        H.bangku_panjang(1.7, .40, .45, "Jati", (0,), 2)
    for i in range(5):                                                       # bicycle rack
        x = X + .55 + i * .24; H.bent("Steel", bend([(x, f, 1.7), (x, f + .75, 1.7), (x, f + .75, 2.35), (x, f, 2.35)], .2), .02, 7, step=.12)
    with H.at(X + 1.0, f, 1.0, 0):
        H.sepeda("Baja")
    isi_resto(H, -X + .14, X - .14, -Z + .14, Z - .14, f, h, "Beton2", ((-2.9, 2.2, 4, 90), (-2.9, .2, 4, 90), (2.0, 2.2, 4, 90), (2.0, .4, 4, 90)), (), ((-2.9, 2.2), (-2.9, .2), (2.0, 2.2), (2.0, .4), (-.5, -1.6)), (-.5, 3.6))
    for i in range(3):
        with H.at(X - .75, f + .0, -Z + .7 + i * .55):
            H.karung(("KOPI", "GAYO") if 0 else None)
    with H.at(-1.6, h + .10, 1.6, solid=False):
        H.panel_surya(3)
    with H.at(-1.0, h + .10, -1.4, solid=False):
        H.mesin_atap(1.3, .9, .7)
    ac_atap(H, 1.3, -2.2, h + .20)
    H.lathe("Ash", (X - .9, h + .10, -Z + .9), [(0, .16), (1.1, .16), (1.12, .24), (1.20, .24), (1.32, .04), (1.33, 0)], 18); dinding_belakang(H, X, Z, f, h, 2.6, False); H.box("Hitam3", -.95, 1.35, f, f + 2.45, -Z - .04, -Z); H.ribbed("Abu2", (1.27, f + .02, -Z - .045), L, UP, 2.14, 2.38, [(0, 0), (.5, .02), (1, 0)], .10, 1., step=.6, smooth_=True)
    return (0, 0, Z + 3.4)


# --- a greenhouse in a garden -------------------------------------------------------------------------------------------------------------------------------
def batu_pijak(H, pts, y=.02, r=.30, seed=3):
    """Stepping stones."""
    g = np.random.default_rng(seed)
    for x, z in pts:
        a = np.sort(g.uniform(0, 2 * np.pi, 7) * .25 + np.arange(7) * 2 * np.pi / 7); k = r * g.uniform(.8, 1.15, 7); H.solid("Batu", Polygon([(x + np.cos(t) * q * 1.2, -z + np.sin(t) * q) for t, q in zip(a, k)]).buffer(-.04).buffer(.04), (0, y, 0), R, B, .035, grid=.4)


@shop("kafe-taman-kaca")
def taman_kopi(H):
    W, D, f = 5.4, 6.4, .18; X, Z = W / 2, D / 2; gx0, gx1, gz0, gz1 = -X - 3.6, X + 2.9, -Z - 1.2, Z + 3.2; H.solid("Jati", rect(gx0 - .1, -gz1 - .1, gx1 + .1, -gz0 + .1), (0, 0, 0), R, B, .06, grid=1.); H.solid("Kerikil", rect(gx0, -gz1, gx1, -gz0), (0, .05, 0), R, B, .02, tex=1.4, grid=.6); y0 = .07; H.lantai(-X - .15, X + .15, -Z - .15, Z + .15, f, "Beton2")
    ye, yr = 2.85, 4.75; xs = (-X + .05, X - .05); zs = np.linspace(-Z + .05, Z - .05, 6); m = "Jati"
    for z in zs:                                                              # timber frames
        for x in xs:
            H.box(m, x - .06, x + .06, f, ye, z - .06, z + .06)
        for s in (-1, 1):
            H.balok(m, (s * (X + .22), ye - .02 - .22 * (yr - ye) / X, z), (0, yr, z), .14, .07)
        H.balok(m, (-X, ye, z), (X, ye, z), .12, .06); H.balok(m, (0, ye, z), (0, yr - .05, z), .08, .06, R); [H.balok(m, (0, ye + .05, z), (s * X * .52, ye + (yr - ye) * .46, z), .06, .05) for s in (-1, 1)]
    k = (yr - ye) / X; e = X + .26
    for s in (-1, 1):
        a, b = np.array([s * e, ye - .26 * k + .09, 0]), np.array([0, yr + .09, 0]); v = lambda t, z: a * (1 - t) + b * t + np.array([0, 0, z]); c = [v(0, Z + .2), v(0, -Z - .2), v(1, -Z - .2), v(1, Z + .2)] if s > 0 else [v(0, -Z - .2), v(0, Z + .2), v(1, Z + .2), v(1, -Z - .2)]; H.quad("Glass", *c)
        [H.balok(m, v(t, -Z - .2) - [0, .02, 0], v(t, Z + .2) - [0, .02, 0], .05, .05) for t in (.02, .27, .52, .77, .98)]; [H.balok(m, v(0, z), v(1, z), .03, .03) for z in np.linspace(-Z - .15, Z + .15, 11)]
    H.balok(m, (0, yr + .12, -Z - .2), (0, yr + .12, Z + .2), .07, .12)
    # glass on the front and the right, louvres on half of the left
    gb = Polygon([(-X, 0), (X, 0), (X, ye - f), (0, yr - f), (-X, ye - f)]); H.sheet("Glass", gb.difference(rect(-.95, 0, .95, 2.25)), (0, f, Z - .05), R, UP); [H.box(m, x - .03, x + .03, f, ye, Z - .08, Z - .02) for x in (-X * .66, -.98, .98, X * .66)]; H.box(m, -X, X, f + 2.25, f + 2.33, Z - .09, Z - .01); pintu_ganda(H, -.95, .95, Z - .05, f, 2.2, "Jati"); H.block(-X, -.95, Z - .1, Z, ye); H.block(.95, X, Z - .1, Z, ye)
    for s in (-1, 1):
        x = s * (X - .05); H.block(x - .05, x + .05, -Z, Z, ye); z0 = 0 if s < 0 else -Z; H.sheet("Glass", rect(z0, 0, Z, ye - f), (x, f, 0), F, UP); [H.box(m, x - .03, x + .03, y, y + .06, -Z, Z) for y in (f, f + 2.25)]
    [H.balok(m, (-X - .02, y, -Z + .1), (-X - .02, y, -.02), .085, .02) for y in np.arange(f + .08, ye - .05, .105)]; H.box("Teak", -X + .06, -X + .08, f, ye, -Z + .1, -.02)
    H.tembok("Tembok", (X, f, -Z + .05), L, W, ye - f, ((1.0, 0, 1.9, 2.05), (3.0, 1.0, 4.4, 2.0)), .12, "Inner"); H.jendela((X, f, -Z + .05), L, 3.0, 1.0, 4.4, 2.0, 2, m, .05); H.box("Baja", X - 1.9, X - 1.0, f + .01, f + 2.05, -Z + .0, -Z + .04); H.solid("Tembok", Polygon([(-X, 0), (X, 0), (0, yr - ye)]), (0, ye, -Z - .07), R, UP, .12, back=True)
    # the canopy before the door
    for x in (-1.25, 1.25):
        H.box(m, x - .06, x + .06, y0, 2.62, Z + 1.45, Z + 1.57); H.balok(m, (x, 2.62, Z + 1.6), (x, 2.80, Z - .02), .10, .07); H.block(x - .06, x + .06, Z + 1.45, Z + 1.57, 2.6)
    [H.balok(m, (-1.45, 2.70 + .17 * (1 - t), Z + 1.6 * t), (1.45, 2.70 + .17 * (1 - t), Z + 1.6 * t), .04, .07) for t in np.linspace(0, 1, 9)]
    with H.at(0, y0, Z + .55):
        H.box("Beton2", -1.0, 1.0, 0, .06, -.3, .3)
    isi_resto(H, -X + .14, X - .14, -Z + .1, Z - .14, f, ye, "Dek", ((-1.55, 1.7, 2, 90), (1.55, 1.7, 2, 90), (-1.55, -.1, 2, 90), (1.55, -.1, 2, 90)), (), ((-1.3, .8), (1.3, .8), (0, -1.0)), (0, 2.8))
    # the garden: a low wall behind and at the sides, green beds, stones, tables
    H.box("Tembok", gx0, gx1, 0, 1.35, gz0, gz0 + .14, 1.6, .5); H.box("Tembok", gx0, gx0 + .14, 0, 1.35, gz0 + .14, .9, 1.6, .5); H.box("Tembok", gx1 - .14, gx1, 0, 1.35, gz0 + .14, .9, 1.6, .5); [H.box("Slab", *q) for q in ((gx0 - .03, gx1 + .03, 1.35, 1.41, gz0 - .03, gz0 + .17), (gx0 - .03, gx0 + .17, 1.35, 1.41, gz0 + .17, .93), (gx1 - .17, gx1 + .03, 1.35, 1.41, gz0 + .17, .93))]; [H.block(*q, 1.4) for q in ((gx0, gx1, gz0, gz0 + .14), (gx0, gx0 + .14, gz0, .9), (gx1 - .14, gx1, gz0, .9))]
    beds = ((gx0 + .14, gx0 + .95, gz0 + .2, gz1 - .3), (gx1 - .95, gx1 - .14, gz0 + .2, gz1 - .3), (gx0 + 1.4, -1.3, gz1 - 1.0, gz1 - .15), (1.3, gx1 - 1.3, gz1 - 1.0, gz1 - .15)); n = 0
    for a, b, c, d in beds:
        s = rect(a, -d, b, -c).buffer(-.2).buffer(.2); H.solid("Rumput", s, (0, .07, 0), R, B, .06, tex=1.3, grid=.5); l = max(b - a, d - c); u = max(2, int(l / 1.05))
        for i in range(u):
            t = (i + .5) / u; x, z = (a + b) / 2 if b - a < d - c else a + (b - a) * t, (c + d) / 2 if b - a > d - c else c + (d - c) * t; n += 1
            with H.at(x, .12, z):
                H.tanaman_rimbun(3, .28, (.55, .85, .65)[n % 3], n) if n % 3 else H.bush(0, 0, 0, .30, n, 30)
    for x, z, h_, s in ((gx0 + .6, gz0 + .7, 2.7, 1), (gx0 + .6, 1.6, 2.3, 2), (gx1 - .6, gz0 + .7, 2.5, 3), (gx1 - .6, 1.9, 2.2, 5)):
        with H.at(x, .1, z):
            H.palem(h_, s)
    batu_pijak(H, [(0, gz1 - .35), (.15, gz1 - 1.0), (-.1, gz1 - 1.65), (-1.0, Z + .85), (-1.9, Z + .7), (1.1, Z + .8), (2.0, Z + .75), (-X - .9, Z - .4), (-X - .8, Z - 1.4), (X + .75, Z - .3)], .07, .36)
    for x, z, k, p in ((-X - 1.65, 1.0, .5, ("Krem3",)), (X + 1.05, 1.0, .2, ("Krem3",)), (-X - 1.55, -1.7, 1.2, None)):
        with H.at(x, .07, z):
            H.meja_teras((), .38, 3, p, k, True)
    for x, z, w in ((-X - .75, -.6, 90), (-2.0, Z + 1.55, 0)):
        with H.at(x, .07, z, w):
            H.box("Beton2", -.75, .75, .34, .44, -.20, .20); [H.box("Beton2", s - .08, s + .08, 0, .34, -.16, .16) for s in (-.55, .55)]; H.block(-.75, .75, -.2, .2, .44); [H.info["seats"].append([s, .45, 0, 0.]) for s in (-.35, .35)]
    for x, s in ((-1.75, 1), (1.75, 2)):
        pot_besar(H, x, Z + .45, y0, 1.1, s, "Clay")
    with H.at(1.95, .12, gz1 - .30, -6):
        H.box("Jati", -.85, .85, 0, .72, -.13, .13); H.block(-.85, .85, -.13, .13, .72)
        with H.at(0, .38, .135, solid=False):
            H.merek("taman kopi", "TAMAN KOPI", 1.5, .52, (206, 170, 122), (70, 50, 36), "KEBUN & KAFE", "Jati", .3)
    for x in (gx0 + .3, gx1 - .3):
        H.box("Jati", x - .04, x + .04, .07, 2.7, .75, .83); H.bohlam_deret((x, 2.65, .8), (np.sign(x) * (X + .2), ye - .15, Z - .1), 6); H.bohlam_deret((x, 2.65, .8), (np.sign(x) * (X + .2), ye - .15, -Z + .1), 6)
    H.box("Tembok2", X - 1.9 - 1.9, X - 2.6 - .5, y0, 2.0, -Z - .85, -Z - .07) if 0 else None
    for i, x in enumerate((-1.9, -1.45)):
        with H.at(x, y0, -Z - .35):
            H.lathe("BiruM", (0, 0, 0), [(0, .16), (1.0, .16), (1.12, .10), (1.16, .04), (1.18, 0)], 18)
    return (0, 0, gz1 + .8)


# --- a cafe in a shophouse ----------------------------------------------------------------------------------------------------------------------------------
@shop("kafe-ruko")
def kafe_ruko(H):
    W, D, f, h, h2 = 6.0, 6.6, .15, 3.20, 6.15; X, Z = W / 2, D / 2; H.lantai(-X - 1.9, X + 1.0, -Z - .6, Z + 2.0, f, "Beton2"); wh = 2.45
    fr = ((.35, 1.05, 2.55, 2.25), (3.0, 0, 5.75, wh)); L_ = ((2.2, .02, 5.9, wh),); kotak(H, W, D, f, h, "Tembok", fr, L_, ((2.0, .9, 3.4, 2.1),), roof=False); o, l = (-X, f, Z), (-X, f, -Z + .14)
    H.jendela((X, f, Z - .14), B, 2.0, .9, 3.4, 2.1, 2, "Hitam3", .05); H.bar("Hitam3", l, F, 2.2, 5.9, wh - .07, wh, -.10, -.03); g = (5.9 - 2.2) / 6
    for i in range(6):                                                         # folding glass on the left
        a = 2.2 + i * g; [H.bar("Hitam3", l, F, *q, -.09, -.04) for q in ((a, a + .05, .02, wh - .07), (a + g - .05, a + g, .02, wh - .07), (a, a + g, .02, .10))]
    H.sheet("Glass", rect(2.2, .1, 5.9, wh - .07), (-X + .065, f, -Z + .14), F, UP); H.block(-X, -X + .14, -Z + 2.3, -Z + 6.0, h)
    a, b = 3.0 - X, 5.75 - X; m = (a + b) / 2; pintu_ganda(H, m - .85, m + .85, Z - .07, f, wh - .07, "Hitam3")
    for u, v in ((a, m - .85), (m + .85, b)):
        H.jendela(o, R, u + X, 0, v + X, wh, 1, "Hitam3", .04)
    # the counter through the wall with stools and the blackboard
    H.jendela(o, R, .35, 1.05, 2.55, 2.25, 3, "Hitam3", .08); H.box("Jati", -X + .2, -X + 2.7, f + .98, f + 1.03, Z - .02, Z + .42); [H.balok("Hitam3", (x, f + .72, Z), (x, f + .97, Z + .34), .03, .03) for x in (-X + .4, -X + 1.45, -X + 2.5)]; H.block(-X + .2, -X + 2.7, Z, Z + .42, 1.2)
    for i in range(4):
        with H.at(-X + .50 + i * .62, f, Z + .72):
            H.stol_bar(.68, .16, "Jati", True, np.pi)
    # above
    H.solid("Beton2", rect(-X, -Z, X, Z), (0, h, 0), R, B, .16, back=True, tex=2., grid=.7); y = h + .16; H.floor(-X, X, -Z, Z + 1.0, y); s = rect(-X, -Z - 1.0, X, Z); H.solid("HijauTua", s.buffer(.08, join_style=2).difference(s.buffer(-.1, join_style=2)), (0, h - .22, 0), R, B, .48, back=True, grid=.7); H.solid("Beton2", rect(-X, -Z - 1.0, X, -Z), (0, h, 0), R, B, .16, back=True, grid=.7); g = h2 - y; cx = .4; cz = .9
    # the room: the full depth at the left, set back at the right for the balcony
    q = (.7, .8, 2.6, 2.2); H.tembok("Tembok", (-X, y, Z), R, cx + X, g, (q,), .14, "Inner"); [papan(H, (-X, y, Z), R, *v) for v in ((0, .7, 0, g), (2.6, cx + X, 0, g), (.7, 2.6, 0, .8), (.7, 2.6, 2.2, g))]; H.jendela((-X, y, Z), R, *q, 3, "Hitam3", .04)
    q2 = (3.9, .8, 5.5, 2.2); H.tembok("Tembok", (-X, y, -Z + .14), F, D - .28, g, (q2,), .14, "Inner"); [papan(H, (-X, y, -Z), F, *v) for v in ((0, 4.04, 0, g), (5.64, D + .04, 0, g), (4.04, 5.64, 0, .8), (4.04, 5.64, 2.2, g))]; H.jendela((-X, y, -Z + .14), F, *q2, 2, "Hitam3", .04)
    H.tembok("Tembok", (cx, y, Z - .14), B, Z - .14 - cz, g, (), .12, "Inner"); papan(H, (cx, y, Z), B, 0, Z - cz, 0, g); H.tembok("Tembok", (cx, y, cz), R, X - cx, g, ((.3, 0, 2.3, 2.15),), .12, "Inner"); H.jendela((cx, y, cz), R, .3, 0, 2.3, 2.15, 2, "Hitam3", .05, .0, True); papan(H, (cx, y, cz), R, 0, .3, 0, g); papan(H, (cx, y, cz), R, .3, X - cx, 2.15, g)
    H.tembok("Tembok", (X, y, cz - .12), B, cz - .12 + Z - .14, g, ((1.0, .9, 2.4, 2.0),), .14, "Inner"); H.jendela((X, y, cz - .12), B, 1.0, .9, 2.4, 2.0, 2, "Hitam3", .05); H.tembok("Tembok", (X, y, -Z), L, W, g, ((.6, 1.4, 1.2, 1.9), (3.0, .9, 4.8, 2.0)), .14, "Inner"); H.jendela((X, y, -Z), L, .6, 1.4, 1.2, 1.9, 1, "Hitam3", .05); H.jendela((X, y, -Z), L, 3.0, .9, 4.8, 2.0, 3, "Hitam3", .05)
    L2 = Polygon([(-X, Z), (-X, -Z), (cx, -Z), (cx, -cz), (X, -cz), (X, Z)]); H.solid("Slab", L2, (0, h2, 0), R, B, .10, back=True, grid=.7); s = L2.buffer(.12, join_style=2); H.solid("HijauTua", s.difference(L2.buffer(-.14, join_style=2)), (0, h2 - .04, 0), R, B, .58, back=True, grid=.6)
    H.pagar([(-X + .05, Z + .95), (X - .05, Z + .95), (X - .05, cz)], y, 1.0); H.pagar([(-X + .05, Z + .05), (-X + .05, Z + .95)], y, 1.0)
    with H.at(1.7, y, 2.6, 90):
        H.meja_makan(1.1, .66, 4)
    for x, z, s in ((X - .45, Z + .5, 2), (cx + .5, cz + .5, 4)):
        pot_besar(H, x, z, y, 1.1, s, "Clay")
    H.box("Hitam3", X - .08, X - .02, y, y + 2.5, Z + .9, Z + .96); H.bohlam_deret((-X + .1, h2 - .1, Z + .1), (X - .05, y + 2.45, Z + .93), 9); H.bohlam_deret((X - .05, y + 2.45, Z + .93), (X - .1, h2 - .1, cz), 5)
    H.kanopi((-X - .02, 2.92, -Z + 1.9), F, D - 1.7, 1.1, .34, "HijauTua", "Hitam3", 4, .0)
    with H.at(-X - .55, 0, 0):
        pass
    H.balok("Hitam3", (-X, y + 1.9, Z - .5), (-X - .95, y + 1.9, Z - .5), .05, .05)                # the lit sign on its arm
    H.solid("Hitam3", rect(-X - .98, y + .72, -X - .18, y + 1.86).buffer(-.05).buffer(.05), (0, 0, Z - .58), R, UP, .16, back=True)
    def tanda():
        im = Image.new("RGB", (420, 600), (250, 238, 206)); q = ImageDraw.Draw(im); q.polygon([(130, 150), (290, 150), (270, 300), (150, 300)], fill=(150, 92, 56)); q.arc((262, 170, 340, 260), -90, 90, fill=(150, 92, 56), width=18); [q.arc((165 + i * 36, 50, 205 + i * 36, 130), 90, 270, fill=(150, 92, 56), width=10) for i in range(3)]; q.text((210, 400), "KOPI", (52, 60, 60), pt(130, BLACK), "mm"); q.text((210, 510), "KOTA", (52, 92, 88), pt(120, BLACK), "mm"); return im
    for s, a in ((1, R), (-1, L)):
        H.pic("kopi kota", tanda, (-X - .58 - s * .36, y + .77, Z - .50 + s * .083), a, .72, 1.03, glow=1.)
    with H.at(-X + .55, f + 1.65 + .0, Z + .0, solid=False):
        pass
    with H.at(-X - .75, f, Z + 1.45, -20):
        H.aframe("menu kota", (("KOPI KOTA", .16), ("Kopi susu|18", .09), ("Matcha|22", .09), ("Roti bakar|20", .09)), .5, .9, True)
    with H.at(-X - 1.2, f, -1.6, 90):
        H.bak_semak(2.6, .55, .55, "Tembok2", 5)
    for z in (.5, 2.0):
        with H.at(-X - 1.0, f, z):
            H.meja_teras((), .34, 2, None, 0., True)
    for x, z, s in ((X + .5, Z + .4, 6), (-.12, Z + .42, 7), (-X - .4, -Z + .5, 9)):
        pot_besar(H, x, z, f, 1.2, s, "Clay")
    isi_resto(H, -X + .14, X - .14, -Z + .14, Z - .14, f, h, "Beton2", ((-1.7, 1.2, 4, 90), (1.4, .9, 4, 90)), (), ((-1.7, 1.2), (1.4, .9), (0, -1.2)), (0, 3.0))
    with H.at(-1.5, h2 + .10, -1.8, solid=False):
        tangki_biru(H)
    for x in (.3, 1.4):
        ac_atap(H, x, -1.6, h2 + .2)
    H.box("Baja", 1.0, 1.9, f + .01, f + 2.05, -Z - .03, -Z); H.bent("LightGrey", [(-X + .5, f + .1, -Z - .05), (-X + .5, h2 + .2, -Z - .05)], .035, 9, step=.5)
    with H.at(-1.0, 2.2, -Z, 180, solid=False):
        H.ac_luar()
    return (0, 0, Z + 3.4)


if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        H = Lapak(); fn, kind = ALL[n]; st = fn(H); H.done(sys.argv[1], n, st, kind, use=dict(on="Buka pintu", off="Tutup pintu"))
