"""Three-storey shophouse on a street corner, with a billboard on the cut-off corner and a pharmacy that can be walked into. .05 m to a pixel of the elevations."""
import sys
from PIL import ImageFilter
from bagian import *

H = Shop(); M, box = H.M, H.box; S = .05; Y = lambda v: (474 - v) * S; C, W, D = 73 * S, 319 * S, 7.8; XC = -(C + W) / 2; X1, XI, ZE = XC + C + W, XC + D, -(C + W)      # the cut corner, a wing, its depth; right end, inner side, far end
old = stained((226, 224, 218), 5, 768, amount=.4); M("Wall", image=old, rough=.9); M("Taupe", image=stained((148, 138, 128), 6, 512, amount=.3), rough=.85); M("Ledge", (.74, .73, .70), .8); M("Trim", (.74, .73, .70), .8); M("Slat", image=wood((92, 62, 46)), rough=.65); M("Frame", (.10, .115, .13), .4, .5); M("Glass", (.055, .085, .115), .05, .2, coat=1); M("Clear", (.42, .52, .56), .05, .1, alpha=.28); M("Dark", (.028, .03, .034), .6)
M("Roof", image=stained((156, 157, 155), 21, amount=.9), rough=.95); M("Pave", image=tiles((150, 147, 142), 512, 3, 3, line=.68, joint=.008, vary=.03), rough=.85); M("Foot", image=stained((140, 139, 135), 7, amount=.7), rough=.95); M("Metal", (.62, .63, .64), .3, .85); M("Unit", (.72, .72, .70), .5); M("Pipe", (.50, .51, .52), .5); M("Grey", (.38, .40, .42), .6)
M("Blue", (.03, .12, .32), .4, coat=.3); M("Green", (.035, .30, .14), .4, coat=.3); M("White", (.86, .86, .85), .4); M("Gold", (.80, .52, .10), .4); M("Inner", image=plaster((222, 222, 214), 5), rough=.85); M("Floor", image=tiles((206, 206, 200), 512, 3, 3, line=.7, joint=.005), rough=.3); M("Wood", image=wood((150, 96, 54)), rough=.6); M("Cloth", (.76, .66, .47), .9, double=True)
H.lamp("Lamp", (.93, .95, .93), (1, .96, .88), 1.8); H.lamp("Letter", (.88, .88, .87), (1, 1, .98), .9, .4); H.lamp("LitGlass", (.055, .085, .115), (1, .84, .60), .45, .06); r = np.random.default_rng(4); c45 = np.sqrt(.5); FL = .15


def shelves(rgb, back, seed, w=768, h=640, rows=5):
    """What stands on the shelves of a shop, seen through its window."""
    g = np.random.default_rng(seed); im = Image.new("RGB", (w, h), back); p = ImageDraw.Draw(im); t = h // rows
    for j in range(rows):
        y = (j + 1) * t - 8; p.rectangle((0, y, w, y + 8), fill=rgb); p.rectangle((0, y + 8, w, y + 16), fill=tuple(int(v * .45) for v in back)); x = 6
        while x < w - 12:
            b, k = int(g.integers(16, 44)), int(g.integers(int(t * .4), int(t * .78))); c = tuple(int(v) for v in np.clip(np.array([(196, 60, 52), (232, 226, 214), (66, 126, 176), (226, 176, 64), (84, 150, 96), (232, 142, 84), (150, 110, 170)][g.integers(7)]) * g.uniform(.75, 1.05), 0, 255))
            for i in range(int(g.integers(1, 4))):
                if x + b < w - 6:
                    p.rectangle((x, y - k, x + b - 2, y - 1), fill=c); p.rectangle((x + 3, y - k * .7, x + b - 5, y - k * .45), fill=tuple(int(v * .5 + 120) for v in c)); x += b
            x += int(g.integers(2, 14))
    return im


