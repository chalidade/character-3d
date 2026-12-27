"""The outfits that build.py cannot make from the ready-made shirt: each one is a function that cuts and paints its pieces."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
import trimesh
from shapely.geometry import MultiPoint
from tailor import Body, Piece, Room, clip, ease, even, join, normals, rims, smin, tube, unit, waves

X, Y, Z = np.eye(3)
OUTFITS = {}


def outfit(fn):
    OUTFITS[fn.__name__] = fn
    return fn


def bump(d, w):
    return np.exp(-(d / w) ** 2)


def curve(points):
    a = np.array(sorted(points), float)
    f = PchipInterpolator(a[:, 0], a[:, 1])
    return lambda x: f(np.clip(x, a[0, 0], a[-1, 0]))


class Fitting:
    """The person being dressed, with rulers along the body."""

    def __init__(self, who, base, faces, names, heads, weights, ground, face, chin):
        self.who, self.base, self.w, self.ground, self.face, self.chin = who, base, weights, ground, face, chin
        self.J = {n: i for i, n in enumerate(names)}
        self.at = dict(zip(names, heads))
        self.polys = [vi for grp, vi, _ in faces if grp == "body"]
        self.used = np.array(sorted({i for f in self.polys for i in f}))
        self.body = Body(base, self.polys, weights)
        at = self.at
        self.neck, self.shoulder, self.hip = at["Neck"][1], at["LeftArm"][1], at["LeftUpLeg"][1]
        self.waist, self.knee, self.ankle = at["Spine"][1], at["LeftLeg"][1], at["LeftFoot"][1]
        self.crotch = self.hip - .45
        arm = sum(weights[:, self.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand"))
        t = self.used[arm[self.used] < .25]                 # outline of the trunk and legs, slice by slice
        t = base[t][np.abs(base[t][:, 0]) < 2.4]
        ys = np.arange(ground, self.shoulder + .3, .25)
        near = [t[np.abs(t[:, 1] - y) < .3] for y in ys]
        rows = np.array([(np.abs(p[:, 0]).max(), p[:, 2].min(), p[:, 2].max()) if len(p) > 3 else (np.nan,) * 3 for p in near])
        ok = ~np.isnan(rows[:, 0])
        self.slice = [lambda y, c=gaussian_filter(rows[ok, k], 1.0): np.interp(y, ys[ok], c) for k in range(3)]
        g = ys[ok]; chest = g < self.shoulder - .5           # the same outline for loose cloth, which falls straight from its widest point
        hung = []
        for k, sign in ((0, 1), (1, -1), (2, 1)):
            c = self.slice[k](g) * sign
            c[chest] = np.maximum.accumulate(c[chest][::-1])[::-1]
            hung.append(lambda y, c=gaussian_filter(c, 1.2) * sign: np.interp(y, g, c))
        self.hung = hung
        self.pieces, self.hidden, self.sole, self.covered = [], set(), None, None

    def arm(self, p, side):
        """Along the arm (0 shoulder, 1 elbow, 2 wrist), distance from the bone, and the angle round it."""
        s, e, h = (self.at[side + n] for n in ("Arm", "ForeArm", "Hand"))
        ux, U = unit(e - s), np.linalg.norm(e - s); ax, L = unit(h - e), np.linalg.norm(h - e)
        a, b = (p - s) @ ux, (p - e) @ ax
        up = np.linalg.norm(p - s - a[..., None] * ux, axis=-1); lo = np.linalg.norm(p - e - b[..., None] * ax, axis=-1)
        k = ease((p - e) @ unit(ux + ax), -.35, .35)
        return a / U * (1 - k) + (1 + b / L) * k, up * (1 - k) + lo * k

    def leg(self, p, side):
        """Along the leg (0 hip, 1 knee, 2 ankle) and distance from the bone."""
        s, e, h = (self.at[side + n] for n in ("UpLeg", "Leg", "Foot"))
        ux, U = unit(e - s), np.linalg.norm(e - s); ax, L = unit(h - e), np.linalg.norm(h - e)
        a, b = (p - s) @ ux, (p - e) @ ax
        up = np.linalg.norm(p - s - a[..., None] * ux, axis=-1); lo = np.linalg.norm(p - e - b[..., None] * ax, axis=-1)
        k = ease((p - e) @ unit(ux + ax), -.4, .4)
        return a / U * (1 - k) + (1 + b / L) * k, up * (1 - k) + lo * k

    def limb(self, kind, straight=False):
        """Thickness of the bare limb as a function of the position along it."""
        t, r = getattr(self, kind)(self.base[self.used], "Left")
        g = np.linspace(.35, 1.8, 16)
        m = [np.percentile(r[(np.abs(t - c) < .06) & (r < 1.3)], 80) for c in g]
        if kind == "leg" and straight:                      # loose cloth skips the hollow above and below the calf
            m = np.maximum(m, np.interp(g, [.6, 1.35, 1.8], [m[3], np.max(m[8:12]), m[-1] + .06]))
        return lambda x: np.interp(x, g, m)

    def trunk(self, p, room, front=None, back=None, side=None, square=2.4, loose=1.0):
        """An even tube round the trunk: room (and front/back/side extras) are functions of height.
        loose: 0 follows the waist, 1 falls straight from the chest."""
        y = p[..., 1]
        nil = lambda y: 0
        s = [(lambda y, a=a, h=h: a(y) * (1 - loose) + h(y) * loose) for a, h in zip(self.slice, self.hung)]
        a = s[0](y) + room(y) + (side or nil)(y)
        z0, z1 = s[1](y) - room(y) - (back or nil)(y), s[2](y) + room(y) + (front or nil)(y)
        c, b = (z0 + z1) / 2, (z1 - z0) / 2
        q = (np.abs(p[..., 0] / a) ** square + np.abs((p[..., 2] - c) / b) ** square) ** (1 / square)
        return (q - 1) * np.minimum(a, b)

    def room(self, lo, hi, h, soft=.12):
        return Room(self.body, lo, hi, h, soft)

    def add(self, name, r, field, tris, paint, clips=(), hide=.3, allow=None, calm=6, weigh=None, whole=False, smooth=1, **k):
        """Cut a piece out of `field`, trim it with `clips` (functions that are positive where cloth stays), and paint it."""
        v, f = r.cut(field, tris, whole)
        v = even(v, f, smooth, .5)
        for c in clips:
            v, f = clip(v, f, c(v))
        w = self.body.weights(v, allow)
        w = even(w, f, calm, .7)
        if weigh:
            w = weigh(v, w)
        w = np.maximum(w, 0); w /= w.sum(1, keepdims=True)
        p = Piece(name, v, f, w, paint, **k)
        self.pieces.append(p)
        if hide is not None:                                # skin well under the cloth is left out
            b = self.base[self.used]
            deep = r.at(field, b) < -.03
            inside = ((b > r.lo) & (b < r.lo + (np.array(field.shape) - 1) * r.h)).all(1)
            for c in clips:
                deep &= c(b) > hide
            self.hidden |= set(self.used[deep & inside])
        return p

    def drop(self, p, out, onto, reach=2.5):
        """Slide points along -out until they touch the pieces in `onto`."""
        v, f = join(*[(q.outer[0], q.outer[1]) for q in onto])
        n = np.vstack([q.outer[2] for q in onto]); w = np.vstack([q.outer[3] for q in onto])
        m = trimesh.Trimesh(v, f, process=False)
        from trimesh.ray.ray_pyembree import RayMeshIntersector
        hit, ray, t = RayMeshIntersector(m).intersects_location(p + out * reach, -out, multiple_hits=False)
        pos, nn, ww = np.full(p.shape, np.nan), np.array(out, float), np.zeros((len(p), w.shape[1]))
        b = trimesh.triangles.points_to_barycentric(v[f[t]], hit).clip(0, 1)
        pos[ray], nn[ray], ww[ray] = hit, unit(np.einsum("ij,ijk->ik", b, n[f[t]])), np.einsum("ij,ijk->ik", b, w[f[t]])
        return pos, nn, ww

    def solid(self, name, v, f, w, colour, rough=.5, **k):
        p = Piece(name, v, f, np.broadcast_to(w, (len(v), self.w.shape[1])).copy(), None, thick=0, colour=tuple(np.array(colour) ** 2.2), rough=rough, **k)
        self.pieces.append(p)
        return p

    def bone(self, **k):
        w = np.zeros(self.w.shape[1])
        for n, a in k.items():
            w[self.J[n]] = a
        return w

    def sew(self, g, world, skin):
        for p in self.pieces:
            p.sew(g, world)
        legs = [p for p in self.pieces if p.name in ("Trousers", "Robe")][0]
        self.legs, self.legs_w = world(legs.outer[0]), legs.outer[3]


def dress(who, base, faces, names, heads, weights, ground, face, chin, src):
    b = Fitting(who, base, faces, names, heads, weights, ground, face, chin)
    OUTFITS[who["wear"]](b)
    return b


# --- shared cuts -------------------------------------------------------------
def by_side(b):
    """Trousers: each leg's cloth follows its own leg."""
    legs = {s: [b.J[s + n] for n in ("UpLeg", "Leg", "Foot", "ToeBase")] for s in ("Left", "Right")}

    def weigh(v, w):
        w = w.copy()
        k = ease(v[:, 0], -.12, .12)
        w[:, legs["Right"]] *= (1 - k)[:, None]; w[:, legs["Left"]] *= k[:, None]
        for s in legs:                                      # the hem stays with the shin, not the foot
            w[:, legs[s][1]] += w[:, legs[s][2]] + w[:, legs[s][3]]; w[:, legs[s][2:]] = 0
        return w / np.maximum(w.sum(1, keepdims=True), 1e-9)
    return weigh


