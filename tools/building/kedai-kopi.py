"""Neighbourhood coffee house: brick walls under a dark metal gable roof, a veranda with string lights, a bar inside and a patio at the side.
.0205 m to a pixel of the sheet's front view. One can walk in; `use()` shuts and opens the front doors and the lights, `seats` are all chairs and benches."""
import sys
from taman import *

H = Terrace(); M, box, P = H.M, H.box, H.P; r = H.r; k = .0205
M("Plaster", image=bricks(), rough=.95); M("Inner", image=stained((226, 218, 202), 8, amount=.25), rough=.95); M("Concrete", image=stained((170, 167, 160), 5, amount=.5), rough=.9); M("Floor", image=stained((186, 180, 168), 15, amount=.35), rough=.6, coat=.1)
M("Wood", image=wood((142, 96, 60)), rough=.7); M("Dark", image=wood((104, 70, 46), seed=6), rough=.75); M("Top", image=wood((176, 120, 74), seed=9), rough=.45, coat=.15); M("Roof", image=image((62, 64, 68), noise(512, (40, .04), (9, .03), (1.2, .02), seed=4)), rough=.5, metal=.35); M("Frame", (.028, .030, .034), .5, .3); M("Cream", (.80, .70, .52), .6); M("Metal", (.45, .46, .47), .4, .6)
M("Hedge", (.035, .075, .025), .9, double=True); H.fl = FL = .22; HW, D, IN = 3.50, 4.80, .14; X = lambda u: (u - 315) * k; Y = lambda v: FL + (470 - v) * k
PX, ZF, ZP = 5.75, 1.80, -.35                                                           # right edge of the patio, front edge of the slab, front of the patio roof
EH, RH = 2.80, 4.62; rz = -D / 2; sl_ = (RH - EH) / (D / 2)                              # height of the walls, of the ridge
roof = lambda z: RH - abs(z - rz) * sl_

# --- slab with a step at the door --------------------------------------------------------------------------------------------------------------------
x0, zb = -HW - .55, -D - .55; box("Concrete", x0, PX + .1, 0, FL, zb, ZF, 2.6, .9, skip="dt"); H.sheet("Concrete", rect(0, 0, PX + .1 - x0, ZF - zb), (x0, FL, ZF), R, B, 2.6, .9); H.sheet("Floor", rect(0, 0, 2 * HW - .2, D - .2), (-HW + .1, FL + .004, -.1), R, B, 3.2, .7); H.floor(x0, PX + .1, zb, ZF, FL)
s0, s1 = X(272), X(368); box("Concrete", s0, s1, 0, FL / 2, ZF, ZF + .38, 2.6, .9, skip="d"); H.floor(s0, s1, ZF, ZF + .38, FL / 2)

# --- walls -------------------------------------------------------------------------------------------------------------------------------------------------
front, left, right, back = ((-HW, 0, 0), R), ((-HW, 0, -D), F), ((HW, 0, 0), B), ((HW, 0, -D), L)
def pierced(o, a, w, holes, top=EH, inside=True):
    """Brick outside and plaster inside round openings (x0, x1, y0, y1)."""
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); cut = unary_union([rect(q[0], q[2], q[1], q[3]) for q in holes]) if holes else Polygon(); s = rect(0, FL, w, top).difference(cut); H.sheet("Plaster", s, o, a, UP, 3.2, .6); H.sheet("Inner", affinity.translate(affinity.scale(s, -1, 1, origin=(0, 0)), w, 0), o + a * w - n * IN, -a, UP, 3.2, .6)
    for a0, a1, y0, y1 in holes:
        p = lambda u, y, d: o + a * u + UP * np.array(y) - n * d
        H.quad("Plaster", p(a0, y0, 0), p(a0, y0, IN), p(a0, y1, IN), p(a0, y1, 0), 3.2); H.quad("Plaster", p(a1, y0, IN), p(a1, y0, 0), p(a1, y1, 0), p(a1, y1, IN), 3.2); H.quad("Plaster", p(a0, y1, 0), p(a0, y1, IN), p(a1, y1, IN), p(a1, y1, 0), 3.2)
        if y0 > FL + .01:
            H.quad("Plaster", p(a0, y0, IN), p(a0, y0, 0), p(a1, y0, 0), p(a1, y0, IN), 3.2)
