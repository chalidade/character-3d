"""Bu Tini's food stall: counter with two glass cases, benches to eat at, kitchen and table inside. .0121 m to a pixel of the front view.
One can walk in; `use()` shuts and opens both doors and the lamps, and `seats` are the places on the benches and stools."""
import sys
from masakan import *

H = Eatery(); M, box, P = H.M, H.box, H.P; H.sachets()
M("Plaster", image=stained((222, 211, 188), 3, amount=.75), rough=.95); M("Inner", image=stained((214, 208, 194), 8, amount=.45), rough=.95); M("Concrete", image=stained((158, 154, 146), 5, amount=.9), rough=.95); M("Floor", image=stained((172, 168, 160), 15, amount=.7), rough=.9)
M("Wood", image=wood((168, 118, 72)), rough=.75); M("Dark", image=wood((132, 90, 54), seed=6), rough=.8); M("Top", image=wood((182, 130, 80), seed=9), rough=.5, coat=.1); M("Zinc", image=image((150, 154, 158), noise(512, (40, .05), (9, .04), (1.2, .03), seed=4)), rough=.5, metal=.45)
H.fl = FL = .10; HW, D = 2.52, 3.0; IN = .12; CT = .86; ZF, X1 = 1.45, 3.30                 # floor, half width and depth of the walls, their thickness, counter height, edges of the slab
roof = lambda z: 3.40 + (z + 0.0) * .245                                              # underside of the main roof
WAVE = [(k, .012 * np.sin(2 * np.pi * k)) for k in np.linspace(0, 1, 7)]

# --- slab, posts and walls ---------------------------------------------------------------------------------------------------------
box("Concrete", -X1, X1, 0, FL, -D - .25, ZF, 2.6, .8, skip="d"); H.floor(-X1, X1, -D - .25, ZF, FL)
H.sheet("Floor", rect(0, 0, 2 * HW - .2, D - .2), (-HW + .1, FL + .003, -.1), R, B, 2.6, .8)
post = [(-HW + .065, -.065), (1.16, -.065), (HW - .065, -.065)]
for x, z in post:
    box("Concrete", x - .11, x + .11, FL, FL + .17, z - .11, z + .11, 1.3); P(x - .08, x + .08, FL + .17, 3.38, z - .08, z + .08, along="y"); H.block(x - .11, x + .11, z - .11, z + .11, 3.3)
def tall(o, a, x0, x1, y0, top0, top1, inside=True):
    """A piece of wall from y0 up to a sloping top, plaster on both sides."""
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); H.sheet("Plaster", Polygon([(x0, y0), (x1, y0), (x1, top1), (x0, top0)]), o, a, UP, 3.2, .6)
    if inside:
        l = x1 - x0; H.sheet("Inner", Polygon([(0, y0), (l, y0), (l, top0), (0, top1)]), o + a * x1 - n * IN, -a, UP, 3.2, .6)
tall((HW, 0, -D), L, 0, 2 * HW, FL, roof(-D), roof(-D))                               # back
SB, SO = 1.22, 2.10                                                                  # the sides: solid at the back, then open above the counter up to the beam
left = ((-HW, 0, -D), F, lambda s: roof(-D + s)); right = ((HW, 0, 0), B, lambda s: roof(-s))
tall(*left[:2], 0, SB, FL, left[2](0), left[2](SB)); tall(*left[:2], SB, D, SO + .10, left[2](SB), left[2](D)); tall(*left[:2], SB, D, FL, CT + FL, CT + FL)
d0, d1 = 1.72, 2.58                                                                  # the side door
tall(*right[:2], 0, d0 - .08, FL, CT + FL, CT + FL); tall(*right[:2], 0, d1, SO + .10, right[2](0), right[2](d1)); tall(*right[:2], d1, D, FL, right[2](d1), right[2](D))
for o, a, q in ((left[0], F, ((0, D),)), (right[0], B, ((0, d0 - .08), (d1, D))), ((HW, 0, -D), L, ((0, 2 * HW),)), ((-HW, 0, 0), R, ((.14, 3.62),))):       # concrete foot
    for s0, s1 in q:
        H.bar("Concrete", o, a, s0, s1, FL, FL + .12, -.01, .02)
