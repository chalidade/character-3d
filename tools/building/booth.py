"""Four food stalls: risol booth, tea stand, coffee container and a drinks cart on wheels. python3 booth.py out-folder [name...]"""
import sys
from bagian import *

ROUND = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
PLANK = [(0, 0), (.04, -.008), (.10, -.008), (.14, 0), (1, 0)]                          # boards with a groove
BOX = [(0, 0), (.30, 0), (.40, -.035), (.90, -.035), (1, 0)]                            # the steel of a container
ft = lambda s, b=BLACK: ImageFont.truetype(b, s)


class Booth(Shop):
    def __init__(self):
        super().__init__(); M = self.M; M("Tyre", (.03, .03, .032), .8); M("Hub", (.55, .20, .06), .5); M("Steel", (.45, .46, .47), .35, .85); M("Dark", (.035, .037, .042), .5); M("White", (.82, .82, .80), .5); M("Glass", (.60, .70, .74), .04, .1, alpha=.22, double=True); self.lamp("Lamp", (.95, .94, .90), (1, .90, .72), 2.0)

    def caster(self, x, z, y, r=.075, yaw=.5):
        d = np.array([np.cos(yaw), 0, np.sin(yaw)]); s = np.array([-d[2], 0, d[0]]); c = np.array([x, r, z]) + d * .025
        self.turned("Tyre", c, s, [(-.018, r * .62), (-.018, r * .90), (-.012, r), (.012, r), (.018, r * .90), (.018, r * .62)], 24); self.turned("Hub", c, s, [(-.014, 0), (-.014, r * .62), (.014, r * .62), (.014, 0)], 20)
        for k in (-1, 1):
            p = c + s * k * .024; q = np.array([x, y - .012, z]) + s * k * .024; self.quad("Steel", p - d * .012, p + d * .012, q + d * .035, q - d * .035, both=True)
        self.turned("Steel", c, s, [(-.03, 0), (-.03, .010), (.03, .010), (.03, 0)], 8); box_ = .05; self.box("Steel", x - box_, x + box_, y - .012, y, z - box_, z + box_)

    def clad(self, mat, o, a, w, h, hole=None, profile=PLANK, pitch=.15, inner=None):
        """A ribbed wall with at most one opening."""
        o, a = np.asarray(o, float), np.asarray(a, float); n = np.cross(a, UP)
        for q in ([(0, 0, w, h)] if hole is None else [(0, 0, hole[0], h), (hole[2], 0, w, h), (hole[0], 0, hole[2], hole[1]), (hole[0], hole[3], hole[2], h)]):
            if q[2] - q[0] > .01 and q[3] - q[1] > .01:
                self.ribbed(mat, o + a * q[0] + UP * np.array(q[1]), a, UP, q[2] - q[0], q[3] - q[1], profile, pitch, step=.5)
                if inner:
                    self.sheet(inner, rect(0, 0, q[2] - q[0], q[3] - q[1]), o + a * q[2] + UP * np.array(q[1]) - n * .045, -a, UP, 1, .5)

    def flap(self, mat, o, a, w, l, rise, edge=None, t=.035, under=None, struts=.62, pitch=.12):
        """An awning that swings up: hinged at o along a, l long, its front edge `rise` higher; gas struts hold it."""
        o, a = np.asarray(o, float), np.asarray(a, float); n = np.cross(a, UP); d = np.sqrt(l * l - rise * rise) * n + rise * np.array(UP); d /= np.linalg.norm(d); up = np.cross(a, -d); up = up if up[1] > 0 else -up
        self.ribbed(under or mat, o + a * w, -a, d, w, l, PLANK, pitch, step=.5) if np.cross(-a, d)[1] < 0 else self.ribbed(under or mat, o, a, d, w, l, PLANK, pitch, step=.5)
        P = o + up * t; self.quad(edge or mat, *((P, P + a * w, P + a * w + d * l, P + d * l) if np.cross(a, d)[1] > 0 else (P + a * w, P, P + d * l, P + d * l + a * w)))
        for p, e in ((o + d * l, a * w), (o, a * w), (o, d * l), (o + a * w, d * l)):
            self.quad(edge or mat, p, p + e, p + e + up * t, p + up * t, both=True)
        for s in (.05, w - .05):
            p, q = o + a * s + d * l * .62 - up * .004, o + a * s - np.array(UP) * struts + n * .02; m = q + (p - q) * .55; self.rod("Dark", q, m, .013, 8); self.rod("Steel", m, p, .007, 8)
        return lambda s, v, u=0: o + a * s + d * v - up * u, d, up


def cutout(H, name, words, at, a, b, s, depth=.05, board="White", ink="Dark"):
    """A sign cut round its letters: a dark rim, a white board and solid letters. words: (text, height, x, y, material, font, lean)."""
    ws = [(word(t, h, f_, (x, y), .5, l), m) for t, h, x, y, m, f_, l in words]; g = unary_union([w for w, _ in ws]).buffer(.055 * s).buffer(-.012 * s).simplify(.001); g = unary_union([Polygon(p.exterior) for p in getattr(g, "geoms", [g])]); at, a_, b_ = np.asarray(at, float), np.asarray(a, float), np.asarray(b, float); n = np.cross(a_, b_)
    H.solid(ink, g.buffer(.010 * s), at, a, b, depth, back=True); H.solid(board, g, at + n * depth, a, b, .008)
    for w, m in ws:
        H.solid(m, w.simplify(.0006), at + n * (depth + .008), a, b, .014)


