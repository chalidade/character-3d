"""People of the underworld and thieves, for the story: thugs, bookmakers, a boss and his right hand, robbers, pickpockets, burglars."""
import numpy as np
from tailor import Piece, ease, join, tube, unit, waves
from wear import (SLACKS, X, Y, Z, arm_line, armhole, ball_cap, belt, block, blouse, bump, button, canvas_shoes, cloth_height, glasses, kemeja, neck_chain, necktie, outfit, rider_jacket, sash, sandals, shirt_collar, shirt_field, shoes, sleeve_end, tattoo, trousers, wristwatch)
from wear_dinas import beanie, carried, gaiter, mix
from wear_keluarga import finger_ring, last, open_shirt, worn_denim
from wear_kreator import jumper
from wear_lemari import bag_on, gloves as half_gloves, waist_bag
from wear_more import cargo_paint, held, tall_room
from wear_perempuan import bracelet, drape, fringe, ladies_jeans, long_hair, trainers
from wear_seram import gloves, head_size, hood
from wear_stand import papan
from wear_tokoh import along, checks, notes, phone, plain_tee
from wear_warga import GOLD, on_belt

JEANS = [(0, .05), (.5, .08), (1, .12), (1.4, .13), (1.8, .15), (2, .15)]
DOWN = unit(np.array([0, -.62, .78]))                                                                   # the way a thing in a hanging fist points


def sulur(u, v, ground, dark, light, size=1.02):
    """Big flowers and tendrils of our own on a cloth of one colour."""
    ground, dark, light = (np.asarray(q, float) for q in (ground, dark, light)); row = np.floor(v / size); a, c = ((u / size + .5 * (row % 2)) % 1 - .5) * size, (v / size % 1 - .5) * size; r, t = np.hypot(a, c), np.arctan2(c, a)
    col = ground * (1 + .10 * np.sin(u * 3.1 + 2 * np.sin(v * 2.3)))[..., None]; vine = np.abs(np.sin(u * 3.08 + 1.6 * np.sin(v * 3.08)) - .75 * np.sin(v * 1.54)) < .10; col = np.where(vine[..., None], dark, col); p = np.abs(np.cos(2.5 * t)) ** .6; f = r < .15 + .15 * p; e = r < .185 + .16 * p; col = np.where(e[..., None], dark, col); col = np.where(f[..., None], light, col); col = np.where((f & (np.abs(np.sin(5 * t)) < .22) & (r > .09))[..., None], ground, col); col = np.where((r < .07)[..., None], dark, col)
    a2, c2 = ((a / size + 1) % 1 - .5) * size, ((c / size + 1) % 1 - .5) * size; leaf = np.abs(np.abs(c2) - .12 - .6 * a2 ** 2) < .07 * np.clip(1 - (a2 / .28) ** 2, 0, 1); return np.where((leaf & ~e)[..., None], light * .8 + ground * .2, col)


def jins(b, colour, under, fade=.30, paint=None): return trousers(b, colour, JEANS, .28, b.waist - .25, paint=paint or worn_denim(b, fade), under=under, break_=.03)


def batang(b, side, rows, colour, name, rough=.7, flat=1., at=(-.13, 0, 0)):
    """A long thing in a hanging fist. rows: (distance from the hand towards its tip, radius)."""
    q = np.array(at) + np.outer([d for d, _ in rows], DOWN); return (name, *tube(q, np.array([w for _, w in rows]), 14, flat, np.tile(X, (len(rows), 1))), colour, rough)


def kulit(colour, seed=5):
    """Paint of a leather jacket: creases, worn edges, a yoke."""
    c = np.array(colour)
    def marks(P, N, a, h, on, along_, trunk, front):
        w = waves(P, (.45, .22, .45), seed); a = c * (1 + .10 * w + .35 * np.clip(waves(P, (1.6,) * 3, seed + 1) - .8, 0, 1))[..., None]; return a, h + .012 * w - .012 * bump(P[..., 1] - 6.0, .014) * trunk * 0
    return marks


def jaket(b, colour, inner, legs_, lebar=(.42, .46, .50, .60), marks=None, collar=.32, tee=True):
    """A jacket worn open over a plain shirt. Returns the piece, the room and its field."""
    sh, keep = b.shoulder, []
    def legs(r, J, hem):
        S = shirt_field(b, r, .07, [(0, .05), (.5, .05), (1, .05)], [(hem - 1, .10), (b.hip, .10), (b.waist, .10), (sh - .5, .07)], folds=.03, loose=.5); S = np.maximum(S, J + .13); keep.append(S); legs_((r, S, hem + .05)); plain_tee(b, r, S, inner, hem - .10, tris=6000, size=1024, cut=.5)
    split = lambda p: np.maximum(np.abs(p[..., 0]) - np.interp(p[..., 1], [b.hip - .3, b.waist, sh - .8, b.neck + .2], lebar), np.where(p[..., 2] > .2, -9, 9)); J, r, F = rider_jacket(b, colour, marks or kulit(colour), lambda p: b.neck + .30 - .52 * ease(p[..., 2], -.4, .9) - p[..., 1], split, legs)
    if collar: shirt_collar(b, r, F, np.array(colour) * 1.05, collar, tip=.32)
    return J, r, F