H.sheet("Plaster", rect(.14, FL, 3.62, CT + FL), (-HW, 0, 0), R, UP, 3.2, .6); H.sheet("Inner", rect(0, 0, 3.48, CT), (-HW + 3.62, FL, -IN), L, UP, 3.2, .6)
for o, a, s in ((left[0], F, SB), (right[0], B, d0 - .08), (right[0], B, d1)):        # wooden edges of the openings
    H.bar("Wood", o, a, s - .045, s + .045, FL, SO + .10, -IN - .01, .015)
H.bar("Wood", left[0], F, SB, D, SO + .02, SO + .14, -IN - .01, .02); H.bar("Wood", right[0], B, 0, d1 + .04, SO + .02, SO + .14, -IN - .01, .02); H.bar("Wood", (-HW, 0, 0), R, 0, 2 * HW, SO + .02, SO + .16, -.13, .01)
x = [i * .14 for i in range(37)]                                                      # boards between the two roofs
for a in x[:-1]:
    b = min(a + .137, 2 * HW); H.bar(("Wood", "Dark", "Wood")[int(a * 50) % 3], (-HW, 0, 0), R, a, b, SO + .16, roof(0) - .02, -.05, -.02 + .004 * (int(a * 100) % 3))
H.sheet("Inner", rect(0, 0, 2 * HW, roof(0) - SO - .18), (HW, SO + .16, -.055), L, UP, 3.2, .6)
vx = (.26, .82); H.bar("Black", left[0], F, vx[0], vx[1], 1.62, 2.06, .0, .004)       # louvre high in the kitchen wall
for q in ((vx[0] - .04, vx[0], 1.58, 2.10), (vx[1], vx[1] + .04, 1.58, 2.10), (vx[0], vx[1], 1.58, 1.62), (vx[0], vx[1], 2.06, 2.10)):
    H.bar("Dark", left[0], F, *q, 0, .04)
for i in range(6):
    y = 1.65 + i * .072; a = np.array([-HW - .034, y, -D + vx[0]]); H.quad("Dark", a, a + np.array([0, 0, vx[1] - vx[0]]), a + np.array([.032, .055, vx[1] - vx[0]]), a + np.array([.032, .055, 0]), .5, both=True)

# --- roofs ------------------------------------------------------------------------------------------------------------------------------
def zinc(o, a, b, w, l, t=.004):
    H.ribbed("Zinc", o, a, b, w, l, WAVE, .085, 1.6, step=.6, both=True, smooth_=True)
zb, zt = -D - .42, .42; sl = unit(np.array([[0, .245, 1.]]))[0]; o = np.array([HW + .42, roof(zb) + .10, zb]); l = (zt - zb) / sl[2]
zinc(o, L, sl, 2 * HW + .84, l)
for x in np.linspace(-HW - .34, HW + .34, 7):                                         # rafters and purlins
    a = np.array([x, roof(zb) + .035, zb + .06]); q = l - .1; n = np.cross(R, sl) * -1; n = n if n[1] > 0 else -n
    for u0, u1, v0, v1 in ((-.03, .03, -.05, .04),):
        c = lambda u, s, v: a + np.array([u, 0, 0]) + sl * s + n * v
        for face in (((u0, 0, v0), (u1, 0, v0), (u1, q, v0), (u0, q, v0)), ((u1, 0, v0), (u1, 0, v1), (u1, q, v1), (u1, q, v0)), ((u0, q, v0), (u0, q, v1), (u0, 0, v1), (u0, 0, v0)), ((u0, q, v0), (u1, q, v0), (u1, q, v1), (u0, q, v1)), ((u1, 0, v0), (u0, 0, v0), (u0, 0, v1), (u1, 0, v1))):
            H.quad("Wood", *(c(*k) for k in face), .42)
for z in (zt - .03, zb + .05):
    P(-HW - .40, HW + .40, roof(z) - .015, roof(z) + .085, z - .02, z + .02)
