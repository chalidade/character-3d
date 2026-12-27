"""Electricity pole with two pairs of crossarms, a street lamp, a transformer, junction boxes and far too many cables. .0105 m to a pixel of the drawing.
All wires end level at x = -10 and x = 10 on the same points, so poles that stand 20 m apart in a row join up (info.spacing).
tiang-listrik.py out.glb"""
from umum import *

H = Public(); M, box = H.M, H.box; A = np.array; Y = lambda v: (985 - v) * .0105; X = lambda u: (u - 305) * .0105; g = np.random.default_rng(7); HALF = 10.
n = 1024; k = noise(n, (90, .05), (22, .05), (5, .03), (1, .035), seed=3); s = noise(n, (30, 1), seed=8); k -= .10 * np.clip(s - .9, 0, 1); c = image((166, 162, 152), k); d = ImageDraw.Draw(c, "RGBA")
for _ in range(26):                                                      # fine cracks and rain marks
    x, y = g.uniform(0, n, 2); p = [(x, y)]
    for _ in range(int(g.integers(4, 12))):
        x += g.normal(0, 7); y += g.uniform(6, 20); p.append((x, y))
    d.line(p, fill=(84, 80, 72, 120), width=1)
M("Concrete", image=c, rough=.92); M("Base", image=image((150, 146, 136), noise(512, (40, .09), (6, .05), (1, .05), seed=5)), rough=.95); M("Steel", image=image((142, 146, 148), noise(256, (24, .08), (3, .04), (1, .03), seed=2)), rough=.5, metal=.55); M("Box", image=image((150, 154, 154), noise(256, (40, .06), (6, .05), (1, .02), seed=4)), rough=.55, metal=.2); M("Dark", (.05, .052, .055), .5, .3); M("Cable", (.018, .019, .021), .55); M("Ceramic", (.80, .80, .77), .18, coat=.6); M("Soil", image=image((128, 116, 98), noise(512, (30, .10), (4, .08), (1, .10))), rough=1); H.lamp("Lamp", (.86, .86, .80), (1, .84, .55), 3.)
rad = lambda y: .205 - .045 * y / 7.93
H.turned("Concrete", (0, 0, 0), UP, [(y, rad(y)) for y in np.linspace(.08, 7.86, 14)] + [(7.92, rad(7.9) - .02), (7.93, rad(7.9) - .05), (7.93, 0)], 32); H.turned("Base", (0, 0, 0), UP, [(0, .50), (.14, .485), (.175, .46), (.18, .43), (.18, .15)], 40)
a = np.linspace(0, 2 * np.pi, 41); H.sheet("Soil", Polygon([((.78 + .07 * np.sin(3 * t + 1) + .04 * np.sin(8 * t)) * np.cos(t), (.72 + .06 * np.sin(4 * t)) * np.sin(t)) for t in a[:-1]]), (0, .006, 0), R, B, 1.1, .5)
H.block(-.2, .2, -.2, .2, 7.9)

def wrap(name, im, y, h, mid, w, off=.003, rough=.8):
    """A picture pasted round the pole: middle at the angle mid (0 is the front), w metres wide."""
    u = mid + np.linspace(-.5, .5, max(6, int(w * 40))) * w / rad(y); q = A([np.stack([(rad(v) + off) * np.sin(u), 0 * u + v, (rad(v) + off) * np.cos(u)], 1) for v in (y - h / 2, y + h / 2)]); r = skin(q, False); M(name, image=im, rough=rough) if im else None; H.put(name, turn_in(r[0], r[1], r[2], r[3] * .996 + .002))
FN = lambda f_, z: ImageFont.truetype(f_, z)
im = Image.new("RGBA", (1536, 128), (232, 176, 24, 255)); d = ImageDraw.Draw(im); [d.polygon([(x, 128), (x + 48, 128), (x + 112, 0), (x + 64, 0)], fill=(28, 27, 26)) for x in range(-128, 1536, 96)]; im = im.convert("RGB"); im = Image.fromarray(np.clip(np.asarray(im, float) * (1 + .12 * noise(1536, (14, .6), (2, .4))[:128, :, None]), 0, 255).astype(np.uint8)); wrap("Hazard", im, Y(904), .17, 0, 2 * np.pi * rad(Y(904)) * .9999)
im = Image.new("RGBA", (420, 300), (60, 58, 54, 0)); d = ImageDraw.Draw(im); d.text((210, 90), "SETRUM", (60, 58, 54, 215), FN(BOLD, 88), "mm"); d.text((210, 200), "220V", (60, 58, 54, 215), FN(BOLD, 96), "mm"); wrap("Nomor", im, Y(770), .27, 0, .34)