def bot(b, colour, sole=(.035, .033, .032), top=1.45):
    def paint(P, N, c, h, t): q = P[..., 1] - t.low; u = t.u(P); lace = (np.abs(np.sin(q * 26)) > .93) * (u > .42) * (q > .45) * (q < top + .05); return mix(c, np.array(colour) * 1.7, .8 * lace), h + .012 * lace - .012 * bump(u - .74 + .05 * q, .015)
    shoes(b, colour, sole, top=top, low=1.1, mouth=.58, round_=.13, paint=paint, thick=.18, rough=.6)


def pantofel(b, colour): shoes(b, colour, (.05, .045, .04), top=.72, low=.44, mouth=.42, rough=.30, paint=lambda P, N, c, h, t: (c, h - .014 * bump(t.u(P) - .74, .014)))


# --- the underworld -----------------------------------------------------------------------------------------------------------------------
@outfit
def preman_jalanan(b):
    """Street thug: a brown flowered shirt open over a cream vest, tattoos, a gold chain, a waist bag, dark jeans, sandals, a bat."""
    hem = b.crotch + .15; r = tall_room(b, hem - .5, 6.2, .085); T = shirt_field(b, r, .07, [(0, .05), (.5, .05), (1, .05)], [(hem - 1, .11), (b.hip, .11), (b.waist, .10), (b.shoulder - .5, .06)], folds=.03, loose=.45); jins(b, (.120, .125, .150), (r, T, hem + .15))
    vest = plain_tee(b, r, T, (.80, .76, .67), hem + .12, crew=lambda p: b.neck - .16 - .50 * ease(p[..., 2], -.3, .9) + .28 * np.minimum(np.abs(p[..., 0]) / .8, 1) ** 2 - p[..., 1], tris=6000, size=1024, cut=.5); gap = lambda y: np.interp(y, [hem, b.waist, b.shoulder - .8, b.neck + .2], [.80, .72, .62, .62]); C = ((.40, .235, .120), (.16, .085, .045), (.66, .46, .25))
    shirt, S = open_shirt(b, r, C[0], hem, T, lambda P, N, a, h: (sulur(*along(b, P), *C), h), gap, sleeve=.86); shirt_collar(b, r, S, C[0], .40, tip=.34, paint=lambda P, N: sulur(P[..., 0] + .3, P[..., 1] - P[..., 2] * .5, *C)); neck_chain(b, r, r.d - .05, GOLD, back=.42, front=-.10, thick=.034, drop=.34)
    waist_bag(b, r, np.minimum(S, T) - .02, [shirt, vest], (.135, .110, .085), .30, b.waist - .15, (.52, .30, .17), (1.3, 1.3)); tattoo(b); sandals(b, (.25, .145, .085), (.09, .07, .06)); bracelet(b, "Right", GOLD)
    carried(b, "Left", [batang(b, "Left", [(-.42, .02), (-.41, .10), (-.34, .10), (-.30, .062), (.5, .070), (1.2, .115), (1.9, .150), (2.45, .155), (2.58, .13), (2.63, .03)], (.62, .42, .22), "Tongkat", .55), batang(b, "Left", [(-.28, .02), (-.27, .072), (.30, .080), (.31, .02)], (.12, .10, .09), "Lilitan", .9)])


@outfit
def preman_penagih(b):
    """Debt collector: black leather jacket, grey tee, blue jeans, a belt with a brass buckle, sunglasses, gloves, boots."""
    black = (.055, .054, .058); J, r, F = jaket(b, black, (.17, .17, .18), lambda u: jins(b, (.150, .205, .300), u, .36), lebar=(.34, .38, .46, .60)); J.rough = .42; glasses(b, wide=.34, tall=.25, drop=.08); half_gloves(b, black, (.14, .14, .15)); bot(b, (.075, .062, .055)); neck_chain(b, r, r.d - .05, (.70, .70, .72), drop=.10); v, f = block((0, 0, 0), (.24, .17, .035), 5); pos, _, w = b.drop(np.array([[0, b.waist - .38, 4.]]), Z[None], [last(b, "Tee"), last(b, "Trousers")], 4); b.solid("Gesper", v + pos[0] + [0, 0, .06], f, w[0], (.66, .47, .18), .3)


