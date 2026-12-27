"""Two food carts on bicycle wheels: fried rice and meatball soup. python3 gerobak.py out-folder [name...]
Their wheels are nodes of their own (WheelFront, WheelBack), so that a pushed cart can roll them."""
import sys
from masakan import *


def paint(rgb, seed, wear=.5):
    """Old paint on boards: joints, runs of dirt, chips that show the wood."""
    n = 768; y, x = np.mgrid[:n, :n] / n; board = np.abs((x * 6) % 1 - .5) > .485; run = np.clip(noise(n, (60, 1), (10, .5), seed=seed).mean(0, keepdims=True) * 2 + noise(n, (14, 1), seed=seed + 1), 0, 3); chip = np.clip((noise(n, (9, 1), (3, .6), seed=seed + 2) - 3.3 + 1.0 * wear * np.clip(np.abs(y - .5) * 2 - .55, 0, 1) * 2) * 3, 0, 1)
    a = np.asarray(image(rgb, noise(n, (30, .03), (2, .02), seed=seed)), float); a = a * (1 - .06 * wear * np.clip(run, 0, 1.6)[..., None]) * (1 - .45 * board[..., None]); a = a * (1 - chip[..., None]) + np.array((150, 104, 62)) * chip[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


class Cart(Eatery):
    def __init__(self):
        super().__init__(); M = self.M; M("Tyre", (.025, .025, .027), .85); M("Wood", image=wood((150, 100, 58)), rough=.7); M("Top", image=wood((172, 118, 70), seed=9), rough=.55, coat=.1); M("Dark", image=wood((112, 74, 44), seed=6), rough=.8); M("GasGreen", (.27, .40, .035), .4, coat=.3); M("Yellow", (.80, .55, .06), .4); M("Red", (.55, .035, .025), .35, coat=.3); M("Soy", (.025, .012, .008), .15, coat=.6); M("Oil", (.72, .47, .04), .12, coat=.6); M("Ash", image=image((166, 170, 173), noise(256, (40, .04), (3, .03), seed=5)), rough=.42, metal=.6)

    def handles(self, x0, x1, y, z, bar_=True):
        """Two shafts that stick out at the end, with a bar between them."""
        s = np.sign(x1 - x0)
        for k in (-1, 1):
            self.bent("Wood", [(x0, y, k * z), ((x0 + x1) / 2, y, k * z), (x1 - s * .05, y + .012, k * z), (x1, y - .004, k * z)], .026, 8)
        if bar_:
            self.rod("Wood", (x1 - s * .07, y + .006, -z), (x1 - s * .07, y + .006, z), .020, 8)

    def wok(self, x, z, y, rad, node="Building"):
        self.turned("Iron", (x, y, z), UP, [(0, 0), (.006, rad * .35), (.045, rad * .75), (.105, rad), (.112, rad), (.055, rad * .73), (.018, rad * .36), (.012, 0)], 36, node)
        for k in (-1, 1):
            t = np.linspace(0, np.pi, 9); self.bent("Iron", np.stack([x + k * (rad - .005 + .040 * np.sin(t)), y + .10 + .022 * np.sin(t), z + .055 * np.cos(t)], 1), .008, 6, node)

    def burner(self, x, z, y, rad):
        self.turned("Black", (x, y, z), UP, [(0, 0), (0, rad), (.012, rad), (.014, rad * .5), (.03, rad * .45), (.032, 0)], 28)
        for i in range(8):
            a = i * np.pi / 4; c, s = np.cos(a), np.sin(a); self.bent("Black", [(x + c * rad * .95, y, z + s * rad * .95), (x + c * rad * .85, y + .045, z + s * rad * .85), (x + c * rad * .45, y + .035, z + s * rad * .45)], .009, 5)

    def fixed(self, out, name, size, stand, **more):
        self.finish(f"{out}/{name}.glb", name, size, stand, kind="furniture", reach=.6, **more)


def nasi(out):
    H = Cart(); M, box, P = H.M, H.box, H.P; r = H.r; k = .0043; X = lambda u: (u - 420) * k; Y = lambda v: (746 - v) * k              # pixels of the front view
    M("Green", image=image((82, 142, 84), noise(512, (40, .02), (6, .012), (1.5, .012), seed=4)), rough=.6); M("Panel", image=paint((236, 188, 60), 3, .8), rough=.65)
    hw, hd, y0, ct = X(633), .39, Y(670), Y(511); t = .07; top = Y(310)
    for x in (-hw, hw - t):                                                 # posts and the frame of the body
        for z in (-hd, hd - t):
            P(x, x + t, y0, top, z, z + t, along="y", mat="Green")
    for y in (y0, ct - .11):
        for z in (-hd + .006, hd - t):
            P(-hw + t, hw - t, y, y + .075, z, z + t - .006, mat="Green")
        for x in (-hw + .006, hw - t):
            P(x, x + t - .006, y, y + .075, -hd + t, hd - t, along="z", mat="Green")
    a, b = y0 + .075, ct - .11; w = 2 * (hw - t)
    def boards(o, d, l, h, n):
        """A boarded face from corner o along d, in a grid fine enough for soft shading at its edges only."""
        u, v = np.meshgrid(np.r_[0, .04, np.linspace(.12, l - .12, max(2, int(l / .15))), l - .04, l], np.r_[0, .03, np.linspace(.07, h - .07, 4), h - .03, h] if h > .2 else np.linspace(0, h, 5)); m = u.shape[1]
        P_ = o + d * u.reshape(-1, 1) + UP * v.reshape(-1, 1); q = [a_ + r_ * m for r_ in range(len(u) - 1) for a_ in range(m - 1)]
        H.put("Panel", turn_in(P_, [t_ for a_ in q for t_ in ((a_, a_ + 1, a_ + m + 1), (a_, a_ + m + 1, a_ + m))], np.tile(n, (len(P_), 1)), np.stack([u.ravel(), v.ravel() / max(h, .5)], 1)))
    for o, d, l in (((-hw + t, a, hd - .022), R, w), ((hw - t, a, -hd + .022), L, w), ((hw - .022, a, hd - t), B, 2 * (hd - t)), ((-hw + .022, a, -hd + t), F, 2 * (hd - t))):
        o, d = np.array(o, float), np.array(d, float); n = np.cross(d, UP); boards(o, d, l, b - a, n)
    box("Dark", -hw + t, hw - t, y0 + .02, y0 + .035, -hd + t, hd - t, .42)
    for t_, h_, x, y, m in (("NASI GORENG", .118, X(420), Y(588), "Red"), ("MIE GORENG  •  KWETIAU  •  KHAS JAWA", .036, X(420), Y(613), "Black")):
        H.solid(m, word(t_, h_, BOLD, (0, 0), .5), (x, y, hd - .022), R, UP, .003); H.solid(m, word(t_, h_, BOLD, (0, 0), .5), (-x, y, -hd + .022), L, UP, .003)
    box("Ash", -hw - .06, hw + .06, ct - .035, ct, -hd - .06, hd + .06, 1.2, .5)
    # roof: beams with yellow boards between, a low gable of sheet metal
    for z in (-hd + .008, hd - .058):
        P(-hw + t, hw - t, Y(350), Y(337), z, z + .05, mat="Green"); P(-hw + t, hw - t, Y(317), top, z, z + .05, mat="Green"); P(-.03, .03, Y(337), Y(317), z, z + .05, along="y", mat="Green"); [boards(np.array([-e * (hw - t), Y(337), z + .025 + e * .010]), np.array([e, 0, 0.]), w, Y(317) - Y(337), np.array([0, 0, e])) for e in (1., -1.)]
    for x in (-hw + .008, hw - .058):
        P(x, x + .05, Y(350), Y(337), -hd + t, hd - t, along="z", mat="Green"); P(x, x + .05, Y(317), top, -hd + t, hd - t, along="z", mat="Green"); [boards(np.array([x + .025 + e * .010, Y(337), e * (hd - t)]), np.array([0, 0, -e]), 2 * (hd - t), Y(317) - Y(337), np.array([e, 0, 0.])) for e in (1., -1.)]
    ex, ez, yr = hw + .16, .50, Y(283)
    for s in (-1, 1):
        c = [(-ex, yr, 0), (-ex, top - .005, s * ez), (ex, top - .005, s * ez), (ex, yr, 0)] if s > 0 else [(ex, yr, 0), (ex, top - .005, s * ez), (-ex, top - .005, s * ez), (-ex, yr, 0)]
        q = [np.array(v) for v in c]; H.quad("Ash", *q, 1.2); H.quad("Ash", *[v - [0, .012, 0] for v in q[::-1]], 1.2); H.box("Green", -ex, ex, top - .045, top - .002, *sorted((s * ez, s * (ez - .03))), .5)
    for x in (-ex, ex):
        s = Polygon([(-ez, top - .045), (ez, top - .045), (ez, top - .002), (0, yr - .010), (-ez, top - .002)]); H.solid("Green", s, (x - (0 if x > 0 else 0) - (.02 if x > 0 else 0), 0, 0), B, UP, .02, back=True)
    # wheels, axle and the two legs at the handle end
    wx, wr = X(388), .315
    for z, n in ((hd + .075, "WheelFront"), (-hd - .075, "WheelBack")):
        H.wheel(n, wx, z, wr, np.sign(z))
    H.rod("Iron", (wx, wr, -hd - .05), (wx, wr, hd + .05), .014, 8)
    for z in (-hd + .035, hd - .035):
        P(hw - .085, hw - .005, .035, y0, z - .035, z + .035, along="y", mat="Wood"); box("Iron", hw - .10, hw + .01, 0, .04, z - .05, z + .05); H.bent("Wood", [(hw - .24, y0, z), (hw - .15, y0 - .07, z), (hw - .06, y0 - .16, z)], .022, 4, step=.3)
        H.box("Iron", wx - .03, wx + .03, wr - .03, y0 + .01, z - .008, z + .008)
    H.handles(hw - .02, X(704), Y(528), hd - .02)
    # the glass case with what goes in
    M("Frame", (.62, .64, .66), .35, .8); cx0, cx1, cz0, cz1 = X(224), X(386), -.31, .09; H.case(cx0, cx1, cz0, cz1, ct, .60, 0, 2, [], "Frame", 0); box("Glass", cx0 + .01, cx1 - .01, ct + .30, ct + .306, cz0 + .01, cz1 - .01); w = (cx1 - cx0) / 3; c = lambda i: cx0 + w * (i + .5); zc = (cz0 + cz1) / 2; ya, yb = ct + .012, ct + .308
    H.balls("RawEgg", c(0), zc + .02, yb, w - .01, .30, .026, 3); H.mound("Chicken", c(1), zc, yb, w - .02, .34, .11, .10, 3); H.mound("Noodle", c(2), zc, yb, w - .01, .34, .14, .06, 4)
    for q in ((-.03, .075, .06), (.05, .08, -.09), (.01, .19, -.02)):
        H.cabbage((c(0) + q[0], ya + q[1], zc + q[2]), .95)
    H.bowls("White", c(1), zc + .08, ya, 1, .075); H.lathe(H.food("Chili"), (c(1), ya + .038, zc + .08), [(0, .062), (.006, 0)], 20); H.rod("Steel", (c(1), ya + .03, zc + .08), (c(1) + .06, ya + .14, zc + .10), .004, 5); H.mound("Bihun", c(1), zc - .10, ya, w - .02, .15, .10, .06, 7); H.mound("Noodle", c(2), zc, ya, w - .01, .34, .13, .06, 5)
    H.stack("White", c(.2), zc, ct + .612, 3, .115); H.stack("Dark", c(1.9), zc, ct + .612, 2, .14)
    # sauces, board and knife, wok
    P(X(404), X(488), ct, ct + .014, hd - .20, hd - .02, mat="Top", bevel=.003); by = ct + .014
    for x, m, l in ((X(415), "Soy", "Red"), (X(436), "Red", "Yellow"), (X(457), "Oil", None)):
        H.sauce(x, hd - .10, by, m, l, "Yellow" if m != "Oil" else "Oil", 1.12)
    H.jar(X(478), hd - .10, by, .10, .034, "Steel", "Bihun"); H.jar(X(478), hd - .19, ct, .10, .034, "Steel", "Orek"); P(X(400), X(470), ct, ct + .018, -.16, .10, mat="Top", bevel=.004)
    H.quad("Steel", (X(412), ct + .020, .03), (X(446), ct + .020, .06), (X(450), ct + .020, .00), (X(414), ct + .020, -.04), both=True); H.rod("Dark", (X(447), ct + .027, .03), (X(470), ct + .027, .05), .010, 6)
    wkx, wkz = X(550), -.02; H.burner(wkx, wkz, ct, .15); H.wok(wkx, wkz, ct + .04, .255); H.mound("Mie", wkx, wkz, ct + .072, .22, .20, .035, .15, 9); H.rod("Dark", (wkx + .08, ct + .16, wkz + .06), (wkx + .28, ct + .28, wkz + .16), .012, 8); H.bent("Steel", [(wkx - .03, ct + .085, wkz + .0), (wkx + .02, ct + .12, wkz + .03), (wkx + .09, ct + .165, wkz + .065)], .006, 6); H.quad("Steel", (wkx - .08, ct + .10, wkz + .02), (wkx - .02, ct + .092, wkz + .05), (wkx + .02, ct + .10, wkz + .0), (wkx - .05, ct + .10, wkz - .04), both=True)
    x = X(587); H.rod("Iron", (x, Y(345), hd - .10), (x, Y(350), hd - .10), .004, 5); H.rod("Dark", (x, Y(350), hd - .10), (x, Y(385), hd - .10), .011, 8); H.rod("Steel", (x, Y(385), hd - .10), (x, Y(415), hd - .10), .005, 6); H.quad("Steel", (x - .042, Y(445), hd - .10), (x + .042, Y(445), hd - .10), (x + .036, Y(413), hd - .10), (x - .036, Y(413), hd - .10), both=True)
    # rack of bottles on the right, towel over the handle bar
    rx, y = hw - .035, Y(441); P(rx - .06, rx + .06, y, y + .012, -.28, .26, along="z")
    for s in (-1, 1):
        for h_ in (.05, .10):
            P(rx + s * .055 - .006, rx + s * .055 + .006, y + h_, y + h_ + .024, -.28, .26, along="z")
        for z in (-.27, 0, .25):
            P(rx + s * .055 - .006, rx + s * .055 + .006, y, y + .12, z - .012, z + .012, along="y")
    for z in (-.275, .255):
        P(rx - .055, rx + .055, y + .05, y + .07, z - .006, z + .006); H.rod("Iron", (rx, y + .10, z), (rx, Y(350), z), .003, 4)
    for i, (m, l) in enumerate((("Soy", "Red"), ("Red", "Yellow"), ("Red", "Yellow"), ("Oil", None), ("Soy", "Yellow"))):
        H.sauce(rx, -.21 + i * .102, y + .012, m, l, "Red" if m == "Soy" else "Yellow", 1.1)
    M("Towel", image=tiles((214, 190, 156), 256, 8, 8, .86, .02, .0), rough=.95, double=True); u, v = np.meshgrid(np.linspace(0, 1, 14), np.linspace(-1, 1, 16)); hx = X(704) - .07; g = np.stack([hx + .024 * np.sign(v) * np.clip(np.abs(v) * 6, 0, 1) + .008 * np.sin(u * 14 + v), Y(528) + .028 - .36 * np.clip(np.abs(v) - .08, 0, 1) * np.where(v < 0, .7, 1), .06 + u * .20], 2); H.put("Towel", turn_in(*skin(g, False)))
    # left end: shelf with a box of spoons and wrapping paper, gas bottle in its cradle
    sx = -hw - .27; P(sx, -hw - .05, ct - .045, ct - .02, -.30, .30, mat="Top")
    for z in (-.24, .24):
        H.bent("Wood", [(-hw, ct - .22, z), (-hw - .10, ct - .13, z), (-hw - .20, ct - .045, z)], .016, 4, step=.3)
    y = ct - .02
    for q in ((sx + .02, sx + .21, .02, .035), (sx + .02, sx + .21, .245, .26), (sx + .02, sx + .035, .035, .245), (sx + .195, sx + .21, .035, .245)):
        P(q[0], q[1], y, y + .09, q[2], q[3], along="x" if q[1] - q[0] > .05 else "z")
    for i in range(9):
        a = i * 2.4; p = np.array([sx + .115 + .04 * np.cos(a), y + .02, .14 + .05 * np.sin(a)]); q = p + [.03 * np.cos(a), .15, .04 * np.sin(a)]; H.rod("Steel", p, q, .003, 4); H.turned("Steel", q, F, [(-.003, 0), (-.002, .013), (.002, .013), (.003, 0)], 8)
    for i in range(9):
        a = r.normal(0, .06); c_, s_ = np.cos(a), np.sin(a); q = [np.array([sx + .12 + u_ * c_ - v_ * s_, y + .003 + i * .004, -.14 + u_ * s_ + v_ * c_]) for u_, v_ in ((-.09, .12), (.09, .12), (.09, -.12), (-.09, -.12))]; H.quad("Paper", *q, both=True)
    gx = -hw - .15; H.gas(gx, .0, y0 + .02, .46)
    for y in (y0 + .01, y0 + .20):
        H.bent("Iron", [(-hw, y, .145), (gx - .10, y, .145), (gx - .145, y, .10), (gx - .145, y, -.10), (gx - .10, y, -.145), (-hw, y, -.145)], .009, 5, step=.05)
    for z in (-.10, 0, .10):
        H.rod("Iron", (gx - .145, y0 + .01, z), (gx - .145, y0 + .20, z), .007, 5)
    for z in (-.12, .12):
        H.rod("Iron", (gx - .14, y0 + .01, z * .8), (-hw, y0 + .01, z * .8), .007, 5)
    H.bent("Red", [(gx + .05, y0 + .38, 0), (gx + .12, y0 + .40, .03), (-hw - .01, y0 + .42, .10), (-hw + .02, y0 + .55, .16)], .009, 6)
    # the storm lantern at the corner of the roof: lights up
    lx, lz, y = hw + .115, hd + .02, Y(432); C = lambda m, prof, seg=20: H.lathe(m, (lx, y, lz), prof, seg); C("Iron", [(0, 0), (0, .058), (.012, .060), (.05, .052), (.058, .03), (.075, .03), (.078, 0)]); C("Lamp", [(.075, 0), (.077, .012), (.10, .016), (.135, .006), (.145, 0)], 12); C("Glass", [(.078, .030), (.115, .046), (.15, .042), (.19, .028)], 24); C("Iron", [(.188, 0), (.188, .034), (.20, .040), (.215, .034), (.24, .028), (.25, .036), (.262, .024), (.27, 0)])
    for s in (-1, 1):
        H.bent("Iron", [(lx + s * .05, y + .02, lz), (lx + s * .078, y + .06, lz), (lx + s * .078, y + .17, lz), (lx + s * .03, y + .215, lz)], .007, 6)
    H.bent("Iron", [(lx - .055, y + .20, lz), (lx - .05, y + .31, lz), (lx, y + .375, lz), (lx + .05, y + .31, lz), (lx + .055, y + .20, lz)], .003, 5); H.rod("Iron", (lx, y + .37, lz), (lx, top - .03, lz), .003, 4); H.rod("Lamp", (-.35, Y(350) + .02, 0), (.35, Y(350) + .02, 0), .013, 10); H.rod("White", (-.38, Y(350) + .042, 0), (.38, Y(350) + .042, 0), .013, 6)
    H.block(-hw - .28, hw + .10, -hd - .12, hd + .12, 1.6); H.block(hw + .10, X(704), -hd, hd, 1.0); H.fixed(out, "gerobak-nasi-goreng", (X(704) + hw + .3, Y(283), 2 * hd + .3), (.55, 0, hd + 1.1), use=dict(on="Nyalakan lampu", off="Matikan lampu"))


def bakso(out):
    H = Cart(); M, box, P = H.M, H.box, H.P; r = H.r; k = .0037; X = lambda u: (u - 444) * k; Y = lambda v: (744 - v) * k
    M("Blue", image=image((62, 118, 160), noise(512, (40, .02), (6, .014), (1.5, .012), seed=4)), rough=.6); M("Board", image=wood((142, 94, 54), seed=12), rough=.75)
    hw, hd, y0, ct = X(686), .34, Y(651), Y(467); t = .062; yt = Y(480)
    xs = (-hw, X(357), X(500), hw - t)
    for z in (-hd, hd - t):
        for i, x in enumerate(xs):
            P(x, x + t, y0, yt, z, z + t, along="y", mat="Blue")
        for y in (y0, yt - .055):
            P(-hw + t, hw - t, y, y + .055, z + .004, z + t - .004, mat="Blue")
    for x in (-hw, hw - t):
        for y in (y0, yt - .055):
            P(x + .004, x + t - .004, y, y + .055, -hd + t, hd - t, along="z", mat="Blue")
    for x in (-hw + .005, hw - .005):                                                    # steel plates at the corners
        for z in (-hd, hd):
            q = sorted((x, x - np.sign(x) * .055)); w = sorted((z - np.sign(z) * .002, z + np.sign(z) * .003)); box("Ash", q[0], q[1], y0 + .002, y0 + .16, w[0], w[1])
            for y in (y0 + .03, y0 + .13):
                H.turned("Iron", (sum(q) / 2, y, z + np.sign(z) * .003), (0, 0, np.sign(z)), [(0, .007), (.003, .005), (.004, 0)], 8)
    for i in range(4):
        z = -hd - .07 + i * (2 * hd + .14) / 4; P(X(188), X(698), ct - .042, ct, z, z + (2 * hd + .14) / 4 - .002, mat="Top")
    a, b = y0 + .055, yt - .055; P(-hw + .02, hw - .02, y0 + .02, y0 + .036, -hd + .02, hd - .02, mat="Board")
    def boards(x0, x1, ya, yb, z, s):                                                     # upright boards, facing s
        n = max(1, round((x1 - x0) / .085)); w = (x1 - x0) / n
        for i in range(n):
            P(x0 + i * w, x0 + (i + 1) * w - .003, ya, yb, *sorted((z, z - s * .014)), along="y", mat="Board", bevel=.003)
    for s in (1, -1):
        z = s * (hd - .018); boards(xs[0] + t, xs[1], a, b, z, s)
        if s > 0:
            boards(xs[1] + t, xs[2], a, Y(541), z, s); P(xs[1] + t + .004, xs[2] - .004, Y(538), b - .003, z - .10, z + .010, mat="Top"); H.bent("Steel", [(X(420), Y(518), z + .010), (X(422), Y(516), z + .034), (X(456), Y(516), z + .034), (X(458), Y(518), z + .010)], .006, 6, step=.02)
            P(xs[2] + t + .004, xs[3] - .004, Y(543), b - .003, z - .10, z + .010, mat="Top"); H.solid("Dark", rect(-.05, -.012, .05, .012), (X(593), b - .012, z + .009), R, UP, .003)
        else:
            boards(xs[1] + t, xs[3], a, b, z, s)
    P(xs[2] + .02, xs[2] + .035, a, b, -hd + t, hd - .03, along="y", mat="Board")
    box("Ash", hw - .022, hw - .012, a, b, -hd + t, hd - t, 1.0)                             # sheet metal at the stove's end
    for z in (-hd + t + .02, hd - t - .02):
        for y in (a + .03, b - .03):
            H.turned("Iron", (hw - .012, y, z), R, [(0, .006), (.003, .004), (.004, 0)], 8)
    ym = (a + b) / 2; P(-hw + .02, xs[1], ym - .008, ym + .008, -hd + .03, hd - .035, mat="Board"); P(xs[1] - .01, xs[1] + .005, a, b, -hd + t, hd - .03, along="y", mat="Board")       # shelves, open at the left end
    M("Motif", image=motif(), rough=.3, coat=.3)
    def rooster(x, z, y, n, rad=.075):
        for i in range(n):
            H.lathe("Motif", (x, y + i * .026, z), [(0, 0), (0, rad * .45), (.012, rad * .48), (.03, rad * .76), (.060, rad), (.063, rad * .98), (.056, rad * .90), (.026, rad * .64), (.016, 0)], 26)
    for y in (a - .018, ym + .008):
        rooster(-hw + .16, .10, y, 4); rooster(-hw + .16, -.08, y, 3 if y > a else 4); box("White", -hw + .08, -hw + .24, y, y + .075, -.25, -.17)
    im = Image.new("RGB", (760, 330), (242, 232, 206)); q = ImageDraw.Draw(im); q.rectangle((10, 10, 750, 320), outline=(150, 120, 90), width=4); q.text((380, 122), "BAKSO SAPI", (178, 36, 28), ImageFont.truetype(INTER % "BlackItalic", 112), "mm"); q.text((380, 240), "ASLI  •  SEDAP  •  GURIH", (178, 36, 28), f_(46, BOLD), "mm")
    aa = np.asarray(im, float) * (1 + .5 * noise(760, (40, .05), (8, .03), seed=9)[:330, :, None]); sx0, sx1, sy0, sy1 = X(222), X(357), Y(558), Y(500)
    im = Image.fromarray(np.clip(aa, 0, 255).astype(np.uint8)); H.print_("Papan", im, (sx0, sy0, hd + .012), R, sx1 - sx0, sy1 - sy0, rough=.7); box("White", sx0, sx1, sy0, sy1, hd - .02, hd + .011); H.print_("Papan", im, (.48, sy0 - .20, -hd - .012), L, .96, .35, rough=.7); box("White", -.48, .48, sy0 - .20, sy0 + .15, -hd - .011, -hd + .02)
    for x in (sx0 + .012, sx1 - .012):
        for y in (sy0 + .012, sy1 - .012):
            H.turned("Steel", (x, y, hd + .012), F, [(0, .006), (.003, .004), (.004, 0)], 8)
    # the stove below the pot
    sx, sz = X(592), .08; q = y0 + .036; box("Blue", sx - .17, sx + .17, q + .012, q + .105, sz - .15, sz + .17, .6); H.turned("Black", (sx, q + .06, sz + .17), F, [(0, .026), (.014, .024), (.016, 0)], 18); H.burner(sx, sz, q + .105, .11); H.lathe("Steel", (sx, q + .16, sz), [(0, 0), (0, .14), (.03, .165), (.14, .172), (.14, 0)], 28)
    for x in (-.13, .13):
        box("Black", sx + x - .02, sx + x + .02, q, q + .012, sz - .12, sz + .14)
    # wheels, legs, shafts
    wx, wr = X(366), .335
    for z, n in ((hd + .08, "WheelFront"), (-hd - .08, "WheelBack")):
        H.wheel(n, wx, z, wr, np.sign(z), 36)
    H.rod("Iron", (wx, wr, -hd - .05), (wx, wr, hd + .05), .014, 8)
    for z in (-hd + .032, hd - .032):
        P(hw - .068, hw, 0, y0, z - .032, z + .032, along="y"); H.bent("Wood", [(X(612), y0, z), (X(640), y0 - .09, z), (X(672), y0 - .20, z)], .020, 4, step=.3); H.box("Iron", wx - .03, wx + .03, wr - .03, y0 + .01, z - .008, z + .008)
    H.handles(hw - .02, X(768), yt - .02, hd + .02); H.handles(-hw + .02, X(147), yt - .02, hd + .02, False)
    # glass case: meatballs and fried tofu above, noodles and crackers below
    M("Frame", (.62, .64, .66), .35, .8); cx0, cx1, cz0, cz1 = X(206), X(433), -.33, .08; hc = Y(303) - ct; H.case(cx0, cx1, cz0, cz1, ct, hc, 0, 2, [], "Frame", 0); ys = ct + hc * .47; box("Glass", cx0 + .01, cx1 - .01, ys - .006, ys, cz0 + .01, cz1 - .01); w = (cx1 - cx0 - .02) / 3; zc = (cz0 + cz1) / 2; c = lambda i: cx0 + .01 + w * (i + .5)
    box("Frame", cx0 - .012, cx1 + .012, ct + hc, ct + hc + .035, cz0 - .012, cz0 + .02); box("Frame", cx0 - .012, cx1 + .012, ct + hc, ct + hc + .035, cz1 - .02, cz1 + .012); box("Frame", cx0 - .012, cx0 + .02, ct + hc, ct + hc + .035, cz0 + .02, cz1 - .02); box("Frame", cx1 - .02, cx1 + .012, ct + hc, ct + hc + .035, cz0 + .02, cz1 - .02)
    for y in (ct + .012, ys):
        for i in range(3):
            H.tray(c(i), zc, y, w - .03, .36)
    for i in (0, 1):
        H.balls("Bakso", c(i), zc, ys + .004, w - .05, .33, .027 if i else .031, 3)
    for i in range(14):
        l = i // 8; H.soft(H.food("Fried"), (c(2) + ((i % 8) % 2 - .5) * .10 + r.normal(0, .008), ys + .035 + l * .055, zc + ((i % 8) // 2 - 1.5 + l * .5) * .080), (.085, .055, .070), .010, .2)
    H.mound("Noodle", c(0), zc, ct + .02, w - .04, .33, .10, .07, 4); H.mound("Bihun", c(1), zc, ct + .02, w - .04, .33, .10, .07, 5)
    for i in range(18):                                                                  # folded fried dumpling skins
        x, z, y, e = c(2) + r.uniform(-.055, .055), zc + r.uniform(-.14, .14), ct + .035 + .0055 * i, r.uniform(0, 6.3); u, v = np.array([np.cos(e), .3, np.sin(e)]) * .055, np.array([-np.sin(e), .15, np.cos(e)]) * .055; p = np.array([x, y, z]); H.quad(H.food("Fried"), p - u - v, p + u - v, p + u * .5 + v + [0, .03, 0], p - u * .7 + v * .8, .2, both=True)
    # the big pot: its lid comes off
    px, pz = X(593), -.02; rad = .245; H.lathe("Steel", (px, ct, pz), [(0, 0), (0, rad + .02), (.012, rad + .02), (.014, rad), (.16, rad), (.168, rad + .008), (.168, rad - .004), (.145, rad - .006)], 40); H.turned(H.food("Broth"), (px, ct + .145, pz), UP, [(-.001, rad - .005), (0, rad - .005), (0, 0)], 40)
    H.box("Steel", px - .002, px + .002, ct + .10, ct + .165, pz - rad + .01, pz + rad - .01); H.box("Steel", px, px + rad - .01, ct + .10, ct + .165, pz - .002, pz + .002)
    for i in range(34):
        a, q = r.uniform(-1.35, 1.35), rad * r.uniform(.16, .80); x, z = q * np.cos(a), q * np.sin(a)
        if x > .04 and abs(z) > .035:
            H.lump("Bakso", (px + x, ct + .148 + r.uniform(-.004, .008), pz + z), .056, .027, 0, 0, .95, int(r.integers(1e6)), .015)
    for s in (-1, 1):
        e = np.linspace(0, np.pi, 9); H.bent("Steel", np.stack([px + s * (rad + .035 * np.sin(e)), 0 * e + ct + .115, pz + .055 * np.cos(e)], 1), .008, 6)
    ly = ct + .170; H.pivot("PotLid", (px, ly, pz), openShift=[-.02, .30, -.10]); H.turned("Steel", (px, ly, pz), UP, [(0, 0), (0, rad + .010), (.008, rad + .010), (.018, rad - .01), (.055, rad * .62), (.072, rad * .25), (.075, 0)], 40, "PotLid"); H.bent("Steel", [(px - .055, ly + .070, pz), (px - .05, ly + .115, pz), (px + .05, ly + .115, pz), (px + .055, ly + .070, pz)], .009, 8, "PotLid", step=.03)
    # sauces, bowls, spring onion, ladle
    bx = X(470); P(bx - .10, bx + .10, ct, ct + .012, .03, .16, mat="Dark", bevel=.003); P(bx - .10, bx + .10, ct, ct + .06, .155, .167, mat="Dark", bevel=.003)
    for x, m, l, cap in ((X(450), "Soy", "Red", "Yellow"), (X(473), "Red", "Yellow", "Red"), (X(494), "White", "Yellow", "Red")):
        H.sauce(x, .09, ct + .012, m, l, cap, 1.05)
    rooster(X(470), .26, ct, 4, .085); H.lathe("White", (X(520), ct, .28), [(0, 0), (0, .035), (.03, .05), (.03, .044), (.024, 0)], 18); H.lathe(H.food("Chili"), (X(520), ct + .022, .28), [(0, .043), (.004, 0)], 18); box("Glass", X(530), X(562), ct, ct + .05, .27, .37); H.mound("Kangkung", X(546), .32, ct + .004, .11, .09, .035, .1, 11)
    H.rod("Wood", (X(655), ct + .02, .30), (X(700), ct + .13, .20), .010, 7); H.lathe("Steel", (X(648), ct, .315), [(0, 0), (.004, .03), (.022, .048), (.025, .046), (.008, .028), (.004, 0)], 18)
    # gas bottle in a wooden cradle at the handle end
    gx = hw + .145; H.gas(gx, .0, y0 + .015, .42); P(hw, gx + .14, y0, y0 + .015, -.14, .14)
    for y in (y0 + .015, y0 + .15):
        P(hw, gx + .14, y, y + .022, .125, .14); P(hw, gx + .14, y, y + .022, -.14, -.125); P(gx + .125, gx + .14, y, y + .022, -.125, .125, along="z")
    for z in (-.1325, .1325):
        P(gx + .115, gx + .14, y0, y0 + .172, z - .0125, z + .0125, along="y")
    H.bent("Red", [(gx - .04, y0 + .345, 0), (hw + .05, y0 + .36, .05), (hw - .03, y0 + .30, .10), (sx + .17, y0 + .10, .08)], .009, 6)
    H.block(X(147), gx + .15, -hd - .12, hd + .12, 1.5); H.fixed(out, "gerobak-bakso", (X(768) - X(147), Y(303), 2 * hd + .3), (.3, 0, hd + 1.1), use=dict(on="Buka panci", off="Tutup panci"))


def motif(n=512):
    """White glaze with a red cockerel flower and green leaves, twice round; our own drawing."""
    im = Image.new("RGB", (n, n), (238, 238, 232)); d = ImageDraw.Draw(im)
    for x in (128, 384):
        y = 300
        for a in range(5):
            t = a * 1.2566 - 1.57; d.ellipse((x + 22 * np.cos(t) - 17, y + 30 * np.sin(t) - 22, x + 22 * np.cos(t) + 17, y + 30 * np.sin(t) + 22), fill=(196, 34, 36))
        d.ellipse((x - 9, y - 12, x + 9, y + 12), fill=(236, 186, 60))
        for s in (-1, 1):
            d.polygon([(x + s * 26, y + 26), (x + s * 74, y - 6), (x + s * 84, y + 34), (x + s * 50, y + 58)], fill=(46, 116, 62))
    d.rectangle((0, 196, n, 204), fill=(60, 96, 160)); return im


ALL = {"gerobak-nasi-goreng": nasi, "gerobak-bakso": bakso}
if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1])