def notice(title, lines, paper, ink, w=300, h=400, seed=1):
    r = np.random.default_rng(seed); im = image(paper, noise(400, (30, .06), (4, .03), seed=seed)).crop((0, 0, w, h)); d = ImageDraw.Draw(im); y = 26
    for t in title:
        z = 60
        while FN(BLACK, z).getlength(t) > w - 36:
            z -= 2
        d.text((w / 2, y), t, ink, FN(BLACK, z), "mt"); y += z * 1.05
    y += 10
    for t in lines:
        z = 30
        while FN(BOLD, z).getlength(t) > w - 36:
            z -= 1
        d.text((w / 2, y), t, (62, 58, 54), FN(BOLD, z), "mt"); y += 38
    a_ = Image.new("L", (w, h), 255); e = ImageDraw.Draw(a_); e.polygon([(w, h), (w - r.uniform(30, 90), h), (w, h - r.uniform(20, 70))], fill=0); e.polygon([(0, 0), (r.uniform(10, 40), 0), (0, r.uniform(10, 40))], fill=0); im.putalpha(a_); return im
wrap("Iklan", notice(["SEDOT", "WC"], ["Mampet? Panggil!", "24 jam", "0800-000-000"], (226, 190, 120), (150, 40, 30), seed=2), Y(818), .36, .50, .27, .006); wrap("Kertas1", notice(["TERIMA KOS"], ["Kamar mandi dalam", "Dekat pasar", "Tanya Bu RT"], (232, 230, 222), (40, 70, 120), seed=3), Y(855), .33, -.62, .24, .0045); wrap("Kertas2", notice(["LES", "MENGAJI"], ["Sore hari", "Gratis"], (196, 200, 196), (40, 90, 60), seed=4), Y(872), .28, .62, .20, .004); wrap("Kertas3", notice(["DICARI", "KUCING"], ["Oren, galak", "Hub. Dodi"], (236, 234, 226), (30, 30, 30), seed=6), Y(828), .32, 2.6, .24, .004); wrap("Kertas4", notice(["BADUT", "ULTAH"], ["Bisa sulap"], (226, 190, 130), (120, 50, 110), seed=7), Y(868), .22, -2.7, .18, .004)

def band(y, t=.05, mat="Steel", off=.006):
    H.turned(mat, (0, y - t / 2, 0), UP, [(0, rad(y)), (0, rad(y) + off), (t, rad(y) + off), (t, rad(y))], 32)
def bolt(p, d, r=.016):
    H.turned("Steel", p, d, [(0, r), (.012, r), (.012, 0)], 6)
# climbing steps
for v, sx in ((648, -1), (717, -1), (788, -1), (682, 1), (752, 1)):
    y = Y(v); r = rad(y); H.bent("Steel", [(sx * (r - .02), y, 0), (sx * (r + .17), y, 0), (sx * (r + .185), y + .012, 0), (sx * (r + .185), y + .05, 0)], .011, 7, step=.03)
# crossarms: a pair at the front and the back of the pole, tied at the ends
def arms(y, half, h=.11, t=.07):
    r = rad(y) + .005
    for s_ in (-1, 1):
        z = s_ * (r + t / 2); H.soft("Steel", (0, y, z), (2 * half, h, t), .008, .5); bolt((0, y, z + s_ * t / 2), (0, 0, s_), .024)
        if h > .1:
            [H.bar("Steel", (0, y - .52, z), unit(A([[e * .62, .50, 0]]))[0], 0, .80, -.018, .018, -.008, .008) if e > 0 else H.rod("Steel", (0, y - .52, z), (e * .62, y - .02, z), .017, 6) for e in (1, -1)]; bolt((0, y - .52, z + s_ * .01), (0, 0, s_), .02)
    [H.rod("Steel", (e * (half - .05), y, -r - t - .02), (e * (half - .05), y, r + t + .02), .012, 6) for e in (-1, 1)]; return r + t / 2
def insulator(p, up=1, sc=1., mat="Ceramic"):
    p = A(p, float); H.turned("Dark", p, (0, up, 0), [(0, .016 * sc), (.05 * sc, .016 * sc)], 8); q = [(.04, .022), (.05, .050), (.065, .055), (.072, .030), (.095, .030), (.105, .058), (.120, .062), (.128, .032), (.150, .030), (.160, .048), (.172, .050), (.185, .026), (.215, .024), (.222, 0)]; H.turned(mat, p, (0, up, 0), [(u * sc, v * sc) for u, v in q], 18); return p + A([0, up * .21 * sc, 0])
