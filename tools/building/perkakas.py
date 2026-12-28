"""Small things that street sellers work with, each drawn round its own origin at its real size. `@part` makes a function here a method of Lapak:
cooking, serving, the till, signs and seats. Used by perintilan.py (as loose sets) and by every stall and cart."""
from lapak import *


def part(fn):
    setattr(Lapak, fn.__name__, fn); return fn


# --- fire, pots and pans -------------------------------------------------------------------------------------------------------
@part
def tabung(H, hose=None, h=.44, mat="GasGreen", valve=True):
    """The small gas bottle with its regulator; hose: points the hose goes through."""
    s = h / .44; look = {"GasGreen": mat}; put = H.put; H.put = lambda m, *a, **k: put(look.get(m, m), *a, **k)
    H.gas(0, 0, 0, h); del H.put
    if valve:
        H.lathe("Dark", (0, .345 * s, 0), [(0, 0), (0, .026), (.026, .028), (.034, .016), (.042, 0)], 16); H.turned("Black", (0, .362 * s, .024), F, [(0, .012), (.035, .012), (.036, 0)], 12); H.turned("White", (.0, .385 * s, .0), F, [(-.006, 0), (-.006, .020), (.010, .020), (.011, 0)], 18)
    if hose:
        H.hose("Black", [(0, .362 * s, .055), (.02, .35 * s, .12), *hose], .007)


@part
def kompor(H, n=1, w=None, mat="Steel", lit=False):
    """A gas stove with n burners, its knobs at the front."""
    w = w or .34 * n; d = .36; H.soft(mat, (0, .075, 0), (w, .10, d), .012, .4); H.box("Dark", -w / 2 + .012, w / 2 - .012, .0, .03, -d / 2 + .02, d / 2 - .02)
    for i in range(n):
        x = (i - (n - 1) / 2) * w / n; H.turned("Tin", (x, .125, -.02), UP, [(0, .125), (.004, .125), (.004, 0)], 28); H.turned("Brass", (x, .128, -.02), UP, [(0, .045), (.012, .045), (.016, .036), (.017, 0)], 24)
        for a in np.arange(5) * 2 * np.pi / 5:
            c, s = np.cos(a), np.sin(a); H.bent("Black", [(x + c * .125, .126, -.02 + s * .125), (x + c * .115, .162, -.02 + s * .115), (x + c * .055, .160, -.02 + s * .055)], .0055, 5, step=.1)
        H.turned("Black", (x, .075, d / 2), F, [(0, .026), (.006, .026), (.010, .019), (.026, .017), (.028, 0)], 20); H.box("White", x - .002, x + .002, .080, .092, d / 2 + .027, d / 2 + .029)
        if lit:
            for a in np.arange(12) * np.pi / 6:
                H.turned("Ember", (x + .045 * np.cos(a), .136, -.02 + .045 * np.sin(a)), UP, [(0, .006), (.014, .004), (.022, 0)], 6)


@part
def tungku(H, r=.20, mat="CastIron", ring=True):
    """A heavy cast-iron burner on a foot, with its brass valve at the front."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, r * .72), (.02, r * .74), (.05, r * .60), (.09, r * .62), (.13, r * .92), (.135, r), (.15, r), (.15, r * .86), (.10, r * .52), (.09, 0)], 32); H.turned("Ember", (0, .10, 0), UP, [(0, r * .50), (.004, r * .48), (.012, 0)], 24)
    for a in np.arange(4) * np.pi / 2 + .4:
        c, s = np.cos(a), np.sin(a); H.bent(mat, [(c * r * .55, .14, s * r * .55), (c * r * .85, .165, s * r * .85), (c * r * .98, .150, s * r * .98)], .012, 6, step=.1); H.bent(mat, [(c * r * .68, .05, s * r * .68), (c * r * .92, .02, s * r * .92), (c * r * .96, 0, s * r * .96)], .016, 6, step=.1)
    H.turned(mat, (0, .06, r * .55), F, [(0, .030), (r * .7, .026), (r * .72, .034), (r * .86, .034), (r * .88, 0)], 16); H.turned("Brass", (0, .06, r * 1.40), F, [(0, .016), (.03, .016), (.032, .024), (.046, .024), (.048, 0)], 8); H.rod("Brass", (-.03, .06, r * 1.40 + .066), (.03, .06, r * 1.40 + .066), .006, 6); H.rod("Brass", (0, .06, r * 1.4 + .04), (0, .06, r * 1.4 + .066), .006, 6)


@part
def dandang(H, r=.19, h=.32, lid=0., fill=None, split=False, mat="Tin"):
    """A tall soup pot. lid: 1 closed, otherwise how far it is pushed aside; fill: what is in it."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, r * .96), (.012, r), (h * .70, r), (h * .71, r + .003), (h * .73, r), (h, r), (h + .006, r + .007), (h + .010, r + .004), (h + .006, r - .005), (.02, r - .008), (.02, 0)], 40)
    for s in (-1, 1):
        t = np.linspace(0, np.pi, 9); H.bent("Iron", np.stack([s * (r + .036 * np.sin(t)), h * .80 + .012 * np.sin(t), .050 * np.cos(t)], 1), .0065, 6, step=.03)
    if fill:
        H.lathe(fill, (0, h * .78, 0), [(-.001, r - .007), (0, r - .007), (.0005, 0)], 36)
    if split:
        H.box(mat, -.002, .002, h * .5, h - .005, -r + .008, r - .008); H.box(mat, 0, r - .008, h * .5, h - .005, -.002, .002)
    if lid:
        with H.at(*((0, h + .010, 0) if lid == 1 else (r * lid, h + .055, 0)), roll=0 if lid == 1 else -14 * np.sign(lid)):
            H.lathe(mat, (0, 0, 0), [(0, 0), (0, r + .008), (.010, r + .006), (.026, r * .80), (.044, r * .35), (.046, 0)], 40); H.bent("Iron", [(-.034, .042, 0), (-.030, .078, 0), (.030, .078, 0), (.034, .042, 0)], .006, 6, step=.02)


@part
def wajan(H, r=.24, oil=False, mat="CastIron", food=None):
    """A wok; oil: with frying oil in it, food: what lies in it."""
    H.wok(0, 0, 0, r)
    if oil:
        H.turned("Oil", (0, .066, 0), UP, [(0, r * .78), (.0005, 0)], 32)
        for i in range(7):
            a = i * 2.4; u = r * .55 * np.sqrt((i + .5) / 7); H.lump("Bread", (u * np.cos(a), .074, u * np.sin(a)), .07, .026, a, 0, .55, i, .10)
    if food:
        H.mound(food, 0, 0, .030, r * 1.35, r * 1.35, .055, .15, 9)


