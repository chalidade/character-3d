"""Warteg: a small eating house with a three-shelf glass case in the front window, an L-shaped counter with stools and a long table inside.
.0155 m to a pixel of the sheet's front view. One can walk in; `use()` shuts and opens the front door and the lamps, `seats` are the stools and benches."""
import sys
from masakan import *

H = Eatery(); M, box, P = H.M, H.box, H.P; H.sachets(); r = H.r; k = .0155
M("Plaster", image=stained((104, 190, 168), 3, amount=.55), rough=.9); M("Low", image=stained((82, 126, 176), 7, amount=.6), rough=.9); M("Bare", image=stained((216, 207, 188), 11, amount=.8), rough=.95); M("Inner", image=stained((220, 215, 198), 8, amount=.4), rough=.95); M("Concrete", image=stained((164, 162, 156), 5, amount=.8), rough=.95)
M("Block", image=tiles((158, 156, 150), cols=8, rows=16, line=.6, joint=.008, vary=.05), rough=.95); M("Tile", image=tiles((206, 206, 200), cols=4, rows=4, line=.62, joint=.012, vary=.015), rough=.4, coat=.15)
M("Wood", image=wood((158, 110, 66)), rough=.75); M("Dark", image=wood((112, 76, 46), seed=6), rough=.8); M("Top", image=wood((184, 130, 80), seed=9), rough=.45, coat=.15); M("Zinc", image=image((158, 162, 164), noise(512, (40, .05), (9, .04), (1.2, .03), seed=4)), rough=.5, metal=.45)
M("Door", (.50, .52, .53), .5, .2); M("Pipe", (.50, .51, .52), .5, .4); M("GasGreen", (.27, .40, .035), .4, coat=.3); M("Metal", (.45, .46, .47), .4, .6); M("Bucket", (.16, .30, .40), .45); M("Tin", (.05, .20, .48), .35, coat=.3)
H.fl = FL = .20; HW, D, IN = 2.92, 4.4, .12; ZF, X1 = 1.25, 3.45; X = lambda u: (u - 323.5) * k; Y = lambda v: FL + (480 - v) * k
roof = lambda z: 3.90 + z * .20; SPLIT = Y(421)                                         # underside of the roof; the lower part of the walls is blue

# --- slab: tiled in front, a ramp at the door -------------------------------------------------------------------------------------------------
box("Concrete", -X1, X1, 0, FL - .004, -D - .30, ZF, 2.6, .8, skip="d"); H.sheet("Tile", rect(0, 0, 2 * X1, ZF), (-X1, FL, ZF), R, B, 1.2, .8); H.sheet("Tile", rect(0, 0, 2 * HW - .2, D - .1), (-HW + .1, FL, 0), R, B, 1.2, .8); H.sheet("Concrete", rect(0, 0, 2 * X1, .32), (-X1, FL, -D + .02), R, B, 2.6, .8)
for s in (-1, 1):
    H.sheet("Concrete", rect(0, 0, X1 - HW + .02, D), (min(s * X1, s * (HW - .02)), FL, 0), R, B, 2.6, .8)
rx0, rx1 = X(350), X(425); q = lambda x: [(x, 0, ZF + .62), (x, 0, ZF), (x, FL, ZF)]
H.quad("Tile", (rx0, .004, ZF + .62), (rx1, .004, ZF + .62), (rx1, FL, ZF), (rx0, FL, ZF), 1.2); H.solid("Concrete", Polygon([(-ZF - .62, 0), (-ZF, 0), (-ZF, FL - .004)]), (rx1 - .01, 0, 0), B, UP, .01); H.solid("Concrete", Polygon([(ZF, 0), (ZF + .62, 0), (ZF, FL - .004)]), (rx0 + .01, 0, 0), F, UP, .01)
H.floor(-X1, X1, -D - .30, ZF, FL); H.floor(rx0, rx1, ZF, ZF + .62, FL, 0, "z")

# --- walls: turquoise over blue ------------------------------------------------------------------------------------------------------------------
def wall(o, a, x0, x1, y0, t0, t1=None, up="Plaster", low="Low"):
    t1 = t0 if t1 is None else t1
    if y0 < SPLIT < min(t0, t1):
        H.tall(o, a, x0, x1, y0, SPLIT, SPLIT, mat=low); H.tall(o, a, x0, x1, SPLIT, t0, t1, mat=up)
    else:
        H.tall(o, a, x0, x1, y0, t0, t1, mat=low if min(t0, t1) <= SPLIT + .001 else up)