def skirted(b, spread=.55):
    """Skirts and long tunics: the thighs pull their own side along, shared softly in the middle."""
    def weigh(v, w):
        w = w.copy()
        k = ease(v[:, 0], -spread, spread)
        for n in ("UpLeg", "Leg"):
            i, j = b.J["Left" + n], b.J["Right" + n]
            both = w[:, i] + w[:, j]
            if n == "Leg":
                both = both + sum(w[:, b.J[s + m]] for s in ("Left", "Right") for m in ("Foot", "ToeBase"))
            w[:, i], w[:, j] = both * k, both * (1 - k)
        for s in ("Left", "Right"):
            for m in ("Foot", "ToeBase"):
                w[:, b.J[s + m]] = 0
        return w
    return weigh


def trousers(b, colour, room, hem, top, tris=9000, rise=.10, crease=.0, folds=.02, paint=None, size=1024, freq=(1.0, .35, 1.0), break_=.022, under=None):
    """room: extra radius from hip to ankle as [(0..2, r)], hem: height above the ground, top: height of the waistband."""
    lo, hi = [-2.9, b.ground - .1, -1.9], [2.9, top + .35, 2.3]
    r = b.room(lo, hi, .085)
    x = r.x
    extra, bare = curve(room), b.limb("leg", True)
    F = r.d - rise + 2 * ease(b.knee + .6 - x[..., 1], 0, 1.2)      # no cloth on the feet
    for s in ("Left", "Right"):
        t, q = b.leg(x, s)
        cuff = ease(t, .9, 1.9)
        fold = folds * waves(x, freq, 5, sharp=.7) * ease(t, .15, .6) + break_ * waves(x, (.4, 2.2, .4), 6) * (bump(t - 1.0, .12) + ease(t, 1.6, 1.95))
        tube_ = np.where(t > .2, q - bare(t) - extra(t) - fold + .8 * (1 - ease(t, .2, .75)), 9)
        F = smin(F, tube_, .25)
    F = np.maximum(F, (x[..., 1] - top - .3))
    if under:                                               # stay inside the top that hangs over them
        q, G, low = under
        F = np.maximum(F, np.where(x[..., 1] > low, q.at(G, x.reshape(-1, 3)).reshape(F.shape) + .10, -9))
    knee = [b.at[s + "Leg"] for s in ("Left", "Right")]
    c = np.array(colour)

    def cloth(P, N):
        y, xx = P[..., 1], P[..., 0]
        h = .012 * waves(P, (1.6, .8, 1.6), 21) * ease(-y, -b.hip, 1.0 - b.hip) + .010 * waves(P, (.8, 3.0, .8), 22, sharp=.8) * sum(bump(np.linalg.norm(P - k, axis=-1), .7) for k in knee)
        line = np.zeros_like(y)
        if crease:                                          # pressed front crease
            for s in ("Left", "Right"):
                hp, kn, an = (b.at[s + n] for n in ("UpLeg", "Leg", "Foot"))
                cx = np.interp(-y, [-hp[1], -kn[1], -an[1]], [hp[0], kn[0], an[0]])
                h = h + crease * bump(xx - cx, .03) * (N[..., 2] > .3) * ease(hp[1] - y, .2, 1.2)
        seam = bump(xx, .02) * (y > b.crotch + .1) * (np.abs(N[..., 2]) > .4)          # fly and seat seam
        band = bump(y - (top - .32), .015)
        side = bump(P[..., 2] - (b.slice[1](y) + b.slice[2](y)) / 2, .015) * (np.abs(N[..., 0]) > .7)
        h = h - .010 * (seam + band + .7 * side) - .010 * bump(y - b.ground - hem - .22, .015)
        out = c * np.ones(y.shape + (1,))
        if paint:
            out, h = paint(P, N, out, h)
        return out, h
    return b.add("Trousers", r, F, tris, cloth, [lambda p: p[:, 1] - b.ground - hem, lambda p: top - p[:, 1]], weigh=by_side(b), size=size,
                 allow=lambda p, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")) < .1)


def shirt_field(b, r, chest, sleeve, waist, shoulder=.08, neck=.05, seat=None, square=2.5, blend=.45, folds=.05, slouch=.06, loose=1.0):
    """A loose top with sleeves. chest: room over the skin; waist: [(height, room)] for the tube below the chest;
    sleeve: [(0..2, room)] along the arm."""
    x = r.x
    y = x[..., 1]
    over = chest + (neck - chest) * ease(y, b.neck - .1, b.neck + .35) + (shoulder - chest) * ease(y, b.shoulder + .2, b.shoulder + .7) * (1 - ease(y, b.neck - .1, b.neck + .35))
    extra = curve(sleeve)
    for s in ("Left", "Right"):                             # the sleeve is an even layer over the arm, creased at elbow and cuff
        t, q = b.arm(x, s)
        bend = bump(t - 1.0, .28) + .7 * ease(t, 1.55, 1.9)
        ring = slouch * waves(x, (1.3, 1.3, 1.3), 12) * bend + .5 * slouch * waves(x, (.8, .8, .8), 13) * ease(t, .3, .7)
        on = ease(t, .0, .55) * (1 - ease(q, 1.3, 1.9))
        over = over * (1 - on) + (extra(t) + ring) * on
    F = r.d - over
    fall = curve(waist)
    hang = waves(x, (.9, .12, .9), 11) * folds
    T = b.trunk(x, fall, square=square, loose=loose) - hang * ease(-y, -b.shoulder + .6, -b.hip + .2)
    T = np.where(y < b.shoulder - .35, T + .9 * ease(y, b.shoulder - 2.6, b.shoulder - .35), 9)
    F = np.where(y < min(waist)[0] - .4, T, smin(F, T, blend))
    return F


def sleeve_end(b, at):
    def c(p):
        out = np.full(len(p), 9.0)
        for s in ("Left", "Right"):
            t, q = b.arm(p, s)
            L = np.linalg.norm(b.at[s + "Hand"] - b.at[s + "ForeArm"])
            out = np.where((q < 1.4) & (t > 1.2), np.minimum(out, (at - t) * L), out)
        return out
    return c


def arm_line(b, P, at, w):
    """1 along a ring round both sleeves."""
    k = 0
    for s in ("Left", "Right"):
        t, q = b.arm(P, s)
        k = np.maximum(k, bump((t - at) * 2.6, w) * (q < 1.3) * (np.sign(P[..., 0]) == (1 if s == "Left" else -1)))
    return k


def armhole(b, P, x0, w=.014):
    """The seam where the sleeve is set in."""
    return bump(np.abs(P[..., 0]) - x0 - .10 * (P[..., 1] - b.shoulder), w) * (P[..., 1] > b.shoulder - 1.1)


def cloth_height(P, N, b, seed=31, amount=1.0):
    """Small creases for the normal map: hanging ones on the trunk, twisted ones on the sleeves."""
    arms = ease(np.abs(P[..., 0]), 1.6, 2.1)
    low = ease(b.shoulder - P[..., 1], .5, 3)
    return amount * ((.012 * waves(P, (1.0, .16, 1.0), seed) + .010 * waves(P, (1.6, .25, 1.6), seed + 3, sharp=.5)) * (1 - arms) * (.35 + .65 * low)
                     + .012 * waves(P, (.9, .5, 1.5), seed + 1) * arms + .006 * waves(P, (.5, .8, .5), seed + 2))


def button(P, at, r):
    """Height and mask of a flat round button facing forward."""
    d = np.hypot(P[..., 0] - at[0], P[..., 1] - at[1])
    m = (d < r) & (P[..., 2] > 0)
    holes = sum(np.hypot(P[..., 0] - at[0] - i * r * .25, P[..., 1] - at[1] - j * r * .25) < r * .13 for i in (-1, 1) for j in (-1, 1)) > 0
    return m, .012 * m * (.7 + .3 * (d > r * .7)) - .008 * (m & holes), holes & m


# --- the outfits ----------------------------------------------------------------
@outfit
def koko(b):
    """Long grey tunic with a stand collar and a chest pocket, matching trousers, sandals, knitted cap."""
    c = np.array([.70, .69, .68])
    hem = b.knee + .15
    r = b.room([-6.2, hem - .5, -2.4], [6.2, b.neck + .9, 3.2], .09)
    F = shirt_field(b, r, .16, [(0, .16), (.5, .18), (1, .20), (1.6, .20), (1.9, .10), (2.2, .10)],
                    [(hem - 1, .54), (b.hip - .5, .38), (b.waist, .26), (b.shoulder - .4, .16)], folds=.075)
    trousers(b, c * .98, [(0, .04), (.5, .06), (1, .12), (1.6, .18), (2, .16)], .75, b.waist - .4, folds=.03, under=(r, F, hem + .1))
    top = lambda p: b.neck + .46 - .42 * ease(p[..., 2], -.4, .9) - p[..., 1]
    slit = lambda p: np.hypot(np.maximum(b.hip - .75 - p[..., 1], 0) * 0 + np.abs(p[..., 2] - (b.slice[1](p[..., 1]) + b.slice[2](p[..., 1])) / 2), 0) - .30 * ease(b.hip - .7 - p[..., 1], 0, 1.6) + 9 * (p[..., 1] > b.hip - .7) + 9 * (np.abs(p[..., 0]) < 1.1)
    low = lambda p: p[..., 1] - hem - .55 * ease(1.0 - np.abs(p[..., 2] - .1), 0, .75) * (np.abs(p[..., 0]) > .9)
    neck_open = lambda p: np.maximum(np.abs(p[..., 0]) - .30 * ease(p[..., 1], b.neck - .62, b.neck + .1), np.where(p[..., 2] > .2, b.neck - .62 - p[..., 1], 9))
    pocket = (.95, b.shoulder - 1.25)

    def cloth(P, N):
        x, y = P[..., 0], P[..., 1]
        front = N[..., 2] > .1
        h = cloth_height(P, N, b)
        plack = (y > b.shoulder - 2.1) & (y < b.neck + .1) & front & (P[..., 2] > .3)
        h += .010 * plack * (np.abs(x) < .17) - .012 * bump(np.abs(x) - .17, .012) * plack - .012 * bump(y - b.shoulder + 2.1, .014) * (np.abs(x) < .17) * front
        dx, dy = np.abs(x - pocket[0]) - .48, np.abs(y - pocket[1]) - .55
        e = np.maximum(np.maximum(dx, dy), (np.abs(x - pocket[0]) + (pocket[1] - y) - .92) * .7)
        h += .010 * (e < 0) * front - .013 * bump(e, .012) * front - .008 * bump(e + .06, .010) * front - .010 * bump(y - pocket[1] - .40, .012) * (dx < 0) * front
        h -= .010 * armhole(b, P, 1.72) + .010 * arm_line(b, P, 1.82, .035) + .010 * bump(y - (b.neck + .06 - .25 * ease(P[..., 2], -.3, .9)), .014) * (np.abs(x) < 1.1)
        h -= .009 * bump(low(P) - .14, .014)
        a = c * np.ones(y.shape + (1,))
        for i in range(4):
            m, q, holes = button(P, (0, b.neck - .02 - i * .52), .055)
            a[m] = [.86, .85, .82]; a[holes] = [.3, .3, .3]; h = np.where(m, h + q, h)
        return a, h
    b.add("Tunic", r, F, 15000, cloth, [top, low, slit, neck_open, sleeve_end(b, 2.02)], weigh=skirted(b), size=2048, calm=10)
    knitted_cap(b)
    sandals(b)


def head_room(b, h=.05, soft=.14, low=0, wide=.5):
    """Space round the head, from `low` below the chin."""
    m = b.base[b.used]; m = m[m[:, 1] > b.chin[1] + .4]
    return b.room([m[:, 0].min() - wide, b.chin[1] - low, m[:, 2].min() - wide], [m[:, 0].max() + wide, m[:, 1].max() + wide, m[:, 2].max() + wide], h, soft)


def on_head(b):
    w = b.bone(Head=1)
    return lambda v, _: np.tile(w, (len(v), 1))


def knitted_cap(b, front=7.18, back=6.9, colour=(.90, .89, .86)):
    """White skullcap with an eyelet pattern."""
    r = head_room(b)
    top, mid = b.base[b.used][:, 1].max(), b.at["Head"][2] + .4
    edge = lambda p: p[..., 1] - (back + (front - back) * ease(p[..., 2], -.8, 1.3))
    F = r.d - .10 - .06 * ease(r.x[..., 1], front, top)

    def knit(P, N):
        e, a = edge(P), np.arctan2(P[..., 0], P[..., 2] - mid)
        R = np.hypot(P[..., 0], P[..., 2] - mid)
        rib = np.sin(a * 110)
        k = a * 14 / np.pi
        row = (e - .30) / .11
        zig = np.abs(((k + .5) % 1) - .5) * 2               # diamonds between the border and the crown
        dia = np.abs(np.abs(e - .56) / .24 + zig - 1)
        hole = ((np.sin(a * 56 + np.pi * (np.floor(row) % 2)) > .35) & (np.abs(row % 1 - .5) < .28) & (e > .28) & (e < .86) & (dia > .22)).astype(float)
        crown = e >= .92
        ring_ = np.sin(R * 62) * .5
        h = .006 * rib * (e < .22) + .012 * bump(e - .24, .02) + .012 * bump(e - .90, .02) - .016 * gaussian_filter(hole, 1) + .006 * ring_ * crown + .004 * rib * (~crown & (e >= .22))
        h = h + .010 * bump(dia, .16) * (e > .28) * (e < .86)
        out = np.array(colour) * (1 - .30 * gaussian_filter(hole, .8))[..., None]
        return out, h
    b.covered = lambda p: edge(p) > .15
    b.add("Cap", r, F, 2600, knit, [edge], weigh=on_head(b), size=1024, hide=.25, smooth=0)


class Foot:
    """Outline of a foot seen from above and rulers along it."""

    def __init__(self, b, side):
        self.side, s = side, 1 if side == "Left" else -1
        v = b.base[b.used]
        self.v = v = v[(v[:, 0] * s > 0) & (v[:, 1] < b.at[side + "Foot"][1])]
        self.low, self.heel, self.toe = v[:, 1].min(), v[:, 2].min(), v[:, 2].max()
        self.shape = MultiPoint(v[v[:, 1] < self.low + .45][:, [0, 2]]).convex_hull

    def u(self, p):
        return (p[..., 2] - self.heel) / (self.toe - self.heel)


def slab(shape, y0, y1, bevel=.05, step=.12):
    """A sole: the outline pulled up from y0 to y1 with a rounded edge."""
    ring = shape.segmentize(step).exterior
    n = int(ring.length / step)
    rows = []
    for d, y in ((-bevel, y0), (0, y0 + bevel), (0, y1 - bevel * .4), (-bevel * .4, y1)):
        q = shape.buffer(d).exterior
        k = np.array([q.interpolate(i / n, normalized=True).coords[0] for i in range(n)])
        j = np.hypot(*(k - np.array(ring.coords[0])).T).argmin()      # start every row at the same place
        rows.append(np.insert(np.roll(k, -j, 0), 1, y, 1))
    v = np.vstack(rows); f = []
    for r in range(3):
        for i in range(n):
            a, c, d, e = r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i
            f += [(a, c, d), (a, d, e)]
    for r, o in ((0, 1), (3, -1)):
        v = np.vstack([v, v[r * n:r * n + n].mean(0)]); f += [(r * n + (i + 1) % n, r * n + i, len(v) - 1)[::o] for i in range(n)]
    f = np.array(f)
    return v, f if trimesh.Trimesh(v, f, process=False).volume > 0 else f[:, ::-1]


def foot_weights(b, side, v):
    """Soles bend at the ball of the foot."""
    k = ease(v[:, 2], b.at[side + "ToeBase"][2] - .15, b.at[side + "ToeBase"][2] + .25)[:, None]
    return b.bone(**{side + "Foot": 1}) * (1 - k) + b.bone(**{side + "ToeBase": 1}) * k


def soles(b, colour, wide=.07, top=.10, rough=.8, name="Sole", trim=None):
    """Soles under both feet. The person stands on them, so b.ground is their underside."""
    parts, w = [], []
    for s in ("Left", "Right"):
        t = Foot(b, s)
        v, f = slab(t.shape.buffer(wide), b.ground, t.low + top)
        parts.append((v, f)); w.append(foot_weights(b, s, v))
    v, f = join(*parts)
    b.solid(name, v, f, np.vstack(w), colour, rough)
    b.sole = v


def sandals(b, colour=(.17, .13, .11), sole=(.10, .085, .08)):
    """Leather sandals: two straps over the foot and one round the heel."""
    soles(b, sole, .09, .05)
    for s in ("Left", "Right"):
        t = Foot(b, s)
        r = b.room([t.v[:, 0].min() - .3, t.low - .2, t.heel - .3], [t.v[:, 0].max() + .3, b.at[s + "Foot"][1] + .5, t.toe + .3], .04, .07)
        out = 1 if s == "Left" else -1

        def straps(p, t=t, out=out):
            u, y = t.u(p), p[..., 1] - t.low
            x = (p[..., 0] - t.shape.centroid.x) * out
            fore = .105 - np.abs(u - .70 + .10 * x)
            step = .085 - np.abs(u - .47 - .22 * x)
            heel = np.minimum(.10 - np.abs(y - .62 - .35 * np.maximum(u - .1, 0)) * .8, (.42 - u))
            return np.maximum(np.maximum(fore, step), heel) * 2

        def leather(P, N, t=t):
            e = straps(P)
            h = -.012 * bump(e - .05, .012) + .004 * waves(P, (3, 3, 3), 41)
            return np.array(colour) * (1 + .10 * waves(P, (1.2, 1.2, 1.2), 42))[..., None], h
        b.add("Straps" + s, r, r.d - .055, 2600, leather, [straps, lambda p, t=t: p[..., 1] - t.low - .02], size=512, hide=None, smooth=0, calm=1, thick=.03, turn=.06, rough=.6)


# --- shared parts, second half ---------------------------------------------------
SLACKS = [(0, .05), (.5, .05), (1, .06), (1.4, .07), (1.8, .22), (2, .26)]
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"


def stamp(text, at, height, turn=0.0, font=FONT):
    """A word printed on the cloth: returns f(a, b) in 0..1 for coordinates in the plane of the print."""
    size = 160
    f = ImageFont.truetype(font, size)
    x0, y0, x1, y1 = f.getbbox(text)
    im = Image.new("L", (x1 - x0 + 16, y1 - y0 + 16)); ImageDraw.Draw(im).text((8 - x0, 8 - y0), text, fill=255, font=f)
    m = np.asarray(im, float) / 255
    k = (y1 - y0) / height
    c, s = np.cos(turn), np.sin(turn)

    def ink(a, b):
        a, b = a - at[0], b - at[1]
        a, b = a * c + b * s, -a * s + b * c
        return map_coordinates(m, [m.shape[0] / 2 - b * k, m.shape[1] / 2 + a * k], order=1, cval=0)
    return ink


def box(P, at, half, corner=.0):
    """Signed distance to a rectangle on the front, with cut lower corners."""
    dx, dy = np.abs(P[..., 0] - at[0]) - half[0], np.abs(P[..., 1] - at[1]) - half[1]
    e = np.maximum(dx, dy)
    if corner:
        e = np.maximum(e, (np.abs(P[..., 0] - at[0]) + at[1] - P[..., 1] - half[0] - half[1] + corner) * .7)
    return e


def shoes(b, colour, sole, top=1.0, mouth=.72, low=.42, round_=.10, paint=None, thick=.12, rough=.75, band=None):
    """Closed shoes around the foot. top: height at the heel, low: height over the instep, mouth: where the opening ends (0 heel, 1 toe)."""
    soles(b, sole, .065, thick, .85)
    for s in ("Left", "Right"):
        t = Foot(b, s)
        r = b.room([t.v[:, 0].min() - .35, t.low - .2, t.heel - .35], [t.v[:, 0].max() + .35, b.at[s + "Foot"][1] + .8, t.toe + .35], .05, .12)
        F = r.d - round_
        edge = lambda p, t=t: t.low + low + (top - low) * (1 - ease(t.u(p), .12, mouth)) + 9 * (t.u(p) > mouth + .05) - p[..., 1]
        rim = lambda p, t=t: np.maximum(edge(p), (t.u(p) - mouth) * 2.4)

        def skin(P, N, t=t):
            c = np.array(colour) * np.ones(P.shape)
            h = -.010 * bump(rim(P) - .07, .012) + .003 * waves(P, (4, 4, 4), 51)
            return paint(P, N, c, h, t) if paint else (c, h)
        b.add("Shoe" + s, r, F, 1500, skin, [rim, lambda p, t=t: p[..., 1] - t.low - .02], size=512, hide=.12, smooth=1, calm=2, thick=.04, turn=.12, rough=rough)


def collar(b, r, F, colour, stand=.30, fall=.42, front=.5, spread=.42, gap=.0, tip=.28, back=.42, lean=.10, name="Collar", paint=None):
    """A folded shirt collar laid round the neck opening of the top in field F.
    front/back: height of its foot above the shoulder line's neck joint; tip: extra length of the points."""
    ax = np.array([0, 0, b.at["Neck"][2] + .12])
    n = 48
    a = np.linspace(gap, 2 * np.pi - gap, n)                # from the front, round the back
    d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    f = (1 + np.cos(a)) / 2                                 # 1 in front, 0 behind
    y0 = b.neck + back + (front - back) * f ** 1.2

    def radius(y):
        p = ax + d * 0; p[:, 1] = y
        t = np.linspace(.2, 2.6, 80)
        q = r.at(F, (p[:, None] + d[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(n, -1)
        i = (q > 0).argmax(1)
        return t[i]
    base = gaussian_filter(radius(y0 - .05), 2)
    point = np.exp(-(np.minimum(a - gap, 2 * np.pi - gap - a) / .55) ** 2)
    rows = []
    for k, (out, up) in enumerate([(-.01, -.10), (.03, stand * .5), (.03 + lean, stand), (.09 + lean, stand + .02), (.13 + lean, stand - .06), (.18 + lean, stand - fall * .55), (.22 + lean, stand - fall)]):
        rad = base + out + (spread * .25 * point * max(0, k - 3) / 3)
        y = y0 + up - (tip * point * max(0, k - 3) / 3)
        rows.append(np.stack([ax[0] + d[:, 0] * rad, y, ax[2] + d[:, 2] * rad], 1))
    v = np.vstack(rows); m = len(rows)
    fall_ = v.reshape(m, n, 3)
    for i in range(4, m):                                   # keep the leaf outside the cloth below it
        q = r.at(F, fall_[i])
        fall_[i] += d * np.maximum(.05 - q, 0)[:, None] * 1.2
    v = fall_.reshape(-1, 3)
    tri = []
    for i in range(m - 1):
        for j in range(n - 1):
            p = i * n + j
            tri += [(p, p + 1, p + n + 1), (p, p + n + 1, p + n)]
    tri = np.array(tri)
    c = np.array(colour)

    def cloth(P, N):
        return (c * np.ones(P.shape)) if paint is None else paint(P, N), .004 * waves(P, (2, 2, 2), 61)
    w = b.body.weights(v, lambda p, w: w[:, b.J["Head"]] < .5)
    w = np.maximum(even(w, tri, 6, .7), 0); w /= w.sum(1, keepdims=True)
    p = Piece(name, v, tri, w, cloth, size=512, thick=.03, turn=.05)
    b.pieces.append(p)
    return p


def lanyard(b, over, r, F, colour, low, card=None, width=.13, start=None, half=.62):
    """A ribbon from the back of the neck down to a card on the chest."""
    n0 = b.neck + .30
    pts = []
    for s in (1, -1):
        k = np.linspace(0, 1, 26)
        x = s * half * (1 - ease(k, .0, 1.0) ** 1.2) + s * .03
        y = n0 + (low - n0) * k
        pts.append(np.stack([x, y, 0 * k], 1))
    path = np.vstack([pts[0], pts[1][::-1]])
    path[:, 2] = 3
    pos, nn, ww = b.drop(path, np.tile(Z, (len(path), 1)), over, reach=3)
    ok = ~np.isnan(pos[:, 0]); pos, nn, ww = pos[ok], nn[ok], ww[ok]
    pos = gaussian_filter(pos, (1.2, 0)) + nn * .06
    i0, i1 = pos[0], pos[-1]                                # close it behind the neck, resting on the cloth
    ax = np.array([0, 0, b.at["Neck"][2] + .1])
    a0, a1 = np.arctan2(i0[0], i0[2] - ax[2]), np.arctan2(i1[0], i1[2] - ax[2])
    q = np.linspace(a1 % (2 * np.pi), a0 % (2 * np.pi), 18)[1:-1]
    d = np.stack([np.sin(q), 0 * q, np.cos(q)], 1)
    y = i0[1] + (b.neck + .34 - i0[1]) * np.sin(np.linspace(0, np.pi, 18)[1:-1]) ** .7
    t = np.linspace(.2, 2.6, 100)
    line = ax + d[:, None] * t[None, :, None]; line[..., 1] = y[:, None]
    far = t[(r.at(F, line.reshape(-1, 3)).reshape(len(q), -1) > .05).argmax(1)]
    ends = [np.hypot(i[0], i[2] - ax[2]) for i in (i1, i0)]
    far = gaussian_filter(np.concatenate([[ends[0]] * 3, far, [ends[1]] * 3]), 1.2)[3:-3]
    loop = ax + d * far[:, None]; loop[:, 1] = y
    ring_ = np.vstack([pos, loop])
    nr = np.vstack([nn, unit(d + [0, .4, 0])])
    v, f = tube(ring_, width / 2, 4, .25, nr, closed=True)
    w = np.vstack([ww, b.body.weights(loop, lambda p, w: w[:, b.J["Head"]] < .5)])
    b.solid("Lanyard", v, f, np.repeat(w, 4, 0), colour, .7)
    k = len(pts[0])
    at = pos[np.argmin(pos[:, 1])]
    if card:
        cw, ch = .30, .46
        y1 = at[1] - .10
        g = np.array([[x, y, 0] for y in np.linspace(y1, y1 - 2 * ch, 5) for x in (-cw, cw)])
        g[:, 2] = 3
        hit, hn, hw = b.drop(g, np.tile(Z, (len(g), 1)), over, reach=3)
        z = np.nanmax(hit[:, 2]) + .07
        v = np.array([[x, y, zz] for zz in (z, z - .035) for y in (y1, y1 - 2 * ch) for x in (-cw, cw)]) + [at[0], 0, 0]
        f = np.array([(0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3), (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5)])
        one = ww[np.argmin(pos[:, 1])]

        def face(P, N):
            a, e = (P[..., 0] - at[0]) / cw, (y1 - P[..., 1]) / ch
            out = np.ones(P.shape) * [.95, .96, .95]
            out[e < .45] = card
            head = np.hypot(a, (e - .85) * 1.4) < .26
            body = (np.hypot(a / 1.4, (e - 1.36) * 1.3) < .30) & (e < 1.32)
            out[(np.abs(a) < .55) & (e > .55) & (e < 1.32)] = [.75, .84, .90]
            out[head] = [.62, .42, .30]; out[body] = [.25, .30, .32]
            for i, (y, l) in enumerate([(1.45, .7), (1.60, .5), (1.72, .6)]):
                out[(np.abs(e - y) < .035) & (np.abs(a) < l)] = .25
            return out, 0 * a
        b.pieces.append(Piece("Card", v, f, np.tile(one, (8, 1)), face, size=256, thick=0, rough=.35, fine=0))


def peci(b, colour, front=7.52, back=7.10, height=8.5, fold=True):
    """A tall cap with an oval crown."""
    r = head_room(b, .055, .16, wide=.7)
    x, y, z = np.moveaxis(r.x, -1, 0)
    edge = lambda p: p[..., 1] - (back + (front - back) * ease(p[..., 2], -.8, 1.4))
    h = b.base[b.used]; h = h[(h[:, 1] > front - .15) & (h[:, 1] < front + .25)]
    a, z0, z1 = np.abs(h[:, 0]).max() + .11, h[:, 2].min() - .12, h[:, 2].max() + .12
    k = 1 - .10 * ease(y, front, height)
    q = (np.abs(x / a) ** 2.3 + np.abs((z - (z0 + z1) / 2) / ((z1 - z0) / 2)) ** 2.3) ** (1 / 2.3)
    crown = height - .10 * (x / a) ** 2 - .05 * ease(-z, -.6, .8)
    F = smax((q - k) * a, y - crown, .12)
    F = np.minimum(F, r.d - .06)                            # never thinner than the head

    def felt(P, N):
        e = edge(P)
        h = -.010 * bump(e - .10, .014) - .012 * bump(P[..., 1] - height + .20, .018) * (np.abs(N[..., 1]) < .8) - .010 * bump(P[..., 0], .014) * (N[..., 1] > .6)
        return np.array(colour) * np.ones(P.shape), h + .004 * waves(P, (1.2, 1.2, 1.2), 71)
    b.covered = lambda p: edge(p) > .15
    b.add("Cap", r, F, 2200, felt, [edge], weigh=on_head(b), size=512, hide=.2, smooth=1)


def smax(a, b, k):
    return -smin(-a, -b, k)


# --- more outfits ----------------------------------------------------------------
@outfit
def rompi(b):
    """White stand-collar shirt under a green field vest, with a lanyard, a white peci and dark trousers."""
    white, green = np.array([.90, .90, .88]), np.array([.40, .45, .28])
    hem = b.crotch + .10
    r = b.room([-6.2, hem - .5, -2.4], [6.2, b.neck + .9, 3.2], .09)
    S = shirt_field(b, r, .13, [(0, .14), (.5, .15), (1, .18), (1.6, .19), (1.9, .10), (2.2, .10)],
                    [(hem - 1, .26), (b.hip, .24), (b.waist, .20), (b.shoulder - .4, .13)], folds=.05, loose=.8)
    trousers(b, [.17, .17, .175], SLACKS, .34, b.waist - .4, crease=.012, folds=.02, under=(r, S, hem))
    top = lambda p: b.neck + .46 - .42 * ease(p[..., 2], -.4, .9) - p[..., 1]
    low = lambda p: p[..., 1] - hem - .18 * ease(np.abs(p[..., 0]), 1.0, 1.7)
    neck_open = lambda p: np.maximum(np.abs(p[..., 0]) - .16 * ease(p[..., 1], b.neck - .35, b.neck + .1), np.where(p[..., 2] > .2, b.neck - .35 - p[..., 1], 9))

    def cotton(P, N):
        x, y = P[..., 0], P[..., 1]
        h = cloth_height(P, N, b) - .010 * arm_line(b, P, 1.82, .035) - .010 * bump(y - (b.neck + .06 - .25 * ease(P[..., 2], -.3, .9)), .014) * (np.abs(x) < 1.1) - .009 * bump(low(P) - .12, .014)
        h -= .010 * bump(np.abs(x) - .16, .012) * (P[..., 2] > .3)
        a = white * np.ones(P.shape)
        for i in range(2):
            m, q, holes = button(P, (0, b.neck - .0 - i * .42), .05)
            a[m] = [.80, .79, .76]; h = np.where(m, h + q, h)
        return a, h
    shirt = b.add("Shirt", r, S, 11000, cotton, [top, low, neck_open, sleeve_end(b, 2.0)], weigh=skirted(b, .3), size=1024, calm=8)
    # vest
    vh = hem + .42
    chest, belly = (.98, b.shoulder - 1.05), (1.02, b.hip + .80)
    x, y, z = np.moveaxis(r.x, -1, 0)
    V = S - .10
    zmid = b.at["Spine"][2] + .1
    for (px, py), (w, hh) in ((chest, (.52, .50)), (belly, (.60, .62))):       # pockets stand off the cloth
        d = np.maximum(np.abs(np.abs(x) - px) - w, np.abs(y - py) - hh)
        V = V - .07 * (1 - ease(d, -.10, .02)) * ease(z, zmid, zmid + .5)
    body_ = lambda p: np.interp(p[..., 1], [b.shoulder - 1.75, b.shoulder - 1.25, b.shoulder - .4, b.shoulder + .3], [2.45, 1.86, 1.78, 1.62]) - np.abs(p[..., 0])
    vneck = lambda p: np.where(p[..., 2] > .1, np.abs(p[..., 0]) - np.interp(p[..., 1], [b.shoulder - 1.25, b.neck + .3], [.0, .72]), .1 + b.neck + .02 - p[..., 1])
    vneck_ = lambda p: np.where((p[..., 1] > b.shoulder - 1.25) | (p[..., 2] <= .1), vneck(p), 9)
    vlow = lambda p: p[..., 1] - vh

    def drill(P, N):
        x, y = P[..., 0], P[..., 1]
        front = (N[..., 2] > .15) & (P[..., 2] > zmid)
        h = .8 * cloth_height(P, N, b, 36)
        a = green * (1 + .03 * waves(P, (.6, .6, .6), 37))[..., None]
        for (px, py), (w, hh) in ((chest, (.52, .50)), (belly, (.60, .62))):
            q = P.copy(); q[..., 0] = np.abs(x)
            e = box(q, (px, py), (w, hh), .16)
            flap = box(q, (px, py + hh - .17), (w + .03, .20), .10)
            h += front * (-.016 * bump(e, .014) - .008 * bump(e + .07, .010) + .014 * (flap < 0) - .018 * bump(flap, .013) - .007 * bump(flap + .06, .009))
            h += front * .010 * (np.abs(np.abs(x) - px) < .10) * (e < -.03) * (flap > 0)
            for sx in (-1, 1):
                m, k, _ = button(P, (sx * px, py + hh - .27), .045)
                a[m] = green * .55; h = np.where(m, h + k, h)
        zipper = front * (np.abs(x) < .05) * (y < b.shoulder - 1.2)
        teeth = zipper * (np.sin(y * 90) > 0)
        a = np.where(zipper[..., None] > 0, np.array([.16, .17, .14]) + .22 * teeth[..., None], a)
        h -= .012 * bump(np.abs(x) - .13, .012) * front + .010 * bump(vlow(P) - .14, .013)
        edge = np.minimum(body_(P), np.abs(vneck_(P)))
        h -= .009 * bump(edge - .10, .012)
        yoke = np.abs(y - (b.shoulder - .15)) * (~front) + 9 * front
        h -= .010 * bump(yoke, .014)
        tag = box(P, (-.98, b.shoulder - .38), (.34, .075))
        a = np.where(((tag < 0) & front)[..., None], [.42, .27, .14], a); h += .012 * (tag < 0) * front
        X, Y = np.abs(x - .98), np.abs(y - b.shoulder + .36)
        hexa = np.maximum(X * .866 + Y * .5, Y) - .17
        a = np.where(((hexa < 0) & front)[..., None], np.where((np.abs(hexa + .05) < .018)[..., None], [.60, .45, .24], [.42, .27, .14]), a); h += .012 * (hexa < 0) * front
        return a, h
    vest = b.add("Vest", r, V, 11000, drill, [body_, vneck_, vlow, lambda p: b.neck + .28 - p[..., 1]], weigh=skirted(b, .3), size=2048, calm=8, hide=None)
    lanyard(b, [vest, shirt], r, V, (.10, .42, .24), b.shoulder - 1.75, card=(.16, .52, .32))
    peci(b, (.92, .92, .90))
    shoes(b, (.19, .19, .19), (.33, .33, .33), top=.95, low=.55, mouth=.42)


@outfit
def ojol(b):
    """Green rider's jacket and helmet with our own OJOL mark, black mask, dark trousers."""
    green, dark, grey = np.array([.08, .56, .26]), np.array([.05, .36, .18]), np.array([.72, .75, .74])
    hem = b.hip - .15
    r = b.room([-6.2, hem - .5, -2.4], [6.2, b.neck + 1.1, 3.2], .09)
    J = shirt_field(b, r, .20, [(0, .20), (.5, .23), (1, .27), (1.6, .28), (1.85, .16), (2.2, .12)],
                    [(hem - 1, .16), (hem, .18), (hem + .35, .36), (b.waist + .3, .36), (b.shoulder - .4, .20)], neck=.12, folds=.05, slouch=.08, loose=.9)
    trousers(b, [.16, .165, .18], SLACKS, .30, b.waist - .3, folds=.03, under=(r, J, hem + .05))
    top = lambda p: b.neck + .58 - .50 * ease(p[..., 2], -.4, 1.0) - p[..., 1]
    low = lambda p: p[..., 1] - hem
    neck_open = lambda p: np.maximum(np.abs(p[..., 0]) - .20 * ease(p[..., 1], b.neck - .25, b.neck + .1), np.where(p[..., 2] > .2, b.neck - .25 - p[..., 1], 9))
    chest, back = stamp("OJOL", (.88, b.shoulder - .62), .22), stamp("OJOL", (0, b.shoulder - .72), .40)

    def nylon(P, N):
        x, y = P[..., 0], P[..., 1]
        front = P[..., 2] > b.at["Spine2"][2]
        h = 1.2 * cloth_height(P, N, b, 81)
        a = green * np.ones(P.shape)
        t = {s: b.arm(P, s) for s in ("Left", "Right")}
        on = np.maximum(*[(t[s][1] < 1.35) * ease(t[s][0], .12, .2) * (np.sign(x) == (1 if s == "Left" else -1)) for s in t]) > .5
        along = np.where(x > 0, t["Left"][0], t["Right"][0])
        trunk = ~on
        v = y - (b.shoulder - 1.35 + .34 * np.minimum(np.abs(x), 2.0))        # chevron
        a = np.where((trunk & front & (v < .30) & (v > -.10))[..., None], dark, a)
        line = trunk & (np.where(front, np.abs(v - .36), np.abs(v + .05)) < .055)
        arms = on & (np.abs(along - .62) < .035)
        a = np.where((on & (along > .40) & (along < .585))[..., None], dark, a)
        a = np.where((line | arms)[..., None], grey, a); h += .008 * (line | arms)
        ink = np.where(front, chest(x, y), back(-x, y)) * trunk
        for s, sg in (("Left", 1), ("Right", -1)):          # down the outside of the forearm
            A, B = b.at[s + "ForeArm"], b.at[s + "Hand"]
            ax = unit(B - A); q = P - (A + (B - A) * .36)
            word = stamp("OJOL", (0, 0), .24)
            face_ = N @ unit(np.cross(ax, Z) * -sg)
            ink = np.maximum(ink, word(q @ ax, -(q @ Z) * sg) * (face_ > .25) * on * (np.sign(x) == sg))
        a = a * (1 - ink[..., None]) + .95 * ink[..., None]
        zipper = front & (np.abs(x) < .045) & (N[..., 2] > 0)
        a = np.where(zipper[..., None], np.array([.10, .12, .11]) + .25 * (np.sin(y * 90) > 0)[..., None], a)
        h -= .012 * bump(np.abs(x) - .12, .012) * front
        rib = (low(P) < .42) | (on & (along > 1.84))
        h += rib * .010 * np.sin((np.arctan2(x, P[..., 2]) * 60) * trunk + on * (N @ Y * 26)) - .016 * bump(low(P) - .42, .016) * trunk - .016 * arm_line(b, P, 1.84, .03)
        h -= .010 * armhole(b, P, 1.74) + .010 * bump(y - (b.neck + .10 - .32 * ease(P[..., 2], -.3, .9)), .016) * (np.abs(x) < 1.1)
        pk = np.abs((np.abs(x) - 1.12) * .94 + (y - hem - .95) * .34); al = np.abs((y - hem - .95) * .94 - (np.abs(x) - 1.12) * .34)
        h -= .020 * bump(pk, .014) * (al < .45) * front; h += .010 * bump(pk - .05, .02) * (al < .47) * front
        return a, h
    b.add("Jacket", r, J, 14000, nylon, [top, low, neck_open, sleeve_end(b, 2.02)], weigh=skirted(b, .3), size=2048, calm=8, rough=.62)
    helmet(b, green, stamp)
    mask(b, (.055, .055, .06))
    shoes(b, (.22, .23, .25), (.42, .42, .42), top=.95, low=.50, mouth=.45)


def helmet(b, colour, stamp=stamp, word="OJOL", visor=True, chin=None):
    """An open-face helmet: painted shell, black lining, clear visor."""
    r = head_room(b, .07, .30, low=.5, wide=1.0)
    x, y, z = np.moveaxis(r.x, -1, 0)
    cz, cy = b.at["Head"][2] + .42, b.chin[1] + 1.45
    H = b.base[b.used]; H = H[H[:, 1] > b.chin[1] + .5]
    top = H[:, 1].max()
    a, c = np.abs(H[:, 0]).max() + .29, (H[:, 2].max() - H[:, 2].min()) / 2 + .16
    up = np.where(y > cy, top + .31 - cy, 2.2)
    q = np.sqrt((x / a) ** 2 + ((z - cz + .10) / c) ** 2 + ((y - cy) / up) ** 2)
    E_ = (q - 1) * min(a, c)
    F = smax(E_, -(y - b.chin[1] + .05), .2)
    ang = lambda p: np.abs(np.arctan2(p[..., 0], p[..., 2] - cz + .35))
    brow = b.chin[1] + 2.02
    rim = lambda p: np.where(p[..., 1] < brow + .3, np.minimum(1.6, smax(ang(p) - 1.02, (p[..., 1] - brow) * .9, .25)), 1.6)
    low = lambda p: p[..., 1] - (b.chin[1] + .30 - .30 * ease(-p[..., 2], -.6, 1.0))
    mark = stamp(word, (0, brow + .58), .30) if word else None

    def shell(P, N):
        a_ = np.array(colour) * np.ones(P.shape)
        h = -.012 * bump(np.minimum(rim(P), low(P)) - .10, .02)
        edge = np.minimum(rim(P), low(P)) < .085
        a_ = np.where(edge[..., None], .04, a_)
        if mark:
            ink = np.where(P[..., 2] > cz, mark(P[..., 0], P[..., 1]), 0) + np.where(P[..., 2] < cz - .4, stamp(word, (0, brow + .30), .34)(-P[..., 0], P[..., 1]), 0)
            a_ = a_ * (1 - ink[..., None]) + .96 * ink[..., None]
        return a_, h
    b.covered = lambda p: np.minimum(rim(p), low(p)) > .05
    b.add("Helmet", r, F, 3200, shell, [rim, low], weigh=on_head(b), size=1024, hide=.12, smooth=1, thick=.10, turn=.10, rough=.22, fine=0)
    b.add("Lining", r, F + .16, 1800, lambda P, N: (np.full(P.shape, .05), .01 * waves(P, (2, 2, 2), 91)), [lambda p: rim(p) + .11, lambda p: low(p) + .06], weigh=on_head(b), size=256, hide=None, thick=.05, turn=.22)
    if visor:
        glass = lambda p: np.minimum(np.minimum(1.32 - ang(p), p[..., 1] - brow + .62), brow + .92 - p[..., 1])
        p = b.add("Visor", r, F - .10 - .10 * ease(brow - y, -.6, .6), 700, None, [glass], weigh=on_head(b), hide=None, thick=0, colour=(.75, .85, .88), alpha=.28, rough=.08)
        for s in (1, -1):                                   # hinges
            n = 14; q = np.linspace(0, 2 * np.pi, n, endpoint=False)
            o = np.array([s * np.sin(1.42), 0, np.cos(1.42)])
            t = np.linspace(.4, 2.4, 100); y0 = brow + .12
            line = np.array([0, y0, cz - .35]) + o * t[:, None]
            at = line[np.argmax(r.at(F, line) > .02)]
            e = unit(np.cross(o, Y))
            disk = [at + (e * np.cos(k) + Y * np.sin(k)) * .12 for k in q]
            v = np.vstack([disk - o * .05, disk + o * .05, [at + o * .07]])
            f = [(i, (i + 1) % n, n + (i + 1) % n) for i in range(n)] + [(i, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]
            f = np.array(f); f = f if ((v[f[-1]].mean(0) - at) @ o) * (np.cross(v[f[-1][1]] - v[f[-1][0]], v[f[-1][2]] - v[f[-1][0]]) @ o) > 0 else f[:, ::-1]
            b.solid("Hinge" + "LR"[s < 0], v, f, b.bone(Head=1), (.10, .11, .11), .4)


def mask(b, colour):
    """A cloth face mask from the nose to under the chin."""
    r = head_room(b, .045, .12, low=.4)
    nose = b.chin[1] + 1.12
    cz = b.at["Head"][2] + .4
    ang = lambda p: np.abs(np.arctan2(p[..., 0], p[..., 2] - cz + .1))
    up = lambda p: nose + .10 - .22 * ease(np.abs(p[..., 0]), .25, .9) - p[..., 1]
    side = lambda p: (1.30 - ang(p)) * .8
    low = lambda p: p[..., 1] - b.chin[1] + .12 + .0 * p[..., 0]

    def cloth(P, N):
        y = P[..., 1]
        h = .010 * waves(P, (.6, 2.5, .6), 95) - .012 * bump(up(P) - .10, .014) - .010 * bump(low(P) - .10, .014) - .012 * bump(P[..., 0], .014)
        return np.array(colour) * np.ones(P.shape), h
    x, y, z = np.moveaxis(r.x, -1, 0)
    m = b.base[b.used]; m = m[(m[:, 1] > b.chin[1]) & (np.abs(m[:, 0]) < .3)]
    tent = (np.sqrt((x / .82) ** 2 + ((y - b.chin[1] - .72) / .95) ** 2 + ((z - m[:, 2].max() + 1.0) / 1.09) ** 2) - 1) * .9      # pulled taut from the nose to the chin
    F = smin(np.minimum(r.d - .075, r.skin - .05), tent, .12)
    b.add("Mask", r, F, 1600, cloth, [up, side, low], weigh=None, size=512, hide=.12, smooth=2, calm=2, thick=.03, turn=.05)
