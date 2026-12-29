"""Electric things of a house: televisions and what lies round them, cooling, kitchen, washing."""
from perabotan import *
from perabotan import _flat

LOOK.update(Layar=_flat((26, 30, 34), .10, .0, coat=.6), LayarTua=_flat((104, 118, 116), .12, 0, coat=.8), Krom=_flat((205, 207, 210), .2, .9), Bodi=_flat((60, 62, 66), .55), Perunggu=_flat((150, 142, 130), .4, .4), Es2=_flat((150, 160, 170), .35, .35), PutihE=_flat((234, 235, 233), .35, coat=.2), BiruE=_flat((96, 142, 168), .35, coat=.3), KacaBiru=_flat((90, 134, 156), .10, 0, alpha=.55, double=True), Lampu5=lambda M, n: M(n, (.95, .95, .90), .3, glow=(.55, .55, .48)))


def layar_(H, cx, cy, z, w, h, bulge=.02, mat="LayarTua", n=9):
    """A bulging picture tube."""
    u = np.linspace(-1, 1, n); X, Y = np.meshgrid(u, u); r = 1 - .06 * (X * Y) ** 2; g = np.stack([cx + X * w / 2 * r, cy + Y * h / 2 * r, z + bulge * (1 - X ** 2) * (1 - Y ** 2) ** .6 + .0 * X], -1); p, t, m = skin(g)[:3]
    if m[:, 2].sum() < 0:
        t, m = t[:, ::-1], -m
    H.put(mat, turn_in(p, t, m, p[:, :2]))


@part
def antena_dalam(H, base=True, s=1.):
    """Rabbit ears on a round foot."""
    H.lathe("Dark", (0, 0, 0), [(0, 0), (0, .05 * s), (.012, .05 * s), (.03 * s, .03 * s), (.045 * s, 0)], 20)
    for e in (-1, 1):
        H.rod("Chrome", (e * .01, .035 * s, 0), (e * .15 * s, .30 * s, -.02), .0022, 6); H.rod("Chrome", (e * .15 * s, .30 * s, -.02), (e * .22 * s, .43 * s, -.03), .0014, 5); H.lump("Chrome", (e * .22 * s, .43 * s, -.03), .009, .0045, 0, 0, 1, 1, 0)


@part
def antena_meja(H):
    """A table aerial: rabbit ears and a loop on a flat foot, with its cable."""
    H.soft("Dark", (0, .018, 0), (.17, .036, .12), .014, .3); H.lathe("Dark", (0, .034, 0), [(0, .022), (.03, .020), (.034, 0)], 16); t = np.linspace(-.45 * np.pi, 1.45 * np.pi, 33); H.bent("Chrome", np.stack([.085 * np.cos(t), .145 + .085 * np.sin(t), 0 * t], 1), .0032, 6, step=.02)
    for e in (-1, 1):
        H.rod("Chrome", (e * .02, .05, .01), (e * .17, .46, -.02), .0026, 6); H.lump("Chrome", (e * .17, .46, -.02), .010, .005, 0, 0, 1, 1, 0)
    H.hose("Black", [(-.07, .012, -.05), (-.16, .006, -.09), (-.24, .006, .0), (-.17, .006, .09), (-.27, .008, .14)], .0035); H.colokan(-.28, .012, .15, 40)


@part
def colokan(H, x, y, z, yaw=0, mat="Black"):
    """A mains plug at the end of a cable."""
    with H.at(x, y, z, yaw, solid=False):
        H.turned(mat, (0, 0, 0), L, [(0, 0), (0, .010), (.022, .017), (.036, .017), (.036, 0)], 14); [H.rod("Chrome", (-.036, 0, e * .0095), (-.056, 0, e * .0095), .0023, 6) for e in (-1, 1)]


@part
def tv_kayu(H, w=.56, h=.44, d=.36, antena=True):
    """The wooden set of the seventies with two knobs."""
    [H.rod("Black", (sx * w * .38, 0, sz * d * .30), (sx * w * .38, .03, sz * d * .30), .014, 8) for sx in (-1, 1) for sz in (-1, 1)]; y = .025; H.soft("Jati", (0, y + h / 2, .04), (w, h, d - .08), .012, .42); H.soft("Bodi", (0, y + h * .48, -d / 2 + .05), (w * .80, h * .76, .16), .03, .4); [H.box("Black", -w * .28, w * .28, y + h * (.30 + .08 * i), y + h * (.325 + .08 * i), -d / 2 - .031, -d / 2 - .029) for i in range(5)]
    z = d / 2; H.box("Dark", -w * .47, w * .47, y + h * .06, y + h * .94, z - .002, z + .006); sw = w * .66; H.solid("Krom", rect(-sw / 2, 0, sw / 2, h * .78).buffer(.006).difference(rect(-sw / 2 + .012, .012, sw / 2 - .012, h * .78 - .012).buffer(-.02).buffer(.02)), (-w * .125, y + h * .11, z + .006), R, UP, .010, back=True); H.box("Black", -w * .125 - sw / 2, -w * .125 + sw / 2, y + h * .11, y + h * .89, z + .005, z + .008); layar_(H, -w * .125, y + h * .5, z + .008, sw - .03, h * .78 - .03, .024)
    for i, r in enumerate((.034, .034)):
        yk = y + h * (.79 - .20 * i); H.turned("Krom", (w * .345, yk, z + .006), F, [(0, r), (.004, r), (.005, r * .8), (.018, r * .72), (.020, 0)], 24); H.box("Dark", w * .345 - .004, w * .345 + .004, yk - .024, yk + .024, z + .024, z + .032)
    [H.box("Krom", w * .25, w * .44, y + h * (.12 + .035 * i), y + h * (.135 + .035 * i), z + .006, z + .010) for i in range(10)]
    if antena:
        with H.at(-.02, y + h, .02, solid=False):
            H.antena_dalam()


