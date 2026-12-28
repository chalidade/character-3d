"""Outfits of the story's own people: the food-stall owner, the neighbours, the market crew."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates
from tailor import Piece, ease, join, smin, tube, unit, waves
from wear import (X, Y, Z, arm_line, armhole, ball_cap, belt, blouse, block, box, bump, button, canvas_shoes, cloth_height, combed_back, curve, flap_pocket, helmet, hijab, kemeja, lanyard, locks, neck_chain, outfit, peci, rider_jacket, sash, shirt_collar,
                  shirt_field, shoes, skirted, sleeve_end, stamp, trousers, undershirt, wristwatch)
from wear_more import bands, cargo_paint, held, lap, on_arm, tall_room


# --- cloth ------------------------------------------------------------------------
def flower_cloth(ground, blooms, leaves, width=1.6, size=900, count=26, reach=.085, seed=5, fern=False):
    """A repeating flower print. blooms: colours; reach: size of a flower as part of the tile. Returns colour(u, v) in decimetres."""
    g = np.random.default_rng(seed); S = size * 2                    # drawn at double size, for smooth edges
    c8 = lambda c: tuple(int(255 * k) for k in c)
    im = Image.new("RGB", (S, S), c8(ground)); d = ImageDraw.Draw(im)
    each = [(i * S, j * S) for i in (-1, 0, 1) for j in (-1, 0, 1)]

    def poly(p, c):
        for a, e in each:
            q = np.asarray(p) + [a, e]
            if q.max() > 0 and q.min() < S * 1.0 + 1:
                d.polygon([tuple(k) for k in q], fill=c8(c))

    def petal(o, a, L, w, c, tip=.62):
        t = np.linspace(0, 1, 16); r = w * np.sin(np.pi * t ** tip) ** .8
        e, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        poly(np.vstack([o + np.outer(t * L, e) + np.outer(r, n), (o + np.outer(t * L, e) - np.outer(r, n))[::-1]]), c)

    def leaf(o, a, L, c):
        if fern:                                             # a palm leaf: fingers along a stalk
            e = np.array([np.cos(a), np.sin(a)])
            for k in np.linspace(.12, 1, 9):
                for s in (1, -1):
                    petal(o + e * L * k * .8, a + s * (1.0 - .75 * k), L * .52 * (1.05 - .5 * k), L * .045, c, .7)
        else:
            petal(o, a, L, L * .20, c); petal(o, a, L * .92, L * .02, np.array(c) * .75)
    spots = []
    for _ in range(4000):                                    # evenly strewn
        q = g.uniform(0, S, 2)
        if all(np.hypot(*(np.abs(q - p) - S * (np.abs(q - p) > S / 2))) > S * .80 / np.sqrt(count) for p in spots):
            spots.append(q)
        if len(spots) == count:
            break
    turn = g.uniform(0, 6.3, len(spots)); L = S * reach
    for i, q in enumerate(spots):
        for k in range(3 + fern):
            leaf(q, turn[i] + k * 2.1 + g.uniform(-.4, .4), L * g.uniform(1.5, 1.9), leaves[(i + k) % len(leaves)])
    for i, q in enumerate(spots):
        c = np.array(blooms[i % len(blooms)]); r = L * [1, .72, .9][i % 3]
        for k in range(5):
            a = turn[i] + k * 1.2566
            petal(q, a, r * 1.05, r * .47, c * .72); petal(q, a, r, r * .43, c); petal(q, a, r * .62, r * .10, c * .80)
        for k in range(5):
            petal(q, turn[i] + k * 1.2566, r * .30, r * .10, c * .55)
        petal(q, turn[i] + .5, r * .45, r * .07, (.93, .78, .35))
    m = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255; k = size / width
    return lambda u, v: np.stack([map_coordinates(m[..., c], [(-v * k) % size, (u * k) % size], order=1, mode="grid-wrap") for c in range(3)], -1)


def along(b, P, round_=1.55):
    """Cloth coordinates (across, up) for a top with sleeves: round the trunk, and along each arm."""
    x, y = P[..., 0], P[..., 1]
    u, v = round_ * np.arctan2(x, P[..., 2] - .1), y
    for s, sg in (("Left", 1), ("Right", -1)):
        A, B = b.at[s + "Arm"], b.at[s + "Hand"]; ax = unit(B - A)
        t, q, on = on_arm(b, P, s); w = unit(np.cross(ax, Z)) * sg
        u = np.where(on, .62 * np.arctan2((P - A) @ Z, (P - A) @ w) + 1.1, u); v = np.where(on, -(P - A) @ ax, v)
    return u, v


def checks(u, v, ground, bands_, size):
    """Woven checks: bands_ = [(centre, half width, colour, strength)] within one repeat, the same both ways."""
    a = np.array(ground) * np.ones(u.shape + (1,))
    for k in (u, v):
        e = (k / size) % 1
        for at, w, c, s in bands_:
            m = np.clip((w - np.abs((e - at + .5) % 1 - .5)) * size / .012 + .5, 0, 1)[..., None] * s
            a = a * (1 - m) + np.array(c) * m
    return a


def parang(P, y0, ground=(.17, .125, .10), ink=(.50, .345, .225), pale=(.62, .46, .31)):
    """Brown batik in slanting bands: hooked waves, and between them small curling flowers."""
    u = np.arctan2(P[..., 0], P[..., 2]) * 1.9; v = P[..., 1] - y0
    p, q = (u + v) * .7071, (v - u) * .7071                  # across the bands, along them
    k = (p / .62) % 2; wide = k < 1; e = np.where(wide, k, k - 1) - .5
    hook = np.abs(((q / .30 + .55 * np.sin(e * 5.0)) % 1) - .5)
    wave = np.where(np.abs(e) < .40, (hook < .16) * 1.0 + .7 * ((hook > .27) & (hook < .33)), 0)
    r, t = np.hypot(e * .62, ((q / .46) % 1 - .5) * .46), np.arctan2(e, (q / .46) % 1 - .5)
    bloom = ((r < .11 + .05 * np.cos(5 * t + 1)) & (r > .045)) | (np.abs(r - .19 - .03 * np.sin(4 * t)) < .017)
    m = np.where(wide, wave, bloom * 1.0) * (.75 + .25 * waves(P, (2, 2, 2), 411)); edge = np.abs(np.abs(e) - .47) < .025
    a = np.array(ground) * (1 + .10 * waves(P, (.7, .7, .7), 412))[..., None]
    a = a * (1 - np.clip(m, 0, 1)[..., None]) + np.where(wide[..., None], ink, pale) * np.clip(m, 0, 1)[..., None]
    return np.where(edge[..., None], ink, a), .003 * m


# --- things several of them wear -----------------------------------------------------
def bow(b, over, at, way, colour, name="Bow", size=1.0, tails=1.1):
    """A tied ribbon with two loops and two tails. at: (x, y); way: 1 in front, -1 behind."""
    D = Z * way; x0, y0 = at
    pos, _, ww = b.drop(np.array([[x0, y0, 4.0 * way]]), D[None], over, 4); o = pos[0] + D * .07
    parts = [block(o + D * .03, (.085 * size, .09 * size, .07), 3, 12, 6)]
    for s in (1, -1):
        q = np.linspace(0, 2 * np.pi, 22, endpoint=False)
        loop = o + np.outer(s * (.22 - .22 * np.cos(q)) * size, X) + np.outer((.11 * np.sin(q) - .06 * (1 - np.cos(q))) * size, Y) + D * .04
        parts.append(tube(loop, .065 * size, 4, .3, np.tile(D, (22, 1)), closed=True))
        k = np.linspace(0, 1, 14); g = np.stack([x0 + s * (.05 + .20 * k) * size, y0 - tails * k * (1 if s > 0 else .85), 0 * k + 4 * way], 1)
        p, m, _ = b.drop(g, np.tile(D, (14, 1)), over, 4); ok = ~np.isnan(p[:, 0]); parts.append(tube((p + m * .06)[ok], .065 * size, 4, .25, m[ok]))
    v, f = join(*parts); return b.solid(name, v, f, ww[0], colour, .8)


def apron(b, r, S, colour, top, hem, waist, bib=1.12, wide=.26, paint=None, neck=.62, tie=True):
    """An apron over the top in field S: a bib with shoulder straps, tied at the waist, open behind."""
    c = np.array(colour); nz = b.at["Neck"][2]
    T = b.trunk(r.x, curve([(hem - 1, wide + .22), (b.knee, wide + .10), (b.hip, wide * .65), (waist, .14)]), square=2.1, loose=lambda y: ease(-y, -b.hip, -b.knee)) - .03 * waves(r.x, (.8, .1, .8), 421) * ease(-r.x[..., 1], -b.hip, -b.hip + 1.5)
    T = np.where(r.x[..., 1] < waist + .2, T + .8 * ease(r.x[..., 1], waist - 1.0, waist + .2), 9)
    F = smin(S - .07, T, .35)
    mid = (b.slice[1](b.hip) + b.slice[2](b.hip)) / 2
    half = curve([(waist - .2, 2.9), (waist + .35, 2.1), (waist + 1.0, bib + .42), (top - .5, bib + .06), (top, bib)])

    def on(p):
        x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
        side = np.where(y > waist - .2, np.minimum(half(y) - x, (z - nz) * 2 + .6 * (y < waist + 1)), 9)
        return np.minimum.reduce([top - y, y - hem, side, 3.1 - x, z - mid + .42 + .16 * ease(waist - y, 0, 2.5)])

    def cloth(P, N):
        e = on(P); y = P[..., 1]
        a = c * (1 + .035 * waves(P, (.6, .4, .6), 422))[..., None]
        h = 1.1 * cloth_height(P, N, b, 423) - .010 * bump(e - .13, .012)
        a = np.where((np.abs(e - .10) < .009)[..., None] & (np.sin((P[..., 0] + y + P[..., 2]) * 60) > -.2)[..., None], c * .72, a)
        return paint(P, N, a, h) if paint else (a, h)
    weigh_low = lap(b)

    def weigh(v, w):
        k = ease(v[:, 1], b.hip + .2, b.hip + 1.1)[:, None]
        return w * k + weigh_low(v, w) * (1 - k)
    p = b.add("Apron", r, F, 9000, cloth, [on], weigh=weigh, size=1024, hide=.5, calm=8, thick=.03, turn=.06,
              allow=lambda p, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")) < .15)
    parts, ws = [], []
    for s in (1, -1):                                        # straps, up the chest and over the shoulder
        k = np.linspace(0, 1, 16); y = top - .12 + (b.neck + .05 - top) * k
        g = np.stack([s * (bib - .12 + (neck - bib + .12) * k ** .8), y, 0 * k + 4], 1)
        q, m, w = b.drop(g, np.tile(Z, (16, 1)), [t for t in b.pieces if t.name in ("Blouse", "Shirt", "Tee", "Apron")], 4); ok = ~np.isnan(q[:, 0])
        v, f = tube((q + m * .045)[ok], .12, 6, .22, m[ok]); parts.append((v, f)); ws.append(np.repeat(w[ok], 6, 0))
    v, f = join(*parts); w = np.vstack(ws); b.solid("ApronStraps", v, f, w, c * .93, .85)
    if tie:
        line_ = lambda p: np.minimum(.10 - np.abs(p[..., 1] - waist + .05 - .10 * ease(np.abs(p[..., 0]), .2, 1.6)), mid - .30 - p[..., 2])
        belt_ = b.add("ApronTie", r, S - .12, 9000, lambda P, N: (c * .93 * np.ones(P.shape), cloth_height(P, N, b, 424)), [line_], size=256, hide=None, calm=8, thick=.03, turn=.02, whole=True)
        bow(b, [t for t in b.pieces if t.name in ("Blouse", "Shirt", "Tee", "ApronTie", "Robe", "Trousers")], (0, waist - .05), -1, c * .93, "ApronBow", 1.25, 1.3)
    return p, F, on


# --- the people ----------------------------------------------------------------------
@outfit
def bu_tini(b):
    """The stall owner: teal scarf, flowered blouse with rolled sleeves, green apron with a notebook, brown batik wrap, blue slippers."""
    teal, green = np.array([.41, .60, .62]), np.array([.225, .385, .315])
    hem = b.ground + 6.75; low = b.ground + 1.45
    r = tall_room(b, low - .6, 6.2, .09); mid = (b.slice[1](b.hip) + b.slice[2](b.hip)) / 2
    skirt = b.trunk(r.x, curve([(low - 1, .30), (b.knee, .26), (b.hip, .09), (b.waist, .05)]), square=2.1, loose=lambda y: ease(-y, -b.hip, -b.knee))
    skirt = skirt + .26 * ease(r.x[..., 1], b.ground + 3.7, b.ground + 4.3) * ease(r.x[..., 2], -.3, .1)      # room below the apron

    def wrap(P, N):
        a, h = parang(P, low); x, y = P[..., 0], P[..., 1]
        fold = bump(x - .62 + .05 * (y - low), .02) * (P[..., 2] > 0)
        return a * (1 - .5 * fold)[..., None], h - .022 * fold + .8 * cloth_height(P, N, b, 431) - .010 * bump(y - low - .10, .012)
    b.add("Robe", r, skirt, 6000, wrap, [lambda p: p[..., 1] - low, lambda p: hem + .6 - p[..., 1], lambda p: np.maximum(b.ground + 4.5 - p[..., 1], mid + .1 - p[..., 2])], weigh=lap(b), size=1024, hide=.3, calm=8)
    S = shirt_field(b, r, .13, [(0, .10), (.5, .14), (1, .20), (1.22, .23), (1.36, .24), (2, .3)],
                    [(hem - 1, .24), (b.hip, .13), (b.waist, .12), (b.shoulder - .6, .13)], folds=.045, square=2.1, loose=.35)
    print_ = flower_cloth((.86, .79, .69), [(.86, .52, .42), (.83, .60, .47), (.78, .42, .37)], [(.60, .64, .47), (.66, .66, .52)], 1.5, count=26, reach=.068, seed=7)

    def cotton(P, N, low_):
        u, v = along(b, P); a = print_(u, v) * (1 + .03 * waves(P, (.5, .5, .5), 432))[..., None]; x, y = P[..., 0], P[..., 1]
        h = 1.1 * cloth_height(P, N, b, 433) - .010 * bump(low_(P) - .12, .013) - .010 * armhole(b, P, 1.45)
        for t in (1.24, 1.33):                               # the sleeve is rolled up twice
            h = h - .022 * arm_line(b, P, t, .028)
        for s in ("Left", "Right"):
            t, q, on_ = on_arm(b, P, s); h = h + on_ * .02 * ease(t, 1.22, 1.26)
        front = P[..., 2] > .3; h = h - .010 * bump(np.abs(x) - .13, .012) * front
        for i in range(3):
            m, k, _ = button(P, (0, b.shoulder - .35 - i * .5), .05); a[m] = [.80, .72, .62]; h = np.where(m, h + k, h)
        return a, h
    blouse(b, r, S, hem, cotton, cuff=1.42, tris=11000, size=1536, sp=.6)
    waist = b.ground + 9.0; mouth, pw, ph = b.ground + 7.85, 1.42, 1.55

    def pocket(P, N, a, h):
        x, y = P[..., 0], P[..., 1]; front = P[..., 2] > .2
        e = np.maximum(np.abs(x) - pw, np.maximum(y - mouth, mouth - ph - y)); inn = (e < 0) & front
        h = h + .018 * inn - .014 * bump(e, .014) * front - .009 * bump(e + .08, .010) * inn
        a = np.where(((np.abs(e + .06) < .009) & front & (np.sin((x + y) * 60) > -.2))[..., None], green * .7, a)
        return a, h
    ap, F, _ = apron(b, r, S, green, b.ground + 11.1, b.ground + 4.2, waist, bib=1.12, paint=pocket)
    # an order book and a pen in the pocket
    for nm, xs, half, up, c, tilt in (("Notebook", .72, (.30, .30, .035), .16, (.93, .93, .90), .06), ("Pen", -.72, (.030, .26, .030), .14, (.13, .20, .55), 0)):
        pos, nn, w = b.drop(np.array([[xs, mouth + .02, 4.0]]), Z[None], [ap], 4)
        near = b.drop(np.array([[xs + i * half[0], mouth + .02 + j, 4.0] for i in (-1, 0, 1) for j in (-.10, .15, .40)]), np.tile(Z, (9, 1)), [ap], 4)[0]; pos[0][2] = np.nanmax(near[:, 2])      # clear of the round belly
        v, f = block([0, 0, 0], half, 8 if nm == "Notebook" else 2, 16, 8); v = v @ np.array([[np.cos(tilt), np.sin(tilt), 0], [-np.sin(tilt), np.cos(tilt), 0], [0, 0, 1]])
        b.solid(nm, v + pos[0] + [0, up, .02], f, w[0], c, .7)
        if nm == "Notebook":
            ring = [tube(pos[0] + [xx, up + .29, .02] + np.stack([0 * q, .035 * np.sin(q), .05 * np.cos(q)], 1), .010, 5, 1, closed=True) for xx in np.linspace(-.22, .22, 8) for q in [np.linspace(0, 2 * np.pi, 10, endpoint=False)]]
            b.solid("Spiral", *join(*ring), w[0], (.35, .35, .36), .4)
    nz = b.at["Neck"][2]

    def drape(p):
        x, y = np.abs(p[..., 0]), p[..., 1]
        front = y - (b.shoulder - .55 + .55 * ease(x, .3, 1.5)); back = y - (b.shoulder - 2.0 + 1.05 * x)
        k = ease(p[..., 2], nz - .05, nz + .35)
        return np.minimum(front * k + back * (1 - k), 1.50 - x)
    hijab(b, r, np.minimum(S, F) - .02, teal, drape, wide=.93, over=.08)
    bands(b, (.20, .28, .43), [lambda u, x, y: np.minimum(.17 - np.abs(u - .60 + .05 * x), .60 - y)], (.17, .24, .38), .10, .10)
    notes = [block([.02 + .035 * i, .30 + .03 * np.sin(i * 2.1), .03 * np.cos(i * 1.7)], (.014, .72, .34), 14, 16, 6) for i in range(5)]
    held(b, "Money", "Left", [(*join(*notes[::2]), (.62, .72, .66), .85), (*join(*notes[1::2]), (.72, .78, .74), .85)])


# --- men of the alley -------------------------------------------------------------------
def sarong(b, r, S, cloth, top, low, side=.0, roll=.15, room=.42):
    """A wrapped cloth from `top` to `low`, worn over the shirt in field S and rolled at the top. cloth(u, y): its colours;
    side: where the rolled knot sits. Returns the field."""
    mid = (b.slice[1](b.hip) + b.slice[2](b.hip)) / 2
    F = b.trunk(r.x, curve([(low - 1, room * .7), (b.knee, room * .45), (b.hip - .3, .12), (top, .08)]), square=2.25, loose=lambda y: ease(-y, -b.hip, -b.knee))
    y = r.x[..., 1]; F = F - .05 * waves(r.x, (.9, .12, .9), 441) * ease(b.hip - y, 0, 2)
    F = F + .40 * ease(y, b.hip + .2, top) * (top > b.hip + .3)      # at the top it lies against the shirt
    S = S + 9 * ease(np.abs(r.x[..., 0]), 2.2, 2.7)          # not the sleeves
    F = smin(F, S - .05 + 3 * ease(b.hip + .3 - y, 0, .5), .12)
    paint = lambda P: cloth(1.9 * np.arctan2(P[..., 0], P[..., 2] - mid), P[..., 1])

    def wrap(P, N):
        x, y = P[..., 0], P[..., 1]; front = P[..., 2] > mid
        at = -.95 + .10 * (top - y); fold = bump(x - at, .028) * front                       # where the outer end lies
        h = .9 * cloth_height(P, N, b, 442) - .026 * fold + .012 * bump(x - at + .10, .06) * front - .010 * bump(y - low - .12, .013)
        for k in range(4):                                   # pleats running down from the knot
            h = h + .020 * bump(x - side - (k - 1.5) * (.16 + .13 * (top - y)), .05 + .02 * (top - y)) * front * ease(y, top - 2.6, top - .3)
        return paint(P) * (1 - .45 * fold)[..., None], h
    b.add("Robe", r, F, 7000, wrap, [lambda p: p[..., 1] - low - .05 * np.sin(p[..., 0] * 1.3), lambda p: top - p[..., 1]], weigh=lap(b), size=1536, hide=.3, calm=8,
          allow=lambda p, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")) < .1)
    a = np.linspace(0, 2 * np.pi, 96, endpoint=False); d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); c = np.array([0, top - .04, mid]); t = np.linspace(.3, 3.4, 320)
    G = np.minimum(F, S)
    q = r.at(G, (c + d[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(96, -1); path = c + d * gaussian_filter(t[(q > .0).argmax(1)], 1.5, mode="wrap")[:, None]
    path[:, 1] += .03 * np.sin(a * 3 + 1) - .05 * np.cos(a); fat = roll * (1 + .10 * np.sin(a * 7) + .45 * np.exp(-((path[:, 0] - side) / .45) ** 2) * (path[:, 2] > mid))
    v, f = tube(path + d * .02, fat, 12, .62, d, closed=True); lump = path[np.argmin(np.abs(path[:, 0] - side) + 9 * (path[:, 2] < mid))]
    knot = [block(lump + [-.10, .03, .09], (.30, .17, .12), 2.3, 22, 12), block(lump + [.20, -.05, .08], (.24, .15, .11), 2.3, 20, 10)]
    v, f = join((v, f), *knot); w = b.body.weights(v, lambda p, w: sum(w[:, b.J[i + j]] for i in ("Left", "Right") for j in ("Arm", "ForeArm", "Hand", "Leg")) < .2)
    w = w * .3 + b.bone(Hips=1) * .7
    b.pieces.append(Piece("SarongRoll", v, f, w, lambda P, N: (paint(P * [1, .8, 1] + N * [0, .3, 0]) * .96, .010 * waves(P, (1.2, .5, 1.2), 443, sharp=.6)), size=512, thick=0, rough=.9))
    return F, lump


def plain_tee(b, r, S, colour, hem, crew=None, paint=None, tucked=False, tris=9000, size=1536, cut=.82):
    """A round-necked T-shirt."""
    c = np.array(colour); crew = crew or (lambda p: b.neck + .24 - .36 * ease(p[..., 2], -.3, .9) - p[..., 1]); low = lambda p: p[..., 1] - hem

    def jersey(P, N):
        h = cloth_height(P, N, b, 451) - .010 * bump(crew(P) - .15, .014) - .009 * arm_line(b, P, cut - .06, .03) - .008 * armhole(b, P, 1.72) - (0 if tucked else .008 * bump(low(P) - .12, .013))
        a = c * (1 + .03 * waves(P, (.6, .6, .6), 452))[..., None]
        return paint(P, N, a, h) if paint else (a, h)
    return b.add("Tee", r, S, tris, jersey, [crew, low, sleeve_end(b, cut, .4)], weigh=None if tucked else skirted(b, .3), size=size, calm=8)


@outfit
def dodi(b):
    """The student next door: faded navy tee, maroon checked sarong with his phone in the roll, blue flip-flops, a black watch."""
    top, low = b.hip + .28, b.ground + 1.25
    r = tall_room(b, low - .6, 6.2, .085)
    S = shirt_field(b, r, .08, [(0, .07), (.4, .09), (.8, .13), (1.2, .15)], [(top - 1, .13), (b.hip, .13), (b.waist, .13), (b.shoulder - .5, .10)], folds=.055, loose=.7)
    S = S + .16 * ease(top + .5 - r.x[..., 1], 0, .5)          # it blouses over the roll

    def worn(P, N, a, h):
        k = np.clip(waves(P, (.55, .45, .55), 453) - .25, 0, 1) * (N[..., 2] > 0) * ease(P[..., 1], b.shoulder - 2.4, b.shoulder - 1.0) * .30
        return a * (1 - k[..., None]) + np.array([.42, .45, .50]) * k[..., None], h
    tee = plain_tee(b, r, S, (.175, .235, .345), top - .35, paint=worn, tucked=True)
    maroon = lambda u, y: checks(u, y, (.47, .27, .29), [(.25, .17, (.20, .12, .135), .62), (.75, .06, (.66, .47, .47), .55), (.60, .012, (.80, .68, .66), .7), (.90, .012, (.80, .68, .66), .7)], .72)
    F, knot = sarong(b, r, S, maroon, top, low, side=.55)
    v, f = block([0, 0, 0], (.235, .50, .045), 6, 24, 12); c, s = np.cos(-.22), np.sin(-.22)
    lens = [block([-.13, .36 - .14 * i, .045], (.05, .05, .02), 2.4, 10, 5) for i in range(2)]; turn = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); at = knot + [.12, .30, .0]
    pos, _, w = b.drop(np.array([[at[0] + .05, at[1] + .15, 4.0]]), Z[None], [tee], 4); at[2] = max(at[2] + .10, pos[0][2] + .16)
    b.solid("PocketPhone", v @ turn + at, f, w[0], (.09, .10, .12), .25); b.solid("PhoneLens", *[(q[0] @ turn + at, q[1]) for q in [join(*lens)]][0], w[0], (.02, .02, .03), .1)
    wristwatch(b, "Left", (.05, .05, .055))
    bands(b, (.20, .33, .56), [lambda u, x, y: np.minimum(.10 - np.abs(np.abs(x - .02) - 1.35 * (.80 - u) * (u < .80)), np.minimum(u - .36, .84 - u))], (.62, .66, .70), .10, .09)
    b.pieces[-1].rough = .5; phone(b)


def phone(b, colour=(.06, .065, .075)):
    """A phone in the right hand, for the clip Phone."""
    q = lambda p: (np.stack([p[0][:, 0], p[0][:, 2], p[0][:, 1]], 1), p[1][:, ::-1])
    lens = [block([.17, .28 - .22 * (i % 2), .66 - .20 * (i // 2)], (.03, .09, .09), 2.4, 12, 6) for i in range(3)]
    held(b, "Phone", "Right", [(*q(block([.10, .10, .10], (.05, .46, .80), 6, 24, 10)), colour, .3), (*q(join(*lens)), (.02, .02, .03), .15)])


def notes(b):
    """A few banknotes in the left hand, for the clip Count."""
    n = [block([.02 + .035 * i, .30 + .03 * np.sin(i * 2.1), .03 * np.cos(i * 1.7)], (.014, .72, .34), 14, 16, 6) for i in range(5)]
    held(b, "Money", "Left", [(*join(*n[::2]), (.62, .72, .66), .85), (*join(*n[1::2]), (.72, .78, .74), .85)])


@outfit
def kakek_darmo(b):
    """The old neighbour: black cap, cream batik shirt with long sleeves, brown checked sarong, slippers and a wooden walking stick."""
    top, low = b.waist - .02, b.ground + 1.15
    r = tall_room(b, low - .6, 6.2, .085)
    tile = flower_cloth((.80, .73, .60), [(.70, .60, .44), (.72, .62, .47), (.69, .58, .43)], [(.71, .61, .46), (.73, .64, .49)], 1.5, count=24, reach=.075, seed=13)

    def dye(P, N, a, h):
        shell = np.abs(a - np.array([.52, .44, .33])).sum(-1) < 1e-6
        u, v = along(b, P); return np.where(shell[..., None], a, tile(u, v)), h
    shirt, S = kemeja(b, r, [.80, .73, .60], top - .45, tuck=top, sleeve=1.97, extra=dye, buttons=(.52, .44, .33), pockets=((.86, -1.12),), pocket=lambda P, N, h, at: flap_pocket(P, N, h, at, (.42, .46), flap=False), neck_v=.10, collar_=False,
                      rooms=[(top - .5, .10), (top, .12), (top + .45, .24), (b.waist + .9, .22), (b.shoulder - .5, .12)])
    shirt_collar(b, r, S, [.8, .73, .6], .10, paint=lambda P, N: tile(P[..., 0] + .4, P[..., 1] - P[..., 2] * .5))
    brown = lambda u, y: checks(u, y, (.30, .20, .145), [(.22, .13, (.17, .115, .09), .7), (.62, .012, (.62, .45, .27), .75), (.72, .012, (.62, .45, .27), .75), (.67, .035, (.42, .29, .19), .6), (.97, .010, (.56, .41, .26), .6)], .80)
    sarong(b, r, S, brown, top + .06, low, side=.30, roll=.17)
    peci(b, (.055, .055, .06))
    bands(b, (.23, .165, .12), [lambda u, x, y: .20 - np.abs(u - .62 + .05 * x), lambda u, x, y: .07 - np.abs(u - .40)], (.17, .12, .09), .09, .10)
    wood = (.40, .24, .13); L = 7.25                          # a stick with a curved handle; its shaft runs down between the fingers
    t = np.linspace(0, 1, 40); shaft = np.stack([.012 * np.sin(t * 21), .10 + (L - .10) * t, .30 + .02 * np.sin(t * 15)], 1); q = np.linspace(0, 1, 26)
    head = np.stack([0 * q, .10 - .20 * np.sin(np.clip(q * 1.35, 0, 1) * np.pi / 2) + .16 * ease(q, .72, 1), .30 - 1.02 * q], 1)
    held(b, "Cane", "Left", [(*tube(shaft, .088 + .010 * np.sin(t * 40) * (t < .9), 10, 1, np.tile(X, (40, 1))), wood, .45), (*tube(head, np.interp(q, [0, .3, .8, 1], [.10, .115, .11, .07]), 10, 1, np.tile(X, (26, 1))), wood, .42),
                             (*tube(np.array([[0, .42, .30], [0, .60, .30]]), .112, 14, 1, np.tile(X, (2, 1))), (.70, .54, .26), .3), (*tube(np.array([[0, L - .05, .30], [0, L + .28, .30]]), .125, 12, 1, np.tile(X, (2, 1))), (.07, .07, .07), .85)])
