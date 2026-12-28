"""Outfits of the family in the village, the boss of the bus station, the pickpocket and the people who walk past."""
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from tailor import Piece, ease, join, normals, smin, tube, unit, waves
from wear import (SLACKS, X, Y, Z, arm_line, armhole, belt, block, blouse, bump, button, canvas_shoes, cloth_height, flap_pocket, hijab, kemeja, neck_chain, outfit, sleeve_end,
                  rider_jacket, sash, shirt_collar, shirt_field, shoes, trousers, undershirt, wristwatch)
from wear_more import bands, grip, held, school_bag, tall_room
from wear_tokoh import along, checks, flower_cloth, notes, phone, plain_tee
from wear_warga import GOLD, cloth_round_neck, on_belt

STRAW = np.array([.80, .65, .40])


# --- shared pieces ---------------------------------------------------------------------
def last(b, name):
    return [p for p in b.pieces if p.name == name][-1]


def painted(b, name, paint, size=512, rough=.95):
    """Repaint a plain piece with a cloth."""
    p = last(b, name); v, f, _, w = p.outer; b.pieces[b.pieces.index(p)] = Piece(name, v, f, w, paint, size=size, thick=0, rough=rough)


def turned_up(b, y0, colour, fat=.20):
    """Rolled hems on the trousers, at height y0."""
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False); d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); T = last(b, "Trousers").outer[0]
    for s, sg in (("Left", 1), ("Right", -1)):
        q = T[(np.sign(T[:, 0]) == sg) & (np.abs(T[:, 1] - y0) < .18)]; c = (q.min(0) + q.max(0)) / 2
        an = np.arctan2(q[:, 0] - c[0], q[:, 2] - c[2]); far = np.array([np.max(np.hypot(q[:, 0] - c[0], q[:, 2] - c[2]) * (np.cos(an - k) > .93)) for k in a])
        far = gaussian_filter(np.maximum(far, np.median(far) * .8), 1.2, mode="wrap") + .035
        ring = np.array([c[0], y0 + .10, c[2]]) + d * far[:, None]; b.solid("Cuff" + s, *tube(ring, fat, 8, .22, d, closed=True), b.bone(**{s + "Leg": 1}), colour, .9)


def dirt(P, a, colour, where, seed=601, scale=.55, strength=.6):
    """Dried mud or grime in soft patches. where: 0..1 for each point."""
    k = np.clip(waves(P, (scale,) * 3, seed) + .5 * waves(P, (scale * 3.5,) * 3, seed + 1) - .25, 0, 1) * where * strength
    return a * (1 - k[..., None]) + np.array(colour) * k[..., None]


def towel(b, over, r, F, ground, line, half=(.60, .92), ends=None, width=.40, thick=.24, size=.26):
    """A thin checked towel round the neck, its ends on the chest."""
    ends = ends or (b.shoulder - 2.2, b.shoulder - 2.3)
    cloth_round_neck(b, over, r, F, "Towel", ground, width, half, ends, b.neck + .26, thick)
    weave = lambda P, N: (checks(P[..., 0] + .35 * P[..., 2], P[..., 1] + .35 * P[..., 2], ground, [(.25, .10, line, .75), (.62, .04, line, .5)], size), .010 * waves(P, (1.4, .5, 1.4), 603))
    painted(b, "Towel", weave)


def flat_hat(b, over, y, rows, paint, name, tip=(0., 0.), lean=.10, squash=1.0):
    """A straw hat hanging on the back. rows: [(radius, how far it stands off the back)] from the rim to the top."""
    back = np.vstack([p.outer[0] for p in over]); back = back[(np.abs(back[:, 0]) < .8) & (np.abs(back[:, 1] - y) < 1.2)]; z = back[:, 2].min() - .05
    n = 72; q = np.linspace(0, 2 * np.pi, n, endpoint=False); c, s = np.cos(lean), np.sin(lean); v = []
    for rad, out in rows:
        p = np.stack([rad * np.sin(q), rad * squash * np.cos(q), np.full(n, -out)], 1); v.append(np.stack([p[:, 0], p[:, 1] * c + p[:, 2] * s, -p[:, 1] * s * 0 + p[:, 2] * c + p[:, 1] * s * .6], 1))
    v = np.vstack(v) + [0, y, z]; m = len(rows)
    f = np.array([k for i in range(m - 1) for j in range(n) for k in ((i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n))])
    f = f if (normals(v, f)[:, 2] < 0).mean() > .5 else f[:, ::-1]
    o = np.array([0, y, z]); b.pieces.append(Piece(name, v, f, np.tile(b.bone(Spine2=.7, Spine1=.3), (len(v), 1)), lambda P, N: paint((P - o)), size=1024, thick=.05, turn=.03, rough=.85))


def plait(p, colour=STRAW, rings=.155, ribs=36):
    """Straw laid in rings and held by ribs that run to the tip."""
    r, a = np.hypot(p[..., 0], p[..., 1]), np.arctan2(p[..., 0], p[..., 1]); k = (r / rings) % 1; rib = np.abs((a * ribs / (2 * np.pi)) % 1 - .5) * 2; rib = bump((1 - rib) * r * np.pi / ribs, .016)
    fine = np.sin(a * 260) * .04 + .10 * waves(p, (2.2, 2.2, 2.2), 605); edge = bump(np.minimum(k, 1 - k) * rings, .014)
    return colour * (1 + fine - .22 * edge - .14 * rib)[..., None], .010 * rib - .012 * edge


def carried(b, name, side, parts):
    """Something carried all the time, hanging from the hand. parts as for `held`, with the second axis pointing at the floor."""
    n = len(b.pieces); held(b, name, side, parts)
    for i, p in enumerate(b.pieces[n:]):
        p.name = f"Bawaan_{name}{i}"


def blob(at, half, square=2.0, n=14, m=8):
    return block(at, half, square, n, m)


def flipflops(b, colour, sole, fat=.085):
    bands(b, colour, [lambda u, x, y: np.minimum(fat - np.abs(np.abs(x - .02) - 1.35 * (.80 - u) * (u < .80)), np.minimum(u - .36, .84 - u))], sole, .10, .09)


