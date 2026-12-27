"""A 24-hour minimarket with its car park: a cream box with a striped sign, a glass front one can walk through, shelves, chillers, a till, an ATM booth and a sign on a post.
.03 m to a pixel of the sheet's front view. `use()` shuts and opens the doors and the lights. The posters are the materials Iklan and Iklan2, so an advertiser can take them."""
import sys
from barang import *

H = Store(); M, box, bar, k = H.M, H.box, H.bar, .03; r = H.r
RED, BLU, YEL = (206, 38, 44), (30, 92, 176), (246, 190, 40); lin = lambda c: tuple((v / 255) ** 2.2 for v in c)
M("Plaster", image=stained((232, 226, 208), 21, amount=.3), rough=.9); M("Inner", image=stained((240, 240, 236), 22, amount=.08), rough=.9); M("Pave", image=stained((168, 168, 164), 23, amount=.45), rough=.92); M("Asphalt", image=stained((112, 113, 116), 24, amount=.5), rough=.95); M("Tile", image=tiles((226, 226, 222), 512, 4, 4, .75, .010), rough=.25, coat=.3); M("Zinc", image=image((120, 126, 132), noise(512, (40, .04), (9, .03), (1.2, .02), seed=5)), rough=.45, metal=.35)
M("Red", lin(RED), .55); M("Blue", lin(BLU), .55); M("Yellow", lin(YEL), .55); M("Frame", (.36, .39, .42), .4, .5); M("Post", (.30, .33, .36), .5, .4); M("Metal", (.50, .51, .53), .4, .6); M("Line", (.80, .80, .78), .8); M("Steelbox", (.40, .43, .45), .5, .3); M("Top", (.55, .56, .57), .3, .8)
M("Cola", (.10, .02, .015), .15); M("Teh", (.42, .16, .03), .15); M("Water", (.55, .72, .82), .12); M("Orange", (.85, .32, .02), .15); M("Soda", (.06, .36, .12), .15); M("Cap", (.75, .08, .07), .4)
H.fl = FL = .15; HW, D, IN, DZ = 6.10, 8.40, .16, 2.40; X = lambda u: (u - 333) * k; Y = lambda v: FL + (463 - v) * k; EH, PH = Y(308), Y(266)

# --- pavement in a U round the car park --------------------------------------------------------------------------------------------------------------------------------------------
AO, AI, AZ, ZB = HW + 1.25, HW - .55, 6.60, -D - .7; q = np.linspace(0, np.pi, 11)
arm = lambda s: [(s * ((AO + AI) / 2 - s * 0 + (AO - AI) / 2 * np.cos(t)), AZ - .4 + .4 * np.sin(t)) for t in q]                      # the round end of an arm, from its outer to its inner side
path = [(-AO, ZB), (-AO, AZ - .6)] + arm(-1) + [(-AI, DZ + .25), (-AI + .10, DZ + .07), (-AI + .28, DZ), (AI - .28, DZ), (AI - .10, DZ + .07), (AI, DZ + .25)] + arm(1)[::-1] + [(AO, AZ - .6), (AO, ZB)]
H.kerb(path, l=.52, h=FL + .004); s = Polygon(path).buffer(-.10); H.sheet("Pave", affinity.scale(s, 1, -1, origin=(0, 0)), (0, FL, 0), R, B, 3.2, .8)
H.sheet("Asphalt", rect(-AI - .05, -AZ + .2, AI + .05, -DZ + .1), (0, .012, 0), R, B, 3.2, .8); [H.sheet("Line", rect(-.045, 0, .045, 3.5), (x, .016, AZ - .35), R, B, 1, 1) for x in np.linspace(-AI + .1, AI - .1, 6)]
for a in np.linspace(-AI + .1, AI - .1, 6)[:-1]:                                             # two wheel stops to a bay
    for o in (.62, 1.48):
        x = a + o; H.solid("Yellow" if o < 1 else "Line", Polygon([(0, 0), (.13, 0), (.10, .10), (.03, .10)]), (x + .25, .012, DZ + .62), F, UP, .0) if 0 else box("Yellow", x - .25, x + .25, .012, .10, DZ + .50, DZ + .62)
H.floor(-AO, AO, ZB, DZ, FL); [H.floor(min(s * AO, s * AI), max(s * AO, s * AI), DZ, AZ - .1, FL) for s in (-1, 1)]