y1, y2 = Y(272), Y(330); z1 = arms(y1, .93); z2 = arms(y2, .83, .09, .06); top = [insulator((x, y1 + .055, z)) for x, z in ((X(228), z1), (X(345), -z1), (X(385), z1), (X(268), -z1))]; low = [insulator((x, y2 + .045, z), 1, .85, "Dark") for x, z in ((X(238), z2), (X(266), -z2), (X(344), -z2), (X(371), z2))]; [H.turned("Dark", A(p) * [1, 0, 1] + A([0, y2 - .045, 0]), (0, -1, 0), [(0, .03), (.05, .032), (.055, .022), (.10, .024), (.105, 0)], 10) for p in low]

def wire(p, y_end, z_end, r=.011, side=1, sagy=0.):
    """From the pole to the point halfway to the next one, where it lies level."""
    p = A(p, float); t = np.linspace(0, 1, 16) ** 1.25; x = p[0] + (side * HALF - p[0]) * t; e = (1 - t) ** 2; H.bent("Cable", np.stack([x, y_end + (p[1] - y_end) * e + sagy * np.sin(np.pi * t) ** 2, z_end + (p[2] - z_end) * (1 - t) ** 1.5], 1), r, 5, step=.7)
def loose(*p, r=.010):
    H.bent("Cable", smooth([tuple(q) for q in p], False, 7), r, 6, step=.07)
# four conductors on top, held by strain insulators, with jumpers over the arm
for side in (-1, 1):
    for i, (z, yo) in enumerate(((z1, 0), (-z1, 0), (z2, -.62), (-z2, -.62))):
        x = side * ((.93 if i < 2 else .83)); p = A([x, y1 + yo + (0 if i < 2 else .02), z]); q = p + A([side * .10, -.01, 0]); H.rod("Steel", p, q, .012, 6); d_ = unit(A([[side, -.10, 0]]))[0]; H.turned("Ceramic", q, d_, [(0, .018), (.02, .045), (.035, .045), (.045, .024), (.065, .024), (.075, .047), (.09, .047), (.10, .024), (.12, .024), (.13, .045), (.145, .045), (.16, .018), (.19, .014)], 14); e = q + d_ * .18; wire(e, y1 - .62 + yo * .9, z * 1.0, .012, side)
        t = [top[0], top[3]][i] if side < 0 and i < 2 else [top[2], top[1]][i] if i < 2 else [low[0], low[1]][i - 2] if side < 0 else [low[3], low[2]][i - 2]
        loose(e, e + A([-side * .06, .20 if i < 2 else .12, 0]), (e + t) / 2 + A([0, .24 if i < 2 else .14, 0]), t + A([0, .03, 0]), t)
for a_, b_ in zip(top, (low[0], low[2], low[3], low[1])):
    m = (a_ + b_) / 2; loose(a_, a_ + A([np.sign(a_[0]) * .10, .02, 0]), m + A([np.sign(a_[0]) * .16, .08, 0]), b_ + A([0, .16, 0]), b_)
# down from the lower arm to the bundle
bundle = Y(425)
for i, p in enumerate(low):
    q = p * [1, 0, 1] + A([0, y2 - .15, 0]); r = rad(bundle) + .02; e = A([np.sign(q[0]) * r * .8, bundle + .1 * g.uniform(-1, 1), np.sign(q[2]) * r * .6]); loose(q, q + A([0, -.14, 0]), q * .55 + e * .45 + A([0, -.12, 0]), e + A([0, .16, 0]), e, e + A([0, -.5, 0]))
for y in (Y(393), Y(410), Y(432), Y(447)):
    band(y, .045)
# the tangle: telephone, internet and forgotten lines
ends = [(4.60 + .085 * i + g.uniform(-.03, .03), g.uniform(-.40, .40)) for i in range(15)]
for side in (-1, 1):
    for i, (ye, ze) in enumerate(ends):
        t = g.uniform(-1.2, 1.2); r = rad(5.8) + .02; y0 = Y(452 - 4.0 * i + g.uniform(-4, 4)); p = A([side * r * np.cos(t), y0, r * np.sin(t)]); wire(p, ye, ze, g.choice([.008, .010, .013, .017]), side, g.uniform(-.10, .05))
        if i % 4 == 0:                                             # clamp a little way out
            d_ = unit(A([[side, -.12, 0]]))[0]; H.turned("Dark", p + d_ * .10 + A([side * .02, .012, 0]), d_, [(0, .010), (.02, .028), (.05, .030), (.06, .020), (.09, .030), (.12, .028), (.16, .010)], 9)