def umbrella(x, z):
    """A round table with chairs under a parasol."""
    y = FL; H.rod("Wood", (x, y, z), (x, y + 2.45, z), .022, 8); H.lathe("Grey", (x, y, z), [(0, 0), (0, .24), (.05, .24), (.07, .05), (.07, 0)], 18); k = 8; ring = lambda r_, h_: [np.array([x + r_ * np.cos(2 * np.pi * i / k + .2), y + h_, z + r_ * np.sin(2 * np.pi * i / k + .2)]) for i in range(k + 1)]; a, b, c = ring(.02, 2.42), ring(1.18, 2.02), ring(1.18, 1.90)
    for i in range(k):
        H.quad("Cloth", b[i + 1], b[i], a[i], a[i + 1], both=False); H.quad("Cloth", c[i + 1], c[i], b[i], b[i + 1]); H.rod("Wood", b[i] - UP * np.array(.02), a[i] - UP * np.array(.03), .010, 4)
    H.lathe("Wood", (x, y, z), [(.70, 0), (.70, .40), (.735, .40), (.735, 0)], 24); H.block(x - .36, x + .36, z - .36, z + .36, y + .75)
    for t in np.array([.5, 2.6, 4.7]) + r.uniform(-.3, .3):
        q = np.array([x + .74 * np.cos(t), y, z + .74 * np.sin(t)]); o = np.array([np.cos(t), 0, np.sin(t)]); s = np.array([-np.sin(t), 0, np.cos(t)]); p = lambda u, v, h_: q + s * u + o * v + UP * np.array(h_)
        for u in (-.19, .19):
            H.rod("Wood", p(u, -.19, 0), p(u, -.19, .44), .016, 5); H.rod("Wood", p(u, .19, 0), p(u, .23, .86), .016, 5)
        for v0, v1, h0, h1, m in ((-.21, .21, .43, .46, "Grey"), (.20, .23, .56, .84, "Grey")):
            H.solid(m, rect(-.20, 0, .20, v1 - v0) if v0 < 0 else rect(-.20, 0, .20, h1 - h0), p(0, v0, h0) if v0 < 0 else p(0, v0, h0), s if v0 >= 0 else s, o if v0 < 0 else UP, -.03 if v0 < 0 else .02, back=True)


up2, up3, aw0, aw1, top, cap = (Y(387), Y(341)), (Y(323), Y(276)), Y(412), Y(397), Y(245), Y(230); wins = [(22, 76), (87, 136), (182, 231), (242, 292)]; bays = [(14, 79), (86, 154), (163, 230), (241, 310)]; GH = aw0 - .28 - FL