@part
def tv_tabung(H, w=.62, h=.50, d=.46):
    """A grey tube television, its back tapering."""
    y = .01; H.soft("Perak", (0, y + h / 2, d / 2 - .07), (w, h, .14), .025, .4); g = []
    for z, k, u in ((d / 2 - .13, .96, 0), (d / 2 - .22, .94, 0), (-.06, .74, .02), (-d / 2 + .03, .56, .04), (-d / 2, .52, .05)):
        a = w * k / 2; b0, b1 = y + .015 + u, y + h * (.5 + k * .48); q = [(a, b0 + .03), (a, b1 - .04), (a - .04, b1), (-a + .04, b1), (-a, b1 - .04), (-a, b0 + .03), (-a + .03, b0), (a - .03, b0), (a, b0 + .03)]; g.append([(u_, v_, z) for u_, v_ in q])
    p, t, m = skin(np.array(g), 30)[:3]; c = np.array([0, y + h / 2, 0])
    if ((p - c) * m).sum() < 0:
        t, m = t[:, ::-1], -m
    H.put("Bodi", turn_in(p, t, m, p[:, :2])); H.box("Bodi", -w * .26, w * .26, y + .06, y + h * .74, -d / 2 - .001, -d / 2 + .004); [H.box("Black", -w * .22, w * .22, y + .12 + i * .03, y + .132 + i * .03, -d / 2 - .003, -d / 2) for i in range(7)]
    z = d / 2; H.solid("Bodi", rect(-w * .44, 0, w * .44, h * .74).buffer(.0), (0, y + h * .19, z - .002), R, UP, .004); layar_(H, 0, y + h * .56, z + .002, w * .82, h * .67, .022, "Layar"); H.box("Dark", -.05, .05, y + h * .115, y + h * .15, z, z + .003); [H.box("Dark", w * (.18 + .05 * i), w * (.21 + .05 * i), y + h * .10, y + h * .13, z, z + .006) for i in range(4)]; H.box("Red", w * .40, w * .42, y + h * .10, y + h * .13, z, z + .004); [H.box("Grey", s * w * .33 - .06, s * w * .33 + .06, y + .012 + i * .008, y + .015 + i * .008, z, z + .002) for i in range(4) for s in (-1,)]


@part
def tv_led(H, w=.92, kaki=True, y=None, glow=False):
    """A flat screen, on two feet or (kaki=False) hanging with its middle at the origin and its back at z = 0."""
    h = w * .58
    if not kaki:
        y0, z = -h / 2, .05; H.box("Black", -.12, .12, -.10, .10, 0, .03)
    else:
        y0, z = .07, 0
        for s in (-1, 1):
            H.bent("Black", [(s * w * .33, .075, 0), (s * w * .34, .03, .04), (s * w * .35, .008, .11)], .008, 7, step=.03); H.bent("Black", [(s * w * .33, .075, 0), (s * w * .34, .03, -.04), (s * w * .35, .008, -.10)], .008, 7, step=.03)
    H.box("Black", -w / 2, w / 2, y0, y0 + h, z - .012, z + .012); H.box("Layar", -w / 2 + .010, w / 2 - .010, y0 + .018, y0 + h - .010, z + .012, z + .0125); H.soft("Bodi", (0, y0 + h * .36, z - .022), (w * .62, h * .55, .036), .010, .4); H.box("Krom", -.03, .03, y0 + .005, y0 + .010, z + .012, z + .0135); [H.box("Black", -w * .2, w * .2, y0 + h * .22 + i * .02, y0 + h * .228 + i * .02, z - .042, z - .039) for i in range(6)]