def reveal(o, a, x0, x1, y0, y1, mat="Plaster", sill=True):
    """The inner faces of an opening."""
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); p = lambda s, y, d: o + a * s + UP * np.array(y) - n * d
    H.quad(mat, p(x0, y0, 0), p(x0, y0, IN), p(x0, y1, IN), p(x0, y1, 0), 3.2); H.quad(mat, p(x1, y0, IN), p(x1, y0, 0), p(x1, y1, 0), p(x1, y1, IN), 3.2); H.quad(mat, p(x0, y1, 0), p(x0, y1, IN), p(x1, y1, IN), p(x1, y1, 0), 3.2)
    if sill:
        H.quad(mat, p(x0, y0, IN), p(x0, y0, 0), p(x1, y0, 0), p(x1, y0, IN), 3.2)
front, left, right, back = ((-HW, 0, 0), R), ((-HW, 0, -D), F), ((HW, 0, 0), B), ((HW, 0, -D), L)
w0, w1, wy0, wy1 = X(162) + HW, X(328) + HW, Y(425), Y(357); d0, d1, dy = X(354) + HW, X(419) + HW, Y(333); top = roof(0)
wall(*front, 0, w0, FL, top); wall(*front, w0, w1, FL, wy0); wall(*front, w0, w1, wy1, top); wall(*front, w1, d0, FL, top); wall(*front, d0, d1, dy, top); wall(*front, d1, 2 * HW, FL, top); reveal(*front, w0, w1, wy0, wy1); reveal(*front, d0, d1, FL, dy, sill=False)
rt = 2.84                                                                             # top of the plaster on the sides; corrugated sheet in the gable above it
half = 2.20; wall(*left, half, D, FL, rt); H.tall(*left, 0, half, FL, SPLIT + .02, SPLIT + .02, mat="Block"); H.tall(*left, 0, half, SPLIT + .02, rt, rt, mat="Bare"); wall(*back, 0, 2 * HW, FL, rt, up="Bare", low="Bare")
b0, b1, by = 3.10, 4.05, Y(349); wall(*right, 0, b0, FL, rt); wall(*right, b0, b1, by, rt); wall(*right, b1, D, FL, rt); reveal(*right, b0, b1, FL, by, sill=False)
RIB = [(0, 0), (.30, 0), (.38, .018), (.62, .018), (.70, 0), (1, 0)]
for (o, a), up in ((left, 1), (right, 0)):                                              # gables: strips of sheet, cut along the slope
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); m = 26; w = D / m
    for i in range(m):
        t = [roof(-D + s) if up else roof(-s) for s in (w * i, w * i + w)]; e = .012 * (i % 2)
        H.quad("Zinc", *(o + a * s + n * (e - .03) + UP * np.array(y) for s, y in ((w * i, rt), (w * i + w, rt), (w * i + w, t[1]), (w * i, t[0]))), 1.6); H.quad("Inner", *(o + a * s - n * .06 + UP * np.array(y) for s, y in ((w * i + w, rt), (w * i, rt), (w * i, t[0]), (w * i + w, t[1]))), 3.2)
    H.bar("Wood", o, a, -.02, D + .02, rt - .10, rt + .02, -IN - .01, .035)
    for s in (.0, half, D - .0) if up else (0.02, D - .02):
        H.bar("Wood", o, a, s - .06, s + .06, FL if up and s < 3 else rt, rt - .1 if up and s < 3 else (roof(-D + s) if up else roof(-s)) - .02, -.05, .03)
H.tall(*back, 0, 2 * HW, rt, roof(-D), roof(-D), mat="Zinc")
def louvre(o, a, x0, x1, y0, y1, n=6):
    o, a = np.array(o, float), np.array(a, float); nn = np.cross(a, UP); H.bar("Black", o, a, x0, x1, y0, y1, -.02, .003); xm = (x0 + x1) / 2
    for c in ((x0 - .04, x0, y0 - .04, y1 + .04), (x1, x1 + .04, y0 - .04, y1 + .04), (x0, x1, y0 - .04, y0), (x0, x1, y1, y1 + .04), (xm - .02, xm + .02, y0, y1)):
        H.bar("Dark", o, a, *c, 0, .045)
    for i in range(n):
        y = y0 + (y1 - y0) * (i + .1) / n; h = (y1 - y0) / n * .8; H.quad("Dark", o + a * x0 + nn * .040 + UP * np.array(y), o + a * x1 + nn * .040 + UP * np.array(y), o + a * x1 + nn * .008 + UP * np.array(y + h), o + a * x0 + nn * .008 + UP * np.array(y + h), .5, both=True)
louvre(*left, half + .14, D - .12, Y(345), Y(314)); louvre(*right, .12, 2.0, Y(345), Y(314))
H.bar("Black", *front, w0, w1, Y(342), Y(331), 0, .004); [H.bar("Low", *front, *c, 0, .035) for c in ((w0 - .03, w1 + .03, Y(331), Y(331) + .04), (w0 - .03, w1 + .03, Y(342) - .04, Y(342)), *((w0 + (w1 - w0) * i / 3 - .02, w0 + (w1 - w0) * i / 3 + .02, Y(342), Y(331)) for i in range(4)))]