@part
def serokan(H, l=.42, r=.075):
    """A wire strainer; it lies along +x from its scoop at the origin, the handle rising."""
    t = np.linspace(0, 2 * np.pi, 25); H.bent("Steel", np.stack([r * np.cos(t), 0 * t + .02, r * np.sin(t)], 1), .004, 6, step=.02)
    for k in np.linspace(-.8, .8, 9):
        w = r * np.sqrt(1 - k * k); u = np.linspace(-1, 1, 7); dip = -.018 * (1 - u * u)
        H.bent("Steel", np.stack([u * w, .02 + dip * (1 - k * k), 0 * u + k * r], 1), .0011, 3, step=.05); H.bent("Steel", np.stack([0 * u + k * r, .021 + dip * (1 - k * k), u * w], 1), .0011, 3, step=.05)
    H.rod("Steel", (r, .02, 0), (r + l * .4, .02 + l * .18, 0), .004, 6); H.rod("Panel", (r + l * .38, .02 + l * .17, 0), (r + l, .02 + l * .45, 0), .011, 9)


@part
def sutil(H, l=.36, w=.085, mat="Wood"):
    """A flat turner lying along +x, its blade at the origin."""
    H.solid("Steel", Polygon([(-.05, -w / 2), (.03, -w / 2), (.055, -.016), (.055, .016), (.03, w / 2), (-.05, w / 2)]), (0, .004, 0), R, B, .0016, back=True); H.bent("Steel", [(.05, .006, 0), (.09, .012, 0), (l * .5, .020, 0)], .005, 6, step=.05); H.rod(mat, (l * .48, .019, 0), (l, .024, 0), .012, 10)


@part
def centong(H, l=.30, r=.045, mat="Steel", up=.0):
    """A ladle: the bowl at the origin, the handle along +x (up: how much it rises)."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (.003, r * .5), (.018, r * .88), (.036, r), (.037, r - .002), (.018, r * .82), (.005, r * .45), (.004, 0)], 22); H.bent(mat, [(r * .95, .034, 0), (r + .03, .05 + up * .1, 0), (r + l * .5, .055 + up * .5, 0), (r + l, .05 + up, 0)], .0055, 6, step=.05); H.rod("Wood" if mat != "Brass" else mat, (r + l * .62, .054 + up * .62, 0), (r + l, .05 + up, 0), .0095, 8)


@part
def capit(H, l=.30):
    """Kitchen tongs lying open along +x."""
    for s in (-1, 1):
        H.solid("Steel", Polygon([(0, s * .002), (l * .3, s * .022), (l * .75, s * .040), (l * .92, s * .034), (l, s * .018), (l * .98, s * .010), (l * .9, s * .024), (l * .75, s * .028), (l * .3, s * .013), (0, s * -.006)]).buffer(.001), (0, .003, 0), R, B, .010, back=True)
    H.turned("Steel", (.0, .008, 0), UP, [(-.006, .013), (.007, .013), (.007, 0)], 14)


@part
def tusuk(H, kind="Satay", n=1, l=.24, fan=0.):
    """Skewers lying along x side by side in z; kind: what is on them."""
    for i in range(n):
        z = (i - (n - 1) / 2) * .030; j = H.r.uniform(-.008, .008); H.rod("Pale", (-l / 2 + j, .012, z), (l / 2 + j, .012, z + fan * (i - n / 2) * .004), .0016, 4)
        for k in range(4):
            x = -l / 2 + .02 + j + k * .029
            if kind == "Quail":
                H.lump("Tofu", (x, .014, z), .030, .012, 0, 0, 1, k, .02)
            elif kind == "Sausage":
                H.lump("Sausage", (x, .014, z), .034, .011, 0, 0, 1, k, .02)
            else:
                H.lump(kind, (x, .014, z), .032, .012, H.r.uniform(-.3, .3), 0, .8, int(H.r.integers(1e6)), .14)


@part
def pembakar(H, w=.52, d=.17, h=.20, sticks=8, coal=True, legs=True, long=False, kind="Satay"):
    """A tin charcoal grill with a rack and skewers across it."""
    y = h if legs else 0; H.tub("Tin", 0, y, 0, w, d, .10, .92, .003)
    if legs:
        for i in (-1, 1):
            for j in (-1, 1):
                H.box("Tin", i * (w / 2 - .02) - .010, i * (w / 2 - .02) + .010, 0, y + .06, j * (d / 2 - .012) - .008, j * (d / 2 - .012) + .008)
    if coal:
        H.mound("Coal", 0, 0, y + .045, w - .03, d - .02, .035, .3, 4)
        for i in range(int(w * 40)):
            H.lump("Ember" if i % 3 == 0 else "Coal", (H.r.uniform(-w / 2 + .04, w / 2 - .04), y + .076 + H.r.uniform(-.004, .004), H.r.uniform(-d / 2 + .03, d / 2 - .03)), .036, .012, H.r.uniform(0, 3), 0, .8, i, .15)
    for z in np.linspace(-d / 2 + .01, d / 2 - .01, 5):
        H.rod("Iron", (-w / 2, y + .102, z), (w / 2, y + .102, z), .0018, 4)
    for x in np.linspace(-w / 2 + .01, w / 2 - .01, int(w / .035)):
        H.rod("Iron", (x, y + .104, -d / 2), (x, y + .104, d / 2), .0015, 4)
    for i in range(sticks):
        with H.at(-w / 2 + .05 + (w - .1) * (i + .5) / sticks, y + .104, .03, 90):
            H.tusuk(kind)
    for s in (-1, 1):
        H.bent("Tin", [(s * w / 2, y + .06, -.03), (s * (w / 2 + .025), y + .065, -.03), (s * (w / 2 + .025), y + .065, .03), (s * w / 2, y + .06, .03)], .004, 5, step=.05)


@part
def kipas_bambu(H, s=.24):
    """A plaited hand fan, leaning flat: it lies in the x-y plane, its handle downwards."""
    H.solid("Rattan", Polygon([(-s / 2, .10), (0, .02), (s / 2, .10), (s / 2, .10 + s * .8), (-s / 2, .10 + s * .8)]), (0, 0, 0), R, UP, .004, back=True, tex=.30); H.rod("Bamboo", (0, -.10, .002), (0, .12, .002), .008, 7)
    for a, b in (((-s / 2, .10), (-s / 2, .10 + s * .8)), ((s / 2, .10), (s / 2, .10 + s * .8)), ((-s / 2, .10 + s * .8), (s / 2, .10 + s * .8)), ((-s / 2, .10), (0, .02)), ((s / 2, .10), (0, .02))):
        H.rod("Bamboo", (*a, .002), (*b, .002), .005, 5)


@part
def ceret(H, r=.085, mat="Tin"):
    """A round kettle with a spout to +x and a hoop handle."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, r * .80), (.012, r * .92), (r * .55, r), (r * 1.0, r * .88), (r * 1.35, r * .52), (r * 1.38, r * .50), (r * 1.42, r * .46), (r * 1.50, r * .20), (r * 1.52, .010), (r * 1.62, .013), (r * 1.72, 0)], 30)
    H.bent(mat, [(r * .85, r * .55, 0), (r * 1.25, r * .75, 0), (r * 1.45, r * 1.15, 0), (r * 1.72, r * 1.35, 0)], r * .14, 9, step=.02); t = np.linspace(-.2, np.pi + .2, 15); H.bent("Iron", np.stack([r * .72 * np.cos(t), r * 1.22 + r * .95 * np.sin(t), 0 * t], 1), .0045, 6, step=.03); H.rod("Black", (-r * .32, r * 2.16, 0), (r * .32, r * 2.16, 0), .010, 9)


