"""The crew of a stand: two promoters in polo shirts, two attendants in a scarf and an apron, two cooks. Our own words on the shirts."""
import numpy as np
from tailor import ease, join, tube, unit, waves
from wear import (X, Y, Z, arm_line, armhole, ball_cap, block, blouse, bump, button, canvas_shoes, cloth_height, hijab, lanyard, outfit, sash, shirt_collar, shirt_field, sleeve_end, stamp, trousers, wristwatch)
from wear_dinas import carried, mix
from wear_keluarga import last, worn_denim
from wear_lemari import bag_on, waist_bag
from wear_more import tall_room
from wear_perempuan import combed, drape, earrings, fringe, head_of, ladies_jeans, tail, tie, trainers
from wear_seram import gloves
from wear_tokoh import along, apron, plain_tee

NAVY, RED = np.array([.060, .098, .215]), np.array([.62, .105, .110])


def polo(b, r, S, hem, women=False):
    """A navy polo shirt with a red collar and red bands on the sleeves."""
    sh = b.shoulder; cut = .74 if women else .80; name = stamp("CREW", (.82, sh - 1.02), .13); back1, back2 = stamp("SIAP BANTU", (0, sh - 1.10), .24), stamp("TANYA SAJA, GRATIS", (0, sh - 1.42), .115)

    def paint(P, N, low):
        x, y = P[..., 0], P[..., 1]; front, rear = N[..., 2] > .15, N[..., 2] < -.15; h = cloth_height(P, N, b, 91) - .010 * armhole(b, P, 1.6 if women else 1.72) - .009 * bump(low(P) - .12, .013); a = NAVY * (1 + .05 * waves(P, (.5,) * 3, 92))[..., None]; h = h + .004 * np.sin(x * 70) * np.sin(y * 70)
        for s in ("Left", "Right"):
            t, d = b.arm(P, s); k = ease(t, cut - .085, cut - .075) * (d < 1.6) * (np.sign(x) == (1 if s == "Left" else -1)); a = mix(a, RED, k); h = h + .012 * k
        a = mix(a, (.94, .93, .90), name(x, y) * front); tag = np.maximum(np.abs(x - .82) - .30, np.abs(y - sh + 1.24) - .035) < 0; a = mix(a, RED, tag * front); a = mix(a, (.94, .93, .90), np.maximum(back1(-x, y), back2(-x, y)) * rear)
        slip = np.maximum(np.abs(x) - .13, sh - 1.25 - y); h = h - .012 * bump(slip, .012) * front
        for i in range(2): m, k, _ = button(P, (0, sh - .72 - i * .36), .042); a[m] = [.80, .78, .74]; h = np.where(m, h + k, h)
        return a, h
    p = blouse(b, r, S, hem, paint, cuff=.80 if women else cut, clips=[sleeve_end(b, cut, .4)], name="Shirt", size=2048, tris=11000, curve_=.05 if women else 0); shirt_collar(b, r, S, RED, .22 if women else .30, stand=.26, fall=.40, tip=.24, close=.10); return p


M = np.array([[1, 0, 0], [0, .72, .69], [0, .69, -.72]])                                              # u across, v up the sheet, n out of its face -> the hand's own directions
put = lambda q, o=(-.22, .50, .20): q @ M + np.array(o)


