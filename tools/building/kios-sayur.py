"""Vegetable kiosk of an indoor market: tiled steps, a frame of red pipes with a hanging rack, a lamp and a payment sign. .0052 m to a pixel of the front view."""
import sys
from sayur import *

H = Stall(); M, box = H.M, H.box; S = .0052; X = lambda u: (u - 523) * S; Y = lambda v: (725 - v) * S; Z = lambda u: (1228 - u) * S      # pixels of the front and the side view
M("Tile", image=tiles((232, 228, 214), 512, 3, 3, joint=.006), rough=.3, coat=.3); M("Slab", image=stained((222, 218, 206), 6, amount=.35), rough=.6); M("Plinth", (.10, .11, .14), .7); M("Pipe", (.50, .085, .055), .4, coat=.25); M("Steel", (.36, .37, .38), .4, .8); M("Wall", image=stained((188, 186, 180), 7, amount=.7), rough=.95)
M("Bag", (.86, .88, .92), .35, alpha=.42, double=True); M("Basin", (.16, .34, .52), .4, double=True); M("White", (.84, .84, .82), .4); M("Dark", (.02, .02, .022), .5); M("RedPlain", (.62, .04, .035), .5); H.lamp("Lamp", (.93, .95, .92), (1, .98, .92), 1.8)
x0, x1 = X(174), X(872); a0, a1 = X(163), X(882); TT = .54                       # tiles repeat every .54 m
zf, z1, z2, z3 = Z(1047), Z(1150), Z(1238), Z(1322); zb = Z(1411); low, one, two, three = Y(632), Y(587), Y(560), Y(540); mid = X(520)

# --- the steps ------------------------------------------------------------------------------------------------------------
box("Plinth", x0 + .03, x1 - .03, 0, Y(708), zb + .03, zf - .10)
box("Tile", x0, mid, Y(708), low - .05, zb, zf - .05, TT, .7, skip="tr"); box("Tile", mid, x1, Y(708), one - .10, zb, zf - .05, TT, .7, skip="t")
box("Slab", a0, mid, low - .055, low, z1 - .02, zf, 2., .5); box("Slab", mid, a1, one - .11, one, z1 - .02, zf, 2., .5); H.sheet("Tile", rect(0, 0, z1 - zb, .3), (x0, low - .05, zb), F, UP, TT)
box("Slab", a0 + .04, a1, one - .06, one, z2 - .02, z1, 2., .5); box("Slab", a0 + .04, a1, one, two, z3, z2, 2., .5, skip="d"); box("Slab", a0 + .04, a1, two, three, zb - .03, z3, 2., .5, skip="d")
H.sheet("Tile", rect(0, 0, z1 - zb, .16), (x1, one - .16, z1), B, UP, TT); H.block(a0, a1, zb - .03, zf, three + .3)
# behind the seller: a low wall with a counter in the corner
wz0, wz1 = Z(1540), Z(1512); box("Wall", a0 + .04, a1, 0, three, wz0, wz1, 2.5, .6); box("Wall", a0 + .04, a1, 0, .10, wz1, zb, 2.5, .6, skip="d"); H.floor(a0 + .04, a1, wz1, zb, .10); H.block(a0 + .04, a1, wz0, wz1, three)

# --- pipes ----------------------------------------------------------------------------------------------------------------
r_ = .036; top = Y(272); px0, px1 = X(198), X(848); pf, pb = Z(1215), Z(1525); pf2 = Z(1160)
def pipe(p, q):
    H.rod("Pipe", p, q, r_, 14)
def joint(x, y, z, *ds):
    for d in ds:
        d = np.array(d, float); c = np.array([x, y, z]); H.rod("Pipe", c - d * .02, c + d * .075, r_ * 1.28, 14); H.rod("Pipe", c + d * .068, c + d * .085, r_ * 1.42, 14)
    H.one("Pipe", ball(r_ * 1.3, 1, 6, 14), (x, y, z))