@part
def anglo(H, n=3, kettles=True):
    """The long clay stove with charcoal and a row of kettles."""
    w = .23 * n + .06; d = .25; H.tub("Clay", 0, .0, 0, w, d, .17, .90, .03)
    for i in range(n):
        x = (i - (n - 1) / 2) * .23; H.box("Black", x - .045, x + .045, .045, .095, d / 2 - .02, d / 2 + .0015 - .004); H.quad("Ember", (x - .036, .050, d / 2 - .001), (x + .036, .050, d / 2 - .001), (x + .036, .074, d / 2 + .000), (x - .036, .074, d / 2 + .000)); H.lathe("Clay", (x, .165, 0), [(0, .100), (.018, .102), (.018, .082), (0, .080)], 28)
        H.mound("Coal", x, 0, .11, .19, .19, .05, .3, i)
        for j in range(9):
            H.lump("Ember" if j % 2 else "Coal", (x + H.r.uniform(-.065, .065), .160, H.r.uniform(-.065, .065)), .035, .012, H.r.uniform(0, 3), 0, .8, j, .15)
        if kettles:
            with H.at(x, .184, 0, -35):
                H.ceret(.082)
    for s in (-1, 1):
        H.bent("Clay", [(s * w / 2 * .97, .10, -.05), (s * (w / 2 + .03), .11, 0), (s * w / 2 * .97, .10, .05)], .011, 7, step=.03)


# --- on the table ----------------------------------------------------------------------------------------------------------------
@part
def piring(H, mat="Blue", n=8, r=.115):
    H.stack(mat, 0, 0, 0, n, r)


@part
def mangkuk(H, n=5, r=.080, mat="Motif"):
    """Bowls with the red cockerel flower, one in the other."""
    for i in range(n):
        H.lathe(mat, (0, i * .026, 0), [(0, 0), (0, r * .45), (.012, r * .48), (.03, r * .76), (.060, r), (.063, r * .98), (.056, r * .90), (.026, r * .64), (.016, 0)], 26)


@part
def tempat_sendok(H, mat="Blue", sticks=True):
    """A plastic basket with spoons, forks and chopsticks."""
    H.cup(mat, 0, 0, 0, .042, .054, .115, .003, 20)
    for i in range(20):
        a = i * np.pi / 10; H.rod("White", (.0435 * np.cos(a), .012, .0435 * np.sin(a)), (.0545 * np.cos(a), .108, .0545 * np.sin(a)), .0012, 3)
    H.sheaf("Steel", 0, .02, 0, 7, .15, .038, .030, .0024, "spoon")
    if sticks:
        H.sheaf(("Panel", "Pale"), 0, .02, 0, 10, .20, .034, .026, .0027)


@part
def gelas_plastik(H, n=14, r=.040, mat="Clear"):
    """A stack of plastic cups, upside down."""
    H.lathe(mat, (0, 0, 0), [(0, r + .003), (.004, r + .003), *[q for i in range(n) for q in ((.006 + i * .011, r), (.006 + i * .011 + .008, r * .985), (.006 + i * .011 + .0085, r + .002))], (.006 + n * .011 + .085, r * .74), (.006 + n * .011 + .087, 0)], 20)


@part
def gelas(H, fill="Tea", r=.036, h=.115):
    """A ribbed drinking glass."""
    H.lathe("Clear", (0, 0, 0), [(0, 0), (0, r * .78), (h, r), (h, r - .003), (.010, r * .72), (.010, 0)], 14)
    if fill:
        H.lathe(fill, (0, .011, 0), [(0, 0), (0, r * .71), (h * .68, r * .88), (h * .682, 0)], 14)


@part
def cangkir_blirik(H, r=.045, h=.085):
    """An enamel mug with green speckles."""
    if "Blirik" not in H.B.mats:
        n = 256; k = np.clip((noise(n, (5, 1), (2, .4), seed=6) - .15) * 4, 0, 1)[..., None]; H.M("Blirik", image=Image.fromarray((np.array((240, 242, 236)) * (1 - k) + np.array((88, 142, 104)) * k).astype(np.uint8)), rough=.25, coat=.5)
    H.lathe("Blirik", (0, 0, 0), [(0, 0), (0, r * .94), (.006, r), (h, r), (h, r - .003), (.006, r - .004), (.006, 0)], 24); H.lathe("Green", (0, h - .002, 0), [(0, r + .0008), (.003, r + .001), (.004, r - .003)], 24); H.bent("Green", [(r, h * .82, 0), (r + .024, h * .78, 0), (r + .026, h * .40, 0), (r, h * .26, 0)], .0042, 6, step=.015)