# --- roofs ------------------------------------------------------------------------------------------------------------------------------------------
zb, zt = -D - .55, .40; sl = unit(np.array([[0, .20, 1.]]))[0]; l = (zt - zb) / sl[2]; ov = HW + .42; H.zinc(np.array([ov, roof(zb) + .10, zb]), L, sl, 2 * ov, l); H.rafters(np.linspace(-HW - .34, HW + .34, 7), roof, zb, sl, l)
for z in (zt - .03, zb + .05):
    P(-HW - .40, HW + .40, roof(z) - .015, roof(z) + .085, z - .02, z + .02)
H.canopy((-HW - .28, 0, 0), R, 2 * HW + .56, 1.12, Y(325), Y(303), (.30, X(341) + HW + .28, 2 * HW + .26))
gz = zb - .02; gy = roof(zb) - .02; a = np.linspace(np.pi, 2 * np.pi, 7); g = np.array([[(x, gy + .06 * np.sin(t), gz + .06 * np.cos(t)) for t in a] for x in (-HW - .44, HW + .44)]); H.put("Pipe", turn_in(*skin(g, False))); g = g[::-1]; H.put("Pipe", turn_in(*skin(g, False)))
for s in (-1, 1):                                                                       # rain pipes at the back corners
    x = s * (HW + .10); H.bent("Pipe", [(x + s * .25, gy - .05, gz), (x + s * .20, gy - .20, gz + .05), (x, gy - .42, -D + .02), (x, gy - .60, -D + .06), (x, 1.4, -D + .06), (x, FL + .12, -D + .06), (x + s * .10, FL + .06, -D + .06)], .045, 10, step=.3); [H.turned("Pipe", (x, y, -D + .06), UP, [(-.03, 0), (-.03, .056), (.03, .056), (.03, 0)], 12) for y in (.9, 2.0)]
cx, cz = -HW - .17, -D + 1.05; H.bar("Pipe", (-HW, 0, -D), F, .88, 1.22, Y(347), Y(325), 0, .02); H.bent("Pipe", [(-HW - .01, Y(337), cz), (cx + .03, Y(337), cz), (cx, Y(331), cz), (cx, Y(318), cz), (cx, 4.0, cz)], .085, 16, step=.2); H.turned("Pipe", (cx, 4.0, cz), UP, [(0, .085), (.0, .10), (.03, .10), (.03, .085), (.12, .085), (.12, .0)], 18); H.turned("Pipe", (cx, 4.17, cz), UP, [(0, 0), (0, .16), (.012, .16), (.13, 0)], 18); [H.rod("Pipe", (cx + .07 * np.cos(t), 4.05, cz + .07 * np.sin(t)), (cx + .07 * np.cos(t), 4.19, cz + .07 * np.sin(t)), .006, 5) for t in (0, 2.1, 4.2)]
H.turned("Black", (cx, 3.43, cz), UP, [(-.01, .10), (-.01, .15), (.01, .15), (.01, .10)], 18)

# --- the window case: three shelves of food -----------------------------------------------------------------------------------------------------------
c0, c1 = X(162) + .02, X(328) - .02; box("Concrete", X(156), X(334), wy0 - .06, wy0, -IN - .34, .16, 1.6)
rows = [["Rendang", "Kentang", "Kangkung", "tahu", "Balado", "perkedel"], ["tahu", "ayam", "Kentang", "Balado", "Capcay", "telur"], ["perkedel", "Orek", "Kangkung", "telur", "ayam", "Mie"]]
H.case(c0, c1, -IN - .30, .10, wy0, wy1 - wy0 - .03, .03, 3, rows, mullions=1); H.block(X(156), X(334), -IN - .36, .17, wy1, wy0 - .1)