@part
def braket(H):
    """A swinging wall bracket for a flat television, its plate on z = 0."""
    for s in (-1, 1):
        H.box("Bodi", s * .06 - .02, s * .06 + .02, -.16, .16, 0, .012); H.box("Bodi", s * .20 - .016, s * .20 + .016, -.22, .22, .235, .255); [H.box("Black", s * .20 - .005, s * .20 + .005, y - .025, y + .025, .2545, .256) for y in (-.15, -.05, .05, .15)]
    for y in (-.12, .12):
        H.box("Bodi", -.10, .10, y - .018, y + .018, 0, .014); H.box("Bodi", -.30, .30, y - .016, y + .016, .215, .236)
    for y in (-.035, .035):
        H.beam("Bodi", (0, y, .02), (.13, y, .11), .03, .012, UP); H.beam("Bodi", (.13, y, .11), (0, y, .20), .03, .012, UP); H.turned("Krom", (.13, y - .02, .11), UP, [(0, 0), (0, .014), (.04, .014), (.04, 0)], 12)
    H.turned("Bodi", (0, -.07, .02), UP, [(0, 0), (0, .016), (.14, .016), (.14, 0)], 12); H.turned("Bodi", (0, -.07, .205), UP, [(0, 0), (0, .016), (.14, .016), (.14, 0)], 12); H.box("Bodi", -.07, .07, -.10, .10, .20, .216)


@part
def rak_tv(H, w=.56, d=.42, h=.62):
    """A glass and steel trolley with three shelves on casters."""
    a, b = w / 2, d / 2
    for s in (-1, 1):
        H.bent("Krom", [(s * a, .06, b), (s * a, h - .05, b), (s * a, h, b - .06), (s * a, h, -b + .06), (s * a, h - .05, -b), (s * a, .06, -b)], .012, 8, step=.03)
        for e in (-1, 1):
            H.lathe("Black", (s * a, .035, e * b), [(0, .012), (.03, .012)], 10); H.turned("Black", (s * a - .012, .025, e * b), R, [(0, 0), (0, .025), (.024, .025), (.024, 0)], 16)
    for y in (.09, .33, h - .07):
        H.box("Clear", -a, a, y, y + .008, -b + .012, b - .012); [H.rod("Krom", (-a, y - .005, e * (b - .01)), (a, y - .005, e * (b - .01)), .007, 7) for e in (-1, 1)]
    H.block(-a, a, -b, b, h)


@part
def antena_atap(H, h=1.05):
    """A rooftop aerial on a short mast with its cable."""
    H.lathe("Dark", (0, 0, 0), [(0, 0), (0, .10), (.02, .10), (.03, .03), (.06, .024)], 18); H.rod("Es2", (0, .02, 0), (0, h, 0), .018, 10); y = h - .06; H.box("Bodi", -.03, .03, y - .03, y + .03, -.025, .025); H.rod("Krom", (-.18, y, 0), (.62, y, 0), .008, 7)
    for x, l in ((-.16, .30), (-.02, .27), (.10, .22), (.20, .20), (.30, .18), (.40, .16), (.50, .14), (.60, .12)):
        [H.rod("Krom", (x, y, 0), (x, y + (.06 if x < -.1 else 0) * e, e * l), .0042, 6) for e in (-1, 1)]
    [H.rod("Krom", (-.16, y + o, -.26), (-.16, y + o, .26), .004, 6) for o in (-.10, .10)]; H.rod("Krom", (-.16, y - .11, 0), (-.16, y + .11, 0), .006, 6); H.hose("Black", [(.0, y - .03, .02), (.03, y - .30, .03), (.02, .30, .03), (.05, .06, .05), (.16, .006, .12), (.30, .006, .14)], .004)


@part
def set_top_box(H, w=.22, d=.15, h=.045):
    H.soft("Bodi", (0, h / 2, 0), (w, h, d), .005, .3); H.box("Black", -w * .47, w * .47, h * .2, h * .84, d / 2, d / 2 + .003); H.box("Layar", -.02, .05, h * .34, h * .70, d / 2 + .003, d / 2 + .004)
    [H.box("Lampu5" if i < 3 else "Red", -w * .40 + i * .012, -w * .40 + i * .012 + .006, h * .45, h * .55, d / 2 + .003, d / 2 + .0045) for i in range(4)]; [H.box("Black", x, x + .003, h, h + .0008, -d * .35, d * .25) for x in np.linspace(-w * .4, w * .4, 14)]; [H.turned(m, (-.05 + i * .02, h * .5, -d / 2), B, [(0, .006), (.022, .006), (.024, .002), (.03, .002)], 10) for i, m in enumerate(("Yellow", "White", "Red"))]


