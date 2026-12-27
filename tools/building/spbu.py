"""Petrol station: four pump islands under a slanted canopy, a price totem and red and white kerbs. .0202 m to a pixel of the front view."""
import sys
from bagian import *

H = Shop(); M, box = H.M, H.box
n = 512; y, x = np.mgrid[:n, :n] / n
M("Red", (.60, .035, .035), .38, coat=.4); M("White", (.80, .80, .79), .45, coat=.2); M("Blue", (.035, .13, .36), .4, coat=.3); M("Grey", (.42, .43, .44), .7); M("Dark", (.025, .027, .03), .45); M("Green", (.24, .44, .06), .5); M("Hose", (.012, .012, .014), .55)
M("Metal", (.62, .63, .64), .3, .9); M("Glass", (.35, .42, .46), .06, .1, alpha=.35); M("Soffit", image=image((214, 216, 216), -.30 * ((x * 6 % 1) < .035) + noise(n, (30, .008))), rough=.6); M("Concrete", image=stone((150, 150, 147), cols=1, rows=1, joint=.008, seed=4), rough=.92); M("Kerb", (.56, .56, .54), .8)
H.lamp("Lamp", (.92, .93, .90), (1, .97, .90), 1.6)
NAME = "ANTRE JAYA"
drop = lambda s, x=0, y=0: Polygon(np.array([x, y]) + s * smooth([(0, 1.0), (.30, .52), (.42, .10), (.26, -.28), (0, -.40), (-.26, -.28), (-.42, .10), (-.30, .52)]))


def logo(o, a, s, d=.03, b=UP):
    """Our own mark: a drop in three stripes, one for everybody in the queue."""
    g = drop(s).buffer(0)
    for m, lo, hi in (("Blue", -.5, .02), ("Green", .07, .36), ("Red", .41, 1.1)):
        H.solid(m, affinity.skew(rect(-s, s * lo, s, s * hi), ys=14, origin=(0, 0)).difference(g), o, a, b, d)


def striped(o, a, w, h=.17, d=.16, k=.5):
    """A kerb painted red and white."""
    c = max(1, round(w / k))
    for i in range(c):
        H.bar(("Red", "White")[i % 2], o, a, w * i / c, w * (i + 1) / c, 0, h, -d, 0)


# --- ground ----------------------------------------------------------------------------------------------------------
G = .04; X0, X1, Z0, Z1 = -8.2, 10.4, -6.4, 6.4; box("Concrete", X0, X1, 0, G, Z0, Z1, 2.4, 1.2, skip="d"); H.floor(X0, X1, Z0, Z1, G)
striped((X0, G, Z0 + .16), R, X1 - X0); H.box("White", X0, X1, G, G + .16, Z0, Z0 + .01, skip="d"); H.block(X0, X1, Z0, Z0 + .18, .25)

# --- canopy ----------------------------------------------------------------------------------------------------------
cw, cd, lo, mid, top = 5.80, 4.40, 4.70, 4.92, 5.72; s = .42             # half width and depth at the top; the band leans outwards by s
ring = lambda e, y: [np.array(p, float) for p in ((-cw + e, y, cd - e), (cw - e, y, cd - e), (cw - e, y, -cd + e), (-cw + e, y, -cd + e))]
a, b, c = ring(s, lo), ring(s, mid), ring(0, top)
for i in range(4):
    j = (i + 1) % 4
    for t in range(6):                                              # in pieces, for the shading in the corners
        p = lambda q, k: q[i] + (q[j] - q[i]) * k / 6
        H.quad("White", p(a, t), p(a, t + 1), p(b, t + 1), p(b, t)); H.quad("Red", p(b, t), p(b, t + 1), p(c, t + 1), p(c, t))