# --- doors ----------------------------------------------------------------------------------------------------------------------------------------------
def steel_door(node, o, a, w, h, mesh, angle, hinge):
    """A flat steel door; mesh: its upper half is expanded metal."""
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); H.pivot(node, o + a * w * hinge, openAngle=angle); b = lambda *q, m="Door": H.bar(m, o, a, *q, node=node); m0 = h * .46
    if mesh:
        for q in ((0, .075, 0, h), (w - .075, w, 0, h), (.075, w - .075, h - .085, h), (.075, w - .075, m0 - .05, m0 + .04), (.075, w - .075, 0, .12)):
            b(*q, -.02, .02)
        b(.075, w - .075, .12, m0 - .05, -.008, .008); x0, x1, y0, y1 = .075, w - .075, m0 + .04, h - .085; s = .075
        for sg in (1, -1):
            for c in np.arange(-(y1 - y0), x1 - x0, s):
                t0, t1 = max(0, -c), min(y1 - y0, x1 - x0 - c)
                if t1 - t0 > .02:
                    f = (lambda t: x0 + c + t) if sg > 0 else (lambda t: x1 - c - t); H.rod("Iron", o + a * f(t0) + UP * np.array(y0 + t0), o + a * f(t1) + UP * np.array(y0 + t1), .0042, 4, node)
    else:
        b(0, w, 0, h, -.02, .02); [b(.08, w - .08, y0, y1, .02, .026) for y0, y1 in ((.12, h * .45), (h * .52, h - .10))]
    c = .06 if hinge else w - .06
    for z in (1, -1):
        b(c - .02, c + .02, m0 - .06, m0 + .10, min(z * .02, z * .028), max(z * .02, z * .028), m="Steel"); H.bent("Steel", [o + a * c + UP * np.array(m0 + .04) + n * z * .02, o + a * c + UP * np.array(m0 + .04) + n * z * .06, o + a * (c + (.10 if hinge else -.10)) + UP * np.array(m0 + .04) + n * z * .06], .009, 6, node, step=.05)
def frame(o, a, x0, x1, y0, y1, t=.05, mat="Door"):
    [H.bar(mat, o, a, *q, -IN - .01, .015) for q in ((x0, x0 + t, y0, y1), (x1 - t, x1, y0, y1), (x0 + t, x1 - t, y1 - t, y1))]
frame(*front, d0, d1, FL, dy); H.bar("Door", *front, d0 + .05, d1 - .05, Y(349), Y(349) + .05, -.10, .01); H.bar("Glass", *front, d0 + .05, d1 - .05, Y(349) + .05, dy - .05, -.05, -.04)
x0 = d0 - HW + .055; x1 = d1 - HW - .055; dh = Y(349) - FL - .02; steel_door("DoorF", (x0, FL + .015, -.075), R, x1 - x0, dh, True, 1.5, 0); frame(*right, b0, b1, FL, by); steel_door("DoorS", (HW - .05, FL + .015, -b0 - .055), B, b1 - b0 - .11, by - FL - .07, False, 1.4, 1)
H.info["shut"] = [[x0, x1, -.12, -.03, dy], [HW - .10, HW, -b1, -b0, by]]; H.block(x0 - .02, x0 + .05, -.98, -.13, dy); H.block(HW - .95, HW - .10, -b1 - .02, -b1 + .06, by)

# --- outside: bench, board with the menu, sink, tap, pipes, snacks ------------------------------------------------------------------------------------------
H.bench(((X(173) + X(318)) / 2, FL, .72), R, X(318) - X(173), F, 3)
im = Image.new("RGB", (520, 760), (34, 38, 40)); q = ImageDraw.Draw(im); rg = np.random.default_rng(3); q.text((260, 78), "MENU", (240, 236, 220), f_(84), "mm"); q.line((120, 132, 400, 132), fill=(220, 180, 90), width=5)
for i, (a, b) in enumerate((("Nasi rames", "13"), ("Nasi ayam", "17"), ("Nasi telur", "11"), ("Nasi ikan", "16"), ("Soto", "14"), ("Sayur saja", "7"), ("Es teh", "4"), ("Kerupuk", "2"))):
    q.text((44, 196 + i * 62), a, (232, 230, 220), f_(44, MEDIUM), "lm"); q.text((476, 196 + i * 62), b, (244, 206, 120), f_(46, BOLD), "rm")