@part
def remot(H, l=.17, w=.045, mat="Black", plastik=False, karet=False):
    """A remote control on its back, its top at -z; plastik: still in its cover, karet: a rubber band round it."""
    H.soft(mat, (0, .010, 0), (w, .018, l), .006, .3); H.disc("Red", w * .26, .0185, -l * .42, .0045, .0025, 12)
    for i in range(6):
        [H.box(("LightGrey", "Grey", "LightGrey", "Blue", "Grey", "LightGrey")[i], (j - 1) * w * .29 - .0045, (j - 1) * w * .29 + .0045, .0185, .021, -l * .30 + i * l * .105 - .003, -l * .30 + i * l * .105 + .003) for j in range(3)]
    if plastik:
        H.soft("Bagged", (0, .012, 0), (w + .012, .026, l + .02), .008, .3); H.box("Bagged", -w * .4, w * .4, .006, .008, l / 2, l / 2 + .03)
    if karet:
        for z, m in ((-l * .10, "Red"), (l * .30, "Yellow")):
            t = np.linspace(0, 2 * np.pi, 21); H.bent(m, np.stack([(w / 2 + .008) * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .4, .0125 + .0145 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .4, z + .004 * np.cos(t)], 1), .0016, 5, step=.012)


@part
def cakram(H, r=.06, y=0.):
    """A silver disc, its face up."""
    H.lathe("Cakram", (0, y, 0), [(0, .0075), (0, r), (.0014, r), (.0014, .0075), (0, .0075)], 40); H.lathe("Clear", (0, y + .0014, 0), [(0, .017), (.0004, .017), (.0004, .0075)], 20)


LOOK["Cakram"] = lambda M, n: M(n, lin((206, 196, 226)), .10, .95)


@part
def pemutar_vcd(H, w=.36, d=.25, h=.06, tumpuk=True):
    """A disc player with cases and loose discs on top."""
    [H.lathe("Dark", (sx * w * .42, 0, sz * d * .4), [(0, .014), (.008, .014)], 10) for sx in (-1, 1) for sz in (-1, 1)]; H.soft("Perak", (0, .008 + h / 2, 0), (w, h, d), .004, .3); z = d / 2; H.box("Dark", -w * .16, w * .16, h * .66, h * .90, z, z + .003); H.box("Layar", -w * .16, w * .16, h * .24, h * .56, z, z + .002); [H.box("LightGrey", w * (.22 + .055 * i), w * (.26 + .055 * i), h * .35, h * .48, z, z + .005) for i in range(4)]; H.turned("LightGrey", (-w * .36, h * .6, z), F, [(0, .011), (.006, .010), (.007, 0)], 16)
    if tumpuk:
        r = np.random.default_rng(3)
        for i in range(9):
            with H.at(-.085, h + .008 + i * .0105, .0, r.uniform(-7, 7), solid=False):
                H.box(("Black", "Clear", "Navy", "Red", "Black", "Teal", "Purple", "Black", "Orange")[i], -.071, .071, 0, .0098, -.0625, .0625)
        with H.at(-.085, h + .104, 0, 6, solid=False):
            H.pic("sampul", sampul_, (-.069, .0005, .060), R, .138, .12, B)
        for i in range(4):
            with H.at(.095, h + .008 + i * .0105, 0, r.uniform(-9, 9), solid=False):
                H.box(("Black", "Red", "Black", "Blue")[i], -.071, .071, 0, .0098, -.0625, .0625)
        with H.at(.10, h + .051, .0, solid=False):
            H.cakram()


def sampul_(n=256):
    """The cover of a dangdut disc that nobody made."""
    im = Image.new("RGB", (n, n), (226, 146, 62)); d = ImageDraw.Draw(im); [d.pieslice((-60, -60, n + 60, n + 60), a, a + 11, fill=(240, 188, 90)) for a in range(0, 360, 24)]; d.ellipse((74, 60, 182, 168), fill=(170, 54, 60)); d.text((128, 34), "DANGDUT", (110, 30, 40), pt(38), "mm"); d.text((128, 206), "TERBAIK", (255, 250, 236), pt(44), "mm"); d.text((128, 114), "20 LAGU", (255, 240, 210), pt(20), "mm"); return im


@part
def taplak_renda(H, w=.62, d=.22):
    """A long crocheted runner."""
    def side(p, q, n):
        p, q = np.array(p), np.array(q); u = (q - p) / np.linalg.norm(q - p); m = np.array([u[1], -u[0]]); t = np.linspace(0, 1, n * 6 + 1)[:-1]; return [tuple(p + (q - p) * v + m * .013 * abs(np.sin(v * n * np.pi))) for v in t]
    a, b = w / 2, d / 2; H.solid("Renda", Polygon(side((-a, -b), (a, -b), 18) + side((a, -b), (a, b), 7) + side((a, b), (-a, b), 18) + side((-a, b), (-a, -b), 7)).buffer(0), (0, 0, 0), R, B, .0028, tex=.20, back=True)