# --- walls ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
WB, WT, DT = FL + .10, Y(371), Y(391); w0, w1, w2, w3, d0, d1 = (X(u) + HW for u in (147, 263, 405, 519, 274, 388)); lo = [(-HW, 0, 0), (HW, 0, 0), (HW, 0, -D), (-HW, 0, -D)]; lz = (D - 7.05, D - 5.25, Y(390), Y(371)); rd = (6.45, 7.45, FL, Y(392))
front, right, back, left = (lo[0], R), (lo[1], B), (lo[2], L), (lo[3], F); H.shell("Plaster", "Inner", *front, 2 * HW, [(w0, w1, WB, WT), (d0, d1, FL, WT), (w2, w3, WB, WT)], FL, PH, IN); H.shell("Plaster", "Inner", *right, D, [], FL, EH, IN); H.shell("Plaster", "Inner", *left, D, [lz], FL, EH, IN); H.shell("Plaster", "Inner", *back, 2 * HW, [], FL, EH, IN)
box("Plaster", -HW, HW, EH - .3, PH, -.62, -.30, 3.2, .8, skip="f"); [box("Plaster", s * HW - (.32 if s > 0 else 0), s * HW + (0 if s > 0 else .32), EH - .3, PH, -.32, -.10, 3.2, .8, skip="fb") for s in (-1, 1)]; box("Plaster", -HW - .05, HW + .05, PH, PH + .10, -.67, .05, 3.2, .8)
for o, a, l in (right, left, back)[:0] or ((right[0], B, D), (left[0], F, D), (back[0], L, 2 * HW)):                        # the thicker band round the top and the dark plinth
    bar("Plaster", o, a, -.06 if a is not L else -.06, l + .06, Y(349), EH, -.02, .06); bar("Zinc", o, a, -.06, l + .06, EH, EH + .05, -.16, .08); bar("Post", o, a, 0, l, FL, FL + .16, 0, .012)
for u in (133, 146, 263, 274, 388, 405, 519, 535):                                            # joints in the front
    pass
[bar("Post", *front, X(u) + HW - .006, X(u) + HW + .006, a_, b_, -.01, .002) for u in (173, 254, 333, 412, 494) for a_, b_ in ((Y(349), Y(332)), (Y(287), PH))]
yz = Y(349) + .06; H.sheet("Inner", rect(0, 0, 2 * HW - .3, D - .3), (-HW + .15, yz, -D + .15), R, F, 3.2, .8); H.sheet("Tile", rect(0, 0, 2 * HW - .3, D - .3), (-HW + .15, FL + .004, -.15), R, B, 1.6, .8)
for x0, x1, m in ((w0, w1, 4), (w2, w3, 4)):
    H.panes(*front, x0, x1, WB, WT, m, WT - DT, sill=False)
H.panes(*left, *lz, 6, t=.04); [bar("Frame", *left, lz[0], lz[1], y, y + .012, -.06, .0) for y in np.linspace(lz[2] + .08, lz[3] - .08, 5)]

# --- front doors: fixed glass at both sides, two leaves between --------------------------------------------------------------------------------------------------------------------------------------
e0, e1 = X(304), X(361); a0, a1 = d0 - HW, d1 - HW
for q in ((d0, d0 + .06, FL, WT), (d1 - .06, d1, FL, WT), (d0, d1, WT - .06, WT), (d0, d1, DT - .03, DT + .04), (e0 + HW - .06, e0 + HW, FL, DT), (e1 + HW, e1 + HW + .06, FL, DT), (d0, e0 + HW, FL, FL + .10), (e1 + HW, d1, FL, FL + .10), ((d0 + d1) / 2 - .02, (d0 + d1) / 2 + .02, DT, WT), (e0 + HW - .05, e0 + HW - .01, DT, WT), (e1 + HW + .01, e1 + HW + .05, DT, WT)):
    bar("Frame", *front, *q, -.12, -.0)
for q in ((a0, a1, DT, WT), (a0, e0, FL + .1, DT), (e1, a1, FL + .1, DT)):
    H.quad("Glass", *((x, y, -.06) for x, y in ((q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3]))))
H.leaves(e0 + .005, e1 - .005, FL, DT - FL - .04, grip="Metal"); box("Black", -.85, .85, FL + .001, FL + .014, .25, .95)
for x0, x1 in ((w0 - HW + .05, w1 - HW - .05), (a0 + .06, e0 - .06), (e1 + .06, a1 - .06), (w2 - HW + .05, w3 - HW - .05)):     # stripes stuck on the glass
    for i, m in enumerate(("Yellow", "Blue", "Red")):
        y = Y(434) + i * .13; H.quad(m, (x0, y, -.064), (x1, y, -.064), (x1, y + .13, -.064), (x0, y + .13, -.064), both=True)