def canopy(o, a, w, l, y0, y1, arms, cut=0):
    """A lower roof along a wall: from height y1 at the wall down to y0, on slanting brackets."""
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); d = n * l + np.array(UP) * (y0 - y1); L_ = np.linalg.norm(d); d = d / L_; zinc(o + UP * np.array(y1) + a * w, -a, d, w, L_) if np.cross(-a, d)[1] > 0 else zinc(o + UP * np.array(y1), a, d, w, L_)
    e = o + n * (l - .05) + UP * np.array(y0 - .055); H.bar("Wood", o + n * (l - .07), a, .01, w - .01, y0 - .075, y0 - .01, -.02, .02); H.bar("Wood", o, a, .01, w - .01, y1 - .10, y1 - .02, .0, .05)
    for s in arms:
        p = lambda u, y: o + a * s + n * u + UP * np.array(y)
        H.bent("Wood", [p(.02, y1 - .10), p(l * .5, (y0 + y1) / 2 - .06), p(l - .06, y0 - .045)], .034, 4, step=.3); H.bent("Wood", [p(.01, y0 - .42), p(l * .33, y0 - .20), p(l * .66, y0 + .02)], .032, 4, step=.3)
canopy((-HW - .10, 0, 0), R, 2 * HW + .20, 1.02, 2.20, 2.56, (.17, 3.78, 2 * HW + .03)); canopy((-HW, 0, -D + SB - .08), F, D - SB + .06, .80, 2.20, 2.50, (.10, D - SB)); canopy((HW, 0, 0), B, d1 + .10, .80, 2.20, 2.50, (.04, 1.64, d1 + .06))

# --- counter ------------------------------------------------------------------------------------------------------------------------------
cy = FL + CT; cx = 1.09
for i in range(5):
    z0 = -.60 + i * .170; P(-HW - .20, cx, cy, cy + .045, z0, z0 + .167, mat="Top")
for z0, z1, s0, s1 in ((-HW - .22, -HW + .30, -D + SB + .04, -.61), (HW - .26, HW + .26, -d0 + .12, -.0)):
    for i in range(3):
        w = (z1 - z0) / 3; P(z0 + i * w, z0 + i * w + w - .003, cy, cy + .045, s0, s1, along="z", mat="Top")
H.block(-HW - .20, cx, -.62, .25, cy + .3); H.block(-HW - .22, -HW + .30, -D + SB, -.6, cy + .3); H.block(HW - .26, HW + .26, -d0 + .08, 0, cy + .3)
for x in np.linspace(-2.2, .9, 5):
    H.bent("Wood", [(x, cy - .22, .0), (x, cy - .09, .10), (x, cy, .20)], .02, 4, step=.2)
T = cy + .045

# --- food: each dish is a lumpy mound with its own picture, on a steel tray ----------------------------------------------------------------------
r = np.random.default_rng(6)

bx0, bx1 = -1.52, .02; H.case(bx0, bx1, -.40, .10, T, .80, .16, 3, [["Rendang", "Orek", "Balado", "Mie"], ["Kangkung", "ayam", "Terong", "Capcay"], ["perkedel", "Kentang", "telur", "tahu"]])
gx0, gx1 = .13, .88; H.case(gx0, gx1, -.38, .08, T, .50, .0, 2, [["x"], ["x"]][:0], mullions=0); y = T + .012
for k in range(2):                                                                   # fritters piled up on two shelves
    y = T + .014 + k * .235; w = (gx1 - gx0 - .06) / 2
    if k:
        box("Glass", gx0 + .012, gx1 - .012, y - .007, y, -.36, .06); H.rod("Steel", (gx0, y - .004, .062), (gx1, y - .004, .062), .006, 4)
    for j in range(2):
        cxx = gx0 + .03 + w * (j + .5); H.tray(cxx, -.15, y, w - .03, .36)
        for i in range(26):
            a = i // 14; H.lump("Fried", (cxx + ((i % 14) % 4 - 1.5) * .078 * (1 - .18 * a) + r.normal(0, .008), y + .030 + .034 * a, -.15 + ((i % 14) // 4 - 1.5) * .086 * (1 - .2 * a) + r.normal(0, .008)), r.uniform(.075, .105) * (.8 if (k + j) % 2 else 1), .027 if (k + j) % 2 == 0 else .032, r.uniform(0, 3.1), r.normal(0, .15), .72, int(r.integers(1e6)), .09)
H.stack("White", -2.17, -.02, T, 12, .105); H.bowls("Pink", -1.80, -.02, T, 5, .095); H.stack("White", -2.17, -.34, T, 7, .085); H.jar(-1.80, -.36, T)
for x in (-2.24, -1.70, .98):
    H.bottle(x, .16, T, "Pink" if x != -1.70 else "Black")
