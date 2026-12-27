"""Outfits of the working men of the story: the lender's heavy, the motorbike taxi driver, the junk dealer, the market foreman, the neighbourhood guard."""
import numpy as np
from scipy.ndimage import gaussian_filter
from tailor import ease, join, tube, unit, waves
from wear import (X, Y, Z, arm_line, ball_cap, belt, block, box, bump, clear, curve, flap_pocket, helmet, kemeja, lanyard, locks, neck_chain, outfit, rider_jacket, sash, shield,
                  shirt_field, shoes, stamp, trousers, undershirt, wristwatch, canvas_shoes, cloth_height)
from wear_more import bands, cargo_paint, held, tall_room
from wear_tokoh import along, apron, checks, flower_cloth, notes, phone, plain_tee

GOLD = np.array([.83, .62, .20])


# --- things they carry ------------------------------------------------------------------
def edge_of_belt(b, side, z):
    """How far out the belt lies at depth z."""
    v = [p for p in b.pieces if p.name == "Belt"][0].outer[0]; v = v[(np.sign(v[:, 0]) == side) & (np.abs(v[:, 2] - z) < .25)]
    return np.abs(v[:, 0]).max()


def on_belt(b, name, side, z, half, y, colour, low=.55, flap=None, rough=.55):
    """A pouch at the hip. low: which part of it hangs below the belt's middle."""
    w = b.bone(Hips=1); x = side * (edge_of_belt(b, side, z) + half[0] * .85); c = np.array([x, y - half[1] * low, z])
    v, f = block(c, half, 5, taper=.10); b.solid(name, v, f, w, colour, rough)
    if flap is not None:
        v, f = block(c + [0, half[1] * .55, 0], (half[0] * 1.08, half[1] * .48, half[2] * 1.06), 5); b.solid(name + "Flap", v, f, w, flap, rough)
        v, f = block(c + [side * half[0] * 1.08, half[1] * .25, 0], (.02, .035, .035), 2, 10, 6); b.solid(name + "Stud", v, f, w, GOLD * .9, .35)
    return c


def radio(b, side, z, y, holster=None):
    """A walkie-talkie on the belt."""
    w = b.bone(Hips=1); c = on_belt(b, "Radio", side, z, (.13, .40, .20), y, (.075, .08, .085), low=-.10)
    if holster is not None:
        v, f = block(c - [0, .22, 0], (.155, .26, .225), 5); b.solid("Holster", v, f, w, holster, .6)
    v, f = join(tube(np.array([c + [0, .38, -.10], c + [0, .95, -.10]]), .035, 8), tube(np.array([c + [0, .38, .08], c + [0, .47, .08]]), .05, 10)); b.solid("Antenna", v, f, w, (.05, .05, .055), .5)
    g = [block(c + [side * .13, .20, 0], (.012, .09, .12), 6, 12, 6)] + [block(c + [side * .13, .02 - .06 * i, 0], (.012, .012, .12), 6, 10, 4) for i in range(4)]; b.solid("RadioFace", *join(*g), w, (.20, .22, .22), .4)


def keys(b, x, y, lock=False):
    """A ring with keys at the front of the belt."""
    pos, _, _ = b.drop(np.array([[x, y - .42, 4.0]]), Z[None], [p for p in b.pieces if p.name == "Trousers"], 4); o = pos[0] + [0, 0, .06]; w = b.bone(Hips=.7, **{("Left" if x > 0 else "Right") + "UpLeg": .3}); q = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    b.solid("KeyRing", *tube(o + [0, .12, .02] + np.stack([.11 * np.cos(q), .11 * np.sin(q), 0 * q], 1), .013, 5, closed=True), w, (.62, .62, .64), .3); parts = []
    b.solid("KeyLoop", *block(o + [0, .32, .02], (.045, .13, .02), 4, 10, 6), w, (.10, .09, .08), .7)
    for i, a in enumerate((-.35, .05, .40) if not lock else (0,)):
        d = np.array([np.sin(a), -np.cos(a), 0]); p = o + d * .10 + [0, 0, .03 + .02 * i]; parts += [block(p + d * .07, (.055, .055, .010), 2, 14, 6), tube(np.array([p + d * .10, p + d * .30]), .017, 5, .5)]
    if lock:
        parts = [block(o - [0, .12, -.04], (.075, .085, .035), 4, 14, 8)]
    b.solid("Keys", *join(*parts), w, GOLD if not lock else (.55, .56, .58), .35)