def kemeja_batik(b, C, bottom, sleeve, neck_v, cuff=False):
    r = tall_room(b, bottom - .6, 6.2, .085)
    def dye(P, N, a, h):
        keep = np.abs(a - np.array([.13, .09, .06])).sum(-1) < 1e-6; q = sulur(*along(b, P), *C)
        if cuff:
            for s in ("Left", "Right"): t, d = b.arm(P, s); k = ease(t, sleeve - .24, sleeve - .22) * (d < 1.6) * (np.sign(P[..., 0]) == (1 if s == "Left" else -1)); q = mix(q, np.array(C[0]) * .85, k); h = h + .035 * k - .02 * bump(t - sleeve + .10, .012) * (d < 1.6)
        return np.where(keep[..., None], a, q), h
    shirt, S = kemeja(b, r, C[0], bottom, sleeve=sleeve, extra=dye, buttons=(.13, .09, .06), pockets=(), neck_v=neck_v, collar_=False, loose=.7); shirt_collar(b, r, S, C[0], neck_v, tip=.34, paint=lambda P, N: sulur(P[..., 0] + .3, P[..., 1] - P[..., 2] * .5, *C)); return shirt, S, r


@outfit
def bandar_judi(b):
    """Gambling boss: a golden brown batik shirt with rolled sleeves, sunglasses hung in the collar, a gold watch and rings, grey trousers, a phone."""
    hem = b.crotch + .15; shirt, S, r = kemeja_batik(b, ((.500, .300, .115), (.220, .115, .045), (.760, .550, .260)), hem, 1.12, .62, True); trousers(b, (.235, .225, .220), SLACKS, .30, b.waist - .2, crease=.014, under=(r, S, hem + .05)); wristwatch(b, "Left", GOLD); neck_chain(b, r, r.d - .05, GOLD, back=.42, front=-.10, thick=.026, drop=.16)
    finger_ring(b, "Left", "Ring", GOLD, (.35, .07, .08)); finger_ring(b, "Right", "Middle", GOLD); pos, nn, w = b.drop(np.array([[.10, b.shoulder - 1.0, 4.]]), Z[None], [shirt], 4); o = pos[0] + [0, 0, .10]
    v, f = join(*[block((0, s * .24, 0), (.15, .20, .03), 2.8, 20, 8) for s in (-1, 1)], block((-.05, 0, 0), (.03, .09, .03), 4), tube(np.array([[.12, .40, 0], [.10, .44, -.05], [-.02, .46, -.10]]), .022, 6)); b.solid("Kacamata gantung", v + o, f, w[0], (.03, .028, .03), .15); pantofel(b, (.21, .125, .08)); phone(b); notes(b)


@outfit
def bandar_togel(b):
    """Lottery bookmaker: a grey brown patterned shirt, a waist bag, gold bracelets, dark trousers, a notepad."""
    hem = b.crotch + .20; shirt, S, r = kemeja_batik(b, ((.300, .225, .175), (.155, .110, .085), (.480, .370, .290)), hem, .86, .45); trousers(b, (.110, .105, .105), SLACKS, .30, b.waist - .2, crease=.012, under=(r, S, hem + .05)); waist_bag(b, r, S - .02, [shirt], (.12, .10, .085), .55, b.waist - .10, (.50, .30, .17), (1.3, 1.3)); [bracelet(b, s, GOLD) for s in ("Left", "Right")]; neck_chain(b, r, r.d - .05, GOLD, back=.42, front=-.10, thick=.022, drop=.10); pantofel(b, (.16, .10, .07)); papan(b, (.42, .56), clip=False, board=(.60, .50, .38))


def celana(b, P):
    """How far round the leg, or round the hips above it, so that stripes run straight down."""
    u = 1.45 * np.arctan2(P[..., 0], P[..., 2] - .05)
    for s in ("Left", "Right"):
        q = np.array([b.at[s + n] for n in ("Foot", "Leg", "UpLeg")]); c = [np.interp(P[..., 1], q[:, 1], q[:, i]) for i in (0, 2)]
        u = np.where((P[..., 1] < b.crotch) & (np.sign(P[..., 0]) == np.sign(q[0, 0])), .88 * np.arctan2(P[..., 0] - c[0], P[..., 2] - c[1]), u)
    return u


