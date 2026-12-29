"""Two people who make videos: one explains sums, one plays games. Faces and names are our own."""
import numpy as np
from tailor import ease, join, tube, unit, waves
from wear import (SLACKS, Y, Z, arm_line, armhole, block, blouse, bump, canvas_shoes, cloth_height, outfit, shirt_collar, shirt_field, trousers, wristwatch)
from wear_dinas import carried, lean, mix
from wear_keluarga import open_shirt, worn_denim
from wear_more import school_bag, tall_room
from wear_perempuan import trainers
from wear_tokoh import phone, plain_tee


def jumper(b, colour, hem, r, S, seed=5, cuff=1.94, neck=.10):
    """A cotton sweatshirt with ribbed neck, cuffs and hem. Returns its piece."""
    c = np.array(colour); crew = lambda p: b.neck + neck + .10 - .32 * ease(p[..., 2], -.3, .9) - p[..., 1]

    def paint(P, N, low):
        h = cloth_height(P, N, b, seed) - .012 * armhole(b, P, 1.72); a = c * (1 + .05 * waves(P, (.5,) * 3, seed + 1))[..., None]; turn = np.arctan2(P[..., 0], P[..., 2]); rib = np.sin(turn * 90); k = low(P) < .34; h = h + .010 * rib * k - .018 * bump(low(P) - .34, .016); q = crew(P); m = q < .20; h = h + .010 * np.sin(turn * 60) * m - .016 * bump(q - .20, .014)
        for s in ("Left", "Right"):
            t, d = b.arm(P, s); on = (np.sign(P[..., 0]) == (1 if s == "Left" else -1)) & (d < 1.4) & (t > cuff - .20); h = h + .010 * on * np.sin(np.arctan2(P[..., 1] - b.at[s + "Hand"][1], P[..., 2] - b.at[s + "Hand"][2]) * 40)
        h = h - .014 * arm_line(b, P, cuff - .20, .02); return a * np.where(k | m, .90, 1.)[..., None], h
    return blouse(b, r, S, hem, paint, top=crew, name="Shirt", curve_=0, size=2048, tris=11000, cuff=cuff)


@outfit
def pintar(b):
    """Maths explainer: black sweatshirt, charcoal trousers, light trainers, khaki backpack, a watch, a notebook and a calculator held at the side."""
    hem = b.hip + .12; r = tall_room(b, hem - .8, 6., .085, 3.0); black = np.array([.090, .092, .100])
    S = shirt_field(b, r, .10, [(0, .09), (.5, .12), (1, .15), (1.6, .16), (1.86, .10), (2.2, .08)], [(hem - 1, .12), (hem, .10), (b.hip + .35, .16), (b.waist, .15), (b.shoulder - .5, .11)], folds=.055, loose=.8, square=2.3)
    trousers(b, (.150, .155, .170), SLACKS, .34, b.waist - .15, under=(r, S, hem), crease=.0, folds=.03, break_=.03); shirt = jumper(b, black, hem, r, S)
    school_bag(b, shirt, r, S, (.42, .365, .275), (1.12, 1.42, .56), 1.22); wristwatch(b, "Left", (.05, .05, .055)); trainers(b, (.80, .79, .76), (.90, .89, .86), mark=(.50, .49, .47))
    o = np.array([-.18, .62, -.28]); v, f = block((0, 0, 0), (.075, 1.12, .82), 9); w, g = block((-.005, 0, .02), (.060, 1.14, .83), 9); wire = [tube(np.stack([.10 * np.cos(q), 0 * q - 1.0 + .154 * i, -.82 + .10 * np.sin(q)], 1), .017, 5, 1, np.tile(Y, (12, 1)), closed=True) for i in range(14) for q in [np.linspace(0, 2 * np.pi, 12, endpoint=False)]]; s, h = join(*wire)
    c, d = block((.125, .30, .16), (.045, .62, .33), 7); e, i = block((.170, .68, .16), (.010, .13, .25), 7); keys = [block((.176, .42 - .115 * j, .16 + (k - 2) * .115), (.016, .038, .042), 4, 8, 5) for j in range(6) for k in range(5)]; dark, red = join(*[q for n, q in enumerate(keys) if n not in (0, 14, 19)]), join(*[keys[n] for n in (0, 14, 19)]); lines = join(*[block((.077, -.55 - .12 * j, -.10), (.002, .013, .50 - .08 * (j % 2)), 6, 8, 4) for j in range(4)])
    L = lambda q: lean(q, 8) + o; carried(b, "Left", [("Buku", L(v), f, (.62, .58, .50), .85), ("Kertas buku", L(w), g, (.92, .90, .84), .9), ("Kawat buku", L(s), h, (.55, .56, .58), .35), ("Judul buku", L(lines[0]), lines[1], (.28, .27, .26), .9), ("Kalkulator", L(c), d, (.085, .095, .115), .45), ("Layar kalkulator", L(e), i, (.50, .60, .50), .2), ("Tombol", L(dark[0]), dark[1], (.42, .44, .48), .5), ("Tombol merah", L(red[0]), red[1], (.72, .25, .16), .5)])