# --- the parents in the village --------------------------------------------------------------
@outfit
def ibu(b):
    """Mother: a sage scarf with one end down the front, a cream flowered house dress to the calf, a dark watch, brown slides."""
    sage = np.array([.475, .55, .505]); hem = b.ground + 2.55
    r = tall_room(b, hem - .6, 6.2, .09)
    S = shirt_field(b, r, .13, [(0, .11), (.4, .15), (.8, .24), (1.2, .28)], [(hem - 1, .92), (b.knee, .66), (b.hip, .36), (b.waist, .16), (b.shoulder - .7, .14)], folds=.055, square=2.15, loose=.3, skirt=dict(low=hem, hip=.12, flare=.70, depth=.50, top=.13))
    print_ = flower_cloth((.83, .725, .545), [(.76, .40, .30), (.80, .50, .36), (.72, .43, .36)], [(.47, .55, .43), (.55, .60, .46)], 1.9, count=26, reach=.064, seed=17)

    def cotton(P, N, low):
        u, v = along(b, P); a = print_(u, v) * (1 + .03 * waves(P, (.5, .5, .5), 611))[..., None]; x, y = P[..., 0], P[..., 1]; front = P[..., 2] > .3; an = np.arctan2(x, P[..., 2])
        h = 1.1 * cloth_height(P, N, b, 612) - .010 * bump(low(P) - .16, .013) - .010 * armhole(b, P, 1.5) - .012 * arm_line(b, P, .74, .03)
        h = h + .016 * np.sin(an * 22 + 2 * waves(P, (.4, .1, .4), 613)) * (np.abs(x) < 2.6) * ease(-y, -b.waist + .1, -b.waist + .5) * (1 - ease(-y, -b.waist + .9, -b.waist + 3))
        h = h - .010 * bump(np.abs(x) - .14, .012) * front * (y > b.shoulder - 1.6)
        for i in range(3):
            m, k, _ = button(P, (0, b.shoulder - .45 - i * .42), .05); a[m] = [.62, .50, .36]; h = np.where(m, h + k, h)
        return a, h
    blouse(b, r, S, hem, cotton, cuff=.86, name="Robe", curve_=0, tris=14000, size=2048, sp=.75)
    nz = b.at["Neck"][2]

    def drape(p):
        x, y = p[..., 0], p[..., 1]; ax = np.abs(x)
        front = y - (b.shoulder - .75 + .75 * ease(ax, .5, 1.6)); mid = .72 + .10 * (b.shoulder - y); tail = np.minimum(y - (b.shoulder - 2.75 + .22 * (x - .7)), .50 - np.abs(x - mid))
        back = np.maximum(y - (b.shoulder - 1.35 + .95 * ax ** 1.3 * .6), np.minimum(y - b.shoulder + 1.95 - .1 * x, .55 - np.abs(x - .95)))
        k = ease(p[..., 2], nz - .05, nz + .35); return np.minimum(np.maximum(front, tail) * k + back * (1 - k), 1.72 - ax)
    hijab(b, r, S, sage, drape, folds=1.1, tris=12000, over=.09)
    wristwatch(b, "Left", (.085, .075, .07))
    bands(b, (.30, .235, .185), [lambda u, x, y: .115 - np.abs(u - .74 + .12 * x), lambda u, x, y: .085 - np.abs(u - .47 - .14 * x)], (.24, .185, .145), .10, .10)
    broom(b)


def broom(b):
    """A coconut-rib broom for the clip Sweep; it stands along the knuckles of the right hand."""
    t = np.linspace(0, 1, 12); g = np.random.default_rng(4); ribs = []
    for a in np.linspace(0, 2 * np.pi, 26, endpoint=False):
        rad = np.linspace(.12, g.uniform(.45, .85), 5); ribs.append(tube(np.stack([rad * np.cos(a) * .45, .30 + rad * np.sin(a), -7.2 - np.linspace(0, 1, 5) * g.uniform(2.6, 3.0)], 1), [.05, .045, .04, .03, .015], 4, 1, np.tile(X, (5, 1))))
    core = tube(np.stack([0 * t, 0 * t + .30, -7.0 - 2.2 * t], 1), np.interp(t, [0, .1, 1], [.10, .17, .33]), 12, .6, np.tile(X, (12, 1)))
    stick = tube(np.stack([0 * t, .30 + .02 * np.sin(t * 9), 4.6 - 11.9 * t], 1), .078, 9, 1, np.tile(X, (12, 1)))
    ties = join(*[tube(np.array([[0, .30, z], [0, .30, z - .16]]), .16, 12, 1, np.tile(X, (2, 1))) for z in (-7.15, -7.55)])
    held(b, "Broom", "Right", [(*stick, (.56, .39, .22), .7), (*core, (.50, .36, .20), .95), (*join(*ribs), (.60, .44, .25), .95), (*ties, (.33, .20, .12), .9)])


@outfit
def bapak_petani(b):
    """Farmer: blue work shirt with rolled sleeves, a checked towel round the neck, a woven sun hat on the back, rolled trousers, flip-flops."""
    blue, brown, mud = np.array([.275, .345, .455]), np.array([.40, .345, .285]), (.50, .39, .27); bottom = b.crotch + .02; r = tall_room(b, bottom - .5, 6.2, .085)

    def worn(P, N, a, h):
        y = P[..., 1]; a = a * (1 + .05 * waves(P, (.6, .6, .6), 621))[..., None]
        a = dirt(P, a, mud, .75 * (1 - ease(y, bottom + .1, bottom + 1.5)) + .12, 622)
        for t in (.70, .82):
            h = h - .022 * arm_line(b, P, t, .03)
        return a, h
    shirt, S = kemeja(b, r, blue, bottom, sleeve=.92, extra=worn, buttons=(.16, .19, .25), pockets=((.86, -1.12),), pocket=lambda P, N, h, at: flap_pocket(P, N, h, at, (.42, .46), flap=False), neck_v=.42, folds=.06,
                      arms=[(0, .08), (.4, .13), (.66, .18), (.72, .24), (1.2, .27)])
    undershirt(b, r, [.80, .78, .73], low=1.6, over=S)
    trousers(b, brown, [(0, .07), (.5, .12), (1, .19), (1.4, .21), (1.8, .26), (2, .24)], 1.55, b.waist - .25, folds=.05, under=(r, S, bottom + .05), break_=.05,
             paint=lambda P, N, c, h: (dirt(P, c * (1 + .06 * waves(P, (.7, .5, .7), 623))[..., None], mud, .30 + .5 * bump(P[..., 1] - b.knee + .3, .9), 624), h))
    turned_up(b, b.ground + 1.60, brown * 1.12, .22)
    G = np.minimum(S, r.d - .05) - .08; towel(b, [shirt, last(b, "Collar"), last(b, "Under")], r, G, (.80, .80, .78), (.47, .50, .54), (.66, .98))
    flat_hat(b, [shirt], b.shoulder - 1.15, [(1.95, -.05), (1.90, .05), (1.4, .42), (.9, .80), (.45, 1.14), (.14, 1.35), (.02, 1.40)], plait, "Hat")
    flipflops(b, (.09, .085, .08), (.12, .11, .105)); hoe(b)