def poster(kind):
    im = Image.new("RGB", (480, 640), (252, 240, 214) if kind else (250, 206, 52)); q = ImageDraw.Draw(im); c = RED if kind == 0 else BLU; q.rectangle((0, 0, 480, 130), fill=c); q.text((240, 68), ("PROMO JSM", "HEMAT GILA")[kind], (255, 255, 255), f_(70), "mm")
    if kind:
        q.rounded_rectangle((150, 200, 330, 440), 24, fill=(236, 120, 30)); q.rectangle((150, 270, 330, 360), fill=(255, 240, 190)); q.text((240, 316), "KERIPIK", RED, f_(38), "mm"); q.text((240, 520), "BELI 1", BLU, f_(64), "mm"); q.text((240, 590), "MIKIR 2x", RED, f_(64), "mm")
    else:
        q.ellipse((100, 180, 380, 420), fill=(255, 250, 236)); q.ellipse((130, 210, 350, 390), fill=(226, 150, 50)); [q.arc((150 + i * 14, 225 + i * 8, 330 - i * 8, 375 - i * 10), i * 40, i * 40 + 230, fill=(250, 214, 110), width=9) for i in range(8)]; q.text((240, 490), "MIE KILAT", RED, f_(70), "mm"); q.text((240, 575), "Rp3.100", (20, 20, 20), f_(84), "mm")
    return im
ps = [poster(0), poster(1)]
for u, i in ((233, 0), (414, 1), (451, 0)):
    H.print_(("Iklan", "Iklan2")[i], ps[i], (X(u), Y(419), -.055), R, .62, .83)
im = Image.new("RGB", (300, 420), (252, 252, 250)); q = ImageDraw.Draw(im); q.rectangle((0, 0, 300, 110), fill=RED); q.text((150, 58), "BUKA", (255, 255, 255), f_(84), "mm"); q.text((150, 210), "24", BLU, f_(170), "mm"); q.text((150, 340), "JAM", BLU, f_(96), "mm"); H.print_("Jam", im, (X(367), Y(417), -.055), R, .40, .56)

# --- striped fascia and the name ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
fx, f0, f1 = HW + .06, Y(330), Y(288); box("White", -fx, fx, f0, f1, -.02, .12, 1, 1.5); h = (f1 - f0 - .16) / 3
for i, m in enumerate(("Yellow", "Blue", "Red")):
    y = f0 + .05 + i * (h + .03); box(m, -fx - .004, fx + .004, y, y + h, -.02, .126, 1, 1.5, skip="b")
def board(w, h, sub=True, bands=False):
    im = Image.new("RGB", (w, h), (252, 252, 250)); q = ImageDraw.Draw(im); s = h
    if bands:
        t = h / 100; q.rectangle((0, 0, w, 20 * t), fill=RED); q.rectangle((0, 70 * t, w, 80 * t), fill=YEL); q.rectangle((0, 82 * t, w, h), fill=BLU)
    while q.textlength("MINIMARKET", f_(s)) > w * .90:
        s -= 4
    q.text((w / 2, h * (.45 if bands else .40)), "MINIMARKET", RED, f_(s), "mm")
    if sub:
        s = h // 5
        while q.textlength("BELANJA PUAS, HARGA HEMAT  •  24 JAM", f_(s, BOLD)) > w * .84:
            s -= 2
        q.text((w / 2, h * .78), "BELANJA PUAS, HARGA HEMAT  •  24 JAM", (24, 28, 40), f_(s, BOLD), "mm")
    return im
b0, b1, c0, c1 = X(251), X(415), Y(332.5), Y(284); H.solid("Blue", rect(b0 + .12, c0 + .12, b1 - .12, c1 - .12).buffer(.12), (0, 0, .10), R, UP, .16, grid=5); im = board(1640, 460); H.print_("Sign", im, (b0 + .09, c0 + .09, .264), R, b1 - b0 - .18, c1 - c0 - .18, glow=.9)

# --- canopy ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
cx0, cx1, cz, ch, cl = X(259), X(547), 2.30, Y(349), Y(361); d = np.array([0, ch - cl, -cz]); ln = np.linalg.norm(d); d /= ln; W = cx1 - cx0; H.ribbed("Zinc", (cx0, cl + .06, cz), R, d, W, ln, [(0, 0), (.5, 0), (.6, .03), (.9, .03), (1, 0)], .20, 1.6, step=1., both=True)
box("Post", cx0, cx1, cl - .06, cl + .05, cz - .06, cz); box("Post", cx0, cx1, ch - .10, ch + .02, .0, .06)
for x in (cx0 + .03, *np.linspace(cx0, cx1, 8)[1:-1], cx1 - .03):
    H.rod("Post", (x, cl + .02, cz - .03), (x, ch, .03), .025, 6)
