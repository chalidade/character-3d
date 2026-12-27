"""Vegetable stall of a traditional market: a worn concrete table with crates and baskets, a scale on its shelf and the roof truss above. .0047 m to a pixel of the front view."""
import sys
from sayur import *

H = Stall(); M, box = H.M, H.box
M("Concrete", image=stained((170, 167, 160), 4, amount=1.1), rough=.95); M("Old", image=stained((186, 180, 168), 9, amount=1.3, dirt=(120, 92, 62)), rough=.95); M("Wood", image=wood((158, 112, 66)), rough=.75); M("Iron", (.15, .16, .175), .55, .6); M("Red", (.50, .035, .03), .35, coat=.4); M("Brass", (.62, .44, .15), .3, .9, double=True); M("White", (.82, .82, .80), .4); M("Dark", (.03, .03, .03), .5)
M("Bag", (.86, .88, .92), .35, alpha=.62, double=True); M("BagRed", (.80, .20, .18), .35, alpha=.66, double=True); M("Card", (.80, .66, .50), .9)
W, D, T = 1.65, .98, .86                                          # half width, half depth, height of the table

box("Concrete", -W - .03, W + .03, 0, .11, -D - .03, D + .03, 3., .5); box("Old", -W + .03, W - .03, .11, T - .11, -D + .03, D - .03, 2.2, .5, skip="td"); box("Concrete", -W - .03, W + .05, T - .11, T, -D - .03, D + .05, 3., .5)
H.block(-W - .03, W + .05, -D - .03, D + .05, T + .3)
for sx in (-1, 1):                                                  # posts of the hall behind the table, and the truss they carry
    x, z = sx * (W - .02), -D - .02; box("Concrete", x - .15, x + .15, 0, T + .06, z - .15, z + .15, 3.); box("Iron", x - .075, x + .075, T + .06, 3.05, z - .075, z + .075); H.block(x - .15, x + .15, z - .15, z + .15, 3)
    for k in (-1, 1):
        box("Iron", x - .085, x + .085, T + .06, 3.05, z + k * .078 - .008, z + k * .078 + .008)
z = -D - .02; x0, x1 = -W - .75, W + .75
for y in (2.60, 2.98):
    box("Iron", x0, x1, y - .03, y + .03, z - .035, z + .035)
k = 14
for i in range(k):
    a, b = x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k; H.rod("Iron", (a, 2.60 if i % 2 else 2.98, z), (b, 2.98 if i % 2 else 2.60, z), .016, 6); box("Iron", b - .014, b + .014, 2.60, 2.98, z - .014, z + .014, skip="td")
x = -W + .02; box("Iron", x - .03, x + .03, 2.24, 2.30, z + .07, z + .85); H.rod("Iron", (x, 1.96, z + .08), (x, 2.25, z + .42), .016, 6); hz = z + .74      # the arm with its hook
H.rod("Iron", (x, 2.24, hz), (x, 2.16, hz), .008, 6); t = np.linspace(-.5, .80, 14) * np.pi; H.bent("Iron", np.vstack([[x, 2.17, hz], [x, 2.09, hz], np.stack([0 * t + x, 2.03 - .045 * np.sin(t + np.pi / 2) * 1, hz + .045 * np.cos(t + np.pi / 2)], 1)[2:]]), .008, 6)

# --- the vegetables: three rows, each lower than the one behind it ------------------------------------------------------------------
z = -.62
for a, b, h in ((-W + .06, 1.62, .20),):
    H.plank(a, b, T, T + h * .5, z - .24, z + .24, "x", "Wood", .006); H.plank(a, b, T + h * .5, T + h, z - .24, z + .24, "x", "Wood", .006)