def hoe(b):
    """A hoe for the clip Hoe: the shaft runs along the knuckles of the right hand, the blade at the far end."""
    t = np.linspace(0, 1, 10); shaft = tube(np.stack([0 * t, .30 + 0 * t, -4.2 + 11.4 * t], 1), .095, 10, 1, np.tile(X, (10, 1)))
    neck = tube(np.array([[0, .30, 7.0], [0, .30, 7.35]]), .17, 12, 1, np.tile(X, (2, 1)))
    blade = block([0, 1.30, 7.12], (.78, 1.05, .05), 7, 20, 6); v = blade[0]; v[:, 2] -= .10 * (v[:, 1] - .3) ** 2 * .6; v[:, 0] *= 1 + .12 * (v[:, 1] - .3)
    held(b, "Hoe", "Right", [(*shaft, (.55, .39, .22), .75), (*neck, (.25, .25, .26), .5), (v, blade[1], (.33, .33, .34), .45)])


# --- the bus station's boss and the pickpocket ----------------------------------------------
def ceplok(u, v, ground=(.36, .115, .13), dark=(.27, .08, .10), ink=(.60, .30, .19), pale=(.70, .43, .28), size=1.15):
    """Maroon batik of our own: four-petalled rosettes on a grid, with curling leaves in the gaps."""
    p, q = u / size, v / size; big = np.stack([p % 1 - .5, q % 1 - .5], -1); gap = np.stack([(p + .5) % 1 - .5, (q + .5) % 1 - .5], -1)
    r, t = np.hypot(*np.moveaxis(big, -1, 0)), np.arctan2(big[..., 1], big[..., 0]); s, k = np.hypot(*np.moveaxis(gap, -1, 0)), np.arctan2(gap[..., 1], gap[..., 0])
    petal = .40 * np.abs(np.cos(2 * t)) ** .55 * (1 - .10 * np.cos(4 * t)); inner = .62 * petal; leaf = .36 * np.abs(np.cos(2 * k)) ** .9
    a = np.array(ground) * np.ones(p.shape + (1,)); put = lambda m, c: np.where(m[..., None], np.array(c), a)
    a = put(s < leaf, dark); a = put(np.abs(s - leaf) < .014, ink); a = put((s < leaf * .75) & (np.abs(np.sin(k * 2)) < .10), ink); a = put(s < .055, pale)
    a = put(r < petal, dark); a = put(np.abs(r - petal) < .017, pale); a = put(np.abs(r - inner) < .012, ink); a = put((r < inner) & (np.abs(np.sin(2 * t)) < .13), pale); a = put((r > .06) & (r < .085), pale); a = put(r < .035, ink)
    w = np.abs(np.sin(p * 2 * np.pi * 3 + 1.5 * np.sin(q * 2 * np.pi * 2)) + np.sin(q * 2 * np.pi * 3)); return np.where(((w < .16) & (s > leaf + .03) & (r > petal + .03))[..., None], np.array(ink) * .85, a)


def finger_ring(b, side, finger, colour, stone=None):
    """A ring on the first joint of a finger."""
    A, B = b.at[f"{side}Hand{finger}1"], b.at[f"{side}Hand{finger}2"]; d = unit(B - A); o = A + (B - A) * .62; q = np.linspace(0, 2 * np.pi, 20, endpoint=False); e = unit(np.cross(d, Z)); g = np.cross(d, e)
    v = b.base[b.used]; near = v[(np.abs((v - o) @ d) < .06) & (np.linalg.norm(v - o, axis=1) < .16)]; c = near.mean(0) if len(near) > 3 else o; rad = np.percentile(np.linalg.norm(near - c, axis=1), 85) + .012 if len(near) > 3 else .095
    w = b.bone(**{f"{side}Hand{finger}1": 1}); b.solid(f"Ring{side}{finger}", *tube(c + rad * (np.cos(q)[:, None] * e + np.sin(q)[:, None] * g), .026, 6, 1, np.tile(d, (20, 1)), closed=True), w, colour, .25)
    if stone is not None:
        n, _, _ = np.stack(grip(b, side)[1:]); b.solid(f"Stone{side}{finger}", *blob(c - n * (rad + .02), (.055, .055, .055)), w, stone, .15)


@outfit
def om_gun(b):
    """The boss of the station: maroon batik shirt tucked behind a brown belt, gold chain, watch and rings, a pouch at the hip, pressed trousers, loafers."""
    hide = np.array([.30, .19, .125]); y = b.waist + .02; r = tall_room(b, y - .9, 6.2, .085)
    trousers(b, [.15, .155, .17], SLACKS, .30, y + .16, rise=.09, crease=.014)

    def dye(P, N, a, h):
        bone = np.abs(a - np.array([.24, .09, .10])).sum(-1) < 1e-6; u, v = along(b, P); return np.where(bone[..., None], a, ceplok(u + .575, v)), h
    shirt, S = kemeja(b, r, [.4, .15, .17], y - .1, tuck=y, sleeve=.86, extra=dye, buttons=(.24, .09, .10), pockets=((.86, -1.12),), pocket=lambda P, N, h, at: flap_pocket(P, N, h, at, (.42, .46), flap=False), neck_v=.55, collar_=False, loose=.8,
                      rooms=[(y - .5, .04), (y, .05), (y + .40, .24), (b.waist + .9, .22), (b.shoulder - .5, .12)])
    shirt_collar(b, r, S, [.4, .15, .17], .55, tip=.34, paint=lambda P, N: ceplok(P[..., 0] + .3, P[..., 1] - P[..., 2] * .5))
    neck_chain(b, r, r.d - .05, GOLD, back=.42, front=-.10, thick=.032, drop=.22)
    belt(b, y, hide, GOLD, out=.29); c = on_belt(b, "Pouch", 1, .22, (.20, .58, .46), y, hide * 1.05, low=.75, flap=hide * 1.25)
    wristwatch(b, "Left", GOLD * .95)
    A, B = b.at["RightForeArm"], b.at["RightHand"]; ax = unit(B - A); o = B - ax * .26; v = b.base[b.used]; q = v[(np.abs((v - o) @ ax) < .08) & (np.linalg.norm(v - o, axis=1) < .6)]; m = q.mean(0); e = unit(np.cross(ax, Z)); g = np.cross(ax, e); beads = []
    for a in np.linspace(0, 2 * np.pi, 20, endpoint=False):
        d = np.cos(a) * e + np.sin(a) * g; far = np.max((q - m) @ d); beads.append(blob(m + d * (far + .045), (.062, .062, .062), 2, 8, 6))
    b.solid("Beads", *join(*beads), b.bone(RightHand=.5, RightForeArm=.5), (.33, .15, .09), .35)
    finger_ring(b, "Left", "Ring", GOLD, (.10, .22, .17)); finger_ring(b, "Right", "Middle", GOLD, (.35, .07, .08)); finger_ring(b, "Right", "Pinky", GOLD)
    shoes(b, (.27, .165, .11), (.12, .09, .075), top=.72, low=.44, mouth=.42, rough=.38, paint=lambda P, N, c, h, t: (np.where((np.abs(t.u(P) - .52) < .045)[..., None], c * .75, c), h + .02 * (np.abs(t.u(P) - .52) < .045) - .014 * bump(t.u(P) - .74, .014)))
    smoke = [(*tube(np.array([[z, .92, .10] for z in (.28, .05)]), .040, 9, 1, np.tile(Y, (2, 1))), (.80, .55, .30), .8), (*tube(np.array([[z, .92, .10] for z in (.05, -.42)]), .040, 9, 1, np.tile(Y, (2, 1))), (.93, .92, .89), .8), (*tube(np.array([[z, .92, .10] for z in (-.42, -.48)]), [.041, .026], 9, 1, np.tile(Y, (2, 1))), (.75, .30, .14), .9)]
    held(b, "Cigarette", "Right", smoke); notes(b)