H.lathe("White", (-1.98, T, .17), [(0, 0), (0, .036), (.10, .042), (.10, .037), (.01, .03), (.01, 0)], 16)
for i in range(9):                                                                   # spoons in a mug
    a = i * 2.4; p = np.array([-1.98 + .016 * np.cos(a), T + .02, .17 + .016 * np.sin(a)]); q = p + [.02 * np.cos(a), .16, .02 * np.sin(a)]; H.rod("Steel", p, q, .003, 4); H.turned("Steel", q, (0, 0, 1), [(-.003, 0), (-.002, .012), (.002, .012), (.003, 0)], 8)
for z in (-1.35, -1.05):                                                             # at the side counters
    H.jar(-HW + .02, z, T, .19, .062, "Enamel", "Rice" if z < -1.2 else "Fried")
H.jar(HW + .02, -1.22, T); H.bottle(HW + .08, -.62, T, "Pink"); H.bottle(HW + .08, -.52, T, "Black"); box("White", HW - .02, HW + .10, T, T + .07, -.98, -.80); H.lathe("Enamel", (HW + .0, T, -.25), [(0, 0), (0, .06), (.15, .06), (.16, .03), (.19, .025), (.20, 0)], 18)

# --- benches and stools ---------------------------------------------------------------------------------------------------------------------------
H.bench((-.68, FL, .98), R, 3.1, B, 4); H.bench((HW + .60, FL, -.86), F, 1.45, L, 2); H.bench((-HW - .58, FL, -.90), F, 1.45, R, 2)
tx, tz, tw, td, ty = 1.62, -1.18, .52, .36, FL + .74                                       # the table inside
for i in range(4):
    P(tx - tw, tx + tw, ty - .035, ty, tz - td + i * td / 2, tz - td + (i + 1) * td / 2 - .003, mat="Top")
for sx in (-1, 1):
    for sz in (-1, 1):
        P(tx + sx * (tw - .07) - .028, tx + sx * (tw - .07) + .028, FL, ty - .035, tz + sz * (td - .06) - .028, tz + sz * (td - .06) + .028, along="y")
    P(tx + sx * (tw - .07) - .015, tx + sx * (tw - .07) + .015, ty - .12, ty - .035, tz - td + .06, tz + td - .06, along="z")
for sz in (-1, 1):
    P(tx - tw + .07, tx + tw - .07, ty - .12, ty - .035, tz + sz * (td - .06) - .013, tz + sz * (td - .06) + .013)
H.block(tx - tw, tx + tw, tz - td, tz + td, ty); [H.stool(tx + sx * .27, tz + sz * .56, (0, 0, -sz)) for sx in (-1, 1) for sz in (-1, 1)]
H.bottle(tx - .08, tz, ty, "Pink"); H.bottle(tx + .02, tz + .03, ty, "Black"); box("White", tx + .10, tx + .22, ty, ty + .07, tz - .06, tz + .06); H.lathe("White", (tx - .2, ty, tz + .02), [(0, 0), (0, .036), (.10, .042), (.10, .037), (.01, .03), (.01, 0)], 16)

# --- kitchen along the back and left walls ---------------------------------------------------------------------------------------------------------
bz = -D + IN; ky = FL + .82; kx0, kx1 = -HW + IN, .72
box("Plaster", kx0, kx1, FL, ky - .04, bz, bz + .50, 3.2, .8, skip="bd"); box("Concrete", kx0, kx1 + .02, ky - .04, ky, bz, bz + .54, 1.6, .8); H.block(kx0, kx1, bz, bz + .54, ky + .4)
for a, b in ((-1.60, -.90), (.05, .60)):
    H.box("Dark", a, b, FL + .14, ky - .12, bz + .50, bz + .515); H.box("Black", (a + b) / 2 - .003, (a + b) / 2 + .003, FL + .14, ky - .12, bz + .515, bz + .517)
box("Steel", -1.58, -.92, ky, ky + .012, bz + .06, bz + .46); box("Black", -1.54, -1.24, ky + .012, ky + .014, bz + .10, bz + .42); H.bent("Steel", [(-1.12, ky, bz + .06), (-1.12, ky + .22, bz + .06), (-1.12, ky + .25, bz + .14), (-1.12, ky + .20, bz + .20)], .010, 8); H.stack("White", -1.04, bz + .28, ky + .012, 5, .10)
box("Steel", -.70, .02, ky, ky + .07, bz + .08, bz + .46)                                       # two burners, a pot and a wok
for x in (-.52, -.16):
    H.lathe("Black", (x, ky + .07, bz + .27), [(0, 0), (0, .10), (.012, .10), (.016, .05), (.016, 0)], 20)