W0, W1, D0, D1, V0, V1 = (X(u) + HW for u in (162, 272, 288, 354, 375, 478)); WY, TY, VY, VT = FL + .04, Y(371), Y(434), Y(394)
pierced(*front, 2 * HW, [(W0, W1, WY, TY), (D0, D1, FL, TY), (V0, V1, VY, VT)]); lw = (D - 2.55, D - .85, Y(434), Y(371)); pierced(*left, D, [lw]); rw = (.30, 1.80, Y(434), Y(371)); rd = (2.55, 3.40, FL, Y(388)); pierced(*right, D, [rw, rd]); pierced(*back, 2 * HW, [])
def pane(o, a, x0, x1, y0, y1, cols, transom=.0, t=.05, sill=True):
    """A steel window with glass."""
    b = lambda *q, d=(-.10, -.04): H.bar("Frame", o, a, *q, *d); o_, a_ = np.array(o, float), np.array(a, float); n = np.cross(a_, UP)
    for q in ((x0, x0 + t, y0, y1), (x1 - t, x1, y0, y1), (x0 + t, x1 - t, y0, y0 + t), (x0 + t, x1 - t, y1 - t, y1)):
        b(*q)
    for i in range(1, cols):
        x = x0 + (x1 - x0) * i / cols; b(x - .02, x + .02, y0 + t, y1 - t)
    if transom:
        b(x0 + t, x1 - t, y1 - transom - .02, y1 - transom + .02)
    H.quad("Glass", *(o_ + a_ * u + UP * np.array(y) - n * .07 for u, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))))
    if sill:
        H.bar("Frame", o, a, x0 - .05, x1 + .05, y0 - .05, y0, -.10, .05)
pane(*front, W0, W1, WY, TY, 3, .42, sill=False); pane(*left, *lw, 3, .42); pane(*right, *rw, 3, .42)
for o, a, s in ((front[0], R, (0, W1 + (D0 - W1) / 2, D1 + (V0 - D1) / 2, 2 * HW)), (left[0], F, (0, D * .47, D)), (right[0], B, (0, D * .47, D)), (back[0], L, (0, HW, 2 * HW))):       # dark steel posts and beams in the brick
    for u in s:
        H.bar("Frame", o, a, max(u - .085, -.01), min(u + .085, (2 * HW if a in (R, L) else D) + .01), FL, EH, -.02, .022)
    H.bar("Frame", o, a, 0, 2 * HW if a in (R, L) else D, EH - .14, EH, -.02, .024)

# --- roof: standing seams, wooden gables, gutter -------------------------------------------------------------------------------------------------------------------
SEAM = [(0, 0), (.46, 0), (.47, .035), (.53, .035), (.54, 0), (1, 0)]; ov, ez = HW + .35, .42; q = unit(np.array([[0, sl_, -1.]]))[0]; ln = (D / 2 + ez) / -q[2]
for s in (1, -1):
    e = np.array([-s * ov, roof(rz + s * (D / 2 + ez)) + .09, rz + s * (D / 2 + ez)]); d = np.array([0, q[1], q[2] * s]); H.ribbed("Roof", e, np.array(R) * s, d, 2 * ov, ln, SEAM, .42, 1.6, step=.6); H.quad("Dark", *(np.array(c) - [0, .05, 0] for c in (e + np.array(R) * s * 2 * ov, e, e + d * ln, e + np.array(R) * s * 2 * ov + d * ln)), .8)
    H.bar("Frame", e - [0, .10, 0], np.array(R) * s, 0, 2 * ov, 0, .11, -.01, .02)
H.rod("Roof", (-ov, RH + .10, rz), (ov, RH + .10, rz), .06, 10)
for o, a, sx in ((left[0], F, -1), (right[0], B, 1)):
    o_, a_ = np.array(o, float), np.array(a, float); n = np.cross(a_, UP); m = 34; H.sheet("Dark", Polygon([(0, EH), (D, EH), (D / 2, RH)]), o_ + n * .012, a_, UP, .42)
    for i in range(m):                                                                       # upright boards
        u0, u1 = D * i / m, D * (i + 1) / m - .008; t = [EH + sl_ * min(u, D - u) for u in (u0, u1)]; z = .02 + .006 * (i % 2); H.quad(("Wood", "Wood", "Dark")[(i * 7) % 3], *(o_ + a_ * u + n * z + UP * np.array(y) for u, y in ((u0, EH), (u1, EH), (u1, t[1] + .02), (u0, t[0] + .02))), .42)
    H.sheet("Inner", Polygon([(0, EH), (D, EH), (D / 2, RH)]), o_ + a_ * D - n * IN, -a_, UP, 3.2, .6)
    for s in (-1, 1):                                                                         # barge boards
        a0, a1 = o_ + a_ * (D / 2 + s * (D / 2 + ez)) + n * .33 + UP * np.array(EH - sl_ * ez), o_ + a_ * D / 2 + n * .33 + UP * np.array(RH); up = np.array(UP) * .15
        for g in (0, -.03):
            c = [a0 + n * g, a1 + n * g, a1 + n * g + up, a0 + n * g + up]; H.quad("Wood", *(c if (s < 0) == (g == 0) else c[::-1]), .42)
        H.quad("Wood", a0, a1, a1 - n * .03, a0 - n * .03, .42, both=True)
gx = np.linspace(np.pi, 2 * np.pi, 7); ge, gz = roof(-D - ez) + .02, -D - ez - .05; g = np.array([[(x, ge + .06 * np.sin(t), gz + .06 * np.cos(t)) for t in gx] for x in (-ov, ov)]); H.put("Frame", turn_in(*skin(g, False))); H.put("Frame", turn_in(*skin(g[::-1], False)))
for s in (-1, 1):
    x = s * (HW + .08); H.bent("Grey", [(x, ge - .05, gz), (x, ge - .22, gz + .10), (x, ge - .45, -D - .06), (x, 1.2, -D - .06), (x, FL + .05, -D - .06)], .04, 9, step=.3)

