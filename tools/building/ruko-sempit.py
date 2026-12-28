"""Three narrow two-storey shophouses, .0241 m to a pixel of the sheet's front views: a rolling door, a zinc canopy, a balcony.
python3 ruko-sempit.py OUT.glb rolling|seng|balkon [--ringan]"""
from deret import *

KIND = sys.argv[2]; X, D, FL, BAND, TOP = 2.35, 7.0, .20, 3.40, 6.15; W = 2 * X
front, left, right, back = ((-X, 0, 0), R), ((-X, 0, -D), F), ((X, 0, 0), B), ((X, 0, -D), L); fx = lambda x: x + X
H = Row(dict(rolling=(226, 216, 196), seng=(232, 224, 204), balkon=(234, 228, 212))[KIND], dict(rolling=2, seng=6, balkon=9)[KIND]); M, box, bar = H.M, H.box, H.bar
M("Rolling", image=image((186, 190, 192), noise(256, (30, .04), (2, .03), seed=4)), rough=.5, metal=.1); M("Pintu", (.20, .215, .225), .55); M("Bangku", (.33, .17, .08), .7)

# --- the shell -------------------------------------------------------------------------------------------------------------------------------------------------
low = dict(rolling=[(fx(-1.80), fx(1.80), FL, 2.95)], seng=[(fx(-1.80), fx(1.80), FL, 2.92)], balkon=[(fx(-1.95), fx(-.95), FL, 2.85), (fx(-.82), fx(.48), .95, 2.30), (fx(-.82), fx(.48), 2.46, 2.85), (fx(.82), fx(1.98), FL, 2.85)])[KIND]
up = dict(rolling=[(fx(-1.60), fx(-.40), 4.25, 5.65), (fx(.35), fx(1.55), 4.25, 5.65)], seng=[(fx(-1.45), fx(-.30), 4.25, 5.55), (fx(.35), fx(1.50), 4.25, 5.55)], balkon=[(fx(-1.60), fx(.30), 4.35, 5.70), (fx(.85), fx(1.75), 3.50, 5.70)])[KIND]
H.facade(*front, W, 6.45, low + up); H.facade(*left, D, 6.45, [(.55, 1.45, 5.35, 5.70)]); H.facade(*right, D, 6.45, []); H.facade(*back, W, 6.45, [(1.0, 1.9, 4.4, 5.4), (2.9, 3.8, 4.4, 5.4)])
H.windows(*left, .55, 1.45, 5.35, 5.70, 2, sill=False); H.windows(*back, 1.0, 1.9, 4.4, 5.4); H.windows(*back, 2.9, 3.8, 4.4, 5.4)
box("Semen", -X - .05, X + .05, 0, FL, -D - .05, .10, 2.4, skip="d")
box("Cat", -X, -X + .14, 6.45, 6.52, -D, 0, 7); box("Cat", X - .14, X, 6.45, 6.52, -D, 0, 7); box("Cat", -X + .14, X - .14, 6.45, 6.52, -D, -D + .14, 7)
for s, o in ((1, (-X + .14, 0, 0)), (-1, (X - .14, 0, -D))):                                      # the walls' inner faces above the roof
    H.sheet("Cat", rect(0, 5.75, D, 6.45), o, B if s > 0 else F, UP, 7)
H.sheet("Cat", rect(0, 5.75, W, 6.45), (-X, 0, -D + .14), R, UP, 7); H.sheet("Cat", rect(0, 5.75, W, 6.45), (X, 0, -.16), L, UP, 7)
if KIND == "balkon":                                                                          # two slopes with the ridge from front to back
    for s in (-1, 1):
        v = np.array([s * (X - .10), -.55, 0]); l = float(np.linalg.norm(v)); H.zinc((0, 6.62, 0 if s < 0 else -D + .1), B if s < 0 else F, v / l, D - .1, l)
    H.ridge((0, 6.62, -D + .1), (0, 6.62, -.1), .07, "Grey") if not LIGHT else None
else:
    v = np.array([0, .75, D - .3]); l = float(np.linalg.norm(v)); H.zinc((-X + .1, 5.80, -D + .14), R, v / l, W - .2, l)