y = T + .20; q = H.crate("CrateMint", -1.27, z, y, .62, .44, .25); H.heap("cabbage", -1.27, z, q - .10, .54, .38, 3)
q = H.crate("CrateBlue", -.62, z, y, .60, .42, .23); H.heap("squash", -.62, z + .02, q - .05, .52, .3, 3, yaw=np.pi, pitch=-.25)
q = H.slats(.02, z, y, .56, .42, .17); H.heap("potato", .02, z, q - .05, .48, .34, 4)
q = H.basket(.64, z, y, .28, .23); H.heap("spinach", .64, z + .02, q - .05, .40, .34, 4, yaw=np.pi, pitch=-.5, jitter=.6)
q = H.crate("CrateBlue", 1.27, z, y, .56, .42, .20); H.heap("curd", 1.27, z, q - .06, .48, .36, 3, pitch=-1.2)
z = .02; y = T + .09; H.plank(-W + .06, 1.62, T, y, z - .33, z + .30, "x", "Wood", .006)
q = H.slats(-1.28, z, y, .58, .42, .14); H.heap("yam", -1.28, z, q - .04, .50, .34, 3)
q = H.slats(-.64, z, y, .56, .42, .14); H.heap("tomato", -.64, z, q - .05, .48, .34, 3)
q = H.slats(-.04, z, y, .56, .42, .13); H.heap("chili", -.04, z, q - .04, .48, .32, 7, jitter=2.2)
q = H.slats(.58, z, y, .60, .42, .12); H.bundle(.58, q - .04, z, np.pi / 2, .52, 70, spread=.20)
q = H.basket(1.25, z, y, .31, .10, .8); H.heap("greens", 1.33, z, q - .03, .34, .30, 2, yaw=np.pi - .3, pitch=-.55); H.piece("curd", (1.10, q + .06, z + .12), 0, -1.0, 1.05); H.piece("curd", (1.12, q + .05, z - .08), 1, -1.1)
z = .64; y = T
q = H.crate("CrateWhite", -1.28, z, y, .60, .42, .16); H.heap("carrot", -1.28, z + .03, q - .03, .50, .22, 3, yaw=np.pi, pitch=-.45, s=1.25, jitter=.25)
q = H.slats(-.64, z, y, .56, .42, .13); H.heap("orange", -.64, z, q - .04, .48, .34, 3)
q = H.basket(.0, z, y, .31, .11, .8); H.heap("chili", .0, z, q - .03, .40, .38, 7, jitter=2.4)
H.bundle(.48, y + .02, z + .13, 0, .62, 60, drop=.17, spread=.16)
q = H.slats(.93, z, y, .46, .40, .13); H.heap("cucumber", .93, z, q - .035, .40, .22, 3, yaw=np.pi, pitch=-.12)
q = H.basket(1.38, z, y, .27, .12, .8); H.heap("greens", 1.38, z + .06, q - .04, .36, .26, 2, yaw=np.pi, pitch=-.60)
for x, z_, y_ in ((-.60, -.52, T + .62), (.05, -.50, T + .54)):       # price cards on sticks
    H.rod("Slat", (x, y_ - .24, z_), (x, y_, z_), .005, 5); H.sheet("Card", rect(-.085, 0, .085, .11), (x, y_ - .02, z_ + .008), R, UP); H.sheet("Card", rect(-.085, 0, .085, .11), (x, y_ - .02, z_ - .002), L, UP)
f_ = ImageFont.truetype(BOLD, 74)
for i, (x, z_, y_, t) in enumerate(((-.60, -.52, T + .62, "5 rb"), (.05, -.50, T + .54, "14 rb"))):
    H.sheet("Dark", word(t, .036, BOLD, (0, .037), .5), (x, y_ - .02, z_ + .010), R, UP)

# --- the scale on its shelf, left of the table ----------------------------------------------------------------------------------------
sx, sz, sy = -W - .27, .10, T - .06; H.plank(sx - .23, -W, sy - .035, sy, sz - .42, sz + .42, "z", "Wood", .004); H.block(sx - .23, -W, sz - .42, sz + .42, T + .5)
for z_ in (sz - .30, sz + .30):
    box("Iron", -W - .02, -W, sy - .40, sy - .035, z_ - .02, z_ + .02); box("Iron", sx - .16, -W, sy - .055, sy - .035, z_ - .02, z_ + .02); H.rod("Iron", (-W - .012, sy - .36, z_), (sx - .10, sy - .05, z_), .012, 6)