for x, s in ((px0, 1), (px1, -1)):
    pipe((x, two - .01, pf), (x, top, pf)); pipe((x, three, pb), (x, top, pb)); pipe((x, top, pf2), (x, top, pb)); H.lathe("Pipe", (x, two, pf), [(0, 0), (0, .07), (.015, .07), (.02, r_ * 1.2), (.05, r_ * 1.2), (.05, 0)], 16); H.lathe("Pipe", (x, three, pb), [(0, 0), (0, .07), (.015, .07), (.02, r_ * 1.2), (.05, r_ * 1.2), (.05, 0)], 16)
    joint(x, top, pf, (0, -1, 0), (0, 0, -1), (0, 0, 1)); joint(x, top, pb, (0, -1, 0), (0, 0, 1), (s, 0, 0)); joint(x, top, pf2, (0, 0, -1), (s, 0, 0))
    H.block(x - .06, x + .06, pf - .06, pf + .06, top); H.block(x - .06, x + .06, pb - .06, pb + .06, top)
pipe((px0, top, pf2), (px1, top, pf2)); pipe((px0, top, pb), (px1, top, pb))
for u in (431, 614):
    H.rod("Steel", (X(u) - .012, top, pf2), (X(u) + .012, top, pf2), r_ * 1.35, 14)
hy = Y(350); rz0, rz1 = Z(1335), Z(1235); rx0, rx1 = X(213), X(833)                 # the rack: a frame of angle iron with bars
for q in ((rx0, rx1, rz0 - .012, rz0 + .012), (rx0, rx1, rz1 - .012, rz1 + .012), (rx0, rx0 + .024, rz0, rz1), (rx1 - .024, rx1, rz0, rz1)):
    box("Steel", q[0], q[1], hy - .022, hy + .022, q[2], q[3])
for i in range(1, 7):
    H.rod("Steel", (rx0, hy, rz0 + (rz1 - rz0) * i / 7), (rx1, hy, rz0 + (rz1 - rz0) * i / 7), .006, 6)
for z in (rz0, rz1):
    H.rod("Steel", (px0, top - .0, z), (px1, top - .0, z), .011, 8)
    for u in (215, 397, 650, 832):
        H.rod("Steel", (X(u), hy, z), (X(u), top, z), .011, 8)
lx0, lx1, lz = X(412), X(634), pf2 - .02; box("White", lx0, lx1, top - .085, top - .04, lz - .035, lz + .035); H.rod("Lamp", (lx0 + .04, top - .105, lz), (lx1 - .04, top - .105, lz), .018, 10)
for x in (lx0, lx1 - .04):
    box("White", x, x + .04, top - .13, top - .085, lz - .02, lz + .02)
for x in (lx0 + .2, lx1 - .2):
    H.rod("Steel", (x, top - .05, lz), (x, top, lz), .006, 6)

# --- what hangs and lies on the rack ------------------------------------------------------------------------------------------
yh = hy - .02; hook = lambda x, z, l=.06: H.rod("Steel", (x, yh - l, z), (x, yh + .03, z), .0035, 5); hz = rz1 + .015
for x, z, d in ((X(275), (rz0 + rz1) / 2, 0), (X(352), (rz0 + rz1) / 2 + .02, .1), (X(300), rz0 + .13, -.1)):
    H.piece("luffa", (x, hy + .055, z), np.pi / 2 + d, 0, 1.05)
for x in (X(232), X(257)):
    hook(x, hz); H.piece("luffa", (x, yh - .27, hz), 0, -np.pi / 2, 1.0)