# --- cooling and sound ------------------------------------------------------------------------------------------------------------------
def kisi_kipas(H, c, rr, depth, mat="Krom", n=40, nod="Building"):
    """The wire cage of a fan round c, facing +z."""
    x, y, z = c; t = np.linspace(0, 2 * np.pi, 33)
    for s in (1, -1):
        for i in range(n):
            a = 2 * np.pi * i / n; u, v = np.cos(a), np.sin(a); H.bent(mat, [(x + u * rr * k, y + v * rr * k, z + s * depth * (1 - k ** 2.6)) for k in (.18, .5, .8, .95, 1)], .0014, 3, step=.06)
        H.bent(mat, np.stack([x + rr * .55 * np.cos(t), y + rr * .55 * np.sin(t), 0 * t + z + s * depth * (1 - .55 ** 2.6)], 1), .0015, 4, step=.05)
    H.bent("PutihE", np.stack([x + rr * np.cos(t), y + rr * np.sin(t), 0 * t + z], 1), .006, 7, step=.05); H.turned("PutihE", (x, y, z + depth - .012), F, [(0, rr * .2), (.012, rr * .2), (.020, rr * .12), (.022, 0)], 20)


def baling(H, c, r, mat="BiruE", n=3, yaw=.3):
    """The blades of a fan."""
    x, y, z = c; H.turned(mat, (x, y, z - .02), F, [(0, 0), (0, r * .2), (.035, r * .2), (.045, r * .1), (.046, 0)], 18)
    for i in range(n):
        a0 = yaw + 2 * np.pi * i / n; g = []
        for k in np.linspace(.16, .94, 7):
            wd = .42 * np.sin(np.pi * min(1, k * .8 + .18)) + .16; g.append([(x + r * k * np.cos(a0 + e * wd + .25 * k), y + r * k * np.sin(a0 + e * wd + .25 * k), z + e * .022) for e in (-1, -.5, 0, .5, 1)])
        p, t, m, uv = skin(np.array(g)); H.put(mat, turn_in(p, t, m, uv)); H.put(mat, turn_in(p, t[:, ::-1], -m, uv))


@part
def kipas_diri(H, h=1.12, r=.21):
    """A standing fan."""
    H.lathe("PutihE", (0, 0, 0), [(0, 0), (0, .19), (.02, .19), (.035, .10), (.10, .045), (.12, .022), (h * .50, .022), (h * .50 + .01, .014), (h - .04, .013)], 28); H.lathe("PutihE", (0, h * .48, 0), [(0, .026), (.03, .028), (.04, .016)], 16); H.soft("PutihE", (0, h - .16, .015), (.09, .15, .07), .02, .3); [H.box("BiruE", -.028 + i * .015, -.018 + i * .015, h - .135, h - .115, .05, .058) for i in range(4)]; H.turned("PutihE", (0, h, -.13), F, [(0, 0), (.0, .035), (.02, .062), (.12, .062), (.14, .03)], 22); H.turned("BiruE", (0, h + .055, -.07), UP, [(0, .008), (.03, .008), (.035, .012), (.045, 0)], 10); baling(H, (0, h, .05), r * .92); kisi_kipas(H, (0, h, .05), r, .052); H.block(-.17, .17, -.17, .17, h)


@part
def kipas_plafon(H, drop=.32, r=.62):
    """A ceiling fan with wooden blades that hangs from the origin."""
    H.lathe("JatiTua", (0, -.06, 0), [(0, .02), (.02, .05), (.06, .06), (.06, 0)], 18); H.rod("Brass", (0, -.04, 0), (0, -drop, 0), .011, 8); H.lathe("JatiTua", (0, -drop - .13, 0), [(0, 0), (0, .05), (.02, .09), (.09, .095), (.12, .05), (.13, .012)], 22)
    for i in range(4):
        with H.at(0, -drop - .065, 0, 22 + 90 * i, solid=False, pitch=0):
            H.box("Brass", .08, .17, -.004, .004, -.025, .025); H.solid("Jati", Polygon([(.14, -.045), (r - .03, -.068), (r, -.04), (r, .04), (r - .03, .068), (.14, .045)]), (0, .002, 0), R, B, .008, back=True)


@part
def ac(H, w=.85, h=.28, d=.20):
    """The indoor part of an air conditioner, its back at z = 0, hanging down from the origin."""
    q = [(0, 0), (d * .72, 0), (d * .95, -.03), (d, -h * .45), (d * .93, -h * .80), (d * .66, -h), (0, -h)]; g = Polygon([(a, b) for a, b in q]); H.solid("PutihE", affinity.scale(g, -1, 1, origin=(0, 0)), (-w / 2, 0, 0), B, UP, w, back=True)
    H.beam("LightGrey", (-w / 2 + .05, -h * .90, d * .82), (w / 2 - .05, -h * .90, d * .82), .045, .006, (0, .75, .66)); H.box("Black", -w / 2 + .05, w / 2 - .05, -h * .84, -h * .825, d * .90, d * .945); [H.box("Grey", -w / 2 + .05, w / 2 - .05, -.0, .0015, z, z + .004) for z in np.arange(.02, d * .68, .014)]; H.box("Lampu5", w * .36, w * .38, -h * .60, -h * .57, d * .98, d + .002); H.box("Grey", -w * .06, w * .06, -h * .30, -h * .26, d * .97, d + .001)