H.sheet("Soffit", rect(-cw + s, -cd + s, cw - s, cd - s), (0, lo, 0), R, F, 1.2); box("Grey", -cw + .25, cw - .25, top - .28, top - .25, -cd + .25, cd - .25, skip="dlrfb"); H.box("White", -cw, cw, top, top + .06, -cd, cd, skip="t")
for q in ((-cw, cw, cd - .25, cd), (-cw, cw, -cd, -cd + .25), (-cw, -cw + .25, -cd + .25, cd - .25), (cw - .25, cw, -cd + .25, cd - .25)):
    H.sheet("White", rect(0, 0, q[1] - q[0], q[3] - q[2]), (q[0], top + .06, q[3]), R, B); box("White", q[0], q[1], top - .28, top, q[2], q[3], skip="td" + ("f" if q[3] == cd else "") + ("b" if q[2] == -cd else "") + ("l" if q[0] == -cw else "") + ("r" if q[1] == cw else ""))
for x_ in (-3.6, -1.2, 1.2, 3.6):
    for z_ in (-1.9, 1.9):
        box("Metal", x_ - .52, x_ + .52, lo - .03, lo, z_ - .20, z_ + .20, skip="t"); H.sheet("Lamp", rect(-.48, -.16, .48, .16), (x_, lo - .032, z_), R, F)
# the name on the right hand side, on a band that leans; its front end is white
bo = np.array([cw - s, mid, cd - s]); up = unit(np.array([[s, top - mid, 0]]))[0]; hh = float(np.hypot(s, top - mid)); nn = np.cross(B, up)
at = lambda u, v, e=0: bo + np.array(B) * u + up * v + nn * e
wide = 2 * (cd - s); H.sheet("White", Polygon([(-.40, hh - .002), (0, 0), (1.85, 0), (2.15, hh - .002)]), at(0, 0, .008), B, up); logo(at(.86, .30, .01), B, .52, .05, up)
H.solid("White", word(NAME, .40, at=(2.45, .24)), at(0, 0, .0), B, up, .06)
bo2 = np.array([-cw + s, mid, -cd + s]); H.solid("White", word(NAME, .40, at=(2.45, .24)), bo2, F, unit(np.array([[-s, top - mid, 0]]))[0], .06)

# --- pump islands ----------------------------------------------------------------------------------------------------
def pump(x_, z_, y0):
    w, d, h = .47, .27, 1.86
    box("White", x_ - w, x_ + w, y0, y0 + .10, z_ - d, z_ + d); box("White", x_ - w - .03, x_ + w + .03, y0 + h - .16, y0 + h, z_ - d - .03, z_ + d + .03)
    for e in (-1, 1):
        box("White", *sorted((x_ + e * w, x_ + e * (w - .09))), y0 + .10, y0 + h - .16, z_ - d, z_ + d)
    box("White", x_ - w + .09, x_ + w - .09, y0 + .10, y0 + 1.30, z_ - d + .05, z_ + d - .05)
    for e, a_ in ((1, R), (-1, L)):
        o = np.array([x_, y0, z_ + e * (d - .05)]); q = lambda m, *v: H.bar(m, o, a_, *v)
        q("Green", -w + .09, w - .09, .10, .42, 0, .035); q("White", -w + .09, w - .09, .42, .66, 0, .035); q("Red", -w + .09, w - .09, .70, 1.24, 0, .045); q("Dark", -.13, .13, .96, 1.18, .045, .052); q("Metal", -.145, .145, .945, .96, .045, .06)
        for i in range(3):
            q("White", .20, .27, .98 + i * .07, 1.03 + i * .07, .045, .055); q("Metal", -.27, -.20, .98 + i * .07, 1.03 + i * .07, .045, .055)
        for k, m in ((-1, "Green"), (1, "Red")):                          # holster, nozzle and hose
            q("Dark", k * .20 - .055, k * .20 + .055, .60, .86, .045, .085); c_ = o + np.array(a_) * k * .20; nn_ = np.array([0, 0, e])
            H.bent("Metal", [c_ + nn_ * .10 + UP * np.array(.63), c_ + nn_ * .12 + UP * np.array(.74), c_ + nn_ * .16 + UP * np.array(.80)], .013, 7); H.bent(m, [c_ + nn_ * .13 + UP * np.array(.76), c_ + nn_ * .165 + UP * np.array(.84), c_ + nn_ * .16 + UP * np.array(.93)], .026, 8)
            s_ = np.array(a_) * k; H.bent("Hose", [c_ + nn_ * .16 + UP * np.array(.92), c_ + nn_ * .19 + s_ * .05 + UP * np.array(.70), c_ + nn_ * .17 + s_ * .14 + UP * np.array(.42), c_ + nn_ * .13 + s_ * .27 + UP * np.array(.34), c_ + nn_ * .07 + s_ * .325 + UP * np.array(.75), c_ + nn_ * .02 + s_ * .33 + UP * np.array(1.40), c_ - nn_ * .04 + s_ * .25 + UP * np.array(1.72)], .015, 7)
    H.block(x_ - w - .05, x_ + w + .05, z_ - d - .1, z_ + d + .1, y0 + h)