for x in (X(265), X(401), X(541)):
    H.rod("Post", (x, FL, cz - .12), (x, cl, cz - .12), .045, 12); H.lathe("Post", (x, FL, cz - .12), [(0, .10), (.02, .10), (.03, .05)], 12); H.rod("Post", (x, cl - .45, cz - .12), (x, cl + .06, cz - .75), .02, 6); H.block(x - .05, x + .05, cz - .17, cz - .07, cl)

# --- ATM booth -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
ax0, ax1, az, at_ = X(137), X(181), 1.20, Y(379); ah = at_ - .46; box("Post", ax0, ax1, FL, FL + .08, .02, az); box("Blue", ax0 - .04, ax1 + .04, ah, at_, .02, az + .05, 1, 1.5); H.solid("White", word("ATM", .26, BLACK, (0, 0), .5), ((ax0 + ax1) / 2, ah + .10, az + .05), R, UP, .02); H.solid("White", word("ATM", .26, BLACK, (0, 0), .5), (ax1 + .04, ah + .10, az / 2), B, UP, .02); H.solid("White", word("ATM", .26, BLACK, (0, 0), .5), (ax0 - .04, ah + .10, az / 2), F, UP, .02)
for x in (ax0, ax1 - .05):
    for z in (.02, az - .05):
        box("Frame", x, x + .05, FL + .08, ah, z, z + .05, 1, 3)
[H.quad("Glass", *((x, y, z) for y, z in ((FL + .08, az), (FL + .08, .05), (ah, .05), (ah, az)))) for x in (ax0 + .025, ax1 - .025)]; box("Frame", ax0 + .05, ax0 + .30, FL + .08, ah, az - .035, az - .015, 1, 3); H.quad("Glass", *((x, y, az - .02) for x, y in ((ax0 + .34, FL + .10), (ax1 - .05, FL + .10), (ax1 - .05, ah), (ax0 + .34, ah)))) if 0 else None
ac = (ax0 + ax1) / 2; m0, m1 = ac - .34, ac + .34; y = FL + .08; prof = [(0, 0), (.62, 0), (.62, .72), (.50, .82), (.46, .96), (.34, 1.30), (.34, 1.42), (.50, 1.50), (.50, 1.72), (0, 1.72)]; H.solid("Steelbox", Polygon([(-a, b) for a, b in prof]), (m0, y, .06), B, UP, 0.0) if 0 else H.solid("Steelbox", Polygon(prof), (m1, y, .06), F, UP, -(m1 - m0)) if 0 else H.solid("Steelbox", affinity.scale(Polygon(prof), -1, 1, origin=(0, 0)), (m0, y, .06), B, UP, m1 - m0, back=True)
im = Image.new("RGB", (480, 420), (20, 66, 140)); q = ImageDraw.Draw(im); q.text((240, 80), "BANK CELENGAN", (255, 220, 120), f_(50), "mm"); q.text((240, 170), "Saldo Anda", (230, 240, 250), f_(44, MEDIUM), "mm"); q.text((240, 240), "Rp 12.500", (255, 255, 255), f_(76), "mm"); q.text((240, 345), "Tarik minimal Rp50.000", (190, 210, 236), f_(36, MEDIUM), "mm")
sl = unit(np.array([[0, .34, -.12]]))[0]; H.print_("Layar", im, (ac - .20, y + .985, .06 + .462), R, .40, .30, sl, .3, .8); im = Image.new("RGB", (560, 160), (24, 84, 168)); ImageDraw.Draw(im).text((280, 80), "BANK CELENGAN", (255, 255, 255), f_(64), "mm"); H.print_("Bank", im, (ac - .30, y + 1.52, .563), R, .60, .17, glow=.6)
kp = unit(np.array([[0, .10, -.12]]))[0]; kn = np.cross(R, kp)
for i in range(4):
    for j in range(3):
        c = np.array([ac - .10 + j * .055, y + .735, .06 + .605]) + kp * (.012 + i * .034) + kn * .004; H.quad("White", c, c + np.array(R) * .042, c + np.array(R) * .042 + kp * .026, c + kp * .026)
box("Black", ac + .10, ac + .24, y + .60, y + .64, .675, .685); box("Black", ac - .22, ac + .22, y + .40, y + .47, .675, .684); H.lathe("Post", (ax0 + .20, y, .95), [(0, 0), (0, .10), (.30, .12), (.30, .10), (.05, .09), (.05, 0)], 16)
H.block(ax0, ax1, .02, .72, at_); [H.block(x, x + .05, .02, az, at_) for x in (ax0, ax1 - .05)]