@part
def tape(H, w=.42, h=.23, d=.12):
    """A double-speaker radio cassette player with its handle up."""
    H.soft("Bodi", (0, h / 2 + .006, 0), (w, h, d), .012, .3); z = d / 2; H.box("Perak", -w * .47, w * .47, h * .72, h * .97, z, z + .004)
    for s in (-1, 1):
        H.turned("Krom", (s * w * .33, h * .38, z), F, [(0, .062), (.006, .062), (.010, .055), (.006, .050)], 28); H.turned("Black", (s * w * .33, h * .38, z), F, [(0, .050), (.004, .050), (.002, .020), (.010, .016), (.012, 0)], 24)
    H.box("Black", -w * .145, w * .145, h * .12, h * .66, z, z + .010); H.box("Clear", -w * .115, w * .115, h * .22, h * .56, z + .010, z + .012); [H.turned("White", (x, h * .39, z + .010), F, [(0, .012), (.0015, .012), (.0015, 0)], 14) for x in (-.025, .025)]; H.box("Cream", -w * .24, w * .24, h * .80, h * .93, z + .004, z + .006); [H.box("Dark", -w * .23 + i * .0098, -w * .23 + i * .0098 + .0014, h * (.86 if i % 5 else .83), h * .92, z + .006, z + .0066) for i in range(20)]; H.box("Red", .02, .023, h * .80, h * .93, z + .006, z + .007)
    [H.turned("Krom", (s * w * .40, h * .86, z), F, [(0, .018), (.012, .016), (.014, 0)], 18) for s in (-1, 1)]; [H.box("Perak", -.075 + i * .026, -.054 + i * .026, h + .006, h + .018, -.01, .03) for i in range(6)]; H.bent("Krom", [(-w * .44, h * .9, 0), (-w * .44, h + .055, 0), (-w * .40, h + .065, 0), (w * .40, h + .065, 0), (w * .44, h + .055, 0), (w * .44, h * .9, 0)], .008, 8, step=.02); H.rod("Chrome", (w * .42, h, -.045), (w * .30, h + .30, -.06), .0022, 5)


# --- kitchen ----------------------------------------------------------------------------------------------------------------------------
@part
def kulkas(H, w=.56, d=.58, h=1.10, pintu=1, magnet=True, mat="Es2"):
    """A refrigerator with one or two doors; magnet: bits of colour stuck to it."""
    a, b = w / 2, d / 2; H.soft(mat, (0, .04 + (h - .04) / 2, -.03), (w, h - .04, d - .06), .014, .5); H.box("Black", -a + .02, a - .02, 0, .06, -b + .03, b - .05); cut = [(.06, h)] if pintu == 1 else [(.06, h * .63), (h * .64, h)]
    for y0, y1 in cut:
        H.soft(mat, (0, (y0 + y1) / 2, b - .022), (w, y1 - y0 - .006, .05), .016, .5); y = min(y1 - .28, (y0 + y1) / 2 + .10) if y1 - y0 > .5 else (y0 + y1) / 2 - .10; H.bent("Krom", [(a - .05, y, b), (a - .05, y + .01, b + .035), (a - .05, y + .19, b + .035), (a - .05, y + .20, b)], .010, 8, step=.02)
    H.box("Krom", -a + .05, -a + .13, h - .08, h - .065, b + .002, b + .005)
    if magnet:
        for i, (x, y, m) in enumerate(((-.12, .72, "Yellow"), (-.05, .80, "Red"), (-.13, .62, "Green"), (.03, .70, "Orange"), (.0, .60, "Sky"), (.07, .80, "Cream"))):
            H.box(m, x, x + .045, h * y, h * y + .05, b + .002, b + .006)
    for i in range(12):
        yy = .20 + i * (h - .36) / 11; H.rod("Black", (-a + .06, yy, -b - .008), (a - .06, yy, -b - .008), .003, 5)
    [H.rod("Black", (s * (a - .06), .20, -b - .008), (s * (a - .06), h - .16, -b - .008), .003, 5) for s in (-1, 1)]; H.box("Dark", -a + .04, a - .04, .06, .17, -b - .02, -b + .02); H.block(-a, a, -b, b, h)


@part
def dispenser_air(H, w=.30, d=.31, h=.92, galon=True):
    """A water dispenser with the big bottle on top."""
    a, b = w / 2, d / 2; H.soft("PutihE", (0, h / 2, 0), (w, h, d), .02, .4); H.box("LightGrey", -a + .02, a - .02, h * .56, h * .93, b, b + .008); H.box("Bodi", -a + .035, a - .035, h * .58, h * .77, b + .001, b + .009); H.box("Grey", -a + .03, a - .03, h * .545, h * .565, b - .02, b + .055)
    for s, m in ((-1, "Red"), (1, "Blue")):
        H.box("PutihE", s * .055 - .017, s * .055 + .017, h * .76, h * .82, b, b + .05); H.rod("PutihE", (s * .055, h * .77, b + .04), (s * .055, h * .74, b + .04), .008, 8); H.box(m, s * .055 - .013, s * .055 + .013, h * .82, h * .835, b + .01, b + .06)
    H.box("PutihE", -a + .02, a - .02, .05, h * .50, b, b + .006); H.box("Dark", a - .05, a - .035, h * .24, h * .32, b + .006, b + .012)
    if galon:
        H.lathe("PutihE", (0, h, 0), [(0, .12), (.02, .10), (.025, .05)], 24)
        with H.at(0, h + .50, 0, pitch=180, solid=False):
            H.galon(.48, .135)
    H.block(-a, a, -b, b, h)