@part
def penyegel(H):
    """The machine that seals plastic cups with film: a roll on top, an arm at the side."""
    box = H.box; m = "SealBlue"
    if m not in H.B.mats:
        H.M(m, lin((112, 152, 190)), .45, .2)
    box(m, -.12, .12, 0, .035, -.14, .14); box(m, -.12, -.10, .035, .46, -.12, .10); box(m, .10, .12, .035, .46, -.12, .10); box(m, -.10, .10, .035, .40, -.12, -.10); box("Orange", -.10, .10, .24, .36, -.10, .10); box("Dark", -.075, .075, .275, .335, .10, .102); box("Black", -.10, .10, .055, .075, -.08, .16); H.lathe("Steel", (0, .075, .09), [(0, .055), (.010, .055), (.010, .040), (0, .040)], 26); H.lathe("Clear", (0, .035, .09), [(0, .028), (.052, .040)], 18)
    for x in (-.05, 0, .05):
        H.turned("Red" if x else "Green", (x, .295, .102), F, [(0, .009), (.006, .009), (.007, 0)], 12)
    H.turned("Clear", (-.085, .50, 0), R, [(0, 0), (0, .062), (.17, .062), (.17, 0)], 26); H.turned("Steel", (-.12, .50, 0), R, [(0, .012), (.24, .012)], 10)
    for x in (-.110, .100):
        H.turned("Orange", (x, .50, 0), R, [(0, 0), (0, .038), (.010, .038), (.010, 0)], 20); H.box(m, x, x + .010, .44, .52, -.018, .018)
    H.turned("Steel", (.12, .30, 0), R, [(0, .024), (.030, .024), (.031, 0)], 16); H.rod("Steel", (.138, .30, 0), (.138, .56, .10), .009, 8); H.lump("Black", (.138, .585, .11), .085, .019, 0, 1.2, 1, 1, 0)


@part
def kresek(H, s=1., rack=False, n=1):
    """A thin carrier bag standing open; rack: hanging from a wire stand."""
    for i in range(n):
        z0 = i * .012; w, d, h = .115 * s, .060 * s, .26 * s; t = np.linspace(0, 2 * np.pi, 25); f_a = lambda k, y, a: np.stack([w * k * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .5 * (1 + .05 * np.sin(5 * t + a)), 0 * t + y, z0 - d * k * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .5 * (1 + .10 * np.sin(4 * t + a))], 1)
        g = np.array([f_a(k, y * h, a) for k, y, a in ((.02, .0, 0), (.86, .005, 0), (1, .10, .5), (1.02, .35, 1.2), (.96, .62, 2.), (.98, .74, 2.4))]); H.put("Bag", turn_in(*skin(g)))
        for e in (-1, 1):                                        # the two handles
            for q in (-1, 1):
                a, b = np.array([e * w * .98, h * .72, z0 + q * d * .3]), np.array([e * w * .62, h * 1.12, z0 + q * d * .06]); u = np.array([w * .30, 0, 0]); H.quad("Bag", a - u * (e > 0), a + u * (e < 0), b + u * .5, b - u * .5, both=True)
    if rack:
        for e in (-1, 1):
            H.bent("Steel", [(e * .09, .0, .09), (e * .09, .0, -.09), (e * .09, .31 * s, -.09), (e * .075, .30 * s, .05)], .003, 5, step=.05)
        H.rod("Steel", (-.09, .0, -.09), (.09, .0, -.09), .003, 5); H.rod("Steel", (-.09, .31 * s, -.09), (.09, .31 * s, -.09), .003, 5)


@part
def botol_saus(H, mat="Chilisauce", cap="Red", label="White", s=1.):
    H.sauce(0, 0, 0, mat, label, cap, s)


@part
def botol_pencet(H, mat="Chilisauce", s=1.):
    """A squeeze bottle with a pointed top."""
    H.lathe(mat, (0, 0, 0), [(p * s, q * s) for p, q in ((0, 0), (0, .027), (.004, .029), (.055, .027), (.115, .029), (.130, .026), (.133, .022))], 18); H.lathe(mat, (0, .130 * s, 0), [(p * s, q * s) for p, q in ((0, .026), (.014, .026), (.022, .014), (.060, .0045), (.062, 0))], 16)


@part
def kotak_saus(H, mat="Blue"):
    """A plastic caddy with sauce, soy and vinegar."""
    H.tub(mat, 0, 0, 0, .30, .14, .075, .94, .004)
    for x, m, c, l in ((-.095, "Soy", "Red", "White"), (-.035, "Chilisauce", "Yellow", "Yellow"), (.030, "Chilisauce", "Green", "White"), (.092, "Mustard", "Red", "White")):
        with H.at(x, .005, H.r.uniform(-.02, .02)):
            H.botol_saus(m, c, l)


@part
def keranjang(H, fill="Cracker", r=.15, h=.09, lid=False, n=26):
    """A round plaited basket with something in it."""
    t = np.linspace(0, 2 * np.pi, 33); H.lathe("Rattan", (0, 0, 0), [(0, 0), (0, r * .72), (h * .5, r * .92), (h, r), (h, r - .008), (h * .5, r * .90), (.010, r * .70), (.010, 0)], 32)
    for y, q in ((h, r), (.006, r * .73)):
        H.bent("Bamboo", np.stack([q * np.cos(t), 0 * t + y, q * np.sin(t)], 1), .006, 6, step=.04)
    if fill:
        H.lathe(H.food(fill), (0, h * .55, 0), [(0, r * .88), (.03, r * .5), (.036, 0)], 24)
        for i in range(n):
            a = i * 2.4; u = r * .80 * np.sqrt((i + .5) / n); H.lump(fill, (u * np.cos(a), h * .55 + .045 * (1 - (u / r) ** 2) + .012, u * np.sin(a)), .062, .026, H.r.uniform(0, 3), H.r.uniform(-.5, .5), .45, i, .15)
    if lid:
        with H.at(r * .75, h + .055, -.02, roll=-38):
            H.lathe("Rattan", (0, 0, 0), [(0, r + .006), (.018, r + .004), (.050, r * .62), (.066, r * .18), (.068, 0)], 32); H.lathe("Rattan", (0, 0, 0), [(0, 0), (.064, r * .18), (.048, r * .60), (.0, r)][::-1], 32); H.bent("Bamboo", np.stack([(r + .006) * np.cos(t), 0 * t, (r + .006) * np.sin(t)], 1), .006, 6, step=.04); H.lathe("Bamboo", (0, .066, 0), [(0, .012), (.014, .014), (.020, 0)], 10)


@part
def tampah(H, what, r=.21):
    """A shallow plaited tray; what(H) puts things on it, their floor at y = .012."""
    H.keranjang(None, r, .035)
    with H.at(0, .012, 0):
        what(H)