# --- veranda and patio roofs on wooden posts ------------------------------------------------------------------------------------------------------------------------------
vz, v0, v1 = 1.55, Y(364), Y(349); vx0, vx1 = X(135), X(490)
def lean(x0, x1, z0, z1, h0, h1, along):
    """A pent roof: h1 at the wall, h0 at the outer edge. along 'z': it falls to the street, 'x': to the right."""
    if along == "z":
        e, a, d = np.array([x0, h0, z1]), np.array(R, float), np.array([0, h1 - h0, z0 - z1])
    else:
        e, a, d = np.array([x1, h0, z1]), np.array(B, float), np.array([x0 - x1, h1 - h0, 0])
    w = x1 - x0 if along == "z" else z1 - z0; l = np.linalg.norm(d); d = d / l; H.ribbed("Roof", e + [0, .05, 0], a, d, w, l, SEAM, .42, 1.6, step=.6); c = [e, e + a * w, e + a * w + d * l, e + d * l]; H.quad("Dark", *[v + [0, .02, 0] for v in (c[1], c[0], c[3], c[2])], .8)
    for u in np.linspace(.05, w - .05, max(3, int(w / .9) + 1)):
        H.bent("Wood", [e + a * u + d * .10 - [0, .02, 0], e + a * u + d * l / 2 - [0, .02, 0], e + a * u + d * (l - .03) - [0, .02, 0]], .036, 4, step=.6)
    for v in ((c[0], c[1]), (c[1], c[2]), (c[3], c[0])):
        for m_, s in ((v, 1), (v[::-1], 1)):
            H.quad("Frame", m_[0] - [0, .03, 0], m_[1] - [0, .03, 0], m_[1] + [0, .07, 0], m_[0] + [0, .07, 0])
def post(x, z, h):
    P(x - .055, x + .055, FL + .05, h, z - .055, z + .055, along="y"); box("Frame", x - .07, x + .07, FL, FL + .06, z - .07, z + .07); H.block(x - .07, x + .07, z - .07, z + .07, h)
lean(vx0 - .10, vx1 + .10, .02, vz + .14, v0, v1, "z"); posts = [vx0 + .06, X(278), X(366), vx1 - .02]; [post(x, vz, v0 - .02) for x in posts]; P(vx0 - .02, vx1 + .06, v0 - .15, v0 - .03, vz - .05, vz + .05)
p0, p1 = Y(372), Y(358); lean(HW + .02, PX - .10, -D + .10, ZP, p0, p1, "x"); [post(PX - .22, z, p0 + .02) for z in (-D + .25, (ZP - D) / 2, ZP - .12)]; P(PX - .27, PX - .17, p0 - .10, p0 + .02, -D + .15, ZP - .05, along="z")
for a, b in zip(posts[:-1], posts[1:]):
    H.lights((a, v0 - .16, vz - .02), (b, v0 - .16, vz - .02), 4, .15)
H.lights((HW + .03, p1 - .15, ZP - .08), (PX - .22, p0 - .10, ZP - .12), 5, .20); H.lights((PX - .22, p0 - .10, ZP - .12), (PX - .22, p0 - .10, -D + .25), 9, .20); H.lights((HW + .03, p1 - .15, -D + .3), (PX - .22, p0 - .10, -D + .25), 5, .2)
for x in (X(281), X(361)):                                                                    # wall lamps beside the door
    H.bent("Black", [(x, Y(392), .02), (x, Y(389), .10), (x, Y(394), .14)], .008, 6, step=.04); H.lathe("Black", (x, Y(396), .14), [(0, .05), (.05, .02), (.06, 0)], 12); H.lathe("Lamp", (x, Y(396) - .06, .14), [(0, 0), (.01, .025), (.035, .034), (.06, .022)], 12)

# --- sign on the veranda roof ----------------------------------------------------------------------------------------------------------------------------------------------------------
sx0, sx1, sy0, sy1, sz = X(245), X(385), Y(352), Y(312), .62
for i in range(4):
    h = (sy1 - sy0) / 4; P(sx0, sx1, sy0 + i * h, sy0 + i * h + h - .004, sz - .05, sz + (.0 if i % 2 else .003), mat="Dark" if i % 3 == 1 else "Wood")
[P(x - .025, x + .025, sy0 - .02, sy1 + .02, sz - .06, sz + .015, along="y", mat="Dark") for x in (sx0, sx1)]; xm = (sx0 + sx1) / 2
H.solid("Cream", word("KEDAI KOPI", .36, BLACK, (0, 0), .5), (xm, sy0 + .32, sz + .002), R, UP, .03); H.solid("Cream", word("Kopi  •  Makan  •  Santai", .13, BOLD, (0, 0), .5), (xm, sy0 + .12, sz + .002), R, UP, .018)
for x in (sx0 + .15, sx1 - .15):
    H.rod("Frame", (x, sy1 - .1, sz - .06), (x, v1 + .08, .06), .018, 6); H.rod("Frame", (x, sy0, sz - .06), (x, v1 - .02, sz - .06), .018, 6)