for i in range(16):                                                    # wound round the pole
    y = Y(395 + 5.5 * i); t0 = g.uniform(0, 6.28); l = g.uniform(2.5, 6.0); t = np.linspace(0, l, 14); r = rad(y) + .012 + g.uniform(0, .035); H.bent("Cable", np.stack([r * np.cos(t + t0), y + .10 * np.sin(t * g.uniform(.6, 1.2)) * g.uniform(-1, 1), r * np.sin(t + t0)], 1), g.choice([.008, .011, .014]), 5, step=.12)
def coil(c, n_, rad_, turns=9, r=.011, tie=True):
    """A roll of spare cable hanging on the lines."""
    c = A(c, float); n_ = unit(A([n_], float))[0]; u = unit(np.cross(n_, UP)[None])[0]; v = np.cross(u, n_)
    for i in range(turns):
        t = np.linspace(0, 2 * np.pi, 25); q = rad_ + g.normal(0, .018); o = c + n_ * g.normal(0, .025) - v * q + v * rad_ * 0; o = c + n_ * g.normal(0, .022) + v * g.normal(0, .012); H.bent("Cable", o + q * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v), r, 5, step=.10)
    if tie:
        [H.bent("Dark", [c + v * rad_ + w * .05 + n_ * z for w, z in ((v, .05), (v, -.05), (-v, -.05), (-v, .05), (v, .05))], .007, 5, step=.05)]
        H.rod("Dark", c + v * (rad_ + .03), c + v * (rad_ + .20), .008, 5)
coil((X(187), Y(494), .10), (.15, 0, 1), .28); coil((X(240), Y(452), .14), (-.1, 0, 1), .24, 7); coil((X(380), Y(492), .08), (-.2, 0, 1), .28); coil((.05, Y(478), -.40), (1, 0, .1), .26, 7); coil((X(420), Y(470), -.22), (.25, 0, 1), .22, 6)
for side in (-1, 1):                                                   # slack loops between the pole and the lines
    for _ in range(5):
        t = g.uniform(-1, 1); r = rad(5.5) + .02; p = A([side * r * np.cos(t), Y(g.uniform(400, 455)), r * np.sin(t)]); q = A([side * g.uniform(.6, 1.5), Y(g.uniform(436, 456)), g.uniform(-.2, .2)]); m = (p + q) / 2 + A([0, -g.uniform(.15, .55), g.uniform(-.1, .1)]); loose(p, (p + m) / 2 + A([0, -.06, 0]), m, (m + q) / 2 + A([0, -.04, 0]), q, r=.009)
# transformer on its bracket
c = A([X(262), Y(533), .0]); w, h, d_ = .36, .62, .42; H.soft("Box", c, (w, h, d_), .02, .6); H.soft("Box", c + A([0, h / 2 + .012, 0]), (w + .05, .035, d_ + .05), .010, .6)
for i in range(7):
    [H.soft("Box", c + A([-.15 + i * .05, -.02, s_ * (d_ / 2 + .025)]), (.012, h * .74, .06), .004, .6) for s_ in (-1, 1)]; H.soft("Box", c + A([-w / 2 - .025, -.02, -.165 + i * .055]), (.06, h * .74, .012), .004, .6)
im = Image.new("RGB", (256, 256), (240, 196, 30)); d = ImageDraw.Draw(im); d.polygon([(128, 20), (244, 226), (12, 226)], fill=(24, 24, 24)); d.polygon([(128, 52), (216, 210), (40, 210)], fill=(240, 196, 30)); d.polygon([(142, 78), (96, 152), (126, 152), (112, 204), (164, 132), (134, 132)], fill=(24, 24, 24)); M("Bahaya", image=im, rough=.6)
H.print_("Bahaya", None, c + A([-.075, -.12, d_ / 2 + .058]), R, .15, .15); H.print_("Bahaya", None, c + A([-w / 2 - .058, -.10, -.08]), F, .16, .16)
for i, x in enumerate((-.09, .09)):
    p = insulator(c + A([x, h / 2 + .03, .05]), 1, .95); loose(p, p + A([0, .15, 0]), A([x * .6 - .25, Y(446), .16]), A([-.16, Y(425), .14]))
    p = insulator(c + A([x, h / 2 + .03, -.12]), 1, .8, "Dark"); loose(p, p + A([0, .12, -.02]), A([-.24, Y(440), -.14]), A([-.14, Y(420), -.12]))