def headset(b, r, S, colour=(.055, .058, .066)):
    """Big headphones hung round the neck, their microphone in front."""
    n = b.at["Neck"]; y0 = b.neck - .02; a = np.linspace(-2.05, 2.05, 48); k = (1 + np.cos(a)) / 2; g = np.stack([(1.02 - .10 * (1 - k)) * np.sin(a), y0 + .30 * k ** .8 - .34 * (1 - k), n[2] - .86 * np.cos(a) + .10], 1); w = b.bone(Spine2=.75, Neck=.25)
    from wear import clear
    g = clear(r, S, g, .12); v, f = tube(g, np.where(k > .55, .115, .07), 10, .5); b.solid("Headset", v, f, w, colour, .5); b.solid("Bantalan headset", *tube(g[15:33] - [0, .06, 0], .085, 10, .7), w, (.11, .115, .125), .85)
    for s, i in ((1, -1), (-1, 0)):
        c, ax = g[i], unit(np.array([s * .55, .35, .85])); c = c + [0, -.12, .04]; b.solid("Cangkang" + "LR"[s < 0], *tube(np.array([c - ax * .02, c + ax * .10, c + ax * .20, c + ax * .24]), np.array([.36, .37, .31, .12]), 24), w, colour, .4); b.solid("Busa" + "LR"[s < 0], *tube(np.array([c - ax * .14, c - ax * .10, c - ax * .02]), np.array([.27, .34, .35]), 24), w, (.10, .10, .11), .95); b.solid("Garis" + "LR"[s < 0], *tube(np.array([c + ax * .195, c + ax * .215]), .235, 24), w, (.12, .55, .62), .35)
        if s > 0: m = np.array([c + [.05, -.25, .16], c + [-.10, -.44, .30], c + [-.36, -.52, .36], c + [-.62, -.50, .36]]); b.solid("Mik", *tube(m, .024, 8), w, colour, .5); b.solid("Busa mik", *tube(np.array([m[-1] + [.05, 0, 0], m[-1] - [.02, 0, 0], m[-1] - [.14, 0, 0], m[-1] - [.18, 0, 0]]), np.array([.03, .065, .065, .02]), 12), w, (.04, .04, .045), .95)


def gamepad():
    """Our own pad, flat in x and z, its grips towards -y: parts (vertices, faces, colour, roughness)."""
    body = [block((0, .06, 0), (.15, .30, .62), 3.4, 32, 14)]; grips = [tube(np.array([[0, .12, s * .50], [0, -.18, s * .62], [-.02, -.52, s * .70], [-.03, -.66, s * .70]]), np.array([.19, .185, .15, .06]), 16) for s in (1, -1)]; sticks = [tube(np.array([[.12, -.06, s * .25], [.22, -.06, s * .25], [.225, -.06, s * .25], [.27, -.06, s * .25]]), np.array([.055, .05, .105, .095]), 18) for s in (1, -1)]
    pad = [block((.150, .13, -.46), (.022, .125, .042), 5, 10, 6), block((.150, .13, -.46), (.022, .042, .125), 5, 10, 6)]; T = np.linspace(0, 2 * np.pi, 5)[:4]; but = [tube(np.array([[.14, .13 + .095 * np.sin(t), .46 + .095 * np.cos(t)], [.178, .13 + .095 * np.sin(t), .46 + .095 * np.cos(t)]]), .042, 12) for t in T]; mid = [block((.150, .20, 0), (.012, .115, .22), 7, 12, 6)]; top = [block((-.02, .36, s * .42), (.08, .05, .14), 4, 14, 8) for s in (1, -1)]
    return [("Gamepad", *join(*body, *grips), (.075, .080, .092), .45), ("Tuas", *join(*sticks, *pad, *top), (.16, .165, .18), .6), ("Panel sentuh", *mid[0], (.035, .038, .045), .25), ("Tombol A", *join(but[0], but[2]), (.80, .34, .22), .4), ("Tombol B", *join(but[1], but[3]), (.20, .60, .62), .4)]


@outfit
def pemain(b):
    """Game streamer: blue denim shirt open over a black tee, sleeves rolled, dark jeans, canvas shoes, headphones round the neck, a game pad in the hand."""
    blue = np.array([.175, .300, .465]); hem = b.crotch + .22; r = tall_room(b, hem - .6, 6.2, .085); T = shirt_field(b, r, .07, [(0, .05), (.5, .05), (1, .05)], [(hem - 1, .11), (b.hip, .11), (b.waist, .10), (b.shoulder - .5, .07)], folds=.03, loose=.5)
    trousers(b, (.115, .130, .170), [(0, .05), (.5, .08), (1, .11), (1.4, .12), (1.8, .14), (2, .14)], .30, b.waist - .25, paint=worn_denim(b, .30), under=(r, T, hem + .15), break_=.03); plain_tee(b, r, T, (.080, .082, .088), hem + .12, tris=6000, size=1024, cut=.5); gap = lambda y: np.interp(y, [hem, b.waist, b.shoulder - .8, b.neck + .2], [.62, .54, .50, .56])

    def denim(P, N, a, h):
        a = a * (1 + .10 * waves(P, (.7, .5, .7), 91) + .05 * waves(P, (3, 1.4, 3), 92))[..., None]
        for s in ("Left", "Right"):
            t, d = b.arm(P, s); on = (np.sign(P[..., 0]) == (1 if s == "Left" else -1)) & (d < 1.6); k = on * ease(t, .86, .88); a = mix(a, np.array([.42, .53, .66]), .75 * k); h = h + .035 * k - .02 * bump(t - 1.00, .012) * on
        seam = np.minimum(np.abs(P[..., 1] - b.shoulder + .62) + 9 * (N[..., 2] > 0), 9); return mix(a, np.array([.62, .52, .34]), .5 * bump(seam, .010)), h
    shirt, S = open_shirt(b, r, blue, hem, T, denim, gap, sleeve=1.12); shirt_collar(b, r, S, blue * 1.02, .30, tip=.34)
    headset(b, r, np.minimum(S, r.d - .05) - .05); canvas_shoes(b, (.255, .245, .225)); phone(b); turn = np.array([[1, 0, 0], [0, .82, .57], [0, -.57, .82]])
    carried(b, "Left", [(n, v @ turn + [-.24, -.16, .30], f, c, q) for n, v, f, c, q in gamepad()])