band = lambda y, h, d, m="Cat": (box(m, -X - .06, X + .06, y, y + h, 0, d, 4), None)
band(BAND, .13, .14 if KIND != "balkon" else .10); band(TOP, .12, .26)
# the parapet
if KIND == "rolling":
    P = Polygon([(-X, 6.45), (X, 6.45), (X, 6.95), (1.45, 6.95), (1.45, 7.15), (-1.45, 7.15), (-1.45, 6.95), (-X, 6.95)]); caps = [(-X, -1.45, 6.95), (1.45, X, 6.95), (-1.52, 1.52, 7.15)]; posts = True
elif KIND == "seng":
    P = rect(-X, 6.45, X, 7.02); caps = [(-X - .04, X + .04, 7.02)]; posts = False
else:
    P = Polygon([(-X, 6.45), (X, 6.45), (X, 6.62), (1.9, 6.62), (0, 7.30), (-1.9, 6.62), (-X, 6.62)]); caps = []; posts = True
    for s in (-1, 1):
        a = np.array([s * 1.95, 6.62, 0]); b = np.array([0, 7.32, 0]); d = b - a; up_ = unit(np.cross((0, 0, 1), d)[None])[0] * (.07 if s < 0 else -.07) * (1 if s > 0 else 1); up_ = up_ if up_[1] > 0 else -up_
        q = [a, b, b + up_ * [0, 1.2, 0], a + up_]
        for z0, z1 in ((-.20, .06),):
            e = np.array([0, 0, 1.]); f0, f1 = [p + e * z0 for p in q], [p + e * z1 for p in q]; w = (0, 1, 2, 3) if s < 0 else (1, 0, 3, 2)
            H.quad("Cat", *(f1[i] for i in w), 7); H.quad("Cat", *(f0[i] for i in w[::-1]), 7); H.quad("Cat", f1[3], f1[2], f0[2], f0[3], 7, both=True); H.quad("Cat", f1[0], f1[1], f0[1], f0[0], 7, both=True)
H.solid("Cat", P, (0, 0, -.16), R, UP, .16, tex=7, back=True, grid=.28)
for x0, x1, y in caps:
    box("Cat", x0, x1, y, y + .07, -.21, .05, 7)
if posts:
    for x in (-X + .16, X - .16):
        box("Cat", x - .20, x + .20, 6.27, 7.0 if KIND == "rolling" else 6.72, -.24, .08, 7, .28); y = 7.0 if KIND == "rolling" else 6.72; box("Cat", x - .24, x + .24, y, y + .08, -.28, .12, 7)
# the yard wall behind, with a lean-to roof
box("Cat", -X, X, 0, 2.15, -D - .85, -D, 7, skip="dbu"); H.sheet("Cat", rect(0, 0, W, 2.15), (X, 0, -D - .85), L, UP, 7); box("Semen", -X - .03, X + .03, 2.15, 2.21, -D - .88, -D, 2.4)
v = np.array([0, -.35, -.95]); l = float(np.linalg.norm(v)); H.zinc((X, 3.25, -D), L, v / l, W, l); [H.rod("Frame", (x, 2.55, -D - .02), (x, 2.88, -D - .85), .02, 4) for x in (-X + .3, 0, X - .3)]
# rain pipe on the left corner, electricity on the right side
H.pipe([(-X + .12, 6.0, .10), (-X + .12, 3.75, .10), (-X + .12, 3.60, .20), (-X + .12, 3.25, .20), (-X + .12, 3.10, .10), (-X + .12, .25, .10)]) if KIND != "balkon" else None
H.meter(*left, D - .75, 1.55); H.pipe([(-X - .04, 6.1, -.9), (-X - .04, 2.9, -.9), (-X - .04, 2.9, -.6), (-X - .04, 1.95, -.6)], .02); H.pipe([(-X - .04, 2.9, -.9), (-X - .04, 2.9, -D + .2)], .016)