# --- bench, bin, low wall, sign on its post --------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def bench(c, faces, l=1.7):
    f = np.array(faces, float); a = np.array([f[2], 0, -f[0]]); v = lambda s, t, h: np.array([c[0], FL + h, c[1]]) + a * s + f * t
    for e in (-1, 1):
        s = e * (l / 2 - .16); H.bent("Black", [v(s, .20, 0), v(s, .17, .24), v(s, .20, .42)], .022, 6, step=.1); H.bent("Black", [v(s, -.22, 0), v(s, -.16, .24), v(s, -.19, .42), v(s, -.30, .84)], .022, 6, step=.1); H.rod("Black", v(s, .20, .415), v(s, -.19, .415), .02, 6); H.bent("Black", [v(s, -.24, .62), v(s, .0, .64), v(s, .19, .62), v(s, .20, .42)], .016, 6, step=.08)
    n = np.array(UP, float); t = unit((np.array(UP) * .42 - f * .11)[None])[0]
    for i in range(5):
        p = v(-l / 2, .20 - i * .085, .425); q_ = p + a * l; g = f * .072
        for z in ((p, q_, q_ - g, p - g),):
            w_ = [x + n * .026 for x in z]; H.quad("Slat", *w_); H.quad("Slat", p, q_, w_[1], w_[0]); H.quad("Slat", *[z[j] for j in (3, 2, 1, 0)]); H.quad("Slat", z[2], z[3], w_[3], w_[2])
    for i in range(3):
        p = v(-l / 2, -.20, .52) + t * i * .115; q_ = p + a * l; g = t * .085; nn = np.cross(a, t) * .024; w_ = [x + nn for x in (p, q_, q_ + g, p + g)]; H.quad("Slat", *w_, both=True); H.quad("Slat", w_[3], w_[2], q_ + g, p + g, both=True); H.quad("Slat", q_, p, p + g, q_ + g)
    for s in (-.45, .45):
        x = v(s, .02, 0); H.info["seats"].append([round(x[0], 3), FL, round(x[2], 3), round(float(np.arctan2(f[0], f[2])), 3)])
    e = [v(s, t_, 0) for s in (-l / 2, l / 2) for t_ in (-.28, .22)]; H.block(min(x[0] for x in e), max(x[0] for x in e), min(x[2] for x in e), max(x[2] for x in e), FL + .45)
M("Slat", image=wood((92, 90, 88), seed=5), rough=.7); H.info.setdefault("seats", []); bench((4.35, .62), (0, 0, 1), 1.8); bench((6.65, 1.75), (-1, 0, 0), 1.7)
bx = X(414); H.lathe("Post", (bx, FL, .55), [(0, 0), (0, .19), (.56, .22), (.58, .235), (.62, .235), (.80, .20), (.86, .12), (.87, 0)], 20); H.solid("Black", rect(-.12, 0, .12, .11), (bx, FL + .64, .55 + .19), R, UP, .035); H.block(bx - .22, bx + .22, .33, .77, FL + .85)
wx = AO - .30; box("Plaster", wx, wx + .14, FL, Y(420), -.2, DZ + .9, 3.2, .8, skip="d"); box("Zinc", wx - .03, wx + .17, Y(420), Y(420) + .05, -.23, DZ + .93); H.block(wx, wx + .14, -.2, DZ + .9, Y(420)); box("Plaster", HW, wx, FL, Y(420), -.2, -.06, 3.2, .8, skip="d"); box("Zinc", HW, wx, Y(420), Y(420) + .05, -.23, -.03); H.block(HW, wx, -.2, -.06, Y(420))
px, pz, yaw, sw, sh, sy = (AO + AI) / 2 + .1, 4.6, -.45, 2.5, 1.5, 5.0; H.rod("Post", (px, FL, pz), (px, sy + .1, pz), .10, 16); box("Post", px - .26, px + .26, FL, FL + .05, pz - .26, pz + .26); H.block(px - .2, px + .2, pz - .2, pz + .2, 5)
f = np.array([np.sin(yaw), 0, np.cos(yaw)]); a = np.array([f[2], 0, -f[0]])
for g in (0, np.pi / 2, np.pi, -np.pi / 2):
    c = np.array([np.cos(g), 0, np.sin(g)]); s = np.array([-c[2], 0, c[0]]) * .008
    for e in (1, -1):
        H.quad("Post", *(np.array([px, FL + .05, pz]) + v for v in ((c * .24 + s, c * .08 + s, c * .08 + s + [0, .26, 0], c * .10 + s + [0, .26, 0]))), both=True)
H.solid("Post", rect(-sw / 2 + .16, .16, sw / 2 - .16, sh - .16).buffer(.16), np.array([px, sy, pz]) - f * .17, a, UP, .34, grid=5, back=True); im = board(1200, 700, False, True)
for s in (1, -1):
    H.print_("Pylon", im, np.array([px, sy + .09, pz]) + f * s * .175 - a * s * (sw / 2 - .09), a * s, sw - .18, sh - .18, glow=.9)

