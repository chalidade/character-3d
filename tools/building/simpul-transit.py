"""Bus stop, small passenger terminal and the stand of the motorcycle taxis, side by side on one pavement; .025 m to a pixel of the sheet's front view.
python3 simpul-transit.py out.glb [semua|halte|terminal|ojol]: all of it, or one of the three to put down by itself."""
import sys
from umum import *

PART = sys.argv[2] if len(sys.argv) > 2 else "semua"; ALL = PART == "semua"
H = Public(); G = .15; M, box, P = H.M, H.box, H.P; H.fl = FL = G + .16; TALL = 6.8
M("Wall", image=stained((230, 220, 198), 2, amount=.5), rough=.93); M("Inner", image=two_tone((238, 234, 220), (196, 204, 200), 1.45, TALL, seed=4), rough=.9); M("Ceiling", image=stained((248, 246, 240), 6, amount=0), rough=.95); M("Concrete", image=stained((150, 150, 146), 5, amount=.6), rough=.93); M("Asphalt", image=stained((104, 106, 110), 12, amount=.5), rough=.96); M("Paving", image=tiles((168, 166, 160), seed=12), rough=.92); M("Floor", image=tiles((206, 204, 196), seed=4), rough=.4, coat=.2)
M("Plinth", image=stained((92, 98, 104), 6, amount=.4), rough=.85); M("Zinc", image=image((138, 146, 152), noise(512, (40, .04), (6, .03), seed=3)), rough=.45, metal=.5, double=True); M("RoofBlue", image=image((58, 110, 158), noise(512, (40, .05), (6, .03), seed=5)), rough=.45, metal=.25, double=True); M("Pole", (.30, .33, .36), .45, .5); M("Frame", (.33, .36, .39), .45, .5); M("Door", image=wood((140, 98, 64), seed=4), rough=.55); M("Wood", image=wood((132, 88, 54)), rough=.6); M("Top", image=wood((168, 108, 64), seed=9), rough=.5, coat=.15)
M("Tarp", image=image((36, 116, 70), noise(512, (50, .10), (9, .05), (2, .02), seed=7)), rough=.75, double=True); M("Blue", (.03, .16, .42), .45); M("Bin", (.13, .15, .17), .55); M("Red", (.50, .03, .03), .3, coat=.4); M("Black", (.02, .02, .022), .5); M("Water", (.35, .60, .78), .08, alpha=.6); H.office_looks()

def ground(x0, x1, z0=-5.6, z1=2.1):
    box("Paving", x0, x1, 0, G, z0, z1, 2.4, 1.2, skip="d"); H.floor(x0, x1, z0, z1, G); H.kerb([(x0, z1), (x1, z1)], ("Yellow", "Black"), .18, G + .03, .5)

def word_board(name, o, a, w, h, rows, back, ink, n=900):
    """A printed board: rows of (text, size as a part of the height)."""
    im = Image.new("RGB", (n, int(n * h / w)), back); q = ImageDraw.Draw(im); g = im.size[1]; y = (g - sum(k * g * 1.15 for _, k in rows)) / 2
    for t, k in rows:
        s = int(k * g)
        while f_(s).getlength(t) > n * .92:
            s -= 2
        q.text((n / 2, y + k * g * .575), t, ink, f_(s), "mm"); y += k * g * 1.15
    H.print_(name, im, o, a, w, h); return im

