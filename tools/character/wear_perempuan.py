"""Young women's clothes and hair from the wardrobe sheets: knitwear, pleated skirts, shorts, a lace kebaya, a puff-sleeved top."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from tailor import Piece, ease, join, normals, smin, tube, unit, waves
from wear import (TAPERED, X, Y, Z, Foot, Ribbons, arm_line, armhole, batik_cloth, belt, block, blouse, bump, button, canvas_shoes, cloth_height, curve, flats, glasses, handbag, head_room, hijab, locks, neck_chain, on_head, outfit,
                  sash, shirt_field, shoes, sleeve_end, smax, trousers, wristwatch)
from wear_more import bands, lap, on_arm, tall_room
from wear_keluarga import flipflops, last, painted, worn_denim
from wear_tokoh import along, bow, parang, phone, plain_tee

ARMS = [s + n for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")]
BLACK, DARK, BROWN = (.085, .078, .078), (.135, .098, .082), (.205, .140, .108)          # hair


# --- knitted cloth -----------------------------------------------------------------
def rib(u, turns=26):
    """Rib stitch: ridges across u."""
    return np.clip(np.sin(u * turns), -.6, 1)


def cable(b, P, wide=.60):
    """Twisted cables running up the knitting. Returns their height, 0 to 1, and that of the stitches between."""
    u, v = along(b, P); c = (u / wide + .5) % 1 - .5; t = v / .62 * 2 * np.pi; s = .155 * np.sin(t)
    a, z = bump(c - s, .105), bump(c + s, .105); over = .5 + .5 * np.cos(t)
    k = np.maximum(a * (.62 + .38 * over), z * (1 - .38 * over)); knit = np.abs(np.sin(u / .075 * np.pi + .9 * np.sin(v / .11 * np.pi * 2)))
    return k, knit * (1 - k) - .7 * bump(np.abs(c) - .36, .035)


def edges(b, P, low, cuff, band=.42):
    """Where the ribbed borders are, and which way their ribs run."""
    u, v = along(b, P); t = np.zeros(P.shape[:-1])
    for s in ("Left", "Right"):
        a, q, on = on_arm(b, P, s); t = np.maximum(t, np.where(on, a, 0))
    return (low(P) < band) | (t > cuff), u


def knitted(b, colour, cuff, low, trim=None, collar=None, extra=None, wide=.60, band=.42, seed=701):
    """Paint for cable knitting. collar(P): depth from the neckline, whose first part is ribbed and has the colour `trim`."""
    c = np.array(colour)

    def paint(P, N, _=None):
        k, knit = cable(b, P, wide); on, u = edges(b, P, low, cuff, band); r = rib(u)
        h = np.where(on, .016 * r, .038 * k + .007 * knit) + .6 * cloth_height(P, N, b, seed)
        a = c * np.where(on, .93 + .07 * r, .90 + .13 * k + .03 * knit)[..., None]
        h = h - .018 * bump(low(P) - band, .02)
        if collar is not None:
            e = collar(P); m = e < .30; q = rib(np.arctan2(P[..., 0], P[..., 2] - b.at["Neck"][2]) * 1.2 + P[..., 1] * .6, 24)
            a = np.where(m[..., None], np.array(trim if trim is not None else colour) * (.95 + .05 * q)[..., None], a); h = np.where(m, .014 * q + .016, h) - .02 * bump(e - .30, .018)
        return extra(P, N, a, h) if extra else (a, h)
    return paint


def fluff(b, over, y, colour, x=0., size=.17, name="Pompom"):
    """A woolly ball sewn on the front."""
    p, n, w = b.drop(np.array([[x, y, 4.0]]), Z[None], over, 4); v, f = block([0, 0, 0], (size,) * 3, 2, 26, 16); g = np.random.default_rng(int(abs(y) * 100))
    v = v * (1 + .10 * g.normal(size=(len(v), 1)).clip(-1, 1)); b.solid(name, v + p[0] + Z * size * .72, f, w[0], colour, .95)


def body_low(hem):
    """Height above a high hem, for the body only: the sleeves hang lower than that."""
    return lambda p: np.where(np.abs(p[..., 0]) > 2.15, 9, p[..., 1] - hem)


def short_top(b, S, hem, paint, top, cuff, clips=(), name="Blouse", size=1024, tris=9000, r=None):
    """Like blouse, for a hem at the waist and long sleeves."""
    return b.add(name, r, S, tris, paint, [top, body_low(hem), sleeve_end(b, cuff), *clips], size=size, calm=8)


# --- skirts, shorts, jeans ------------------------------------------------------------
def pleated(b, r, S, colour, low, top, hem, pleats=22):
    """A short pleated skirt with shorts of the same colour underneath. S, hem: the top that hangs over its waistband."""
    c = np.array(colour); rs = b.room([-3.3, low - .4, -3.0], [3.3, top + .5, 3.1], .07); x = rs.x; y = x[..., 1]; u = np.arctan2(x[..., 0], x[..., 2] - .1)
    fall = ease(top - y, .35, 1.6); pleat = np.abs((u * pleats / (2 * np.pi)) % 1 - .5) * 2
    F = b.trunk(x, curve([(low - 1, .78), (low, .62), (b.hip, .27), (top - .5, .10), (top, .06)]), square=2.1, loose=lambda y_: ease(top - y_, .3, 1.5)) + .12 * fall * pleat - .40 * fall * ease(x[..., 2], .2, 1.2)      # little flare in front, where it lies on the thighs of someone sitting
    F = np.minimum(F, np.where(np.abs(x[..., 0]) < 1.95, rs.d - .13 * ease(top - y, .2, .8) - .03, 9)); F = np.maximum(F, np.where(y > hem - .05, r.at(S, x.reshape(-1, 3)).reshape(F.shape) + .10, -9))
    trousers(b, c * .92, [(0, .03), (.4, .05), (1, .06)], low - b.ground + .30, top - .15, folds=.01, tris=3000, size=256, under=(r, S, hem))

    def wool(P, N):
        u = np.arctan2(P[..., 0], P[..., 2] - .1); k = (u * pleats / (2 * np.pi)) % 1; e = top - P[..., 1]; edge = bump(np.minimum(k, 1 - k), .05) * ease(e, .34, .6)
        return c * (1 - .20 * edge - .05 * (k > .5) * ease(e, .3, .5) + .02 * waves(P, (.8, .4, .8), 711))[..., None], -.022 * edge - .016 * bump(e - .34, .014) - .010 * bump(P[..., 1] - low - .12, .012) + .004 * waves(P, (1, .3, 1), 712)
    return b.add("Skirt", rs, F, 10000, wool, [lambda p: p[..., 1] - low, lambda p: top - p[..., 1]], weigh=lap(b), size=1024, hide=None, calm=6)


def shorts(b, r, S, colour, hem, top, over=None, frayed=False, cuff=None, room=.12, paint=None, pressed=0.):
    """Shorts to `hem` above the ground. over: the height where a loose top hangs over them; without it they close over the tucked top."""
    c = np.array(colour)

    def edge(p):                                             # torn threads
        a = np.arctan2(p[..., 0] - np.sign(p[..., 0]) * .85, p[..., 2] - .1); return .10 * np.sin(a * 23) * np.sin(a * 9 + 1) + .06 * np.sin(a * 41 + 2) if frayed else 0 * a

    def cloth(P, N, a, h):
        x, y = P[..., 0], P[..., 1]; low = y - b.ground - hem; front = N[..., 2] > .1; back = N[..., 2] < -.2
        u, v = P[..., 0] * np.sign(N[..., 2]) + P[..., 2] * .8, y
        if paint is not None:
            a, h = paint(P, N, a, h)
        else:                                                # denim: a twill, worn at the seams
            a = a * (1 + .05 * np.sin((u + v) * 150) + .10 * waves(P, (.7, .7, .7), 721) + .22 * bump(np.abs(x) - .85, .5) * front * bump(low - 1.4, .9))[..., None]
        for sx in (-1, 1):                                   # front pockets, back pockets
            d = np.hypot((x - sx * 1.62) * 1.0, (y - top + .30) * 1.05) - .62; h = h - .016 * bump(d, .016) * front * (y < top - .30); a = np.where(((np.abs(d - .06) < .012) & front & (y < top - .32))[..., None], a * 1.35, a)
            e = np.maximum(np.abs(x - sx * .86) - .44, np.abs(y - b.hip + .10) - .46); h = h + back * (.012 * (e < 0) - .016 * bump(e, .015)); a = np.where(((np.abs(e + .06) < .012) & back)[..., None], a * 1.35, a)
        if frayed:
            k = np.clip((.24 + .10 * np.sin(x * 21 + P[..., 2] * 17) - low) / .12, 0, 1)[..., None]; a = a * (1 - k) + np.array([.62, .62, .63]) * (.8 + .2 * np.sin(u * 130))[..., None] * k; h = h + .012 * np.sin(u * 90) * k[..., 0]
            for sx, yy in ((-1.05, .95), (.75, .62), (1.25, 1.25)):      # worn-through patches
                q = np.hypot((x - sx) / .30, (low - yy) / .13); m = (np.clip(1.4 - q, 0, 1) * front)[..., None]; a = a * (1 - m) + np.array([.55, .55, .57]) * (.75 + .3 * (np.sin(y * 110) > .1))[..., None] * m
        elif cuff:
            h = h + .035 * (low < cuff) - .03 * bump(low - cuff, .018); a = np.where((low < cuff)[..., None], a * 1.06, a)
        for i, yy in enumerate((top - .16,)):
            m, k, _ = button(P, (.0, yy), .07); a[m] = .62, .56, .44; h = np.where(m, h + k, h)
        return a, h
    under = (r, S, over) if over is not None else None
    return trousers(b, c, [(0, .05), (.35, room), (1, room + .06)], hem, top, rise=.09 if under else .13, folds=.03, paint=cloth, under=under, edge=edge, crease=pressed, size=1024, tris=8000)


def ladies_jeans(b, colour, top, under, fade=.18, hem=.62):
    """Slim jeans to the ankle."""
    p = worn_denim(b, fade)

    def paint(P, N, c, h):
        c, h = p(P, N, c, h); u = P[..., 0] * np.sign(N[..., 2]) + P[..., 2] * .8; low = P[..., 1] - b.ground - hem
        c = c * (1 + .04 * np.sin((u + P[..., 1]) * 150))[..., None]; front = N[..., 2] > .1
        for sx in (-1, 1):
            d = np.hypot(P[..., 0] - sx * 1.62, (P[..., 1] - top + .30) * 1.05) - .62; h = h - .016 * bump(d, .016) * front * (P[..., 1] < top - .30)
        return np.where((np.abs(low - .16) < .014)[..., None], c * 1.35, c), h
    return trousers(b, colour, [(0, .03), (.5, .035), (1, .04), (1.4, .05), (1.8, .08), (2, .09)], hem, top, rise=.08, folds=.028, paint=paint, under=under, break_=.05)


# --- hair ------------------------------------------------------------------------------
def head_of(b):
    ch = b.chin[1]; v = b.base[b.used]; v = v[v[:, 1] > ch + .3]
    return ch, v[:, 1].max(), (v[:, 2].min() + v[:, 2].max()) / 2 - .10, v


def strand_paint(colour, near, tan, all_p, own):
    """Fine lines that follow the nearest lock."""
    rg = np.random.default_rng(2); prof = [gaussian_filter(rg.normal(size=8192), g) for g in (1.0, 3, 12)]; prof = [q / q.std() for q in prof]
    grain = lambda at: sum(np.interp(at % 8191, np.arange(8192), q) * m for q, m in zip(prof, (.62, .28, .14)))

    def paint(P, N):
        _, i = near.query(P.reshape(-1, 3)); t = tan[i].reshape(P.shape); k = own[i].reshape(P.shape[:-1])
        u = ((P - all_p[i].reshape(P.shape)) * unit(np.cross(t, N))).sum(-1); g = grain(u * 260 + 733 * k)
        return np.array(colour) * (.80 + .07 * g)[..., None], .003 * g
    return paint


def tail(b, r, S, colour, line, rad, name="Tail", n=8, spread=.55, wave=.10, tris=5000, each=16, seed=3, head=None, soft=.15):
    """A gathered tail of hair along the points `line`; rad: [(0..1, how far its locks lie apart)]. head: above this height it moves with the head."""
    rng = np.random.default_rng(seed); t = np.linspace(0, 1, 60); mid = CubicSpline(np.linspace(0, 1, len(line)), np.array(line, float))(t); w = curve(rad)(t); tan = unit(np.gradient(mid, axis=0))
    e1 = unit(np.cross(tan, np.where(np.abs(tan[:, :1]) > .8, Y, X))); e2 = np.cross(tan, e1); paths = []
    F0 = np.minimum(S, r.d - .03)
    for i in range(n):
        a = 2 * np.pi * i / max(n - 1, 1) + .6 * t + rng.uniform(-.2, .2); o = 0 if i == n - 1 else spread; ph = rng.uniform(0, 6.3)
        p = mid + (e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]) * (w * o)[:, None] + e1 * (wave * np.sin(t * 9 + ph) * ease(t, .15, .6))[:, None]
        q = w * .74 * np.interp(t, [0, .7, .93, 1], [1, 1, .55, .12]); long = rng.uniform(.88, 1.0); p = np.stack([np.interp(t * long, t, p[:, k]) for k in range(3)], 1)
        for _ in range(6):                                   # outside the clothes and the skin
            g = np.stack([r.at(F0, p + e * r.h) - r.at(F0, p - e * r.h) for e in np.eye(3)], 1); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6); p = p + g * np.clip(q * .75 - r.at(F0, p), 0, .5)[:, None] * ease(t, .04, .2)[:, None]
        paths.append((gaussian_filter(p, (1.2, 0), mode="nearest"), q, i))
    F = np.full(r.x.shape[:-1], 9.0, np.float32); pts = r.x.reshape(-1, 3)
    for p, q, _ in paths:
        fine = np.linspace(0, 59, 240); pf = np.stack([np.interp(fine, np.arange(60), p[:, k]) for k in range(3)], 1); qf = np.interp(fine, np.arange(60), q)
        d, i = cKDTree(pf).query(pts, distance_upper_bound=.7); F = smin(F, np.where(np.isfinite(d), d - qf[np.minimum(i, 239)], 9).reshape(F.shape), soft)
    all_p = np.vstack([p for p, *_ in paths]); own = np.concatenate([[k] * 60 for k in range(len(paths))]); tn = np.vstack([unit(np.gradient(p, axis=0)) for p, *_ in paths])
    ch = b.chin[1]; head = ch - .1 if head is None else head

    def weigh(v, w):
        k = ease(v[:, 1], head - 1.0, head)[:, None]; return b.bone(Head=1) * k + (w * .35 + b.bone(Spine2=.75, Neck=.25) * .65) * (1 - k)
    not_arms = lambda q, w: sum(w[:, b.J[s]] for s in ARMS) < .1
    b.add(name, r, F, tris, strand_paint(colour, cKDTree(all_p), tn, all_p, own), [lambda p: 9 + 0 * p[..., 0]], size=1024, hide=None, calm=10, thick=0, rough=.8, fine=0, weigh=weigh, smooth=1, allow=not_arms)
    R = Ribbons(b, r, F, F0, [(p, q, 1.) for p, q, _ in paths], np.array([0, 0, mid[:, 2].mean() + (1.0 if mid[:, 2].mean() < b.at["Neck"][2] - .5 else -1.5)]), lambda p: 3 + 0 * p[..., 0], weigh, colour, each=each, seed=seed + 5); R.name = "Hair" + name; b.pieces.append(R)
    return mid


def tie(b, at, ax, colour, rad=.19, fat=.055, name="HairTie"):
    q = np.linspace(0, 2 * np.pi, 20, endpoint=False); ax = unit(np.array(ax, float)); e1 = unit(np.cross(ax, X + .01)); e2 = np.cross(ax, e1)
    b.solid(name, *tube(np.array(at) + (e1 * np.cos(q)[:, None] + e2 * np.sin(q)[:, None]) * rad, fat, 8, 1, np.tile(ax, (20, 1)), closed=True), b.bone(Head=1), colour, .7)


def combed(b, r, S, colour, knots, part=0., front=2.20, size=1536):
    """Hair combed close to the head and gathered at `knots` (one, or one on each side), with a parting at x = part (None: straight back)."""
    ch, top, zc, v = head_of(b); x, y, z = np.moveaxis(r.x, -1, 0); d = gaussian_filter(r.skin, .16 / r.h); wide = np.abs(v[:, 0]).max(); K = np.array(knots, float)
    F = d - .095 - .07 * ease(y, top - .8, top) - .05 * ease(zc - z, 0, .7) + .012 * np.sin(np.arctan2(x, y - ch - .9) * 34)
    if part is not None:
        F = F + .05 * bump(x - part, .05) * ease(y, top - .8, top - .2) * (z > zc - .6)

    def edge(p):
        u = np.abs(p[..., 0]); f = np.maximum(ch + front - .42 * u - 2.6 * np.maximum(u - .50, 0) ** 1.6, ch + 1.30); back = ch + 1.45 - (1.05 if len(K) > 1 or K[0, 1] < ch + 1.4 else .75) * ease(zc - .10 - p[..., 2], .0, .55); t = ease(p[..., 2], zc - .22, zc + .12)
        return np.minimum(p[..., 1] - back * (1 - t) - f * t, wide + .35 - u)
    rg = np.random.default_rng(2); prof = [gaussian_filter(rg.normal(size=8192), g) for g in (1.0, 3, 12)]; prof = [q / q.std() for q in prof]
    grain = lambda at: sum(np.interp(at % 8191, np.arange(8192), q) * m for q, m in zip(prof, (.62, .28, .14)))

    def paint(P, N):                                         # every strand runs back to the knot of its side
        k = K[(P[..., 0] < 0).astype(int)] if len(K) > 1 else np.broadcast_to(K[0], P.shape); e = P - k; far = np.linalg.norm(e, axis=-1)
        a = np.arctan2(np.abs(e[..., 0]) + .02, e[..., 1] + .6) if len(K) == 1 else np.arctan2(e[..., 2] + .1, e[..., 1] + .35)
        g = grain(a * 620 + 900 * (P[..., 0] > 0) + 5 * np.sin(far * 2)); p_ = bump(P[..., 0] - part, .020) * (P[..., 1] > top - .8) * (P[..., 2] > zc - (.5 if len(K) == 1 else 2)) if part is not None else 0 * a
        if len(K) > 1:
            p_ = np.maximum(p_, bump(P[..., 0], .020) * (P[..., 2] < zc))
        shine = bump(N[..., 1] - .55, .18)
        return np.array(colour) * (.86 + .09 * g + .45 * shine)[..., None] * (1 - .5 * p_)[..., None], .004 * g - .03 * p_
    b.covered = lambda p: np.ones(len(p), bool)
    b.add("Locks", r, F, 9000, paint, [edge], size=size, hide=None, calm=10, thick=.02, turn=.03, rough=.6, fine=0, weigh=lambda v, w: np.tile(b.bone(Head=1), (len(v), 1)), smooth=1, allow=lambda q, w: sum(w[:, b.J[s]] for s in ARMS) < .1)
    return edge


def fringe(b, r, colour, low=1.52, wide=.70, lift=.15, side=.42, seed=5, gap=0.):
    """A fringe of single thin locks over the forehead, to `low` above the chin and longer at the temples, with a shell of hair behind their upper half. gap: half the width of the bare middle."""
    ch, top, zc, v = head_of(b); x, y, z = np.moveaxis(r.x, -1, 0); d = gaussian_filter(r.skin, .20 / r.h); root = top - .16; end = lambda x: ch + low - side * ease(np.abs(x), .34, wide + .06) + (.75 * (1 - ease(np.abs(x), gap * .4, gap * 1.6)) if gap else 0); col = np.array(colour)
    F = d - lift * (1 + .35 * ease(y, ch + low + .7, ch + low)) + .012 * np.sin(x * 26 + 2 * np.sin(y * 2)) * ease(top - y, .2, .8); on = lambda v, w: np.tile(b.bone(Head=1), (len(v), 1))
    rg = np.random.default_rng(6); prof = [gaussian_filter(rg.normal(size=4096), g) for g in (1.0, 3, 12)]; prof = [q / q.std() for q in prof]; grain = lambda at: sum(np.interp(at % 4095, np.arange(4096), q) * m for q, m in zip(prof, (.62, .28, .14)))

    def paint(P, N):
        g = grain(P[..., 0] / (.62 + .38 * ease(top - P[..., 1], .1, 1.0)) * 300 + 2000); s = bump(P[..., 1] - ch - 1.72, .15); return col * (.84 + .11 * g + .30 * s)[..., None], .005 * g
    tips = lambda p: p[..., 1] - end(p[..., 0]) - .30 - .07 * np.sin(p[..., 0] * 17 + 1) - .04 * np.sin(p[..., 0] * 41)
    b.add("Fringe", r, F, 3500, paint, [tips, lambda p: wide - np.abs(p[..., 0]), lambda p: p[..., 2] - zc - .10, lambda p: root - p[..., 1]], size=1024, hide=None, calm=4, thick=.02, turn=.10, rough=.62, fine=0, smooth=1, weigh=on, allow=lambda q, w: w[:, b.J["Head"]] > .5)
    g = np.random.default_rng(seed); t = np.linspace(0, 1, 60); w = np.linspace(2.95, zc - .2, 260); P = []
    for u in np.linspace(-1, 1, 34):
        u = u + g.uniform(-.02, .02); lo = end(u * wide) + g.uniform(-.09, .10); yy = root - .25 - (root - .25 - lo) * t; xx = u * wide * (.80 + .20 * t ** .7) + .05 * np.sign(u) * t ** 3 + g.uniform(-.03, .03) * t; L = np.stack([np.repeat(xx[:, None], 260, 1), np.repeat(yy[:, None], 260, 1), np.tile(w, (60, 1))], -1)
        hit = r.at(F, L.reshape(-1, 3)).reshape(60, 260) < -.005; q = np.stack([xx, yy, gaussian_filter(w[np.where(hit.any(1), hit.argmax(1), 259)], 2.5, mode="nearest")], 1); P.append((q, np.interp(t, [0, .5, 1], [.03, .035, .02]), 1.))
    R = Ribbons(b, r, F + .035, F, P, np.array([0, 0, zc]), lambda p: 3 + 0 * p[..., 0], on, colour, each=5, seed=seed + 1, flat=True); R.name = "HairFringe"; b.pieces.append(R)


def wisps(b, r, colour, lines, width=.10):
    """Single thin locks beside the face. lines: points in (x, height above the chin, out from the skin)."""
    ch, top, zc, _ = head_of(b); d = gaussian_filter(r.skin, .10 / r.h); parts = []
    for q in lines:
        q = np.array(q, float); t = np.linspace(0, 1, 26); c = CubicSpline(np.linspace(0, 1, len(q)), q)(t); p = np.stack([c[:, 0], ch + c[:, 1], np.full(26, 3.0)], 1); z = np.linspace(2.95, zc, 200); L = np.repeat(p[:, None], 200, 1); L[..., 2] = z
        hit = r.at(d, L.reshape(-1, 3)).reshape(26, 200) < c[:, 2:3] * 1.0; k = np.where(hit.any(1), hit.argmax(1), 199); p[:, 2] = gaussian_filter(z[k], 2.0, mode="nearest"); w = width * np.interp(t, [0, .15, .6, 1], [.5, 1, .8, .1])
        parts.append(tube(p, w, 6, .35, np.tile(Z + X * np.sign(q[-1, 0]) * .6, (26, 1))))
    v, f = join(*parts); b.solid("Wisps", v, f, b.bone(Head=1), np.array(colour) * .85, .75)


def clips_in(b, colour, at, side=1):
    """Straight hair slides. at: [(height above the chin, z)]."""
    over = [p for p in b.pieces if p.name in ("Locks", "Fringe") ]; parts = []
    for y, z, dy in at:
        t = np.linspace(0, 1, 9); g = np.stack([0 * t + side * 3.0, b.chin[1] + y + dy * t, z - .34 * t], 1); p, n, _ = b.drop(g, np.tile(X * side, (9, 1)), over, 3); ok = ~np.isnan(p[:, 0]); parts.append(tube((p + n * .075)[ok], .038, 6, .6, n[ok]))
    v, f = join(*parts); b.solid("HairClip", v, f, b.bone(Head=1), colour, .3)


# --- small things ---------------------------------------------------------------------------
def trainers(b, colour=(.90, .90, .89), sole=(.88, .87, .84), mark=None, heel=None):
    """Low lace-up trainers; mark: colour of a broad leaf of our own on the sides."""
    def side(P, N, c, h, t):
        u, y = t.u(P), P[..., 1] - t.low; flank = np.abs(N[..., 0]) > .3
        if mark is not None:
            q = (u - .47) / .20; leaf = (np.abs(y - .34 - .10 * q) < .115 * np.clip(1 - q ** 2, 0, 1)) & flank; vein = leaf & (np.abs(y - .34 - .10 * q) < .016); c = np.where((leaf & ~vein)[..., None], mark, c); h = h + .012 * leaf
        if heel is not None:
            c = np.where(((u < .13) & (y > .30))[..., None], heel, c)
        lace = (np.abs(((u - .40) / .042) % 1 - .5) < .20) & (u > .38) & (u < .66) & (np.abs(P[..., 0] - t.shape.centroid.x) < .22) & (N[..., 1] > .45)
        tongue = (u > .37) & (u < .67) & (np.abs(P[..., 0] - t.shape.centroid.x) < .19) & (N[..., 1] > .40); c = np.where((tongue & ~lace)[..., None], c * .62, c); return np.where(lace[..., None], np.minimum(np.array(colour) * 1.04, .96), c) * (1 - .22 * bump(u - .72, .014) - .22 * bump(y - .30, .014) * flank)[..., None], h + .02 * lace - .014 * bump(u - .72, .012) - .010 * bump(y - .30, .012) * flank
    shoes(b, colour, sole, top=.80, low=.46, mouth=.44, paint=side, thick=.24)


def socks(b, up=.95, colour=(.90, .90, .90)):
    for s in ("Left", "Right"):
        k, a = b.at[s + "Leg"], b.at[s + "Foot"]; h = b.ground + up + .75; rk = b.room([min(k[0], a[0]) - .8, a[1] - .7, -1.2], [max(k[0], a[0]) + .8, h + .3, 1.3], .05, .06)
        b.add("Sock" + s, rk, rk.d - .045, 1200, lambda P, N, h=h, a=a: (np.array(colour) * np.ones(P.shape), .008 * np.sin(np.arctan2(P[..., 0] - a[0], P[..., 2]) * 60) - .012 * bump(h - P[..., 1] - .28, .014)), [lambda p, h=h: h - p[..., 1], lambda p, a=a: p[..., 1] - a[1] + .45], size=256, hide=.05, thick=.025, turn=.05, calm=2)


def earrings(b, colour=(.80, .62, .28), hoop=.13, drop=0.):
    """Small hoops, or a short drop, under the ears."""
    ch, top, zc, _ = head_of(b); v = b.base[b.used]; w = b.w[b.used][:, b.J["Head"]]; parts = []
    for s in (1, -1):
        e = v[(np.sign(v[:, 0]) == s) & (w > .5) & (np.abs(v[:, 1] - ch - .72) < .10) & (np.abs(v[:, 2] - zc) < .55)]; o = e[np.argmax(np.abs(e[:, 0]))] + [s * .03, -.03, .02]
        if drop:
            parts += [tube(np.array([o, o - Y * drop]), .012, 5, 1, np.tile(Z, (2, 1))), block(o - Y * (drop + .05), (.035, .055, .035), 2, 8, 5)]
        else:
            q = np.linspace(0, 2 * np.pi, 20, endpoint=False); parts.append(tube(o - Y * hoop + np.stack([0 * q + s * .02, hoop * np.cos(q), hoop * .75 * np.sin(q)], 1), .022, 6, 1, np.tile(X * s, (20, 1)), closed=True))
    v, f = join(*parts); b.solid("Earrings", v, f, b.bone(Head=1), colour, .28)


def bracelet(b, side, colour=(.80, .62, .28)):
    """A thin chain on the wrist."""
    n = len(b.pieces); wristwatch(b, side, colour, up=.12); band_ = b.pieces[n]; del b.pieces[n:]; v, f, _, w = band_.outer; c = v.reshape(-1, 6, 3); m = c.mean(1, keepdims=True); b.solid("Bracelet", (m + (c - m) * [.28]).reshape(-1, 3), f, w, colour, .28)


def purse(b, over, at, colour, clasp=(.72, .58, .28), size=(.52, .42, .19), turn=.55, name="Bag"):
    """A small box bag lying on the hip: body, flap and clasp."""
    c = np.array(colour); pos, _, w = b.drop(np.array([[at[0], at[1], 4.0]]), Z[None], over, 4); o = pos[0] + [0, 0, size[2] * .75]; k, s = np.cos(turn), np.sin(turn); M = np.array([[k, 0, -s], [0, 1, 0], [s, 0, k]])
    for nm, q, half, col, ro in ((name, (0, 0, 0), size, c, .5), (name + "Flap", (0, size[1] * .42, size[2] * .22), (size[0] * 1.03, size[1] * .62, size[2] * .95), c * 1.04, .5), (name + "Clip", (0, -size[1] * .14, size[2] * 1.18), (.09, .07, .02), clasp, .3)):
        v, f = block(q, half, 6, 28, 14); b.solid(nm, v @ M + o, f, w[0], np.minimum(col, 1), ro)
    return o


# --- the outfits --------------------------------------------------------------------------------
def vneck(b, deep=.72, wide=.60):
    """Neckline of a cardigan: a V in front, a shallow round behind. Positive where there is cloth."""
    sh, nk = b.shoulder, b.neck
    f = lambda p: (np.abs(p[..., 0]) - np.interp(p[..., 1], [sh - deep, sh - .30, nk + .3], [0, wide, wide + .22])) * .85
    k = lambda p: nk - .10 + .9 * ease(np.abs(p[..., 0]), .75, 1.15) - p[..., 1]
    return lambda p: np.where(p[..., 2] > b.at["Neck"][2] + .05, np.where(p[..., 1] < sh - deep, np.hypot(p[..., 0], p[..., 1] - sh + deep), f(p)), np.minimum(k(p), 1.2))


def cardigan(b, r, colour, trim, hem, deep=.72, buttons=2):
    """Cropped cable cardigan with full sleeves, a ribbed collar, a white bow and woolly buttons."""
    S = shirt_field(b, r, .15, [(0, .12), (.5, .17), (1, .25), (1.5, .35), (1.74, .32), (1.84, .11), (2.1, .09)], [(hem - 1, .16), (hem, .15), (hem + .45, .26), (b.waist + .7, .25), (b.shoulder - .6, .17)], folds=.045, slouch=.05, loose=.85, square=2.2, neck=.07)
    S = drape(b, r, S); keep = vneck(b, deep); low = body_low(hem)

    def front(P, N, a, h):
        x = P[..., 0]; on = (N[..., 2] > .1) & (P[..., 1] < b.shoulder - deep + .05); return a, h + .010 * (np.abs(x) < .15) * on - .016 * bump(np.abs(x) - .15, .014) * on
    top = short_top(b, S, hem, knitted(b, colour, 1.82, low, trim, keep, front), lambda p: b.neck + .34 - p[..., 1], 2.02, [keep], "Cardigan", 2048, 11000, r)
    bow(b, [top], (0, b.shoulder - deep - .02), 1, (.94, .93, .90), "Bow", 1.75, .62)
    for i in range(buttons):
        fluff(b, [top], b.shoulder - deep - .86 - i * .62, (.94, .93, .92), name="Pompom" + "ABC"[i])
    return S, top


def drape(b, r, S, room=.05, reach=.16):
    """The cloth of a top hung smoothly from the bust instead of following it."""
    y, z = r.x[..., 1], r.x[..., 2]; sh = b.shoulder; k = ease(y, b.waist + .8, b.waist + 1.4) * (1 - ease(y, sh - .75, sh - .25)) * ease(z, -.1, .3) * (1 - ease(np.abs(r.x[..., 0]), 1.35, 1.75))
    T = b.trunk(r.x, lambda q: room + 0 * q, square=2.15, loose=1) + .75 * ease(y, sh - 1.55, sh - .45); T = np.where(y < sh - .3, T, 9)
    v = b.base[b.used]; b.hidden |= set(b.used[(v[:, 2] > .25) & (np.abs(v[:, 0]) < 1.55) & (v[:, 1] < sh - .86) & (v[:, 1] > b.waist + .75)])      # nothing of the body comes through
    return np.minimum(S * (1 - k) + smin(gaussian_filter(S, reach / r.h) - room, T, .25) * k, r.skin - .075 + .2 * (1 - k))


def long_hair(b, r, S, colour, end=None, sleek=True, open_=.72, front=(True, True), brow=2.06, part=0., size=2048):
    """Long hair with a parting, that frames the face, lies over the back and falls in front of the shoulders. open_: half the width of the face
    that stays free; front: whether a lock falls in front on her left and right; end: height of the tips."""
    ch, top, zc, v = head_of(b); end = b.shoulder - 2.35 if end is None else end; x, y, z = np.moveaxis(r.x, -1, 0); wave = 0 if sleek else 1
    d = gaussian_filter(r.skin, .16 / r.h); wide = np.abs(v[:, 0]).max(); a, c = wide + .13, (v[:, 2].max() - v[:, 2].min()) / 2 + .03; F0 = np.minimum(S, r.d - .03)
    down = ease(ch + .7 - y, 0, 1.4); x_ = x + wave * .13 * np.sin(y * 3.1 + 1.2 * np.sign(x)) * down; z_ = z + wave * .06 * np.sin(y * 3.1 + 2) * down; an = np.arctan2(x_, z_ - zc)
    clump = .030 * np.sin(an * 15 + 1.6 * np.sin(y * 1.1)) + .016 * np.sin(an * 37 + 2.2 * np.sin(y * .9 + 1))
    skull = np.maximum(d - .13 - .05 * ease(y, top - .9, top - .2) + .05 * bump(x - part, .06) * ease(y, top - .8, top - .1) * (z > zc - .6), ch + .75 - y)
    fall = (np.sqrt((x_ / (a - .16 * ease(ch - .1 - y, 0, .8))) ** 2 + ((z_ - zc + .04) / c) ** 2) - 1) * a + .10 * bump(y - ch + .1, .5); column = np.maximum(smax(smax(fall, y - ch - 1.25, .5), z - zc - .42, .45), b.shoulder - .5 - y)      # straight down from the widest part of the head
    H = smin(skull, column, .22)
    tip = lambda x, k: end + .55 * ease(np.abs(x), .2, 1.35) * k + .10 * np.sin(x * 9 + 1) + .05 * np.sin(x * 23)
    lay = np.minimum(S, r.d - .02); back = np.maximum.reduce([lay - .20 * ease(y, end - .1, end + .8) - .03, np.abs(x_) - 1.28 + .30 * ease(end + 1.3 - y, 0, 1.3), z - zc + .10, tip(x, 1) - y, y - ch - .4]); H = smin(H, back, .25)
    for s, on in ((1, front[0]), (-1, front[1])):                      # locks from the temple down over the shoulder to the chest
        for k in np.linspace(-1, 1, 6) if on else ():
            low = end + .30 + .25 * abs(k) + .14 * (s < 0) + .10 * np.sin(k * 7 + s); at = np.array([[wide - .02, ch + 1.15, zc + .16 - .10 * k], [wide + .06 - .04 * k, ch + .40, zc + .26 - .20 * k], [wide + .04 + .10 * k, b.shoulder + .45, zc + .44 - .14 * k], [.98 + .26 * k, b.shoulder - .35, zc + .8], [.94 + .27 * k, (b.shoulder + low) / 2, zc + 1.3], [.92 + .20 * k, low, zc + 1.2]]) * [s, 1, 1]
            u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(at, axis=0), axis=1))]; q = CubicSpline(u, at)(np.linspace(0, u[-1], 70)); t = np.linspace(0, 1, 70); q[:, 0] += wave * .13 * np.sin(q[:, 1] * 3.1 + s) * ease(t, .25, .6); fat = .17 * np.interp(t, [0, .3, .85, 1], [.8, 1, .85, .15])
            for _ in range(10):                              # lying on the clothes, not in them and not off them
                n = np.stack([r.at(F0, q + e * r.h) - r.at(F0, q - e * r.h) for e in np.eye(3)], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); o = r.at(F0, q); q = q - Z * (np.clip(o - fat * .55, 0, .25) * (q[:, 1] < b.shoulder - .2))[:, None] + n * np.clip(fat * .55 - o, 0, .25)[:, None]; q = gaussian_filter(q, (1.0, 0), mode="nearest")
            fine = np.linspace(0, 69, 280); qf = np.stack([np.interp(fine, np.arange(70), q[:, k_]) for k_ in range(3)], 1); e, m = cKDTree(qf).query(r.x.reshape(-1, 3), distance_upper_bound=.7); H = smin(H, np.where(np.isfinite(e), e - np.interp(fine, np.arange(70), fat)[np.minimum(m, 279)], 9).reshape(H.shape), .09)

    def free(p):                                             # where the face and the throat stay open
        u, h = np.abs(p[..., 0] - part * ease(p[..., 1], ch + 1.2, ch + brow)), p[..., 1] - ch
        w = np.interp(h, [-1.6, -.5, .1, .7, 1.1, 1.5, 1.8, 1.96, brow], [open_ - .06, open_ - .08, open_ - .01, open_ + .02, open_, open_ - .08, open_ - .24, open_ - .42, 0]); return w - u - 2 * np.maximum(h - brow, 0)
    H = H + clump * ease(top + .1 - y, .1, .9); carve = np.minimum(free(r.x), z - zc - .16 + .62 * ease(ch - y, .05, .5) + .5 * ease(b.neck + .3 - y, 0, .5)); H = smax(H, carve, .07)

    P = []; g = np.random.default_rng(7)                       # locks run down the surface from the parting
    starts = [(part + s * .05, z0, s) for s in (1, -1) for z0 in np.linspace(zc - .78, zc + .80, 13)] + [(s * u, zc - .95, s) for s in (1, -1) for u in np.linspace(.08, .5, 3)]
    grad = lambda p: np.array([r.at(H, p + e * r.h) - r.at(H, p - e * r.h) for e in np.eye(3)]).T
    p = np.array([[u, top + .5, w] for u, w, _ in starts]); side = np.array([s for *_, s in starts], float)
    for _ in range(60):
        p[:, 1] -= np.clip(r.at(H, p), -.05, .08)
    path = [p.copy()]
    for k in range(260):
        n = unit(grad(p)); go = np.stack([side * .9 * ease(n[:, 1], .3, .9), -np.ones(len(p)), 0 * side], 1); go = unit(go - n * (go * n).sum(1, keepdims=True)); p = p + go * .035; p = p - unit(grad(p)) * np.clip(r.at(H, p), -.06, .06)[:, None]; path.append(p.copy())
    path = np.array(path)
    for i in range(len(starts)):
        q = path[:, i]; q = q[:max(np.argmax(q[:, 1] < end + .05 + .3 * g.random()) or len(q), 30)]; q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > .008]]
        if len(q) > 20:
            still = np.flatnonzero((q[:-5, 1] - q[5:, 1] < .07) & (q[:-5, 1] < ch)); q = q[:max(still[0], 12)] if len(still) else q      # at the tip of its lock
            t = np.linspace(0, len(q) - 1, 60); q = gaussian_filter(np.stack([np.interp(t, np.arange(len(q)), q[:, k]) for k in range(3)], 1), (1.2, 0), mode="nearest"); P.append((q, np.interp(np.arange(60), [0, 8, 30, 52, 59], [.03, .07, .10, .09, .03]), i))
    all_p = np.vstack([q for q, *_ in P]); tn = np.vstack([unit(np.gradient(q, axis=0)) for q, *_ in P]); near = cKDTree(all_p)
    rg = np.random.default_rng(2); prof = [gaussian_filter(rg.normal(size=8192), k) for k in (1.0, 3, 12)]; prof = [q / q.std() for q in prof]; grain = lambda at: sum(np.interp(at % 8191, np.arange(8192), q) * m for q, m in zip(prof, (.62, .28, .16)))

    def strands(Q, N):
        x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]; f = ease(np.abs(N[..., 1]), .45, .85) * (y > ch + 1.2); x = x + wave * .13 * np.sin(y * 3.1 + 1.2 * np.sign(x)) * ease(ch + .7 - y, 0, 1.4)
        around = np.arctan2(x, z - zc) * 1.05; over = (z - zc) / np.maximum(.55 + .45 * np.abs(x) / wide, .3); lying = ease(ch - .4 - y, 0, .6); u = np.where(np.abs(N[..., 2]) > .5, x, around)
        g_ = grain(around * 300 + 900 * (x > 0)) * (1 - f) * (1 - lying) + grain(over * 300 + 900 * (x > 0) + 4000) * f + grain(u * 300 + 2500) * lying; line = bump(Q[..., 0] - part, .018) * (y > top - .9) * (z > zc - .5)
        gloss = bump(y - ch - 1.72 - .05 * np.sin(around * 9), .15) + .5 * bump(y - b.shoulder + .35, .35) * (z < zc); return np.array(colour) * (.84 + .11 * g_ + .34 * gloss)[..., None] * (1 - .35 * line)[..., None] + np.array([.10, .08, .065]) * (line * .8)[..., None], .005 * g_ - .02 * line

    def weigh(v, w):
        k = ease(v[:, 1], ch - .75, ch + .35)[:, None]; chest = b.bone(Spine2=.75, Neck=.25); return b.bone(Head=1) * k + (w * .5 + chest * .5) * (1 - k)
    arms = lambda q, w: sum(w[:, b.J[s]] for s in ARMS) < .1; b.covered = lambda p: np.ones(len(p), bool)
    b.add("Locks", r, H, 11000, strands, [lambda p: 9 + 0 * p[..., 0]], size=size, hide=None, calm=8, thick=0, rough=.62, fine=0, weigh=weigh, smooth=1, allow=arms)
    R = Ribbons(b, r, H + .02, S, [(q, w, 1.) for q, w, _ in P], np.array([0, 0, zc]), lambda p: np.where(p[..., 2] > zc + .1, -free(p) - .03, 3), weigh, colour, each=11, seed=9, flat=True); b.pieces.append(R)
    keep = b.base[b.used]; b.hidden |= set(b.used[(r.at(H, keep) < -.07) & (keep[:, 1] > ch - .1)])


@outfit
def kardigan_biru(b):
    """Blue cable cardigan with a pink collar and a bow, black pleated skirt, cream flats, long hair half tied up."""
    top, hem = b.waist + .55, b.waist + .12; r = tall_room(b, b.hip - 1.4, 6.0, .08, 3.0); S, card = cardigan(b, r, (.50, .64, .82), (.90, .70, .72), hem); pleated(b, r, S, (.105, .105, .115), b.knee + .30, top, hem); flats(b, (.86, .78, .67), (.55, .45, .36))
    long_hair(b, r, S, DARK); ch, tp, zc, v = head_of(b); knot = np.array([0, tp - .10, zc - .52])
    tail(b, r, S, DARK, [knot + [0, -.05, .10], knot + [0, .28, -.12], knot + [.02, .22, -.55], knot + [.05, -.45, -.86], knot + [.06, -1.5, -.88], knot + [.10, -2.6, -.72]], [(0, .13), (.12, .17), (.35, .30), (.7, .26), (1, .10)], n=9, wave=.10, seed=4); tie(b, knot + [0, .10, -.02], (0, 1, -.5), np.array(DARK) * .8, .20)
    fringe(b, r, DARK, 1.52, .72, .15, .62, 4, gap=.22); phone(b)


@outfit
def kardigan_pink(b):
    """Pink cable cardigan with a cream collar and a bow, white pleated skirt, socks and trainers, long hair with a fringe and two slides."""
    top, hem = b.waist + .50, b.waist - .02; r = tall_room(b, b.hip - 1.4, 6.0, .08, 3.0); S, card = cardigan(b, r, (.93, .66, .70), (.93, .90, .84), hem); pleated(b, r, S, (.90, .90, .90), b.knee + .30, top, hem); socks(b); trainers(b)
    long_hair(b, r, S, DARK); fringe(b, r, DARK); clips_in(b, (.93, .60, .66), [(1.80, .72, .16), (1.58, .66, .16)]); phone(b)


@outfit
def rajut_krem(b):
    """Cream cardigan knitted in lozenges, with a fringed hem, white pleated skirt, white trainers, long hair with a fringe."""
    top, hem = b.waist + .50, b.waist + .02; r = tall_room(b, b.hip - 1.4, 6.0, .08, 3.0); cream, tan = np.array([.90, .83, .68]), np.array([.68, .52, .33])
    S = shirt_field(b, r, .14, [(0, .11), (.5, .14), (1, .20), (1.5, .25), (1.76, .22), (1.86, .10), (2.1, .09)], [(hem - 1, .22), (hem, .22), (b.waist + .7, .24), (b.shoulder - .6, .16)], folds=.045, loose=.85, square=2.2, neck=.07)
    collar = lambda p: b.neck + .24 - .42 * ease(p[..., 2], -.4, .9) - p[..., 1]; low = body_low(hem)

    S = drape(b, r, S)

    def lozenge(P, N, _=None):
        u, v = along(b, P); p, q = (u / .56 + v / .78), (u / .56 - v / .78); e = np.minimum(np.abs(p % 1 - .5), np.abs(q % 1 - .5)); line = bump(e, .055); dots = line * (np.sin((u + v) * 48) > -.2)
        on, w = edges(b, P, low, 1.84, .10); neckband = collar(P) < .24; border = on | neckband; g = rib(w); knit = np.abs(np.sin(u / .075 * np.pi + .9 * np.sin(v / .11 * np.pi * 2)))
        a = cream * (.94 + .05 * knit)[..., None]; a = a * (1 - .75 * dots[..., None]) + tan * .75 * dots[..., None]; a = np.where(border[..., None], cream * (.92 + .06 * g)[..., None], a)
        h = np.where(border, .014 * g, .026 * line + .007 * knit) + .6 * cloth_height(P, N, b, 731); front = N[..., 2] > .1; x = P[..., 0]; h = h + .008 * (np.abs(x) < .16) * front - .016 * bump(np.abs(x) - .16, .014) * front
        for i in range(4):
            m, k, _ = button(P, (0, b.shoulder - .42 - i * .72), .085); a[m] = [.56, .37, .22]; h = np.where(m, h + 1.5 * k, h)
        return a, h
    card = short_top(b, S, hem, lozenge, collar, 2.02, name="Cardigan", size=2048, tris=11000, r=r)
    pleated(b, r, S, (.90, .90, .90), b.knee + .30, top, hem)
    v = card.outer[0]; e = v[(np.abs(v[:, 1] - hem) < .03) & (np.abs(v[:, 0]) < 2.4)]; c = np.array([0, hem, e[:, 2].mean()]); an = np.arctan2(e[:, 0], e[:, 2] - c[2]); far = np.hypot(e[:, 0], e[:, 2] - c[2]); g = np.random.default_rng(9); parts, ws = [], []
    for a in np.linspace(-np.pi, np.pi, 120, endpoint=False):          # the fringe: a thread every few millimetres
        i = np.argmin(np.abs((an - a + np.pi) % (2 * np.pi) - np.pi)); L = g.uniform(.26, .36); d = np.array([np.sin(a), 0, np.cos(a)]); p = c + d * (far[i] + .01); s = np.cross(Y, d) * g.uniform(-.05, .05)
        parts.append(tube(np.array([p + Y * .04, p - Y * L * .5 + d * .03 + s, p - Y * L + d * .02 + s * 2]), [.030, .026, .034], 4, .6, np.tile(d, (3, 1)))); j = np.argmin(np.linalg.norm(v - p, axis=1)); ws.append(np.tile(card.outer[3][j], (12, 1)))
    v, f = join(*parts); b.solid("Fringes", v, f, np.vstack(ws), cream * .97, .95); trainers(b); long_hair(b, r, S, DARK); fringe(b, r, DARK, seed=8); phone(b)


@outfit
def sweter_biru(b):
    """Big blue cable sweater, black frayed denim shorts, a cream bag across the chest, canvas shoes, long wavy brown hair."""
    hem = b.hip - .02; r = tall_room(b, b.hip - 1.5, 6.0, .08, 2.9); collar = lambda p: b.neck + .30 - .44 * ease(p[..., 2], -.4, .9) - p[..., 1]; low = lambda p: p[..., 1] - hem - .10 * ease(p[..., 0], -.5, .9) * (p[..., 2] > 0)
    S = shirt_field(b, r, .19, [(0, .15), (.5, .22), (1, .32), (1.5, .42), (1.74, .38), (1.84, .12), (2.1, .10)], [(hem - 1, .20), (hem, .20), (hem + .5, .27), (b.waist, .27), (b.shoulder - .6, .20)], folds=.07, slouch=.05, loose=.95, square=2.2, neck=.08)
    shorts(b, r, S, (.145, .145, .155), b.crotch - b.ground - .62, b.waist + .2, over=hem + .1, frayed=True, room=.12)
    top = blouse(b, r, S, hem, knitted(b, (.55, .67, .82), 1.82, low, None, collar, wide=.52), top=collar, clips=[low], cuff=2.02, name="Sweater", curve_=0, size=2048, tris=12000, sp=.3)
    cream = (.88, .82, .71); sash(b, r, np.minimum(S, r.d - .05), cream, (-.95, b.shoulder + .55), (1.62, b.hip + .55), width=.075); purse(b, [top], (1.35, b.hip + .30), cream); canvas_shoes(b, (.90, .90, .89)); long_hair(b, r, S, BROWN, sleek=False); phone(b)


@outfit
def hijab_cokelat(b):
    """Brown scarf wound round the neck with both ends behind, a cream top tucked into dark trousers, white trainers."""
    y = b.waist + .55; r = tall_room(b, b.hip - 1.0, 6.0, .085); cream = np.array([.88, .82, .73])
    S = shirt_field(b, r, .085, [(0, .07), (.5, .09), (1, .11), (1.6, .11), (1.9, .08), (2.2, .08)], [(y - .5, .02), (y, .03), (y + .35, .15), (b.shoulder - .6, .09)], folds=.05, slouch=.05, loose=lambda q: .55 * ease(q, y + .1, y + 1.0), square=2.2)
    S = drape(b, r, S); top = short_top(b, S, y - .12, lambda P, N: (cream * np.ones(P.shape), 1.1 * cloth_height(P, N, b, 741) - .010 * arm_line(b, P, 1.88, .03) - .010 * armhole(b, P, 1.60)), lambda p: b.neck + .30 - .42 * ease(p[..., 2], -.4, .9) - p[..., 1], 2.0, r=r)

    def tailored(P, N, c, h):
        x, q = P[..., 0], P[..., 1]; back = N[..., 2] < -.2; front = N[..., 2] > .1
        for sx in (-1, 1):
            h = h - .018 * bump(np.abs(q - b.hip - .30) + 9 * np.maximum(np.abs(x - sx * .85) - .40, 0), .018) * back - .018 * bump(x * sx - 1.45 + .35 * (y - q - .3), .016) * front * (q < y - .3) * (q > b.hip - .2)
        m, k, _ = button(P, (0, y - .14), .06); c[m] = [.12, .10, .09]; return c, np.where(m, h + k, h)
    trousers(b, [.245, .220, .205], TAPERED, .92, y, rise=.10, crease=.014, paint=tailored); trainers(b)
    nz = b.at["Neck"][2]; ring = lambda p: p[..., 1] - (b.shoulder - .22 + .16 * ease(np.abs(p[..., 0]), 0, 1.2)); tails = lambda p: np.minimum(p[..., 1] - (b.shoulder - 2.75 + .30 * np.abs(p[..., 0])), .52 - np.abs(np.abs(p[..., 0]) - .74 - .12 * (b.shoulder - p[..., 1])))
    hijab(b, r, S, (.40, .27, .215), lambda p: np.minimum(np.where(p[..., 2] > nz, ring(p), np.maximum(ring(p) + .1, tails(p))), 1.75 - np.abs(p[..., 0])), folds=1.15, tris=12000); phone(b)


def square_neck(b, wide=.92, deep=.48, back=.22):
    """A square neckline, positive where there is cloth."""
    sh, nz = b.shoulder, b.at["Neck"][2]
    return lambda p: np.maximum(np.abs(p[..., 0]) - wide - .06 * (p[..., 1] - sh), (sh + .35 - back - (deep + .35 - back) * ease(p[..., 2], nz - .1, nz + .35)) - p[..., 1])


@outfit
def celana_terakota(b):
    """Cream square-necked top tucked into pleated terracotta shorts, a brown belt, a straw bag, sunglasses on the head, a low ponytail."""
    y = b.waist + .42; r = tall_room(b, b.hip - 1.5, 6.0, .08, 3.0); cream, clay = np.array([.88, .83, .75]), (.53, .275, .19); neck = square_neck(b)
    S = shirt_field(b, r, .065, [(0, .05), (.4, .08), (.8, .13), (1.2, .15)], [(y - .5, .02), (y, .03), (y + .45, .12), (b.shoulder - .6, .07)], folds=.045, loose=lambda q: .5 * ease(q, y + .1, y + 1.0), square=2.2)

    S = drape(b, r, S)

    def jersey(P, N, low):
        e = neck(P); return cream * np.ones(P.shape), cloth_height(P, N, b, 751) - .012 * bump(e - .12, .013) - .010 * arm_line(b, P, .70, .03) - .010 * armhole(b, P, 1.60)
    top = blouse(b, r, S, y - .12, jersey, top=lambda p: b.neck + .30 - p[..., 1], clips=[neck, sleeve_end(b, .76, .4)], cuff=.76, curve_=0, tris=9000)
    twill = lambda P, N, a, h: (a * (1 + .03 * waves(P, (.7, .7, .7), 752))[..., None], h - .020 * sum(bump(np.abs(P[..., 0]) - q - .10 * (y - P[..., 1]), .018) for q in (.50, .78)) * (N[..., 2] > .1) * ease(P[..., 1], y - 1.6, y - .6))
    shorts(b, r, S, clay, b.crotch - b.ground - 1.05, y + .16, room=.24, paint=twill, pressed=.012); belt(b, y, (.27, .16, .10), (.70, .56, .28), .17, plate=(.20, .15), over=("Shorts", "Blouse")); trainers(b, mark=(.16, .16, .18), heel=(.16, .16, .18), sole=(.62, .47, .33))
    handbag(b, [top], r, S, (.50, .30, .17), side="Right", drop=2.75, size=(.98, .74, .34), strap=.10, flare=.55); p = last(b, "Bag"); lo, hi = p.outer[0].min(0), p.outer[0].max(0)

    def straw(P, N):
        z, q = P[..., 2], P[..., 1]; e = (q - lo[1]) / (hi[1] - lo[1]); k = np.sin(z * 62 + np.pi * np.floor(q / .075)) * np.sin(q / .075 * np.pi); leather = e < .24
        return np.where(leather[..., None], np.array([.52, .31, .17]), np.array([.83, .69, .46]) * (.90 + .13 * k)[..., None]), np.where(leather, .012, .016 * k) - .015 * bump(e - .24, .012)
    painted(b, "Bag", straw, 1024); ch, tp, zc, v = head_of(b); nape = v[np.abs(v[:, 1] - ch - 1.25) < .15][:, 2].min(); knot = np.array([0, ch + 1.25, nape - .10]); combed(b, r, S, DARK, [knot], part=0., front=2.08)
    tail(b, r, S, DARK, [knot + [0, 0, .06], knot + [0, .06, -.30], knot + [.03, -.45, -.58], knot + [.08, -1.25, -.50], knot + [.05, -1.95, -.55]], [(0, .13), (.15, .18), (.45, .31), (.8, .24), (1, .08)], n=8, wave=.12); tie(b, knot + [0, .02, -.05], (0, .1, -1), np.array(DARK) * .7, .20, .07)
    wisps(b, r, DARK, [[(-.55, 1.95, .06), (-.80, 1.45, .09), (-.90, .85, .12), (-.86, .25, .14), (-.95, -.15, .14)], [(.55, 1.95, .06), (.80, 1.45, .09), (.90, .85, .12), (.86, .25, .14), (.95, -.15, .14)]], .085)
    glasses(b, (.05, .035, .03), .82, (.08, .06, .055), wide=.36, tall=.28, up=(1.12, .28, -.50), square=2.6); earrings(b); neck_chain(b, r, np.minimum(r.d - .01, S + 9), (.80, .62, .28), drop=.25); bracelet(b, "Right"); phone(b)


@outfit
def kaus_garis(b):
    """Short knitted top in cream and brown stripes, maroon shorts with turned-up hems, a steel watch, white trainers, long straight black hair."""
    hem, y = b.waist + .30, b.waist + .50; r = tall_room(b, b.hip - 1.5, 6.0, .08, 2.9); cream, brown = np.array([.86, .78, .65]), np.array([.30, .22, .18])
    S = shirt_field(b, r, .085, [(0, .07), (.4, .10), (.8, .15), (1.2, .16)], [(hem - 1, .12), (hem, .13), (b.waist + .9, .14), (b.shoulder - .6, .09)], folds=.03, loose=.45, square=2.2)

    S = drape(b, r, S)

    def stripes(P, N, a, h):
        u, v = along(b, P); k = (v / .36) % 1; rag = .05 * np.sin(u * 23) * np.sin(u * 7); m = np.clip((.17 - np.abs(k - .5 + rag)) / .04, 0, 1)[..., None]; g = rib(u, 60)
        a = cream * (.95 + .05 * g)[..., None] * (1 - m) + brown * (1 + .2 * np.sin(u * 90 + v * 60))[..., None] * m; low = P[..., 1] - hem; edge = low < .16
        return np.where(edge[..., None], cream * (.92 + .05 * g)[..., None], a), h + .007 * g + .010 * m[..., 0]
    plain_tee(b, r, S, cream, hem, paint=stripes, cut=.80, size=2048); red = (.40, .135, .155)
    shorts(b, r, S, red, b.crotch - b.ground - .82, y, over=hem + .02, cuff=.30, room=.13, paint=lambda P, N, a, h: (a * (1 + .05 * waves(P, (.6, .6, .6), 761) + .04 * np.sin((P[..., 0] + P[..., 1] + P[..., 2]) * 150))[..., None], h)); wristwatch(b, "Left", (.62, .63, .65)); trainers(b); long_hair(b, r, S, DARK, end=b.shoulder - 2.35); phone(b)


def lace(b, seed=771):
    """Black lace: flowers and leaves on a fine net. Returns how much thread there is, 0 to 1, for cloth coordinates."""
    from wear_tokoh import flower_cloth
    pic = flower_cloth((0, 0, 0), [(1, 1, 1)], [(.85, .85, .85)], 1.15, count=20, reach=.105, seed=31)

    def at(u, v):
        net = np.maximum(bump((u / .055 + v / .055) % 1 - .5, .16), bump((u / .055 - v / .055) % 1 - .5, .16)); return np.clip(np.maximum(pic(u, v)[..., 0] * 1.05, .42 * net), 0, 1)
    return at


@outfit
def kebaya_hitam(b):
    """Black lace kebaya with short scalloped sleeves, a grey batik wrap, dark sandals, a thin chain, two low bunches tied in white."""
    hem = b.hip - .42; low = b.ground + 1.25; r = tall_room(b, low - .5, 6.0, .085, 2.9); mid = (b.slice[1](b.hip) + b.slice[2](b.hip)) / 2; net = lace(b)
    S = shirt_field(b, r, .075, [(0, .06), (.4, .08), (.8, .11), (1.2, .12)], [(hem - 1, .15), (hem, .14), (b.hip + .3, .11), (b.waist, .08), (b.shoulder - .6, .08)], folds=.03, loose=.30, square=2.1)
    skirt = b.trunk(r.x, curve([(low - 1, .10), (b.knee, .13), (b.hip, .06), (b.waist, .04)]), square=2.15, loose=lambda y: .85 * ease(-y, -b.hip, -b.knee)); skirt = np.maximum(skirt, np.where(r.x[..., 1] > hem - .02, S + .09, -9))
    pic = batik_cloth(width=1.9, seed=12)

    def wrap(P, N):
        x, y = P[..., 0], P[..., 1]; u = 1.75 * np.arctan2(x, P[..., 2] - mid); m = pic(u, y); g = np.clip((m @ [.4, .4, .2] - .13) / .55, 0, 1); front = P[..., 2] > mid; at = .16 + .02 * (y - low); d = x - at
        strip = (np.abs(d) < .20) & front; zig = np.abs(((y / .24) % 1) - .5) * .5; g = np.where(strip, np.where(np.abs(np.abs(d) - .09) < zig * .45, .85, .10), g); band = y - low; edge = (band < .34); g = np.where(edge, np.where(np.abs(((u / .20) % 1) - .5) < .30 * np.clip(1 - np.abs(band - .18) / .15, 0, 1), .80, .06), g); g = np.where(np.abs(band - .38) < .02, .8, g)
        a = np.array([.075, .078, .095]) * (1 - g[..., None]) + np.array([.74, .74, .76]) * g[..., None]; fold = bump(d + .22, .025) * front; return a * (1 - .6 * fold)[..., None], .003 * g - .024 * fold + .8 * cloth_height(P, N, b, 772) - .010 * bump(band - .08, .012)
    b.add("Robe", r, skirt, 6500, wrap, [lambda p: p[..., 1] - low, lambda p: b.waist + .3 - p[..., 1]], weigh=lap(b), size=2048, hide=.3, calm=8)
    v = b.base[b.used]; b.hidden |= set(b.used[(v[:, 1] > low + .35) & (v[:, 1] < b.waist + .1) & (np.abs(v[:, 0]) < 2.0)])      # the legs move otherwise than the wrap
    neck = lambda p: np.where(p[..., 2] > .2, np.maximum(np.abs(p[..., 0]) - .50 * ease(p[..., 1], b.shoulder - .62, b.neck + .1) - .10, b.shoulder - .58 - p[..., 1]), 9)
    scallop = lambda k: .055 * np.abs(np.sin(k)); edge = lambda p: p[..., 1] - hem - .20 * ease(np.abs(p[..., 0]), .1, 1.2) + scallop(np.arctan2(p[..., 0], p[..., 2] - .1) * 17)

    def cuff(p):
        t = sleeve_end(b, .80, .4)(p.reshape(-1, 3)).reshape(p.shape[:-1]); return t + scallop(p[..., 2] * 13)

    S = drape(b, r, S)

    def thread(P, N, _=None):
        u, v = along(b, P); k = net(u, v); x, y = P[..., 0], P[..., 1]; arm = ease(np.abs(x), 1.45, 1.75) * ease(y, b.waist + 1.0, b.waist + 1.5); yoke = ease(y, b.shoulder - .55, b.shoulder - .15); bare = np.maximum(arm, yoke); ground = np.array([.030, .029, .032]) * (1 - bare)[..., None] + np.array([.33, .215, .155]) * bare[..., None]
        a = ground * (1 - k[..., None]) + np.array([.062, .058, .062]) * k[..., None]; front = N[..., 2] > .1; e = edge(P); band = (e < .16) | ((np.abs(x) < .16) & front) | (np.abs(neck(P)) < .10); a = np.where(band[..., None], np.array([.055, .052, .056]) * (1 + .6 * np.sin((x + y + P[..., 2]) * 50) ** 2)[..., None], a)
        return a, .014 * k + .7 * cloth_height(P, N, b, 773) + .008 * band - .014 * bump(np.abs(x) - .16, .012) * front
    blouse(b, r, S, hem - .5, thread, top=lambda p: b.neck + .16 - .40 * ease(p[..., 2], -.4, .9) - p[..., 1], clips=[neck, edge, cuff], cuff=1.0, curve_=0, size=2048, tris=11000, name="Blouse", sp=.7)
    bands(b, (.17, .14, .125), [lambda u, x, y: np.minimum(.13 - np.abs(np.abs(x - .02) - 1.25 * (.80 - u) * (u < .80)), np.minimum(u - .40, .84 - u)), lambda u, x, y: .10 - np.abs(u - .50 + .04 * x)], (.13, .11, .10), .10, .10); neck_chain(b, r, np.minimum(S, r.d - .01), (.72, .70, .66), drop=.18)
    ch, tp, zc, v = head_of(b); hair = (.062, .058, .062); knots = [np.array([s * .92, ch + .22, zc - .42]) for s in (1, -1)]; combed(b, r, S, hair, knots, part=0., front=2.04); wisps(b, r, hair, [[(s * .50, 1.80, .06), (s * .74, 1.35, .09), (s * .84, .85, .12), (s * .80, .35, .13)] for s in (1, -1)], .075)
    for s, k, nm in ((1, knots[0], "TailL"), (-1, knots[1], "TailR")):
        tail(b, r, S, hair, [k + [-s * .22, .55, -.02], k + [-s * .02, .12, .0], k + [s * .02, -.35, .18], k + [-s * .02, -.95, .62], k + [-s * .06, -1.55, .95], k + [-s * .04, -2.05, 1.05]], [(0, .16), (.22, .13), (.5, .25), (.8, .21), (1, .06)], nm, n=7, wave=.06, seed=11 + s, tris=3500, head=ch - .4); tie(b, k + [-s * .01, .06, .01], (0, 1, -.1), (.93, .93, .94), .235, .075, "HairTie" + nm[-1])
    phone(b)


@outfit
def blus_mustard(b):
    """Mustard top with a square neck and puffed sleeves, dark blue jeans, a small bag on a chain, white trainers, long wavy black hair."""
    hem = b.hip + .05; r = tall_room(b, hem - .7, 6.0, .08, 2.9); ochre = np.array([.68, .50, .17]); neck = square_neck(b, .96, .50, .30)
    S = shirt_field(b, r, .10, [(0, .14), (.25, .30), (.50, .36), (.66, .24), (.74, .09), (.9, .12), (1.2, .14)], [(hem - 1, .26), (hem, .22), (b.waist, .17), (b.shoulder - .6, .11)], folds=.06, loose=.55, square=2.2); jeans = ladies_jeans(b, (.215, .255, .345), b.waist + .1, (r, S, hem))

    S = drape(b, r, S)

    def crinkle(P, N, low):
        u, v = along(b, P); g = waves(np.stack([u, v * .10, 0 * u], -1), (.10, .6, 1), 781); gather = waves(np.stack([u, v * .3, 0 * u], -1), (.16, .8, 1), 782, sharp=.6); e = neck(P); near = bump(e - .30, .35); h = .014 * g + .016 * gather * (.4 + near) + .7 * cloth_height(P, N, b, 783) - .014 * bump(e - .20, .014) - .012 * arm_line(b, P, .74, .035) - .009 * bump(low(P) - .10, .013)
        return ochre * (1 + .10 * g + .05 * gather)[..., None], h
    top = blouse(b, r, S, hem, crinkle, top=lambda p: b.neck + .30 - p[..., 1], clips=[neck, sleeve_end(b, .74, .4)], cuff=.80, size=2048, tris=11000, curve_=.10)
    sand = (.76, .68, .59); path, n = sash(b, r, np.minimum(S, r.d - .05), (.74, .60, .36), (-.95, b.shoulder + .55), (1.60, b.hip + .62), width=.05, name="Strap"); v, f, _, w = b.pieces.pop().outer; k = np.arange(len(path)); path = np.stack([np.interp(np.linspace(0, len(path), 260, endpoint=False), np.r_[k, len(path)], np.r_[path[:, i], path[0, i]]) for i in range(3)], 1)
    b.solid("Chain", *tube(path, .032 * (1 + .45 * (np.arange(260) % 2)), 5, 1, closed=True), np.repeat(w.reshape(len(k), 4, -1)[:, 0][(np.arange(260) * len(k) // 260)], 5, 0), (.74, .60, .36), .3); purse(b, [top, jeans], (1.42, b.hip + .30), sand, size=(.46, .36, .16)); trainers(b); long_hair(b, r, S, DARK, sleek=False); earrings(b, (.75, .74, .72), drop=.28); neck_chain(b, r, r.d - .01, (.75, .74, .72), drop=.30); phone(b)


@outfit
def kaus_hitam(b):
    """Plain black tee over dark slim jeans, a gold chain and bracelet, white trainers, a high ponytail and a parted fringe."""
    hem = b.hip + .05; r = tall_room(b, hem - .7, 6.0, .08, 2.9); black = np.array([.125, .125, .13]); collar = lambda p: b.neck + .16 - .44 * ease(p[..., 2], -.4, .9) - p[..., 1]
    S = shirt_field(b, r, .085, [(0, .06), (.4, .09), (.8, .14), (1.2, .15)], [(hem - 1, .20), (hem, .18), (b.waist, .14), (b.shoulder - .6, .09)], folds=.055, loose=.55, square=2.2); S = drape(b, r, S); ladies_jeans(b, (.135, .155, .215), b.waist + .1, (r, S, hem))

    def jersey(P, N, low):
        e = collar(P); return black * (1 + .10 * bump(e, .10))[..., None], cloth_height(P, N, b, 791) - .012 * bump(e - .13, .013) - .010 * arm_line(b, P, .70, .03) - .010 * armhole(b, P, 1.60) - .010 * bump(low(P) - .12, .013)
    blouse(b, r, S, hem, jersey, top=collar, clips=[sleeve_end(b, .76, .4)], cuff=.80, tris=9000, curve_=.05); neck_chain(b, r, np.minimum(S, r.d - .01), (.80, .62, .28), drop=.18); trainers(b); bracelet(b, "Right"); earrings(b, hoop=.09)
    ch, tp, zc, v = head_of(b); knot = np.array([0, ch + 2.35, zc - .92]); combed(b, r, S, DARK, [knot], part=0., front=2.08)
    tail(b, r, S, DARK, [knot + [0, -.02, .08], knot + [0, .14, -.22], knot + [.02, -.10, -.55], knot + [.05, -.95, -.72], knot + [.04, -1.9, -.62], knot + [.08, -2.7, -.50]], [(0, .13), (.12, .18), (.4, .31), (.75, .25), (1, .08)], n=9, wave=.10, seed=9); tie(b, knot + [0, .04, -.04], (0, .5, -1), np.array(DARK) * .7, .20, .07)
    fringe(b, r, DARK, 1.50, .72, .12, .62, 7, gap=.26); phone(b)


def head_cloth(b, colour=(.86, .84, .79)):
    """A plain cloth wound round the hair and knotted at the back."""
    r = head_room(b, .055, .16, wide=.6); x, y, z = np.moveaxis(r.x, -1, 0); ch, top, zc, v = head_of(b); zb = v[:, 2].min(); c = np.array(colour)
    edge = lambda p: p[..., 1] - (ch + 1.12 + 1.02 * ease(p[..., 2], zc - .55, zc + .65)); d = gaussian_filter(np.minimum(r.skin, r.d), .16 / r.h); F = np.maximum(d - .22, y - top - .28)
    for s, w in ((0, .30), (.42, .20), (-.42, .20)):          # the knot and its two short ends
        F = smin(F, (np.sqrt(((x - s) / w) ** 2 + ((y - ch - 1.42 + .45 * abs(s)) / .20) ** 2 + ((z - zb + .20) / .20) ** 2) - 1) * .20, .12)
    F = np.minimum(F, r.d - .16) + .018 * np.sin((y + .45 * x) * 17) * ease(y, ch + 1.3, ch + 1.7)

    def cloth(P, N):
        k = (P[..., 1] + .45 * P[..., 0]) * 17 / (2 * np.pi); e = edge(P); return c * (1 - .10 * bump(k % 1 - .75, .16))[..., None], .012 * waves(P, (1.2, .5, 1.2), 795) - .014 * bump(e - .10, .016)
    b.covered = lambda p: edge(p) > .12; b.add("Cap", r, F, 3000, cloth, [edge], weigh=on_head(b), size=1024, hide=.2, smooth=1)


def rice_basket(b, at, size=1.0):
    """A bamboo basket on square feet with a pointed lid, carried on the back."""
    n = 48; q = np.linspace(0, 2 * np.pi, n, endpoint=False); rows = []
    for y, k, sq_ in ((-.62, .02, 1), (-.62, .50, .45), (-.30, .66, .7), (.10, .80, 1), (.30, .84, 1), (.30, .92, 1), (.38, .92, 1), (.62, .56, 1), (.86, .20, 1), (.98, .02, 1)):
        c = lambda t: np.sign(t) * np.abs(t) ** sq_; rows.append(np.stack([k * c(np.cos(q)), np.full(n, y), k * c(np.sin(q))], 1))
    v = np.vstack(rows) * size; m = len(rows); f = np.array([p for i in range(m - 1) for j in range(n) for p in ((i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n))])
    f = f if (normals(v, f) * v).sum() > 0 else f[:, ::-1]; at = np.asarray(at, float)

    def weave(P, N):
        l = (P - at) / size; u = np.arctan2(l[..., 2], l[..., 0]) * 42 / np.pi; w = (l[..., 1] - .35 * np.hypot(l[..., 0], l[..., 2]) * (l[..., 1] > .38)) / .045; k = np.sin(np.pi * u) * np.sin(np.pi * (w + (np.floor(u) % 2))); rim = np.abs(l[..., 1] - .34) < .05
        return np.where(rim[..., None], np.array([.52, .36, .19]), np.array([.80, .62, .36]) * (.86 + .16 * k)[..., None]), np.where(rim, .02, .016 * k)
    b.pieces.append(Piece("Bawaan_Bakul", v + at, f, np.tile(b.bone(Spine1=.6, Hips=.4), (len(v), 1)), weave, size=1024, thick=0, rough=.8))


@outfit
def jamu(b):
    """Seller of herbal drinks: striped green kebaya with gold clasps, brown batik wrap, a sling over the shoulder with a basket on the back, white head cloth, flip-flops."""
    hem = b.hip - .30; low = b.ground + 1.05; r = tall_room(b, low - .5, 6.0, .085, 2.9); mid = (b.slice[1](b.hip) + b.slice[2](b.hip)) / 2; green, tan, dark = np.array([.115, .165, .125]), np.array([.60, .47, .27]), np.array([.075, .085, .07])
    S = shirt_field(b, r, .085, [(0, .07), (.5, .09), (1, .11), (1.6, .13), (1.85, .15), (2.2, .10)], [(hem - 1, .19), (hem, .18), (b.hip + .3, .14), (b.waist, .09), (b.shoulder - .6, .09)], folds=.035, loose=.35, square=2.1)
    skirt = b.trunk(r.x, curve([(low - 1, .10), (b.knee, .14), (b.hip, .07), (b.waist, .04)]), square=2.15, loose=lambda y: .85 * ease(-y, -b.hip, -b.knee)); skirt = np.maximum(skirt, np.where(r.x[..., 1] > hem - .02, S + .09, -9))

    def wrap(P, N):
        x = P[..., 0]; Q = np.stack([np.sin(np.arctan2(x, P[..., 2] - mid)), P[..., 1], np.cos(np.arctan2(x, P[..., 2] - mid))], -1); a, h = parang(Q, low, (.21, .125, .075), (.74, .55, .35), (.52, .31, .15)); d = x - .34 - .05 * (P[..., 1] - low); fold = bump(d, .028) * (P[..., 2] > mid)
        return a * (1 - .6 * fold)[..., None], h - .026 * fold + .8 * cloth_height(P, N, b, 797)
    b.add("Robe", r, skirt, 6500, wrap, [lambda p: p[..., 1] - low, lambda p: b.waist + .3 - p[..., 1]], weigh=lap(b), size=2048, hide=.3, calm=8)
    v = b.base[b.used]; b.hidden |= set(b.used[(v[:, 1] > low + .35) & (v[:, 1] < b.waist + .1) & (np.abs(v[:, 0]) < 2.0)])
    S = drape(b, r, S); neck = lambda p: np.where(p[..., 2] > .2, np.maximum(np.abs(p[..., 0]) - .46 * ease(p[..., 1], b.shoulder - .55, b.neck + .1) - .06, b.shoulder - .50 - p[..., 1]), 9); edge = lambda p: p[..., 1] - hem + .22 * bump(np.abs(p[..., 0]) - .1, .35) * (p[..., 2] > mid)

    def lurik(P, N, _=None):
        x, y = P[..., 0], P[..., 1]; along_ = 0 * x; on = np.zeros(x.shape, bool)
        for s in ("Left", "Right"):
            t, q = b.arm(P, s); m = (t > .10) & (q < 1.4) & (np.sign(x) == (1 if s == "Left" else -1)); on |= m; along_ = np.where(m, t * 2.7, along_)
        side = np.abs(N[..., 0]) > .72; u = np.where(on, along_, np.where(side, P[..., 2] + 5, x)) / .26; k = u % 1; c = np.where((k < .16)[..., None], tan, green); c = np.where(((k > .42) & (k < .50))[..., None], tan * .8, c); c = np.where(((k > .66) & (k < .86))[..., None], dark, c)
        front = (N[..., 2] > .1) & ~on; panel = (np.abs(x) < .24) & front; c = np.where(panel[..., None], dark * 1.15, c); lapel = bump(np.abs(x) - .24, .016) * front + bump(np.abs(x) - .50, .014) * front; h = cloth_height(P, N, b, 796) - .020 * lapel - .010 * armhole(b, P, 1.60); c = c * (1 - .35 * lapel)[..., None]
        for i in range(3):
            yy = b.shoulder - .80 - .42 * i; e = np.maximum(np.abs(x) - .30, np.abs(y - yy) - .055 - .03 * np.abs(np.cos(x * 12))); m = (e < 0) & front; c = np.where(m[..., None], np.array([.78, .60, .26]) * (1 - .4 * (np.hypot(np.abs(x) - .14, y - yy) < .03))[..., None], c); h = h + .03 * m
        return c * (1 + .05 * waves(P, (.7, .7, .7), 798))[..., None], h
    top = blouse(b, r, S, hem - .5, lurik, top=lambda p: b.neck + .20 - .40 * ease(p[..., 2], -.4, .9) - p[..., 1], clips=[neck, edge], cuff=1.95, curve_=0, size=2048, tris=11000, sp=.7)
    path, n = sash(b, r, np.minimum(S, r.d - .05), (.36, .21, .12), (-.95, b.shoulder + .50), (1.30, b.hip + .85), width=.34, name="Sling"); painted(b, "Sling", lambda P, N: parang(P * [1.4, 1, 1.4], low, (.30, .17, .09), (.80, .60, .36), (.60, .38, .18)), 1024)
    back = b.slice[1](b.waist); rice_basket(b, (.35, b.waist + .35, min(back, b.base[b.used][:, 2].min()) - 1.05), 1.2); flipflops(b, (.60, .44, .26), (.74, .60, .40))
    ch, tp, zc, v = head_of(b); combed(b, r, S, (.075, .066, .064), [np.array([0, ch + 1.0, v[np.abs(v[:, 1] - ch - 1.0) < .15][:, 2].min() - .05])], part=0., front=2.06); head_cloth(b); earrings(b, hoop=.07)