def risol(out):
    H = Booth(); M, box = H.M, H.box; c = (206, 78, 24)
    M("Orange", image=image(c, noise(256, (30, .02), (1, .015))), rough=.55, coat=.1); M("Deep", (.36, .055, .010), .6); M("Roof", (.045, .048, .055), .6); M("Inner", (.52, .53, .54), .8); M("Mesh", image=image((92, 94, 98), noise(128, (.6, .28), seed=3)), rough=.4, metal=.6); M("Cream", (.80, .66, .45), .6); M("Letter", (.78, .20, .02), .45, coat=.3)
    w, d, y0, h = 1.22, .82, .20, 2.12; y1 = y0 + h; cy = 1.04
    for x in (-w + .1, 0, w - .1):
        for z in (-d + .1, d - .1):
            H.caster(x, z, y0, yaw=.4 + x + z)
    box("Orange", -w, w, y0, y0 + .06, -d, d); box("Inner", -w + .05, w - .05, y0 + .06, y0 + .07, -d + .05, d - .05, skip="d")
    for x in (-w, w - .07):
        for z in (-d, d - .07):
            box("Orange", x, x + .07, y0, y1, z, z + .07, skip="td")
    box("Orange", -w, w, y1 - .10, y1, d - .07, d); box("Orange", -w, w, y1 - .10, y1, -d, -d + .07); box("Orange", -w, -w + .07, y1 - .10, y1, -d + .07, d - .07); box("Orange", w - .07, w, y1 - .10, y1, -d + .07, d - .07); y2 = y0 + .06; hh = y1 - .10 - y2
    H.clad("Orange", (-w + .07, y2, d - .02), R, 2 * w - .14, cy - y2, inner="Inner"); H.clad("Orange", (w, y2, -d), L, 2 * w, hh, inner="Inner")
    H.clad("Orange", (-w + .02, y2, -d + .07), F, 2 * d - .14, hh, (.55, cy - y2, 2 * d - .14, hh), inner="Inner"); H.clad("Orange", (w - .02, y2, d - .07), B, 2 * d - .14, hh, (.06, cy - y2, .40, 1.72 - y2), inner="Inner")
    H.sheet("Inner", rect(0, 0, 2 * w - .1, 2 * d - .1), (-w + .05, y1 - .01, -d + .05), R, F, 1, .5)
    # paint that runs down the front, a little proud of the boards
    t = np.linspace(0, 1, 90); top = .10 * np.clip(t * 9, 0, 1) + .44 * np.clip((t - .22) / .24, 0, 1) ** 1.2 * (1 + 0 * t) + .10 * np.sin((t - .2) * 26) * np.clip((t - .30) * 4, 0, 1) + .16 * np.clip((t - .80) * 6, 0, 1); W = 2 * w - .14; run = Polygon([(t[0] * W + .45, 0), *[(a * (W - .45) + .45, b) for a, b in zip(t, np.clip(top, 0, .74))], (W, 0)]).buffer(0)
    H.sheet("Cream", run, (-w + .07, y2 + .002, d - .008), R, UP, 1, .5)
    box("Orange", -w - .10, w + .02, cy, cy + .045, d - .10, d + .20); box("Orange", -w - .20, -w + .10, cy, cy + .045, -d + .60, d + .20)        # serving shelf round the corner
    for a_, l in ((((-w + .07, cy + .045, d - .05), R), 2 * w - .14), (((-w + .045, cy + .045, -d + .62), F), 2 * d - .75), (((w - .045, cy + .045, d - .07), B), .36)):
        o, e = a_; H.bar("Dark", o, e, 0, l, 0, .02, -.02, .02); H.bar("Dark", o, e, 0, l, .125, .145, -.02, .02); H.sheet("Mesh", rect(0, .02, l, .125), np.array(o) + np.cross(e, UP) * .004, e, UP, .12); H.sheet("Mesh", rect(0, .02, l, .125), np.array(o) + np.array(e) * l - np.cross(e, UP) * .004, -np.array(e), UP, .12)
        for s in (0, .5, 1):
            H.bar("Dark", o, e, *sorted((s * l - .01, s * l + .01)), 0, .14, -.021, .021)
    H.flap("Orange", (-w - .03, 1.98, d + .01), R, 2 * w + .06, .62, .13, struts=.55); H.flap("Orange", (-w - .01, 1.86, -d + .60), F, 2 * d - .66, .46, .08, struts=.50)

    p = lambda x, z, y: (x, y1 + (z + d + .22) / (2 * d + .56) * .14 + y, z); xs, zs = (-w - .30, w + .32), (-d - .22, d + .34); a = [p(xs[0], zs[1], 0), p(xs[1], zs[1], 0), p(xs[1], zs[0], 0), p(xs[0], zs[0], 0)]; b = [tuple(np.array(q) + [0, .11, 0]) for q in a]
    H.quad("Roof", *b); H.quad("Roof", *a[::-1]); [H.quad("Roof", a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]) for i in range(4)]
    # door, window and fittings
    H.bar("Deep", (w - .02, y0, d - .07), B, .56, 1.34, .06, 1.92, -.004, .006); H.clad("Orange", (w - .010, y0 + .09, d - .66), B, .72, 1.80); H.bar("Steel", (w, y0, d - .07), B, .64, .67, .88, 1.00, 0, .012); H.bar("Steel", (w, y0, d - .07), B, .64, .76, .94, .955, .02, .035)
    for q in ((.04, .06, cy - y2, 1.74 - y2), (.40, .42, cy - y2, 1.74 - y2), (.04, .42, 1.72 - y2, 1.74 - y2)):
        H.bar("Dark", (w - .02, y2, d - .07), B, *q, -.02, .02)
    H.sheet("Glass", rect(.06, cy - y2 + .145, .40, 1.72 - y2), (w - .03, y2, d - .07), B, UP)
    box("Inner", -w + .10, w - .10, cy - .06, cy, -d + .10, -d + .50); box("White", .55, 1.0, cy, cy + .55, -d + .10, -d + .46); H.box("Glass", .60, .95, cy + .08, cy + .50, -d + .46, -d + .465); box("Steel", -.55, .20, cy, cy + .16, -d + .14, -d + .48)       # fridge and fryer
    for i in range(14):
        H.turned("Cream" if i % 3 else "Letter", (-.48 + (i % 7) * .10, cy + .18 + .02 * (i // 7), -d + .22 + .14 * (i // 7)), F, [(-.05, 0), (-.045, .024), (.045, .024), (.05, 0)], 10)
    box("White", -.62, .62, 1.94, 1.98, d - .30, d - .24); H.rod("Lamp", (-.58, 1.925, d - .27), (.58, 1.925, d - .27), .016, 10)
    cutout(H, "Sign", [("RISOL", .235, -.10, .20, "Letter", ROUND, 0), ("EMAK", .18, .74, .235, "Letter", ROUND, 0), ("ANGET TERUS", .058, .22, .075, "Dark", BOLD, 0)], (-.70, y1 + .20, d + .26), unit(np.array([[1, .045, 0]]))[0], UP, 1.0)
    cutout(H, "Sign2", [("RISOL", .125, .22, .15, "Letter", ROUND, 0), ("EMAK", .10, .675, .152, "Letter", ROUND, 0), ("ANGET TERUS", .036, .40, .075, "Dark", BOLD, 0)], (-w + .10, y2 + .26, d - .010), R, UP, .62, .02)
    H.block(-w - .1, w, -d, d + .06, 2.5); H.finish(f"{out}/booth-risol.glb", "booth-risol", (2 * w + .62, y1 + .75, 2 * d + .9), (.9, 0, d + 1.1), kind="furniture", reach=.8, use=dict(on="Nyalakan lampu", off="Matikan lampu"))


def teh(out):
    H = Booth(); M, box = H.M, H.box; g = (24, 122, 74); M("Green", (.010, .185, .072), .5, coat=.1); M("Cloth", image=image(g, noise(256, (20, .03), (1, .02))), rough=.75, double=True); M("Wood", image=wood((206, 170, 122)), rough=.6); M("Panel", (.80, .77, .74), .5, coat=.2); M("Tea", (.30, .08, .015), .12, coat=.6); M("Cup", (.85, .88, .88), .15, alpha=.45)
    w, d, y0, cy, top = .80, .42, .17, .98, 2.12
    for x in (-w + .06, w - .06):
        for z in (-d + .06, d - .06):
            H.caster(x, z, y0, yaw=x * 2 + z)
    box("Green", -w - .03, w + .03, y0, y0 + .055, -d - .03, d + .03); box("Panel", -w, w, y0 + .055, cy - .05, -d, d, skip="td"); box("Green", -w - .02, w + .02, cy - .05, cy, -d - .02, d + .02)
    for x in (-w + .03, w - .03):
        for z in (-d + .03, d - .03):
            H.plank(x - .024, x + .024, cy, top + .04, z - .024, z + .024, "y", "Wood", .003)
    for s in (-1, 1):                                                  # folding shelves at both ends
        a, b = sorted((s * (w + .02), s * (w + .36))); H.plank(a, b, cy - .03, cy, -d, d, "z", "Wood", .003)
        for z in (-d + .12, d - .12):
            H.bent("Wood", [(s * w, cy - .24, z), (s * (w + .12), cy - .15, z), (s * (w + .24), cy - .03, z)], .012, 6)
    for z in (-d + .05, d - .05):
        H.plank(-w + .05, w - .05, top - .02, top + .02, z - .02, z + .02, "x", "Wood", .003)
    # glass on three sides
    for o, a, l in (((-w + .06, cy, d - .02), R, 2 * w - .12), ((w - .02, cy, d - .06), B, 2 * d - .12), ((-w + .02, cy, -d + .06), F, 2 * d - .12)):
        H.sheet("Glass", rect(0, 0, l, .24), o, a, UP); H.bar("Steel", o, a, 0, l, .238, .246, -.004, .004)
    # arched roof with a scalloped edge
    n = 28; hw, hd, rise = w + .26, d + .26, .34; u = np.linspace(-1, 1, n + 1); X, Y = u * hw, top + .04 + rise * (1 - np.abs(u) ** 2.3); val = lambda s, k: .085 + .045 * np.abs(np.sin(np.pi * s * k))
    for i in range(n):
        for j in range(4):
            z0, z1 = -hd + 2 * hd * j / 4, -hd + 2 * hd * (j + 1) / 4; H.quad("Cloth", (X[i], Y[i], z1), (X[i + 1], Y[i + 1], z1), (X[i + 1], Y[i + 1], z0), (X[i], Y[i], z0), .5)
    def cloth(o, a, l, tops, k):                                         # an end or a side: from the arch down to the scallops
        s = np.linspace(0, 1, 97); up = np.interp(s, np.linspace(0, 1, len(tops)), tops); g_ = Polygon([(p * l, -q) for p, q in zip(s, val(s, k))] + [(p * l, q) for p, q in zip(s[::-1], up[::-1])]).buffer(0); H.sheet("Cloth", g_, o, a, UP, .5, .3)
    e = top + .04
    cloth((-hw, e, hd), R, 2 * hw, Y - e, 8); cloth((hw, e, -hd), L, 2 * hw, (Y - e)[::-1], 8); cloth((hw, e, hd), B, 2 * hd, [0, 0], 5); cloth((-hw, e, -hd), F, 2 * hd, [0, 0], 5)
    H.sheet("Wood", rect(-w, -d, w, d), (0, top + .02, 0), R, F, .42)
    for x in (-.42, 0, .42):
        H.turned("White", (x, top + .02, .1), (0, -1, 0), [(0, .05), (.02, .05), (.02, .042)], 20); H.turned("Lamp", (x, top + .02, .1), (0, -1, 0), [(.012, .042), (.014, 0)], 20)
    # name on the roof and the front print
    for t, h, x, y, f_ in (("Teh", .040, -.115, .235, MEDIUM), ("Ningrat", .095, 0, .110, BOLD), ("wangi sampai gang", .030, .06, .055, MEDIUM)):
        H.sheet("White", word(t, h, f_, (x, y), .5), (0, e, hd + .004), R, UP); H.sheet("White", word(t, h, f_, (x, y), .5), (0, e, -hd - .004), L, UP)
    W_, H_ = 1500, 700; im = Image.new("RGB", (W_, H_), (240, 234, 228)); q = ImageDraw.Draw(im); G = (22, 118, 72)
    def mega(x, y, s, fl):                                               # cloud pattern like the batik of Cirebon, our own drawing
        for k, c in ((1, G), (.78, (240, 234, 228)), (.60, (70, 156, 108)), (.40, (240, 234, 228)), (.24, G)):
            pts = [(x + fl * s * k * (np.cos(t) * 1.7 + .22 * np.cos(5 * t)), y + s * k * (np.sin(t) * .8 + .16 * np.sin(4 * t))) for t in np.linspace(0, 2 * np.pi, 80)]; q.polygon(pts, fill=c)
    def flower(x, y, s):
        for i in range(4):
            a = np.pi / 2 * i + .3; pts = [(x + s * (r * np.cos(a) - v * np.sin(a)), y + s * (r * np.sin(a) + v * np.cos(a))) for r, v in [(.08, 0), (.45, .24), (1, 0), (.45, -.24)]]; q.polygon([tuple(p) for p in smooth(pts, n=8)], fill=G)
        q.ellipse((x - s * .13, y - s * .13, x + s * .13, y + s * .13), fill=(226, 200, 120))
    mega(150, 90, 120, 1); mega(1350, 610, 120, -1); flower(1370, 130, 120); flower(140, 570, 120)
    q.text((440, 190), "Teh", G, ft(92, BOLD), "ls"); q.text((432, 400), "Ningrat", G, ft(214, BOLD), "ls"); q.text((1160, 486), "wangi sampai gang", G, ft(58, MEDIUM), "rs"); q.polygon([tuple(p) for p in smooth([(1110, 190), (1150, 130), (1210, 120), (1190, 180), (1130, 205)], n=8)], fill=(96, 176, 84)); q.text((750, 628), "ES TEH  ·  TEH TARIK  ·  TEH LEMON", (120, 118, 110), ft(34, BOLD), "mm")
    fw, fh = 2 * w - .02, cy - .05 - y0 - .055 - .02; H.print_("Iklan", im, (-w + .01, y0 + .065, d + .003), R, fw, fh)
    # cups, a tea urn and lemons on the counter
    H.lathe("Steel", (-.45, cy, -.05), [(0, 0), (0, .13), (.34, .13), (.36, .12), (.40, .05), (.43, .02), (.44, .025), (.46, .02), (.465, 0)], 28); H.rod("Dark", (-.45, cy + .06, .08), (-.45, cy + .06, .14), .012, 8)
    for i in range(8):
        x, z = .10 + (i % 4) * .13, -.12 + (i // 4) * .15; H.lathe("Cup", (x, cy, z), [(0, 0), (0, .030), (.12, .042), (.122, .044), (.124, .042)], 18); H.lathe("Tea", (x, cy + .004, z), [(0, 0), (0, .027), (.095, .037), (.0955, 0)], 16); H.rod("Green", (x + .01, cy + .02, z), (x + .025, cy + .18, z), .004, 5)
    H.block(-w - .36, w + .36, -d, d, 1.4); H.finish(f"{out}/stand-teh.glb", "stand-teh", (2 * hw, e + rise, 2 * hd), (.7, 0, d + 1.0), kind="furniture", reach=.6, plain=("Cloth", "Tea", "Cup"), use=dict(on="Nyalakan lampu", off="Matikan lampu"))


def kopi(out):
    H = Booth(); M, box = H.M, H.box; M("Steelwhite", image=image((226, 226, 222), noise(256, (30, .02), (1, .012))), rough=.55, coat=.1); M("Wood", image=wood((134, 88, 52)), rough=.6); M("Cream", (.72, .62, .48), .8); M("Board", (.05, .042, .036), .8); M("Chrome", (.62, .63, .64), .22, .95); M("Jar", (.80, .72, .60), .3, coat=.4); M("Bread", (.52, .26, .08), .75); M("Sugar", (.85, .76, .62), .7); M("Bean", (.10, .045, .02), .5)
    w, d, y0, h, cy = 1.50, 1.12, .0, 2.46, 1.06; S = "Steelwhite"
    for y in (.03, h - .13):                                              # frame of the container with its corner castings
        for q in ((-w, w, d - .07, d), (-w, w, -d, -d + .07), (-w, -w + .07, -d, d), (w - .07, w, -d, d)):
            box(S, q[0], q[1], y, y + .10, q[2], q[3])
    for x in (-w, w - .10):
        for z in (-d, d - .10):
            box(S, x, x + .10, .03, h - .03, z, z + .10)
            for y in (0, h - .13):
                e = .012; box(S, x - e, x + .10 + e, y, y + .13, z - e, z + .10 + e)
                for o, a in (((x, y, z + .10 + e), R), ((x + .10, y, z - e), L), ((x + .10 + e, y, z + .10), B), ((x - e, y, z), F)):
                    H.sheet("Dark", affinity.scale(Point(.05, .065).buffer(.022, 8), 1, 1.35), np.array(o) + np.cross(a, UP) * .001, a, UP)
    for x in (-.55, .55):
        H.bar("Dark", (0, .03, d), R, x - .14, x + .14, .02, .08, 0, .002)
    x0, x1, o1 = -w + .62, w - .14, 2.02; i0, i1 = -w + .10, w - .10; B0, B1 = .13, h - .13
    H.clad(S, (i0, B0, d - .02), R, i1 - i0, B1 - B0, (x0 - i0, cy - B0, x1 - i0, o1 - B0), BOX, .22, "Cream"); H.clad(S, (i1, B0, -d + .02), L, i1 - i0, B1 - B0, None, BOX, .22, "Cream"); H.clad(S, (-w + .02, B0, -d + .10), F, 2 * d - .2, B1 - B0, (.75, cy - B0, 1.65, o1 - B0), BOX, .20, "Cream"); H.clad(S, (w - .02, B0, d - .10), B, 2 * d - .2, B1 - B0, None, BOX, .20, "Cream")
    H.ribbed(S, (-w + .06, h - .05, d - .06), R, B, 2 * w - .12, 2 * d - .12, BOX, .24, step=.6); H.sheet("Cream", rect(0, 0, 2 * w - .2, 2 * d - .2), (-w + .1, B1 - .05, -d + .1), R, F, 1, .5); box("Wood", i0, i1, .10, .13, -d + .1, d - .1, .42, skip="d")
    # opening lined with wood, serving shelves and the flap
    P = lambda *q, along="x": H.plank(*q, along, "Wood", .004)
    P(x0 - .06, x0, cy, o1 + .05, d - .16, d + .03, along="y"); P(x1, x1 + .05, cy, o1 + .05, d - .16, d + .03, along="y"); P(x0 - .06, x1 + .05, o1, o1 + .05, d - .16, d + .03); P(x0 - .12, x1 - .60, cy - .05, cy, d - .40, d + .24); P(x1 - .74, x1 + .08, cy - .19, cy - .14, d - .30, d + .26); P(x0, x1 - .62, cy, cy + .14, d - .20, d - .16)
    at, _, _ = H.flap("Wood", (-w + .06, 2.08, d + .02), R, 2 * w - .14, .82, .12, struts=.62, pitch=.14); H.flap("Wood", (-w - .01, 2.02, -d + .82), F, .96, .50, .10, struts=.52)
    for x in (.62, 1.42, 2.22):
        for v in (.38,):
            p = at(x, v, .002); H.turned("Lamp", p, (0, -1, 0), [(0, .055), (.006, .055), (.007, 0)], 20)
    for x in (-.3, .35, 1.0):
        H.turned("Lamp", (x, B1 - .052, .2), (0, -1, 0), [(0, .06), (.008, .06), (.009, 0)], 20)
    # inside: back shelf with jars, menu board, machine, grinder
    zb = -d + .16; P(-.30, i1 - .05, 1.52, 1.555, zb - .02, zb + .24); r = np.random.default_rng(2)
    for i in range(10):
        x, k = .02 + i * .125, r.uniform(.8, 1.35); m = ("Jar", "Bean", "White", "Wood")[i % 4]; H.lathe(m if m != "Wood" else "Jar", (x, 1.555, zb + .10), [(0, 0), (0, .042), (.11 * k, .042), (.12 * k, .036), (.125 * k, .038), (.15 * k, .038), (.152 * k, 0)], 14)
    P(-.34, .32, 1.62, 2.12, zb + .0, zb + .03); H.box("Board", -.31, .29, 1.65, 2.09, zb + .03, zb + .034); im = Image.new("RGB", (600, 440), (24, 20, 18)); q = ImageDraw.Draw(im); q.text((300, 44), "HARI INI", (232, 220, 196), ft(40, BOLD), "mm")
    for i, (a, b) in enumerate((("Kopi tubruk", "8"), ("Kopi susu", "12"), ("Tiwul latte", "15"), ("Teh manis", "6"), ("Roti bakar", "13"))):
        q.text((50, 110 + i * 62), a, (214, 206, 190), ft(34, MEDIUM), "lm"); q.text((550, 110 + i * 62), b, (214, 206, 190), ft(34, MEDIUM), "rm")
    H.print_("Papan", im, (-.31, 1.65, zb + .036), R, .60, .44, rough=.8)
    box("Wood", x0 + .02, i1, .13, cy - .02, zb - .02, zb + .50, .42); box("Wood", x0 + .02, x1 - .62, cy - .12, cy - .05, d - .60, d - .16, .42)
    mx, mz = -.28, d - .36; y = cy; box("Chrome", mx - .30, mx + .30, y + .06, y + .14, mz - .22, mz + .22); box("Chrome", mx - .30, mx + .30, y + .28, y + .44, mz - .22, mz + .24); box("Chrome", mx - .29, mx + .29, y + .14, y + .28, mz - .22, mz + .02); box("Dark", mx - .27, mx + .27, y + .335, y + .39, mz + .24, mz + .243)
    for x in (-.24, .24):
        for z in (-.16, .16):
            H.rod("Dark", (mx + x, y, mz + z), (mx + x, y + .06, mz + z), .02, 8)
    for x in (-.14, .14):
        H.lathe("Dark", (mx + x, y + .20, mz + .12), [(0, 0), (0, .032), (.05, .035), (.08, .035)], 14); H.rod("Dark", (mx + x, y + .225, mz + .14), (mx + x, y + .215, mz + .30), .013, 8); H.lathe("White", (mx + x, y + .14, mz + .12), [(0, 0), (0, .024), (.045, .034), (.047, .030), (.006, .02), (.006, 0)], 14)
    for i in range(10):
        H.lathe("White", (mx - .24 + (i % 5) * .12, y + .44, mz - .08 + (i // 5) * .13), [(0, 0), (0, .028), (.05, .040), (.053, .036), (.01, .024), (.01, 0)], 12)
    gx = mx + .48; box("Dark", gx - .075, gx + .075, y, y + .05, mz - .10, mz + .14); box("Dark", gx - .065, gx + .065, y + .05, y + .30, mz - .10, mz + .06); H.lathe("Bean", (gx, y + .31, mz - .02), [(0, 0), (0, .04), (.10, .085), (.10, 0)], 18); H.lathe("Glass", (gx, y + .30, mz - .02), [(0, .045), (.16, .10)], 18); H.lathe("Dark", (gx, y + .46, mz - .02), [(0, 0), (0, .104), (.02, .10), (.022, 0)], 18); H.lathe("Wood", (x0 + .14, y, mz + .06), [(0, 0), (0, .05), (.11, .05), (.11, .044), (.01, .044), (.01, 0)], 14)
    for i in range(12):
        a = i * 2.4; H.rod("Cream", (x0 + .14 + .015 * np.cos(a), y + .02, mz + .06 + .015 * np.sin(a)), (x0 + .14 + .04 * np.cos(a), y + .20, mz + .06 + .04 * np.sin(a)), .0035, 5)
    # curved show case with cakes
    a, b, sy, sz0, sz1 = x1 - .70, x1 + .04, cy - .14, d - .22, d + .24; prof = [(sz1, sy + .05), (sz1, sy + .22), (sz1 - .02, sy + .36), (sz1 - .10, sy + .47), (sz1 - .22, sy + .52), (sz0, sy + .53)]; q = smooth([*prof], close=False, n=5)
    box("Dark", a, b, sy, sy + .05, sz0, sz1 + .01)
    for i in range(len(q) - 1):
        H.quad("Glass", (a, q[i][1], q[i][0]), (b, q[i][1], q[i][0]), (b, q[i + 1][1], q[i + 1][0]), (a, q[i + 1][1], q[i + 1][0]))
    side = Polygon([(sz0, sy + .05), *q, (sz0, sy + .53)]); rim = side.difference(side.buffer(-.022))
    for x in (a, b - .015):
        H.solid("Dark", affinity.scale(rim, -1, 1, origin=(0, 0)), (x, 0, 0), B, UP, .015, back=True)
    H.sheet("Glass", affinity.scale(side, -1, 1, origin=(0, 0)), (b, 0, 0), B, UP); H.sheet("Glass", side, (a, 0, 0), F, UP); box("Dark", a, b, sy + .50, sy + .53, sz0, sz0 + .05)
    for k, yy in enumerate((sy + .055, sy + .20, sy + .345)):
        dp = sz1 - .03 - (.05 if k == 2 else 0); box("Glass", a + .02, b - .02, yy - .006, yy, sz0 + .02, dp)
        for i in range(12 if k < 2 else 10):
            x, z = a + .08 + (i % 6) * .115 - (.0), dp - .09 - (i // 6) * .14; m = ("Bread", "Sugar", "Bread", "Bean")[(i + k * 2) % 4]; H.lathe(m, (x, yy, z), [(0, 0), (0, .036), (.018, .046), (.040, .040), (.052, .022), (.055, 0)] if (i + k) % 3 else [(0, 0), (0, .034), (.05, .040), (.052, .046), (.075, .034), (.082, 0)], 14)
    # menu on the left, our mark, letters on the roof, door
    P(-w + .13, x0 - .10, 1.02, 1.94, d + .0, d + .03); im = Image.new("RGB", (460, 1040), (244, 240, 230)); q = ImageDraw.Draw(im); K = (30, 28, 28)
    def mug(q, x, y, s, k=K):                                              # a cup with one eye open: melek sebentar
        lw = max(3, int(s * .06)); q.rounded_rectangle((x - s * .6, y - s * .5, x + s * .6, y + s * .62), int(s * .28), outline=k, width=lw); q.arc((x + s * .42, y - s * .28, x + s * 1.02, y + s * .32), -90, 90, k, lw); q.ellipse((x - s * .36, y - s * .12, x - s * .14, y + s * .10), fill=k); q.arc((x + s * .10, y - s * .12, x + s * .38, y + s * .12), 10, 170, k, lw); q.arc((x - s * .22, y + s * .10, x + s * .24, y + s * .40), 20, 160, k, lw)
        for i in (-1, 0, 1):
            q.line([(x + i * s * .28 + s * .07 * np.sin(t * 6), y - s * .62 - t * s * .36) for t in np.linspace(0, 1, 14)], fill=k, width=lw, joint="curve")
    mug(q, 215, 170, 100); q.text((230, 290), "MELEK SEBENTAR", K, ft(39), "mm")
    for i, (a_, b_) in enumerate((("Kopi tubruk", "8"), ("Kopi susu", "12"), ("Kopi jahe", "10"), ("Tiwul latte", "15"), ("Teh manis", "6"), ("Roti bakar", "13"), ("Pisang goreng", "7"))):
        q.text((46, 380 + i * 62), a_, K, ft(33, MEDIUM), "lm"); q.text((414, 380 + i * 62), b_, K, ft(33, BOLD), "rm")
    q.text((230, 880), "Kuat sampai", K, ft(34, BOLD), "mm"); q.text((230, 924), "jam sepuluh.", K, ft(34, BOLD), "mm"); H.print_("Menu", im, (-w + .155, 1.045, d + .032), R, x0 - .10 + w - .18, .87)
    im = Image.new("RGBA", (900, 560), (30, 28, 28, 0)); q = ImageDraw.Draw(im); mug(q, 420, 230, 190, (30, 28, 28, 255)); q.text((450, 480), "MELEK SEBENTAR", (30, 28, 28, 255), ft(92), "mm"); H.print_("Iklan", im, (-.62, .24, d + .004), R, 1.02, .635)
    g = word("KOPI", .30, BLACK, (0, 0)); s = np.array([1, 0, 0]); H.solid("White", g, (-w + .55, h - .02, d - .16), s, UP, .07, "Wood", back=True, tex=.42)
    o = (w - .02, .13, .28); H.bar("Dark", o, B, -.01, .83, 0, 1.96, .0, .006); H.bar(S, o, B, 0, .82, .01, 1.95, .006, .030); H.bar(S, o, B, .06, .76, .07, 1.89, .030, .034); H.bar("Chrome", o, B, .08, .12, .90, 1.06, .034, .044); H.bar("Chrome", o, B, .08, .20, .99, 1.01, .055, .07)
    for y in (.25, 1.0, 1.7):
        H.bar("Chrome", o, B, .80, .84, y, y + .10, .006, .042)
    H.block(-w, w, -d, d + .05, h); H.finish(f"{out}/kios-kopi.glb", "kios-kopi", (2 * w + .1, h + .3, 2 * d + .8), (.4, 0, d + 1.3), kind="furniture", reach=.9, use=dict(on="Nyalakan lampu", off="Matikan lampu"))


def es(out):
    H = Booth(); M, box = H.M, H.box; M("Yellow", image=image((226, 158, 34), noise(256, (30, .025), (1, .012))), rough=.55, coat=.1); M("Frame", (.80, .81, .82), .4, .1, coat=.2); M("Wood", image=wood((190, 134, 68)), rough=.6)
    w, d, y0, cy, h = .74, .56, .18, 1.02, 2.06
    for x in (-w + .06, w - .06):
        for z in (-d + .06, d - .06):
            H.caster(x, z, y0, .072, x + z * 3)
    t = .05; y1 = y0 + h - .20
    for x in (-w, w - t):
        for z in (-d, d - t):
            box("Frame", x, x + t, y0, y1, z, z + t, skip="d")
    for y in (y0, cy - .05, y1 - t):
        for q in ((-w, w, d - t, d), (-w, w, -d, -d + t), (-w, -w + t, -d + t, d - t), (w - t, w, -d + t, d - t)):
            box("Frame", q[0], q[1], y, y + t, q[2], q[3])
    a = d - t; box("Wood", -w + t, w - t, y0 + t, y0 + t + .015, -a, a, .42, skip="d"); sd = 2 * d - 2 * t; ww = 2 * w - 2 * t
    for lo, hi in ((y0 + t, cy - .05), (cy, y1 - t)):                       # sides and back; the left end opens at the top
        H.clad("Yellow", (w - .012, lo, d - t), B, sd, hi - lo, None if lo < .5 else (.36, .02, sd, hi - lo), pitch=.13, inner="Yellow"); H.clad("Yellow", (-w + .012, lo, -d + t), F, sd, hi - lo, None if lo < .5 else (0, .02, .46, hi - lo), pitch=.13, inner="Yellow"); H.clad("Yellow", (w - t, lo, -d + .012), L, ww, hi - lo, None if lo < .5 else (.30, .05, ww - .30, .72), pitch=.13, inner="Yellow")
    # printed panels
    def cup(q, x, y, s, c, ice=(255, 255, 255), k=0):
        q.polygon([(x - .36 * s, y - .5 * s), (x + .36 * s, y - .5 * s), (x + .26 * s, y + .5 * s), (x - .26 * s, y + .5 * s)], fill=c); q.polygon([(x - .30 * s, y - .42 * s), (x - .20 * s, y - .42 * s), (x - .16 * s, y + .4 * s), (x - .22 * s, y + .4 * s)], fill=tuple(min(255, v + 46) for v in c)); r = np.random.default_rng(k)
        for _ in range(9):
            u, v = r.uniform(-.24, .24), r.uniform(-.3, .42); e = .055 * s; q.ellipse((x + u * s - e, y + v * s - e, x + u * s + e, y + v * s + e), fill=ice)
        q.rounded_rectangle((x - .41 * s, y - .60 * s, x + .41 * s, y - .48 * s), int(.05 * s), fill=(248, 248, 246)); q.line((x + .06 * s, y - .55 * s, x + .20 * s, y - 1.0 * s), fill=(220, 40, 60), width=max(4, int(.07 * s))); q.rounded_rectangle((x - .27 * s, y - .10 * s, x + .27 * s, y + .16 * s), int(.04 * s), fill=(255, 226, 60)); q.text((x, y + .03 * s), "ADEM", (200, 40, 60), ft(max(8, int(.17 * s))), "mm")
    def rays(im):
        q = ImageDraw.Draw(im); W_, H_ = im.size
        for i in range(24):
            if i % 2:
                a0, a1 = 2 * np.pi * i / 24, 2 * np.pi * (i + 1) / 24; q.polygon([(W_ / 2, H_ * .4), (W_ / 2 + 2000 * np.cos(a0), H_ * .4 + 2000 * np.sin(a0)), (W_ / 2 + 2000 * np.cos(a1), H_ * .4 + 2000 * np.sin(a1))], fill=(252, 232, 90))
        return q
    def title(q, x, y, s, a_="ES", b_="ADEM ATI"):
        q.text((x, y), a_, (255, 255, 255), ft(int(s * .8), ROUND), "mm", stroke_width=int(s * .14), stroke_fill=(210, 36, 70)); q.text((x, y + s * .95), b_, (255, 255, 255), ft(s, ROUND), "mm", stroke_width=int(s * .16), stroke_fill=(24, 96, 170))
    tones = ((150, 46, 30), (244, 150, 40), (240, 150, 150), (92, 58, 36)); names = ("Boba gula", "Mangga", "Stroberi", "Cincau")
    im = Image.new("RGB", (1200, 640), (248, 214, 40)); q = rays(im); q.polygon([(0, 640), (0, 540), (200, 580), (420, 530), (700, 585), (980, 530), (1200, 575), (1200, 640)], fill=(96, 176, 70)); title(q, 600, 105, 118)
    for i, c in enumerate(tones):
        cup(q, 190 + i * 273, 440, 215, c, (60, 26, 18) if i in (0, 3) else (255, 240, 220), i)
    H.print_("Iklan", im, (-w + t, y0 + t, d + .001), R, ww, cy - .05 - y0 - t); pw = .40; ph = y1 - t - cy
    im = Image.new("RGB", (420, 900), (250, 214, 44)); q = rays(im); title(q, 210, 62, 60)
    for i, (c, n_) in enumerate(zip(tones, names)):
        cup(q, 105 if i % 2 == 0 else 315, 300 + i * 168, 122, c, (60, 26, 18) if i in (0, 3) else (255, 240, 220), i); x = 285 if i % 2 == 0 else 135; q.rounded_rectangle((x - 105, 270 + i * 168, x + 105, 330 + i * 168), 12, fill=(214, 40, 62)); q.text((x, 291 + i * 168), n_, (255, 255, 255), ft(29, BOLD), "mm"); q.text((x, 316 + i * 168), "8 ribu", (255, 226, 80), ft(23, BOLD), "mm")
    H.print_("Menu", im, (-w + t, cy, d - .01), R, pw, ph); H.sheet("Yellow", rect(0, 0, pw, ph), (-w + t + pw, cy, d - .02), L, UP); box("Frame", -w + t + pw, -w + t + pw + .025, cy, y1 - t, d - .035, d)
    bh = .20; im = Image.new("RGB", (900, 210), (250, 214, 44)); q = rays(im); q.text((450, 72), "Segar dulu,", (24, 96, 170), ft(58, ROUND), "mm"); q.text((450, 146), "mikir belakangan", (210, 36, 70), ft(66, ROUND), "mm"); H.print_("Poster", im, (-w + t + pw + .025, cy, d - .015), R, ww - pw - .025, bh); H.sheet("Yellow", rect(0, 0, ww - pw - .025, bh), (w - t, cy, d - .02), L, UP)
    # shelf, flaps, bulbs
    H.plank(-w - .02, w + .18, cy - .035, cy, d - .02, d + .26, "x", "Wood", .004)
    for x in (-w + .03, w - .03):
        H.rod("Frame", (x, cy - .30, d + .005), (x, cy - .04, d + .20), .010, 7)
    at, _, _ = H.flap("Wood", (-w + .02, y1 - .06, d + .01), R, 2 * w + .02, .60, .10, "Frame", struts=.48); H.flap("Wood", (-w - .01, y1 - .10, -d + .03), F, .60, .36, .04, "Frame", struts=.42); H.flap("Wood", (w + .01, y1 - .10, d - .42), B, .60, .36, .04, "Frame", struts=.42)
    for x in (.38, .76, 1.14):
        p = np.array(at(x, .30, .0)); H.rod("Dark", p, p - [0, .06, 0], .004, 5); H.lathe("White", p - [0, .105, 0], [(0, .019), (.045, .017), (.05, 0)], 12); H.lathe("Lamp", p - [0, .185, 0], [(0, 0), (.006, .018), (.025, .034), (.045, .036), (.065, .026), (.082, .017)], 16)
    # gable roof of trapezoid sheet
    ry, rh = y1, .26; hx, hz = w + .14, d + .20; n_ = [(0, 0), (.42, 0), (.50, .022), (.82, .022), (.90, 0), (1, 0)]; l = float(np.hypot(hz, rh)); e = np.array([0, rh / l, hz / l])
    for s_, a_ in ((1, R), (-1, L)):
        o = np.array([-s_ * hx, ry - .02, s_ * hz]); b_ = np.array([0, rh / l, -s_ * hz / l]); H.ribbed("Yellow", o, a_, b_, 2 * hx, l, n_, .22, step=.5); H.ribbed("Yellow", o + np.array(a_) * 2 * hx - [0, .012, 0], -np.array(a_), b_, 2 * hx, l, [(0, 0), (.10, 0), (.18, -.022), (.50, -.022), (.58, 0), (1, 0)], .22, step=.5)
    H.rod("Yellow", (-hx, ry + rh - .012, 0), (hx, ry + rh - .012, 0), .03, 8); tri = Polygon([(-d, 0), (d, 0), (0, rh * d / hz + .02)])
    for x, a_ in ((w - .02, B), (-w + .02, F)):
        H.sheet("Yellow", tri, (x, ry - .015, 0), a_, UP, 1, .4)
        for q in ((-1, 1), (1, 1)):
            H.rod("Frame", (x + (.02 if x > 0 else -.02), ry, q[0] * d), (x + (.02 if x > 0 else -.02), ry + rh * d / hz + .01, 0), .016, 6)
    # what is on the counter inside
    M("Tub", (.80, .20, .24), .4); M("TubB", (.10, .32, .60), .4)
    box("Wood", -w + t, w - t, cy - .05, cy - .03, -d + .10, d - .06, .42)
    for i, m in enumerate(("Tub", "TubB", "White")):
        H.lathe(m, (-.02 + i * .24, cy - .03, .20), [(0, 0), (0, .085), (.18, .10), (.185, .10), (.19, .06), (.21, .02), (.215, 0)], 20)
    H.block(-w - .05, w + .15, -d, d + .1, h); H.finish(f"{out}/gerobak-es.glb", "gerobak-es", (2 * w + .8, ry + rh, 2 * d + .9), (.75, 0, d + 1.1), kind="furniture", reach=.7, plain=("Glass",), use=dict(on="Nyalakan lampu", off="Matikan lampu"))


ALL = {"booth-risol": risol, "stand-teh": teh, "kios-kopi": kopi, "gerobak-es": es}
if __name__ == "__main__":
    for k in sys.argv[2:] or ALL:
        ALL[k](sys.argv[1])