# --- sides: coolers, cabinet, pipes, meters, service door --------------------------------------------------------------------------------------------------------------------------------------------------------------------
for z, y in ((-4.45, FL + .10), (-3.25, FL + .10), (-3.25, FL + .78)):
    H.cooler(*left, D + z, y, .88, .60, .32, .22)
[box("Post", -HW - .34, -HW, FL, FL + .10, z, z + .06) for z in (-4.35, -3.7, -3.15, -2.5)]; H.block(-HW - .38, -HW, -4.45, -2.37, FL + 1.4); H.bent("Frame", [(-HW - .10, FL + 1.38, -2.75), (-HW - .06, FL + 1.6, -2.62), (-HW - .06, 2.4, -2.62), (-HW - .06, Y(352), -2.62)], .035, 8, step=.3)
bar("Steelbox", *left, D - 1.85, D - .95, FL, Y(405), .0, .42); bar("Post", *left, D - 1.89, D - .91, Y(405), Y(405) + .05, 0, .46); bar("Post", *left, D - 1.405, D - 1.395, FL + .1, Y(408), .42, .424); bar("Black", *left, D - 1.36, D - 1.33, FL + .9, FL + 1.1, .42, .45); [bar("Post", *left, D - 1.75, D - 1.5, FL + y, FL + y + .015, .42, .426) for y in (.25, .30, .35, .40)]; H.block(-HW - .46, -HW, -1.9, -.9, FL + 2)
for q in ((rd[0], rd[0] + .06, FL, rd[3]), (rd[1] - .06, rd[1], FL, rd[3]), (rd[0], rd[1], rd[3] - .06, rd[3])):
    bar("Post", *right, *q, 0, .05)
bar("Steelbox", *right, rd[0] + .06, rd[1] - .06, FL + .01, rd[3] - .06, 0, .03); [bar("Post", *right, rd[0] + .25, rd[1] - .25, FL + .25 + i * .05, FL + .27 + i * .05, .03, .04) for i in range(6)]; bar("Metal", *right, rd[1] - .19, rd[1] - .15, FL + .95, FL + 1.12, .03, .07); bar("Plaster", *right, rd[0] - .2, rd[1] + .2, rd[3] + .12, rd[3] + .20, 0, .55); bar("Pave", *right, rd[0] - .1, rd[1] + .1, FL, FL + .06, 0, .5)
for x, y, w, h_ in ((5.05, 1.45, .42, .72), (5.62, 1.55, .32, .50)):
    bar("Steelbox", *right, x, x + w, y, y + h_, 0, .15); bar("Glass", *right, x + .08, x + w - .08, y + h_ * .5, y + h_ - .08, .15, .154); H.bent("Metal", [(HW + .04, y, -x - w / 2), (HW + .04, y - .12, -x - w / 2), (HW + .04, y - .16, -x - w / 2 - .1)], .015, 6, step=.05)
H.bent("Metal", [(HW + .04, 2.15, -5.26), (HW + .04, 3.40, -5.26), (HW + .04, 3.45, -5.2), (HW + .04, 3.45, -1.9)], .017, 6, step=.2); H.rod("Metal", (HW + .09, 3.43, -1.9), (HW + .09, EH, -1.9), .017, 6)
for s in (-1, 1):                                                                             # rain pipes at the back
    H.rod("Metal", (s * (HW + .11), EH - .02, -D + .15), (s * (HW + .11), FL + .02, -D + .15), .045, 9); [box("Metal", *sorted((s * HW, s * (HW + .16))), y, y + .03, -D + .10, -D + .20) for y in (.8, 2.2, 4.2)]

# --- roof behind the parapet ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
rz0, rz1, rh = -D + .35, -.62, Y(277); rm = (rz0 + rz1) / 2; e = np.array([[0, rh - EH, -(rz1 - rm)]]); ln = np.linalg.norm(e)
for s in (1, -1):
    o = np.array([-s * (HW - .3), EH + .02, rm + s * (rz1 - rm)]); H.ribbed("Zinc", o, np.array(R) * s, unit(np.array([[0, rh - EH, -s * (rz1 - rm)]]))[0], 2 * HW - .6, ln, [(0, 0), (.4, 0), (.5, .04), (.9, .04), (1, 0)], .28, 1.6, step=1.)