def island(cx, cz, side, number, fuels, shelf):
    """side: -1 has its column at the left end."""
    l, w, h = 1.72, .46, .20; e = side
    P = Point(0, 0).buffer(w, 24); shape = unary_union([affinity.translate(P, -l + w), affinity.translate(P, l - w), rect(-l + w, -w, l - w, w)]); q = np.array(shape.exterior.coords)[::-1]
    H.sheet("Kerb", affinity.scale(shape, 1, -1, origin=(0, 0)), (cx, G + h, cz), R, B); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; k = round(s_[-1] / .42 / 2) * 2
    for i in range(k):                                              # the painted rim
        t = np.linspace(s_[-1] * i / k, s_[-1] * (i + 1) / k, 5); p = np.stack([np.interp(t, s_, q[:, 0]), np.interp(t, s_, q[:, 1])], 1)
        for p0, p1 in zip(p[:-1], p[1:]):
            H.quad(("Red", "White")[i % 2], (cx + p1[0], G, cz + p1[1]), (cx + p0[0], G, cz + p0[1]), (cx + p0[0], G + h, cz + p0[1]), (cx + p1[0], G + h, cz + p1[1]))
    y0 = G + h; X = lambda v: cx + e * v                               # v runs from the middle towards the column's end
    c0 = .82; box("Blue", X(c0) - .16, X(c0) + .16, y0, lo, cz - .16, cz + .16, skip="td"); box("Blue", X(c0) - .20, X(c0) + .20, y0, y0 + .08, cz - .20, cz + .20); box("White", X(c0) - .19, X(c0) + .19, lo - .07, lo, cz - .19, cz + .19)
    for o_, a_ in (((X(c0), y0 + 1.05, cz + .16), R), ((X(c0), y0 + 1.05, cz - .16), L)):
        H.sheet("White", affinity.rotate(word("CEK ANGKA NOL", .075, BOLD), 90, origin=(0, 0)), np.array(o_) + np.array(a_) * .04 + np.cross(a_, UP) * .003, a_, UP)
    H.block(X(c0) - .18, X(c0) + .18, cz - .18, cz + .18, lo); pump(X(-.12), cz, y0)
    b0, b1 = sorted((X(-1.32), X(1.32))); y1, y2 = 2.72, 3.30; box("White", b0, b1, y1, y2, cz - .18, cz + .18); box("Metal", X(-1.18) - .035, X(-1.18) + .035, y2, lo, cz - .035, cz + .035, skip="td"); box("Metal", b0, b1, y1 - .02, y1, cz - .18, cz + .18)
    for o_, a_ in (((b0, y1, cz + .18), R), ((b1, y1, cz - .18), L)):    # the board over the pump, the same on both sides
        w_ = b1 - b0; o_ = np.array(o_, float) + np.cross(a_, UP) * .004; H.sheet("Red", Polygon([(0, 0), (.62, 0), (.36, y2 - y1), (0, y2 - y1)]), o_, a_, UP); H.sheet("White", word(str(number), .24, BOLD, (.20, .17), .5), o_ + np.cross(a_, UP) * .003, a_, UP)
        for t, y_ in zip(fuels, (.33, .11)):
            H.sheet("Red", word(t, .125, BOLD, (w_ / 2 + .12, y_), .5), o_, a_, UP)
        logo(o_ + np.array(a_) * (w_ - .24) + UP * np.array(.22), a_, .20, .012)
    g = X(1.72) + e * .16                                               # hoop that keeps cars off
    for u in (-1.86, 1.86):
        u_ = X(u); H.bent("Red", [(u_, G, cz - .30), (u_, G + .50, cz - .30), (u_, G + .60, cz - .20), (u_, G + .60, cz + .20), (u_, G + .50, cz + .30), (u_, G, cz + .30)], .045, 10, step=.03); H.block(u_ - .06, u_ + .06, cz - .34, cz + .34, G + .62)
    if shelf:                                                          # a glass cabinet with oil and wipes
        q0, q1 = sorted((X(1.08), X(1.48))); box("Red", q0, q1, y0, y0 + .75, cz - .2, cz + .2); box("Red", q0, q1, y0 + 2.18, y1, cz - .2, cz + .2)
        for a_, c_ in ((q0, cz - .2), (q1 - .035, cz - .2), (q0, cz + .165), (q1 - .035, cz + .165)):
            box("Red", a_, a_ + .035, y0 + .75, y0 + 2.18, c_, c_ + .035, skip="td")
        for y_ in (.75, 1.23, 1.70):
            box("Metal", q0 + .02, q1 - .02, y0 + y_, y0 + y_ + .015, cz - .18, cz + .18)
            for i in range(3):
                for j in (-.09, .09):
                    m = ("Blue", "Green", "White", "Red")[(i + int(y_ * 5) + (j > 0)) % 4]; H.lathe(m, (q0 + .08 + i * .12, y0 + y_ + .015, cz + j), [(0, 0), (0, .036), (.17, .036), (.20, .016), (.23, .016), (.23, 0)], 10)
        for o_, a_, w_ in (((q0, y0 + .75, cz + .19), R, q1 - q0), ((q1, y0 + .75, cz - .19), L, q1 - q0), ((q0 + .01, y0 + .75, cz - .2), F, .4), ((q1 - .01, y0 + .75, cz + .2), B, .4)):
            H.sheet("Glass", rect(0, 0, w_, 1.43), o_, a_, UP)
        H.block(q0, q1, cz - .22, cz + .22, y1)