def jas(b, colour, hem, one, stripe=None, vest=False, wide_=1., over=.0):
    """A tailored coat with lapels over a white shirt. one: height of its button. Returns coat, room, fields of coat and shirt."""
    c = np.array(colour); r = b.room([-6, hem - .5, -2.7], [6, b.base[b.used][:, 1].max() + .6, 3.0], .085); long_ = hem < b.crotch - .5; nz = b.at["Neck"][2]
    U = shirt_field(b, r, .085, [(0, .05), (1, .05)], [(b.hip, .08), (b.waist, .07), (b.shoulder - .6, .055)], folds=.012, loose=.3, neck=.03, shoulder=.03); W = [(hem - 1, .46), (hem, .42), (b.hip, .24), (b.waist, .18), (b.shoulder - .6, .14)] if long_ else [(hem - 1, .28), (hem, .25), (b.hip, .21), (b.waist, .17), (b.shoulder - .6, .14)]
    J = shirt_field(b, r, .13, [(0, .10), (.5, .12), (1, .14), (1.6, .15), (2, .14), (2.3, .15)], W, folds=.03, slouch=.03, loose=.45, neck=.08, shoulder=.13, square=2.3); J = J - over; trousers(b, c * .97, SLACKS, .30, b.waist, crease=.016, under=(r, J, hem + .05), paint=stripe and (lambda P, N, a, h: (stripe(a, celana(b, P), 1.), h)))
    b.add("Blouse", r, U, 2600, lambda P, N: (np.array([.88, .88, .89]) * np.ones(P.shape), .5 * cloth_height(P, N, b, 211) + .008 * (np.abs(P[..., 0]) < .12) - .010 * bump(np.abs(P[..., 0]) - .12, .012)), [lambda p: b.neck - .02 - p[..., 1], lambda p: p[..., 1] - b.waist + .3, lambda p: np.interp(p[..., 1], [b.shoulder - .5, b.shoulder], [.92, 1.10]) - np.abs(p[..., 0]), lambda p: p[..., 2] - .15], size=512, hide=.05, calm=4)
    if vest:
        vv = lambda p: np.abs(p[..., 0]) - np.interp(p[..., 1], [b.shoulder - 1.75, b.shoulder - .4, b.neck], [0, .50, .60]) + np.maximum(b.shoulder - 1.75 - p[..., 1], 0)
        def wool_(P, N):
            a = c * 1.06 * np.ones(P.shape); a = stripe(a, P[..., 0], 1.) if stripe else a; h = -.012 * bump(P[..., 0] - .10, .012) - .012 * bump(vv(P) - .10, .012)
            for i in range(5): m, k, _ = button(P, (.0, b.shoulder - 1.95 - .36 * i), .05); a[m] = c * .4; h = np.where(m, h + k, h)
            return a, h
        b.add("Rompi", r, U - .07, 3600, wool_, [vv, lambda p: p[..., 1] - b.waist + .15 - .25 * np.abs(p[..., 0]) + .0, lambda p: 1.35 - np.abs(p[..., 0]), lambda p: p[..., 2] - .10, lambda p: b.neck - p[..., 1]], size=1024, hide=None, calm=4)
    open_ = lambda y: np.interp(y, [one, b.shoulder - .4, b.neck + .1], [.0 if not long_ else .30, .56, .92]); front_ = lambda p: 6 * np.maximum(.05 - p[..., 2], 0); vee = lambda p: np.abs(p[..., 0]) - open_(p[..., 1]) + (np.maximum(one - p[..., 1], 0) if not long_ else 0) + front_(p); cut = lambda p: np.abs(p[..., 0]) - (.55 if not long_ else .85) * ease(one - .12 - p[..., 1], 0, 1.7) ** 1.5 + np.maximum(p[..., 1] - one + .12, 0) + front_(p); low = lambda p: p[..., 1] - hem - .06 * ease(np.abs(p[..., 0]), 1.0, 1.7)

    def wool(P, N):
        x, y = P[..., 0], P[..., 1]; front = N[..., 2] > .1; h = .7 * cloth_height(P, N, b, 221) - .012 * armhole(b, P, 1.72) - .010 * bump(low(P) - .12, .013) - .012 * bump(x, .012) * ~front; a = c * np.ones(P.shape); u, _ = along(b, P); a = stripe(a, u, 1.) if stripe else a
        e = np.maximum(np.abs(np.abs(x) - 1.02) - .42, np.abs(y - b.hip - .42 + .06 * (np.abs(x) - 1.0)) - .10); h += front * (.018 * (e < 0) - .018 * bump(e, .014)); chest = np.maximum(np.abs(x - .98) - .30, np.abs(y - b.shoulder + 1.32 - .1 * (x - .98)) - .045); h += front * .014 * (chest < 0)
        for i in range(1 if not long_ else 3): m, k, _ = button(P, (.05 if not long_ else .42, one - .06 - .75 * i), .065); a[m] = c * .4; h = np.where(m, h + k, h)
        return a, h
    coat = b.add("Blazer", r, J, 17000, wool, [lambda p: b.neck + .10 - p[..., 1], low, vee, cut, sleeve_end(b, 1.98)], weigh=__import__("wear").skirted(b, .3 if not long_ else .6), size=2048, calm=8); wide = lambda y: np.interp(y, [one, one + .9, b.shoulder - .42, b.shoulder - .36, b.shoulder - .30, b.neck + .2], [.02, .40, .60, .36, .46, .30]) * wide_; lapel = lambda p: np.minimum.reduce([vee(p) + .02, open_(p[..., 1]) + wide(p[..., 1]) - np.abs(p[..., 0]), p[..., 1] - one, p[..., 2] - .05])
    b.add("Lapel", r, J - .055, 18000, lambda P, N: (stripe(c * .96 * np.ones(P.shape), P[..., 0] * .8 + P[..., 1] * .6, 1.) if stripe else c * 1.12 * np.ones(P.shape), -.008 * bump(lapel(P) - .05, .01)), [lapel, lambda p: b.neck - .10 - p[..., 1]], size=512, hide=None, thick=.03, turn=.05, smooth=1); return coat, r, J, U