z_ = sz + .06; x = sx - .01; box("Red", x - .13, x + .13, sy, sy + .025, z_ - .12, z_ + .12)
g = np.array([[(x + a * k, y_, z_ + b * k * .85) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))] for y_, k in ((sy + .025, .12), (sy + .10, .105), (sy + .27, .085))])
for i in range(2):
    for j in range(4):
        H.quad("Red", g[i, j + 1], g[i, j], g[i + 1, j], g[i + 1, j + 1])
H.quad("Red", *g[2, [3, 2, 1, 0]]); yc = sy + .155; sl = np.arctan2(.030, .17); up = np.array([0, np.cos(sl), -np.sin(sl)]); c = np.array([x, yc, z_ + .0925]); nn = np.array([0, np.sin(sl), np.cos(sl)])
H.turned("Red", c, nn, [(0, .088), (.012, .088), (.014, .078), (.010, .076)], 32); H.sheet("White", Point(0, 0).buffer(.077, 24), c + nn * .008, R, up)
for i in range(20):
    a = 2 * np.pi * i / 20; H.sheet("Dark", affinity.rotate(rect(-.0015, .058 if i % 5 else .052, .0015, .071), np.degrees(a), origin=(0, 0)), c + nn * .009, R, up)
H.sheet("Red", affinity.rotate(Polygon([(-.004, -.015), (.004, -.015), (.001, .060), (-.001, .060)]), 24, origin=(0, 0)), c + nn * .010, R, up); H.turned("Dark", c + nn * .009, nn, [(0, .007), (.004, .006), (.005, 0)], 12)
box("Red", x - .045, x + .045, sy + .27, sy + .30, z_ - .045, z_ + .045)
for k in (-1, 1):
    H.rod("Red", (x + k * .035, sy + .29, z_), (x + k * .07, sy + .355, z_), .008, 6)
H.lathe("Brass", (x, sy + .335, z_), [(0, 0), (.002, .06), (.02, .115), (.05, .155), (.085, .172), (.088, .178), (.092, .176), (.088, .168), (.055, .148), (.026, .108), (.010, .05), (.008, 0)], 36)
for x_, z_2, s in ((sx + .13, sz - .19, 1.), (sx + .03, sz - .29, .72), (sx + .16, sz - .32, .55)):
    H.lathe("Brass", (x_, sy, z_2), [(0, 0), (0, .034 * s), (.065 * s, .034 * s), (.072 * s, .026 * s), (.076 * s, .012 * s), (.086 * s, .012 * s), (.092 * s, .018 * s), (.102 * s, .018 * s), (.106 * s, 0)], 16)

# --- around the table -------------------------------------------------------------------------------------------------------------------
q = H.slats(-W - .24, .78, 0, .40, .40, .27); H.heap("potato", -W - .24, .78, q - .05, .33, .33, 3); H.block(-W - .45, -W, .57, .99, .3)
bz = D + .20; H.plank(.80, 1.42, .20, .235, bz - .13, bz + .13, "x", "Wood", .004)                     # low bench
for x_ in (.83, 1.36):
    H.plank(x_, x_ + .03, 0, .20, bz - .11, bz + .11, "y", "Wood", .003)
H.plank(.86, 1.36, .10, .15, bz - .012, bz + .012, "x", "Wood", .003); H.block(.80, 1.42, bz - .13, bz + .13, .25)
zf = D + .05
for x_, m, s_ in ((-1.50, "Bag", 1.05), (.98, "Bag", .95), (1.17, "BagRed", 1.15)):
    H.rod("Iron", (x_, T - .05, zf), (x_, T - .05, zf + .04), .006, 6); H.bag(x_, T - .05, zf + .05, m, s_)