H.floor(-4.4, 4.4, -2.45, -1.53, G); cx, cz = 2.72, 2.0
for i, (sx, sz, fuels, shelf) in enumerate(((-1, 1, ("BENSIN 92", "BENSIN 90"), False), (1, 1, ("SOLAR PLUS", "SOLAR"), True), (-1, -1, ("BENSIN 92", "BENSIN 90"), True), (1, -1, ("SOLAR PLUS", "SOLAR"), False))):
    island(sx * cx, sz * cz, sx, i + 1, fuels, shelf); H.floor(sx * cx - 1.72, sx * cx + 1.72, sz * cz - .46, sz * cz + .46, G + .20)

# --- price totem on its own kerb --------------------------------------------------------------------------------------
tx, tz = 8.35, 2.9; P = Polygon([(6.75, 5.9), (6.75, 3.9), (7.7, 1.2), (9.9, 1.2), (9.9, 5.9)]).buffer(-.35).buffer(.35, 10); q = np.array(P.exterior.coords)[::-1]
H.sheet("Concrete", affinity.scale(P, 1, -1, origin=(0, 0)), (0, G + .12, 0), R, B, 2.4); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; k = round(s_[-1] / .5 / 2) * 2
p_ = np.array(P.buffer(-.16).exterior.coords)
H.sheet("White", affinity.scale(P.difference(P.buffer(-.16)), 1, -1, origin=(0, 0)), (0, G + .20, 0), R, B)
for i in range(k):
    t = np.unique(np.r_[np.linspace(s_[-1] * i / k, s_[-1] * (i + 1) / k, 4), s_[(s_ > s_[-1] * i / k) & (s_ < s_[-1] * (i + 1) / k)]]); p = np.stack([np.interp(t, s_, q[:, 0]), np.interp(t, s_, q[:, 1])], 1)
    for p0, p1 in zip(p[:-1], p[1:]):
        c = np.array([p0, p1]); d = unit((p1 - p0)[None])[0]; m = np.array([d[1], -d[0]]); m = m if P.contains(Point(*(c.mean(0) + m * .05))) else -m; A, B_ = c[1], c[0]
        H.quad(("Red", "White")[i % 2], (A[0], G, A[1]), (B_[0], G, B_[1]), (B_[0], G + .201, B_[1]), (A[0], G + .201, A[1])); H.quad(("Red", "White")[i % 2], (A[0], G + .202, A[1]), (B_[0], G + .202, B_[1]), (*(B_ + m * .16)[:1], G + .202, (B_ + m * .16)[1]), (*(A + m * .16)[:1], G + .202, (A + m * .16)[1]))