q.text((260, 716), "Bungkus sama harganya", (170, 210, 190), f_(34, MEDIUM), "mm")
bx0, bx1, by0, by1 = X(441), X(485), Y(405), Y(346); H.print_("Papan", im, (bx0 + .03, by0 + .03, .022), R, bx1 - bx0 - .06, by1 - by0 - .06, rough=.85); [H.bar("Wood", *front, *(q_ + np.array([HW, HW, 0, 0])), 0, .035) for q_ in (np.array(c) for c in ((bx0, bx0 + .035, by0, by1), (bx1 - .035, bx1, by0, by1), (bx0 + .035, bx1 - .035, by0, by0 + .035), (bx0 + .035, bx1 - .035, by1 - .035, by1)))]; H.bar("Black", *front, bx0 + HW, bx1 + HW, by0, by1, .001, .018)
sx, sy = X(463), Y(430)                                                                    # hand basin with a tap and its trap
a_ = np.linspace(0, 2 * np.pi, 29); ring = lambda rx, rz, y, c=.24: np.stack([sx + rx * np.cos(a_), 0 * a_ + y, np.maximum(c + rz * -np.sin(a_), .0)], 1); H.put("White", turn_in(*skin(np.array([ring(.02, .02, sy - .17, .16), ring(.12, .10, sy - .16, .18), ring(.24, .19, sy - .06), ring(.27, .225, sy), ring(.27, .225, sy + .02), ring(.235, .185, sy + .02), ring(.20, .15, sy - .05), ring(.03, .03, sy - .10), ring(.0, .0, sy - .10)]))))
box("White", sx - .20, sx + .20, sy - .02, sy + .06, .0, .075); H.lathe("Steel", (sx, sy + .06, .04), [(0, 0), (0, .022), (.09, .016), (.09, 0)], 12); H.bent("Steel", [(sx, sy + .14, .04), (sx, sy + .20, .07), (sx, sy + .20, .13), (sx, sy + .15, .15)], .010, 8, step=.04); H.rod("Steel", (sx - .04, sy + .165, .04), (sx + .04, sy + .165, .04), .007, 6)
H.bent("Steel", [(sx, sy - .16, .16), (sx, sy - .30, .16), (sx, sy - .34, .12), (sx, sy - .30, .08), (sx, sy - .27, .03), (sx, sy - .27, .0)], .018, 10, step=.06); H.block(sx - .28, sx + .28, 0, .47, sy + .05); H.pail(X(489), FL, .24, "Bucket")
tx = HW + .10; H.bent("Pipe", [(tx, FL + .02, -.35), (tx, Y(456), -.35), (tx, Y(447), -.32), (tx, Y(447), -.22)], .02, 8, step=.08); H.lathe("Steel", (tx, Y(447), -.27), [(0, 0), (.0, .014), (.06, .012), (.06, 0)], 8); H.rod("Steel", (tx - .035, Y(447) + .06, -.27), (tx + .035, Y(447) + .06, -.27), .008, 6); H.bent("Steel", [(tx, Y(447), -.22), (tx, Y(447) - .05, -.18)], .012, 8)
px = HW + .035; H.bent("Pipe", [(px, Y(437), -.40), (px, Y(452), -.40), (px, Y(457), -.46), (px, Y(457), -.95), (px, Y(462), -1.0), (px, FL + .16, -1.0), (px, FL + .12, -1.06), (px, FL + .12, -2.6), (px, FL + .17, -2.65), (px, Y(448), -2.65)], .022, 8, step=.08)
hy = Y(325) - .06; px = -HW - .15                                                           # crackers at one end of the canopy, a cracker tin at the other
for i in range(5):
    H.crackers(px + (.13 if i % 2 else -.12) * (1 if i < 4 else .1), hy - .10 - .13 * (i // 2), .86 + .035 * (i % 3), 1.35)
H.rod("Iron", (px, hy + .03, .88), (px, hy - .10, .88), .005, 5); x, y, z = HW + .10, Y(397), .80; box("Tin", x - .20, x + .20, y, y + .50, z - .13, z + .13); box("Steel", x - .205, x + .205, y + .50, y + .53, z - .135, z + .135); H.lathe("Tin", (x, y + .53, z), [(0, 0), (0, .10), (.03, .10), (.03, 0)], 18); H.bent("Iron", [(x - .10, y + .53, z), (x, y + .72, z), (x + .10, y + .53, z)], .005, 5); H.rod("Iron", (x, y + .70, z), (x, hy + .03, z), .004, 4)
im = Image.new("RGB", (400, 440), (250, 236, 196)); q = ImageDraw.Draw(im); q.rectangle((0, 0, 400, 96), fill=(206, 60, 44)); q.text((200, 50), "KERUPUK", (255, 250, 236), f_(66), "mm"); q.ellipse((90, 130, 310, 350), fill=(226, 170, 84)); q.ellipse((140, 180, 260, 300), fill=(242, 210, 140)); q.text((200, 396), "Rp2.000", (60, 60, 90), f_(58), "mm"); H.print_("Pack", im, (x - .15, y + .08, z + .1315), R, .30, .34, rough=.4)
H.gas(-HW - .30, -D - .05, FL, .60); H.block(-HW - .46, -HW - .14, -D - .2, -D + .1, FL + .6)

# --- inside: long table at the window --------------------------------------------------------------------------------------------------------------------------
ty = FL + .75; tx0, tx1, tz0, tz1 = -HW + .22, X(338), -.98, -.58
for i in range(3):
    w = (tz1 - tz0) / 3; P(tx0, tx1, ty - .04, ty, tz0 + i * w, tz0 + i * w + w - .003, mat="Top")
for x in (tx0 + .10, tx1 - .10):
    for z in (tz0 + .05, tz1 - .05):
        P(x - .032, x + .032, FL, ty - .04, z - .03, z + .03, along="y")
    P(x - .015, x + .015, ty - .14, ty - .04, tz0 + .06, tz1 - .06, along="z"); P(x - .015, x + .015, FL + .18, FL + .23, tz0 + .06, tz1 - .06, along="z")
for z in (tz0 + .05, tz1 - .05):
    P(tx0 + .12, tx1 - .12, ty - .14, ty - .04, z - .012, z + .012)
H.block(tx0, tx1, tz0, tz1, ty); H.bench(((tx0 + tx1) / 2, FL, -1.42), R, 2.6, F, 4)
def tissue(x, z, y, c="Pink"):
    H.soft(c, (x, y + .045, z), (.20, .09, .11), .012, .3); g = [[(x + u * .04 * np.cos(v), y + .088 + .055 * u ** .5, z + u * .03 * np.sin(v)) for v in np.linspace(0, 2 * np.pi, 9)] for u in (.0, .5, 1.)]; H.put("White", turn_in(*skin(np.array(g)))); g = np.array(g)[::-1]; H.put("White", turn_in(*skin(g)))
def glass(x, z, y, n=1):
    for i in range(n):
        H.lathe("Glass", (x + .08 * i, y, z), [(0, 0), (0, .028), (.11, .034), (.11, .031), (.008, .025), (.008, 0)], 14)
def jug(x, z, y):
    H.lathe("Glass", (x, y, z), [(0, 0), (0, .06), (.18, .068), (.22, .06)], 20); H.lathe("Tin", (x, y + .215, z), [(0, 0), (0, .064), (.03, .062), (.04, 0)], 20); H.bent("Tin", [(x + .06, y + .19, z), (x + .12, y + .17, z), (x + .12, y + .07, z), (x + .06, y + .05, z)], .009, 6, step=.04)
def spoons(x, z, y):
    H.lathe("White", (x, y, z), [(0, 0), (0, .036), (.10, .042), (.10, .037), (.01, .03), (.01, 0)], 16)
    for i in range(8):
        a = i * 2.4; p = np.array([x + .016 * np.cos(a), y + .02, z + .016 * np.sin(a)]); q = p + [.02 * np.cos(a), .16, .02 * np.sin(a)]; H.rod("Steel", p, q, .003, 4); H.turned("Steel", q, (0, 0, 1), [(-.003, 0), (-.002, .012), (.002, .012), (.003, 0)], 8)
tissue(-2.2, -.78, ty); jug(-1.75, -.76, ty); glass(-1.55, -.72, ty, 3); tissue(-1.0, -.80, ty); spoons(-.72, -.76, ty); H.sauce(-.55, -.76, ty, "Black", "Pink", "White")

# --- the L-shaped counter: wooden top for the guests, steel trays behind it ------------------------------------------------------------------------------------------
cy = FL + 1.0; ax0, ax1, bz0, bz1 = -1.35, 1.45, -3.02, -2.55; yb = -D + IN + .02           # arm along the left, front towards the street
for i in range(3):
    w = .40 / 3; P(ax0, ax1, cy - .045, cy, bz1 - .40 + i * w, bz1 - .40 + i * w + w - .003, mat="Top"); P(ax0 + i * w, ax0 + i * w + w - .003, cy - .045, cy, yb, bz1 - .402, along="z", mat="Top")
n = 16
for i in range(n):                                                                          # upright boards
    w = (ax1 - ax0 - .16) / n; P(ax0 + .12 + i * w, ax0 + .12 + i * w + w - .004, FL + .06, cy - .045, bz1 - .14, bz1 - .12, along="y", mat=("Wood", "Dark", "Wood", "Wood")[i % 4]); w = (bz1 - .14 - yb) / 11
    if i < 11:
        P(ax0 + .12, ax0 + .14, FL + .06, cy - .045, yb + i * w, yb + i * w + w - .004, along="y", mat=("Wood", "Wood", "Dark")[i % 3])
box("Dark", ax0 + .13, ax1 - .02, FL, FL + .08, bz1 - .60, bz1 - .13); box("Dark", ax0 + .13, ax0 + .50, FL, FL + .08, yb, bz1 - .5); ty2 = cy - .02
box("Steel", ax0 + .40, ax1, ty2 - .04, ty2, bz1 - .86, bz1 - .40); box("Steel", ax0 + .40, ax0 + .86, ty2 - .04, ty2, -D + 1.0, bz1 - .86); box("Inner", ax0 + .42, ax1 - .02, FL + .08, ty2 - .04, bz1 - .80, bz1 - .78); box("Dark", ax1 - .04, ax1 - .02, FL, ty2 - .04, bz1 - .84, bz1 - .12, .42)
for i, d in enumerate(("Rendang", "Orek", "Balado", "Kentang", "telur", "Kangkung", "Capcay", "tahu", "ayam")):
    H.dish(d, ax0 + .56 + i * .272, bz1 - .63, ty2, .25, .38)
H.pot(ax0 + .62, -D + 1.24, ty2, .17, .22); H.stack("White", ax0 + .22, -D + .60, cy, 12, .11); H.stack("White", ax0 + .22, -D + .88, cy, 8, .11); H.block(ax0, ax1, bz1 - .88, bz1, cy + .3); H.block(ax0, ax0 + .88, yb, bz1 - .8, cy + .3)
for q in ((-.62, "Black"), (1.05, "Pink")):
    H.sauce(q[0], bz1 - .14, cy, q[1], "White", "White")
tissue(.2, bz1 - .15, cy); spoons(.5, bz1 - .14, cy); glass(.68, bz1 - .15, cy, 2); H.jar(-.20, bz1 - .16, cy, .20, .065); H.jar(-.02, bz1 - .16, cy, .20, .065, "Enamel")
[H.stool(x, bz1 + .40, (0, 0, -1)) for x in (-.95, -.35, .25, .85)]; [H.stool(ax0 - .40, z, (1, 0, 0)) for z in (-3.85, -3.20)]
sg = H.info["seats"]

# --- kitchen: stove and shelf at the back, sinks along the right wall -------------------------------------------------------------------------------------------------------
bz = -D + IN; ky = FL + .82; kx0, kx1 = -.25, 1.62; box("Tile", kx0, kx1, FL, ky - .04, bz, bz + .52, 1.2, .8, skip="bd"); box("Concrete", kx0 - .02, kx1 + .02, ky - .04, ky, bz, bz + .56, 1.6, .8); H.block(kx0, kx1, bz, bz + .56, ky + .4); H.sheet("Tile", rect(0, 0, 3.0, .62), (-.45, ky, bz + .004), R, UP, 1.2, .8)
box("Steel", .15, 1.02, ky, ky + .08, bz + .08, bz + .48)
for x in (.36, .80):
    H.lathe("Black", (x, ky + .08, bz + .28), [(0, 0), (0, .11), (.014, .11), (.018, .05), (.018, 0)], 20); H.turned("Black", (x, ky + .04, bz + .48), F, [(0, .022), (.02, .018), (.022, 0)], 12)
H.pot(.36, bz + .28, ky + .10, .17, .26); H.lathe("Black", (.80, ky + .095, bz + .28), [(0, 0), (.01, .07), (.05, .14), (.10, .185), (.104, .185), (.055, .135), (.03, .08), (.026, 0)], 28); H.lathe(H.food("Mie"), (.80, ky + .14, bz + .28), [(0, .125), (.02, .10), (.035, .05), (.04, 0)], 20)
H.pot(-.05, bz + .28, ky, .15, .20, "Enamel"); H.box("White", 1.18, 1.56, ky, ky + .30, bz + .10, bz + .44); H.lathe(H.food("Rice"), (1.37, ky + .30, bz + .27), [(0, 0), (0, .12), (.09, .15), (.11, .12), (.15, 0)], 24); H.lathe("Steel", (1.37, ky + .30, bz + .27), [(0, 0), (0, .13), (.10, .165), (.104, .16), (.02, .12), (.02, 0)], 24)
y = 1.98; P(-.2, 1.6, y, y + .03, bz, bz + .28); [H.bent("Iron", [(x, y, bz + .26), (x, y - .07, bz + .12), (x, y - .16, bz + .01)], .008, 5) for x in (0, 1.4)]; [H.jar(-.06 + i * .16, bz + .13, y + .03, .16, .055, ("Pink", "Enamel", "Black")[i % 3], ("Rice", "Rendang", "Fried", "Balado", "Orek")[i % 5]) for i in range(6)]; H.pot(1.05, bz + .14, y + .03, .10, .13); H.pot(1.36, bz + .14, y + .03, .11, .15, "Enamel")
for i, x in enumerate((-.10, .06, .22, 1.10, 1.26)):
    H.rod("Steel", (x, 1.90, bz + .03), (x, 1.62, bz + .03), .005, 5); H.turned("Steel", (x, 1.59, bz + .03), F, [(-.006, 0), (-.004, .034), (.004, .036), (.012, .02), (.012, 0)], 14)
fx, fz = 2.12, bz + .30; box("White", fx - .28, fx + .28, FL + .06, FL + 1.60, fz - .28, fz + .26); box("Black", fx - .26, fx + .26, FL, FL + .06, fz - .26, fz + .22); box("Steel", fx - .275, fx + .275, FL + 1.12, FL + 1.127, fz + .26, fz + .264); [box("Steel", fx - .23, fx - .205, a, b, fz + .27, fz + .295) for a, b in ((FL + 1.18, FL + 1.42), (FL + .72, FL + 1.06))]; H.block(fx - .28, fx + .28, fz - .30, fz + .28, FL + 1.65)
ex = HW - IN; s0, s1 = -2.95, -1.55; box("Tile", ex - .50, ex, FL, ky - .04, s0, s1, 1.2, .8, skip="b"); box("Steel", ex - .54, ex, ky - .04, ky, s0 - .02, s1 + .02); H.block(ex - .54, ex, s0, s1, ky + .3); H.sheet("Tile", rect(0, 0, s1 - s0, .5), (ex - .004, ky, s0), F, UP, 1.2, .8)
for z in (-2.60, -1.98):
    box("Black", ex - .43, ex - .11, ky + .001, ky + .003, z - .20, z + .20); [box("Steel", *q) for q in ((ex - .45, ex - .43, ky, ky + .012, z - .22, z + .22), (ex - .11, ex - .09, ky, ky + .012, z - .22, z + .22), (ex - .45, ex - .09, ky, ky + .012, z - .22, z - .20), (ex - .45, ex - .09, ky, ky + .012, z + .20, z + .22))]
    H.bent("Steel", [(ex - .05, ky, z), (ex - .05, ky + .22, z), (ex - .11, ky + .26, z), (ex - .19, ky + .19, z)], .011, 8, step=.05)
H.stack("White", ex - .25, -1.68, ky, 9, .10); H.bowls("Pink", ex - .27, -2.29, ky, 4, .075)
cxx = HW - .42; box("Dark", cxx - .30, cxx + .28, FL, FL + .85, -.62, -.16, .42); H.block(cxx - .3, cxx + .28, -.62, -.12, FL + 1.); box("Top", cxx - .32, cxx + .30, FL + .85, FL + .88, -.64, -.14); H.lathe("Tin", (cxx, FL + .88, -.38), [(0, 0), (0, .13), (.02, .135), (.33, .135), (.34, .05), (.40, .035), (.40, 0)], 24)          # a cupboard with the drinking water
for x, z in ((-1.4, -1.6), (1.2, -1.9), (.7, -3.5)):                                             # lamps under the roof
    y = 2.62; H.rod("Black", (x, y + .06, z), (x, roof(z) + .02, z), .004, 4); H.lathe("Black", (x, y, z), [(0, .014), (.05, .018), (.07, .010), (.07, 0)], 12); H.lathe("Lamp", (x, y - .085, z), [(0, 0), (.01, .02), (.035, .036), (.065, .028), (.088, .014)], 16)
hy = 2.10; H.rod("Iron", (.2, hy + .5, bz1 - .5), (1.4, hy + .5, bz1 - .5), .005, 5); [H.rod("Iron", (x, hy + .5, bz1 - .5), (x, roof(-3) + .02, bz1 - .5), .003, 4) for x in (.22, 1.38)]; [H.strip(.32 + .11 * i, bz1 - .5, hy + .49, i % 4, 4 + i % 2) for i in range(10)]

# --- the sign ------------------------------------------------------------------------------------------------------------------------------------------------------------------
sx0, sx1, sy0, sy1 = X(190), X(460), Y(295), Y(250); W_, H_ = 1700, round(1700 * (sy1 - sy0) / (sx1 - sx0)); im = Image.new("RGB", (W_, H_), (240, 232, 208)); q = ImageDraw.Draw(im); q.text((W_ // 2, H_ * .40), "WARTEG BAHAGIA", (168, 44, 38), f_(172), "mm"); q.text((W_ // 2, H_ * .80), "Sedia: Nasi Rames  •  Soto  •  Aneka Lauk-Pauk  •  Es Teh  •  Murah Meriah", (48, 40, 38), f_(44, BOLD), "mm")
a = np.asarray(im, float) * (1 + .5 * noise(1700, (60, .03), (12, .02), seed=9)[:H_, :, None]); box("Dark", sx0 - .02, sx1 + .02, sy0 - .02, sy1 + .02, .005, .045); H.print_("Banner", Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (sx0, sy0, .048), R, sx1 - sx0, sy1 - sy0, rough=.7)
for x in (sx0 + .05, sx1 - .05):
    for y in (sy0 + .05, sy1 - .05):
        H.turned("Steel", (x, y, .048), F, [(0, .016), (.004, .014), (.005, 0)], 12)

for q in ((-HW, HW, -D, -D + IN), (-HW, -HW + IN, -D, 0), (HW - IN, HW, -b0, 0), (HW - IN, HW, -D, -b1), (-HW, d0 - HW, -IN, 0), (d1 - HW, HW, -IN, 0)):
    H.block(*q, 3.)
H.finish(sys.argv[1], "warteg", (2 * X1, roof(zt) + .15, ZF + D + .6), (.95, 0, ZF + 1.7), use=dict(on="Buka warteg", off="Tutup warteg"), open=True, plain=("Banner", "Sachet", "Pack", "Papan", "Bag", "Glass"))