@outfit
def bos_mafia(b):
    """The boss: a navy pinstriped suit with a waistcoat, white shirt, dark red tie, a white handkerchief, a watch chain, rings, a cigar."""
    navy = np.array([.050, .062, .105]); line = lambda a, u, k: mix(a, (.30, .33, .42), .55 * (np.abs((u / .22) % 1 - .5) < .035)); coat, r, J, U = jas(b, navy, b.crotch + .20, b.waist + .20, line, True); necktie(b, [last(b, "Blouse")], (.300, .045, .055), b.waist + .55, paint=(.42, .12, .10)); shirt_collar(b, r, U, (.88, .88, .89), .20, stand=.32, fall=.17, tip=.34, close=.10)
    pos, nn, w = b.drop(np.array([[.98, b.shoulder - 1.26, 4.]]), Z[None], [coat], 4); v, f = join(*[tube(np.array([[x, -.06, 0], [x * .9, .06, .02], [x * .7 + d, .17 - abs(d), .02]]), np.array([.075, .07, .012]), 8, .35) for x, d in ((-.13, -.03), (0, 0), (.13, .04))]); b.solid("Sapu tangan", v + pos[0] + [0, 0, .035], f, w[0], (.92, .91, .88), .8)
    t = np.linspace(0, 1, 18); g = np.stack([-.02 - .62 * t, b.shoulder - 2.68 - .26 * np.sin(np.pi * t), 0 * t + 4], 1); p, m, w = b.drop(g, np.tile(Z, (18, 1)), [last(b, "Rompi"), coat], 4); ok = ~np.isnan(p[:, 0]); b.solid("Rantai jam", *tube((p + m * .04)[ok], .022 * (1 + .4 * (np.arange(ok.sum()) % 2)), 6), np.repeat(w[ok], 6, 0), GOLD, .25)
    finger_ring(b, "Left", "Ring", GOLD, (.10, .22, .17)); finger_ring(b, "Right", "Middle", GOLD); pantofel(b, (.045, .042, .045)); from wear_more import smoke; smoke(b, [([(.34, .062), (-.36, .070)], (.27, .145, .075), .7), ([(.16, .073), (.08, .073)], (.62, .16, .10), .4), ([(-.36, .070), (-.44, .045)], (.62, .58, .54), .95)])


@outfit
def tangan_kanan(b):
    """The boss's right hand: a long black coat over a white shirt open at the neck, sunglasses, black gloves, a brown leather case."""
    coat, r, J, U = jas(b, (.050, .050, .056), b.knee - .15, b.waist + .30, wide_=1.15, over=.02); shirt_collar(b, r, U, (.88, .88, .89), .50, stand=.32, fall=.17, tip=.36); glasses(b, wide=.33, tall=.23, drop=.06, thick=.02); pantofel(b, (.04, .038, .04)); hide = np.array([.225, .115, .065]); o = np.array([-.13, 0, 0])
    v, f = block((0, -1.02, 0), (.21, .60, .92), 9, 28, 14); u, g = block((.03, -.74, 0), (.215, .34, .94), 9, 28, 12); a = np.linspace(0, np.pi, 14); h = tube(np.stack([0 * a, -.40 + .42 * np.sin(a) ** .6, .34 * np.cos(a)], 1), .055, 9); k = join(*[block((.24, -.98, z), (.030, .15, .075), 5) for z in (-.45, .45)]); s = join(*[block((.02, -1.02, z), (.222, .61, .045), 7) for z in (-.62, .62)])
    carried(b, "Left", [("Tas kantor", v + o, f, hide, .5), ("Tutup tas", u + o, g, hide * 1.18, .5), ("Pegangan tas", h[0] + o, h[1], hide * .7, .5), ("Kunci tas", k[0] + o, k[1], (.70, .53, .24), .3), ("Sabuk tas", s[0] + o, s[1], hide * .8, .5)]); b.ink = gloves(b, (.045, .043, .046), 1.80)


# --- thieves ------------------------------------------------------------------------------------------------------------------------------
def balaclava(b, colour):
    """A knitted mask over the whole head, open at the eyes and the mouth."""
    ch, top, zc, _ = head_size(b); H = top - ch; r = tall_room(b, b.neck - .7, 2.2, .055, 2.6); from scipy.ndimage import gaussian_filter
    d = gaussian_filter(np.minimum(r.skin, r.d), .10 / r.h); F = d - .075 - .06 * ease(r.x[..., 1], top - .6, top); ey = b.base[[3, 1069]].mean(0)[1]; c = np.array(colour); low = lambda p: p[..., 1] - (b.neck - .10 - .30 * ease(p[..., 2], -.1, 1.)); wide = lambda p: 1.25 - np.hypot(p[..., 0], p[..., 2] - b.at["Neck"][2] - .1) + 1.2 * ease(p[..., 1], b.neck, b.neck + .4)
    def eyes(p): e = (np.abs(p[..., 0] / .74) ** 3 + np.abs((p[..., 1] - ey - .03) / .27) ** 3) ** (1 / 3) - 1; return np.where(p[..., 2] > zc + .2, e * .30, 3)
    def knit(P, N): k = np.sin(np.arctan2(P[..., 0], P[..., 2] - zc) * 60); e = eyes(P); return c * (1 + .12 * k)[..., None] * (1 - .35 * bump(e - .03, .03))[..., None], .010 * k + .02 * bump(e - .04, .025)
    b.covered = lambda p: np.ones(len(p), bool)
    def weigh(v, *a): k = ease(v[:, 1], ch - .35, ch + .1)[:, None]; return b.bone(Head=1) * k + b.bone(Neck=.7, Spine2=.3) * (1 - k)
    return b.add("Masker", r, F, 7000, knit, [low, wide, eyes], weigh=weigh, size=1024, hide=.12, smooth=1, thick=.05, turn=.05, rough=.95)