def papan(b, half=(.52, .72), clip=True, board=(.56, .39, .25), tablet=False):
    """A clipboard, a tablet or a pad of paper on the left hand and forearm, turned to the one who reads it."""
    w, h = half; v, f = block((0, 0, 0), (w, h, .035 if not clip or tablet else .022), 9, 28, 14); parts = [("Papan", put(v), f, board, .35 if tablet else .7)]
    if tablet:
        v, f = block((0, 0, .032), (w * .90, h * .91, .008), 9, 24, 8); u, g = join(*[block((-w * .42 + w * .42 * (i % 3), h * .55 - h * .34 * (i // 3), .042), (w * .17, h * .13, .002), 5, 12, 6) for i in range(9)]); parts += [("Layar", put(v), f, (.055, .10, .17), .12), ("Gambar layar", put(u), g, (.36, .56, .72), .3)]
    else:
        v, f = block((0, -.03, .034), (w * .88, h * .90, .012), 10, 24, 10); lines = join(*[block((-.02 * (i % 2), h * .62 - h * .145 * i, .048), (w * (.70 - .10 * (i % 3)), .010, .002), 6, 8, 4) for i in range(10)]); parts += [("Kertas", put(v), f, (.93, .92, .88), .9), ("Tulisan", put(lines[0]), lines[1], (.32, .34, .40), .9)]
        if clip: v, f = join(block((0, h * .93, .055), (w * .34, .075, .030), 5), tube(np.array([[-w * .16, h * .98, .06], [0, h * 1.10, .06], [w * .16, h * .98, .06]]), .022, 7)); parts.append(("Jepit", put(v), f, (.62, .63, .65), .3))
        else: a = np.linspace(0, 2 * np.pi, 10, endpoint=False); v, f = join(*[tube(np.stack([0 * a + x, h + .055 * np.cos(a), .02 + .055 * np.sin(a)], 1), .012, 5, 1, np.tile(X, (10, 1)), closed=True) for x in np.linspace(-w * .85, w * .85, 11)]); parts.append(("Kawat", put(v), f, (.55, .56, .58), .35))
    carried(b, "Left", parts)


@outfit
def spg(b):
    """Promoter: navy polo with a red collar, navy jeans, a pass on a red ribbon, a small bag across, a clipboard, white trainers, a ponytail."""
    hem = b.hip - .02; r = tall_room(b, hem - .7, 6.0, .08, 2.9); hair = (.150, .105, .080)
    S = shirt_field(b, r, .09, [(0, .06), (.4, .10), (.8, .16), (1.2, .17)], [(hem - 1, .22), (hem, .19), (b.waist, .16), (b.shoulder - .6, .10)], folds=.05, loose=.55, square=2.2); S = drape(b, r, S); jeans = ladies_jeans(b, (.095, .130, .215), b.waist + .1, (r, S, hem)); shirt = polo(b, r, S, hem, True)
    sash(b, r, np.minimum(S, r.d - .05), (.34, .07, .08), (.95, b.shoulder + .5), (-1.45, b.hip + .72), width=.05, name="Strap"); bag_on(b, [shirt, jeans], (-1.28, b.hip + .30), (.150, .150, .165), (.36, .42, .16), (.45, .45, .46)); lanyard(b, [shirt], r, np.minimum(S, r.d - .05), tuple(RED), b.shoulder - 1.75, card=True, width=.06, half=.50); trainers(b)
    ch, tp, zc, v = head_of(b); knot = np.array([0, ch + 1.35, zc - 1.06]); combed(b, r, S, hair, [knot], part=0., front=2.08)
    tail(b, r, S, hair, [knot + [0, 0, .06], knot + [0, .02, -.26], knot + [.03, -.45, -.46], knot + [.06, -1.15, -.42], knot + [.05, -1.75, -.40]], [(0, .13), (.15, .19), (.45, .31), (.8, .24), (1, .08)], n=8, wave=.10, seed=12); tie(b, knot + [0, .02, -.06], (0, .15, -1), RED, .20, .07); fringe(b, r, hair, 1.50, .72, .12, .62, 7, gap=.26); earrings(b, hoop=.07); papan(b)


@outfit
def spb(b):
    """Promoter: navy polo with a red collar, blue jeans, a pass on a red ribbon, a tablet on the arm, dark canvas shoes."""
    hem = b.hip - .20; r = tall_room(b, hem - .8, 6.0, .085, 3.0); S = shirt_field(b, r, .08, [(0, .07), (.4, .09), (.8, .14), (1.2, .16)], [(hem - 1, .15), (b.hip, .14), (b.waist, .13), (b.shoulder - .5, .10)], folds=.05, loose=.7)
    trousers(b, (.170, .240, .345), [(0, .05), (.5, .08), (1, .12), (1.4, .13), (1.8, .15), (2, .15)], .28, b.waist - .25, paint=worn_denim(b, .28), under=(r, S, hem + .05), break_=.03); shirt = polo(b, r, S, hem); lanyard(b, [shirt], r, np.minimum(S, r.d - .05), tuple(RED), b.shoulder - 1.95, card=True, width=.07); wristwatch(b, "Right", (.05, .05, .055)); canvas_shoes(b, (.085, .085, .095)); papan(b, (.56, .78), board=(.10, .105, .12), tablet=True)


def plat(b, over, at, half=(.27, .15), top=(.12, .30, .55)):
    """A name plate pinned on."""
    pos, nn, w = b.drop(np.array([[*at, 4.0]]), Z[None], over, 4); n = unit(nn[0] * [1, .6, 1]); u = unit(np.cross(Y, n)); Q = np.stack([u, np.cross(n, u), n]); o = pos[0] + n * .055
    for nm, c, h, col in (("Papan nama", (0, 0, 0), (*half, .020), (.92, .92, .90)), ("Kepala nama", (0, half[1] * .58, .016), (half[0] * .96, half[1] * .36, .010), top), ("Huruf nama", (0, -half[1] * .22, .020), (half[0] * .62, half[1] * .12, .004), (.18, .18, .20)), ("Jepit nama", (0, half[1] * 1.15, .01), (.05, .05, .025), (.55, .56, .58))): v, f = block(c, h, 7, 16, 8); b.solid(nm, v @ Q + o, f, w[0], col, .5)


def celemek(b, r, S, colour, low, women=False, pen=False):
    """The apron: bib, two pockets, our own small mark. Returns the piece and its field."""
    c = np.array(colour); waist = b.waist + (.25 if women else .15); py = b.hip - .28; top = b.shoulder - (.72 if women else .85); mark = stamp("ENAK!", (.60, top - .30), .11)

    def pocket(P, N, a, h):
        x, y = P[..., 0], P[..., 1]; front = P[..., 2] > .2
        for sx in (-1, 1): e = np.maximum(np.abs(x - sx * .82) - .42, np.abs(y - py) - .46); inn = (e < 0) & front; h = h + .018 * inn - .014 * bump(e, .014) * front - .010 * bump(y - py - .34, .010) * inn; a = np.where((np.abs(e + .06) < .010)[..., None] & front[..., None], a * 1.35, a)
        q = np.maximum(np.abs(x - .60) - .27, np.abs(y - top + .30) - .10) < 0; a = np.where((q & front)[..., None], (.86, .42, .16) if women else c * 1.5 + .06, a); return mix(a, (.96, .94, .90), mark(x, y) * front), h
    ap, F, _ = apron(b, r, S, c, top, low, waist, bib=.90 if women else .98, wide=.03 if women else .12, paint=pocket)
    if pen: pos, _, w = b.drop(np.array([[-.66, py + .46, 4.]]), Z[None], [ap], 4); o = pos[0] + [0, 0, .05]; b.solid("Pulpen", *tube(np.array([o - [0, .22, 0], o + [0, .16, 0], o + [0, .20, 0]]), np.array([.035, .035, .015]), 8), w[0], (.10, .25, .60), .3)
    return ap, F, waist


def penjual(b, kind):
    hem = b.crotch + .3; r = tall_room(b, b.ground + 4, 6.0, .085, 2.9); white, grey = np.array([.86, .86, .87]), np.array([.36, .38, .43]); navy = np.array([.065, .105, .205])
    S = shirt_field(b, r, .10, [(0, .08), (.5, .10), (1, .12), (1.6, .12), (1.9, .08), (2.2, .07)], [(hem - 1, .24), (b.hip, .18), (b.waist, .15), (b.shoulder - .6, .10)], folds=.045, loose=.6, square=2.2); S = drape(b, r, S); jeans = ladies_jeans(b, (.150, .205, .300) if kind == 0 else (.075, .090, .125), b.waist - .2, (r, S, hem))

    def stripes(P, N, low):
        _, v = along(b, P); k = ease(np.sin(v * 2 * np.pi / .25), .25, .45); return mix(white * np.ones(P.shape), grey, k), cloth_height(P, N, b, 95) - .010 * armhole(b, P, 1.6) - .010 * arm_line(b, P, 1.86, .03)
    top = blouse(b, r, S, hem, stripes, name="Shirt", size=2048, tris=10000); ap, F, waist = celemek(b, r, S, (.150, .155, .170), b.knee + .25, True, pen=kind == 1); G = np.minimum(S, F)
    nz = b.at["Neck"][2]; ring = lambda p: p[..., 1] - (b.shoulder - .42 + .30 * ease(np.abs(p[..., 0]), 0, 1.3)); hijab(b, r, S, tuple(navy), lambda p: np.minimum(np.where(p[..., 2] > nz, ring(p), ring(p) + .45), 1.62 - np.abs(p[..., 0])), folds=1.15, tris=11000); plat(b, [ap], (-.34, b.shoulder - 1.28)); canvas_shoes(b, (.085, .085, .095)) if kind == 0 else trainers(b, (.070, .085, .130), (.86, .86, .85))
    if kind == 0:
        waist_bag(b, r, G, [ap], (.115, .115, .125), .85, waist - .08, (.44, .29, .16), (1.3, 1.3)); y = np.array([-.62, -.60, .30, .46, .48]); o = np.array([-.26, .10, .05]); T = lambda q: tube(np.array([[0, v, 0] for v, _ in q]) + o, np.array([w for _, w in q]), 24)
        dome = [(.47, .30), (.52, .305), (.55, .29), (.66, .22), (.72, .10), (.725, .02)]; straw = tube(np.array([[.02, -.35, .02], [.05, .70, .05], [.08, 1.12, .07]]) + o, .032, 9)
        carried(b, "Left", [("Kopi", *T([(-.62, .02), (-.61, .205), (.20, .262), (.205, .02)]), (.40, .235, .125), .15), ("Susu", *T([(.205, .02), (.21, .264), (.33, .274), (.335, .02)]), (.72, .55, .40), .2), ("Gelas plastik", *T([(.335, .02), (.34, .276), (.47, .290), (.475, .02)]), (.84, .87, .88), .08), ("Tutup gelas", *T(dome), (.90, .92, .93), .08), ("Sedotan", *straw, (.10, .10, .11), .4), ("Cap gelas", *T([(-.20, .234), (-.195, .240), (.02, .256), (.025, .250)]), (.90, .86, .78), .7)])
    else: papan(b, (.44, .58), clip=False, board=(.62, .53, .42))
    return gloves(b, (.055, .055, .062), 1.90)


@outfit
def penjual_kopi(b): return penjual(b, 0)


@outfit
def penjual_catat(b): return penjual(b, 1)


def kru(b, colour, kain):
    hem = b.hip - .15; r = tall_room(b, b.ground + 4, 6.0, .085, 3.0); T = shirt_field(b, r, .08, [(0, .07), (.4, .10), (.8, .15), (1.2, .17)], [(hem - 1, .15), (b.hip, .14), (b.waist, .13), (b.shoulder - .5, .10)], folds=.05, loose=.7)
    trousers(b, (.110, .125, .160), [(0, .05), (.5, .08), (1, .11), (1.4, .12), (1.8, .14), (2, .14)], .30, b.waist - .25, paint=worn_denim(b, .22), under=(r, T, hem + .1), break_=.03); plain_tee(b, r, T, (.085, .087, .092), hem, size=1024); ap, F, waist = celemek(b, r, T, colour, b.knee + .35); plat(b, [ap], (-.10, b.shoulder - 1.42)); canvas_shoes(b, (.085, .085, .090)); ball_cap(b, (.105, .115, .145), back=True)
    if kain:                                                 # a cloth over the apron's string
        x = np.linspace(.50, 1.24, 7); y = np.linspace(waist + .06, waist - 1.25, 14); g = np.stack(np.meshgrid(x, y), 2).reshape(-1, 2); pos, nn, w = b.drop(np.c_[g, 0 * g[:, 0] + 4], np.tile(Z, (len(g), 1)), [ap], 4); ok = ~np.isnan(pos[:, 0]); assert ok.all(); p = pos + nn * (.05 + .028 * np.cos(g[:, :1] * 21)); f = np.array([q for i in range(13) for j in range(6) for a in [i * 7 + j] for q in ((a, a + 7, a + 1), (a + 1, a + 7, a + 8))]); b.solid("Serbet", np.vstack([p, p - nn * .03]), np.vstack([f, f[:, ::-1] + len(p)]), np.vstack([w, w]), (.88, .87, .84), .95)
    steel = (.66, .67, .69); o = np.array([-.13, 0, 0]); d = unit(np.array([0, -.55, .83])); arms = []
    for s in (-1, 1): k = np.linspace(0, 1, 12); q = o + np.outer(k * 1.95 - .55, d) + np.outer(s * (.03 + .20 * np.sin(k * np.pi * .62)), X); arms += [tube(q, np.r_[np.full(9, .055), .10, .115, .06], 8, .35, np.tile(X, (12, 1)))]
    carried(b, "Right", [("Penjepit", *join(*arms), steel, .28), ("Engsel", *tube(np.array([o - d * .62, o - d * .50]), .07, 12), (.10, .10, .11), .5)])


@outfit
def kru_marun(b): kru(b, (.270, .055, .080), False)


@outfit
def kru_merah(b): kru(b, (.590, .070, .060), True)