def worn_denim(b, fade=.30, dirt_=0.):
    """Blue jeans rubbed pale on the thighs and knees."""
    def paint(P, N, c, h):
        front = ease(N[..., 2], .1, .8); k = (bump(P[..., 1] - (b.hip + b.knee) / 2 - .3, 1.0) + .9 * bump(P[..., 1] - b.knee, .5)) * front * (.7 + .5 * waves(P, (.9, .5, .9), 631))
        c = c * (1 + fade * k + .06 * waves(P, (3, 1.2, 3), 632))[..., None]
        if dirt_:
            c = dirt(P, c, (.42, .34, .25), dirt_ * (.4 + bump(P[..., 1] - b.knee, 1.0)), 633)
        for sx in (-1, 1):
            e = np.maximum(np.abs(P[..., 0] - sx * .82) - .42, np.abs(P[..., 1] - b.hip + .35) - .46); back = N[..., 2] < -.2; h = h + back * (.010 * (e < 0) - .014 * bump(e, .014))
        return c, h
    return paint


@outfit
def pencopet(b):
    """The pickpocket: an olive hooded jacket worn open over a grey tee, a small bag across the chest, worn jeans, brown canvas shoes."""
    olive, bag = np.array([.355, .362, .295]), np.array([.15, .14, .13]); sh = b.shoulder; inner = []

    def jeans(r, J, hem):
        S = shirt_field(b, r, .07, [(0, .05), (.5, .05), (1, .05)], [(hem - 1, .10), (b.hip, .10), (b.waist, .10), (sh - .5, .07)], folds=.03, loose=.5); S = np.maximum(S, J + .13); inner.append(S)
        trousers(b, [.235, .265, .32], [(0, .05), (.5, .08), (1, .12), (1.4, .13), (1.8, .16), (2, .16)], .28, b.waist - .25, paint=worn_denim(b), under=(r, S, hem + .05), break_=.035)
        plain_tee(b, r, S, (.50, .49, .47), hem - .10, tris=6000, size=1024, cut=.5)

    def marks(P, N, a, h, on, along_, trunk, front):
        return a * (1 + .05 * waves(P, (.6, .6, .6), 641) + .03 * waves(P, (3, 3, 3), 642))[..., None], h
    split = lambda p: np.maximum(np.abs(p[..., 0]) - np.interp(p[..., 1], [b.hip - .3, b.waist, sh - .8, b.neck + .2], [.42, .46, .50, .60]), np.where(p[..., 2] > .2, -9, 9))
    J, r, F = rider_jacket(b, olive, marks, lambda p: b.neck + .30 - .52 * ease(p[..., 2], -.4, .9) - p[..., 1], split, jeans)
    x, nz = r.x, b.at["Neck"][2] + .05; v = J.outer[0]; back = v[(np.abs(v[:, 0]) < .6) & (np.abs(v[:, 1] - sh + .3) < .5)][:, 2].min()      # the hood lies round the neck and on the back
    a = np.linspace(-2.75, 2.75, 60); k = (1 + np.cos(a)) / 2; ring = np.stack([(.98 - .20 * (1 - k)) * np.sin(a) * (1 - .12 * k), b.neck - .10 + .42 * k ** .8 - .35 * (1 - k) ** 2, nz - .86 * np.cos(a) - .02], 1)
    d, i = cKDTree(ring).query(x.reshape(-1, 3), distance_upper_bound=1.4); tubes = np.where(np.isfinite(d), d - np.interp(np.minimum(i, 59), np.arange(60), .17 + .17 * k), 9).reshape(F.shape)
    sag = (np.sqrt((x[..., 0] / (1.18 - .30 * ease(sh - x[..., 1], 0, 1.2))) ** 2 + ((x[..., 1] - sh + .25) / 1.18) ** 2 + ((x[..., 2] - back + .02) / .30) ** 2) - 1) * .30
    H = smin(tubes, sag, .45) - .045 * waves(x, (.7, .5, .7), 643)

    def fleece(P, N):
        h = .016 * waves(P, (.8, .5, .8), 644) - .016 * bump(P[..., 0], .016) * (P[..., 2] < nz); return olive * (1.02 + .05 * waves(P, (.6, .6, .6), 645))[..., None], h
    b.add("Hood", r, H, 5000, fleece, [lambda p: 9 + 0 * p[..., 0]], size=1024, hide=None, calm=8, thick=0, allow=lambda p, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")) + w[:, b.J["Head"]] < .25)
    for s in (1, -1):                                        # the cord of the hood
        t = np.linspace(0, 1, 14); g = np.stack([s * (.60 + .06 * t), b.neck - .45 - 1.25 * t, 0 * t + 3.5], 1); p, m, w = b.drop(g, np.tile(Z, (14, 1)), [J, last(b, "Hood")], 3.5); ok = ~np.isnan(p[:, 0]); b.solid("Cord" + "LR"[s < 0], *tube((p + m * .03)[ok], .030, 6, 1, m[ok]), np.repeat(w[ok], 6, 0), olive * .62, .8)
    sash(b, r, F, bag, (-1.05, sh + .55), (1.50, b.waist - .05), width=.10)
    pos, nn, w = b.drop(np.array([[1.22, b.waist + .02, 4.0]]), Z[None], [J], 4); o = pos[0] + [0, 0, .16]; c, s = np.cos(.62), np.sin(.62); M = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    for nm, at, half, col in (("Bag", (0, 0, 0), (.46, .50, .20), bag), ("BagFlap", (0, .22, .05), (.48, .30, .19), bag * 1.25), ("BagClip", (0, -.02, .25), (.09, .06, .02), (.45, .44, .42))):
        v_, f_ = block(at, half, 5, 28, 14); b.solid(nm, v_ @ M + o, f_, w[0], col, .7)
    canvas_shoes(b, (.27, .225, .185)); phone(b); notes(b)


# --- people walking past --------------------------------------------------------------------
@outfit
def anak_sma(b):
    """High-school uniform: white shirt with our own badge on the pocket, grey trousers, black belt, dark backpack, black canvas shoes."""
    white, y = np.array([.92, .925, .94]), b.waist + .02; r = tall_room(b, y - .9, 6.2, .085); at = (.86, b.shoulder - 1.10)
    trousers(b, [.375, .40, .445], SLACKS, .28, y + .16, rise=.09, crease=.012)

    def crest(P, N, a, h):
        x, v = P[..., 0] - at[0], P[..., 1] - at[1]; front = N[..., 2] > .1; e = np.maximum(np.abs(x) - .20, np.abs(v) - .27); m = (e < 0) & front; d = np.hypot(x, (v - .05) * .95)
        a = np.where(m[..., None], np.where((e > -.03)[..., None], [.84, .67, .26], [.40, .13, .11]), a); star = d < .10 * (.62 + .30 * np.cos(5 * np.arctan2(x, v - .05)))
        a = np.where((m & (np.abs(d - .125) < .015))[..., None], [.90, .76, .36], a); a = np.where((m & star)[..., None], [.95, .82, .40], a); a = np.where((m & (np.abs(v + .17) < .045) & (np.abs(x) < .145))[..., None], [.92, .90, .84], a)
        return a, h + .010 * m
    shirt, S = kemeja(b, r, white, y - .1, tuck=y, sleeve=.84, extra=crest, buttons=(.80, .81, .84), pockets=(at[:1] + (-1.12,),), pocket=lambda P, N, h, q: flap_pocket(P, N, h, q, (.40, .46), flap=False), neck_v=.20, loose=.6,
                      rooms=[(y - .5, .03), (y, .04), (y + .35, .16), (b.waist + .9, .16), (b.shoulder - .5, .11)])
    undershirt(b, r, [.90, .90, .90], low=1.4, over=S)
    belt(b, y, out=.29); school_bag(b, shirt, r, S, (.185, .18, .18), (1.30, 1.62, .68), 1.30); canvas_shoes(b, (.075, .075, .08)); phone(b)


def leaves(at, n, L, wide, colour_seed, lean=.5):
    """A bunch of long leaves standing up out of a bag. Down is +y."""
    g = np.random.default_rng(colour_seed); out = []
    for i in range(n):
        a, k = g.uniform(0, 6.3), g.uniform(.2, 1) * lean; t = np.linspace(0, 1, 7); d = np.array([np.cos(a), 0, np.sin(a)])
        path = np.array(at) + np.outer(t ** 1.5 * k * L, d) - np.outer(t * L * g.uniform(.8, 1.1), Y); side = np.cross(d, Y); out.append(tube(path, wide * np.sin(np.pi * (t * .86 + .10)) ** .8, 5, .22, np.tile(unit(d + [0, .4, 0]), (7, 1))))
    return join(*out)


def basket(b, side):
    """A market bag woven from coloured strips, full of vegetables."""
    top, low, half = 2.05, 4.15, (.52, 1.22)
    rows = []; n = 64; q = np.linspace(0, 2 * np.pi, n, endpoint=False); sq = lambda c: np.sign(c) * np.abs(c) ** .5
    for y, k in ((top, 1.0), (top + .7, .97), (top + 1.4, .93), (low, .86), (low + .02, .02)):
        rows.append(np.stack([half[0] * k * sq(np.cos(q)), np.full(n, y), half[1] * k * sq(np.sin(q))], 1))
    v = np.vstack(rows); f = np.array([p for i in range(4) for j in range(n) for p in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))])
    f = f if (normals(v, f)[:n] * v[:n] * [1, 0, 1]).sum() > 0 else f[:, ::-1]
    hues = np.array([[.76, .32, .30], [.86, .72, .28], [.30, .55, .55], [.42, .58, .34], [.88, .82, .66]])
    handles = join(*[tube(np.stack([0 * t + s * .47 * (1 - .75 * np.sin(np.pi * t)), top + .25 - (top + .20) * np.sin(np.pi * t) ** .7, -.62 + 1.24 * t], 1), .062, 8, 1, np.tile(X, (22, 1))) for s in (1, -1) for t in [np.linspace(0, 1, 22)]])
    red = join(*[blob([.12 * (-1) ** i, top + .02, -.18 + .30 * i], (.20, .20, .20), 2, 12, 8) for i in range(3)]); chili = join(*[tube(np.array([[-.2 + .1 * i, top + .1, .72], [-.16 + .1 * i, top - .32, .80 + .05 * i], [-.1 + .1 * i, top - .62, .95 + .04 * i]]), [.07, .06, .01], 7, 1, np.tile(X, (3, 1))) for i in range(4)])
    garlic = join(*[blob([.20 - .2 * i, top - .02, .42 + .12 * i], (.15, .15, .15), 2, 10, 6) for i in range(3)])
    carried(b, "Tas", side, [(v, f, (.7, .6, .4), .8), (*handles, (.62, .45, .26), .8), (*leaves([.0, top + .1, -.72], 16, 1.35, .20, 3), (.33, .50, .24), .85), (*leaves([.1, top + .1, .15], 9, .75, .12, 5), (.45, .60, .30), .85), (*red, (.72, .20, .13), .45), (*chili, (.70, .12, .09), .4), (*garlic, (.88, .85, .78), .7)])
    o, n_, a, c = grip(b, side); M = np.stack([n_, a, c]); p = [k for k in b.pieces if k.name == "Bawaan_Tas0"][0]; V, F, _, w = p.outer

    def strips(P, N):
        l = (P - o) @ M.T; u = np.where(np.abs((N @ M.T)[..., 0]) > .5, l[..., 2], l[..., 0]) / .20; v_ = l[..., 1] / .20; i, j = np.floor(u).astype(int), np.floor(v_).astype(int); over = (i + j) % 2 == 0
        c_ = np.where(over[..., None], hues[(i // 2) % 5], hues[(j // 2 + 2) % 5]); e = np.minimum(np.minimum(u % 1, 1 - u % 1), np.minimum(v_ % 1, 1 - v_ % 1)); rim = l[..., 1] < top + .10
        return np.where(rim[..., None], np.array([.62, .45, .26]), c_ * (1 - .30 * bump(e, .08))[..., None]), .02 * ease(e, 0, .3)
    b.pieces[b.pieces.index(p)] = Piece(p.name, V, F, w, strips, size=1024, thick=.03, turn=.03, rough=.75)


def plastic_bag(b, side):
    """A thin carrier bag with tomatoes and greens showing through."""
    n = 40; q = np.linspace(0, 2 * np.pi, n, endpoint=False); ys = np.array([.95, 1.25, 1.7, 2.2, 2.7, 3.0, 3.12]); wx, wz = [.10, .22, .40, .50, .48, .30, .03], [.42, .62, .78, .82, .76, .50, .03]
    v = np.vstack([np.stack([a * np.cos(q) * (1 + .06 * np.sin(q * 7 + y * 5)), 0 * q + y, c * np.sin(q) * (1 + .05 * np.sin(q * 9 + y * 7))], 1) for y, a, c in zip(ys, wx, wz)])
    f = np.array([p for i in range(6) for j in range(n) for p in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))]); f = f if (normals(v, f)[2 * n:3 * n] * v[2 * n:3 * n] * [1, 0, 1]).sum() > 0 else f[:, ::-1]
    ears = join(*[tube(np.stack([0 * t, 1.05 - 1.0 * np.sin(np.pi * t) ** .8, s * .30 - .16 + .32 * t], 1), .055, 6, .35, np.tile(X, (14, 1))) for s in (1, -1) for t in [np.linspace(0, 1, 14)]])
    red = join(*[blob([.10 * (-1) ** i, 2.65 - .22 * (i % 2), -.36 + .24 * i], (.19, .18, .19), 2, 10, 7) for i in range(4)]); green = join(*[blob([-.08 * (-1) ** i, 2.20 + .1 * (i % 2), -.30 + .28 * i], (.17, .24, .18), 2, 10, 7) for i in range(3)])
    carried(b, "Plastik", side, [(v, f, (.92, .94, .95), .25), (*ears, (.90, .92, .93), .35), (*red, (.70, .22, .15), .5), (*green, (.40, .55, .28), .7)])
    p = [k for k in b.pieces if k.name == "Bawaan_Plastik0"][0]; p.alpha = .42


@outfit
def ibu_belanja(b):
    """Home from the market: teal scarf, a flowered tunic with long sleeves, black trousers, black slides, a woven bag and a plastic one."""
    hem = b.crotch - .55; r = tall_room(b, hem - .5, 6.0, .085)
    S = shirt_field(b, r, .12, [(0, .09), (.5, .12), (1, .19), (1.6, .26), (1.9, .27), (2.2, .27)], [(hem - 1, .46), (b.crotch, .34), (b.hip, .25), (b.waist, .22), (b.shoulder - .6, .12)], folds=.06, loose=.8, square=2.2)
    trousers(b, [.115, .115, .125], SLACKS, .42, b.waist - .3, crease=.010, under=(r, S, hem)); print_ = flower_cloth((.71, .53, .36), [(.74, .33, .20), (.80, .47, .27), (.66, .36, .27)], [(.50, .46, .29), (.58, .50, .31)], 1.7, count=26, reach=.074, seed=23)

    def cotton(P, N, low):
        u, v = along(b, P); a = print_(u, v) * (1 + .03 * waves(P, (.5, .5, .5), 651))[..., None]; x = P[..., 0]; front = N[..., 2] > .1
        h = cloth_height(P, N, b, 652) - .010 * arm_line(b, P, 1.84, .035) - .009 * bump(low(P) - .10, .013) - .010 * armhole(b, P, 1.52) - .010 * bump(np.abs(x) - .14, .012) * front
        for i in range(8):
            m, k, _ = button(P, (0, b.shoulder - .8 - i * .55), .05); a[m] = [.45, .28, .17]; h = np.where(m, h + k, h)
        return a, h
    front = lambda p: p[..., 1] - (b.shoulder - 2.7 + 1.15 * np.abs(p[..., 0] - .40)); back = lambda p: p[..., 1] - (b.shoulder - 1.55 + .85 * np.abs(p[..., 0]))
    drape = lambda p: np.minimum(np.where(p[..., 2] > b.at["Neck"][2] + .05, front(p), back(p)), 1.86 - np.abs(p[..., 0]))
    under = lambda p: np.maximum(np.hypot((np.abs(p[..., 0]) - 1.2) / .85, (p[..., 1] - b.shoulder + 1.4) / .95) - 1, np.where(p[..., 2] > .2, .27 - drape(p), 9))      # the arm would lift the blouse through the scarf here
    blouse(b, r, S, hem, cotton, clips=[under], tris=11000, size=2048)
    hijab(b, r, S, (.33, .53, .53), drape, folds=1.1, tris=11000)
    bands(b, (.13, .13, .14), [lambda u, x, y: .20 - np.abs(u - .64 + .05 * x)], (.10, .10, .105), .10, .10); basket(b, "Right"); plastic_bag(b, "Left")


def open_shirt(b, r, colour, hem, inner, paint, gap, sleeve=.88):
    """A shirt worn unbuttoned over the field `inner`."""
    S = shirt_field(b, r, .16, [(0, .11), (.4, .15), (.8, .22), (1.2, .24)], [(hem - 1, .34), (b.hip, .30), (b.waist, .27), (b.shoulder - .5, .16)], folds=.06, loose=.8); S = np.minimum(S, inner - .09)
    split = lambda p: np.where(p[..., 2] > .2, np.abs(p[..., 0]) - gap(p[..., 1]), 9); foot = lambda p: b.neck + .30 - .52 * ease(p[..., 2], -.4, .9) - p[..., 1]

    def cloth(P, N, low):
        h = cloth_height(P, N, b, 661) - .010 * armhole(b, P, 1.74) - .012 * arm_line(b, P, sleeve - .10, .03) - .009 * bump(low(P) - .12, .013) - .010 * bump(split(P) - .16, .013); a = np.array(colour) * np.ones(P.shape)
        h = flap_pocket(P, N, h, (.95, b.shoulder - 1.15), (.40, .44), flap=False)
        for i in range(6):
            m, k, _ = button(P, (gap(b.shoulder - 1 - i * .55) + .08, b.shoulder - 1 - i * .55), .046); a[m] = np.array(colour) * .55; h = np.where(m, h + k, h)
        return paint(P, N, a, h)
    p = blouse(b, r, S, hem, cloth, top=foot, cuff=sleeve, name="Shirt", tris=11000, size=2048, clips=(split, sleeve_end(b, sleeve, .4)) if sleeve < 1 else (split,), sp=.3); return p, S


def sack(size, seed, n=48):
    """A stuffed sack tied at the neck. Down is +y; the knot is at the origin."""
    q = np.linspace(0, 2 * np.pi, n, endpoint=False); H, W, D = size; t = np.array([0, .05, .10, .16, .26, .40, .58, .76, .90, .97, 1.0]); k = np.array([.24, .30, .13, .30, .62, .86, 1.0, 1.0, .82, .50, .02])
    y = -.10 * H + 1.10 * H * t; g = np.random.default_rng(seed); ph = g.uniform(0, 6, 4)
    v = np.vstack([np.stack([D * s * np.cos(q) * (1 + .06 * np.sin(3 * q + ph[0] + u * 4) + .10 * (u < .3) * np.sin(11 * q)), 0 * q + a, W * s * np.sin(q) * (1 + .06 * np.sin(2 * q + ph[1] - u * 5) + .10 * (u < .3) * np.cos(9 * q))], 1) for a, s, u in zip(y, k, t)]); m = len(t)
    f = np.array([p for i in range(m - 1) for j in range(n) for p in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))]); f = f if (normals(v, f)[5 * n:6 * n] * v[5 * n:6 * n] * [1, 0, 1]).sum() > 0 else f[:, ::-1]
    return v, f