def wing(o, a, flip):
    """One street side. Pixels are counted from the cut corner; flip: the corner is at the far end of the direction a."""
    o, a = np.array(o, float), np.array(a, float); q = lambda u0, u1: tuple(sorted((W - u0 * S, W - u1 * S))) if flip else (u0 * S, u1 * S); b = lambda m, *v: H.bar(m, o, a, *v); holes = []
    for k, (u0, u1) in enumerate(wins):
        x0, x1 = q(u0, u1)
        for y0, y1 in (up2, up3):
            for p0, p1, panes in ([(x0, x1, 3)] if k % 2 == 0 else [(x0, x0 + .62, 1), (x0 + .84, x1, 2)] if not flip else [(x0, x1 - .84, 2), (x1 - .62, x1, 1)]):
                holes.append((p0, y0, p1, y1)); H.window(o, a, p0, y0, p1, y1, panes, .27, "Frame", .12, .05); b("Frame", p0, p1, y0 + (y1 - y0) * .30, y0 + (y1 - y0) * .30 + .035, -.12, -.07)
                if r.random() < .35:
                    H.sheet("LitGlass", rect(p0, y0, p1, y1), o - np.cross(a, UP) * .108, a, UP)
            b("Ledge", x0 - .10, x1 + .10, y0 - .14, y0, 0, .22); b("Ledge", x0 - .10, x1 + .10, y1, y1 + .12, 0, .30)
    H.wall("Wall", o + UP * np.array(aw0), a, W, top - aw0, [(x0, y0 - aw0, x1, y1 - aw0) for x0, y0, x1, y1 in holes], .12, 6., "Ledge"); b("Ledge", 0, W, top, top + .08, -.24, .05)
    for u0, u1 in ((80, 142), (234, 298)):                          # portal frames that stand above the roof
        x0, x1 = q(u0, u1); t = .36; z0, z1, y0 = 0, .34, aw1
        b("Taupe", x0, x0 + t, y0, cap, z0 - .30, z1); b("Taupe", x1 - t, x1, y0, cap, z0 - .30, z1); b("Taupe", x0 + t, x1 - t, cap - .34, cap, z0 - .30, z1)
        for e in (x0, x1 - t):
            H.sheet("Taupe", rect(0, 0, t, cap - top), o + a * (e + t) + UP * np.array(top) - np.cross(a, UP) * .30, -a, UP)
        H.sheet("Taupe", rect(0, 0, x1 - x0 - 2 * t, .34), o + a * (x1 - t) + UP * np.array(cap - .34) - np.cross(a, UP) * .30, -a, UP); H.sheet("Taupe", rect(0, 0, x1 - x0 - 2 * t, .64), o + a * (x0 + t) + UP * np.array(cap - .34) - np.cross(a, UP) * .30, a, np.cross(a, UP))
    for u0, u1 in ((143, 178), (298, 319)):                         # slats
        x0, x1 = q(u0, u1); m = max(4, round((x1 - x0) / .28)); b("Slat", x0 + .04, x1 - .04, aw1, top + .18, .0, .06)
        for i in range(m):
            x = x0 + .10 + (x1 - x0 - .20) * i / (m - 1); b("Slat", x - .055, x + .055, aw1, top + .22, .06, .28)
    x0, x1 = q(0, 20); b("Taupe", x0, x1, aw1, top + .55, -.3, .16)
    doors = [q(*u) for u in bays]
    H.wall("Wall", o + UP * np.array(FL), a, W, aw0 - FL, [(x0, 0, x1, GH) for x0, x1 in doors], .22, 6., "Ledge")
    for x0, x1 in doors:                                            # a lamp on every pier
        x = x0 - .16; b("Dark", x - .05, x + .05, FL + 2.0, FL + 2.32, 0, .10); b("Lamp", x - .035, x + .035, FL + 2.04, FL + 2.28, .10, .105)
    return doors


def front(o, a, x0, x1, back, leaves=True, metal="Frame", kick=0, open_=None):
    """A glass shop front with a double door in the middle; back: what is seen behind it."""
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, UP); b = lambda m, *v, **k: H.bar(m, o + UP * np.array(FL), a, *v, **k); w = x1 - x0; z = (-.17, -.10); h = GH; m = (x0 + x1) / 2; d0, d1 = (m - .92, m + .92) if leaves else (m, m); tr = 2.35
    for q in ((x0, x0 + .06, 0, h), (x1 - .06, x1, 0, h), (x0, x1, h - .07, h), (x0, x1, tr, tr + .06), *(((x0, x1, 0, .07),) if not leaves else ((x0, d0, 0, .07), (d1, x1, 0, .07), (d0 - .06, d0, 0, tr), (d1, d1 + .06, 0, tr)))):
        b(metal, *q, *z)
    if not leaves:
        for t in (1 / 3, 2 / 3):
            b(metal, x0 + w * t - .025, x0 + w * t + .025, 0, h, *z)
    else:
        for t in (d0 - .03, d1 + .03):
            b(metal, t - .03, t + .03, tr, h, *z)
    zg = -.135; gl = rect(x0, 0, x1, h)
    if leaves:
        gl = gl.difference(rect(d0, 0, d1, tr))
    H.sheet("Clear", gl, o + UP * np.array(FL) + n * zg, a, UP)
    if leaves:
        for s, (p, q) in enumerate(((d0, m), (m, d1))):
            node = f"{open_}{'LR'[s]}" if open_ else "Building"; e = 1 if s else 0
            if open_:
                H.pivot(node, o + a * (q if s else p) + n * zg + UP * np.array(FL), openAngle=(-1.45 if s else 1.45))
            for v in ((p + .005, p + .065, .01, tr - .01), (q - .065, q - .005, .01, tr - .01), (p, q, .01, .12), (p, q, tr - .09, tr - .01)):
                b(metal, *v, -.155, -.115, node=node)
            H.sheet("Clear", rect(p + .06, .12, q - .06, tr - .09), o + UP * np.array(FL) + n * zg, a, UP, node=node); k = p + .12 if s else q - .12
            for zz in (-.075, -.195):
                b("Metal", k - .014, k + .014, .80, 1.45, zz - .014, zz + .014, node=node)
    if back:
        e = o + UP * np.array(FL) - n * .85; H.print_(back, IM.get(back), e + a * (x0 - .3), a, w + .6, h + .1, glow=.55)
        for p, d in ((x0 - .22, n), (x1 + .22, -n)):                      # sides, floor and ceiling of the shop window
            st = o + UP * np.array(FL) + a * p + (-n * .85 if d is n else -n * .2); H.sheet("Inner", rect(0, 0, .65, h), st, d, UP, 3.)
        H.sheet("Floor", rect(0, 0, w + .5, .7), o + UP * np.array(FL + .004) + a * (x0 - .25) - n * .2, a, -n, 1.6); H.sheet("Inner", rect(0, 0, w + .5, .7), o + UP * np.array(FL + h) + a * (x0 - .25) - n * .85, a, n, 3.)