H.pot(-.52, bz + .27, ky + .09, .155, .24); H.lathe("Black", (-.16, ky + .085, bz + .27), [(0, 0), (.01, .07), (.05, .14), (.10, .185), (.104, .185), (.055, .135), (.03, .08), (.026, 0)], 28); H.lathe(H.food("Mie"), (-.16, ky + .13, bz + .27), [(0, .125), (.02, .10), (.035, .05), (.04, 0)], 20)
H.box("White", .16, .62, ky, ky + .30, bz + .08, bz + .42); H.box("Glass", .19, .59, ky + .04, ky + .26, bz + .42, bz + .424); H.lathe(H.food("Rice"), (.39, ky + .30, bz + .25), [(0, 0), (0, .12), (.09, .15), (.11, .12), (.15, 0)], 24); H.lathe("Steel", (.39, ky + .30, bz + .25), [(0, 0), (0, .13), (.10, .165), (.104, .16), (.02, .12), (.02, 0)], 24)
H.lathe("Gas", (-.34, FL, bz + .74), [(0, .11), (.02, .115), (.02, .13), (.10, .15), (.26, .15), (.34, .11), (.36, .05), (.42, .05), (.42, 0)], 24); H.block(-.50, -.18, bz + .56, bz + .90, FL + .5)
fx, fz = 1.12, bz + .30; box("White", fx - .28, fx + .28, FL + .06, FL + 1.55, fz - .28, fz + .26); box("Black", fx - .26, fx + .26, FL, FL + .06, fz - .26, fz + .22); box("Steel", fx - .27, fx + .27, FL + .62, FL + .625, fz + .26, fz + .264); box("Steel", fx + .20, fx + .225, FL + .72, FL + 1.10, fz + .27, fz + .295); box("Steel", fx + .20, fx + .225, FL + .34, FL + .56, fz + .27, fz + .295); H.block(fx - .28, fx + .28, fz - .30, fz + .28, FL + 1.6)
wx0, wx1 = 1.52, 2.30; box("Dark", wx0, wx1, FL + .06, FL + 1.75, bz, bz + .40, .42); H.block(wx0, wx1, bz, bz + .42, FL + 1.8)
for a, b in ((wx0 + .03, (wx0 + wx1) / 2 - .008), ((wx0 + wx1) / 2 + .008, wx1 - .03)):
    P(a, b, FL + .10, FL + .85, bz + .40, bz + .418, along="y"); P(a, b, FL + .88, FL + 1.70, bz + .40, bz + .418, along="y"); c = b - .05 if a < 1.7 else a + .05; H.turned("Steel", (c, FL + .80, bz + .418), F, [(0, .006), (.012, .006), (.016, .014), (.024, .012), (.027, 0)], 12); H.turned("Steel", (c, FL + .95, bz + .418), F, [(0, .006), (.012, .006), (.016, .014), (.024, .012), (.027, 0)], 12)
lz0, lz1 = bz + .56, -1.86 + .0; box("Dark", -HW + IN, -HW + IN + .46, FL, ky - .04, bz + .54, -1.72, .42); box("Concrete", -HW + IN, -HW + IN + .48, ky - .04, ky, bz + .54, -1.70, 1.6); H.block(-HW + IN, -HW + IN + .48, bz + .5, -1.70, ky + .4)
H.lathe("White", (-HW + .36, ky, bz + .80), [(0, 0), (0, .15), (.03, .17), (.24, .175), (.26, .16), (.30, .12), (.31, .02), (.33, .02), (.335, 0)], 28); box("Black", -HW + .50, -HW + .54, ky + .06, ky + .14, bz + .75, bz + .85)
for y, a, b in ((1.62, -1.75, -.05),):                                                             # shelf over the stove with pans and jars
    P(a, b, y, y + .03, bz, bz + .26); [H.bent("Iron", [(x, y, bz + .24), (x, y - .07, bz + .12), (x, y - .16, bz + .01)], .008, 5) for x in (a + .15, b - .15)]
    H.pot(-1.52, bz + .13, y + .03, .10, .13); H.pot(-1.24, bz + .13, y + .03, .08, .10, "Enamel"); [H.jar(-.98 + i * .15, bz + .12, y + .03, .15, .05, ("Pink", "Enamel", "Black")[i % 3], ("Rice", "Rendang", "Fried", "Balado", "Orek")[i]) for i in range(5)]