def burlap(colour, seed=671, scale=60):
    c = np.array(colour)
    return lambda P, N: (dirt(P, c * (1 + .05 * np.sin(P[..., 0] * scale + P[..., 2] * scale) * np.sin(P[..., 1] * scale) + .07 * waves(P, (.8, .8, .8), seed))[..., None], c * .55, .45, seed + 2), .035 * waves(P, (1.1, .5, 1.1), seed + 5) + .015 * waves(P, (2.5, 1.2, 2.5), seed + 6))


@outfit
def bapak_kuli(b):
    """Day labourer: a stained shirt open over a dark tee, a towel, a straw hat on the back, rolled jeans, sandals and a sack in the hand."""
    beige, mud = np.array([.70, .635, .54]), (.52, .40, .28); hem = b.crotch + .05; r = tall_room(b, hem - .5, 6.2, .085)
    T = shirt_field(b, r, .07, [(0, .05), (.5, .05), (1, .05)], [(hem - 1, .12), (b.hip, .12), (b.waist, .11), (b.shoulder - .5, .07)], folds=.03, loose=.5)
    trousers(b, [.27, .315, .375], [(0, .06), (.5, .10), (1, .16), (1.4, .18), (1.8, .22), (2, .2)], 1.75, b.waist - .25, paint=worn_denim(b, .22, .8), under=(r, T, hem + .15), break_=.05); turned_up(b, b.ground + 1.80, (.42, .46, .50), .22)
    tee = plain_tee(b, r, T, (.20, .19, .185), hem + .10, tris=6000, size=1024, cut=.5); gap = lambda y: np.interp(y, [hem, b.waist, b.shoulder - .8, b.neck + .2], [.72, .66, .60, .62])
    shirt, S = open_shirt(b, r, beige, hem, T, lambda P, N, a, h: (dirt(P, a, mud, .55 + .35 * (1 - ease(P[..., 1], hem, b.waist + 1)), 663), h), gap); shirt_collar(b, r, S, beige * .97, .30, tip=.30)
    G = np.minimum(S, r.d - .05) - .06; cloth_round_neck(b, [shirt, tee, last(b, "Collar")], r, G, "Towel", (.80, .75, .64), .40, (.62, .92), (b.shoulder - 1.75, b.shoulder - 1.85), b.neck + .26, .24); painted(b, "Towel", burlap((.82, .77, .66), 681, 40))
    flat_hat(b, [shirt], b.shoulder - .75, [(1.92, .16), (1.86, .10), (1.3, .02), (1.02, .06), (.94, .42), (.84, .74), (.55, .92), (.02, .96)], lambda p: plait(p, np.array([.74, .57, .33]), .12, 12), "Hat", lean=.06)
    bands(b, (.27, .20, .15), [lambda u, x, y: .10 - np.abs(u - .72 + .05 * x), lambda u, x, y: .09 - np.abs(u - .48), lambda u, x, y: np.minimum(.09 - np.abs(y - .55), .42 - u)], (.20, .15, .115), .10, .10)
    v, f = sack((3.0, 1.0, .72), 3); v = v + [-.30, .22, 0]; carried(b, "Karung", "Left", [(v, f, (.6, .5, .36), .95)]); painted(b, "Bawaan_Karung0", burlap((.60, .505, .36)))
    carried(b, "Tali", "Left", [(*tube(np.stack([-.30 + .14 * np.cos(q), 0 * q + .25, .19 * np.sin(q)], 1), .045, 6, 1, np.tile(Y, (18, 1)), closed=True), (.40, .29, .18), .9) for q in [np.linspace(0, 2 * np.pi, 18, endpoint=False)]])