H.floor(6.95, 9.9, 1.2, 5.9, G + .12)
w, d, T0, T1 = .92, .16, G + .42, 5.72; box("White", tx - w - .14, tx + w + .14, G + .12, T0, tz - .42, tz + .42); box("White", tx - w, tx + w, T0, T1, tz - d, tz + d); box("Grey", tx + w, tx + w + .05, T0, T1, tz - d + .05, tz + d - .05)
W_, H_ = 736, 2120; im = Image.new("RGB", (W_, H_), (244, 244, 242)); dr = ImageDraw.Draw(im); ft = lambda s_, b=BOLD: ImageFont.truetype(b, s_); px = lambda v: int(v / (T1 - T0) * H_)
dr.text((W_ / 2, px(1.36)), NAME, (22, 24, 28), ft(98), "ms"); dr.line((0, px(1.50), W_, px(1.50)), (170, 172, 174), 4); dr.text((W_ / 2, px(1.76)), "17.808.45", (22, 24, 28), ft(76, MEDIUM), "ms"); r0 = px(1.92); rh = 158
for i, (t, v) in enumerate((("BENSIN 98", "13.900"), ("BENSIN 92", "12.500"), ("BENSIN 90", "10.000"), ("SOLAR PLUS", "13.400"), ("SOLAR", "6.800"))):
    y0 = r0 + i * rh; dr.rectangle((0, y0, W_, y0 + rh - 5), (196, 34, 34)); dr.text((36, y0 + rh / 2 - 3), t, (250, 250, 250), ft(58), "lm"); dr.rectangle((446, y0 + 24, W_ - 34, y0 + rh - 30), (24, 25, 28)); dr.text((W_ - 52, y0 + rh / 2 - 3), v, (255, 96, 60), ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 60), "rm")
for i, (o_, a_) in enumerate((((tx - w, T0, tz + d + .004), R), ((tx + w, T0, tz - d - .004), L))):
    H.print_("Totem", im, o_, a_, 2 * w, T1 - T0, glow=.55); logo(np.array(o_) + np.array(a_) * w + UP * np.array(T1 - T0 - .74), a_, .46, .04)
for z_ in (-1, 1):
    pass
H.block(tx - w - .16, tx + w + .16, tz - .44, tz + .44, T1)
sx, sz = 7.55, 5.25                                                 # the way in
box("Metal", sx - .03, sx + .03, G + .12, G + .30, sz - .03, sz + .03); box("Blue", sx - .27, sx + .27, G + .30, G + .52, sz - .08, sz + .08); box("White", sx - .27, sx + .27, G + .54, G + 1.10, sz - .08, sz + .08)
for a_, e in ((R, 1), (L, -1)):
    o_ = np.array([sx, G, sz + e * .081]); H.sheet("White", word("MASUK", .10, BOLD, (0, .36), .5), o_ + np.array([0, 0, e * .003]), a_, UP); H.sheet("Blue", Point(0, .82).buffer(.20, 24), o_, a_, UP)
    H.sheet("White", affinity.translate(affinity.scale(Polygon([(-.13, 0), (-.02, .11), (-.02, .045), (.13, .045), (.13, -.045), (-.02, -.045), (-.02, -.11)]), e, 1, origin=(0, 0)), 0, .82), o_ + np.array([0, 0, e * .003]), a_, UP)
H.block(sx - .3, sx + .3, sz - .12, sz + .12, 1.2)
H.finish(sys.argv[1], "spbu", (X1 - X0, 5.8, Z1 - Z0), (.4, 0, 7.2), plain=("Hose",))