def scene(kind):
    """The dim inside of a cafe or a bank behind the glass."""
    w, h = 768, 640; base = dict(cafe=(84, 66, 52), bank=(168, 178, 190), room=(120, 118, 112))[kind]; im = Image.new("RGB", (w, h), base); p = ImageDraw.Draw(im); p.rectangle((0, 520, w, h), fill=tuple(int(v * .6) for v in base))
    if kind == "cafe":
        p.rectangle((60, 90, 420, 250), fill=(38, 32, 28))
        for i in range(5):
            p.line((90, 122 + i * 26, 250 + (i * 37) % 90, 122 + i * 26), fill=(206, 196, 178), width=5)
        p.rectangle((40, 380, 520, 560), fill=(122, 82, 50)); p.rectangle((30, 368, 530, 384), fill=(196, 178, 150)); p.rectangle((340, 310, 440, 368), fill=(150, 152, 154))
        for x in (150, 330, 510, 680):
            p.line((x, 0, x, 110), fill=(20, 18, 16), width=3); p.ellipse((x - 22, 100, x + 22, 144), fill=(255, 214, 140))
    elif kind == "bank":
        p.rectangle((0, 150, w, 190), fill=(20, 56, 120)); p.rectangle((60, 360, 700, 540), fill=(222, 224, 226)); p.rectangle((60, 360, 700, 376), fill=(20, 56, 120))
        for x in (130, 330, 530):
            p.rectangle((x, 290, x + 90, 350), fill=(30, 34, 40)); p.rectangle((x - 40, 210, x + 130, 214), fill=(130, 140, 150))
    else:
        p.rectangle((90, 240, 330, 520), fill=(92, 88, 82)); p.rectangle((420, 300, 690, 520), fill=(98, 92, 84))
    return im.filter(ImageFilter.GaussianBlur(2))


IM = dict(Cafe=scene("cafe"), Bank=scene("bank"), Kosong=scene("room"), Rak=shelves((190, 150, 100), (150, 116, 82), 3), Baju=shelves((210, 200, 180), (186, 172, 150), 8, rows=3))
oL, oF, oC = (XC, 0, ZE), (XC + C, 0, 0), (XC, 0, -C); aC = np.array([c45, 0, c45]); nC = np.array([-c45, 0, c45]); CW = C / c45
dl = wing(oL, F, True); df = wing(oF, R, False)
front(oL, F, *dl[0], "Cafe", False); front(oL, F, *dl[2], "Bank"); front(oL, F, *dl[3], "Bank", False); front(oF, R, *df[0], "Cafe", False); front(oF, R, *df[2], "Rak"); front(oF, R, *df[3], "Baju", False)
# cash machine
x0, x1 = dl[1]; H.sheet("White", rect(x0, FL, x1, FL + GH), np.array(oL) + np.array([.16, 0, 0]), F, UP); H.bar("Blue", oL, F, (x0 + x1) / 2 - .62, (x0 + x1) / 2 + .62, FL, FL + 2.45, -.16, .02); m = (x0 + x1) / 2; H.bar("Dark", oL, F, m - .36, m + .36, FL + 1.25, FL + 1.72, .02, .03); H.bar("Metal", oL, F, m - .40, m + .40, FL + .98, FL + 1.06, .02, .20); H.bar("White", oL, F, m - .36, m + .36, FL + .62, FL + .80, .02, .035); H.solid("White", word("ATM", .22, BLACK, (m, FL + 2.02), .5), np.array(oL) + [-.02, 0, 0], F, UP, .015); H.solid("Blue", word("24 JAM", .12, BOLD, (m, FL + 2.68), .5), np.array(oL) + [.16, 0, 0], F, UP, .015)
# corner
ch = Y(233); d = CW * .5; H.wall("Wall", np.array(oC) + UP * np.array(FL), aC, CW, aw0 - FL, [(.45, 0, CW - .45, GH)], .22, 6., "Ledge"); front(oC, aC, .45, CW - .45, "Cafe"); H.sheet("Wall", rect(0, 0, CW, ch - aw0), np.array(oC) + UP * np.array(aw0), aC, UP, 6.); H.bar("Ledge", oC, aC, -.10, CW + .10, ch, ch + .16, -.50, .22)
for e in (0, CW - .52):
    H.bar("Taupe", oC, aC, e, e + .52, aw1, ch, 0, .16)