@outfit
def perampok_topeng(b):
    """Masked robber: balaclava, an olive field jacket, cargo trousers, a sling, half gloves, boots, a machete."""
    olive, sling = (.165, .172, .115), (.12, .10, .075); sh = b.shoulder
    def marks(P, N, a, h, on, al, trunk, front):
        for s in (1, -1):
            from wear import flap_pocket
            h = flap_pocket(P, N, h, (s * 1.02, sh - 1.15), (.38, .40)); h = flap_pocket(P, N, h, (s * 1.05, b.hip + .62), (.42, .40))
        return a * (1 + .08 * waves(P, (.6,) * 3, 881))[..., None], h
    J, r, F = jaket(b, olive, (.075, .075, .080), lambda u: trousers(b, (.130, .128, .090), [(0, .06), (.5, .10), (1, .14), (1.4, .15), (1.8, .16), (2, .16)], .62, b.waist - .15, under=u, paint=cargo_paint(b)), marks=marks); balaclava(b, (.052, .052, .058)); sash(b, r, F, sling, (-1.05, sh + .55), (1.45, b.waist + .1), width=.10, name="Strap"); bag_on(b, [J], (1.05, b.waist + .40), (.14, .12, .09), (.50, .34, .17), (.36, .33, .28), tilt=-.35); half_gloves(b, (.10, .085, .07), (.17, .14, .11)); bot(b, (.19, .125, .080)); golok(b)


def golok(b):
    """A machete: a broad blade that curves up to its point, a wooden grip."""
    n = 26; t = np.linspace(0, 1, n); up = np.cross(X, DOWN); up = up if up[1] > 0 else -up; back = .10 + .10 * t ** 2; edge = -(.10 + .16 * np.sin(np.pi * np.clip(t, 0, .97) ** 1.25) ** .8) * (1 - ease(t, .90, 1.)) + back * ease(t, .90, 1.) * .8; o = np.array([-.13, 0, 0]); c = o + np.outer(.24 + 2.15 * t, DOWN); v = np.vstack([c + np.outer(back, up) + X * .014, c + np.outer(back, up) - X * .014, c + np.outer(edge, up)]); f = [q for i in range(n - 1) for a, d in ((0, 2 * n), (2 * n, n), (n, 0)) for q in ((a + i, a + i + 1, d + i), (d + i, a + i + 1, d + i + 1))]; f = np.array(f)
    m = v.mean(0); nrm = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f = f if ((v[f].mean(1) - m) * nrm)[:, 0].sum() > 0 else f[:, ::-1]; carried(b, "Left", [("Golok", v, f, (.60, .61, .63), .28), batang(b, "Left", [(-.36, .02), (-.35, .085), (-.10, .070), (.22, .078), (.23, .02)], (.30, .175, .10), "Gagang golok", .6), batang(b, "Left", [(.21, .02), (.215, .088), (.27, .088), (.275, .02)], (.55, .45, .25), "Cincin golok", .35)])


@outfit
def perampok_bandana(b):
    """Hooded robber: a worn brown leather jacket over a dark hood, a cloth over nose and chin, half gloves, black trousers, a crowbar."""
    hide, grey = (.120, .080, .058), np.array([.090, .092, .102]); J, r, F = jaket(b, hide, tuple(grey), lambda u: jins(b, (.075, .078, .090), u, .18), collar=0, lebar=(.36, .40, .46, .60)); J.rough = .5
    q = b.room([-2.4, b.shoulder - 1.4, -2.7], [2.4, b.base[b.used][:, 1].max() + .6, 3.0], .085); y = q.x[..., 1]; near = r.at(F, np.minimum(q.x, [9, b.neck + 1.0, 9]).reshape(-1, 3)).reshape(y.shape); G = np.where(y > b.neck + 1.0, 9., near)      # the jacket's own room ends below the crown
    hood(b, q, G, grey, lambda P, N: (grey * (1 + .06 * waves(P, (.5,) * 3, 7))[..., None], cloth_height(P, N, b, 9)), peak=0, forward=.25, cape=-.05, tear=0, over=.05); gaiter(b, (.075, .085, .110)); half_gloves(b, (.075, .070, .068), (.15, .14, .13)); canvas_shoes(b, (.06, .06, .065)); sash(b, r, F, (.10, .085, .065), (1.05, b.shoulder + .55), (-1.45, b.waist + .1), width=.10, name="Strap")
    t = np.linspace(0, 1, 12); up = np.cross(X, DOWN); up = up if up[1] > 0 else -up; o = np.array([-.13, 0, 0]); hook = o + np.outer(1.75 + .22 * np.sin(np.pi * t), DOWN) + np.outer(.19 * (1 - np.cos(np.pi * t)), up); rod = np.vstack([o + np.outer([-.62, -.30, .6, 1.4], DOWN), hook]); rad = np.r_[.045, .062, .062, .062, np.full(9, .060), .058, .055, .030]; carried(b, "Left", [("Linggis", *tube(rod, rad, 8, 1, np.tile(X, (len(rod), 1))), (.36, .055, .045), .45), batang(b, "Left", [(-.86, .02), (-.84, .055), (-.58, .052), (-.575, .02)], (.42, .42, .44), "Ujung linggis", .35, .5)])