def halte(ox):
    """Shelter with a curved blue roof, a map of the lines, railings and a bench."""
    y = G + .30; W = 2.45; zb, zf = -1.55, .55; box("Concrete", ox - W, ox + W, G, y, zb, zf, 3, .9, skip="d"); H.floor(ox - W, ox + W, zb, zf, y); box("Concrete", ox - W + .2, ox + W - .2, G, G + .15, zf, zf + .32, 3, .9, skip="db"); H.floor(ox - W + .2, ox + W - .2, zf, zf + .32, G + .15); xs = (ox - 2.2, ox, ox + 2.2); zp = -1.25
    prof = [(-1.75, 2.72), (-1.35, 2.86), (-.7, 2.98), (0, 3.0), (.55, 2.94), (1.05, 2.80)]                    # the roof's curve: z, height over the deck
    for x in xs:
        box("Pole", x - .05, x + .05, y, y + 2.86, zp - .05, zp + .05); H.block(x - .07, x + .07, zp - .07, zp + .07, y + 2.8); H.bent("Pole", [(x, y + v - .07, z) for z, v in prof], .045, 6, step=.2); H.bent("Pole", [(x, y + 2.2, zp + .03), (x, y + 2.55, zp + .12), (x, y + 2.84, zp + .75)], .035, 6, step=.1); box("Pole", x - .10, x + .10, y, y + .02, zp - .10, zp + .10)
    for (z0, h0), (z1, h1) in zip(prof[:-1], prof[1:]):
        b = np.array([0, h1 - h0, z1 - z0]); l = np.linalg.norm(b); H.ribbed("RoofBlue", (ox + 2.55, y + h0, z0), L, b / l, 5.1, l + .01, [(0, 0), (.03, .028), (.10, .028), (.13, 0), (1, 0)], .30, 1.6, step=2, both=True); H.rod("Pole", (ox - 2.5, y + h0 - .03, z0), (ox + 2.5, y + h0 - .03, z0), .022, 6)
    im = Image.new("RGB", (1300, 700), (240, 242, 240)); q = ImageDraw.Draw(im); q.rectangle((0, 0, 1300, 96), fill=(28, 84, 150)); q.text((30, 48), "PETA RUTE BUS KOTA", (255, 255, 255), f_(54), "lm")
    for c, pts in (((226, 132, 36), [(80, 560), (260, 560), (380, 420), (620, 420), (760, 300), (1200, 300)]), ((36, 120, 190), [(120, 180), (300, 260), (380, 420), (520, 600), (900, 600), (1180, 500)]), ((52, 150, 84), [(620, 160), (620, 420), (760, 520), (1050, 520), (1220, 640)])):
        q.line(pts, fill=c, width=16, joint="curve"); [(q.ellipse((x - 18, v - 18, x + 18, v + 18), fill=(255, 255, 255), outline=c, width=8)) for x, v in pts]
    [q.text((x, v), t, (44, 50, 58), f_(30, BOLD)) for x, v, t in ((60, 590, "Merdeka"), (400, 360, "Pasar"), (780, 240, "Alun-alun"), (1050, 440, "Rumah Sakit"), (640, 170, "Kampus"), (930, 612, "Stasiun"))]
    iklan = Image.new("RGB", (1300, 700), (232, 236, 238)); q = ImageDraw.Draw(iklan); q.rectangle((24, 24, 1275, 675), outline=(176, 184, 190), width=6); q.text((650, 310), "RUANG IKLAN", (120, 130, 138), f_(120), "mm"); q.text((650, 430), "tersedia", (120, 130, 138), f_(64, MEDIUM), "mm")
    for n_, pic, x in (("Iklan", iklan, ox - 2.12), ("Rute", im, ox + .08)):
        H.print_(n_, pic, (x + .04, y + 1.22, zp + .022), R, 1.96, 1.05); H.bar("White", (x + 2.04, 0, zp - .02), L, .04, 2.0, y + 1.22, y + 2.27, 0, .004); [H.bar("Pole", (x, 0, zp), R, *q_, -.03, .035) for q_ in ((0, 2.04, y + 1.18, y + 1.22), (0, 2.04, y + 2.27, y + 2.31), (0, .04, y + 1.22, y + 2.27), (2.0, 2.04, y + 1.22, y + 2.27))]
    def fence(p, q_, h=.95):
        p, q_ = np.array(p, float), np.array(q_, float); up = np.array(UP); H.rod("Pole", p + up * h, q_ + up * h, .024, 8); H.rod("Pole", p + up * .10, q_ + up * .10, .018, 6); n = max(2, int(np.linalg.norm(q_ - p) / .13)); [H.rod("Pole", p + (q_ - p) * i / n + up * (.10 if 0 < i < n else 0), p + (q_ - p) * i / n + up * h, .011 if 0 < i < n else .022, 6) for i in range(n + 1)]; lo, hi = np.minimum(p, q_), np.maximum(p, q_); H.block(lo[0] - .04, hi[0] + .04, lo[2] - .04, hi[2] + .04, max(p[1], q_[1]) + h)
    fence((xs[0], y, zp), (xs[1], y, zp)); fence((xs[1], y, zp), (xs[2], y, zp))
    for s in (-1, 1):
        x = ox + s * (W - .06); fence((x, y, zp), (x, y, zf - .05)); fence((x, y, zf - .05), (x, G, zf + .75))
    [H.P(ox - 1.5, ox + 1.5, y + S - .035, y + S, z, z + .09, mat="Grey") for z in (-1.02, -.90, -.78, -.66)]; [H.bent("Pole", [(ox + e, y, -1.0), (ox + e, y + S - .05, -.98), (ox + e, y + S - .05, -.62), (ox + e, y, -.60)], .02, 7, step=.06) for e in (-1.35, 0, 1.35)]; H.block(ox - 1.5, ox + 1.5, -1.05, -.55, y + S); [H.info["seats"].append([round(ox + e, 2), y, -.78, 0]) for e in (-1.05, -.35, .35, 1.05)]
    px = ox + 2.95; H.rod("Pole", (px, G, .95), (px, G + 2.75, .95), .032, 10); H.block(px - .06, px + .06, .89, 1.01, G + 2.6)
    im = Image.new("RGB", (420, 640), (28, 96, 176)); q = ImageDraw.Draw(im); q.rounded_rectangle((14, 14, 405, 625), 26, outline=(255, 255, 255), width=10); q.rounded_rectangle((95, 90, 325, 340), 34, fill=(255, 255, 255)); q.rectangle((120, 130, 300, 230), fill=(28, 96, 176)); q.rectangle((120, 330, 160, 372), fill=(255, 255, 255)); q.rectangle((260, 330, 300, 372), fill=(255, 255, 255)); [q.ellipse((x - 17, 268, x + 17, 302), fill=(28, 96, 176)) for x in (142, 278)]; q.text((210, 500), "BUS", (255, 255, 255), f_(150), "mm")
    H.box("Blue", px - .27, px + .27, G + 1.86, G + 2.66, .985, 1.005); H.print_("Rambu", im, (px - .265, G + 1.865, 1.007), R, .53, .79); H.print_("Rambu", im, (px + .265, G + 1.865, .983), L, .53, .79)