for o, a, l in ((np.array(oC) - np.array(F) * 1.0, F, 1.0), (oF, R, 1.0)):                      # its parapet turns the corner
    H.bar("Taupe", o, a, 0, l, top, ch, -.30, .16); H.bar("Ledge", o, a, -.05, l + .05, ch, ch + .16, -.34, .22); H.sheet("Wall", rect(0, 0, l, ch - top + .1), np.array(o) + np.array(a) * l + UP * np.array(top - .1) - np.cross(a, UP) * .30, -np.array(a), UP, 6.)
H.sheet("Wall", rect(0, 0, CW, ch - top + .5), np.array(oC) + aC * CW - nC * .5 + UP * np.array(top - .5), -aC, UP, 6.)
bw, y0, y1 = 4.35, Y(384), Y(265); e = (CW - bw) / 2; H.bar("Dark", oC, aC, e - .14, CW - e + .14, y0 - .14, y1 + .14, .10, .32)
im = Image.new("RGB", (1100, 1500), (238, 238, 234)); p = ImageDraw.Draw(im); p.rectangle((0, 1190, 1100, 1500), fill=(244, 206, 40)); t = ImageFont.truetype(BLACK, 168); b_ = t.getbbox("DISEWAKAN"); p.text((550 - (b_[0] + b_[2]) / 2, 120), "DISEWAKAN", (22, 22, 24), t); t = ImageFont.truetype(BOLD, 64); b_ = t.getbbox("Pasang iklanmu di sini"); p.text((550 - (b_[0] + b_[2]) / 2, 1300), "Pasang iklanmu di sini", (22, 22, 24), t)
H.print_("Iklan", im, np.array(oC) + aC * e + nC * .325 + UP * np.array(y0), aC, bw, y1 - y0, glow=.7)
for x in (CW / 2 - 1.4, CW / 2, CW / 2 + 1.4):
    q = np.array(oC) + aC * x + nC * .32 + UP * np.array(y1 + .14); H.rod("Dark", q, q + nC * .55 + UP * np.array(.22), .02, 6); H.solid("Dark", rect(-.16, -.06, .16, .06), q + nC * .55 + UP * np.array(.20), aC, nC, .06, back=True)