@outfit
def copet_pria(b):
    """Pickpocket: grey cap, a checked shirt open over a white tee, a bag across the chest, blue jeans, white trainers, a wallet that is not his."""
    hem = b.crotch + .20; r = tall_room(b, hem - .5, 6.2, .085); T = shirt_field(b, r, .07, [(0, .05), (.5, .05), (1, .05)], [(hem - 1, .11), (b.hip, .11), (b.waist, .10), (b.shoulder - .5, .07)], folds=.03, loose=.5); jins(b, (.170, .245, .350), (r, T, hem + .15), .36); tee = plain_tee(b, r, T, (.80, .79, .77), hem + .10, tris=6000, size=1024, cut=.5); gap = lambda y: np.interp(y, [hem, b.waist, b.shoulder - .8, b.neck + .2], [.62, .54, .50, .56])
    C = ((.265, .275, .300), [(.25, .24, (.085, .088, .100), .7), (.75, .06, (.62, .63, .65), .55)], .62); shirt, S = open_shirt(b, r, C[0], hem, T, lambda P, N, a, h: (checks(*along(b, P), *C), h), gap, sleeve=1.10); shirt_collar(b, r, S, C[0], .32, tip=.32, paint=lambda P, N: checks(P[..., 0], P[..., 1] - P[..., 2] * .5, *C)); G = np.minimum(S, T) - .02
    sash(b, r, G, (.075, .075, .082), (1.05, b.shoulder + .55), (-1.40, b.waist + .2), width=.10, name="Strap"); bag_on(b, [shirt, tee], (.10, b.shoulder - 1.55), (.085, .086, .095), (.66, .27, .16), (.45, .45, .46), tilt=.55); ball_cap(b, (.215, .220, .225)); trainers(b); o = np.array([-.10, -.30, .12]); v, f = block((0, 0, 0), (.055, .24, .34), 6); u, g = block((.0, .20, .0), (.030, .10, .30), 7); carried(b, "Left", [("Dompet", v + o, f, (.27, .145, .080), .6), ("Uang dompet", u + o, g, (.55, .68, .60), .9)])


@outfit
def copet_wanita(b):
    """Woman pickpocket: a taupe hooded jacket over a cream top, blue jeans, a brown bag across, canvas shoes, brown hair to the shoulders."""
    hem = b.hip - .10; r = tall_room(b, hem - .7, 6.0, .08, 2.9); taupe = np.array([.300, .245, .215]); T = shirt_field(b, r, .07, [(0, .05), (.5, .05), (1, .05)], [(hem - 1, .12), (hem, .10), (b.waist, .10), (b.shoulder - .6, .06)], folds=.03, loose=.4, square=2.2); T = drape(b, r, T)
    S = shirt_field(b, r, .13, [(0, .09), (.5, .12), (1, .16), (1.6, .18), (1.88, .11), (2.2, .09)], [(hem - 1, .20), (hem, .17), (hem + .35, .28), (b.waist, .24), (b.shoulder - .6, .13)], folds=.05, loose=.7, square=2.2); S = np.minimum(drape(b, r, S), T - .09); jeans = ladies_jeans(b, (.180, .250, .350), b.waist + .1, (r, S, hem)); tee = plain_tee(b, r, T, (.78, .73, .66), hem - .05, tris=5000, size=512, cut=.5); split = lambda p: np.where(p[..., 2] > .2, np.abs(p[..., 0]) - np.interp(p[..., 1], [hem, b.waist, b.shoulder - .8, b.neck + .2], [.26, .28, .34, .50]), 9)
    def fleece(P, N, low): h = cloth_height(P, N, b, 91) - .010 * armhole(b, P, 1.6) - .016 * bump(low(P) - .34, .016) - .016 * arm_line(b, P, 1.76, .03); k = (low(P) < .34); h = h + .010 * k * np.sin(np.arctan2(P[..., 0], P[..., 2]) * 80) - .014 * bump(split(P) - .12, .012); e = np.abs((np.abs(P[..., 0]) - .95) * .9 + (P[..., 1] - b.hip - .85) * .42); return taupe * (1 + .06 * waves(P, (.5,) * 3, 92))[..., None], h - .02 * bump(e, .014) * (N[..., 2] > .1) * (np.abs(P[..., 1] - b.hip - .85) < .4)
    top = blouse(b, r, S, hem, fleece, top=lambda p: b.neck + .24 - .44 * ease(p[..., 2], -.4, .9) - p[..., 1], clips=(split,), cuff=1.96, name="Shirt", size=2048, tris=11000, curve_=0); n = b.at["Neck"]; a = np.linspace(-2.5, 2.5, 50); k = (1 + np.cos(a)) / 2; ring = np.stack([(.90 - .16 * (1 - k)) * np.sin(a), b.neck - .04 + .30 * k ** .8 - .30 * (1 - k) ** 2, n[2] - .80 * np.cos(a) - .02], 1); from wear import clear; ring = clear(r, np.minimum(S, T), ring, .06); b.solid("Tudung", *tube(ring, .09 + .13 * k, 14), b.bone(Spine2=.8, Neck=.2), taupe * .95, .95)
    G = np.minimum(S, T); sash(b, r, np.minimum(G, r.d - .05), (.19, .105, .065), (-.95, b.shoulder + .5), (1.45, b.hip + .72), width=.07, name="Strap"); bag_on(b, [top, jeans], (1.22, b.hip + .30), (.235, .130, .080), (.46, .40, .18), (.62, .47, .22)); canvas_shoes(b, (.17, .15, .14)); hair = (.185, .115, .080); long_hair(b, r, np.minimum(S, r.d - .03), hair, end=b.shoulder - .35, sleek=False); fringe(b, r, hair, 1.52, .72, .15, .62, 4, gap=.22); phone(b)