# --- doors: two leaves of glass ---------------------------------------------------------------------------------------------------------------------------------------------------------------
for q in ((D0, D0 + .06, FL, TY), (D1 - .06, D1, FL, TY), (D0 + .06, D1 - .06, TY - .06, TY), (D0 + .06, D1 - .06, TY - .46, TY - .41)):
    H.bar("Frame", *front, *q, -.12, .01)
H.quad("Glass", *((x - HW, y, -.06) for x, y in ((D0, TY - .41), (D1, TY - .41), (D1, TY - .06), (D0, TY - .06)))); dx0, dx1, dt = D0 + .07 - HW, D1 - .07 - HW, TY - .47; dm = (dx0 + dx1) / 2
for node, a0, a1, hinge, ang in (("DoorL", dx0, dm - .005, dx0, 1.45), ("DoorR", dm + .005, dx1, dx1, -1.45)):
    H.pivot(node, (hinge, FL, -.06), openAngle=ang); t = .07; b = lambda *q, d=(-.025, .025), m="Frame": H.bar(m, (0, 0, -.06), R, *q, *d, node=node)
    for q in ((a0, a0 + t, FL + .02, dt), (a1 - t, a1, FL + .02, dt), (a0 + t, a1 - t, FL + .02, FL + .20), (a0 + t, a1 - t, dt - t, dt)):
        b(*q)
    H.quad("Glass", (a0 + t, FL + .2, -.06), (a1 - t, FL + .2, -.06), (a1 - t, dt - t, -.06), (a0 + t, dt - t, -.06), node=node); hx = a1 - .035 if node == "DoorL" else a0 + .035
    for s in (1, -1):
        H.bent("Top", [(hx, FL + .75, -.06 + s * .025), (hx, FL + .80, -.06 + s * .07), (hx, FL + 1.05, -.06 + s * .07), (hx, FL + 1.30, -.06 + s * .07), (hx, FL + 1.35, -.06 + s * .025)], .014, 8, node, step=.08)
H.info["shut"] = [[dx0, dx1, -.12, -.0, dt]]; box("Black", dx0 + .1, dx1 - .1, FL + .001, FL + .012, .18, .78)

# --- serving window, menu boards ------------------------------------------------------------------------------------------------------------------------------------------------------------------
P(V0 - HW - .06, V1 - HW + .06, VY, VY + .045, -.55, .26, mat="Top"); [H.bar("Frame", *front, *q, -.12, .012) for q in ((V0, V0 + .05, VY + .045, VT), (V1 - .05, V1, VY + .045, VT), (V0, V1, VT - .05, VT))]
def board(w, h, rows, title, n=1, seed=1):
    im = Image.new("RGB", (w, h), (38, 40, 42)); q = ImageDraw.Draw(im); c = w // n; f = h / (rows + 2.2)
    for j in range(n):
        x0 = c * j + c * .07; x1 = c * (j + 1) - c * .07; q.text((x0, f * .9), title[j], (236, 200, 130), f_(int(f * .82)), "lm"); q.line((x0, f * 1.55, x1, f * 1.55), fill=(130, 120, 100), width=max(2, int(f * .06)))
        for i in range(rows):
            a, b = MENU[(j * rows + i + seed) % len(MENU)]; q.text((x0, f * (2.2 + i)), a, (232, 230, 222), f_(int(f * .62), MEDIUM), "lm"); q.text((x1, f * (2.2 + i)), b, (236, 214, 160), f_(int(f * .62), BOLD), "rm")
    return im
MENU = (("Kopi susu", "18"), ("Kopi tubruk", "10"), ("Americano", "16"), ("Latte", "22"), ("Cappuccino", "22"), ("Es kopi gula aren", "20"), ("Teh tarik", "14"), ("Cokelat", "18"), ("Roti bakar", "15"), ("Pisang goreng", "12"), ("Nasi goreng", "22"), ("Mie rebus", "14"))
def hung(name, im, o, a, x, y, w, h, z=.02):
    a_ = np.array(a, float); n = np.cross(a_, UP); H.print_(name, im, np.array(o, float) + a_ * x + UP * np.array(y) + n * (z + .012), a, w, h, rough=.85); [H.bar("Wood", o, a, *q, 0, z + .022) for q in ((x - .03, x, y - .03, y + h + .03), (x + w, x + w + .03, y - .03, y + h + .03), (x, x + w, y - .03, y), (x, x + w, y + h, y + h + .03))]