def pods(x, z, n=9):                                                          # petai: long flat pods in a bunch
    hook(x, z)
    for i in range(n):
        a = i * 2.4; g = np.stack([np.linspace(0, 1, 12)] * 5, 1); t = g[:, 0]; w = .013 * np.clip(np.sin(np.pi * np.clip(t * .97 + .02, 0, 1)) * 3, 0, 1) * (1 + .18 * np.cos(t * 44)); out = .012 + .055 * np.sin(np.pi * t * .8); c = np.linspace(-1, 1, 5)
        d, s_ = np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)]); p = np.array([x, yh - .06, z]) + out[:, None, None] * d + (w[:, None] * c)[..., None] * s_ - np.array([0, 1, 0]) * (t[:, None, None] * .38) + d * (.006 * (1 - c ** 2))[None, :, None]; H.put("Bean", turn_in(*skin(p, False, True)))
def herbs(x, z, n=26):
    hook(x, z)
    for i in range(n):
        t = RNG.uniform(.1, 1); H.one("Herb", leaf(.10, .022, .0, .02, .3, .1, 5, .1, i), (x, yh - .05 - .24 * t, z), turn(i * 2.4, .7 + RNG.normal(0, .25)))
    for i in range(5):
        H.bent("Bean", [(x, yh - .05, z), (x + RNG.normal(0, .02), yh - .18, z + RNG.normal(0, .02)), (x + RNG.normal(0, .035), yh - .32, z + RNG.normal(0, .03))], .003, 4, step=.1)
pods(X(301), hz); herbs(X(346), hz); pods(X(560), rz0 - .01); herbs(X(520), rz0)
for u, fill, s_ in ((688, "tomato", 1.05), (757, "potato", .95), (808, "cucumber", 1.0)):
    hook(X(u), hz, .02); H.bag(X(u), yh, hz, "Bag", s_, fill)
# the payment sign on its own hook from the front pipe
q = X(398); H.rod("Steel", (q, top, pf2), (q, hy + .0, pf2), .004, 6); cw, ch = .235, .345; cy = hy - .06; W_, H_ = 470, 690; im = Image.new("RGB", (W_, H_), (248, 248, 246)); d = ImageDraw.Draw(im); ft = lambda s_, b=BLACK: ImageFont.truetype(b, s_)
d.text((W_ / 2, 66), "BAYAR QR", (20, 22, 26), ft(74), "mm"); d.text((W_ / 2, 122), "Sayur Bu Tarmi", (90, 92, 96), ft(32, MEDIUM), "mm"); d.polygon([(0, 190), (46, 236), (0, 282)], fill=(206, 32, 38)); d.polygon([(W_, H_), (W_, H_ - 170), (W_ - 200, H_)], fill=(206, 32, 38)); r = np.random.default_rng(3); n, c = 25, 13; ox, oy = (W_ - n * c) // 2, 168
b = r.random((n, n)) < .5                                                       # only looks like a code, it leads nowhere
for i, j in ((0, 0), (0, n - 7), (n - 7, 0)):
    b[i:i + 7, j:j + 7] = True; b[i + 1:i + 6, j + 1:j + 6] = False; b[i + 2:i + 5, j + 2:j + 5] = True
for i in range(n):
    for j in range(n):
        if b[i, j]:
            d.rectangle((ox + j * c, oy + i * c, ox + j * c + c - 1, oy + i * c + c - 1), fill=(18, 18, 20))
d.text((36, 590), "Uang pas", (60, 62, 66), ft(34, BOLD)); d.text((36, 630), "juga boleh.", (60, 62, 66), ft(34, BOLD)); box("White", q - cw / 2, q + cw / 2, cy - ch, cy, pf2 - .006, pf2 + .006); H.print_("Iklan", im, (q - cw / 2, cy - ch, pf2 + .0075), R, cw, ch, rough=.25); H.rod("Steel", (q, cy - .01, pf2), (q, hy, pf2), .004, 6)