def senter(b):
    o = np.array([-.13, 0, 0]); T = lambda q: tube(o + np.outer([d for d, _ in q], unit(np.array([0, -.10, 1.]))), np.array([w for _, w in q]), 18); carried(b, "Left", [("Senter", *T([(-.50, .02), (-.49, .085), (.52, .085), (.62, .13), (.86, .165), (.90, .165), (.905, .135)]), (.065, .067, .075), .35), ("Kaca senter", *T([(.88, .02), (.885, .145), (.895, .145), (.90, .02)]), (1., .93, .70), .1), ("Tombol senter", *block(o + [.0, .10, .30], (.035, .025, .06), 4), (.55, .10, .08), .5)])


@outfit
def maling_malam(b):
    """Night burglar: like the other one, with olive cargo trousers, dark trainers and a torch."""
    from wear_dinas import pencuri
    pencuri(b, cargo_=np.array([.185, .185, .130]), body_=np.array([.100, .112, .145]), sneakers=(.07, .07, .078)); senter(b)


@outfit
def maling_panjat(b):
    """Climbing burglar: a tight black hood, a cloth over the face, a tool belt, black gloves, a strap across the back, a screwdriver."""
    black, leather = np.array([.082, .085, .098]), np.array([.20, .125, .075]); hem = b.hip + .02; r = tall_room(b, hem - .8, 5.8, .085, 3.0); S = shirt_field(b, r, .09, [(0, .07), (.5, .09), (1, .11), (1.6, .13), (1.86, .09), (2.2, .07)], [(hem - 1, .10), (hem, .09), (b.hip + .35, .14), (b.waist, .12), (b.shoulder - .5, .09)], folds=.05, loose=.65, square=2.3); jins(b, black * .9, (r, S, hem), .12); jumper(b, black, hem, r, S)
    hood(b, r, S, black, lambda P, N: (black * (1 + .06 * waves(P, (.5,) * 3, 7))[..., None], cloth_height(P, N, b, 9)), peak=0, forward=.25, cape=-.05, tear=0, over=.05); gaiter(b, black * .8); y = b.waist - .02; belt(b, y, tuple(leather), (.42, .40, .36), half=.20, out=.24, plate=(.20, .15), over=("Shirt",)); on_belt(b, "Pouch", -1, .15, (.15, .36, .26), y, leather, low=.45, flap=leather * 1.2, rough=.8); on_belt(b, "PouchL", 1, .35, (.14, .30, .22), y, leather, low=.45, flap=leather * 1.2, rough=.8); on_belt(b, "PouchBack", 1, -.45, (.13, .28, .20), y, leather * .85, low=.40, flap=leather, rough=.8)
    sash(b, r, S, tuple(leather * .8), (-1.05, b.shoulder + .12), (1.45, b.waist + .25), .10, "Strap"); trainers(b, (.075, .076, .085), (.16, .16, .17)); b.ink = gloves(b, (.05, .05, .056), 1.80); carried(b, "Left", [batang(b, "Left", [(-.36, .02), (-.35, .075), (-.20, .095), (.15, .085), (.26, .060), (.265, .02)], (.62, .10, .07), "Gagang obeng", .4), batang(b, "Left", [(.24, .030), (1.10, .030), (1.18, .050), (1.24, .012)], (.62, .63, .65), "Batang obeng", .28)])