def terminal(ox):
    """Ticket office on the left, an open waiting room on the right, one flat roof."""
    W, D, IN, HT, CH = 2.8, 4.6, .14, FL + 3.42, FL + 2.72; x0, x1, xm = ox - W, ox + W, ox - .2; box("Plinth", x0 - .10, x1 + .10, G, FL, -D - .10, 1.0, 3, .9, skip="d"); H.floor(x0 - .1, x1 + .1, -D - .1, 1.0, FL); H.sheet("Floor", rect(0, 0, 2 * W, D + .95), (x0, FL + .004, .95), R, B, 1.8, .9)
    H.shell("Wall", "Inner", (x0, 0, 0), R, xm - x0, [(.28, 2.32, FL + 1.0, FL + 2.05)], FL, CH + .1, IN, TALL); H.solidwall((x0, 0, 0), R, xm - x0, [], HT); H.panes((x0, 0, 0), R, .28, 2.32, FL + 1.0, FL + 2.05, 3, 0, .05, False); H.bar("White", (x0, 0, 0), R, .15, 2.45, FL + .94, FL + 1.0, -.14, .28); [H.turned("Frame", (x0 + .28 + 2.04 * (i + .5) / 3, FL + 1.38, -.065), (0, 0, 1), [(-.006, .055), (-.006, .075), (.006, .075), (.006, .055)], 20) for i in range(3)]
    H.shell("Wall", "Inner", (x0, 0, -D), F, D, [(1.0, 2.2, FL + 1.0, FL + 2.05)], FL, CH + .1, IN, TALL); H.solidwall((x0, 0, -D), F, D, [], HT); H.triple((x0, 0, -D), F, 1.0, 2.2, FL + 1.0, FL + 2.05)
    H.shell("Wall", "Inner", (x1, 0, -D), L, 2 * W, [], FL, CH + .1, IN, TALL); H.solidwall((x1, 0, -D), L, 2 * W, [], HT); H.shell("Wall", "Inner", (x1, 0, -.9), B, D - .9, [(.9, 2.3, FL + 1.0, FL + 2.05)], FL, CH + .1, IN, TALL); H.solidwall((x1, 0, -.9), B, D - .9, [], HT); H.triple((x1, 0, -.9), B, .9, 2.3, FL + 1.0, FL + 2.05); H.sheet("Wall", rect(0, FL, IN, CH + .1), (x1 - IN, 0, -.9), R, UP, TALL)
    H.shell("Wall", "Inner", (xm, 0, -.0), B, D - .05, [(.75, 1.65, FL, FL + 2.12)], FL, CH + .1, IN, TALL); H.solidwall((xm, 0, 0), B, D, [(.75, 1.65)], HT); H.opening((xm, 0, 0), B, .75, 1.65, FL, FL + 2.12, 0, node="DoorT", angle=1.6, inside=IN); H.shut((xm, 0, 0), B, .75, 1.65, FL + 2.12); H.info["shut"][-1][:2] = [round(xm - IN, 3), round(xm, 3)]
    box("Wall", x1 - .24, x1, FL + .5, CH + .1, -.24, 0, TALL, .8, skip="dt"); box("Plinth", x1 - .245, x1 + .005, FL, FL + .5, -.245, .005, 3, skip="d"); H.block(x1 - .24, x1, -.24, 0, HT)
    [H.bar("Plinth", o, a, 0, w, FL, FL + .16, 0, .015) for o, a, w in (((x0, 0, 0), R, xm - x0), ((x0, 0, -D), F, D), ((x1, 0, -D), L, 2 * W), ((x1, 0, -.9), B, D - .9))]
    H.sheet("Ceiling", rect(0, 0, 2 * W - .02, D - .02), (x0 + .01, CH, -D + .01), R, F, 3.4); o_ = .10
    for a0, a1, z0, z1 in ((x0 - o_, x1 + o_, -.10, o_), (x0 - o_, x1 + o_, -D - o_, -D + .10), (x0 - o_, x0 + .10, -D + .10, -.10), (x1 - .10, x1 + o_, -D + .10, -.10)):
        box("Wall", a0, a1, CH, HT, z0, z1, 5, .7)
    box("Concrete", x0 + .1, x1 - .1, CH + .25, CH + .30, -D + .1, -.1, 3, skip="fblrd"); word_board("PapanT", (ox - 1.0, HT - .64, .148), R, 2.0, .56, [("TERMINAL", .74)], (246, 246, 242), (26, 30, 34)); H.box("Black", ox - 1.03, ox + 1.03, HT - .67, HT - .05, .10, .145)
    run = np.array([0, .42, -1.42]); H.zinc((x0 - .15, CH - .36, 1.52), R, unit(run[None])[0], 2 * W + .30, float(np.linalg.norm(run))); H.bar("Pole", (x0 - .15, 0, 1.52), R, 0, 2 * W + .30, CH - .46, CH - .37, -.04, 0)
    for x in (x0 + .06, xm - .08, x1 - .12):
        H.rod("Pole", (x, CH - .40, 1.45), (x, CH - .0, .08), .024, 6); H.rod("Pole", (x, CH - .85, .03), (x, CH - .28, 1.02), .024, 6)
    word_board("LoketT", (x0 + .55, FL + 2.17, .03), R, 1.5, .30, [("LOKET TIKET", .52), ("Informasi & Pembayaran", .24)], (28, 84, 150), (255, 255, 255)); H.bar("White", (x0, 0, 0), R, .53, 2.07, FL + 2.15, FL + 2.49, 0, .028)
    im = Image.new("RGB", (1200, 860), (244, 246, 246)); q = ImageDraw.Draw(im); q.rectangle((0, 0, 1200, 110), fill=(28, 84, 150)); q.text((600, 55), "JADWAL KEBERANGKATAN", (255, 255, 255), f_(62), "mm")
    for i, (a_, b_, c_) in enumerate((("TUJUAN", "JAM", "JALUR"), ("Sukamaju", "06.30", "1"), ("Nusantara", "07.15", "2"), ("Merdeka", "08.00", "1"), ("Bukit Asri", "09.45", "3"), ("Pantai Lama", "12.10", "2"), ("Kota Baru", "15.30", "1"), ("Sukamaju", "18.00", "3"))):
        y = 165 + i * 86; q.rectangle((20, y - 40, 1180, y + 40), fill=(226, 232, 236) if i % 2 else (244, 246, 246)); [q.text((x, y), t, (30, 40, 52), f_(46, BLACK if i == 0 else BOLD), "lm") for x, t in ((50, a_), (660, b_), (980, c_))]
    H.print_("JadwalT", im, (ox + .75, FL + 1.25, -D + IN + .03), R, 1.5, 1.05); H.bar("Pole", (0, 0, -D + IN), R, ox + .71, ox + 2.29, FL + 1.21, FL + 2.34, 0, .025)
    im = Image.new("RGB", (400, 400), (250, 250, 248)); q = ImageDraw.Draw(im); [q.line((200 + 165 * np.sin(t), 200 - 165 * np.cos(t), 200 + 188 * np.sin(t), 200 - 188 * np.cos(t)), fill=(30, 32, 36), width=9) for t in np.arange(12) * np.pi / 6]; [q.line((200, 200, 200 + l * np.sin(t), 200 - l * np.cos(t)), fill=(30, 32, 36), width=w) for l, t, w in ((95, 4.0, 14), (145, 1.05, 9))]; q.ellipse((188, 188, 212, 212), fill=(180, 40, 40)); c = np.array([ox + .42, FL + 2.30, -D + IN]); H.turned("Pole", c, (0, 0, 1), [(0, .20), (.04, .20), (.05, .185), (.045, .175)], 30); M("Jam", image=im, rough=.4); t = np.linspace(0, 2 * np.pi, 31)[:-1]; e = np.stack([np.cos(t), np.sin(t)], 1); H.put("Jam", turn_in(np.vstack([[c + [0, 0, .042]], c + [0, 0, .042] + np.c_[e * .18, np.zeros(30)]]), [(0, i + 1, (i + 1) % 30 + 1) for i in range(30)], np.tile((0, 0, 1.), (31, 1)), np.vstack([[(.5, .5)], .5 + e * .49])))
    H.poster("InfoT", (xm, 0, 0), B, 2.25, FL + 1.25, .5, .75, "TATA TERTIB", (200, 60, 40), 6, False); H.seats(ox + 1.45, -D + .62, FL, F, 4); [H.seats(ox + 1.45, z, FL, B, 3) for z in (-1.25,)]; H.bin(xm + .30, -D + .42, FL, "Bin", .62, .16); [H.tube(x, z, CH) for x, z in ((ox + 1.3, -1.4), (ox + 1.3, -3.4), (ox - 1.5, -2.2))]
    H.bureau(x0 + 1.32, -.60, FL, F, 2.1, .62); H.chair(x0 + .75, -1.25, FL, F); H.chair(x0 + 1.75, -1.25, FL, F); [H.computer(x0 + v, -.58, FL + .75, B) for v in (.75, 1.8)]; H.cabinet(x0 + .2, x0 + 1.6, -D + IN + .01, -D + IN + .44, FL, 1.75, F, "Wood", 3, glass=True)
    x, z = x1 + .32, -2.6; H.soft("White", np.array([x, G + .48, z]), np.array([.32, .94, .32]), .03); H.lathe("Water", (x, G + .96, z), [(0, 0), (0, .05), (.03, .13), (.30, .13), (.34, .11), (.36, 0)], 20); H.bar("Bin", (x + .16, 0, z), B, -.10, .10, G + .62, G + .80, 0, .01); [H.bar(m, (x + .16, 0, z), B, a, a + .03, G + .72, G + .76, .01, .04) for a, m in ((-.06, "Blue"), (.03, "Red"))]; H.block(x - .16, x + .16, z - .16, z + .16, 1.4)
    [H.bin(x, 1.45, G, "Bin", .86, .24) for x in (x0 - .35, x1 + .05)]; [H.bush(x0 - .75 - .1 * (i % 2), -1.0 - i * .55, G, .34, 20 + i, 70) for i in range(4)]; box("Concrete", x0 - 1.15, x0 - .40, G, G + .12, -2.95, -.70, 3, skip="d")