# --- awning with the names of the shops, pavement -----------------------------------------------------------------------------------------------------
foot = Polygon([(XC, C), (XC + C, 0), (X1, 0), (X1, D), (XI, D), (XI, -ZE), (XC, -ZE)]); street = lambda e: Polygon([(XC - e, C - e * .4142), (XC + C - e * .4142, -e), (X1, -e), (X1, 0), (XC + C, 0), (XC, C), (XC, -ZE), (XC - e, -ZE)])          # (x, -z)
A = 1.25; aw = street(A); H.solid("Ledge", aw, (0, aw0, 0), R, B, aw1 - aw0 - .05, "Wall", 6., back=True)
H.solid("Ledge", street(A + .10), (0, aw1 - .05, 0), R, B, .07, back=True)
for u0, u1, m, o, a, s in ((82, 237, "Blue", oL, F, "BANK CELENGAN"), (80, 237, "Green", oF, R, "APOTEK WARAS")):
    x0, x1 = (W - u1 * S, W - u0 * S) if a is F else (u0 * S, u1 * S); H.bar(m, o, a, x0, x1, aw0 - .04, aw1 + .12, A, A + .16); g = word(s, .40, BLACK, ((x0 + x1) / 2 + .35, aw0 + .24), .5); q = np.array(o, float) + np.cross(a, UP) * (A + .16); H.solid("Letter", g, q, a, UP, .04); x = g.bounds[0] - .50; yy = aw0 + .44
    if m == "Blue":                                                 # a piggy bank's slot over a coin; a cross
        H.solid("Gold", Point(x, yy).buffer(.27).difference(rect(x - .16, yy - .035, x + .16, yy + .035)), q, a, UP, .05)
    else:
        H.solid("Letter", rect(x - .24, yy - .085, x + .24, yy + .085).union(rect(x - .085, yy - .24, x + .085, yy + .24)), q, a, UP, .05)
for x in np.arange(XC + C + 1.2, X1, 2.8):
    H.box("Lamp", x - .12, x + .12, aw0 - .012, aw0 - .002, -.0 + .55, .79)
for z in np.arange(-C - 1.2, ZE, -2.8):
    H.box("Lamp", XC - .79, XC - .55, aw0 - .012, aw0 - .002, z - .12, z + .12)
E = 3.0; pv = street(E); H.solid("Pave", pv, (0, 0, 0), R, B, FL, "Foot", 1.6); H.floor(XC - E, X1, -C, E, FL); H.floor(XC - E, XC, ZE, -C, FL); H.sheet("Dark", foot.buffer(-.02), (0, .01, 0), R, B, 3., 3.)
for q in ((XC + C + .7, 1.6), (XC + C + 3.3, 1.7), (XC + .55, .35), (XC - 1.6, -C - 1.2)):
    umbrella(*q)

# --- ends and the back --------------------------------------------------------------------------------------------------------------------------------------
H.wall("Wall", (X1, 0, 0), B, D, top, [], .1, 6.); H.wall("Wall", (XI, 0, ZE), L, D, top, [], .1, 6.)
lb, li = X1 - XI, -ZE - D; vs = [(Y(312), Y(287)), (Y(376), Y(351))]; bw_ = [(x, y0, x + .75, y1) for x in (1.2, 2.5, 4.6, 5.9) for y0, y1 in vs]; il = [(x, y0, x + .75, y1) for x in (li - 6.65, li - 5.35, li - 3.2, li - 1.95) for y0, y1 in vs]; db = [(1.0, 0, 2.6, 2.3), (5.3, 0, 6.2, 2.2)]; di = [(li - 6.2, 0, li - 5.3, 2.2), (li - 2.6, 0, li - 1.0, 2.3)]
for o, a, l, w_, d_ in (((X1, 0, -D), L, lb, bw_, db), ((XI, 0, -D), B, li, il, di)):
    H.wall("Wall", o, a, l, top, w_ + d_, .12, 6., "Ledge")
    for q in w_:
        H.window(o, a, *q, 1, .0, "Frame", .1, .045); H.bar("Ledge", o, a, q[0] - .08, q[2] + .08, q[3], q[3] + .08, 0, .18)
    for q in d_:
        H.door(o, a, *q, "Grey", "Frame", panels=2); H.sheet("Dark", rect(*q), np.array(o, float) - np.cross(a, UP) * .115, a, UP)
    for x in (.0, l * .5):
        H.bar("Ledge", o, a, x, x + .04, 0, top, 0, .02)
for y in (Y(334), Y(392)):                                          # balconies in the inner corner
    box("Wall", XI, XI + 3.6, y - .2, y + 1.0, -D - 1.5, -D - 1.38, 6.); box("Ledge", XI, XI + 3.6, y - .2, y, -D - 1.5, -D, 6.); box("Wall", XI + 3.48, XI + 3.6, y, y + 1.0, -D - 1.38, -D, 6.); box("Ledge", XI, XI + 3.64, y + 1.0, y + 1.06, -D - 1.54, -D - 1.34)
    H.bar("Grey", (XI + 3.4, 0, -D), L, .3, 1.2, y, y + 2.0, 0, .03); H.bar("Glass", (XI + 3.4, 0, -D), L, 1.5, 3.0, y + .8, y + 2.0, 0, .03)
