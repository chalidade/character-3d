"""Three-storey office: blue panels, a glass front and a carport under the first floor. Traced from the elevations."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import box as rect
from build import House, noise, image, plants, plaster, stone

H = House(); M, box = H.M, H.box
S = .0425; X = lambda u: (u - 226) * S; Y = lambda v: (565 - v) * S; Z = lambda u: (u - 640) * S     # pixels of the front and the left elevation
R, L, F, B = (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)
BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"

n = 512; y, x = np.mgrid[:n, :n] / n
joint = (np.minimum(x, 1 - x) < .006) | (np.minimum(y, 1 - y) < .008)
M("Panel", image=image((50, 82, 124), noise(n, (60, .02), (1, .006)) - .55 * joint), rough=.38, metal=.25)
M("Wall", image=plaster((236, 236, 232)), rough=.9); M("Trim", (.80, .80, .78), .7); M("Shade", (.42, .43, .44), .9); M("Floor", image=stone((168, 168, 166), cols=2, rows=2, joint=.006, seed=9), rough=.75)
M("Stone", image=stone((96, 90, 84), cols=2, rows=7, joint=.014, seed=8), rough=.85); M("Frame", (.50, .52, .55), .35, .7); M("Dark", (.10, .11, .12), .5, .3)
M("Glass", (.17, .33, .47), .07, .55, coat=1); M("Metal", (.62, .63, .64), .3, .9); M("Roof", image=plaster((150, 150, 148), 5), rough=.95); M("Unit", (.72, .72, .70), .5); M("Tank", (.16, .30, .50), .5)
M("Leaf", (.075, .22, .05), .75, double=True); M("Soil", (.05, .035, .025), 1); M("Lamp", (1, .93, .80), .3, glow=(1, .86, .62))

x0, x1, xp = X(88), X(337), X(361); zb = Z(425); zs = Z(605); top, roof, slab = Y(247), Y(279), Y(477)
PANEL = 1.42                                                     # a panel's width and height


def curtain(o, a, x0, y0, x1, y1, cols, rows, t=.05, frame="Frame", deep=.10):
    """Glass with a grid of bars; rows are heights."""
    H.window(o, a, x0, y0, x1, y1, cols, 0, frame=frame, deep=deep, t=t)
    for r in rows:
        H.bar(frame, o, a, x0, x1, r - t / 2, r + t / 2, -deep, -deep + .06)


# --- the front block, a little higher than the rest -----------------------------------------------------------
o = (x0, slab, 0); w = X(206) - x0; h = top - slab
band = (X(118) - x0, Y(463) - slab, w, Y(318) - slab)
H.wall("Panel", o, R, w, h, [band], .35, PANEL, "Panel")
for v0, v1 in ((404, 463), (318, 376)):
    q = (band[0], Y(v1) - slab, band[2], Y(v0) - slab); curtain(o, R, *q, 6, [], .045, deep=.26)
    for i in range(12):                                          # upright fins in front of the glass
        x_ = q[0] + (q[2] - q[0]) * (i + .5) / 12; H.bar("Frame", o, R, x_ - .02, x_ + .02, q[1], q[3], -.10, -.02)
H.bar("Trim", o, R, band[0], band[2], Y(404) - slab, Y(376) - slab, -.30, -.04)
u0, u1 = X(206), X(324)                                           # white frame round the curtain wall
g = (X(219) - u0, Y(475) - slab, X(312) - u0, Y(253) - slab)
H.wall("Trim", (u0, slab, .10), R, u1 - u0, h, [g], .22);
curtain((u0, slab, .10), R, *g, 6, [Y(v) - slab for v in (447, 420, 391, 364, 335, 306, 279)], .055, "Trim", .16)
H.sheet("Trim", rect(0, 0, .12, h), (u0, slab, 0), F, (0, 1, 0)); H.sheet("Trim", rect(0, 0, .10 - zs, h), (u1, slab, .10), B, (0, 1, 0))
H.sheet("Panel", rect(0, 0, -zs, h), (x0, slab, zs), F, (0, 1, 0), PANEL)
box("Panel", u1, x1, Y(316), top, zs, -.02, PANEL, skip="b"); H.sheet("Trim", rect(0, 0, X(337) - u1 + .2, h), (u1 - .2, slab, zs), R, (0, 1, 0))
H.sheet("Wall", rect(0, 0, x1 - x0, top - roof + .4), (x1, roof - .4, zs), L, (0, 1, 0))
box("Trim", x0 - .18, x1 + .16, Y(248), Y(238), zs - .16, .30); H.box("Trim", x0 - .10, x1 + .08, Y(253), Y(248), zs - .08, .20, skip="t")

# --- the rest of the house ----------------------------------------------------------------------------------------
side = lambda a, b, c, d: (Z(a) - zb, Y(d), Z(b) - zb, Y(c))
wins = [side(a, b, c, d) for a, b in ((441, 475), (495, 512)) for c, d in ((322, 370), (408, 455))]
low = Z(528)                                                    # the carport ends here
H.wall("Wall", (x0, slab, zb), F, zs - zb, roof - slab, [(a, b - slab, c, d - slab) for a, b, c, d in wins])
H.wall("Wall", (x0, 0, zb), F, low - zb, slab)
for i, q in enumerate(wins):
    H.window((x0, 0, zb), F, *q, 2 if i < 2 else 1, .28, "Dark"); H.bar("Trim", (x0, 0, zb), F, q[0] - .14, q[2] + .14, q[3] + .05, q[3] + .15, 0, .34); H.bar("Trim", (x0, 0, zb), F, q[0] - .06, q[2] + .06, q[1] - .07, q[1], 0, .07)
k = (xp - x0) / 252; rx = lambda u: (u - 1038) * k                 # behind: x runs the other way, from the right hand wall
rear = [(1045, 1065, 327, 341, 1), (1045, 1065, 413, 427, 1), *[(a, b, c, d, m) for a, b, m in ((1098, 1132, 2), (1145, 1163, 1)) for c, d in ((322, 370), (408, 455))], (1223, 1240, 411, 426, 1), (1042, 1067, 510, 565, 0), (1242, 1280, 510, 565, 0)]
holes = [(rx(a), max(Y(d), .02), rx(b), Y(c)) for a, b, c, d, _ in rear]
H.wall("Wall", (xp, 0, zb), L, xp - x0, roof, holes)
for q, (a, b, c, d, m) in zip(holes, rear):
    if m:
        H.window((xp, 0, zb), L, *q, m, .28 if d - c > 20 else 0, "Dark")
    else:
        H.bar("Unit", (xp, 0, zb), L, q[0], q[2], q[1], q[3], -.10, -.05); n_ = 2 if b - a > 30 else 1
        for i in range(n_):
            w_ = (q[2] - q[0]) / n_; H.bar("Trim", (xp, 0, zb), L, q[0] + w_ * i + .12, q[0] + w_ * (i + 1) - .12, .25, q[3] - .2, -.05, -.03); H.bar("Metal", (xp, 0, zb), L, q[0] + w_ * i + (.08 if i else w_ - .12), q[0] + w_ * i + (.12 if i else w_ - .08), 1.0, 1.2, -.05, .0)
    H.bar("Trim", (xp, 0, zb), L, q[0] - .1, q[2] + .1, q[3] + .04, q[3] + .12, 0, .34 if m else .5)
ac = lambda o, a, x, y: (H.bar("Unit", o, a, x, x + .8, y, y + .56, .08, .38), H.bar("Dark", o, a, x + .1, x + .52, y + .07, y + .49, .38, .385), H.bar("Dark", o, a, x + .05, x + .1, y - .06, y, 0, .36), H.bar("Dark", o, a, x + .7, x + .75, y - .06, y, 0, .36))
ac((xp, 0, zb), L, rx(1043), Y(502))
rz = lambda u: (981 - u) * S                                      # the right hand side: a tall narrow window and a door
o = (xp + .30, 0, zs); dz = lambda u: zs - (zb + rz(u))
win, door = (dz(911), Y(470), dz(934), Y(321)), (dz(947), .02, dz(969), Y(510))
H.wall("Wall", o, B, zs - zb, roof + .35, [win, door]); H.window(o, B, *win, 1, 0, "Frame", deep=.12)
for i in range(1, 5):
    y_ = win[1] + (win[3] - win[1]) * i / 5; H.bar("Frame", o, B, win[0], win[2], y_ - .025, y_ + .025, -.12, -.06)
for q in ((win[0] - .08, win[0], win[1] - .08, win[3] + .08), (win[2], win[2] + .08, win[1] - .08, win[3] + .08), (win[0], win[2], win[3], win[3] + .08), (win[0], win[2], win[1] - .08, win[1])):
    H.bar("Trim", o, B, *q, 0, .07)
H.bar("Unit", o, B, door[0], door[2], door[1], door[3], -.10, -.05); H.bar("Glass", o, B, door[0] + .2, door[2] - .2, .5, door[3] - .3, -.05, -.04); H.bar("Metal", o, B, door[0] + .07, door[0] + .11, 1, 1.2, -.05, 0); H.bar("Trim", o, B, door[0] - .12, door[2] + .12, door[3] + .05, door[3] + .13, 0, .5)
box("Wall", xp, xp + .30, slab, roof + .35, zs - .001, zs, skip="lrtdb"); H.sheet("Wall", rect(0, 0, .30, roof + .35), (xp, 0, zs), R, (0, 1, 0)); H.sheet("Trim", rect(0, 0, .30, .30), (xp, roof + .35, zs), R, B)
H.sheet("Trim", rect(0, 0, .30, zs - zb), (xp, roof + .35, zs), R, B); H.sheet("Wall", rect(0, 0, .30, roof + .35), (xp + .30, 0, zb), L, (0, 1, 0)); H.sheet("Wall", rect(0, 0, zs - zb, .6), (xp, roof - .25, zb), F, (0, 1, 0))
zr = zs - .9; ow = (x1 - .15, slab, zr); ww = xp - x1 + .15           # set back beside the glass front: a tall window
q = (.28, .10, ww - .02, Y(322) - slab); H.wall("Wall", ow, R, ww, roof - slab, [q]); curtain(ow, R, *q, 1, [Y(v) - slab for v in (436, 408, 380, 351)], .05, "Dark", .08)
H.sheet("Wall", rect(0, 0, .9, roof - slab), (x1, slab, zs), B, (0, 1, 0)); H.sheet("Wall", rect(0, 0, .9, roof - slab), (xp, slab, zr), F, (0, 1, 0))

# --- roof -----------------------------------------------------------------------------------------------------------
box("Roof", x0 + .15, xp, roof - .36, roof - .30, zb + .15, zs, 2.5, skip="d"); H.sheet("Roof", rect(0, 0, ww, .95), (x1 - .15, roof - .02, zs), R, B)
for a in ((x0, x0 + .16, zb, zs), (x0, xp, zb, zb + .16)):
    box("Trim", a[0] - .04, a[1] + .04, roof, roof + .07, a[2] - .04, a[3] + .04); box("Wall", a[0] + .01, a[1], roof - .4, roof, a[2] + .01, a[3], skip="d")
tx, tz = lambda u: x0 + (u - 1337) * (xp - x0) / 236, lambda v: zb + (v - 243) * .0425
a, b, c, d = x0 + .02, tx(1397), Z(436), Z(498)
box("Wall", a, b, roof - .3, Y(243), c, d, skip="d"); box("Trim", a - .12, b + .12, Y(243), Y(238), c - .12, d + .12)
H.bar("Unit", (b, roof - .3, d), B, .5, 1.35, .05, 1.35, 0, .04)
for (x_, z_, s) in ((tx(1532), tz(280), .8), (tx(1445), tz(259), .38)):   # skylights
    box("Trim", x_ - s, x_ + s, roof - .3, roof + .05, z_ - s, z_ + s, skip="d"); t = s - .08; e = roof + .05; p = (x_, e + s * .5, z_)
    for q in (((x_ - t, e, z_ + t), (x_ + t, e, z_ + t)), ((x_ + t, e, z_ + t), (x_ + t, e, z_ - t)), ((x_ + t, e, z_ - t), (x_ - t, e, z_ - t)), ((x_ - t, e, z_ - t), (x_ - t, e, z_ + t))):
        H.slope([*q, p], 9, 0, "Glass"); H.rod("Trim", q[0], p, .02, 6)
for i, z_ in enumerate((tz(318), tz(338))):
    H.bar("Unit", (xp - .35, roof - .3, z_), B, 0, .78, .1, .72, 0, .34); H.bar("Dark", (xp - .69, roof - .3, z_ - .78), F, .1, .55, .16, .66, 0, .005)
H.lathe("Tank", (tx(1440), roof - .3, tz(300)), [(0, 0), (0, .52), (.95, .52), (1.12, .30), (1.18, .16), (1.2, 0)], 20)
H.lathe("Tank", (tx(1470), roof - .3, tz(262)), [(0, 0), (0, .42), (.75, .42), (.9, .24), (.95, .14), (.96, 0)], 20)
ax_ = xp - rx(1256); H.rod("Metal", (ax_, roof - .3, zb + .5), (ax_, Y(222), zb + .5), .03, 6); H.rod("Metal", (ax_ - .35, Y(230), zb + .5), (ax_ + .35, Y(230), zb + .5), .018, 6); H.rod("Metal", (ax_ - .25, Y(236), zb + .5), (ax_ + .25, Y(236), zb + .5), .018, 6)

# --- ground floor ------------------------------------------------------------------------------------------------------
e0, e1, ze = X(221), X(309), -1.75                               # the entrance stands back under the slab
box("Trim", X(85), X(305), Y(490), slab, low, .45); box("Trim", X(83), X(306), Y(481), Y(476), low, .55)
H.sheet("Shade", rect(0, 0, X(305) - x0, .55 - low), (x0, Y(490) - .01, low), R, F)
box("Floor", X(76), xp + .3, 0, .04, zb, 3.4, 2.0, skip="d")
pil = [(X(88), X(101), -.32, .25), (X(206), X(219), -.32, .25), (X(88), X(101), Z(560) - .1, Z(560) + .4), (X(206), X(219), Z(560) - .1, Z(560) + .4)]
for a, b, c, d in pil:
    box("Stone", a, b, .04, Y(490), c, d, 1.1, skip="td")
H.wall("Wall", (x0, 0, low), R, X(213) - x0, Y(490)); H.sheet("Wall", rect(0, 0, ze - low, Y(490)), (X(213), 0, ze), B, (0, 1, 0))
H.sheet("Wall", rect(0, 0, ze - low, Y(490)), (X(212), 0, low), F, (0, 1, 0)); H.sheet("Wall", rect(0, 0, .2, Y(490)), (X(212), 0, ze), R, (0, 1, 0))
sz = lambda i: ze + 1.35 - .32 * i                                 # two steps up to the doors
for i in range(2):
    box("Floor", X(219), e1 + .1, 0, .04 + .13 * (i + 1), ze - .2, sz(i), 1.0, skip="db")
o = (X(219), .30, ze); w = e1 - X(219) + .1; H.wall("Trim", o, R, w, Y(490) - .30, [(.12, 0, w - .10, Y(499) - .3)], .12)
q = (.12, 0, w - .10, Y(499) - .3); t = Y(511) - .3; H.window(o, R, *q, 4, 0, "Frame", .10, .06); H.bar("Frame", o, R, q[0], q[2], t - .04, t + .04, -.10, -.03)
m = (q[0] + q[2]) / 2; dw = (q[2] - q[0]) / 4                      # double doors in the middle
for s in (-1, 1):
    a, b = sorted((m, m + s * dw)); [H.bar("Metal", o, R, *k_, -.04, 0) for k_ in ((a, a + .07, 0, t), (b - .07, b, 0, t), (a, b, 0, .10), (a, b, t - .09, t))]
    H.bar("Metal", o, R, m + s * .11 - .018, m + s * .11 + .018, .55, 1.65, .02, .055)
for x_, z_ in ((X(130), -1.6), (X(170), -1.6), (X(150), -3.6), (X(243), -.9), (X(285), -.9)):
    H.lathe("Lamp", (x_, Y(490) - .035, z_), [(0, 0), (0, .09), (.02, .10)], 14)
H.bar("Dark", (X(206), 0, .25), R, .18, .34, 1.9, 2.25, 0, .10); H.bar("Lamp", (X(206), 0, .25), R, .20, .32, 1.86, 1.9, .02, .08)

# the white box at the right, with a glass corner over its planter
bx0, bx1, bz = X(306), xp + .30, 1.55; cap0, cap1 = Y(480), Y(466)
box("Trim", bx0 - .22, bx1 + .02, cap0, cap1, zr, bz + .25)
gy0, gy1 = Y(532), Y(484); gx = X(332)
H.wall("Wall", (bx0, 0, bz), R, bx1 - bx0, cap0, [(.0001, gy0, gx - bx0, gy1)], .06); H.wall("Wall", (bx0, 0, ze), F, bz - ze, cap0, [(bz - ze - .95, gy0, bz - ze, gy1)], .06)
H.sheet("Wall", rect(0, 0, bz - zs, cap0), (bx1, 0, bz), B, (0, 1, 0))
H.window((bx0, 0, bz), R, .02, gy0, gx - bx0, gy1, 1, .2, "Frame", .03, .04); H.window((bx0, 0, ze), F, bz - ze - .95, gy0, bz - ze - .02, gy1, 1, .2, "Frame", .03, .04)
wx0, wx1 = bx1 + .02, bx1 + .28; box("Wall", wx0, wx1, 0, Y(455), zs - .3, 3.3, skip="d"); box("Trim", wx0 - .03, wx1 + .03, Y(455), Y(455) + .07, zs - .33, 3.33)
lx0, lx1 = X(76), X(82); box("Wall", lx0, lx1, 0, Y(500), zb, 3.3, skip="d"); box("Trim", lx0 - .03, lx1 + .03, Y(500), Y(500) + .07, zb - .03, 3.33)


def planter(a, b, c, d, h, n, seed):
    box("Stone", a, b, 0, h, c, d, 1.1, skip="td"); box("Soil", a + .08, b - .08, h - .08, h - .05, c + .08, d - .08, skip="d")
    for q_ in ((a, b, c, c + .08), (a, b, d - .08, d), (a, a + .08, c + .08, d - .08), (b - .08, b, c + .08, d - .08)):
        box("Dark", q_[0], q_[1], h - .06, h + .02, q_[2], q_[3], skip="d")
    plants(H, a + .15, b - .15, c + .15, d - .15, h - .05, n, seed)


planter(bx0 + .05, bx1 - .02, bz + .02, bz + .95, .52, 34, 2); planter(lx1 + .02, lx1 + .72, 1.0, 3.2, .42, 26, 5)

# --- lettering ----------------------------------------------------------------------------------------------------------
f1, f2 = (ImageFont.truetype(BOLD, s) for s in (190, 118)); a, b = "PT.", "OBET MULTI"; w1, w2 = f1.getlength(a), f2.getlength(b)
im = Image.new("RGBA", (int(w1 + w2 + 60), 210), (240, 242, 244, 0)); d = ImageDraw.Draw(im); d.text((8, 178), a, (240, 242, 244, 255), f1, "ls"); d.text((w1 + 36, 178), b, (240, 242, 244, 255), f2, "ls")
w = X(201) - X(93); h = w * im.height / im.width; H.picture("Sign", im, (X(93), Y(301), .035), R, w, h, .4)
sh = Image.new("RGBA", im.size, (8, 14, 26, 0)); sh.putalpha(im.getchannel("A").point(lambda v: v * .55)); H.picture("SignShade", sh, (X(93) + .035, Y(301) - .035, .008), R, w, h, .9)

E1 = roof + .35
H.save(sys.argv[1], dict(name="kantor-tiga-lantai", kind="building", size=[round(wx1 - lx0, 2), round(Y(222), 2), round(3.33 - zb, 2)],
                         blocks=[[x0, X(213), zb - .1, low + .1, E1], [X(212), xp + .32, zb - .1, ze + .1, E1], [bx0 - .02, wx1, ze, bz + 1.0, cap1], [wx0, wx1, bz, 3.33, Y(455)], [lx0, lx1, zb, 3.33, Y(500)], [lx1, lx1 + .72, 1.0, 3.2, .45], *[[a - .02, b + .02, c - .02, d + .02, slab] for a, b, c, d in pil]],
                         floors=[[lx0, wx1, zb, 3.4, .04], *[[X(219), e1 + .1, ze - .2, sz(i), .04 + .13 * (i + 1)] for i in range(2)]], entrance=[round(X(264), 2), .30, round(ze + .5, 2)], stand=[round(X(245), 2), 0, 5.2]))