H.rod("Zinc", (-HW + .3, rh + .03, rm), (HW - .3, rh + .03, rm), .08, 10); g = [(0, 0), (rz1 - rz0, 0), ((rz1 - rz0) / 2, rh - EH)]; H.sheet("Plaster", Polygon(g), (-HW + .32, EH + .02, rz0), F, UP, 3.2, .8); H.sheet("Plaster", Polygon(g), (HW - .32, EH + .02, rz1), B, UP, 3.2, .8); H.sheet("Zinc", rect(0, 0, 2 * HW, D - .5), (-HW, EH + .01, -.4), R, B, 1.6, .8)
for x in (2.9, 4.1):
    box("Post", x, x + .9, 5.05, 5.12, -7.35, -6.75); H.cooler((x + .9, 0, -7.3), L, 0, 5.12, .88, .60, .32, .22)

# --- inside -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
xi, zi = HW - IN, -D + IN
for x in (-3.75, -1.65, .45):
    H.island(x, -6.35, -2.75, FL)
H.island(2.45, -6.35, -5.05, FL); H.rack(-xi, -xi + .40, -7.30, -1.30, FL, (1, 0, 0), (.16, .54, .90, 1.24, 1.56, 1.86), 2.15); H.block(-xi, -xi + .4, -7.3, -1.3, FL + 2.1); H.chiller(-5.0, .76, zi, FL); H.rack(.90, 3.30, zi, zi + .40, FL, (0, 0, 1), (.16, .54, .90, 1.24, 1.56), 1.88); H.block(.9, 3.3, zi, zi + .4, FL + 1.9)
strip = Image.new("RGB", (1200, 60), BLU); q = ImageDraw.Draw(strip); [q.text((150 + i * 300, 30), "MINUMAN DINGIN", (255, 255, 255), f_(30), "mm") for i in range(4)]; H.print_("Dingin", strip, (-5.0, FL + 2.05, zi + .60), R, 5.76, .22, glow=.6)
for a_, b_, y0, y1, m in ((zi, zi + .012, 2.55, 2.68, "Red"), (zi, zi + .012, 2.68, 2.81, "Blue"), (zi, zi + .012, 2.81, 2.94, "Yellow")):
    box(m, -xi, xi, y0, y1, a_, b_, 1, 2); box(m, -xi, -xi + .012, y0, y1, zi, -IN, 1, 2); box(m, xi - .012, xi, y0, y1, zi, -IN, 1, 2)
gx, gz0, gz1 = 3.95, -4.3, -1.25; gy = FL + .92; box("White", gx, gx + .62, FL + .08, gy - .04, gz0, gz1, 1, .8); box("Black", gx + .04, gx + .60, FL, FL + .08, gz0 + .03, gz1 - .03); box("Rack", gx - .04, gx + .66, gy - .04, gy, gz0 - .03, gz1 + .03, 1, .8); H.block(gx - .04, gx + .66, gz0 - .03, gz1 + .03, gy)
for i, m in enumerate(("Yellow", "Blue", "Red")):
    box(m, gx - .006, gx, FL + .30 + i * .11, FL + .41 + i * .11, gz0, gz1, 1, 1.5)
for z in (-3.45, -2.05):                                                                       # two tills
    box("Black", gx + .18, gx + .50, gy, gy + .10, z - .20, z + .20); H.rod("Black", (gx + .30, gy + .1, z), (gx + .30, gy + .30, z), .02, 8); box("Black", gx + .28, gx + .32, gy + .24, gy + .54, z - .22, z + .22); H.quad("Screen", (gx + .322, gy + .26, z + .20), (gx + .322, gy + .26, z - .20), (gx + .322, gy + .52, z - .20), (gx + .322, gy + .52, z + .20)); box("Steelbox", gx + .12, gx + .26, gy, gy + .12, z + .30, z + .46); H.rod("Black", (gx + .12, gy, z - .36), (gx + .12, gy + .16, z - .36), .012, 6); box("Black", gx + .08, gx + .16, gy + .14, gy + .20, z - .40, z - .32)