tt = Y(216)                                                         # stair towers
T1 = (XI + 3.75, XI + 6.6, -D - 2.4, -D); T2 = (XI, XI + 2.4, ZE + .9, ZE + 3.9)
for x0, x1, z0, z1 in (T1, T2):
    box("Wall", x0, x1, 0, tt, z0, z1, 6., 2., skip="td"); box("Wall", x0 if z1 == -D else x0 - 1.0, x1, top - .1, tt, z0, z1 + (1.0 if z1 == -D else 0), 6., 2., skip="td"); box("Ledge", x0 - (.12 if z1 == -D else 1.1), x1 + .12, tt, tt + .15, z0 - .12, z1 + (1.1 if z1 == -D else .12)); H.block(x0, x1, z0, z1, tt)
    o, a = ((x1, 0, z0), L) if z1 == -D else ((x1, 0, z1), B)
    for y in (Y(290), Y(355)):
        H.bar("Frame", o, a, .9, 1.7, y - .04, y + .44, 0, .03); H.bar("Glass", o, a, .95, 1.65, y, y + .40, .03, .035); H.bar("Ledge", o, a, .8, 1.8, y + .46, y + .54, 0, .2)
    H.bar("Frame", o, a, .4, 1.4, 0, 2.15, 0, .03); H.bar("Grey", o, a, .46, 1.34, .02, 2.09, .03, .05); H.bar("Ledge", o, a, .2, 1.6, 2.25, 2.33, 0, .5); H.bar("Metal", o, a, 1.22, 1.26, .95, 1.15, .05, .10)
for i in range(3):                                                  # air conditioners and pipes
    x = X1 - 3.1 + i * .95 - 1.0; box("Unit", x, x + .82, 2.75, 3.35, -D - .42, -D - .08); H.turned("Dark", (x + .30, 3.05, -D - .42), B, [(0, .22), (.004, .22), (.005, 0)], 20); H.bar("Grey", (x + .82, 0, -D), L, .05, .77, 2.68, 2.75, 0, .42)
for x in (X1 - .4, XI + 7.0):
    H.rod("Pipe", (x, 0, -D - .08), (x, top, -D - .08), .05, 8)
H.rod("Pipe", (XI + .08, 0, -D - 2.6), (XI + .08, top, -D - 2.6), .05, 8)
for s in (-.2, .2):
    H.rod("Pipe", (XI + 7.4 + s, 6.5, -D - .12), (XI + 7.4 + s, top + .6, -D - .12), .02, 6)
for y in np.arange(6.7, top + .5, .32):
    H.rod("Pipe", (XI + 7.2, y, -D - .12), (XI + 7.6, y, -D - .12), .015, 5)
rf = top - .75; H.sheet("Roof", foot.buffer(-.24, join_style=2), (0, rf, 0), R, B, 5., 1.5)
ins = np.array(shapely.geometry.polygon.orient(foot.buffer(-.24, join_style=2), 1).exterior.coords); out = np.array(shapely.geometry.polygon.orient(foot, 1).exterior.coords)
for p0, p1 in zip(ins[:-1], ins[1:]):                               # inner side of the parapet
    v = p1 - p0; l = float(np.hypot(*v)); v = v / l; H.sheet("Wall", rect(0, 0, l, top - rf), (p1[0], rf, -p1[1]), (-v[0], 0, v[1]), UP, 6.)
H.solid("Ledge", foot.buffer(.05, join_style=2).difference(foot.buffer(-.28, join_style=2)), (0, top, 0), R, B, .09, back=True)
for x, z in ((3, -3), (4.2, -3), (XC + 3, -12)):
    box("Unit", x, x + .85, rf, rf + .8, z, z + .5); H.turned("Dark", (x + .42, rf + .8, z + .25), UP, [(0, .2), (.004, .2), (.005, 0)], 16)