@part
def rice_cooker(H, r=.13, h=.21, sendok=True):
    """A rice cooker with flowers on its side."""
    H.lathe("Kembang2", (0, .012, 0), [(0, 0), (0, r * .92), (.02, r), (h, r * 1.03), (h, 0)], 36); H.lathe("Dark", (0, 0, 0), [(0, .09), (.014, .09)], 16); H.lathe("PutihE", (0, h + .012, 0), [(0, r * 1.05), (.018, r * 1.05), (.045, r * .85), (.062, r * .4), (.065, 0)], 34); H.soft("LightGrey", (0, h + .080, .01), (.05, .022, .09), .008, .3); H.box("LightGrey", -.034, .034, .05, .14, r - .012, r + .012); H.box("Red", -.012, .012, .115, .125, r + .012, r + .015); H.box("Dark", -.014, .014, .065, .085, r + .012, r + .020)
    [H.soft("LightGrey", (s * (r + .018), h * .72, 0), (.04, .03, .08), .01, .3) for s in (-1, 1)]
    if sendok:
        with H.at(r + .05, .02, .03, 0, roll=-12, solid=False):
            H.lathe("White", (0, .10, 0), [(0, .006), (.11, .006)], 8); H.lump("White", (0, .05, 0), .11, .032, np.pi / 2, np.pi / 2, .3, 1, 0)


LOOK["Kembang2"] = lambda M, n: M(n, image=bunga_kain((240, 234, 220), ((216, 110, 100), (232, 160, 96)), m=9, r0=30, seed=9), rough=.3, coat=.3)


@part
def panggang_roti(H, w=.27, h=.17, d=.15):
    H.soft("Krom", (0, h / 2 + .012, 0), (w, h, d), .025, .3); [H.box("Black", -w * .38, w * .38, h + .0115, h + .0135, s * .032 - .011, s * .032 + .011) for s in (-1, 1)]; [H.soft("Bodi", (s * w / 2, h / 2 + .008, 0), (.02, h * .92, d * .96), .008, .3) for s in (-1, 1)]; H.box("Black", w / 2 + .010, w / 2 + .012, h * .30, h * .88, -.005, .005); H.box("Black", w / 2 + .010, w / 2 + .035, h * .78, h * .86, -.022, .022); H.turned("Black", (w / 2 + .010, h * .24, .035), R, [(0, .014), (.012, .013), (.013, 0)], 14); [H.box("Black", s * w * .36 - .02, s * w * .36 + .02, 0, .014, -d * .36, d * .36) for s in (-1, 1)]


# --- washing and care -------------------------------------------------------------------------------------------------------------------
@part
def mesin_cuci(H, w=.80, d=.46, h=.92):
    """A twin-tub washing machine with a blue lid and its drain hose."""
    a, b = w / 2, d / 2; H.soft("PutihE", (0, .22 + (h - .30) / 2, 0), (w, h - .30, d), .03, .5); H.soft("LightGrey", (0, .12, 0), (w * .97, .22, d * .97), .03, .5); H.soft("PutihE", (0, h - .03, -b + .06), (w, .17, .12), .02, .5); H.box("KacaBiru", -a + .03, a * .22, h - .085, h - .062, -b + .13, b - .02); H.box("BiruE", -a + .02, a - .02, h - .095, h - .086, -b + .12, b - .01); H.box("Dark", -a + .06, a * .18, h - .0855, h - .084, -b + .16, b - .05)
    H.turned("BiruE", (a * .60, h - .088, .06), UP, [(0, 0), (0, .15), (.022, .15), (.030, .11), (.032, 0)], 32); H.turned("PutihE", (a * .60, h - .060, .06), UP, [(0, .10), (.006, .10), (.006, .085)], 28); H.box("BiruE", -a + .04, a - .04, h + .0, h + .045, -b + .118, -b + .122)
    for i in range(4):
        H.turned("Krom", (-a + .13 + i * .18, h + .022, -b + .12), F, [(0, .026), (.004, .026), (.005, .020), (.020, .018), (.021, 0)], 20)
    H.hose("Grey", [(-a + .02, .22, -.05), (-a - .07, .34, -.03), (-a - .10, .62, .02), (-a - .05, .70, .05), (-a - .06, .30, .10), (-a - .04, .04, .22), (-a + .10, .025, .36)], .018); [H.box("Black", s * a * .8 - .03, s * a * .8 + .03, 0, .03, -b + .05, b - .05) for s in (-1, 1)]; H.block(-a, a, -b, b, h)


