"""More outfits for wear.py: gowns, school uniforms, street people."""
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from tailor import Piece, ease, even, join, normals, smin, tube, unit, waves
from wear import (SLACKS, TAPERED, X, Y, Z, Foot, arm_line, armhole, ball_cap, barefoot, belt, block, blouse, box, bump, button, clear, cloth_height, curve,
                  flap_pocket, flats, glasses, handbag, head_room, hijab, kemeja, locks, necktie, on_head, outfit, ragged, sandals, shirt_collar, shirt_field,
                  shoes, skirted, sleeve_end, smax, soles, stamp, trousers, undershirt)

ARMS = [s + n for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")]


def tall_room(b, low, wide=6.0, h=.085, deep=2.7):
    """Space from `low` to above the head."""
    return b.room([-wide, low, -deep], [wide, b.base[b.used][:, 1].max() + .6, 3.0], h)


def on_arm(b, P, s):
    """Along the arm, off the bone, and which points belong to this side's arm."""
    t, q = b.arm(P, s)
    return t, q, (t > .16) & (q < 1.4) & (np.sign(P[..., 0]) == (1 if s == "Left" else -1))


def bands(b, colour, straps, sole, thick=.05, wide=.09, rough=.7):
    """Slippers: soles with straps. straps: functions of (u along the foot, x outwards, y up) that are positive on the strap."""
    soles(b, sole, wide, thick)
    for s in ("Left", "Right"):
        t = Foot(b, s); out = 1 if s == "Left" else -1
        r = b.room([t.v[:, 0].min() - .3, t.low - .2, t.heel - .3], [t.v[:, 0].max() + .3, b.at[s + "Foot"][1] + .5, t.toe + .3], .04, .07)

        def on(p, t=t, out=out):
            return np.minimum(np.maximum.reduce([f(t.u(p), (p[..., 0] - t.shape.centroid.x) * out, p[..., 1] - t.low) for f in straps]) * 2, .95 - p[..., 1] + t.low)
        b.add("Straps" + s, r, r.d - .06, 2400, lambda P, N, on=on: (np.array(colour) * (1 + .06 * waves(P, (1.2, 1.2, 1.2), 42))[..., None], -.012 * bump(on(P) - .05, .012)),
              [on, lambda p, t=t: p[..., 1] - t.low - .02], size=512, hide=None, smooth=0, calm=1, thick=.03, turn=.06, rough=rough)


# --- women's wear -----------------------------------------------------------------
@outfit
def gamis_bergo(b):
    """Pink slip-on scarf over a long grey dress with bell sleeves, brown sandals."""
    grey, pink = np.array([.665, .665, .675]), np.array([.80, .53, .565])
    hem = b.ground + .62; seam = b.waist + .45
    r = tall_room(b, hem - .6, h=.095)
    S = shirt_field(b, r, .11, [(0, .10), (.5, .11), (1, .16), (1.4, .24), (1.7, .40), (2, .52)],
                    [(hem - 1, 1.02), (b.knee, .74), (b.hip, .34), (seam - .1, .13), (seam, .10), (b.shoulder - .6, .11)], folds=.06, square=2.15, loose=0, skirt=dict(low=hem, hip=.10, flare=.85, depth=.60, top=.09))

    def crepe(P, N, low):
        x, y = P[..., 0], P[..., 1]
        u = np.arctan2(x, P[..., 2])
        below = (y < seam) * (np.abs(x) < 3)
        h = 1.2 * cloth_height(P, N, b, 301) - .02 * bump(y - seam, .018) * (np.abs(x) < 1.9) - .010 * bump(low(P) - .16, .014) - .010 * armhole(b, P, 1.5)
        h = h + below * .022 * np.sin(u * 26 + 2 * waves(P, (.4, .1, .4), 302)) * ease(-y, -seam, -seam + .1) * (1 - ease(-y, -seam + .2, -seam + 2.2)) - .010 * arm_line(b, P, 1.68, .03)
        return grey * np.ones(P.shape), h
    blouse(b, r, S, hem, crepe, cuff=1.76, name="Robe", curve_=0, tris=14000, size=2048, sp=.75)
    F0 = smin(S, gaussian_filter(S, .4 / r.h) - .06, .3)
    nz = b.at["Neck"][2]

    def drape(p):
        a = np.abs(p[..., 0])
        front = b.shoulder - 1.95 + 1.55 * (a / 1.62) ** 2.4
        back = b.shoulder - 2.55 + 1.95 * (a / 1.62) ** 2.2
        k = ease(p[..., 2], nz - .5, nz + .4)
        o = p[..., 1] - front * k - back * (1 - k)
        return np.minimum(o, 1.86 - a)
    hijab(b, r, F0, pink, drape, folds=.9, tris=12000, over=.10, wrap=False)
    bands(b, (.52, .41, .33), [lambda u, x, y: .10 - np.abs(u - .72 + .05 * x), lambda u, x, y: .10 - np.abs(u - .47 - .05 * x),
                              lambda u, x, y: np.minimum(.09 - np.abs(y - .55), .40 - u)], (.40, .31, .25))


@outfit
def hijab_kemeja(b):
    """Beige wrapped scarf with two tails behind, white shirt with full sleeves, navy trousers, flats, glasses on the head."""
    white, sand = np.array([.92, .92, .93]), np.array([.745, .665, .63])
    hem = b.crotch + .02
    r = tall_room(b, hem - .5)
    S = shirt_field(b, r, .13, [(0, .10), (.5, .14), (1, .23), (1.5, .36), (1.74, .34), (1.85, .10), (2.2, .10)],
                    [(hem - 1, .36), (b.hip, .29), (b.waist, .26), (b.shoulder - .6, .14)], folds=.06, slouch=.07, loose=.85, square=2.2)
    trousers(b, [.175, .195, .245], TAPERED, .55, b.waist - .3, crease=.010, under=(r, S, hem))

    def dobby(P, N, low):
        x, y = P[..., 0], P[..., 1]
        u = np.where(np.abs(N[..., 0]) > .75, P[..., 2], x)
        stitch = (np.abs((u / .17) % 1 - .5) < .055) & ((y / .16 + .5 * (np.floor(u / .17) % 2)) % 1 < .55)
        h = 1.2 * cloth_height(P, N, b, 311) - .012 * arm_line(b, P, 1.83, .03) - .009 * bump(low(P) - .10, .013) - .010 * armhole(b, P, 1.62) - .010 * bump(np.abs(x) - .15, .012) * (N[..., 2] > .1) + .006 * stitch
        a = white * (1 - .10 * stitch)[..., None]
        for i in range(8):
            m, k, _ = button(P, (0, b.shoulder - .6 - i * .5), .045); a[m] = [.70, .69, .70]; h = np.where(m, h + k, h)
        return a, h
    top = blouse(b, r, S, hem, dobby, curve_=.28)
    nz = b.at["Neck"][2]
    ring = lambda p: p[..., 1] - (b.shoulder - .02)
    tails = lambda p: np.minimum(p[..., 1] - (b.shoulder - 2.35 + .25 * np.abs(p[..., 0])), .40 - np.abs(np.abs(p[..., 0]) - .72 - .10 * (b.shoulder - p[..., 1])))
    drape = lambda p: np.minimum(np.where(p[..., 2] > nz, ring(p), np.maximum(ring(p) + .1, tails(p))), 1.75 - np.abs(p[..., 0]))
    hijab(b, r, S, sand, drape, tris=12000)
    glasses(b, (.86, .88, .90), .25, (.62, .56, .50), wide=.30, tall=.25, up=(1.02, .20, -.45), thick=.018, square=2.1)
    handbag(b, [top], r, S, (.50, .41, .34), side="Right", drop=2.9, size=(.86, .62, .28), strap=.07, flare=.45)
    flats(b, (.62, .52, .44), (.42, .34, .28))


def rollers(b, colour=(.10, .085, .08)):
    """Hair wound on plastic rollers: a dark cap of hair with a coil round every roller."""
    r = head_room(b, .05, .14, low=.2, wide=.7)
    ch = b.chin[1]; v = b.base[b.used]; v = v[v[:, 1] > ch + .3]
    top, zc = v[:, 1].max(), (v[:, 2].min() + v[:, 2].max()) / 2 - .10
    line = lambda p: np.where(p[..., 2] > zc - .05, np.maximum(p[..., 1] - ch - 2.02 + .16 * np.abs(p[..., 0]), np.minimum(np.abs(p[..., 0]) - .74, p[..., 1] - ch - .75)), p[..., 1] - ch - .55)
    c = np.array([0, ch + 1.30, zc]); t = np.linspace(.4, 2.6, 140)
    seats = []
    for lat, n, off in ((.10, 8, 0), (.60, 8, .5), (1.06, 5, 0), (1.45, 1, 0)):     # rows from the hairline to the crown
        for i in range(n):
            an = 2 * np.pi * (i + off) / n
            d = np.array([np.cos(lat) * np.sin(an), np.sin(lat), np.cos(lat) * np.cos(an)])
            if d[2] > .35 and lat < .5:                     # not over the face
                continue
            p = c + d * t[(r.at(r.d, c + d * t[:, None]) > .05).argmax()]
            if line(p) < -.02:
                continue
            seats.append((p, d))
    F = r.d - .09 - .05 * waves(r.x, (1.2, 1.2, 1.2), 321)
    hues = [(.72, .10, .12), (.86, .66, .16), (.55, .36, .62)]
    col, coils, rings = np.array(colour), {h: [] for h in range(3)}, []
    w = b.bone(Head=1)
    for k, (p, d) in enumerate(seats):
        side = unit(np.cross(Y, d)) if abs(d[1]) < .97 else X
        o = p + d * .19; half = .33
        a = np.linspace(-half, half, 7)
        rad = .235 * (1 + .10 * np.sin(np.linspace(0, np.pi, 7)))
        rings.append(tube(o + side * a[:, None], rad, 12, 1, np.tile(d, (7, 1))))
        for e in (-1, 1):                                   # the plastic rim and hollow at both ends
            q = np.linspace(0, 2 * np.pi, 16, endpoint=False); up = np.cross(side, d)
            path = o + side * e * (half + .02) + (d * np.cos(q)[:, None] + up * np.sin(q)[:, None]) * .215
            coils[(k * 7 + k // 3) % 3].append(tube(path, .055, 6, 1, np.tile(side, (16, 1)), closed=True))
    strands = lambda P, N: (col * (1 + .35 * np.sin(120 * (P @ unit(np.array([.3, 1, .4])))) * .6 + .1 * waves(P, (2, 2, 2), 322))[..., None], .008 * np.sin(90 * (P @ unit(np.array([.5, 1, .3])))))
    b.covered = lambda p: line(p) > .10
    b.add("HairCap", r, F, 4200, strands, [line], weigh=on_head(b), size=1024, hide=None, smooth=1, thick=.04, turn=.06, rough=.7, fine=0)
    v_, f_ = join(*rings)
    ids = np.repeat(np.arange(len(rings)), 7 * 12)
    ax = np.array([unit(np.cross(Y, d)) if abs(d[1]) < .97 else X for _, d in seats]); near = cKDTree(v_)

    def wound(P, N):
        i = ids[near.query(P.reshape(-1, 3))[1]].reshape(P.shape[:-1])
        s = (P * ax[i]).sum(-1)
        g = np.sin(s * 95) * .5 + .5 * np.sin(s * 41 + i)
        return col * 1.25 * (1 + .35 * g)[..., None], .008 * g
    b.pieces.append(Piece("Coils", v_, f_, np.tile(w, (len(v_), 1)), wound, size=1024, thick=0, rough=.6, fine=0))
    for h, parts in coils.items():
        v_, f_ = join(*parts); b.solid("Roller" + "ABC"[h], v_, f_, w, hues[h], .35)


@outfit
def daster(b):
    """Landlady: white nightgown with lace, a bow and gathered sleeves, hair rollers, a cigarette, slippers."""
    white, line_ = np.array([.93, .92, .90]), np.array([.70, .69, .68])
    hem = b.ground + 2.75; yoke = b.shoulder - 1.05
    r = tall_room(b, hem - .6)
    S = shirt_field(b, r, .11, [(0, .12), (.35, .17), (1, .24), (1.35, .34), (1.55, .30), (1.64, .13), (1.74, .30), (2, .4)],
                    [(hem - 1, .92), (b.knee, .72), (b.hip, .40), (b.waist, .28), (yoke - .1, .14), (yoke, .10), (b.shoulder - .5, .09)], folds=.05, square=2.2, loose=.5, skirt=dict(low=hem, hip=.13, flare=.70, depth=.50, top=.14))
    scoop = lambda p: np.where(p[..., 2] > .2, b.shoulder - .20 + .75 * ease(np.abs(p[..., 0]), .30, 1.15), b.neck - .12 + .15 * ease(np.abs(p[..., 0]), .5, 1.1)) - p[..., 1]

    def lawn(P, N, low):
        x, y, z = np.moveaxis(P, -1, 0)
        front = z > .2
        u = np.arctan2(x, z)
        yk = y - yoke - .22 * ease(np.abs(x), 0, 1.4) * front
        trunk = np.abs(x) < 2.7
        h = 1.2 * cloth_height(P, N, b, 331) - .014 * bump(yk, .018) * trunk
        h = h + .022 * np.sin(u * 30 + 1.5 * waves(P, (.4, .1, .4), 332)) * trunk * ease(-yk, 0, .1) * (1 - ease(-yk, .2, 1.8))
        a = white * np.ones(P.shape)
        s = scoop(P); wave = .035 * np.sin((x + z * np.sign(x)) * 26)
        for at in (.10, .30):                               # lace round the neck
            e = s - at - wave
            a = np.where((np.abs(e) < .014)[..., None], line_, a); h = h + .014 * bump(e, .05)
        frill = y - hem - .72
        a = np.where((np.abs(frill - .03 * np.sin(u * 60)) < .016)[..., None], line_, a)
        h = h - .016 * bump(frill, .02) + .02 * np.sin(u * 44) * (frill < 0) * ease(-frill, 0, .1)
        a = np.where((np.abs(low(P) - .06 - .02 * np.sin(u * 70)) < .012)[..., None], line_, a)
        for i in range(9):
            m, k, _ = button(P, (0, yoke - .55 - i * .56), .05); m = m & front & (y > hem + .7); a[m] = [.74, .73, .71]; h = np.where(m, h + k, h)
        h = h - .010 * bump(np.abs(x) - .13, .012) * front * (y < yoke)
        k = arm_line(b, P, 1.64, .05); h = h - .02 * k
        for side in ("Left", "Right"):
            t, q, on = on_arm(b, P, side); h = h + on * .012 * np.sin(q * 30 + t * 9) * bump(t - 1.62, .12)
        return a, h
    gown = blouse(b, r, S, hem, lawn, top=scoop, cuff=1.74, name="Robe", curve_=0, tris=15000, size=2048, sp=.7)
    # the bow: two loops and two tails
    y0 = yoke - .02
    pos, nn, ww = b.drop(np.array([[0, y0, 3.0]]), np.array([Z]), [gown], 3); o = pos[0] + [0, 0, .06]
    parts = [block(o + [0, 0, .03], (.075, .075, .06), 3, 10, 6)]
    for s in (1, -1):
        q = np.linspace(0, 2 * np.pi, 22, endpoint=False)
        loop = o + np.stack([s * (.20 - .20 * np.cos(q)), .10 * np.sin(q) + .04 * (1 - np.cos(q)), .03 + 0 * q], 1)
        parts.append(tube(loop, .055, 4, .3, np.tile(Z, (22, 1)), closed=True))
        k = np.linspace(0, 1, 14); g = np.stack([s * (.04 + .20 * k), y0 - 1.15 * k, 0 * k + 3], 1)
        p, m, _ = b.drop(g, np.tile(Z, (14, 1)), [gown], 3); parts.append(tube(p + m * .05, .055, 4, .25, m))
    v, f = join(*parts); b.solid("Bow", v, f, ww[0], (.88, .87, .85), .8)
    rollers(b)
    # the cigarette, in the right corner of her mouth
    m = b.base[[407, 468]]; lip = m[0] * .62 + m[1] * .38
    d = unit(np.array([-.55, -.22, 1.0])); p = lip + d * -.06
    v, f = tube(p + d * np.linspace(0, .56, 5)[:, None], .042, 9, 1, np.tile(Y, (5, 1))); b.solid("Cigarette", v, f, b.bone(Head=1), (.94, .93, .90), .8)
    v, f = tube(p + d * np.linspace(.555, .62, 3)[:, None], [.043, .04, .03], 9, 1, np.tile(Y, (3, 1))); b.solid("Ember", v, f, b.bone(Head=1), (.70, .28, .14), .9)
    bands(b, (.40, .33, .25), [lambda u, x, y: np.minimum(.17 - np.abs(u - .60 + .05 * x), .60 - y)], (.33, .27, .21), .09, .10)


# --- things held in the hand --------------------------------------------------------
def grip(b, side):
    """The hollow of the hand: its middle, and unit vectors out of the palm, along the fingers and across the knuckles."""
    h = lambda n: b.at[side + "Hand" + n]
    along = unit(h("Middle1") - h("")); n = unit(np.cross(h("Index1") - h("Pinky1"), along)) * (-1 if side == "Left" else 1)
    across = np.cross(n, along)
    return h("Middle1") + n * .24 + along * .06, n, along, across * np.sign(across @ (h("Index1") - h("Pinky1")))


def held(b, name, side, parts):
    """A prop that only shows during the clips that name it. parts: [(vertices, faces, colour, roughness)] around the origin in (palm, fingers, knuckles)."""
    o, n, a, c = grip(b, side); M = np.stack([n, a, c])
    w = b.bone(**{side + "Hand": 1})
    for i, (v, f, colour, rough) in enumerate(parts):
        v = o + np.asarray(v) @ M
        f = np.asarray(f); f = f if np.linalg.det(M) > 0 else f[:, ::-1]
        b.solid(f"Prop_{name}{i}", v, f, w, colour, rough)


def smoke(b, parts):
    """Something to smoke between the first two fingers of the right hand; it goes with them when they bend. parts: [(tube of (x out of the palm, radius), colour, roughness)]."""
    _, n, _, _ = grip(b, "Right"); at = lambda q: b.at["RightHand" + q]; o = (at("Index2") + at("Index3") + at("Middle2") + at("Middle3")) / 4; w = b.bone(RightHandIndex2=.5, RightHandMiddle2=.5)
    for i, (q, colour, rough) in enumerate(parts):
        v, f = tube(o + np.outer([x for x, _ in q], n), np.array([k for _, k in q]), 12, 1, np.tile(at("Index2") - at("Middle2"), (len(q), 1))); b.solid(f"Prop_Cigarette{i}", v, f, w, colour, rough)


def diploma(b, ribbon):
    """A rolled certificate with a bow, across the right hand."""
    z = np.linspace(-1.25, 1.25, 9)[:, None] * Z
    roll = tube(z, .20, 18, 1, np.tile(X, (9, 1))); core = tube(z * 1.004, .13, 14, 1, np.tile(X, (9, 1)))
    tie = tube(np.linspace(.32, .56, 4)[:, None] * Z, .225, 18, 1, np.tile(X, (4, 1)))
    ends = [tube(np.array([[.20, 0, .44], [.34, s * .16, .46], [.36, s * .38, .40]]), .06, 4, .25, np.tile(X, (3, 1))) for s in (1, -1)]
    held(b, "Diploma", "Right", [(*roll, (.93, .87, .72), .85), (*core, (.80, .72, .56), .9), (*join(tie, *ends), ribbon, .5)])


# --- graduation ----------------------------------------------------------------------
def mortarboard(b, tassel, knot, under=.10):
    """Square academic cap, a corner to the front, tilted back, tassel on the wearer's right."""
    black = np.array([.105, .105, .115])
    r = head_room(b, .055, .14, wide=.8)
    v = b.base[b.used]; top = v[:, 1].max(); ch = b.chin[1]
    zc = b.at["Head"][2] + .35
    edge = lambda p: p[..., 1] - (ch + 2.02 - .42 * ease(-p[..., 2], -zc - .5, .9 - zc)) + .10 * ease(np.abs(p[..., 0]), .3, .9)
    F = r.d - under - .04

    def felt(P, N):
        return black * np.ones(P.shape), -.010 * bump(edge(P) - .10, .014) + .005 * waves(P, (.8, .8, .8), 341) - .012 * bump(P[..., 0], .012) * (P[..., 2] > zc)
    b.covered = lambda p: edge(p) > .12
    b.add("Cap", r, F, 2400, felt, [edge, lambda p: top + .30 - p[..., 1]], weigh=on_head(b), size=512, hide=.2, smooth=1)
    w = b.bone(Head=1)
    a = -.20                                                # leaning back
    M = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    c = np.array([0, top + under + .10, zc - .12]); s = 1.32
    turn = np.array([[np.cos(np.pi / 4), 0, np.sin(np.pi / 4)], [0, 1, 0], [-np.sin(np.pi / 4), 0, np.cos(np.pi / 4)]])
    v_, f_ = block([0, 0, 0], (s, .05, s), 24, 48, 10)
    place = lambda q: (np.asarray(q) @ turn.T if len(np.shape(q)) > 1 else turn @ q) @ M.T + c
    b.pieces.append(Piece("Board", place(v_), f_, np.tile(w, (len(v_), 1)), lambda P, N: (black * np.ones(P.shape), .004 * waves(P, (1.5, 1.5, 1.5), 342)), size=512, thick=0, rough=.85))
    btn = block(c + M @ np.array([0, .08, 0]), (.10, .05, .10), 2.5, 14, 6)
    rim = c + M @ np.array([-1.18, .07, .55]); out = rim + [-.06, -.10, .02]
    low = out - [0, 1.05, 0]
    cord = tube(np.vstack([c + M @ np.array([0, .10, 0]), c + M @ np.array([-.6, .085, .28]), rim, out, low]), .028, 6, 1, np.tile(Z, (5, 1)))
    y = np.linspace(0, .95, 12)
    fringe = tube(low - y[:, None] * Y, np.interp(y, [0, .06, .2, .95], [.07, .085, .10, .125]) * (1 + .0 * y), 12, 1, np.tile(Z, (12, 1)))
    b.solid("Tassel", *join(cord, fringe), w, tassel, .75)
    b.solid("TasselKnot", *join(tube(low - np.linspace(.10, .24, 3)[:, None] * Y, .105, 12, 1, np.tile(Z, (3, 1)))), w, knot, .4)
    b.solid("CapButton", *btn, w, black, .7)


def gown(b, r, hem, cuff_colour=None, open_=None, folds=.085, sleeve=1.80, neck_drop=.42):
    """A wide academic gown. open_(y): half width of the front opening, or None for a closed front."""
    black = np.array([.095, .095, .105])
    G = shirt_field(b, r, .20, [(0, .17), (.5, .24), (1, .40), (1.5, .62), (1.8, .80), (2.1, .95)],
                    [(hem - 1, .66), (b.knee, .50), (b.hip, .24), (b.waist, .20), (b.shoulder - .5, .18)], neck=.12, shoulder=.17, folds=folds, slouch=.09, square=2.25)
    nz = b.at["Neck"][2]
    top = lambda p: b.neck + .34 - neck_drop * ease(p[..., 2], -.4, .9) - p[..., 1]
    gap = lambda p: np.where(p[..., 2] > nz + .1, np.abs(p[..., 0]) - open_(p[..., 1]), 9) if open_ else np.full(p.shape[:-1], 9.0)

    def cloth(P, N, low):
        x, y, z = np.moveaxis(P, -1, 0)
        a = black * (1 + .06 * waves(P, (.6, .3, .6), 351))[..., None]
        u = np.arctan2(x, z)
        yoke = np.where(z < nz, y - (b.shoulder - .75), 9)
        h = 1.3 * cloth_height(P, N, b, 352) - .012 * bump(low(P) - .16, .014) - .016 * bump(yoke, .016) * (np.abs(x) < 1.7)
        h = h + .020 * np.sin(u * 34 + 1.5 * waves(P, (.4, .1, .4), 353)) * (z < nz) * (np.abs(x) < 2) * ease(-yoke, 0, .1) * (1 - ease(-yoke, .3, 3))
        if open_:
            h = h - .010 * bump(gap(P) - .16, .013)
        else:
            h = h - .016 * bump(x, .014) * (z > nz)
        if cuff_colour is not None:
            for s in ("Left", "Right"):
                t, q, on = on_arm(b, P, s); band = on & (t > sleeve - .24)
                a = np.where(band[..., None], cuff_colour, a); h = h - .014 * bump(t - sleeve + .24, .012) * on
        return a, h
    def wrist(p):                                           # wide sleeves reach further from the bone than sleeve_end looks
        out = np.full(p.shape[:-1], 9.0)
        for s in ("Left", "Right"):
            t, q = b.arm(p, s); out = np.where((t > 1.2) & (q < 2.6) & (np.abs(p[..., 0]) > 2.2), np.minimum(out, (sleeve - t) * 2.4), out)
        return out
    p = blouse(b, r, G, hem, cloth, top=top, cuff=sleeve, name="Gown", curve_=0, tris=15000, size=2048, clips=(gap, wrist), sp=.6)
    return p, G


def stole(b, r, G, inner, outer, low, back, paint, point=.42, lift=.07, name="Stole"):
    """A band round the neck that hangs down both sides of the front. inner, outer: half widths by height; back(x): its lower edge behind."""
    nz = b.at["Neck"][2]

    def on(p):
        x, y = np.abs(p[..., 0]), p[..., 1]
        i, o = inner(y), outer(y); m = (i + o) / 2
        front = np.minimum.reduce([x - i, o - x, (y - low - point * np.abs(x - m) / np.maximum((o - i) / 2, .1)) * .8])
        behind = np.minimum(y - back(x), o - x)
        k = ease(p[..., 2], nz - .10, nz + .10)
        return front * k + behind * (1 - k)
    top = lambda p: b.neck + .30 - .36 * ease(p[..., 2], -.4, .9) - p[..., 1]
    arm = lambda p: np.where(p[..., 1] < b.shoulder - .2, 2.0 - np.abs(p[..., 0]), 9)
    b.add(name, r, G - lift, 16000, lambda P, N: paint(P, N, on(P)), [on, top, arm], weigh=skirted(b, .4), size=2048, calm=8, hide=None, thick=.03, turn=.06, rough=.6, smooth=1)


@outfit
def wisudawan(b):
    """Graduate: open black gown with blue cuffs and stole over a white shirt, tie and black trousers."""
    y = b.waist + .02; blue = np.array([.10, .30, .62])
    hem = b.ground + 3.0
    r0 = b.room([-6.2, y - .9, -2.4], [6.2, b.neck + 1.2, 2.9], .085)
    trousers(b, [.115, .115, .125], SLACKS, .30, y + .16, rise=.09, crease=.012)
    shirt, S = kemeja(b, r0, [.91, .92, .94], y - .1, tuck=y, sleeve=1.97, buttons=(.80, .81, .84), pockets=(), neck_v=.0, close=.30, loose=.35,
                      arms=[(0, .05), (.5, .06), (1, .08), (1.6, .09), (1.9, .10), (2.2, .10)], chest=.08,
                      rooms=[(y - .5, .03), (y, .04), (y + .25, .05), (y + .7, .08), (b.waist + .9, .09), (b.shoulder - .5, .08)])
    necktie(b, [shirt], [.085, .09, .10], y + .02)
    belt(b, y, out=.22)
    r = tall_room(b, hem - .6, 6.3, .09)
    half = lambda h: np.interp(h, [b.ground, b.hip, b.shoulder - .6, b.neck + .2], [1.0, .84, .74, .62])
    _, G = gown(b, r, hem, blue, half)
    G = np.minimum(G, r.d - .20)
    word = stamp("LULUS", (0, 0), .15)

    def silk(P, N, on):
        x, h_ = P[..., 0], P[..., 1]
        a = blue * (1.12 + .20 * waves(P, (.5, .35, .5), 361))[..., None]
        m = word(x + 1.24, h_ - b.crotch - .95) * (P[..., 2] > 0)
        a = a * (1 - m[..., None]) + np.array([.93, .80, .38]) * m[..., None]
        return a, .5 * cloth_height(P, N, b, 362) - .010 * bump(on - .07, .012) - .014 * bump(x, .012) * (P[..., 2] < 0)
    stole(b, r, G, lambda h: half(h) - .03, lambda h: np.interp(h, [b.crotch, b.shoulder - 1, b.shoulder + .3, b.neck + .2], [1.66, 1.56, 1.36, 1.2]), b.crotch + .05,
          lambda x: b.shoulder - .10 + .42 * x, silk)
    diploma(b, tuple(blue))
    mortarboard(b, (.10, .28, .60), (.85, .66, .22), .16)
    shoes(b, (.035, .033, .033), (.03, .03, .03), top=.80, low=.42, mouth=.46, rough=.32)


def medal(b, over, r, F, colour, low):
    """A gold medal on a striped ribbon."""
    from wear import lanyard
    lanyard(b, over, r, F, colour, low, width=.20, half=.70, back=b.neck + .30)
    pos, nn, ww = b.drop(np.array([[0, low - .16, 3.0]]), np.array([Z]), over, 3); o = pos[0] + [0, 0, .07]
    q = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    rows = [np.stack([rad * np.cos(q), rad * np.sin(q), 0 * q + z], 1) for rad, z in ((.27, -.03), (.29, 0), (.27, .035), (.22, .02), (.20, .03))]
    v = np.vstack(rows + [[[0, 0, .045]]]) + o
    f = [(i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28) for i in range(4) for j in range(28)] + [(i * 28 + j, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j) for i in range(4) for j in range(28)] + [(4 * 28 + j, 4 * 28 + (j + 1) % 28, 140) for j in range(28)]
    b.solid("Medal", v, np.array(f), ww[0], (.86, .66, .22), .3)


@outfit
def wisudawati(b):
    """Graduate: closed black gown, white stole with blue edges, medal, blue scarf under the cap, grey songket skirt."""
    navy, white, sky = np.array([.20, .28, .52]), np.array([.92, .93, .97]), np.array([.36, .62, .86])
    hem = b.ground + 3.1; low = b.ground + 1.25
    r = tall_room(b, low - .6, 6.2, .09)
    skirt = b.trunk(r.x, curve([(low - 1, .30), (b.knee, .30), (b.hip, .16)]), square=2.2, loose=lambda y: ease(-y, -b.hip, -b.knee))

    def songket(P, N):
        u = np.arctan2(P[..., 0], P[..., 2]) * 1.5; y = P[..., 1] - low
        band = y < .62
        g = np.where(band, .31, .46); p_, q_ = (u + y) / g, (u - y) / g
        a_, c_ = np.abs(p_ % 1 - .5), np.abs(q_ % 1 - .5); m = np.maximum(a_, c_)
        ink = ((m > .43) | (np.abs(m - .24) < .045) | (m < .08)).astype(float) * .75
        ink = np.where(np.abs(y - .66) < .035, 1, np.where(np.abs(y - .12) < .03, 1, ink))
        ink = ink * (.85 + .15 * waves(P, (2, 2, 2), 371))
        base = np.array([.60, .605, .62]) * (1 + .03 * waves(P, (.6, .3, .6), 372))[..., None]
        wrap = bump(P[..., 0] - .55, .014) * (P[..., 2] > 0)
        return base * (1 - ink[..., None]) + np.array([.80, .805, .82]) * ink[..., None], .004 * ink - .02 * wrap + .6 * cloth_height(P, N, b, 373)
    b.add("Robe", r, skirt, 5000, songket, [lambda p: p[..., 1] - low, lambda p: hem + 1.1 - p[..., 1]], weigh=skirted(b, .85), size=1024, hide=None, calm=8)
    robe, G = gown(b, r, hem, None, None, neck_drop=.60)
    crest = lambda P, x0, y0: np.hypot((P[..., 0] - x0) / .23, (P[..., 1] - y0) / .27)
    words = [stamp(t, (0, 0), s) for t, s in (("WISUDA", .105), ("SARJANA", .095), ("CUM LAUDE", .085))]

    def satin(P, N, on):
        x, y = P[..., 0], P[..., 1]; front = P[..., 2] > b.at["Neck"][2]
        a = white * np.ones(P.shape)
        edge = np.where(front & (y < b.shoulder - .35), 9, on)              # blue border on the shoulders and behind
        a = np.where((edge < .22)[..., None], sky, a)
        ink = 0 * x
        for sx in (-1.12, 1.12):
            c_ = crest(P, sx, b.shoulder - 1.5)
            ink = np.maximum(ink, ((np.abs(c_ - .92) < .07) | (np.abs(c_ - .66) < .04) | (np.abs(P[..., 0] - sx) + np.abs(P[..., 1] - b.shoulder + 1.5) < .10)) * 1.0)
            for w, dy in zip(words, (2.05, 3.2, 3.9)):
                ink = np.maximum(ink, w(x - sx, y - b.shoulder + dy))
        ink = (ink * front)[..., None]
        return a * (1 - ink) + np.array([.22, .30, .58]) * ink, .4 * cloth_height(P, N, b, 374) - .010 * bump(on - .07, .012) - .010 * bump(edge - .22, .012)
    out = lambda h: np.interp(h, [b.crotch, b.shoulder - 1.2, b.shoulder - .3, b.shoulder + .3], [1.62, 1.58, 1.72, 1.66])
    stole(b, r, G, lambda h: np.interp(h, [b.crotch, b.shoulder - 1.2, b.neck + .2], [.70, .62, .42]), out, b.crotch - .45, lambda x: b.shoulder - 1.15 + 0 * x, satin)
    F = G - .07
    medal(b, [p for p in b.pieces if p.name in ("Gown", "Stole")], r, F, tuple(sky), b.shoulder - 2.35)
    ring = lambda p: p[..., 1] - (b.shoulder + .22)
    scarf, _ = hijab(b, r, G - .05, navy, ring, tris=9000, over=.08)
    diploma(b, (.72, .12, .12))
    mortarboard(b, (.08, .08, .09), (.10, .10, .11), .36)
    b.covered = lambda p: np.ones(len(p), bool)
    bands(b, (.90, .89, .87), [lambda u, x, y: .055 - np.abs(u - .72), lambda u, x, y: .05 - np.abs(u - .50 - .12 * x),
                              lambda u, x, y: np.minimum(.06 - np.abs(y - .80 - .25 * u), .62 - u)], (.86, .85, .83), .10, .06, .5)


# --- street people -------------------------------------------------------------------
@outfit
def silver(b):
    """Street performer painted silver: torn shorts, bare feet, a tin for the money."""
    tone = np.array([.62, .64, .67])
    y = b.waist - .28
    torn = lambda p: .20 * ragged(np.arctan2(p[..., 0] - np.sign(p[..., 0]) * 1.1, p[..., 2]) / (2 * np.pi) + .5 * (p[..., 0] > 0), 11, 7)

    def painted(P, N, c, h):
        x, yy = P[..., 0], P[..., 1]
        for s in (-1, 1):                                   # slanted front pockets, patch pockets behind
            h = h - .014 * bump((x * s - 1.25) * .8 + (yy - y + .75) * .45, .014) * (N[..., 2] > .1) * (yy > y - 1.25)
            e = np.maximum(np.abs(x - s * .85) - .40, np.abs(yy - b.hip + .30) - .42); h = h + (N[..., 2] < -.2) * (.010 * (e < 0) - .014 * bump(e, .014))
        return tone * (1 + .10 * waves(P, (.5, .5, .5), 381) + .06 * waves(P, (1.6, .8, 1.6), 382))[..., None], h * 1.5
    trousers(b, tone, [(0, .06), (.4, .09), (.8, .12), (1.1, .13)], b.knee - b.ground + .12, y, folds=.06, paint=painted, edge=torn, tris=8000)
    belt(b, y - .16, tuple(tone * .9), tuple(tone), half=.15, out=.17, plate=(.10, .10))
    barefoot(b)
    # the tin, hanging from the fingers of his left hand
    o, n, a, c = grip(b, "Left")
    q = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    ends = o + a * .95 + n * .02
    prof = [(.0, .56), (.36, .56), (.40, .62), (.42, .58), (.40, .54), (.40, .24), (.42, .21), (.40, .18), (.40, -.18), (.42, -.21), (.40, -.24), (.40, -.54), (.42, -.58), (.38, -.62), (0, -.60)]
    v = np.array([ends + (n * np.cos(j) + c * np.sin(j)) * rad - a * k for rad, k in prof for j in q])
    f = np.array([t for i in range(len(prof) - 1) for j in range(28) for t in ((i * 28 + j, (i + 1) * 28 + j, (i + 1) * 28 + (j + 1) % 28), (i * 28 + j, (i + 1) * 28 + (j + 1) % 28, i * 28 + (j + 1) % 28))])
    if (normals(v, f)[7 * 28:8 * 28] * (v[7 * 28:8 * 28] - ends)).sum() < 0:
        f = f[:, ::-1]
    b.solid("Tin", v, f, b.bone(LeftHand=1), tone, .3)


def cargo_paint(b, dirt=0):
    def paint(P, N, c, h):
        cy = b.crotch - 1.15; side = np.abs(N[..., 0]) > .35
        e = np.maximum(np.abs(P[..., 2] - .05) - .52, np.abs(P[..., 1] - cy) - .62); fl = np.maximum(np.abs(P[..., 2] - .05) - .55, np.abs(P[..., 1] - cy - .56) - .17)
        c = c * (1 - .12 * side * (np.abs(e) < .02))[..., None]
        if dirt:
            k = np.clip(waves(P, (.45, .45, .45), 391) * .6 + .5 * waves(P, (1.2, 1.2, 1.2), 392) - .25, 0, 1) * dirt * ease(b.hip - P[..., 1], 0, 2)
            c = c * (1 - k[..., None]) + np.array([.30, .24, .19]) * k[..., None]
        return c, h + side * (.024 * (e < 0) + .022 * (fl < 0) - .018 * bump(e, .016) - .018 * bump(fl, .014) - .012 * bump(P[..., 2] - .05, .02) * (e < 0) * (fl > 0))
    return paint


@outfit
def parkir(b):
    """Parking attendant: orange vest over a grey T-shirt, worn cargo trousers, sandals, black cap, long curly hair, a whistle."""
    grey, orange = np.array([.46, .45, .46]), np.array([.93, .42, .10])
    hem = b.crotch + .05; nz = b.at["Neck"][2]
    r = b.room([-5.4, hem - .5, -2.5], [5.4, b.base[b.used][:, 1].max() + .6, 2.9], .085)
    S = shirt_field(b, r, .10, [(0, .08), (.4, .14), (.8, .20), (1.2, .22)], [(hem - 1, .24), (b.hip, .21), (b.waist, .19), (b.shoulder - .5, .10)], folds=.05, loose=.75)
    trousers(b, [.185, .18, .18], [(0, .07), (.5, .10), (1, .15), (1.4, .16), (1.8, .22), (2, .20)], .34, b.waist - .2, paint=cargo_paint(b, .55), folds=.05, break_=.05, under=(r, S, hem + .05))
    crew = lambda p: b.neck + .16 - .42 * ease(p[..., 2], -.3, .9) - p[..., 1]
    low = lambda p: p[..., 1] - hem
    tee = b.add("Tee", r, S, 8000, lambda P, N: (grey * (1 + .04 * waves(P, (.6, .6, .6), 393))[..., None], cloth_height(P, N, b, 394) - .010 * bump(crew(P) - .15, .014) - .008 * bump(low(P) - .12, .013) - .009 * arm_line(b, P, .80, .03)),
                [crew, low, sleeve_end(b, .86, .4)], weigh=skirted(b, .3), size=1024, calm=8)
    V = S - .10
    body_ = lambda p: np.interp(p[..., 1], [b.shoulder - 1.75, b.shoulder - 1.25, b.shoulder - .4, b.shoulder + .3], [2.45, 1.84, 1.72, 1.56]) - np.abs(p[..., 0])
    vee = lambda p: np.where(p[..., 2] > nz + .05, np.maximum(np.abs(p[..., 0]) - np.interp(p[..., 1], [b.shoulder - 1.30, b.neck + .2], [.09, .74]), b.shoulder - 1.30 - p[..., 1]), b.neck + .02 - p[..., 1])
    vlow = lambda p: p[..., 1] - hem - .28
    letter, word = stamp("P", (.98, b.shoulder - 1.02), .27), stamp("PARKIR", (.98, b.shoulder - 1.42), .085)

    def mesh_(P, N):
        x, y = P[..., 0], P[..., 1]; front = P[..., 2] > nz
        a = orange * (1 + .05 * waves(P, (.5, .4, .5), 395))[..., None]
        k = np.clip(waves(P, (.7, .7, .7), 396) - .35, 0, 1)[..., None] * .35 * front[..., None] * (y < b.shoulder - 1.2)[..., None]
        a = a * (1 - k) + np.array([.55, .30, .12]) * k
        edge = np.minimum.reduce([body_(P), np.where(np.abs(vee(P)) < 5, np.abs(vee(P)), 9), vlow(P)])
        h = cloth_height(P, N, b, 397) - .012 * bump(edge - .10, .014)
        a = np.where((edge < .085)[..., None], .07, a)
        z_ = front & (np.abs(x) < .05) & (y < b.shoulder - 1.25)
        a = np.where(z_[..., None], .09 + .22 * (np.sin(y * 90) > 0)[..., None], a); h = h - .012 * bump(np.abs(x) - .11, .012) * front * (y < b.shoulder - 1.2)
        sq = np.maximum(np.abs(x - .98), np.abs(y - b.shoulder + 1.02)) - .25; m = (sq < 0) & front
        a = np.where(m[..., None], [.16, .24, .36], a); h = h + .008 * m
        ink = letter(x, y) * m; a = a * (1 - ink[..., None]) + .95 * ink[..., None]
        ink = word(x, y) * front; a = a * (1 - ink[..., None]) + .08 * ink[..., None]
        pk = np.abs((np.abs(x) - 1.05) * .97 + (y - hem - 1.25) * .22); al = np.abs(y - hem - 1.25)
        w_ = front & (pk < .06) & (al < .52); a = np.where(w_[..., None], orange * .72, a); h = h + .010 * w_ - .014 * bump(pk - .06, .012) * (al < .54) * front
        return a, h
    vest = b.add("Vest", r, V, 9000, mesh_, [body_, vee, vlow, lambda p: b.neck + .30 - p[..., 1]], weigh=skirted(b, .3), size=2048, calm=8, hide=None)
    from wear import lanyard
    lanyard(b, [vest, tee], r, V, (.66, .10, .12), b.shoulder - 1.45, width=.055, half=.60)
    pos, _, ww = b.drop(np.array([[0, b.shoulder - 1.62, 3.0]]), np.array([Z]), [vest, tee], 3); o = pos[0] + [0, 0, .13]
    parts = [block(o, (.13, .13, .08), 2.4, 16, 8), block(o + [.17, .09, 0], (.13, .045, .06), 5, 12, 6)]
    b.solid("Whistle", *join(*parts), ww[0], (.80, .10, .10), .35)
    over = ball_cap(b, (.115, .115, .12))
    locks(b, r, np.minimum(S, r.d - .02), (.105, .09, .085), end=b.shoulder - .45, below=lambda p: .10 - over(p))
    bands(b, (.16, .13, .11), [lambda u, x, y: .13 - np.abs(u - .70 + .08 * x), lambda u, x, y: .11 - np.abs(u - .43), lambda u, x, y: np.minimum(.10 - np.abs(y - .60), .40 - u)], (.12, .10, .09), .10, .09)
    phone = block([.10, .10, .10], (.05, .46, .80), 6, 24, 10); lens = [block([.17, .28 - .22 * (i % 2), .66 - .20 * (i // 2)], (.03, .09, .09), 2.4, 12, 6) for i in range(3)]
    q = lambda p: (np.stack([p[0][:, 0], p[0][:, 2] * 1.0, p[0][:, 1]], 1), p[1][:, ::-1])          # stand it along the fingers
    held(b, "Phone", "Right", [(*q(phone), (.92, .42, .14), .35), (*q(join(*lens)), (.05, .05, .06), .15)])
    notes = [block([.02 + .035 * i, .30 + .03 * np.sin(i * 2.1), .0 + .03 * np.cos(i * 1.7)], (.014, .72, .34), 14, 16, 6) for i in range(5)]
    held(b, "Money", "Left", [(*join(*notes[::2]), (.62, .72, .66), .85), (*join(*notes[1::2]), (.72, .78, .74), .85), (*block([.09, .30, 0], (.105, .10, .355), 10, 16, 6), (.86, .78, .62), .8)])


# --- school ---------------------------------------------------------------------------
def tidy_hair(b, r, S, style, colour=(.125, .10, .09)):
    """A child's hair as one combed shell. style: "kuncir" (centre parting, ponytail), "bob" (fringe, to the chin, a pink clip),
    "cepak" (crew cut) or "poni" (short, with a fringe swept to one side)."""
    x, y, z = np.moveaxis(r.x, -1, 0)
    ch = b.chin[1]; v = b.base[b.used]; v = v[v[:, 1] > ch + .3]
    top, zc = v[:, 1].max(), (v[:, 2].min() + v[:, 2].max()) / 2 - .10
    d = gaussian_filter(r.skin, .16 / r.h); wide = np.abs(v[:, 0]).max(); col = np.array(colour)
    ky = ch + 1.10; nape = v[np.abs(v[:, 1] - ky) < .15][:, 2].min(); knot = np.array([0, ky, nape - .12])
    near = lambda p: wide + .35 - np.abs(p[..., 0])         # the head only, not the arms
    if style == "bob":
        F = d - .15 - .10 * ease(y, top - .7, top)
        k = ease(ch + 1.8 - y, 0, 1.5); an = np.arctan2(x, z - zc)
        a, c = wide * (.80 + .26 * k) + .05, (v[:, 2].max() - v[:, 2].min()) / 2 * (.74 + .24 * k)
        fall = (np.sqrt((x / a) ** 2 + ((z - zc + .05) / c) ** 2) - 1) * a - .03 * np.sin(an * 17 + 2 * np.sin(y * 2)) * k
        F = smin(np.maximum(F, ch + .5 - y), smax(fall, y - ch - 1.75, .3), .22)
        tips = lambda p: p[..., 1] - (ch + .30 + .05 * np.sin(np.arctan2(p[..., 0], p[..., 2] - zc) * 11) + .03 * np.sin(np.arctan2(p[..., 0], p[..., 2] - zc) * 23 + 1))
        face_ = lambda p: np.where(p[..., 2] > zc + .12, smax(np.abs(p[..., 0]) - .80 + .06 * ease(ch + 1.0 - p[..., 1], 0, .8), p[..., 1] - (ch + 1.96 + .22 * np.clip(p[..., 0] + .1, -1, 1) + .025 * np.sin(p[..., 0] * 15)), .10), 3)
        clips = [tips, face_, near]
    elif style == "kuncir":
        F = d - .085 - .05 * ease(y, top - .7, top) + .05 * bump(x, .05) * ease(y, top - .8, top - .2) * (z > zc - .6)

        def edge(p):
            u = np.abs(p[..., 0]); front = np.maximum(ch + 2.30 - .50 * u - 2.9 * np.maximum(u - .46, 0) ** 1.6, ch + 1.42)
            back = ch + 1.55 - .95 * ease(zc - .10 - p[..., 2], .0, .55)
            t = ease(p[..., 2], zc - .22, zc + .12)
            return np.minimum(p[..., 1] - back * (1 - t) - front * t, near(p))
        t = np.linspace(0, 1, 40)
        tail = knot + np.stack([.30 * t ** 2, .10 * np.sin(t * 2.6) - 1.75 * t ** 1.25, -.40 * np.sin(np.minimum(t * 2.2, 1.9)) + .22 * t ** 2], 1)
        rad = np.interp(t, [0, .06, .25, .6, .9, 1], [.13, .16, .27, .24, .12, .03])
        q, i = cKDTree(tail).query(r.x.reshape(-1, 3), distance_upper_bound=.9)
        lump = .03 * np.sin(np.arctan2(x, z + .6) * 9 + y * 1.5)
        T_ = np.where(np.isfinite(q), q - rad[np.minimum(i, 39)], 9).reshape(x.shape) + lump
        F = smin(np.maximum(F, -np.minimum(edge(r.x), .3)), T_, .10)
        behind = lambda p: (p[..., 2] < knot[2] + .16) & (np.abs(p[..., 0]) < .7) & (p[..., 1] < ky + .2)
        clips = [lambda p: np.where(behind(p), 9, edge(p))]
    else:
        long_ = style == "poni"
        F = d - (.115 if long_ else .08) - (.11 if long_ else .06) * ease(y, top - .8, top - .1) - .03 * long_ * waves(r.x, (1.2, .5, .8), 411)

        def edge(p):
            x_, u = p[..., 0], np.abs(p[..., 0])
            if long_:                                       # swept down towards his right temple
                front = ch + 1.98 + .30 * np.clip(x_ + .15, -.6, .9) + .045 * np.sin(x_ * 13) + .6 * bump(x_ - .34, .13) * .35
            else:
                front = ch + 2.10 - .10 * u + .02 * np.sin(x_ * 21)
            side = ch + (1.30 if long_ else 1.42)           # in front of the ear, over it, behind it
            front = front + (side - front) * ease(u, .66, .80)
            over = ch + 1.72
            back = ch + 1.50 - .75 * ease(zc - .30 - p[..., 2], 0, .35)
            t, s = ease(p[..., 2], zc + .10, zc + .26), ease(p[..., 2], zc - .42, zc - .24)
            return np.minimum(p[..., 1] - (back * (1 - s) + over * s * (1 - t) + front * t), near(p))
        clips = [edge]
    rg = np.random.default_rng(2); prof = [gaussian_filter(rg.normal(size=8192), g) for g in (1.0, 3, 12)]; prof = [q / q.std() for q in prof]
    grain = lambda at: sum(np.interp(at % 8191, np.arange(8192), q) * m for q, m in zip(prof, (.62, .28, .14)))
    crown = np.array([.10, top, zc - .35])

    def combed(P, N):
        x, y, z = np.moveaxis(P, -1, 0)
        an = np.arctan2(x, z - zc); part = 0 * x
        if style == "bob":
            up = ease(N[..., 1], .25, .9)                   # out from the crown, then straight down
            u = an * 1.5; g_ = grain(u * 260 + 5 * np.sin(y * 2)) * (1 - up) + grain(u * 260) * up
        elif style == "kuncir":                             # every strand runs back to the knot
            e = P - knot; u = np.arctan2(np.abs(e[..., 0]) + .02, e[..., 1] + .6) * 1.6
            g_ = np.where(z < knot[2] + .10, grain(np.arctan2(x, z + .9) * 700 + 9 * np.sin(y * 2)), grain(u * 420 + 900 * (x > 0)))
            part = bump(x, .022) * (y > top - .75) * (z > zc - .5)
        else:                                               # out from the whorl, bent to one side
            e = P - crown; far = np.hypot(e[..., 0], e[..., 2]) + np.maximum(-e[..., 1], 0)
            g_ = grain((np.arctan2(e[..., 0], e[..., 2]) + (.45 if style == "poni" else .10) * far) * (330 if style == "poni" else 520) + 6 * np.sin(far * (5 if style == "poni" else 14)))
        shine = bump(N[..., 1] - .62, .16) * (.35 if style == "cepak" else 1)
        c = col * (.88 + .10 * g_ + .55 * shine)[..., None] * (1 - .5 * part)[..., None]
        return c, (.006 if style == "poni" else .0035) * g_ - .03 * part
    head_only = lambda v, w: b.bone(Head=1) * (k := ease(v[:, 1], ch - .4, ch + .3)[:, None]) + (w * .4 + b.bone(Spine2=.6, Neck=.4) * .6) * (1 - k)
    b.covered = lambda p: np.ones(len(p), bool)
    b.add("Locks", r, F, 11000, combed, clips, size=1024, hide=None, calm=10, thick=.02, turn=.03, rough=.8 if style == "cepak" else .55, fine=0, weigh=head_only, smooth=1,
          allow=lambda q, w: sum(w[:, b.J[n]] for n in ARMS) < .1)
    w = b.bone(Head=1); pink = (.88, .34, .52)
    if style == "bob":                                      # a snap clip above her left temple
        pos = np.array([.80, ch + 2.08, zc + .75])
        for _ in range(30):
            g = unit(np.array([(r.at(F, (pos + e * r.h)[None]) - r.at(F, (pos - e * r.h)[None]))[0] for e in np.eye(3)])); pos = pos + g * (.03 - r.at(F, pos[None])[0])
        e = unit(np.cross(g, unit(np.array([.55, 1, -.2])))); f_ = np.cross(e, g)
        q = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        drop = pos + e * (np.sin(q) * (.07 + .03 * np.cos(q)))[:, None] + f_ * (np.cos(q) * .20)[:, None] + g * .01
        b.solid("HairClip", *tube(drop, .026, 6, .7, np.tile(g, (24, 1)), closed=True), w, pink, .3)
    elif style == "kuncir":
        q = np.linspace(0, 2 * np.pi, 20, endpoint=False); at = tail[2]; ax = unit(tail[4] - tail[0]); e1 = unit(np.cross(ax, X)); e2 = np.cross(ax, e1)
        b.solid("HairTie", *tube(at + (e1 * np.cos(q)[:, None] + e2 * np.sin(q)[:, None]) * .19, .055, 8, 1, np.tile(ax, (20, 1)), closed=True), w, (.72, .13, .15), .7)


def school_bag(b, top, r, F, colour, size=(1.02, 1.22, .50), drop=1.05):
    """A backpack with a front pocket and two padded straps."""
    c = np.array(colour); sh = b.shoulder
    back = top.outer[0]; back = back[np.abs(back[:, 0]) < .9]
    half = np.array(size); y = sh - drop
    z = back[np.abs(back[:, 1] - y) < 1.0][:, 2].min() - half[2] + .06
    v, f = block([0, y, z], half, 5, 32, 16)
    v[:, 2] -= .16 * np.cos((v[:, 1] - y) / half[1] * 1.3) * (v[:, 2] < z)

    def canvas(P, N):
        x, yy = P[..., 0], P[..., 1] - y; rear = P[..., 2] < z
        a = c * (1 + .04 * waves(P, (1, 1, 1), 401))[..., None]; h = .010 * waves(P, (.6, .6, .6), 402)
        e = np.maximum(np.abs(x) - .72, np.abs(yy + .42) - .55)
        a = np.where(((e < 0) & rear)[..., None], a * .90, a); h = h + rear * (.02 * (e < 0) - .024 * bump(e, .02))
        zip_ = np.minimum(np.abs(yy + .05) + 9 * (np.abs(x) > .60), np.abs(np.abs(P[..., 2] - z + .16)) + 9 * (yy < -.6))
        a = np.where((zip_ < .035)[..., None], c * .45, a); h = h - .012 * bump(zip_ - .05, .014)
        return a, h
    b.pieces.append(Piece("Backpack", v, f, np.tile(b.bone(Spine2=.6, Spine1=.4), (len(v), 1)), canvas, size=1024, thick=0, rough=.75))
    parts, ws = [], []
    for s in (1, -1):
        n = 26; t = np.linspace(0, 1, n)
        g = np.stack([s * (.98 + .20 * ease(t, .35, 1)), sh + .42 - 1.95 * t, 0 * t + 3], 1)
        pos, nn, _ = b.drop(g, np.tile(Z, (n, 1)), [top], 3); ok = ~np.isnan(pos[:, 0]); pos, nn = pos[ok], nn[ok]
        up = np.stack([np.full(8, s * .98), 0 * np.arange(8) + 7, np.linspace(z + half[2], pos[0, 2], 8, endpoint=False)], 1)
        over, n2, _ = b.drop(up, np.tile(Y, (8, 1)), [top], 7); ok = ~np.isnan(over[:, 0])
        tail = np.array([[s * 1.30, sh - 1.75, z + half[2] + .55], [s * .95, sh - 1.80, z + half[2] - .05]])
        path = np.vstack([over[ok] + n2[ok] * .05, pos + nn * .05, tail]); m = np.vstack([n2[ok], nn, [[s, 0, 0], [s, 0, 0]]])
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; k = np.linspace(0, d[-1], 40)
        path = gaussian_filter(np.stack([np.interp(k, d, path[:, i]) for i in range(3)], 1), (1.2, 0)); m = unit(np.stack([np.interp(k, d, m[:, i]) for i in range(3)], 1))
        path = clear(r, F, path, .05)
        v, f = tube(path, .15, 6, .3, m); parts.append((v, f))
        w = b.body.weights(path, lambda p, w: sum(w[:, b.J[n]] for n in ARMS) + w[:, b.J["Head"]] < .3); ws.append(even(np.repeat(w, 6, 0), f, 8, .7))
    v, f = join(*parts); b.solid("BagStrap", v, f, np.vstack(ws), c * .85, .75)


def lap(b, spread=.9):
    """A skirt that reaches below the knees and stays closed when its wearer sits: across both thighs, then straight down in front."""
    def weigh(v, w):
        w = np.zeros_like(w); y = v[:, 1]; t = ease(b.hip + .25 - y, 0, 1.0); l = ease(b.knee + .40 - y, 0, .55); k = ease(v[:, 0], -spread, spread)
        w[:, b.J["Hips"]] = 1 - t
        for s, m in (("Left", k), ("Right", 1 - k)):
            w[:, b.J[s + "UpLeg"]] = t * (1 - l) * m; w[:, b.J[s + "Leg"]] = t * l * m
        return w
    return weigh


@outfit
def sekolah(b):
    """Primary-school uniform: white shirt with our own badge, red tie, red shorts or pleated skirt, white socks, black shoes, backpack."""
    how = b.who["school"]; skirt = how.get("skirt")
    red, white = np.array([.66, .13, .15]), np.array([.92, .925, .945])
    y = b.waist + .10
    r = b.room([-4.6, min(y - .9, b.shoulder - 3.6), -2.4], [4.6, b.base[b.used][:, 1].max() + .6, 2.4], .07)
    badge = (.62, b.shoulder - .98)

    def crest(P, N, a, h):
        x, yy = P[..., 0], P[..., 1]; front = N[..., 2] > .1
        X_, Y_ = np.abs(x - badge[0]), yy - badge[1]
        q = np.maximum(np.maximum(X_ - .17, Y_ - .19), (X_ * .9 - (Y_ + .22) * .8) * .8)
        m = (q < 0) & front
        a = np.where(m[..., None], np.where((q > -.03)[..., None], [.86, .68, .30], [.62, .16, .17]), a)
        book = (np.abs(Y_ + .03 - .25 * X_) < .045) & (X_ < .10); star = np.hypot(X_, Y_ - .09) < .035       # an open book under a star
        a = np.where(((book | star) & m)[..., None], [.95, .88, .62], a)
        return a, h + .010 * m
    shirt, S = kemeja(b, r, white, y - .1, tuck=y, sleeve=.84, extra=crest, buttons=(.82, .83, .85), pockets=((badge[0], -.98),),
                      pocket=lambda P, N, h, at: flap_pocket(P, N, h, at, (.32, .34), flap=False), neck_v=.0, close=.24, loose=.55, chest=.09,
                      arms=[(0, .07), (.4, .12), (.8, .19), (1.2, .21)],
                      rooms=[(y - .5, .03), (y, .04), (y + .22, .04), (y + .55, .12), (b.waist + .8, .13), (b.shoulder - .4, .09)])
    necktie(b, [shirt], red, y + .16)
    if skirt:
        low = b.knee - .95
        rs = b.room([-3, low - .4, -2.6], [3, y + .5, 2.8], .07)
        x = rs.x; u = np.arctan2(x[..., 0], x[..., 2] - .1)
        fall = ease(y - x[..., 1], .15, 1.2)
        pleat = np.abs((u * 24 / (2 * np.pi)) % 1 - .5) * 2
        F = b.skirt(x, low, hip=.13, flare=.70, depth=.40, top=.05) + (.03 + .10 * ease(b.hip - x[..., 1], 0, 1.8)) * fall * (pleat - .4)

        F = np.minimum(F, np.where(np.abs(x[..., 0]) < 2.15, rs.d - .04 - .13 * ease(y - x[..., 1], .1, .7), 9))      # always outside the shorts
        near = r.at(S, x.reshape(-1, 3)).reshape(F.shape)
        F = smin(F, near - .03 + 2 * ease(np.abs(x[..., 1] - y), .12, 1.3), .30)      # the waistband goes round the tucked shirt

        def wool(P, N):
            u = np.arctan2(P[..., 0], P[..., 2] - .1); k = (u * 24 / (2 * np.pi)) % 1; e = y - P[..., 1]
            edge = bump(np.minimum(k, 1 - k), .05) * ease(e, .26, .5)
            return red * (1 - .16 * edge - .04 * (k > .5))[..., None], -.02 * edge - .014 * bump(e - .14, .014) - .009 * bump(P[..., 1] - low - .12, .012)
        trousers(b, red, [(0, .03), (.4, .02), (1, .02)], b.knee - b.ground + 1.25, y - .1, folds=.0, tris=3000, size=256)      # shorts underneath
        b.add("Skirt", rs, F, 9000, wool, [lambda p: p[..., 1] - low, lambda p: y + .16 - p[..., 1]], weigh=lap(b), size=1024, hide=None, calm=6)
    else:
        trousers(b, red, [(0, .09), (.4, .10), (.8, .07), (1.1, .05)], b.knee - b.ground + .22, y + .14, rise=.08, crease=.012, folds=.03, tris=7000)
        belt(b, y, out=.37, half=.15, plate=(.20, .14))
    for s in ("Left", "Right"):                             # socks
        k, a = b.at[s + "Leg"], b.at[s + "Foot"]; h = a[1] + (k[1] - a[1]) * .42
        rk = b.room([min(k[0], a[0]) - .8, a[1] - .7, -1.0], [max(k[0], a[0]) + .8, h + .3, 1.2], .05, .06)
        b.add("Sock" + s, rk, rk.d - .045, 1200, lambda P, N, h=h: (np.full(P.shape, .93), .006 * np.sin(np.arctan2(P[..., 0] - a[0], P[..., 2]) * 60) - .012 * bump(h - P[..., 1] - .28, .014)),
              [lambda p, h=h: h - p[..., 1], lambda p, a=a: p[..., 1] - a[1] + .45], size=256, hide=.05, thick=.025, turn=.05, calm=2)

    def straps(P, N, c, h, t):
        u = t.u(P); on = (np.minimum(np.abs(u - .50), np.abs(u - .62)) < .035) & (N[..., 1] > .1)
        return c * (1 + .25 * on[..., None]), h + .02 * on
    shoes(b, (.055, .055, .06), (.04, .04, .042), top=.70, low=.42, mouth=.46, thick=.16, rough=.5, paint=straps)
    if "hair" in how:
        tidy_hair(b, r, np.minimum(S, r.d - .05), how["hair"])
    if how.get("bag"): school_bag(b, shirt, r, S, how["bag"])