# --- vegetables: front row, middle and back -----------------------------------------------------------------------------------------
z = (zf + z1) / 2 - .01
q = H.crate("CrateGreen", X(222), z, low, .60, .44, .22); H.heap("potato", X(222), z, q - .07, .52, .36, 4)
q = H.crate("CrateRed", X(340), z, low, .58, .44, .22); H.heap("carrot", X(340), z, q - .05, .50, .32, 3, yaw=np.pi / 2, jitter=.8, s=1.1)
q = H.crate("CrateMint", X(452), z, low, .56, .44, .20); H.heap("greens", X(452), z + .05, q - .06, .48, .34, 2, yaw=np.pi, pitch=-.75, s=1.05)
H.heap("spinach", X(556), z, one, .44, .34, 4, yaw=np.pi, pitch=-.5, jitter=.9, s=1.15); H.heap("radish", X(640), z + .04, one, .34, .3, 3, yaw=np.pi, pitch=-.12, s=1.15); H.heap("radish", X(735), z + .04, one, .36, .3, 2, yaw=0, pitch=-.1, s=1.15); H.heap("greens", X(826), z, one, .50, .34, 3, yaw=np.pi / 2 + .1, pitch=-.12, s=1.05)
z = (z1 + z2) / 2 - .02
for u, kind, w, yaw, pitch, l, s_ in ((248, "potato", .50, 0, 0, 5, 1), (354, "carrot", .50, np.pi, -.5, 4, 1.1), (455, "eggplant", .48, np.pi, -.35, 3, 1.05), (556, "tomato", .50, 0, 0, 5, .95), (662, "cabbage", .50, 0, 0, 2, .82), (752, "cucumber", .40, np.pi, -.35, 5, 1.1), (828, "squash", .30, np.pi, -.35, 3, 1.1)):
    q = H.basket(X(u), z, one, .235, .08, .86) if kind == "tomato" else one; H.heap(kind, X(u), z, q - (.04 if kind == "tomato" else 0), w, .36, l, yaw=yaw, pitch=pitch, s=s_)
z = (zb + z3) / 2 + .14
H.heap("cabbage", X(288), z, three, .72, .46, 3); q = H.basket(X(424), z, three, .28, .13, .8); H.bundle(X(424), q - .02, z, np.pi / 2 + .2, .50, 60, spread=.17); a = np.linspace(0, 2 * np.pi, 25)
g = np.array([np.stack([X(527) + k * np.cos(a), three + u + 0 * a, z - k * np.sin(a)], 1) for u, k in ((0, 0), (0, .15), (.06, .19), (.15, .215), (.155, .225), (.15, .21), (.06, .182), (.008, .145), (.008, 0))]); H.put("Basin", turn_in(*skin(g))); H.heap("orange", X(527), z, three + .02, .22, .22, 2, s=.8)
H.heap("greens", X(636), z, three, .60, .40, 4, yaw=np.pi, pitch=-.6, s=1.1); H.heap("potato", X(735), z, three, .42, .40, 5, s=1.05); H.heap("cucumber", X(806), z, three, .34, .38, 7, yaw=np.pi, pitch=-.08, s=1.15); H.piece("pumpkin", (X(222) + .02, three + .085, z - .26), 0, 0, 1.0)
q = H.crate("CrateGreen", X(250), (wz0 + wz1) / 2 + .02, three, .50, .34, .18); H.heap("cucumber", X(250), (wz0 + wz1) / 2 + .02, q - .06, .42, .2, 2, s=1.1); q = H.crate("CrateGreen", X(362), (wz0 + wz1) / 2 + .02, three, .50, .34, .18); H.heap("cabbage", X(362), (wz0 + wz1) / 2 + .02, q - .10, .44, .26, 2, s=.8); q = H.crate("CrateRed", X(474), (wz0 + wz1) / 2 + .02, three, .50, .34, .14); H.heap("chili", X(474), (wz0 + wz1) / 2 + .02, q - .05, .42, .26, 5, jitter=2.2)
H.finish(sys.argv[1], "kios-sayur", (a1 - a0, top + .05, zf - wz0), (.3, 0, zf + .95), kind="furniture", reach=.5, plain=("Bag", "Basin", "Iklan"), use=dict(on="Nyalakan lampu", off="Matikan lampu"))