@part
def setrika(H, l=.25, w=.11):
    """An electric iron standing on its sole, its nose to +x, with its cable."""
    o = Polygon([(l * .52, 0), (l * .30, w * .34), (0, w * .48), (-l * .40, w * .48), (-l * .46, w * .40), (-l * .46, -w * .40), (-l * .40, -w * .48), (0, -w * .48), (l * .30, -w * .34)]).buffer(-.01).buffer(.01); H.solid("Krom", o, (0, 0, 0), R, B, .010, back=True); H.solid("BiruE", o.buffer(-.004), (0, .010, 0), R, B, .022); H.solid("PutihE", affinity.scale(o, .86, .80, origin=(-l * .1, 0)), (0, .032, 0), R, B, .022); H.solid("PutihE", affinity.scale(o, .66, .52, origin=(-l * .15, 0)), (0, .054, 0), R, B, .014)
    H.bent("PutihE", [(l * .16, .058, 0), (l * .13, .105, 0), (0, .122, 0), (-l * .28, .118, 0), (-l * .36, .07, 0), (-l * .34, .05, 0)], .015, 10, step=.015); H.turned("BiruE", (l * .02, .064, 0), UP, [(0, .024), (.012, .022), (.013, 0)], 18); H.hose("Beige", [(-l * .36, .08, 0), (-l * .62, .11, .02), (-l * .85, .03, .06), (-l * .55, .006, .16), (-l * 1.0, .006, .20), (-l * 1.25, .008, .08)], .0045); H.colokan(-l * 1.25, .012, .08, -30, "PutihE")


@part
def pengering_rambut(H):
    """A hair dryer lying on its side."""
    with H.at(0, .042, 0, solid=False):
        H.turned("Perunggu", (-.09, 0, 0), R, [(0, 0), (.0, .028), (.012, .040), (.08, .042), (.15, .030), (.19, .029), (.19, .024), (.16, .022)], 26); H.turned("Black", (.10, 0, 0), R, [(0, .031), (.05, .036), (.05, .030)], 24); [H.turned("Black", (-.092, 0, 0), L, [(0, r), (.002, r), (.002, r - .003)], 20) for r in (.010, .018, .026)]; H.beam("Perunggu", (-.045, -.010, .02), (-.065, -.016, .16), .036, .030, R); H.box("Black", -.066, -.046, .0, .004, .07, .10); H.hose("Black", [(-.066, -.018, .155), (-.075, -.034, .20), (-.02, -.036, .25), (.06, -.036, .20)], .004); H.colokan(.065, -.028, .20, 210)


@part
def lampu_darurat(H, w=.13, h=.27, d=.085):
    """An emergency lamp with a handle and a field of small lights."""
    H.soft("Perunggu", (0, h / 2, 0), (w, h, d), .02, .3); z = d / 2; H.box("PutihE", -w * .36, w * .36, h * .20, h * .86, z, z + .003); [H.lump("Lampu5", (-w * .26 + i * w * .173, h * (.27 + .075 * j), z + .004), .014, .0065, 0, 0, 1, 1, 0) for i in range(4) for j in range(8)]; H.bent("Perunggu", [(-w * .34, h - .01, 0), (-w * .34, h + .05, 0), (w * .34, h + .05, 0), (w * .34, h - .01, 0)], .010, 8, step=.015); H.box("Red", w * .1, w * .2, h * .09, h * .14, z, z + .004)


@part
def colokan_baris(H, n=4, l=.30):
    """A power strip lying on the floor along x, two plugs in it, a red switch."""
    H.soft("Cream", (0, .020, 0), (l, .038, .058), .008, .3); H.box("Red", -l * .44, -l * .36, .039, .044, -.010, .010)
    for i in range(n):
        x = -l * .22 + i * l * .20; H.turned("LightGrey", (x, .0385, 0), UP, [(0, .020), (.001, .020), (.001, 0)], 18); [H.turned("Black", (x, .0395, e * .008), UP, [(0, .0028), (.0006, .0028), (.0006, 0)], 8) for e in (-1, 1)]
    for i in (1, 2):
        x = -l * .22 + i * l * .20; H.lathe("Black", (x, .039, 0), [(0, .018), (.022, .016), (.03, .006), (.032, 0)], 14); H.hose("Black", [(x, .066, 0), (x + .01, .085, -.03 * (2 * i - 3)), (x + .06 * (2 * i - 3), .03, -.10 * (2 * i - 3)), (x + .16 * (2 * i - 3), .005, -.14 * (2 * i - 3))], .004)
    H.hose("Grey", [(-l * .5, .02, 0), (-l * .7, .008, .03), (-l * .9, .006, .10), (-l * .55, .006, .18)], .005)