# --- the pharmacy -----------------------------------------------------------------------------------------------------------------------------------------------
x0, x1 = (XC + C + v for v in df[1]); front(oF, R, *df[1], None, open_="Pintu", metal="Green"); ra, rb, rz = x0 - .25, x1 + .25, -5.6; y = FL + .004; hc = GH + .30
H.sheet("Floor", rect(0, 0, rb - ra, -rz), (ra, y, 0), R, B, 1.6)
for o, a, l in (((ra, y, rz), R, rb - ra), ((ra, y, -.22), B, -rz - .22), ((rb, y, rz), F, -rz - .22)):
    H.sheet("Inner", rect(0, 0, l, hc), o, a, UP, 3.)
H.sheet("Inner", rect(0, 0, rb - ra, -rz), (ra, y + hc, rz), R, F, 3.); H.sheet("Inner", rect(0, 0, rb - ra, hc).difference(rect(.25, 0, rb - ra - .25, GH)), (rb, y, -.22), L, UP, 3.)
for z in (-1.6, -3.8):
    box("Unit", (ra + rb) / 2 - .62, (ra + rb) / 2 + .62, y + hc - .06, y + hc, z - .07, z + .07); box("Lamp", (ra + rb) / 2 - .6, (ra + rb) / 2 + .6, y + hc - .07, y + hc - .06, z - .055, z + .055)
IM["Obat"] = shelves((214, 218, 216), (188, 198, 192), 12, 1024, 640)
for o, a, l in (((ra + .34, y, rz + 1.9), B, 0), ((ra + .4, y, rz + .30), R, rb - ra - .8), ((ra + .30, y, -.9), B, 2.6), ((rb - .30, y, -3.5), F, 2.6)):
    if l:
        n = np.cross(a, UP); a_ = np.array(a, float); H.print_("Obat", IM["Obat"], np.array(o) + UP * np.array(.30), a, l, 1.95, glow=.12); H.bar("White", o, a, 0, l, 0, .30, -.30, .0); H.bar("White", o, a, 0, l, 2.25, 2.33, -.30, .05); H.bar("Green", o, a, 0, l, 2.33, 2.55, -.30, .03)
        for e in (0, l):
            H.bar("White", o, a, e - .03, e + .03, 0, 2.33, -.30, .05)
H.block(ra, ra + .36, -3.55, -.85, 2.8); H.block(rb - .36, rb, -3.55, -.85, 2.8)
cz = -4.25; box("White", ra + .1, rb - .95, y, y + .92, cz - .25, cz + .25); box("Green", ra + .08, rb - .93, y + .92, y + .97, cz - .28, cz + .28); box("Green", ra + .1, rb - .95, y + .42, y + .54, cz + .25, cz + .256); H.block(ra, rb - .92, cz - .28, cz + .28, y + .97)
box("Dark", ra + .9, ra + 1.25, y + 1.06, y + 1.32, cz - .02, cz + .02); box("Dark", ra + 1.02, ra + 1.12, y + .97, y + 1.08, cz - .03, cz + .03); g = word("OBAT GENERIK", .13, BOLD, ((rb - ra) / 2, 2.39), .5); H.solid("White", g, (ra, y, rz + .33), R, UP, .012)
# --- walking -----------------------------------------------------------------------------------------------------------------------------------------------------------
m = (x0 + x1) / 2
for q in ((XC + C, ra, -D, 0), (rb, X1, -D, 0), (ra, rb, -D, rz), (ra, m - .95, -.22, -.05), (m + .95, rb, -.22, -.05), (XC, XI, ZE, -C), (XC + .9, XC + C, -C, -.9), (XC + 2.7, XC + C, -.95, -.0), (XC + 1.8, XC + 2.7, -1.85, -.95)):
    H.block(*q, top)
H.floor(ra, rb, rz, .01, FL); H.info["shut"] = [[round(m - .95, 3), round(m + .95, 3), -.22, -.05, round(FL + 2.4, 3)]]
H.finish(sys.argv[1], "ruko-hook", (X1 - XC + 2 * A, tt + .2, -ZE + A), (XC + 1.5, 0, E + 3.4), use=dict(on="Buka apotek", off="Tutup apotek"), open=True, plain=("Iklan", "Cafe", "Bank", "Rak", "Baju", "Kosong", "Obat", "Cloth", "Clear", "Gate"))