w = V1 - V0 - .06; hung("Menu", board(1500, 330, 3, ("KOPI", "BUKAN KOPI", "MAKAN"), 3), *front, V0 + .03, VT + .04, w, w * .22)
def aframe(x, z, yaw):
    """A folding board on the pavement."""
    d = np.array([np.sin(yaw), 0, np.cos(yaw)]); a = np.array([d[2], 0, -d[0]]); y = FL; im = Image.new("RGB", (480, 720), (240, 232, 212)); q = ImageDraw.Draw(im); q.text((240, 90), "HARI INI", (120, 66, 40), f_(84), "mm")
    for i, t in enumerate(("Kopi susu gula aren", "Rp20 ribu", "", "Roti bakar cokelat", "Rp15 ribu", "", "Wifi gratis,", "ngobrol lebih gratis")):
        q.text((240, 190 + i * 62), t, (60, 48, 40), f_(44, BOLD if "Rp" in t else MEDIUM), "mm")
    for s in (1, -1):
        n = d * s; e = a * s; o = np.array([x, y + .03, z]) + n * .24 - e * .27; v = unit((np.array(UP) * .95 - n * .22)[None])[0]; H.print_("Hariini", im, o + e * .04 + v * .08 + n * .004, e, .46, .80, v, .8); H.quad("Cream", o, o + e * .54, o + e * .54 + v * .95, o + v * .95, both=True)
        for c in (0, .51):
            H.bent("Wood", [o + e * (c + .015) - v * .04, o + e * (c + .015) + v * .5, o + e * (c + .015) + v * 1.0], .022, 4, step=.5)
        [H.rod("Wood", o + v * h, o + e * .54 + v * h, .018, 4) for h in (.05, .95)]
    H.block(x - .28, x + .28, z - .26, z + .26, FL + .95)
aframe(-HW - .18, 1.25, -.25)

# --- veranda furniture and plants -------------------------------------------------------------------------------------------------------------------------------------------------------------------------
for x in (X(186), X(246)):
    H.table(x, .82, FL); [H.chair(x + s * .62, .82, FL, (-s, 0, 0)) for s in (-1, 1)]; H.lathe("White", (x - .1, FL + .75, .78), [(0, 0), (0, .03), (.05, .042), (.055, .042), (.01, .03), (.01, 0)], 14)
H.monstera(X(141), .42, FL, .95, seed=2); H.palm(X(150) - .35, 1.18, FL, 1.05, seed=3, pot="Grey"); H.palm(X(366), .40, FL, .95, seed=4, pot="Grey", rad=.15); H.monstera(X(484), .55, FL, 1.0, seed=5); H.palm(HW + .35, .75, FL, 1.0, seed=6)

# --- bar inside: along the serving window, then towards the back ------------------------------------------------------------------------------------------------------------------------------------------------------------
cy = FL + .98; ax0, ax1, zb0 = 1.22, 1.86, -3.05; n = 17
for i in range(n):
    w = (-.60 - zb0) / n; P(ax0 + .06, ax0 + .08, FL + .08, cy - .04, zb0 + i * w, zb0 + i * w + w - .005, along="y", mat=("Wood", "Top", "Wood")[i % 3])
box("Frame", ax0 + .09, ax1 - .04, FL, FL + .08, zb0 + .03, -IN - .02); box("Inner", ax0 + .08, ax1 - .02, FL + .08, cy - .04, zb0 + .02, -IN - .02, 3.2); box("White", ax0, ax1, cy - .04, cy, zb0 - .03, -.56, 1, .5); H.block(ax0, ax1, zb0 - .03, -IN, cy + .3); H.block(ax1 - .02, HW, -.56, -IN, cy)
H.case(ax0 + .06, ax1 - .06, -1.18, -.62, cy, .42, .0, 2, [["Fried", "perkedel"], ["tahu", "Fried"]][:0], frame="Metal", mullions=0)
for l in range(2):                                                                             # pastries in the glass case
    y = cy + .014 + l * .20
    if l:
        box("Glass", ax0 + .07, ax1 - .07, y - .006, y, -1.16, -.64)
    for i in range(3):
        for j in range(4):
            c = (ax0 + .17 + i * .15, y + .026, -1.08 + j * .125); H.lump("Fried" if (i + l) % 2 else "Chicken", c, .10, .032, r.uniform(-.5, .5), 0, .8, int(r.integers(1e6)), .07)
em = -1.75; box("Metal", ax0 + .10, ax1 - .06, cy + .06, cy + .40, em - .36, em + .36); box("Black", ax1 - .06, ax1 + .02, cy + .02, cy + .07, em - .34, em + .34); box("Black", ax0 + .12, ax1 - .06, cy + .0, cy + .06, em - .30, em + .30); [box("Black", ax1 - .06, ax1 - .05, cy + .10, cy + .30, em - .32, em + .32)]      # espresso machine: its back to the guests
for s in (-.18, .18):
    H.lathe("Metal", (ax1 - .0, cy + .19, em + s), [(0, .03), (.0, .036), (.05, .036), (.06, 0)], 14); H.rod("Black", (ax1 + .02, cy + .20, em + s), (ax1 + .14, cy + .19, em + s), .012, 7); H.lathe("White", (ax1 - .0, cy + .072, em + s), [(0, 0), (0, .022), (.05, .034), (.05, .028), (.01, .02), (.01, 0)], 12)