def cloth_round_neck(b, over, r, F, name, colour, width, half, ends, back, thick=.35, paint=None):
    """A towel or cord lying round the neck with both ends down the chest. half: (x at the neck, x at the ends); ends: heights of the left and right end."""
    parts = []
    for s, low in ((1, ends[0]), (-1, ends[1])):
        k = np.linspace(0, 1, 26); parts.append(np.stack([s * (half[0] + (half[1] - half[0]) * k ** .7), back - .10 + (low - back + .10) * k, 0 * k + 3], 1))
    pos, nn, _ = [], [], 0
    for g in parts:
        p, n, _ = b.drop(g, np.tile(Z, (26, 1)), over, reach=3); ok = ~np.isnan(p[:, 0]); pos.append(p[ok]); nn.append(n[ok])
    ax = np.array([0, 0, b.at["Neck"][2] + .1]); a0, a1 = (np.arctan2(p[0][0], p[0][2] - ax[2]) for p in pos); q = np.linspace(a0, a1 + 2 * np.pi, 20)[1:-1]; d = np.stack([np.sin(q), 0 * q, np.cos(q)], 1)
    y = pos[0][0][1] + (back - pos[0][0][1]) * np.sin(np.linspace(0, np.pi, 20)[1:-1]) ** .6; t = np.linspace(.2, 2.8, 130); line = ax + d[:, None] * t[None, :, None]; line[..., 1] = y[:, None]
    far = t[(r.at(F, line.reshape(-1, 3)).reshape(len(q), -1) > .05).argmax(1)]; e = [np.hypot(p[0][0], p[0][2] - ax[2]) for p in pos]; far = gaussian_filter(np.r_[[e[0]] * 3, far, [e[1]] * 3], 1.2)[3:-3]
    loop = ax + d * far[:, None]; loop[:, 1] = y; path = np.vstack([pos[0][::-1], loop, pos[1]]); n = np.vstack([nn[0][::-1], unit(d + [0, .6, 0]), nn[1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; u = np.linspace(0, s[-1], 80); path = np.stack([np.interp(u, s, path[:, i]) for i in range(3)], 1); n = unit(np.stack([np.interp(u, s, n[:, i]) for i in range(3)], 1))
    path = clear(r, F, gaussian_filter(path, (1.2, 0)), .04 + width * thick * .5); w = b.body.weights(path, lambda p, w: w[:, b.J["Head"]] + sum(w[:, b.J[i + j]] for i in ("Left", "Right") for j in ("ForeArm", "Hand")) < .3)
    seg = 12; v, f = tube(path + n * width * thick * .3, width * (1 + .07 * np.sin(u * 3)), seg, thick, n); p = b.solid(name, v, f, gaussian_filter(np.repeat(w, seg, 0), (seg * 2.0, 0)), colour, .95)
    return path, n


def badge(P, N, a, h, at, half, fill, rim=GOLD, axis=0, on=True):
    """Our own shield with a star."""
    q = shield(P, at, half, axis); m = (q < 0) & on; a = np.where(m[..., None], np.where((q > -half * .18)[..., None], rim, fill), a)
    d = np.hypot(P[..., axis] - at[0], P[..., 1] - at[1] - .02); an = np.arctan2(P[..., axis] - at[0], P[..., 1] - at[1] - .02); star = d < half * (.42 + .16 * np.cos(5 * an))
    return np.where((star & m)[..., None], rim, a), h + .013 * m


def sleeve_mark(b, s, k=.55):
    """Middle of the upper sleeve as (z, y)."""
    c = b.at[s + "Arm"] * k + b.at[s + "ForeArm"] * (1 - k); return c[2] + .02, c[1]


# --- the people ----------------------------------------------------------------------------
@outfit
def bang_rompal(b):
    """The lender's heavy: hibiscus shirt over a white vest, gold chain, dark cargo shorts, brown sandals, a wristband, hair combed back."""
    bottom = b.crotch + .02; r = tall_room(b, bottom - .5, 6.2, .09)
    print_ = flower_cloth((.86, .80, .66), [(.76, .27, .24), (.86, .56, .26), (.78, .32, .27)], [(.30, .42, .33), (.40, .50, .38)], 2.6, count=11, reach=.098, seed=9, fern=True)

    def dye(P, N, a, h):
        bone = np.abs(a - np.array([.62, .50, .34])).sum(-1) < 1e-6
        u, v = along(b, P); return np.where(bone[..., None], a, print_(u, v)), h
    v_ = 1.25
    shirt, S = kemeja(b, r, [.8, .7, .55], bottom, sleeve=.86, extra=dye, buttons=(.62, .50, .34), pockets=((.90, -1.12),), pocket=lambda P, N, h, at: flap_pocket(P, N, h, at, (.42, .46), flap=False), neck_v=v_, collar_=False, loose=.75, folds=.06)
    from wear import shirt_collar
    shirt_collar(b, r, S, [.8, .7, .55], .34, tip=.34, paint=lambda P, N: print_(P[..., 0] + .3, P[..., 1] - P[..., 2] * .5))
    undershirt(b, r, [.90, .89, .86], low=1.6, over=S)
    trousers(b, [.165, .18, .165], [(0, .10), (.4, .16), (.8, .20), (1, .20)], b.knee - b.ground - .25, b.waist - .25, folds=.05, paint=cargo_paint(b, .15), under=(r, S, bottom + .05))
    neck_chain(b, r, r.d - .07, GOLD, back=.50, front=.02, thick=.04, drop=.95); path = b.pieces[-1].outer[0]; o = path[np.argmin(path[:, 1])]
    q = np.linspace(0, 2 * np.pi, 18, endpoint=False); w = b.pieces[-1].outer[3][np.argmin(path[:, 1])]; b.solid("Pendant", *join(tube(o + [0, -.12, .03] + np.stack([.085 * np.cos(q), .085 * np.sin(q), 0 * q], 1), .028, 6, closed=True)), w, GOLD, .25)
    wristwatch(b, "Left", (.05, .05, .055)); wristwatch(b, "Right", (.27, .15, .09))
    b.pieces[:] = [p for i, p in enumerate(b.pieces) if not (p.name in ("WatchCase", "WatchFace") and i > len(b.pieces) - 3)]                   # the right one is only a leather band
    bands(b, (.27, .185, .13), [lambda u, x, y: .13 - np.abs(u - .72 + .05 * x), lambda u, x, y: .10 - np.abs(u - .47), lambda u, x, y: np.minimum(.10 - np.abs(y - .55), .42 - u)], (.14, .10, .08), .10, .10)
    locks(b, r, np.minimum(S, r.d - .02), (.085, .075, .07), back=True, end=b.shoulder + .35, face_=(.80, 1.30)); notes(b)


@outfit
def bang_jek(b):
    """The taxi rider of the terminal: red and black open helmet, black and red jacket worn open, bag across the chest, pass on a cord, jeans, sneakers."""
    black, red, grey, tan = np.array([.125, .125, .13]), np.array([.70, .16, .14]), np.array([.66, .68, .68]), np.array([.68, .60, .50]); sh = b.shoulder

    def jeans(r, J, hem):
        def denim(P, N, c, h):
            fade = bump(P[..., 1] - (b.hip + b.knee) / 2 - .3, 1.0) * (N[..., 2] > .2) * ease(N[..., 2], .2, .8)
            return c * (1 + .28 * fade + .06 * waves(P, (3, 1.2, 3), 501))[..., None], h
        S = shirt_field(b, r, .07, [(0, .05), (.5, .05), (1, .05)], [(hem - 1, .10), (b.hip, .10), (b.waist, .10), (sh - .5, .07)], folds=.03, loose=.5); S = np.maximum(S, J + .13); inner.append((r, S))
        trousers(b, [.23, .32, .42], [(0, .05), (.5, .08), (1, .12), (1.4, .13), (1.8, .16), (2, .16)], .28, b.waist - .25, paint=denim, under=(r, S, hem + .05), break_=.035)
        plain_tee(b, r, S, tan, hem - .10, tris=6000, size=1024, cut=.5)
    inner = []

    def marks(P, N, a, h, on, along_, trunk, front):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; ax_ = np.abs(x); out = (np.abs(N[..., 0]) > .4) & on
        side = trunk & (ax_ > 1.30 + .55 * ease(sh - 1.1 - y, 0, 1.6) * 0 + .10 * np.sin(y)) & (y < sh - .85 - .25 * (ax_ - 1.3)) & (np.abs(z - .15) < .95)
        under = on & (N[..., 1] < -.15) & (along_ > .22)                    # red under the arm
        a = np.where((side | under)[..., None], red, a); a = np.where((trunk & (y < b.hip + .28))[..., None], black * .85, a)
        band = (trunk & ~front & (np.abs(y - sh + .42) < .065)) | (trunk & front & (np.abs(y - sh - .05 + .30 * (ax_ - .8)) < .045) & (ax_ > .75)) | (on & (np.abs(along_ - .10) < .035))
        a = np.where((band & ~under)[..., None], grey, a); h = h + .008 * band
        for sx, kind in ((-.98, 0), (1.0, 1)):
            if kind:
                a, h = badge(P, N, a, h, (sx, sh - .72), .17, np.array([.45, .30, .12]), on=front & trunk)
            else:
                e = box(P, (sx, sh - .66), (.20, .12)); m = (e < 0) & front & trunk; a = np.where(m[..., None], np.where((y > sh - .66)[..., None], [.78, .10, .12], [.93, .93, .92]), a); h = h + .01 * m
                word = stamp("OJEK", (sx, sh - .95), .10)(x, y) * front * trunk; a = a * (1 - word[..., None]) + GOLD * word[..., None]
        for s, sg in (("Left", 1), ("Right", -1)):
            c = sleeve_mark(b, s, .62); m_ = out & (np.sign(x) == sg)
            if sg > 0:
                a, h = badge(P, N, a, h, c, .19, np.array([.45, .30, .12]), axis=2, on=m_)
            else:
                q = np.maximum(np.abs(z - c[0]) - .20, np.abs(y - c[1]) - .13); m = (q < 0) & m_; a = np.where(m[..., None], np.where((y > c[1])[..., None], [.78, .10, .12], [.93, .93, .92]), a); h = h + .01 * m
        return a, h
    split = lambda p: np.maximum(np.abs(p[..., 0] - .0) - np.interp(p[..., 1], [b.hip - .3, b.waist, sh - .8, b.neck + .2], [.30, .36, .44, .58]), np.where(p[..., 2] > .2, -9, 9))
    J, r, F = rider_jacket(b, black, marks, lambda p: b.neck + .30 - .52 * ease(p[..., 2], -.4, .9) - p[..., 1], split, jeans)
    from wear import shirt_collar
    shirt_collar(b, r, F, red * .95, .10, stand=.36, fall=.46, tip=.22)
    tee = [p for p in b.pieces if p.name == "Tee"]; over = [J, *tee]
    G = np.minimum(F, r.d - .06); lanyard(b, tee, r, inner[0][1], (.15, .22, .42), sh - 1.55, (.20, .34, .60), width=.05, half=.42)
    sash(b, r, F, (.24, .20, .165), (-1.05, sh + .55), (1.55, b.waist + .15), width=.10)
    pos, nn, w = b.drop(np.array([[.98, b.waist + .95, 4.0]]), Z[None], [J], 4); o = pos[0] + [0, 0, .17]; c, s = np.cos(-.30), np.sin(-.30); M = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    for nm, at, half, col in (("Bag", (0, 0, 0), (.66, .32, .20), (.265, .22, .18)), ("BagFront", (0, -.07, .16), (.50, .21, .12), (.29, .24, .20)), ("BagZip", (0, .17, .175), (.52, .014, .035), (.10, .09, .08)), ("BagPull", (.40, .13, .22), (.02, .06, .015), (.6, .6, .6))):
        v, f = block(at, half, 3.2, 28, 14); b.solid(nm, v @ M + o, f, w[0], col, .7)

    def shell(P, a, h):
        x = P[..., 0]; back = P[..., 2] < b.at["Head"][2]; m = np.abs(x) < .30; return np.where(m[..., None], .075, a), h - .010 * bump(np.abs(x) - .30, .014)
    helmet(b, red * 1.05, stamp, None, visor=False, paint=shell); H = [p for p in b.pieces if p.name == "Helmet"]; head = b.bone(Head=1); brow = b.chin[1] + 2.02; cz = b.at["Head"][2] + .42
    cover = b.covered; b.covered = lambda p: cover(p) | (p[..., 1] < b.chin[1] + .75)
    q = np.linspace(-1.12, 1.12, 33); d = np.stack([np.sin(q), 0 * q, np.cos(q)], 1); e = np.cos(q / 1.12 * np.pi / 2) ** .5; p, _, _ = b.drop(np.array([0, brow + .42, cz - .3]) + d * 3, d, H, 3); ok = ~np.isnan(p[:, 0]); p, d, e = p[ok], d[ok], e[ok]; n = len(p)
    rows = [p - d * .04 + [0, .12, 0], p + d * .05 + [0, .13, 0], p + d * (.62 * e)[:, None] - [0, .10, 0], p + d * (.66 * e)[:, None] - [0, .14, 0], p + d * (.60 * e)[:, None] - [0, .17, 0], p - d * .03 - [0, .06, 0]]; v = np.vstack(rows)
    f = np.array([k for i in range(5) for j in range(n - 1) for k in ((i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1), (i * n + j, (i + 1) * n + j + 1, i * n + j + 1))]); f = f if (np.cross(v[f[:n, 1]] - v[f[:n, 0]], v[f[:n, 2]] - v[f[:n, 0]])[:, 1]).sum() > 0 else f[:, ::-1]
    b.solid("Peak", v, f, head, (.07, .07, .075), .35); studs = [block(p[int(k * (n - 1))] + d[int(k * (n - 1))] * .06 + [0, .10, 0], (.045, .045, .045), 2, 10, 6) for k in (.08, .5, .92)]; b.solid("Rivets", *join(*studs), head, (.55, .55, .56), .3)
    wristwatch(b, "Left", (.05, .05, .055)); canvas_shoes(b, (.24, .21, .185)); notes(b)


@outfit
def bang_udin(b):
    """The junk dealer: checked shirt over a grey tee, a stained apron full of tools, a red towel round the neck, rolled-up cargo trousers, slippers."""
    bottom = b.crotch + .10; r = tall_room(b, b.ground + 4, 6.2, .085); tan = np.array([.62, .53, .40])

    def woven(P, N, a, h):
        bone = np.abs(a - np.array([.40, .36, .32])).sum(-1) < 1e-6; u, v = along(b, P)
        return np.where(bone[..., None], a, checks(u, v, (.60, .55, .50), [(.25, .20, (.36, .335, .32), .55), (.72, .05, (.74, .69, .62), .55), (.88, .015, (.30, .27, .26), .4)], .62)), h
    shirt, S = kemeja(b, r, [.55, .5, .46], bottom, sleeve=.86, extra=woven, buttons=(.40, .36, .32), pockets=(), neck_v=.62, collar_=False)
    from wear import shirt_collar
    shirt_collar(b, r, S, [.55, .5, .46], .30, paint=lambda P, N: checks(P[..., 0] + .2, P[..., 1] - P[..., 2] * .5, (.60, .55, .50), [(.25, .20, (.36, .335, .32), .55), (.72, .05, (.74, .69, .62), .55)], .62))
    undershirt(b, r, [.52, .52, .53], low=1.6, over=S)
    trousers(b, [.255, .235, .215], [(0, .07), (.5, .11), (1, .17), (1.4, .18), (1.8, .22), (2, .2)], .95, b.waist - .25, folds=.05, paint=cargo_paint(b, .45), under=(r, S, bottom + .05), break_=.05)
    for s in ("Left", "Right"):                              # turned-up hems
        a = np.linspace(0, 2 * np.pi, 36, endpoint=False); T = [p for p in b.pieces if p.name == "Trousers"][0].outer[0]; sg = 1 if s == "Left" else -1; y0 = b.ground + .98; q = T[(np.sign(T[:, 0]) == sg) & (np.abs(T[:, 1] - y0) < .16)]; c = (q.min(0) + q.max(0)) / 2; d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
        an = np.arctan2(q[:, 0] - c[0], q[:, 2] - c[2]); far = np.array([np.max(np.hypot(q[:, 0] - c[0], q[:, 2] - c[2]) * (np.cos(an - k) > .93)) for k in a]); far = gaussian_filter(np.maximum(far, np.median(far) * .8), 1.2, mode="wrap") + .035
        ring = np.array([c[0], y0 + .10, c[2]]) + d * far[:, None]; b.solid("Cuff" + s, *tube(ring, .20, 8, .22, d, closed=True), b.bone(**{s + "Leg": 1}), (.34, .32, .295), .9)
    waist = b.waist + .20; pk = b.crotch - .38

    def pocket(P, N, a, h):
        x, y = P[..., 0], P[..., 1]; front = P[..., 2] > .2
        dirt = np.clip(waves(P, (.45, .45, .45), 511) + .4 * waves(P, (1.6, 1.6, 1.6), 512) - .55, 0, 1)[..., None] * .45; a = a * (1 - dirt) + np.array([.33, .25, .17]) * dirt
        for (cx, cy), (hw, hh), n in (((0, pk), (1.40, .52), 3), ((.02, b.shoulder - 1.50), (.52, .36), 1)):
            e = np.maximum(np.abs(x - cx) - hw, np.abs(y - cy) - hh); inn = (e < 0) & front; h = h + .018 * inn - .014 * bump(e, .014) * front - .009 * bump(e + .07, .010) * inn
            for k in range(1, n):
                h = h - .014 * bump(x - cx + hw - 2 * hw * k / n, .013) * inn
        return a, h
    ap, F, _ = apron(b, r, S, tan, b.shoulder - .78, b.crotch - 1.15, waist, bib=.95, wide=.22, paint=pocket)
    steel, w_ = (.55, .56, .58), None

    def stand(name, x, up, parts, tilt=0.):
        pos, _, w = b.drop(np.array([[x, pk + .50, 4.0]]), Z[None], [ap], 4); c, s = np.cos(tilt), np.sin(tilt); M = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
        for i, (v, f, col, rough) in enumerate(parts):
            b.solid(f"{name}{i}", v @ M + pos[0] + [0, up, .06], f, w[0], col, rough)
    jaw = np.linspace(.6, 2 * np.pi - .6, 16); grip_ = lambda col: (*tube(np.array([[0, -.25, 0], [0, .02, 0], [0, .20, 0]]), .045, 8), col, .5)
    stand("Wrench", -1.12, .10, [(*join(block([0, -.10, 0], (.045, .26, .025), 5), tube(np.stack([.095 * np.sin(jaw), .24 + .095 * -np.cos(jaw) * -1, 0 * jaw], 1), .035, 6, .6)), steel, .3)], -.12); stand("Driver", -.72, .06, [grip_((.72, .14, .12))], .08)
    stand("Tape", .02, .02, [(*block([0, 0, 0], (.19, .17, .07), 3, 20, 10), (.90, .72, .10), .4), (*block([0, .0, .068], (.10, .09, .012), 2, 14, 6), (.12, .12, .12), .4)]); stand("Pliers", .72, .08, [(*join(tube(np.array([[-.05, -.2, 0], [-.03, .05, 0], [.03, .20, 0]]), .03, 6), tube(np.array([[.05, -.2, 0], [.03, .05, 0], [-.03, .20, 0]]), .03, 6)), (.22, .22, .23), .4)], .15); stand("Chisel", 1.10, .08, [grip_((.72, .48, .20))], -.05)
    red = np.array([.62, .22, .21]); cloth_round_neck(b, [shirt, ap, *[p for p in b.pieces if p.name in ("Collar", "Under", "ApronStraps")]], r, np.minimum(S, r.d - .05) - .10, "Towel", red, .30, (.62, .98), (b.shoulder - 1.22, b.shoulder - 1.30), b.neck + .30, .34)
    wristwatch(b, "Left", (.13, .10, .08)); bands(b, (.10, .085, .08), [lambda u, x, y: .17 - np.abs(u - .68 + .06 * x), lambda u, x, y: .09 - np.abs(u - .45)], (.08, .07, .065), .10, .10); notes(b)


@outfit
def mandor_gino(b):
    """The market foreman: brown cap, tan shirt with rolled sleeves and a pass, gold chain, belt with radio, keys and pouch, navy work trousers with knee patches, boots."""
    tan, navy, hide = np.array([.63, .55, .41]), np.array([.17, .205, .29]), np.array([.27, .165, .105]); y = b.waist + .02; r = tall_room(b, y - .9, 5.4, .085)

    def work(P, N, c, h):
        c, h = cargo_paint(b, .12)(P, N, c, h)
        for s in ("Left", "Right"):
            k = b.at[s + "Leg"]; e = np.maximum(np.abs(P[..., 0] - k[0]) - .50, np.abs(P[..., 1] - k[1] - .10) - .62); m = (e < 0) & (N[..., 2] > .1); c = np.where(m[..., None], np.array([.15, .16, .175]) * (1 + .12 * waves(P, (.8, .8, .8), 521))[..., None], c); h = h + .010 * m - .012 * bump(e, .014) * (N[..., 2] > .1)
        return c, h
    trousers(b, navy, [(0, .08), (.5, .12), (1, .17), (1.4, .17), (1.8, .22), (2, .22)], .34, y + .16, rise=.09, folds=.045, paint=work, break_=.05)

    def worn(P, N, a, h):
        k = np.clip(waves(P, (.45, .45, .45), 522) - .4, 0, 1)[..., None] * .20; a = a * (1 - k) + np.array([.42, .34, .24]) * k
        for t in (.70, .80):
            h = h - .022 * arm_line(b, P, t, .028)
        return a, h
    shirt, S = kemeja(b, r, tan, y - .1, tuck=y, sleeve=.94, extra=worn, buttons=(.36, .28, .19), epaulettes=tan * .96, neck_v=.42, arms=[(0, .08), (.4, .12), (.7, .20), (.8, .26), (1.2, .28)])
    belt(b, y, hide, GOLD * .85, half=.21, out=.28, plate=(.27, .20)); neck_chain(b, r, np.minimum(S, r.d - .02), GOLD, back=.55, front=.05, thick=.024, drop=.55)
    pos, _, w = b.drop(np.array([[.88, b.shoulder - 1.12, 4.0]]), Z[None], [shirt], 4); o = pos[0] + [0, 0, .05]
    b.solid("Pass", *block(o, (.19, .27, .015), 8, 16, 8), w[0], (.90, .91, .90), .35); b.solid("PassPrint", *join(block(o + [-.05, .03, .012], (.075, .09, .008), 6, 10, 4), *[block(o + [0, -.12 - .05 * i, .012], (.13 - .03 * i, .012, .008), 6, 10, 4) for i in range(2)]), w[0], (.30, .38, .48), .5); b.solid("PassClip", *block(o + [0, .33, .01], (.035, .07, .02), 5, 10, 6), w[0], (.35, .36, .38), .4)
    radio(b, -1, .22, y, holster=hide * 1.1); on_belt(b, "Pouch", 1, .12, (.15, .30, .27), y, hide * 1.12, low=.35, flap=hide * 1.25); on_belt(b, "PouchBack", 1, -.62, (.14, .27, .22), y, hide * 1.05, low=.35, flap=hide * 1.18); keys(b, -.88, y); keys(b, .92, y, lock=True)
    wristwatch(b, "Left", (.06, .06, .065)); ball_cap(b, (.29, .245, .19)); brown = np.array([.27, .185, .125])

    def boot(P, N, c, h, t):
        u, v = t.u(P), P[..., 1] - t.low; lace = (np.abs(((u - .36) / .06) % 1 - .5) < .22) & (u > .36) & (u < .62) & (N[..., 1] > .35); return np.where(lace[..., None], .10, c * (1 + .08 * waves(P, (1.5, 1.5, 1.5), 523))[..., None]), h + .02 * lace - .014 * bump(u - .72, .014)
    shoes(b, brown, (.10, .075, .06), top=1.25, low=.66, mouth=.42, thick=.18, round_=.14, paint=boot, rough=.6); phone(b)


@outfit
def pak_hansip(b):
    """The neighbourhood guard: green uniform and cap with our own shield, whistle on a cord, black belt with truncheon and radio, trousers tucked over laced boots."""
    green, dark = np.array([.265, .375, .225]), np.array([.05, .05, .053]); y = b.waist + .02; r = tall_room(b, y - .9, 5.4, .085); sh = b.shoulder; red = np.array([.62, .13, .10])
    trousers(b, green * .97, [(0, .07), (.5, .11), (1, .15), (1.4, .16), (1.62, .24), (1.8, .22), (2, .12)], 1.42, y + .16, rise=.09, folds=.04, paint=cargo_paint(b), break_=.05); name = stamp("HANSIP", (.86, sh - .52), .085); duty = stamp("KEAMANAN", (0, 0), .062)

    def marks(P, N, a, h):
        x, yy, z = P[..., 0], P[..., 1], P[..., 2]; front = N[..., 2] > .15
        for t in (.68, .78):
            h = h - .020 * arm_line(b, P, t, .028)
        e = box(P, (.86, sh - .52), (.33, .075)); m = (e < 0) & front; a = np.where(m[..., None], np.where((e > -.016)[..., None], GOLD, [.10, .10, .09]), a); k = (name(x, yy) * m)[..., None]; a = a * (1 - k) + GOLD * k; h = h + .012 * m
        a, h = badge(P, N, a, h, (.86, sh - .27), .10, GOLD * .75, on=front); out = (np.abs(N[..., 0]) > .45) & (np.abs(x) > 1.6)
        c = sleeve_mark(b, "Left", .52); a, h = badge(P, N, a, h, c, .22, red, axis=2, on=out & (x > 0)); q = np.maximum(np.abs(z - c[0]) - .25, np.abs(yy - c[1] - .38) - .055); m = (q < 0) & out & (x > 0); a = np.where(m[..., None], [.10, .10, .09], a); k = (duty(-(z - c[0]), yy - c[1] - .38) * m)[..., None]; a = a * (1 - k) + GOLD * k
        c = sleeve_mark(b, "Right", .55); q = np.maximum(np.abs(z - c[0]) - .24, np.abs(yy - c[1] - .10) - .16); m = (q < 0) & out & (x < 0); return np.where(m[..., None], np.where((yy > c[1] + .10)[..., None], [.78, .10, .12], [.93, .93, .92]), a), h + .01 * m
    shirt, S = kemeja(b, r, green, y - .1, tuck=y, sleeve=.92, extra=marks, buttons=green * .55, epaulettes=green * .95, neck_v=.34, arms=[(0, .08), (.4, .11), (.7, .17), (.8, .22), (1.2, .24)]); undershirt(b, r, [.90, .90, .88])
    belt(b, y, dark, GOLD * .95, half=.21, out=.28, plate=(.27, .20)); lanyard(b, [shirt], r, np.minimum(S, r.d - .02), (.05, .05, .05), sh - 1.30, width=.035, half=.40)
    pos, _, w = b.drop(np.array([[0, sh - 1.45, 4.0]]), Z[None], [shirt], 4); o = pos[0] + [0, 0, .11]; b.solid("Whistle", *join(block(o, (.11, .11, .07), 2.4, 16, 8), block(o + [.15, .075, 0], (.115, .04, .055), 5, 12, 6)), w[0], (.68, .69, .70), .25)
    x = -(edge_of_belt(b, -1, .15) + .10); hips = b.bone(Hips=1); b.solid("Truncheon", *join(tube(np.array([[x, y + .45, .16], [x, y + .30, .16], [x - .05, y - .5, .17], [x - .16, y - 1.95, .20]]), np.array([.085, .095, .085, .085]), 12), tube(np.array([[x - .01, y + .02, .16], [x - .02, y - .04, .16]]), .13, 14)), hips, dark * 1.3, .45)
    radio(b, 1, .0, y); on_belt(b, "Pouch", 1, .52, (.13, .24, .17), y, dark * 1.3, low=.35, flap=dark * 1.6); on_belt(b, "PouchBack", -1, -.60, (.13, .25, .20), y, dark * 1.3, low=.35, flap=dark * 1.6)
    ball_cap(b, green * .98); cap = [p for p in b.pieces if p.name == "Cap"]; pos, nn, _ = b.drop(np.array([[0, 7.85, 4.0]]), Z[None], cap, 4); e = X; g = np.cross(nn[0], e)
    q = np.linspace(-1, 1, 15); top = np.stack([.19 * q, .19 + .03 * np.cos(q * 1.5)], 1); sh_ = np.array([(p[0], p[1]) for p in top] + [(.19, .0), (.12, -.15), (0, -.24), (-.12, -.15), (-.19, .0)]); head = b.bone(Head=1)
    for nm, k, up, col in (("Emblem", 1., .015, GOLD), ("EmblemIn", .78, .028, red), ("EmblemStar", .36, .040, GOLD)):
        v = np.vstack([pos[0] + nn[0] * up + (k * sh_[:, :1]) * e + (k * sh_[:, 1:]) * g, [pos[0] + nn[0] * up]]); n = len(sh_); f = np.array([(n, (i + 1) % n, i) for i in range(n)]); f = f if np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]]) @ nn[0] > 0 else f[:, ::-1]; b.solid(nm, v, f, head, col, .5)

    def boot(P, N, c, h, t):
        u, v = t.u(P), P[..., 1] - t.low; f_ = N[..., 2] > .3; lace = (np.abs((v / .16) % 1 - .5) < .20) & (v > .55) & (u > .30) & f_ & (np.abs(P[..., 0] - t.shape.centroid.x) < .17); return c, h + .02 * lace - .014 * bump(u - .74, .014)
    shoes(b, dark, (.03, .03, .03), top=1.62, low=1.30, mouth=.36, thick=.16, round_=.13, paint=boot, rough=.42); wristwatch(b, "Left", (.05, .05, .055))