for i, x in enumerate((-1.60, -1.44, -1.28, -.60, -.42)):                                              # ladles on nails
    H.rod("Steel", (x, 1.56, bz + .02), (x, 1.30, bz + .02), .005, 5); H.turned("Steel", (x, 1.27, bz + .02), F, [(-.006, 0), (-.004, .034), (.004, .036), (.012, .02), (.012, 0)], 14)
ix0, ix1, iz = -.95, .15, -1.52                                                                       # work table in the middle
for i in range(3):
    P(ix0, ix1, ky - .04, ky, iz - .24 + i * .16, iz - .24 + i * .16 + .157, mat="Top")
for x in (ix0 + .06, ix1 - .06):
    for z in (iz - .19, iz + .19):
        P(x - .028, x + .028, FL, ky - .04, z - .028, z + .028, along="y")
P(ix0 + .03, ix1 - .03, FL + .20, FL + .23, iz - .20, iz + .20); H.block(ix0, ix1, iz - .24, iz + .24, ky); box("Top", -.70, -.42, ky, ky + .022, iz - .10, iz + .10, .42); H.lathe("Steel", (-.12, ky, iz), [(0, 0), (0, .10), (.08, .16), (.084, .155), (.015, .10), (.015, 0)], 24); H.lathe(H.food("Kangkung"), (-.12, ky + .03, iz), [(0, .12), (.05, .13), (.10, .07), (.11, 0)], 18); H.pot(-.66, iz, FL + .23, .16, .2)
im = Image.new("RGB", (560, 720), (246, 240, 224)); q = ImageDraw.Draw(im); q.rectangle((14, 14, 546, 706), outline=(120, 66, 34), width=5); q.text((280, 74), "HARGA", (150, 44, 26), f_(66), "mm")
for i, (a, b) in enumerate((("Nasi rames", "13"), ("Nasi telur", "10"), ("Soto ayam", "14"), ("Gorengan", "1,5"), ("Es teh", "4"), ("Kopi", "4"), ("Kerupuk", "2"))):
    q.text((48, 160 + i * 68), a, (60, 40, 28), f_(40, MEDIUM), "lm"); q.text((512, 160 + i * 68), b, (60, 40, 28), f_(42, BOLD), "rm")
q.text((280, 664), "UTANG DICATAT", (150, 44, 26), f_(38, BOLD), "mm"); H.print_("Harga", im, (.95 - .28, 1.80, bz + .004), R, .42, .54, rough=.8)
for x, z in ((-.75, -.95), (1.62, -1.15)):                                                               # bulbs under the roof
    y = 2.28; H.rod("Black", (x, y + .06, z), (x, roof(z) + .02, z), .004, 4); H.lathe("Black", (x, y, z), [(0, .014), (.05, .018), (.07, .010), (.07, 0)], 12); H.lathe("Lamp", (x, y - .085, z), [(0, 0), (.01, .02), (.035, .036), (.065, .028), (.088, .014)], 16)

# --- doors: one beside the counter, one in the side wall; drawn shut, they swing inwards ------------------------------------------------------------
fx0, fx1 = 1.24, HW - .15; H.pivot("DoorF", (fx1, FL, -.10), openAngle=-1.40); H.pivot("DoorS", (HW - .10, FL, -d1 + .05), openAngle=-1.35)
def leaf_door(node, o, a, w, h):
    o, a = np.array(o, float), np.array(a, float); k = 6
    for i in range(k):
        H.bar("Wood", o, a, w * i / k, w * (i + 1) / k - .004, .02, h, -.018, .012, node=node)
    for y0, y1 in ((.05, .17), (h * .46, h * .46 + .12), (h - .15, h - .03)):
        for z in (.012, -.036):
            H.bar("Dark", o, a, .02, w - .02, y0, y1, z, z + .018, node=node)
    for z0, z1 in ((.012, .045), (-.050, -.018)):
        H.bar("Iron", o, a, .05, .075, h * .46 + .16, h * .46 + .30, z0, z1, node=node)