def hang(x, y, w=.85, h=.60, words="TOKO"):
    """A sign on an iron arm that sticks out into the street, readable from both ways."""
    H.bar("Frame", (x, 0, 0), R, -.02, .02, y + h + .08, y + h + .12, 0, w + .12); H.rod("Frame", (x, y + h + .42, .02), (x, y + h + .10, w * .75), .012, 4); [H.rod("Frame", (x, y + h - .01, z), (x, y + h + .10, z), .008, 4) for z in (.22, w - .06)]
    box("Bangku", x - .025, x + .025, y, y + h, .10, .10 + w); im = signboard(words[0], words[1], n=(512, 360), ink=words[2], back=words[3]); H.print_("Papan gantung", im, (x + .027, y + .02, .10 + w - .02), B, w - .04, h - .04); H.print_("Papan gantung", im, (x - .027, y + .02, .12), F, w - .04, h - .04)


# --- each its own front ------------------------------------------------------------------------------------------------------------------------------------------
if KIND == "rolling":
    H.shutter(*front, fx(-1.80), fx(1.80), FL, 2.55); bar("Grey", *front, fx(-1.80), fx(1.80), 2.55, 2.62, -.12, -.02); H.quad("Black", (-1.8, 2.6, -.115), (1.8, 2.6, -.115), (1.8, 2.95, -.115), (-1.8, 2.95, -.115)); H.bars("Frame", (0, 0, 0), R, -1.78, 1.78, 2.63, 2.93, .10, -.07)
    for a, b in ((-1.60, -.40), (.35, 1.55)):
        H.windows(*front, fx(a), fx(b), 4.25, 5.65, 2, .42)
    box("Semen", -.85, .85, 0, .10, .10, .62, 2.4, skip="d"); H.cooler(*front, fx(1.30), 3.62); H.pipe([(2.02, 4.1, .08), (2.02, 5.4, .06), (1.9, 5.5, .02)], .022)
    im = signboard("TOKO MAKMUR JAYA", n=(1024, 150)); box("Bangku", -1.25, 1.25, 3.0, 3.37, 0, .05); H.print_("Papan", im, (-1.23, 3.02, .053), R, 2.46, .33); hang(2.16, 2.30, words=("KELONTONG", "Grosir & eceran", (28, 84, 142), (244, 240, 228))); H.meter(*front, fx(1.94), 1.35)
elif KIND == "seng":
    H.windows(*front, fx(-1.80), fx(-.62), FL + .04, 2.92, 1, .45, sill=False); H.windows(*front, fx(.62), fx(1.80), FL + .04, 2.92, 1, .45, sill=False); H.windows(*front, fx(-.62), fx(.62), FL + 2.27, 2.92, 1, sill=False)
    for a, b, s in ((-.62, 0, 1), (0, .62, -1)):
        H.windows(*front, fx(a), fx(b), FL, FL + 2.27, 1, sill=False, t=.07, deep=.07); x = b - .05 if s > 0 else a + .05; H.rod("Metal", (x, 1.0, .02), (x, 1.55, .02), .014, 5); [H.rod("Metal", (x, y, -.03), (x, y, .02), .010, 4) for y in (1.05, 1.5)]
    H.canopy((-X - .10, 0, 0), R, W + .20, 1.15, 2.92, 3.38, (.30, W - .10), mat="Frame")
    for a, b in ((-1.45, -.30), (.35, 1.50)):
        H.windows(*front, fx(a), fx(b), 4.25, 5.55, 2, .40); H.canopy((a - .14, 0, 0), R, b - a + .28, .50, 5.58, 5.82, (.08, b - a + .20), mat="Frame")
    H.cooler(*front, fx(1.35), 3.62); H.pipe([(2.10, 4.1, .08), (2.10, 5.4, .06), (2.0, 5.5, .02)], .022); hang(2.10, 2.02, .75, .52, words=("WARUNG", "Kopi & sembako", (150, 60, 30), (238, 226, 200)))
    for x0, x1 in ((-2.05, -.95), (.95, 2.10)):
        box("Bangku", x0, x1, .58, .63, .16, .46); [box("Bangku", x - .025, x + .025, 0, .58, z - .025, z + .025, skip="du") for x in (x0 + .08, x1 - .08) for z in (.21, .41)]; box("Bangku", x0 + .08, x1 - .08, .30, .33, .29, .33)
    box("Semen", -.9, .9, 0, .10, .10, .50, 2.4, skip="d")