@part
def nasi_kucing(H, n=11, r=.13):
    """Small parcels of rice folded in banana leaf, pyramids in a heap."""
    def one(x, y, z, a):
        with H.at(x, y, z, a):
            s = .042; k = [np.array([i * s, 0, j * s]) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; top = np.array([0, .072, 0])
            for i in range(4):
                H.quad("Banana", k[i], k[(i + 1) % 4], top + (k[(i + 1) % 4] - k[i]) * .04, top - (k[(i + 1) % 4] - k[i]) * .04, .1)
            o = np.array([0, .004, s + .0005]); H.quad("Paper", o + [-.022, .006, .0], o + [.022, .006, .0], o + [.004, .056, -.032], o + [-.004, .056, -.032], .1)
    for i in range(n):
        ring = i < 7; a = i * 2 * np.pi / 7 if ring else i * 2 * np.pi / 3; u = r * .68 if ring else r * .30; one(u * np.cos(a), 0 if ring else .050 if i < 10 else .10, u * np.sin(a), np.degrees(-a) + 90) if i < 10 else one(0, .095, 0, 20)


@part
def nampan(H, what="Bread", w=.27, d=.19, n=12):
    """A steel tray heaped with fried things."""
    H.tray(0, 0, 0, w, d, .034)
    for i in range(n):
        l = 0 if i < 8 else 1; x, z = ((i % 4 - 1.5) * w * .22, (i // 4 - .5) * d * .42) if l == 0 else ((i % 4 - 1.5) * w * .18, 0)
        if what in ("Tofu", "Butter"):
            H.soft(what, (x, .024 + l * .034, z), (.054, .034, .050), .006, .2)
        elif what == "Chilli":
            H.lump(what, (x, .018 + l * .012, z + H.r.uniform(-.03, .03)), .11, .008, H.r.uniform(-.6, .6), 0, 1, i, .05)
        else:
            H.lump(what, (x + H.r.normal(0, .006), .026 + l * .026, z), .085, .034, H.r.uniform(0, 3), H.r.uniform(-.2, .2), .42, i, .14)


@part
def wadah(H, fill="Scallion", w=.15, d=.11, h=.075, mat="Clear", lid=None):
    """A food tub with something chopped in it."""
    H.tub(mat, 0, 0, 0, w, d, h, .86, .0025, lid=lid); H.box(fill, -w * .42, w * .42, .004, h * .62, -d * .42, d * .42, .2, skip="d"); H.mound(fill, 0, 0, h * .58, w * .90, d * .90, h * .28, .15, int(H.r.integers(1e6)))


@part
def mangkuk_baja(H, r=.12, h=.085, fill="Meat", whisk=False):
    """A steel mixing bowl."""
    H.lathe("Steel", (0, 0, 0), [(0, 0), (0, r * .42), (h * .25, r * .74), (h * .6, r * .93), (h, r), (h + .002, r + .005), (h, r - .002), (h * .6, r * .90), (h * .25, r * .70), (.004, r * .38), (.004, 0)], 34)
    if fill in ("Batter", "Milk", "Water", "Soy"):
        H.lathe(fill, (0, h * .62, 0), [(-.001, r * .90), (0, r * .90), (.0005, 0)], 32)
    elif fill:
        H.lathe(fill, (0, h * .45, 0), [(0, r * .86), (h * .42, r * .78), (h * .72, r * .4), (h * .80, 0)], 24)
    if whisk:
        with H.at(r * .15, h * .55, 0, 0, roll=-38):
            for a in np.arange(5) * np.pi / 5:
                t = np.linspace(-1, 1, 11); w = .030 * np.cos(t * np.pi / 2) ** .8 * np.sign(t); H.bent("Steel", np.stack([np.cos(a) * .028 * np.sin(np.pi * (t + 1)), .085 - .085 * np.cos(t * np.pi / 2) ** .7, np.sin(a) * .028 * np.sin(np.pi * (t + 1))], 1), .0010, 3, step=.02)
            H.rod("Steel", (0, .08, 0), (0, .20, 0), .009, 9)


@part
def kaleng(H, key="kaleng", words=("SUSU", "KENTAL"), a=(238, 240, 240), b=(40, 96, 170), r=.037, h=.080, lid="Tin"):
    """A tin with our own label running round it."""
    def draw():
        im = Image.new("RGB", (640, 256), a); q = ImageDraw.Draw(im); q.rectangle((0, 168, 640, 256), fill=b); q.rectangle((0, 0, 640, 22), fill=b)
        for x in (160, 480):
            q.ellipse((x - 92, 34, x + 92, 218), fill=b); q.ellipse((x - 82, 44, x + 82, 208), fill=a); [q.text((x, 100 + 46 * i), t, (196, 40, 44) if i else b, f_(min(46, int(230 / max(3, len(t))))), "mm") for i, t in enumerate(words)]
        return im
    m = f"Label {key}"
    if m not in H.B.mats:
        H.M(m, image=draw(), rough=.4)
    t = np.linspace(0, 2 * np.pi, 25); g = np.array([np.stack([r * np.sin(t), 0 * t + y, r * np.cos(t)], 1) for y in (.004, h - .004)]); p, tr, n, uv = skin(g); u = np.tile(t / (2 * np.pi), 2); H.put(m, turn_in(p, tr, n, np.stack([u, np.repeat([0., 1.], 25)], 1)) if len(p) == 50 else turn_in(p, tr, n, uv))
    for y in (0, h - .006):
        H.lathe("Tin", (0, y, 0), [(0, 0), (0, r + .0015), (.006, r + .0015), (.006, r - .002), (.004, 0)], 24)


@part
def toples(H, fill="Cracker", r=.055, h=.16, lid="Tin", knob=False):
    """A glass jar with a screw lid."""
    H.lathe("Clear", (0, 0, 0), [(0, 0), (0, r * .94), (.008, r), (h * .82, r), (h * .90, r * .80), (h * .92, r * .80)], 24)
    if fill in ("Cracker", "Ginger", "Bread", "Coin"):
        n = int(26 * (r / .055) ** 1); y = .012; i = 0; q = "Brass" if fill == "Coin" else fill
        while y < h * .72:
            for k in range(5):
                a = i * 2.4; u = r * (.62 if k else .1); H.lump(q, (u * np.cos(a), y, u * np.sin(a)), r * .72, r * .30, H.r.uniform(0, 3), H.r.uniform(-.7, .7), .4, i % 9, .12) if fill != "Coin" else H.turned("Brass" if i % 3 else "Steel", (u * np.cos(a), y, u * np.sin(a)), (np.sin(a) * .5, 1, .4), [(-.001, 0), (-.001, .012), (.001, .012), (.001, 0)], 12); i += 1
            y += r * .42 if fill != "Coin" else .012
    elif fill:
        H.lathe(H.food(fill), (0, .006, 0), [(0, 0), (0, r * .93), (h * .64, r * .93), (h * .66, r * .5), (h * .655, 0)], 22)
    H.lathe(lid, (0, h * .90, 0), [(0, 0), (0, r * .86), (.022, r * .86), (.025, r * .78), (.0255, 0)], 24)
    if knob:
        H.lathe(lid, (0, h * .90 + .024, 0), [(0, .014), (.010, .010), (.018, .015), (.024, 0)], 14)


@part
def telur(H, trays=2, w=5):
    """Eggs on pulp trays, one tray on the other."""
    p = .046; s = p * w / 2 + .010
    for k in range(trays):
        y = k * .052; H.box("EggTray", -s, s, y, y + .010, -s, s)
        for i in range(w + 1):
            for j in range(w + 1):
                H.lathe("EggTray", ((i - w / 2) * p, y + .008, (j - w / 2) * p), [(0, .016), (.022, .007), (.024, 0)], 7) if k == trays - 1 or i in (0, w) or j in (0, w) else None
        for i in range(w):
            for j in range(w):
                if k == trays - 1 or i in (0, w - 1) or j in (0, w - 1):
                    q = H.r.uniform(.97, 1.03); H.lathe("Egg" if H.r.random() < .8 else "Cream", ((i - (w - 1) / 2) * p, y + .010, (j - (w - 1) / 2) * p), [(a * q, b * q) for a, b in ((0, 0), (.004, .010), (.018, .0205), (.032, .0195), (.046, .012), (.052, .004), (.0525, 0))], 11)


@part
def talenan(H, w=.34, d=.22, t=.022, knife=True, round_=0, food=None):
    """A cutting board; round_: the radius of a slice of tree trunk instead."""
    if round_:
        H.lathe("Board", (0, 0, 0), [(0, 0), (0, round_), (t - .004, round_), (t, round_ - .004)], 34); H.lathe("Oak", (0, t, 0), [(0, round_ - .004), (.0005, 0)], 34); t += .001
    else:
        H.solid("Oak", rect(-w / 2, -d / 2, w / 2, d / 2).buffer(-.02).buffer(.02), (0, 0, 0), R, B, t, back=True, tex=.42)
    if knife:
        with H.at(0, t, 0, 24):
            H.golok()
    if food:
        for i in range(6):
            H.lump(food, (-.07 + i * .028, t + .010, .045), .05, .014, 1.2, 0, .8, i, .1)


@part
def golok(H, l=.18, w=.075):
    """A cleaver lying flat, its handle along -x."""
    H.solid("Steel", Polygon([(0, w * .5), (l, w * .5), (l + .006, w * .3), (l, -w * .5), (.01, -w * .5), (0, w * .1)]), (-.03, .001, 0), R, B, .0025, back=True); H.plank(-.155, -.03, 0, .022, -w * .5, -w * .5 + .028, "x", "Teak", .006)
    for x in (-.13, -.09, -.05):
        H.lathe("Steel", (x, .0215, -w * .5 + .014), [(0, .003), (.001, 0)], 8)


@part
def pisau(H, l=.17, mat="Teak"):
    """A kitchen knife lying flat."""
    H.solid("Steel", Polygon([(0, .012), (l * .7, .014), (l, -.004), (l * .75, -.016), (0, -.018)]), (0, .002, 0), R, B, .0015, back=True); H.plank(-.10, .003, 0, .016, -.010, .014, "x", mat, .005)


@part
def cobek(H, r=.12, fill="Chilli", pestle=True):
    """A stone mortar with sambal, the pestle across it."""
    H.M("Stone", image=image((104, 104, 104), noise(256, (2, .13), (20, .05), seed=2)), rough=.95) if "Stone" not in H.B.mats else None
    H.lathe("Stone", (0, 0, 0), [(0, 0), (0, r * .55), (.012, r * .58), (.030, r * .92), (.048, r), (.052, r * .96), (.036, r * .82), (.022, r * .5), (.018, 0)], 30)
    if fill:
        H.lathe("Chilisauce" if fill == "Chilli" else H.food(fill), (0, .024, 0), [(0, r * .70), (.010, r * .5), (.012, 0)], 20)
        for i in range(8):
            a = i * 2.4; H.lump("Chilli" if i % 3 else "Scallion", (r * .4 * np.cos(a), .036, r * .4 * np.sin(a)), .030, .005, a, 0, 1, i, .1)
    if pestle:
        with H.at(r * .25, .052, 0, 20, roll=-62):
            H.lathe("Wood", (0, 0, 0), [(0, 0), (.004, .018), (.022, .021), (.05, .015), (.13, .011), (.15, .013), (.155, 0)], 14)


@part
def ulekan_daun(H, n=8, l=.30):
    """Banana leaves cut to size, in a pile."""
    for i in range(n):
        with H.at(0, .001 + i * .003, 0, H.r.uniform(-9, 9)):
            H.solid("Banana", rect(-l / 2, -l * .32, l / 2, l * .32).buffer(-.03).buffer(.03), (0, 0, 0), R, B, .0015, back=True); H.rod("Lime", (-l / 2, .002, 0), (l / 2, .002, 0), .0022, 4)


@part
def lontong(H, n=9):
    """Rice rolls in leaf, tied in a bunch that hangs from the origin."""
    for i in range(n):
        a = i * 2.4; u = .055 * np.sqrt((i + .5) / n); H.rod("String", (0, 0, 0), (u * np.cos(a), -.10, u * np.sin(a)), .0012, 3)
        with H.at(u * np.cos(a) * 1.2, -.10 - (i % 3) * .03, u * np.sin(a) * 1.2, H.r.uniform(0, 180), roll=H.r.uniform(-14, 14)):
            H.lathe("Banana", (0, -.15, 0), [(0, 0), (.003, .010), (.012, .020), (.135, .020), (.147, .010), (.150, 0)], 12)


@part
def ketupat(H, n=6):
    """Woven rice cakes in a bunch that hangs from the origin."""
    if "Janur" not in H.B.mats:
        H.M("Janur", image=weave((176, 192, 88), cells=6, dark=.4), rough=.55)
    for i in range(n):
        a = i * 2.4; u = .07 * np.sqrt((i + .5) / n); y = -.14 - .055 * (i % 3); H.rod("Lime", (0, 0, 0), (u * np.cos(a), y + .055, u * np.sin(a)), .0014, 3); c = np.array([u * np.cos(a), y, u * np.sin(a)]); s = .052; d = np.array([np.cos(a), 0, np.sin(a)]); e = np.array([-np.sin(a), 0, np.cos(a)]); k = [c + e * s, c + np.array(UP) * s, c - e * s, c - np.array(UP) * s]
        for f_o in (c + d * .026, c - d * .026):
            for j in range(4):
                H.quad("Janur", k[j], k[(j + 1) % 4], f_o, f_o, .05, both=True)


# --- drinks and ice --------------------------------------------------------------------------------------------------------------------
@part
def termos(H, h=.34, mat="Chrome", r=.055):
    """A vacuum flask with a handle at its side."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, r), (h * .70, r), (h * .76, r * .82), (h * .78, r * .80)], 26); H.lathe("Dark", (0, 0, 0), [(0, 0), (0, r + .002), (.02, r + .002), (.021, r)], 26); H.lathe("Dark", (0, h * .78, 0), [(0, r * .82), (.012, r * .82), (.014, r * .70)], 26); H.lathe(mat, (0, h * .80, 0), [(0, r * .72), (h * .17, r * .66), (h * .19, r * .55), (h * .20, 0)], 24)
    H.bent("Black", [(r, h * .70, 0), (r + .034, h * .68, 0), (r + .036, h * .34, 0), (r, h * .30, 0)], .008, 7, step=.03)


@part
def dispenser(H, fill="Tea", r=.095, h=.34, mat="Clear"):
    """A drinks barrel on legs with a tap."""
    H.lathe("Dark", (0, .06, 0), [(0, 0), (0, r + .006), (.025, r + .006), (.025, 0)], 26); H.legs("Dark", .13, .13, .06, .006, .01); H.lathe(mat, (0, .085, 0), [(0, r), (h, r)], 28); H.lathe("Dark", (0, .085 + h, 0), [(0, r + .006), (.022, r + .004), (.036, r * .5), (.050, .02), (.060, .02), (.062, 0)], 28)
    if mat == "Clear":
        H.lathe(fill, (0, .086, 0), [(0, 0), (0, r - .004), (h * .78, r - .004), (h * .781, 0)], 26)
    H.turned("Chrome", (0, .115, r), F, [(0, .012), (.05, .012), (.051, 0)], 12); H.rod("Chrome", (0, .115, r + .040), (0, .085, r + .044), .009, 8); H.rod("Black", (0, .12, r + .035), (0, .155, r + .045), .006, 6)


@part
def es_buah(H, r=.105, h=.30):
    """Fruit ice in a tall glass tub with a ladle."""
    H.lathe("Red", (0, 0, 0), [(0, 0), (0, r + .004), (.040, r + .004), (.041, 0)], 30); H.lathe("Clear", (0, .04, 0), [(0, r), (h, r), (h, r - .004), (0, r - .004)], 32); H.lathe("Water", (0, .042, 0), [(0, 0), (0, r - .006), (h * .80, r - .006), (h * .801, 0)], 30); H.lathe("Red", (0, .04 + h, 0), [(-.012, r + .003), (.004, r + .003), (.004, r - .003)], 30)
    for i in range(46):
        a = i * 2.4; u = (r - .022) * np.sqrt(H.r.uniform(.1, 1)); y = .055 + H.r.uniform(0, h * .72); m = ("Tomato", "Lime", "Mustard", "Pink", "Ice", "Milk")[i % 6]; H.lump(m, (u * np.cos(a), y, u * np.sin(a)), .034, .012, a, H.r.uniform(-1, 1), .8, i, .06)
    with H.at(.01, .24, 0, 25, roll=-10):
        H.rod("Steel", (0, 0, 0), (0, .24, 0), .005, 6); H.bent("Steel", [(0, .24, 0), (.01, .262, 0), (.03, .262, 0), (.035, .245, 0)], .005, 6, step=.015); H.lathe("Steel", (-.03, -.03, 0), [(0, 0), (.003, .02), (.03, .035), (.031, .033), (.006, .018), (.005, 0)], 18)


@part
def serut_es(H):
    """The blue cast-iron ice shaver with its big wheel."""
    if "Shaver" not in H.B.mats:
        H.M("Shaver", lin((66, 104, 136)), .45, .3)
    m = "Shaver"
    for x in (-.085, .085):
        for z in (-1, 1):
            H.bent(m, [(x, .0, z * .10), (x, .05, z * .075), (x, .24, z * .055), (x, .42, z * .030), (x, .47, 0)], .011, 6, step=.05)
        for y0, y1 in ((.05, .15), (.15, .25), (.25, .35)):
            H.rod(m, (x, y0, -.07), (x, y1, .055), .005, 5); H.rod(m, (x, y0, .07), (x, y1, -.055), .005, 5)
    H.lathe(m, (0, .235, 0), [(0, .03), (0, .105), (.014, .105), (.014, .03)], 28); H.box(m, -.10, .10, .455, .485, -.030, .030); H.lathe("Steel", (0, .33, 0), [(0, .010), (.24, .010), (.24, .024), (.255, .024), (.256, 0)], 12); H.lathe("Steel", (0, .33, 0), [(0, 0), (0, .055), (.010, .055), (.011, 0)], 22)
    H.lathe("Ice", (0, .25, 0), [(0, 0), (0, .058), (.075, .062), (.08, 0)], 9); H.lathe("White", (0, .02, 0), [(0, 0), (0, .03), (.04, .070), (.041, .066), (.006, .025), (.006, 0)], 22); H.lathe("Foam", (0, .035, 0), [(0, .045), (.03, .060), (.06, .042), (.085, .012), (.088, 0)], 16); H.box(m, -.10, .10, .0, .018, -.09, .09)
    c = np.array([.13, .40, 0]); t = np.linspace(0, 2 * np.pi, 27); H.bent(m, np.stack([0 * t + c[0], c[1] + .095 * np.sin(t), .095 * np.cos(t)], 1), .009, 7, step=.03); [H.rod(m, c, c + [0, .092 * np.sin(a), .092 * np.cos(a)], .006, 5) for a in np.arange(5) * 1.2566]; H.rod("Steel", (.02, .40, 0), (.145, .40, 0), .010, 8); H.rod("Wood", (.135, .47, .055), (.20, .47, .055), .011, 9)


@part
def boks_es(H, w=.44, d=.27, h=.25, mat="Red", open_=62, ice=True):
    """A cool box full of ice cubes; open_: how far its lid stands open."""
    H.soft(mat, (0, h / 2, 0), (w, h, d), .02, .5); H.box("White", -w / 2 - .004, w / 2 + .004, h - .045, h, -d / 2 - .004, d / 2 + .004); H.box("LightGrey", -w / 2 + .02, w / 2 - .02, h, h + .002, -d / 2 + .02, d / 2 - .02)
    if ice and open_:
        for i in range(64):
            H.lump("Ice", ((i % 11 - 5) * .036 + H.r.normal(0, .005), h + .010 + (i // 55) * .02 + H.r.uniform(0, .012), (i // 11 % 5 - 2) * .042 + H.r.normal(0, .005)), .040, .019, H.r.uniform(0, 3), H.r.uniform(0, 1), .9, i, .03)
    with H.at(0, h + .002, -d / 2, pitch=-open_):
        H.box("White", -w / 2 - .004, w / 2 + .004, 0, .014, .0, d + .004); H.soft(mat, (0, .036, d / 2), (w + .006, .050, d + .006), .014, .5)
    for s in (-1, 1):
        H.bent("White", [(s * w / 2, h * .62, -.07), (s * (w / 2 + .028), h * .60, -.07), (s * (w / 2 + .028), h * .60, .07), (s * w / 2, h * .62, .07)], .008, 6, step=.04)


@part
def ember_es(H, mat="Blue", r=.105, h=.19, scoop=True):
    """A pail of ice with a scoop."""
    H.cup(mat, 0, 0, 0, r * .76, r, h, .004, 28); t = np.linspace(.15, np.pi - .15, 13); H.bent("Steel", np.stack([(r + .003) * np.cos(t), h * .92 - .10 * np.sin(t) * .6, (r + .003) * np.sin(t)], 1), .003, 5, step=.03)
    for i in range(26):
        a = i * 2.4; u = (r - .02) * np.sqrt((i + .5) / 26); H.lump("Ice", (u * np.cos(a), h * .84 + H.r.uniform(0, .02), u * np.sin(a)), .042, .019, a, H.r.uniform(0, 1), .9, i, .03)
    if scoop:
        with H.at(.02, h * .92, 0, 20, roll=-50):
            H.lathe("Steel", (0, -.02, 0), [(0, 0), (.004, .024), (.07, .028)], 14); H.rod("Steel", (0, .05, .025), (0, .16, .025), .007, 7)


@part
def sekop_es(H):
    """An ice scoop lying down with a few chips in it."""
    t = np.linspace(np.pi, 2 * np.pi, 9); g = np.array([np.stack([0 * t + x, .036 + .036 * np.sin(t) * 1., .036 * np.cos(t)], 1) for x in (0, .05, .11)]); g[-1][:, 0] -= .03 * (1 + np.sin(np.linspace(np.pi, 2 * np.pi, 9))) * 0; H.put("Steel", turn_in(*skin(g, False, True))); H.bent("Steel", [(0, .02, 0), (-.03, .03, 0), (-.12, .032, 0)], .007, 7, step=.03); [H.lump("Ice", (.03 + i * .018, .022 + (i % 2) * .008, (i % 3 - 1) * .014), .03, .012, i, .4, .8, i, .05) for i in range(6)]


@part
def gelas_takar(H, r=.055, h=.15):
    H.lathe("Clear", (0, 0, 0), [(0, 0), (0, r * .82), (h, r), (h, r - .003), (.006, r * .78), (.006, 0)], 26); H.bent("Clear", [(-r * .92, h * .88, 0), (-r - .035, h * .84, 0), (-r - .032, h * .32, 0), (-r * .85, h * .26, 0)], .006, 6, step=.02)
    for i in range(6):
        y = .03 + i * .018; q = r * (.82 + .18 * y / h) + .0008; H.box("Red", -.012 - .006 * (i % 2), .012, y, y + .0018, q - .002, q + .0006)


@part
def botol_sirup(H, mat="Chilisauce", s=1.):
    """A glass bottle of syrup with a small label."""
    H.lathe(mat, (0, 0, 0), [(p * s, q * s) for p, q in ((0, 0), (0, .027), (.004, .030), (.115, .030), (.145, .018), (.180, .011), (.205, .011))], 18); H.lathe("Cap", (0, .205 * s, 0), [(0, .0125 * s), (.014 * s, .0125 * s), (.0145 * s, 0)], 12); H.lathe("Cream", (0, .035 * s, 0), [(0, .0304 * s), (.055 * s, .0306 * s)], 18)


@part
def krat_botol(H, mat="Red", fill="Cola", stack=1, n=(4, 3), words="SEGERA"):
    """Bottle crates one on the other, the top one full."""
    a, b = n; p = .078; w, d, h = a * p + .03, b * p + .03, .20
    for k in range(stack):
        m = mat if isinstance(mat, str) else mat[k % len(mat)]; y = k * (h + .005)
        for x0, x1, z0, z1 in ((-w / 2, w / 2, d / 2 - .012, d / 2), (-w / 2, w / 2, -d / 2, -d / 2 + .012), (-w / 2, -w / 2 + .012, -d / 2, d / 2), (w / 2 - .012, w / 2, -d / 2, d / 2)):
            for y0, y1 in ((0, .035), (.075, .135), (.172, h)):
                H.box(m, x0, x1, y + y0, y + y1, z0, z1)
        for x in (-1, 1):
            for z in (-1, 1):
                H.box(m, x * (w / 2 - .012) - .014, x * (w / 2 - .012) + .014, y, y + h, z * (d / 2 - .012) - .014, z * (d / 2 - .012) + .014)
        H.box(m, -w / 2, w / 2, y, y + .010, -d / 2, d / 2)
        for s, o in ((1, R), (-1, L)):
            H.solid("White", word(words, .036, BLACK, (0, 0), .5), (0, y + .088, s * d / 2), o, UP, .0015)
        for i in range(a):
            for j in range(b):
                if k == stack - 1 or i in (0, a - 1) or j in (0, b - 1):
                    H.lathe(fill, ((i - (a - 1) / 2) * p, y + .012, (j - (b - 1) / 2) * p), [(0, .028), (.11, .029), (.150, .015), (.225, .011)], 10); H.lathe("Cap", ((i - (a - 1) / 2) * p, y + .235, (j - (b - 1) / 2) * p), [(0, .013), (.010, .012), (.011, 0)], 8) if k == stack - 1 else None


@part
def galon(H, h=.48, r=.135):
    """A big blue water bottle."""
    q = [(0, 0), (0, r * .90), (.02, r), *[p for i in range(4) for p in ((h * (.10 + .16 * i), r), (h * (.13 + .16 * i), r * .955), (h * (.16 + .16 * i), r))], (h * .76, r), (h * .88, r * .55), (h * .92, r * .24), (h * .97, r * .22)]; H.lathe("WaterBlue", (0, 0, 0), q, 28); H.lathe("Navy", (0, h * .95, 0), [(0, r * .26), (h * .05, r * .26), (h * .052, 0)], 16)