x_ = 1.52; H.rod("Iron", (x_, T - .05, zf), (x_, T - .05, zf + .05), .006, 6); H.basket(x_, zf + .17, T - .54, .165, .25, .72)
for k in (-1, 1):
    H.rod("Rim", (x_, T - .05, zf + .05), (x_ + k * .15, T - .29, zf + .14), .005, 5)

# banners: our own shop's advertising, creased at the eyelets
W_, H_ = 1400, 420; im = Image.new("RGB", (W_, H_), (214, 34, 30)); d = ImageDraw.Draw(im); d.polygon([(560, 0), (W_, 0), (W_, 250), (900, H_), (420, H_)], fill=(250, 200, 30)); d.polygon([(1130, 0), (W_, 0), (W_, H_), (1010, H_)], fill=(206, 30, 28)); d.polygon([(0, 330), (420, H_), (0, H_)], fill=(24, 128, 74)); d.polygon([(1290, H_), (W_, 300), (W_, H_)], fill=(24, 128, 74))
ft = lambda s, b=BLACK: ImageFont.truetype(b, s); d.text((44, 60), "SAYUR SEGAR", (255, 255, 255), ft(76)); d.text((46, 150), "Bu Tarmi", (255, 216, 60), ft(98)); d.text((48, 268), "Pasar Lama, los 12", (255, 255, 255), ft(38, BOLD)); d.text((800, 116), "PETIK SUBUH", (180, 24, 24), ft(54), "mm"); d.text((790, 196), "HABIS SIANG", (24, 110, 62), ft(54), "mm"); d.text((1206, 150), "BOLEH", (255, 255, 255), ft(60), "mm"); d.text((1206, 226), "UTANG", (255, 216, 60), ft(60), "mm"); d.text((1206, 292), "asal ingat", (255, 255, 255), ft(32, BOLD), "mm")
im2 = Image.new("RGB", (460, 420), (250, 236, 210)); d = ImageDraw.Draw(im2); d.rectangle((0, 0, 460, 96), fill=(208, 44, 34)); d.text((230, 48), "SAYUR HARI INI", (255, 255, 255), ft(44), "mm")
for i, (x_, y_, w, h, c) in enumerate(((150, 210, 200, 110, (120, 176, 70)), (300, 250, 180, 100, (238, 160, 50)), (180, 310, 180, 80, (206, 60, 44)), (340, 330, 120, 70, (104, 58, 126)))):
    d.ellipse((x_ - w / 2, y_ - h / 2, x_ + w / 2, y_ + h / 2), fill=c)


def banner(name, im, o, a, w, h):
    M(name, image=im, rough=.6, double=True); o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); u, v = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 12)); sag = .020 * np.sin(np.pi * u) * (2 * v - 1) * -1; out = .036 + .012 * np.sin(u * 17 + v * 3) * np.sin(np.pi * np.clip(v, .05, .95)) + .014 * np.sin(u * 41 - v * 6) * .3 + .016 * v * (1 - v)
    g = o + a * (u[..., None] * w) + UP * np.array(1.) * ((v * h + sag)[..., None]) + n * out[..., None]; p, t, nn, uv = skin(g, False); H.put(name, turn_in(p, t, nn, uv))
    for k in (.012, .988):
        for m in (.03, .97):
            H.turned("Iron", o + a * w * k + UP * np.array(h * m) + n * .012, n, [(0, .009), (.004, .009), (.005, 0)], 8)


banner("Iklan", im, (-.75, .235, D - .03), R, 1.56, .47); banner("Poster", im2, (-W + .03, .27, .32), F, .54, .45)
H.finish(sys.argv[1], "lapak-sayur", (2 * W + .5, 3.0, 2 * D + .4), (-.6, 0, 2.0), kind="furniture", reach=.5, plain=("Bag", "BagRed", "Iklan", "Poster"))