else:
    H.doorway(*front, fx(-1.95), fx(-.95), FL, 2.85, panels=1, glass=True, vent=.40); H.windows(*front, fx(-.82), fx(.48), 2.46, 2.85, 2, sill=False)
    im = Image.new("RGB", (512, 512), (58, 66, 72)); q = ImageDraw.Draw(im); rr = np.random.default_rng(3)
    for y in (170, 330, 490):
        x = 24
        while x < 450:
            w_, h_ = rr.integers(30, 74), rr.integers(50, 112); c = [(176, 138, 98), (150, 104, 74), (188, 176, 150), (132, 92, 80), (122, 132, 128)][rr.integers(5)]; q.rectangle((x, y - h_, x + w_, y), fill=c); q.rectangle((x + 6, y - h_ + 10, x + w_ - 6, y - h_ + 26), fill=tuple(int(v * 1.2) for v in c)); x += w_ + rr.integers(4, 26)
        q.rectangle((0, y, 512, y + 12), fill=(96, 74, 54))
    H.windows(*front, fx(-.82), fx(.48), .95, 2.30, 1); M("Etalase", image=im, rough=.12); H.glass(*front, fx(-.78), fx(.44), .99, 2.26, -.085, "Etalase")
    o = (X - 1.53 + .04, FL, -.06); H.ribbed("Rail", o, R, UP, 1.08, 2.05, [(0, -.022), (.42, .022), (.5, .022), (.92, -.022), (1, -.022)], .12, both=False, step=9); H.quad("Black", (.82, 2.28, -.10), (1.98, 2.28, -.10), (1.98, 2.85, -.10), (.82, 2.85, -.10)); H.bars("Rail", (0, 0, 0), R, .86, 1.94, 2.30, 2.83, .10, -.06)
    [H.rod("Metal", (.90 + i * .26, y + e * .13, -.03), (1.16 + i * .26, y - e * .13, -.03), .006, 3) for i in range(4) for y in (.75, 1.9) for e in (-1, 1)]; bar("Pipe", *front, fx(.58), fx(.68), 1.50, 1.62, 0, .02)
    # the balcony
    box("Cat", -X - .02, X + .02, 3.28, 3.50, 0, 1.0, 7); [box("Cat", x - .07, x + .07, 2.98, 3.28, 0, .5, 7) for x in (-X + .15, X - .15)]
    H.bars("Rail", (0, 0, 0), R, -X + .05, X - .05, 3.58, 4.38, .12, .93, mid=(.86,)); [H.bars("Rail", (s * (X - .05), 0, .93), B, 0, .90, 3.58, 4.38, .12, 0, mid=(.86,)) for s in (-1, 1)]; [box("Rail", s * (X - .05) - .03, s * (X - .05) + .03, 3.50, 4.42, .90, .96) for s in (-1, 1)]
    H.windows(*front, fx(-1.60), fx(.30), 4.35, 5.70, 3, .40); H.doorway(*front, fx(.85), fx(1.75), 3.50, 5.70, panels=1, glass=True, vent=.38); [box("Cat", s * (X - .15) - .07, s * (X - .15) + .07, 5.80, 6.15, 0, .26, 7) for s in (-1, 1)]
    for x, z, h, k in ((-1.95, .62, .75, 1), (-1.45, .68, .45, 2), (1.95, .62, .78, 3), (1.50, .70, .42, 4)):
        H.potted(x, z, 3.50, h, k)
    H.rod("Rail", (-1.75, 5.52, .62), (.95, 5.52, .62), .014, 5); [H.rod("Rail", (x, 5.52, .62), (x, 6.15, .10), .010, 4) for x in (-1.6, .8)]; H.cloth((-.55, 5.50, .62), R, "shirt", 2); H.cloth((.10, 5.50, .62), R, "towel", 3)
    im = signboard("RUKO BAHAGIA", n=(1024, 150), ink=(40, 96, 72)); box("Bangku", -1.95, .48, 2.92, 3.24, 0, .05); H.print_("Papan", im, (-1.93, 2.94, .053), R, 2.39, .28)
H.pavement(-X - .1, X + .1, 1.7); H.block(-X, X, -D - .85, 0, 7.2)
H.ends(f"ruko-sempit-{dict(rolling='rolling-door', seng='kanopi-seng', balkon='balkon')[KIND]}", (W, 7.25, D + .85 + 1.0), (0, 0, 7.5))