H.stack("White", ax0 + .32, em - .18, cy + .40, 4, .07); [H.lathe("White", (ax0 + .2 + .1 * (i % 3), cy + .40, em + .08 + .11 * (i // 3)), [(0, 0), (0, .026), (.06, .036), (.06, .03), (.01, .022), (.01, 0)], 12) for i in range(6)]
gz_ = -2.36; H.lathe("Black", (ax0 + .34, cy, gz_), [(0, 0), (0, .10), (.05, .10), (.06, .055), (.30, .06), (.32, .075), (.34, 0)], 20); H.lathe("Glass", (ax0 + .34, cy + .33, gz_), [(0, .05), (.18, .10), (.19, .10)], 20); H.lathe(H.food("Rendang"), (ax0 + .34, cy + .33, gz_), [(0, .045), (.12, .078), (.13, 0)], 18); H.lathe("Black", (ax0 + .34, cy + .52, gz_), [(0, .10), (.02, .10), (.03, 0)], 18)
box("Black", ax0 + .16, ax0 + .42, cy, cy + .16, -2.86, -2.64); box("Glass", ax0 + .14, ax0 + .17, cy + .10, cy + .30, -2.88, -2.60)                                          # till
[H.chair(ax0 - .42, z, FL, (1, 0, 0)) for z in ()]
for x, m in ((2.15, "Fried"), (2.32, "Rendang"), (2.49, "Orek")):
    H.jar(x, -.40, VY + .045, .22, .065, "Black", m)
H.lathe("White", (3.05, VY + .045, -.30), [(0, 0), (0, .05), (.13, .055), (.13, .05), (.01, .045), (.01, 0)], 16); [H.rod("Top", (3.05 + .02 * np.cos(i), VY + .06, -.30 + .02 * np.sin(i)), (3.05 + .045 * np.cos(i), VY + .26, -.30 + .045 * np.sin(i)), .003, 4) for i in range(9)]
bx = HW - IN; P(bx - .55, bx, FL + .86, FL + .90, -3.6, -.62, along="z", mat="Top"); box("Wood", bx - .52, bx, FL + .06, FL + .86, -3.58, -.62, .42); box("Frame", bx - .48, bx, FL, FL + .06, -3.58, -.62); H.block(bx - .55, bx, -3.6, -.56, FL + 1.2); y = FL + .90      # work top along the right wall
box("Metal", bx - .46, bx - .08, y, y + .012, -2.35, -1.75); box("Black", bx - .42, bx - .12, y + .012, y + .014, -2.30, -1.80); H.bent("Metal", [(bx - .05, y, -2.05), (bx - .05, y + .24, -2.05), (bx - .14, y + .28, -2.05), (bx - .24, y + .20, -2.05)], .011, 8, step=.05); box("White", bx - .42, bx - .05, y, y + .30, -3.45, -2.95); box("Black", bx - .425, bx - .42, y + .04, y + .26, -3.42, -3.08)
box("White", bx - .58, bx, FL + .05, FL + 1.75, -4.35, -3.68); box("Black", bx - .585, bx - .58, FL + 1.18, FL + 1.19, -4.35, -3.68); box("Black", bx - .60, bx - .58, FL + 1.24, FL + 1.5, -4.28, -4.25); H.block(bx - .6, bx, -4.35, -3.68, FL + 1.8)
for l, yy in enumerate((1.92, 2.30)):                                                          # shelves with cups and beans on the back wall, the big menu beside them
    P(1.15, 2.75, yy, yy + .035, -D + IN, -D + IN + .26, mat="Top"); [H.bent("Black", [(x, yy, -D + IN + .24), (x, yy - .02, -D + IN + .12), (x, yy - .12, -D + IN + .01)], .008, 5) for x in (1.3, 2.6)]
    for i in range(9):
        x = 1.26 + i * .17
        H.jar(x, -D + IN + .13, yy + .035, .19, .058, "Black", ("Rendang", "Orek", "Fried")[i % 3]) if l else H.lathe("White" if i % 3 else "Clay", (x, yy + .035, -D + IN + .13), [(0, 0), (0, .036), (.09, .046), (.09, .04), (.01, .03), (.01, 0)], 14)
hung("Menu2", board(1400, 620, 6, ("KOPI", "MAKAN"), 2, 0), (HW, 0, -D + IN), L, 2.42 + HW, 1.55, 1.75, .775) if 0 else hung("Menu2", board(1400, 620, 6, ("KOPI", "MAKAN"), 2, 0), (-HW, 0, -D + IN), R, HW - 1.05, 1.62, 1.75, .775)
dd = HW - 2.45; H.bar("Dark", (-HW, 0, -D + IN), R, dd, dd + .86, FL, FL + 2.05, 0, .03); H.bar("Wood", (-HW, 0, -D + IN), R, dd + .05, dd + .81, FL + .01, FL + 2.0, .03, .045); H.turned("Metal", (-HW + dd + .72, FL + 1.0, -D + IN + .045), F, [(0, .012), (.03, .012), (.04, .024), (.055, .022), (.06, 0)], 12); im = Image.new("RGB", (300, 110), (40, 38, 36)); ImageDraw.Draw(im).text((150, 56), "TOILET", (236, 220, 180), f_(62), "mm"); H.print_("Toilet", im, (-HW + dd + .25, FL + 1.55, -D + IN + .047), R, .34, .125)
# --- tables inside ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
for x, z in ((-2.35, -1.35), (-2.35, -3.15), (-.55, -3.05)):
    H.table(x, z, FL, .75, .75, "Top"); [H.chair(x + s * .68, z, FL, (-s, 0, 0)) for s in (-1, 1)]
H.palm(-HW + .42, -4.4, FL, 1.1, seed=7, pot="Grey"); H.palm(-1.02, -.42, FL, .85, seed=8, pot="Clay", rad=.14)
for x, z in ((-2.35, -1.35), (-2.35, -3.15), (-.55, -3.05), (1.55, -1.2), (1.55, -2.4)):                 # hanging lamps
    y = 2.30; H.rod("Black", (x, y + .13, z), (x, roof(z) + .02, z), .004, 4); H.lathe("Black", (x, y, z), [(0, .17), (.02, .165), (.09, .06), (.13, .025), (.13, 0)], 22); H.lathe("Lamp", (x, y - .02, z), [(0, 0), (.01, .03), (.035, .04), (.07, .03)], 14)
for z in (-3.6, -2.4, -1.2):
    P(-HW + IN, HW - IN, EH - .02, EH + .10, z - .05, z + .05)

# --- patio: picnic table, low wall with a hedge, bicycle ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
H.picnic(4.62, -2.55, FL, 1.6); wy = FL + .72
for q in ((PX - .06, PX + .08, -D - .45, ZP + .1), (HW + .15, PX + .08, -D - .55, -D - .41)):
    box("Concrete", q[0], q[1], FL, wy, q[2], q[3], 2.6, .8, skip="d"); H.block(*q, wy)
def hedge(a, b, w=.34, h=.42):
    a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); d /= l; s = np.array([d[2], 0, -d[0]]); n = int(l * 330); c = np.linspace(0, l, int(l / .25) + 1); t = np.linspace(-.15, np.pi + .15, 11)
    g = np.array([[a + d * u + s * np.cos(v) * w * .44 * (1 + r.uniform(-.1, .1)) + np.array(UP) * np.sin(v) * h * .9 * (1 + r.uniform(-.1, .1)) for v in t] for u in c]); H.put("Hedge", turn_in(*skin(g, False)))
    for _ in range(n):
        u, t, e = r.uniform(0, l), r.uniform(0, np.pi), r.uniform(.75, 1.05); c = a + d * u + s * np.cos(t) * w / 2 * e + np.array(UP) * np.sin(t) * h * e; o = unit((s * np.cos(t) + np.array(UP) * np.sin(t) + r.normal(0, .45, 3))[None])[0]; g = unit(np.cross(o, r.normal(0, 1, 3))[None])[0]; q = np.cross(o, g); z = r.uniform(.05, .09); H.quad("Leaf2" if r.random() < .4 else "Leaf", c - g * z * .5 - q * z * .2, c + q * -z * .5 + g * 0, c + g * z * .6 + q * z * .1, c + q * z * .5, .3)
hedge((PX - .24, FL + .3, -D + .55), (PX - .24, FL + .3, -.75), .30, .62); H.block(PX - .4, PX, -D + .4, -.6, FL + .9); box("Grey", PX - .42, PX - .07, FL, FL + .34, -D + .45, -.65, 1, .8)
H.monstera(HW + .40, -D + .35, FL, 1.0, seed=9)
for i in range(4):                                                                              # bicycle rack
    x = 4.15 + i * .38; H.bent("Metal", [(x, FL, .62), (x, FL + .50, .66), (x, FL + .58, .78), (x, FL + .50, .90), (x, FL, .94)], .017, 7, step=.08)
[H.rod("Metal", (4.05, FL + .03, z), (5.40, FL + .03, z), .017, 7) for z in (.62, .94)]; H.block(4.05, 5.4, .58, .98, FL + .55)
bxk = 4.34; rw_ = .325                                                                         # a bicycle stands in it, along z
def bike(x, z0, y):
    """A town bicycle whose front wheel stands at z0."""
    c = [np.array([x, y + rw_, z0]), np.array([x, y + rw_, z0 + 1.04])]
    for w in c:
        t = .020; q = np.linspace(0, 2 * np.pi, 9); H.turned("Tyre", w, R, [(t * np.cos(a), rw_ - t + t * np.sin(a)) for a in q[::-1]], 40); H.turned("Metal", w, R, [(-.03, 0), (-.03, .02), (.03, .02), (.03, 0)], 10)
        for i in range(16):
            a = i * np.pi / 8; H.rod("Metal", w + np.array([.012 * (-1) ** i, 0, 0]), w + np.array([0, np.cos(a), np.sin(a)]) * (rw_ - .03), .0016, 3)
    f = lambda y_, z_: np.array([x, y + y_, z0 + z_]); hd, st, bb = f(.80, .20), f(.86, .72), f(.28, .60)
    for a, b, s in ((hd, bb, .018), (f(.74, .22), f(.72, .69), .016), (st, bb, .016), (bb, c[1], .011), (f(.70, .69), c[1], .010), (f(.90, .17), f(.62, .13), .016)):
        H.rod("Bike", a, b, s, 8)
    for s in (-1, 1):
        H.bent("Bike", [f(.62, .13) + [s * .02, 0, 0], f(.56, .10) + [s * .035, 0, 0], c[0] + [s * .035, 0, 0]], .009, 6, step=.1)
        H.bent("Metal", [f(.95, .18), f(.98, .20) + [s * .18, 0, 0], f(.96, .34) + [s * .27, 0, 0]], .010, 6, step=.06); H.rod("Black", f(.96, .30) + [s * .262, 0, 0], f(.955, .42) + [s * .278, 0, 0], .015, 7)
        H.rod("Metal", bb + [s * .05, 0, 0], bb + [s * .06, -s * .15, s * .06], .008, 6); q = bb + [s * .11, -s * .15, s * .06]; H.box("Black", q[0] - .045, q[0] + .045, q[1] - .01, q[1] + .01, q[2] - .03, q[2] + .03)
    H.rod("Metal", f(.90, .17), f(.97, .18), .012, 7); H.rod("Metal", st, f(.93, .73), .012, 7); H.soft("Black", f(.96, .76), (.15, .055, .25), .02); H.turned("Metal", bb, R, [(.030, 0), (.030, .085), (.036, .085), (.036, 0)], 22); H.rod("Black", bb + [.033, .08, 0], c[1] + [.033, .035, 0], .004, 4); H.rod("Black", bb + [.033, -.08, 0], c[1] + [.033, -.035, 0], .004, 4)
    H.block(x - .25, x + .25, z0 - .3, z0 + 1.35, y + .9)
M("Tyre", (.025, .025, .027), .85); M("Bike", (.03, .035, .045), .3, .3, coat=.6); bike(bxk + .19, .50, FL)

# --- side wall: steel door with its own little roof, meters; air conditioner on the other side --------------------------------------------------------------------------------------------------------------------------------------
for q in ((rd[0], rd[0] + .05, FL, rd[3]), (rd[1] - .05, rd[1], FL, rd[3]), (rd[0], rd[1], rd[3] - .05, rd[3])):
    H.bar("Frame", *right, *q, -.12, .02)
H.bar("Metal", *right, rd[0] + .05, rd[1] - .05, FL + .01, rd[3] - .05, -.10, -.05); H.bar("Metal", *right, rd[0] + .13, rd[1] - .13, FL + 1.1, rd[3] - .16, -.05, -.044); H.bar("Black", *right, rd[1] - .15, rd[1] - .11, FL + .92, FL + 1.12, -.05, -.03); H.quad("Frame", (HW, rd[3] + .34, -rd[0] + .10), (HW + .48, rd[3] + .14, -rd[0] + .10), (HW + .48, rd[3] + .14, -rd[1] - .10), (HW, rd[3] + .34, -rd[1] - .10), both=True); [H.rod("Frame", (HW + .46, rd[3] + .14, -z), (HW + .01, rd[3] + .02, -z), .010, 5) for z in (rd[0], rd[1])]
for x in (3.72, 4.05):
    H.bar("Grey", *right, x, x + .22, 1.45, 1.75, 0, .11); H.bar("Glass", *right, x + .04, x + .18, 1.58, 1.71, .11, .115); H.bent("Metal", [(HW + .03, 1.75, -x - .11), (HW + .03, 2.2, -x - .11), (HW + .03, EH - .15, -x - .11)], .013, 6)
H.cooler(*left, .35, FL + .12); H.bent("White", [(-HW - .12, FL + .45, -D + 1.18), (-HW - .06, FL + .5, -D + 1.35), (-HW - .05, 1.6, -D + 1.35), (-HW - .05, 2.0, -D + 1.42), (-HW - .05, 2.1, -D + 1.62), (-HW - .0, 2.1, -D + 1.7)], .028, 8, step=.1); H.block(-HW - .36, -HW, -D + .35, -D + 1.15, FL + .7)

for q in ((-HW, HW, -D, -D + IN), (-HW, -HW + IN, -D, 0), (HW - IN, HW, -D, 0), (-HW, D0 - HW, -IN, 0), (D1 - HW, HW, -IN, 0)):
    H.block(*q, 3.)
H.finish(sys.argv[1], "kedai-kopi", (PX + .1 - x0, RH + .15, ZF - zb), (.15, 0, ZF + 1.8), use=dict(on="Buka kedai", off="Tutup kedai"), open=True, plain=("Menu", "Menu2", "Hariini", "Toilet", "Bag", "Glass", "Leaf2"))