def bucket_hat(b, colour):
    """A soft hat with a brim all round, stitched in rings and stained."""
    c = np.array(colour); v = b.base[b.used]; ch = b.chin[1]; h = v[(v[:, 1] > ch + 1.75) & (v[:, 1] < ch + 2.35)]; a, z0, z1 = np.abs(h[:, 0]).max() + .13, h[:, 2].min() - .13, h[:, 2].max() + .10; top = v[:, 1].max() + .16; cz, d = (z0 + z1) / 2, (z1 - z0) / 2; n = 72; q = np.linspace(0, 2 * np.pi, n, endpoint=False)
    foot = ch + 1.80 + .20 * np.cos(q); rows = [(1.56, -.46), (1.40, -.27), (1.20, -.09), (1.02, .0)]
    V = [np.stack([(a * k + .02 * np.sin(5 * q)) * np.sin(q), foot + dy + .05 * np.sin(3 * q + 1) * (k > 1.1), cz + (d * k + .03 * np.sin(4 * q)) * np.cos(q)], 1) for k, dy in rows]
    V += [np.stack([a * k * np.sin(q), foot + (top - foot) * t, cz + d * k * np.cos(q)], 1) for t, k in ((.30, 1.0), (.60, .96), (.85, .87), (.97, .72), (1.0, .55), (1.0, .02))]; m = len(V); V = np.vstack(V)
    f = np.array([p for i in range(m - 1) for j in range(n) for p in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))]); mid = np.array([0, ch + 1.5, cz]); f = f if (normals(V, f)[4 * n:5 * n] * (V[4 * n:5 * n] - mid)).sum() > 0 else f[:, ::-1]

    def twill(P, N):
        an = np.arctan2(P[..., 0] / a, (P[..., 2] - cz) / d); rad = np.hypot(P[..., 0] / a, (P[..., 2] - cz) / d); y = P[..., 1] - (ch + 1.80 + .20 * np.cos(an)); brim = (rad > 1.0) & (y < .02)
        ring = bump((rad * 7) % 1 - .5, .10) * brim; band = np.abs(y - .22) < .13; col = c * (1 + .06 * waves(P, (.7, .7, .7), 691))[..., None]; col = np.where((band & ~brim)[..., None], col * .86, col)
        return dirt(P, col, (.42, .33, .22), .55, 692), -.012 * ring - .012 * bump(np.abs(y - .22) - .13, .014) * ~brim + .010 * waves(P, (1.0, 1.0, 1.0), 693)
    b.pieces.append(Piece("Hat", V, f, np.tile(b.bone(Head=1), (len(V), 1)), twill, size=1024, thick=.045, turn=.03, rough=.9))
    b.covered = lambda p: p[..., 1] > ch + 1.72 + .20 * np.cos(np.arctan2(p[..., 0] / a, (p[..., 2] - cz) / d))