def poles(x0, x1, z=-5.2):
    """Two electricity poles with crossarms and the wires between them."""
    for x in (x0, x1):
        H.turned("Grey", (x, G, z), UP, [(0, .11), (5.0, .075), (5.0, 0)], 14); H.block(x - .12, x + .12, z - .12, z + .12, 5)
        for y in (4.55, 4.85):
            box("Pole", x - .45, x + .45, y, y + .07, z + .07, z + .13); [H.turned("White", (x + e, y + .07, z + .10), UP, [(0, .02), (.02, .035), (.05, .03), (.07, .035), (.09, .015), (.09, 0)], 10) for e in (-.38, .38)]
    box("Grey", x1 - .17, x1 + .17, 3.4, 3.95, z + .09, z + .35)
    for y in (4.72, 5.02):
        for e in (-.38, .38):
            t = np.linspace(0, 1, 14); H.bent("Black", [(x0 + e + (x1 - x0) * k, y - .35 * 4 * k * (1 - k), z + .10) for k in t], .010, 5, step=.7)

def ojol(ox):
    """A green tarpaulin on posts, benches, a rack of helmets, a charger, parking for five motorcycles."""
    y = .035; W = 2.2; z0, z1 = -3.2, -.1; x0, x1 = ox - 2.75, ox + 2.75; box("Asphalt", x0, x1, 0, y, -5.6, 2.1, 5, 1.4, skip="d"); H.floor(x0, x1, -5.6, 2.1, y); H.ramp(x0, x1, 2.1, 2.6, "z", y, .005); box("Concrete", x1 - .2, x1, 0, G, -5.6, 2.1, 3, skip="d"); box("Concrete", x0, x1, 0, G, -5.6, -5.4, 3, skip="d")
    for i in range(6):
        x = ox - 2.0 + i * .8; H.quad("Line", (x - .035, y + .008, 1.9), (x + .035, y + .008, 1.9), (x + .035, y + .008, .25), (x - .035, y + .008, .25))
    H.quad("Line", (ox - 2.035, y + .008, .25), (ox + 2.035, y + .008, .25), (ox + 2.035, y + .008, .18), (ox - 2.035, y + .008, .18)); H.info["slots"] = [[round(ox - 1.6 + i * .8, 2), y, 1.05, 0] for i in range(5)]
    he, hr, zm = 2.35, 2.98, (z0 + z1) / 2; e = .14
    for x in (ox - W, ox + W):
        for z in (z0, z1):
            H.rod("Rail", (x, y, z), (x, he, z), .028, 8); H.turned("Rail", (x, y, z), UP, [(0, .08), (.015, .08), (.015, 0)], 12); H.block(x - .05, x + .05, z - .05, z + .05, 2.4); s = 1 if x < ox else -1; H.rod("Rail", (x, he - .45, z), (x + s * .45, he, z), .018, 6); H.rod("Rail", (x, he - .45, z), (x, he, z + (.45 if z == z0 else -.45)), .018, 6)
        H.rod("Rail", (x, he, z0), (x, he, z1), .022, 8); [H.rod("Rail", (x, he, z), (x + (.75 if x < ox else -.75), hr - .03, zm), .02, 8) for z in (z0, z1)]
    [H.rod("Rail", (ox - W, he, z), (ox + W, he, z), .022, 8) for z in (z0, z1)]; H.rod("Rail", (ox - W + .75, hr - .03, zm), (ox + W - .75, hr - .03, zm), .022, 8)
    c = [np.array(v, float) for v in ((ox - W - e, he + .02, z1 + e), (ox + W + e, he + .02, z1 + e), (ox + W + e, he + .02, z0 - e), (ox - W - e, he + .02, z0 - e))]; r0, r1 = np.array([ox - W + .75, hr, zm]), np.array([ox + W - .75, hr, zm])
    def cloth(a, b, c_, d, n=14, m=6, sag=.05):
        u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); g = ((1 - u) * (1 - v))[..., None] * a + (u * (1 - v))[..., None] * b + (u * v)[..., None] * c_ + ((1 - u) * v)[..., None] * d; g[..., 1] -= sag * np.sin(np.pi * v) * (1 - .5 * np.abs(np.cos(3 * np.pi * u))); H.sheetgrid("Tarp", g)
    cloth(c[0], c[1], r1, r0); cloth(c[2], c[3], r0, r1); cloth(c[1], c[2], r1, r1, 8); cloth(c[3], c[0], r0, r0, 8)
    for a, b in zip(c, c[1:] + c[:1]):                                                           # the edge that hangs down
        n = 40; k = np.linspace(0, 1, n); d = b - a; d /= np.linalg.norm(d); o = np.cross(d, UP); H.sheetgrid("Tarp", np.array([[a + (b - a) * t + o * .012 * np.sin(t * 38) * v - np.array(UP) * v * (.27 + .012 * np.sin(t * 60)) for t in k] for v in (1, 0)]))
    word_board("PapanO", (ox - 1.15, he - .52, z1 + e + .035), R, 2.3, .40, [("PANGKALAN OJOL", .70)], (30, 108, 66), (250, 250, 246)); H.box("Green", ox - 1.17, ox + 1.17, he - .54, he - .10, z1 + e + .015, z1 + e + .033); [H.rod("Rail", (ox + s * .9, he - .1, z1 + e + .02), (ox + s * .9, he + .02, z1 + .05), .006, 5) for s in (-1, 1)]
    def seat(x, z, l, back, face=1):
        for i in range(3):
            H.P(x - l / 2, x + l / 2, y + S - .04, y + S, z - .18 + i * .125, z - .07 + i * .125, mat="Top")
        for k in (-1, 1):
            u = x + k * (l / 2 - .16); H.P(u - .03, u + .03, y, y + S - .04, z - .15, z - .09, along="y"); H.P(u - .03, u + .03, y, y + S - .04, z + .09, z + .15, along="y"); H.P(u - .025, u + .025, y + S - .10, y + S - .04, z - .15, z + .15, along="z")
            if back:
                H.bent("Wood", [(u, y + S - .1, z - .17), (u, y + S + .45, z - .27)], .028, 4, step=5)
        if back:
            [H.P(x - l / 2, x + l / 2, y + S + h, y + S + h + .09, z - .185 - .2 * h, z - .160 - .2 * h, mat="Top") for h in (.14, .27, .40)]
        H.block(x - l / 2, x + l / 2, z - .2, z + .2, y + S); [H.info["seats"].append([round(x + v, 2), y, round(z, 2), 0]) for v in (-l / 4, l / 4)]
    seat(ox - .75, -2.6, 1.6, True); seat(ox - 1.0, -1.25, 1.5, False); seat(ox + .95, -1.25, 1.4, False)
    hx0, hx1, hz = ox + .55, ox + 1.95, -2.85                                                    # the rack with helmets
    for x in (hx0, hx1):
        H.rod("Rail", (x, y, hz - .16), (x, y + 1.5, hz - .16), .018, 7); H.rod("Rail", (x, y, hz + .16), (x, y + 1.5, hz - .02), .018, 7)
    for j, h in enumerate((.50, .86, 1.22)):
        [H.rod("Rail", (hx0, y + h, hz + d), (hx1, y + h, hz + d), .012, 6) for d in (-.12, .06)]
        for i in range(4):
            x = hx0 + .20 + i * .335; m = ("Black", "Red", "Green", "Bin", "White")[(i * 2 + j * 3) % 5]; H.turned(m, (x, y + h + .015, hz - .03), UP, [(0, .10), (.02, .125), (.09, .132), (.16, .115), (.21, .07), (.235, 0)], 18); q = np.array([[(x + .134 * np.sin(t), y + h + v, hz - .03 + .134 * np.cos(t)) for t in np.linspace(-1.0, 1.0, 9)] for v in (.135, .055)]); H.sheetgrid("Visor", q[::-1])
    M("Visor", (.03, .04, .05), .08, coat=.8, double=True); H.block(hx0 - .05, hx1 + .05, hz - .2, hz + .2, y + 1.5)
    x, z = ox - W + .10, -.55; H.soft("White", np.array([x, y + .72, z]), np.array([.28, 1.40, .20]), .04); H.bar("Green", (x, 0, z + .10), R, -.13, .13, y + 1.05, y + 1.38, 0, .006); H.bar("Screen", (x, 0, z + .106), R, -.09, .09, y + 1.16, y + 1.32, 0, .004); H.plate("Cas", "ISI DAYA", (x, 0, z + .10), R, 0, y + .92, .22, .08, (30, 108, 66), z=.004); box("Concrete", x - .2, x + .2, y, y + .06, z - .16, z + .16, 3); H.block(x - .16, x + .16, z - .12, z + .12, y + 1.4)
    H.bent("Black", [(x + .14, y + .95, z), (x + .24, y + .80, z + .02), (x + .27, y + .45, z + .03), (x + .22, y + .35, z + .03), (x + .19, y + .55, z + .03), (x + .16, y + 1.12, z + .02)], .013, 7, step=.04); H.soft("Green", np.array([x + .17, y + 1.14, z + .02]), np.array([.05, .16, .06]), .015)

if ALL:
    ground(-8.9, 3.55); H.kerb([(-8.9, -5.6), (-8.9, 2.1)], ("Concrete", "Concrete"), .18, G + .02, .5); halte(-6.05); terminal(.0); poles(-3.3, 3.35); ojol(6.3)
elif PART == "halte":
    ground(-3.4, 3.8, -2.4); halte(0)
elif PART == "terminal":
    ground(-4.3, 4.0); terminal(0); poles(-3.4, 3.4)
else:
    ojol(0)
name, size, stand = dict(semua=("simpul-transit", (18.4, 5.1, 8.2), (0, 0, 6.5)), halte=("halte-bis", (7.4, 3.6, 4.6), (0, 0, 3.6)), terminal=("terminal-penumpang", (8.4, 5.1, 7.8), (0, 0, 4.5)), ojol=("pangkalan-ojol", (5.6, 3.1, 8.2), (0, 0, 4.4)))[PART]
H.finish(sys.argv[1], name, size, stand, use=dict(on="Buka pintu", off="Tutup pintu") if ALL or PART == "terminal" else None, open=True, plain=("Ceiling", "Zinc", "RoofBlue", "PapanT", "PapanO", "Tarp", "Rute", "Iklan", "Rambu"))