leaf_door("DoorF", (fx0, FL, -.10), R, fx1 - fx0, SO - FL); leaf_door("DoorS", (HW - .10, FL, -d1 + .05 + (d1 - d0 - .10)), B, d1 - d0 - .10, SO - FL)
H.block(fx1 - .06, fx1 + .04, -1.0, -.1, SO)
H.info["shut"] = [[fx0, fx1, -.16, -.04, SO], [HW - .16, HW - .04, -d1, -d0, SO]]

# --- what hangs in front: sachets on strips, crackers in bags --------------------------------------------------------------------------------------
hy = SO - .02; H.rod("Iron", (-2.36, hy, .03), (1.02, hy, .03), .005, 5)
for i, (x, n) in enumerate(((-2.08, 5), (-1.97, 6), (-1.86, 5), (-1.75, 4), (.40, 4), (.51, 5), (.62, 5), (.73, 4))):
    H.strip(x, .03, hy, i % 4, n)
for px in (-HW + .07, 1.16):
    H.rod("Iron", (px, 1.98, .0), (px, 1.98, .10), .005, 5)
    for i in range(6):
        H.crackers(px + (.10 if i % 2 else -.10) * (.8 if i < 4 else .3), 1.97 - .11 * (i // 2), .10 + .03 * (i % 3), .95)
px = HW - .07; im = Image.new("RGB", (360, 520), (238, 232, 214)); q = ImageDraw.Draw(im); q.rectangle((0, 0, 360, 86), fill=(48, 78, 112)); q.text((180, 44), "KERUPUK", (255, 255, 255), f_(56), "mm"); q.ellipse((60, 130, 300, 370), fill=(224, 176, 96)); q.ellipse((110, 180, 250, 320), fill=(238, 206, 140)); q.text((180, 436), "RENYAH", (150, 60, 30), f_(58), "mm"); M("Pack", image=im, rough=.35, coat=.2)
H.rod("Iron", (px, 1.80, 0), (px, 1.80, .09), .006, 5); H.soft("White", (px, 1.60, .075), (.24, .34, .07), .025, node="Building"); H.print_("Pack", im, (px - .112, 1.445, .1115), R, .224, .315)

# --- the banner --------------------------------------------------------------------------------------------------------------------------------------------
W_, H_ = 1700, 306; im = Image.new("RGB", (W_, H_), (240, 230, 204)); q = ImageDraw.Draw(im); q.text((W_ // 2, 112), "WARUNG BU TINI", (112, 52, 32), f_(172), "mm"); q.text((W_ // 2, 246), "Sedia: Nasi Rames  •  Soto  •  Gorengan  •  Minuman", (58, 40, 32), f_(58, BOLD), "mm")
a = np.asarray(im, float) * (1 + .5 * noise(1700, (60, .03), (12, .02), seed=9)[:H_, :, None]); M("Banner", image=Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), rough=.75, double=True)
bw, bh, bo = 3.35, .60, np.array([-1.72, 2.66, .02]); u, v = np.meshgrid(np.linspace(0, 1, 44), np.linspace(0, 1, 12)); g = bo + np.stack([u * bw, v * bh - .012 * np.sin(np.pi * u) * (1 - 2 * v) * -1, .030 + .012 * np.sin(u * 19 + v * 3) * np.sin(np.pi * np.clip(v, .06, .94)) + .02 * np.sin(np.pi * u) * v], 2); H.put("Banner", turn_in(*skin(g, False)))
for i in (0, 1):
    for j in (0, 1):
        c = bo + [i * bw, j * bh, 0]; e = np.array([(.03 if i == 0 else -.03), (.03 if j == 0 else -.03), .034]); H.turned("Steel", c + e, F, [(0, .016), (.004, .014), (.005, .007)], 12); H.rod("Iron", c + e, c + [(-.12 if i == 0 else .12), (-.05 if j == 0 else .10), .0], .003, 4)

for q in ((-HW, HW, -D, -D + IN), (-HW, -HW + IN, -D, -D + SB + .05), (HW - IN, HW, -D, -d1), (HW - IN, HW, -d0 + .02, -d0 + .10)):
    H.block(*q, 3.)
H.finish(sys.argv[1], "warung-bu-tini", (2 * X1, roof(zt) + .15, ZF + D + .4), (.9, 0, ZF + 1.6), use=dict(on="Buka warung", off="Tutup warung"), open=True, plain=("Banner", "Sachet", "Pack", "Harga", "Bag", "Glass"))