def bottle(at, turn, L=1.15, rad=.17):
    """An empty water bottle: the clear body and its cap. Up is +y."""
    y = np.array([0, .05, .30, .62, .74, .80, 1.0]) * L; k = np.array([.7, 1, .94, 1, .62, .36, .36]) * rad; c, s = np.cos(turn), np.sin(turn); M = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    p = np.stack([0 * y, y, 0 * y], 1) @ M + at; cap = np.stack([0 * y[:2], np.array([L, L * 1.12]), 0 * y[:2]], 1) @ M + at; return tube(p, k, 12, 1, np.tile(Z, (7, 1))), tube(cap, rad * .42, 10, 1, np.tile(Z, (2, 1)))


@outfit
def pemulung(b):
    """Waste picker: a bucket hat, a stained brown shirt, patched and rolled trousers, sandals, a sack of bottles on the back, an iron hook."""
    shirt_, brown, grime = np.array([.475, .405, .335]), np.array([.315, .265, .215]), (.24, .185, .135); bottom = b.crotch - .05; r = tall_room(b, bottom - .5, 6.2, .085)

    def worn(P, N, a, h):
        return dirt(P, a * (1 + .06 * waves(P, (.6, .6, .6), 701))[..., None], grime, .55 + .3 * (1 - ease(P[..., 1], bottom, b.waist)), 702), h - .02 * arm_line(b, P, 1.46, .035) - .02 * arm_line(b, P, 1.34, .035)
    shirt, S = kemeja(b, r, shirt_, bottom, sleeve=1.55, extra=worn, buttons=(.28, .22, .17), pockets=((.86, -1.12),), neck_v=.38, folds=.07, arms=[(0, .08), (.5, .11), (1, .16), (1.3, .20), (1.4, .24), (2.2, .24)]); undershirt(b, r, [.42, .37, .32], low=1.6, over=S)

    def patched(P, N, c, h):
        c = dirt(P, c * (1 + .07 * waves(P, (.7, .5, .7), 703))[..., None], grime, .6, 704)
        for s, dy, hue in (("Left", .25, (.40, .335, .27)), ("Right", -.10, (.265, .245, .235))):
            k = b.at[s + "Leg"]; e = np.maximum(np.abs(P[..., 0] - k[0] + .04 * dy) - .46, np.abs(P[..., 1] - k[1] - dy) - .52); m = (e < 0) & (N[..., 2] > .1); c = np.where(m[..., None], np.array(hue) * (1 + .08 * waves(P, (1.2, 1.2, 1.2), 705))[..., None], c)
            st = (np.abs(e + .05) < .016) & (np.sin((P[..., 0] + P[..., 1]) * 42) > -.1) & (N[..., 2] > .1); c = np.where(st[..., None], .70, c); h = h + .014 * m - .012 * bump(e, .014) * (N[..., 2] > .1)
        return c, h
    trousers(b, brown, [(0, .07), (.5, .12), (1, .19), (1.4, .20), (1.8, .25), (2, .23)], 1.10, b.waist - .25, folds=.05, paint=patched, under=(r, S, bottom + .05), break_=.05); turned_up(b, b.ground + 1.15, brown * 1.2, .20)
    bands(b, (.20, .16, .13), [lambda u, x, y: .10 - np.abs(u - .72 + .05 * x), lambda u, x, y: .09 - np.abs(u - .48), lambda u, x, y: np.minimum(.09 - np.abs(y - .55), .42 - u)], (.15, .12, .10), .10, .10); bucket_hat(b, (.60, .52, .37))
    back = shirt.outer[0]; back = back[np.abs(back[:, 0]) < 1.0]; y0 = b.shoulder + .30; z = back[np.abs(back[:, 1] - y0 + 1.5) < 1.2][:, 2].min() - .92; n = 56; q = np.linspace(0, 2 * np.pi, n, endpoint=False)      # the sack, its mouth open upwards
    ys = [0, .06, -.35, -1.0, -1.9, -2.7, -3.15, -3.3]; k = [.86, .92, .90, .98, 1.04, .96, .66, .02]; V = np.vstack([np.stack([1.42 * s * np.cos(q) * (1 + .05 * np.sin(3 * q + i)), 0 * q + y0 + y + .07 * np.sin(4 * q + 1) * (i < 3), z + 1.10 * s * np.sin(q) * (1 + .05 * np.cos(2 * q + i))], 1) for i, (y, s) in enumerate(zip(ys, k))])
    V[:, 2] = np.minimum(V[:, 2], z + .96); f = np.array([p for i in range(7) for j in range(n) for p in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))]); o = np.array([0, y0 - 1.5, z]); f = f if (normals(V, f)[4 * n:5 * n] * (V[4 * n:5 * n] - o)).sum() > 0 else f[:, ::-1]
    hold = b.bone(Spine2=.6, Spine1=.4); b.pieces.append(Piece("Bawaan_Karung", V, f, np.tile(hold, (len(V), 1)), burlap((.70, .64, .51), 711), size=1024, thick=.03, turn=.05, rough=.95))
    g = np.random.default_rng(8); got = [bottle(np.array([x, y0 - .45 + g.uniform(-.1, .1), z + d]), g.uniform(-.45, .45)) for x, d in ((-.75, .1), (-.25, .35), (.25, -.1), (.72, .25), (-.45, -.45), (.40, .50), (.05, -.55))]; blue, green = [q_[0] for q_ in got[::2]], [q_[0] for q_ in got[1::2]]
    b.solid("Bawaan_Botol", *join(*blue), hold, (.62, .78, .86), .15); b.solid("Bawaan_BotolB", *join(*green), hold, (.70, .82, .80), .15); b.solid("Bawaan_Tutup", *join(*[q_[1] for q_ in got[:4]]), hold, (.20, .38, .66), .4); b.solid("Bawaan_TutupB", *join(*[q_[1] for q_ in got[4:]]), hold, (.70, .18, .14), .4)
    b.solid("Bawaan_Isi", *blob([0, y0 - .55, z], (1.05, .28, .75)), hold, (.45, .50, .50), .8); sash(b, r, np.minimum(S, r.d - .05), (.62, .56, .44), (-1.02, b.shoulder + .55), (1.55, b.waist + .35), width=.17); last(b, "Sash").name = "Bawaan_Tali"
    q = np.linspace(.0, 1.25 * np.pi, 16); hook = np.vstack([[[0, y, .02 * np.sin(y * 3)] for y in np.linspace(.75, 2.9, 8)], np.stack([0 * q, 2.95 + .42 * np.sin(q), .42 - .42 * np.cos(q)], 1)])
    carried(b, "Pengait", "Right", [(*tube(hook, np.r_[np.full(18, .042), np.linspace(.04, .012, 6)], 8, 1, np.tile(X, (24, 1))), (.33, .32, .32), .4), (*tube(np.array([[0, -.42, 0], [0, .1, 0], [0, .80, 0]]), [.085, .10, .08], 10, 1, np.tile(X, (3, 1))), (.45, .28, .16), .7)])