for y in (Y(518), Y(552)):
    band(y, .06, off=.012); [H.soft("Steel", ((c[0] + w / 2 - rad(y)) / 2 - .01, y, s_ * .09), (abs(c[0] + w / 2 + rad(y)) + .10, .05, .03), .005, .4) for s_ in (-1, 1)]
for i in range(4):
    x = c[0] - .12 + i * .08; e = A([-(rad(4) + .015), Y(600 + i * 6), .06 - .05 * i]); loose((x, c[1] - h / 2, .05), (x, c[1] - h / 2 - .12, .05), ((x + e[0]) / 2, c[1] - h / 2 - .26 - .03 * i, .04), e + A([-.02, -.02, 0]), e + A([.012, .25, 0]), r=.012)
# two junction boxes on the other side
for v0, v1, w, d_ in ((512, 548, .17, .24), (585, 630, .20, .28)):
    y = (Y(v0) + Y(v1)) / 2; h = Y(v0) - Y(v1); x = rad(y) + .05 + w / 2; H.soft("Box", (x, y, 0), (w, h, d_), .015, .6); H.soft("Box", (x + w / 2 + .004, y, 0), (.012, h - .05, d_ - .04), .004, .6); H.soft("Dark", (x + w / 2 + .012, y, .08), (.012, .05, .018), .003); H.soft("Dark", (x + w / 2 + .0105, y + h * .28, -.02), (.004, .05, .10), .001)
    for dy in (-.12, .12):
        band(y + dy, .04, off=.010); H.soft("Steel", (rad(y) + .03, y + dy, 0), (.08, .04, .10), .004, .4)
    for i in range(4):
        z = -.09 + i * .06; p = A([x - .02 + .015 * i, y - h / 2, z]); loose(p, p + A([0, -.10, 0]), p + A([-.08, -.20 - .03 * i, .03]), (rad(y) + .02, y - h / 2 - .08, z + .05), (rad(y) + .014, y + h / 2 + .35, z * .5 + .06), (rad(y) * .97 + .012, Y(455), z * .4), r=.010)
# street lamp on its bent arm towards the road
r = rad(5.7); H.rod("Steel", (0, Y(462), r + .05), (0, Y(405), r + .05), .032, 12)
for y in (Y(456), Y(420)):
    band(y, .05, off=.012); H.soft("Steel", (0, y, r + .03), (.12, .05, .07), .005, .4)
zl = lambda u: (u - 775) * .0105; H.bent("Steel", smooth([(0, Y(408), r + .05), (0, Y(398), zl(808)), (0, Y(388), zl(830)), (0, Y(378), zl(880)), (0, Y(371), zl(925))], False, 8), .030, 12, step=.05)
o = A([0, Y(369), zl(908)]); rows = []; u_ = unit(A([[0, .10, 1.]]))[0]; v_ = np.cross(u_, R)
for t, w, h in ((0, .036, .036), (.10, .040, .040), (.16, .075, .055), (.30, .125, .078), (.46, .135, .080), (.58, .105, .062), (.65, .05, .035), (.665, .001, .001)):
    a_ = np.linspace(0, 2 * np.pi, 25); rows.append(o + u_ * t + np.cos(a_)[:, None] * w * A(R) + (np.sin(a_) * np.where(np.sin(a_) < 0, .35, 1))[:, None] * h * v_)
q = skin(A(rows)); fl = (q[2] * (q[0] - (o + u_ * .35))).sum(1).mean() < 0; H.put("Box", turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], q[3]))
rows = [o + u_ * (.40 + .19 * np.cos(p_) * np.cos(a_))[:, None] + A(R) * (.105 * np.cos(p_) * np.sin(a_))[:, None] - v_ * (.020 + .055 * np.sin(p_)) for p_ in np.linspace(0, np.pi / 2, 7)]; q = skin(A(rows)); fl = (q[2] * (q[0] - (o + u_ * .4))).sum(1).mean() < 0; H.put("Lamp", turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], q[3]))
H.info["spacing"] = 20
H.finish(sys.argv[1], "tiang-listrik", (5.0, 7.95, 2.6), (1.2, 0, 2.0), reach=.5, plain=("Cable",))