M("Screen", (.10, .30, .55), .3); H.rack(gx - .32, gx - .02, -3.10, -2.40, FL, (-1, 0, 0), (.16, .42, .66), .90); H.block(gx - .32, gx, -3.1, -2.4, FL + .9)
H.rack(xi - .36, xi, -4.6, -1.0, FL + .90, (-1, 0, 0), (.03, .32, .60, .88), 1.20); box("White", xi - .40, xi, FL, FL + .90, -4.6, -1.0, 1, .8); H.block(xi - .4, xi, -4.6, -1.0, FL + 2)
dd = D - 7.0; o = (HW - IN, 0, -D); wx0 = 3.9; box("Post", wx0, wx0 + .92, FL, FL + 2.12, zi, zi + .04); box("Blue", wx0 + .06, wx0 + .86, FL + .01, FL + 2.06, zi + .04, zi + .055); box("Metal", wx0 + .12, wx0 + .15, FL + .95, FL + 1.12, zi + .055, zi + .10); im = Image.new("RGB", (400, 130), (250, 250, 248)); q = ImageDraw.Draw(im); q.text((200, 40), "GUDANG", RED, f_(50), "mm"); q.text((200, 96), "Khusus karyawan", (30, 30, 40), f_(36, BOLD), "mm"); H.print_("Gudang", im, (wx0 + .24, FL + 1.5, zi + .057), R, .46, .15)
fx0, fz = -4.7, -.95; box("White", fx0, fx0 + 1.5, FL + .06, FL + .82, fz - .32, fz + .32, 1, .8, skip="t"); box("Blue", fx0 - .004, fx0 + 1.504, FL + .30, FL + .52, fz - .324, fz + .324, 1, 1.5); [box("Frame", *q_) for q_ in ((fx0, fx0 + 1.5, FL + .82, FL + .86, fz - .32, fz - .27), (fx0, fx0 + 1.5, FL + .82, FL + .86, fz + .27, fz + .32), (fx0, fx0 + .05, FL + .82, FL + .86, fz - .27, fz + .27), (fx0 + 1.45, fx0 + 1.5, FL + .82, FL + .86, fz - .27, fz + .27))]; H.quad("Glass", (fx0, FL + .85, fz + .3), (fx0 + 1.5, FL + .85, fz + .3), (fx0 + 1.5, FL + .85, fz - .3), (fx0, FL + .85, fz - .3)); box("Rack", fx0 + .04, fx0 + 1.46, FL + .54, FL + .56, fz - .28, fz + .28); H.block(fx0, fx0 + 1.5, fz - .32, fz + .32, FL + .85)   # ice cream chest
for i in range(9):
    for j in range(3):
        c = np.array([fx0 + .16 + i * .15, FL + .56, fz + .24 - j * .18]); H.packet([15, 17, 16, 2][(i // 2 + j) % 4], c, (0, 0, 1), .12, .10, .14)
for i in range(6):                                                                             # shopping baskets
    y = FL + .02 + i * .055; x, z = -1.75, -.75; [H.quad("Red", *p, both=True) for p in (((x - .20, y, z + .13), (x + .20, y, z + .13), (x + .23, y + .20, z + .16), (x - .23, y + .20, z + .16)), ((x + .20, y, z - .13), (x - .20, y, z - .13), (x - .23, y + .20, z - .16), (x + .23, y + .20, z - .16)), ((x + .20, y, z + .13), (x + .20, y, z - .13), (x + .23, y + .20, z - .16), (x + .23, y + .20, z + .16)), ((x - .20, y, z - .13), (x - .20, y, z + .13), (x - .23, y + .20, z + .16), (x - .23, y + .20, z - .16)))]
H.block(-2.0, -1.5, -.93, -.57, FL + .5)
for x in (-4.6, -2.7, -.6, 1.5, 3.4, 5.1):
    for z in (-1.6, -4.0, -6.6):
        box("Lamp", x - .09, x + .09, yz - .05, yz - .01, z - .6, z + .6, 1, 2); box("White", x - .12, x + .12, yz - .03, yz, z - .63, z + .63, 1, 2)
for x, m, t in ((-2.7, "Lorong1", "1  MIE • SNACK"), (-.6, "Lorong2", "2  SABUN • SAMPO"), (1.5, "Lorong3", "3  DAPUR • BAYI")):       # signs over the aisles
    im = Image.new("RGB", (640, 170), BLU); q = ImageDraw.Draw(im); q.rectangle((0, 140, 640, 170), fill=YEL); q.text((320, 72), t, (255, 255, 255), f_(62), "mm"); H.print_(m, im, (x - .60, 2.55, -2.90), R, 1.2, .32); H.quad("Blue", (x + .6, 2.55, -2.91), (x - .6, 2.55, -2.91), (x - .6, 2.87, -2.91), (x + .6, 2.87, -2.91)); [H.rod("Metal", (x + s * .5, 2.87, -2.905), (x + s * .5, yz, -2.905), .005, 4) for s in (-1, 1)]
H.stock()

for q in ((-HW, HW, -D, zi), (-HW, -xi, -D, 0), (xi, HW, -D, 0), (-HW, e0, -IN, 0), (e1, HW, -IN, 0)):
    H.block(*q, 3.4)
H.finish(sys.argv[1], "minimarket", (2 * AO, sy + sh, AZ - ZB), (.2, 0, 7.4), use=dict(on="Buka toko", off="Tutup toko"), open=True, plain=("Goods", "Iklan", "Iklan2", "Jam", "Sign", "Pylon", "Glass", "Layar", "Bank", "Dingin", "Gudang", "Lorong1", "Lorong2", "Lorong3", "Cola", "Teh", "Water", "Orange", "Soda", "Cap", "Price", "Line"))
