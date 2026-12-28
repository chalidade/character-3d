"""Clothes for the horror cast: a masked killer, a demon nun, a nurse who drags herself along, a headless man."""
import numpy as np
from scipy.ndimage import gaussian_filter
from tailor import ease, join, smin, tube, unit, waves
from wear import (X, Y, Z, barefoot, belt, bump, cloth_height, head_room, locks, on_head, outfit, ragged, sash, shirt_field, shoes, skirted, smax, trousers)

mix = lambda a, b, k: a * (1 - np.asarray(k)[..., None]) + np.asarray(b) * np.asarray(k)[..., None]
round_ = lambda p: np.arctan2(p[..., 0], p[..., 2]) / (2 * np.pi)
BLOOD = np.array([.205, .022, .02])


def torn_sleeves(b, at, deep=.13, seed=3, turns=8):
    """A frayed edge at `at` along the arm (2 is the wrist)."""
    def cut(p):
        out = np.full(len(p), 9.)
        for s in ("Left", "Right"):
            t, q = b.arm(p, s); w, e = b.at[s + "Hand"], b.at[s + "ForeArm"]; ax = unit(w - e); L = np.linalg.norm(w - e); e1 = unit(np.cross(ax, Z)); d = p - w; u = np.arctan2(d @ np.cross(ax, e1), d @ e1) / (2 * np.pi)
            out = np.where((q < 1.9) & (t > 1.1), np.minimum(out, (at + deep * ragged(u, turns, seed + (s == "Left")) - t) * L), out)
        return out
    return cut


def head_size(b):
    v = b.base[b.used]; v = v[v[:, 1] > b.chin[1] + .1]; v = v[np.abs(v[:, 0]) < .95]
    return b.chin[1], v[:, 1].max(), (v[:, 2].min() + v[:, 2].max()) / 2 - .1, v[:, 2].max()


def gloves(b, colour, start=1.86, dark=None):
    """The hands painted as if gloved."""
    def ink(P, skin):
        for s in ("Left", "Right"):
            t, q = b.arm(P, s); k = ease(t, start, start + .03) * (q < 2.2) * (np.sign(P[..., 0]) == (1 if s == "Left" else -1)); skin = mix(skin, np.array(colour) * (1 + .12 * waves(P, (.25,) * 3, 5) - .25 * bump(t - start - .05, .012))[..., None], k)
        if dark is not None:                                     # nothing but the eyes shows in the holes of a mask
            ch, top, zc, _ = head_size(b); skin = mix(skin, np.array(colour) * 1.1, ease(ch - .12 - P[..., 1], 0, .06)); skin = mix(skin, (.015, .012, .012), (P[..., 2] > zc + .2) * (P[..., 1] > ch - .1) * (np.abs(P[..., 0]) < .9))
        return skin
    return ink


def hood(b, r, S, colour, paint, over=.10, peak=.35, forward=.42, cape=.55, tear=.18, face_=(.80, .06, .16), tris=9000):
    """A deep hood with a slight peak behind, on a short cape that lies over the shoulders."""
    ch, top, zc, front = head_size(b); x, y, z = np.moveaxis(r.x, -1, 0); H = top - ch; mid = ch + .52 * H
    d = gaussian_filter(r.skin, .22 / r.h); n = int(round(forward / r.h)); ahead = np.concatenate([np.repeat(d[..., :1], n, -1), d[..., :-n]], -1)   # the head swept forward
    shell = np.where(y > ch - .1, smin(d - .20, ahead - .12, .25), 9.)
    q = np.sqrt((x / .42) ** 2 + ((y - top + .02) / .42) ** 2 + ((z - zc + .75) / .60) ** 2); shell = smin(shell, (q - 1) * .42 * (peak > 0) + 9 * (peak <= 0), .55)
    k = ease(ch + .8 - y, 0, 1.9); cone = (np.sqrt((x / (.98 + .75 * k ** 1.3)) ** 2 + ((z - zc + .05) / (1.02 + .30 * k)) ** 2) - 1); cone = np.maximum(cone, np.maximum(y - ch - .55, b.neck - .5 - y))
    F = smin(shell, cone, .45); F = smin(F, S - over, .45)
    swag = np.sin((y - ch) * 8 + 1.5 * np.cos(np.arctan2(x, z - zc))) * bump(y - ch + .55, .55); F = F - .055 * swag - .03 * waves(r.x, (.5, .3, .5), 9)
    cape_ = lambda p: p[..., 1] - (b.shoulder - cape + .35 * ease(np.abs(p[..., 0]), .3, 1.8)) - tear * ragged(round_(p), 15, 9)
    side = lambda p: 2.05 - np.abs(p[..., 0]) - .10 * ragged(p[..., 2] * .5, 5, 3)

    def hole(p):
        e = np.sqrt((p[..., 0] / face_[0]) ** 2 + ((p[..., 1] - mid + .02) / np.where(p[..., 1] > mid, top - mid - face_[2], mid - ch + face_[1])) ** 2) - 1; return np.where(p[..., 2] > zc + .30, e * .75, 3)
    F = np.minimum(F, S - over * .5)
    b.covered = lambda p: np.ones(len(p), bool)
    def cloth(P, N): a, h = paint(P, N); e = hole(P); return a * (1 - .35 * ease(-N[..., 2] * 0 + (zc + .5 - P[..., 2]) * (e < .05), 0, .3))[..., None], h - .014 * bump(e - .10, .016)
    p = b.add("Hood", r, F, tris, cloth, [hole, cape_, side], size=1536, hide=None, calm=14, thick=.05, turn=.09, rough=.93, allow=lambda q, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("ForeArm", "Hand")) < .1)
    v = b.base[b.used]; b.hidden |= set(b.used[(v[:, 1] > ch + .2) & ((v[:, 2] < zc + .1) | (v[:, 1] > top - .16))]); return p, F, hole


def face_mask(b, paint, dents, room=.085, rim=(.665, .0, .13), size=1024, tris=7000, flat=.10):
    """A hard mask over the face. paint(u, v, P, N) and dents(u, v) work in its own numbers: u across (+ its left), v from chin 0 to crown 1."""
    ch, top, zc, front = head_size(b); H = top - ch; r = head_room(b, .035, low=.15, soft=.10); d = gaussian_filter(r.d, flat / r.h); uv = lambda p: (p[..., 0] / H, (p[..., 1] - ch) / H); u, v = uv(r.x); F = d - room + dents(u, v) * (r.x[..., 2] > zc)
    def edge(p): u, v = uv(p); w = np.interp(v, [-.12, .0, .12, .35, .62, .80, .93], np.array([.05, .17, .235, .295, .31, .25, .08]) * rim[0] / .665); return np.where(p[..., 2] > zc + .22, np.minimum((w - np.abs(u)) * H, (np.minimum(v + .06 + rim[1], .93 - v)) * H), -1)
    def coat(P, N): u, v = uv(P); return paint(u, v, P, N)
    return b.add("Mask", r, F, tris, coat, [edge], weigh=on_head(b), size=size, hide=None, smooth=0, thick=.05, turn=.05, rough=.42)


def knife(b, blood=.6, l=2.2):
    """A hunting knife in the right fist; the fingers close round it in the clips."""
    at = lambda n: b.at["RightHand" + n]; i, p, w = at("Index1"), at("Pinky1"), at(""); ax = unit(i - p); fw = unit((i + p) / 2 - w); pn = np.cross(ax, fw); pn = pn if pn @ (at("Middle3") - at("Middle1")) > 0 else -pn
    c = (i + p) / 2 - fw * .02 + pn * .27; ax = unit(ax - fw * .10); fl = unit(np.cross(ax, pn)); w_ = b.bone(RightHand=1)
    t = np.linspace(-.62, .42, 14); b.solid("Gagang", *tube(c + ax * t[:, None], .105 * (1 + .10 * np.sin(t * 22)), 10, flat=.72, out=np.tile(fl, (14, 1))), w_, (.05, .045, .045), .55)
    guard = tube(c + ax * .45 + fl * np.linspace(-.24, .24, 6)[:, None], .055, 8); pommel = tube(c + ax * np.array([-.72, -.60])[:, None], .12, 10); b.solid("Pelindung", *join(guard, pommel), w_, (.35, .34, .33), .35, metal=.8) if False else b.solid("Pelindung", *join(guard, pommel), w_, (.35, .34, .33), .35)
    s = np.linspace(0, 1, 22); top_ = .15 - .10 * ease(s, .62, 1.) - .06 * bump(s - .78, .10); low = -.15 - .05 * bump(s - .60, .22) + .20 * ease(s, .72, 1.) ** 1.5; low = np.minimum(low, top_ - .012); y0 = .46; v = []
    for q, a, o in zip(s, top_, low): m = c + ax * (y0 + l * q); v += [m + fl * a + pn * .022, m + fl * (a * .5 + o * .5) + pn * .034, m + fl * o, m + fl * (a * .5 + o * .5) - pn * .034, m + fl * a - pn * .022]
    v = np.array(v); f = [(i * 5 + j, i * 5 + (j + 1) % 5, (i + 1) * 5 + (j + 1) % 5) for i in range(21) for j in range(5)] + [(i * 5 + j, (i + 1) * 5 + (j + 1) % 5, (i + 1) * 5 + j) for i in range(21) for j in range(5)] + [(0, 1, 2), (0, 2, 3), (0, 3, 4), (105, 107, 106), (105, 108, 107), (105, 109, 108)]; f = np.array(f)
    import trimesh
    from tailor import Piece
    if trimesh.Trimesh(v, f, process=False).volume < 0: f = f[:, ::-1]
    def steel(P, N): q = (P - c) @ ax - y0; e = (P - c) @ fl; g = .50 + .08 * np.sin(q * 90) * .2 + .18 * bump(e + .02, .03); a = np.array([.62, .64, .67]) * (.9 + .5 * (g - .5))[..., None]; k = ease(waves(P, (.35,) * 3, 3) * .5 + q / l * 1.5 - 1.05 + blood - .35, -.05, .15) * (blood > 0); return mix(a, BLOOD * 1.3, .9 * k), 0 * q
    p = Piece("Bilah", v, f, np.tile(w_, (len(v), 1)), steel, 256, .28, thick=0, fine=0); b.pieces.append(p)


def dark_cloth(b, colour, seed=71, fade=.10, dust=None, hem=None, holes=(), stains=(), relief=1.):
    """Worn heavy cloth; dust collects at the hem, stains = [(x, y, radius, front)]."""
    c = np.array(colour)
    def paint(P, N):
        w1, w2, w3 = (waves(P, (k,) * 3, seed + i) for i, k in enumerate((1.1, .4, .13))); a = c * (1 + fade * w1 + .06 * w2)[..., None] + .012 * w3[..., None]; y = P[..., 1]
        if hem is not None: a = mix(a, dust, np.clip(ease(hem + 1.7 - y, 0, 1.7) * (np.abs(P[..., 0]) < 3) * (.40 + .30 * w1 + .30 * w2), 0, .75))
        for sx, sy, rad, front in stains: d = np.hypot(P[..., 0] - sx + .12 * w1, (y - sy) * np.where(y < sy, .5, 1)); a = mix(a, BLOOD, np.clip(ease(rad * (.8 + .5 * w1 + .6 * w2 + .35 * w3) - d, -.05, .22) * ((P[..., 2] > 0) == bool(front)) * .7, 0, .85))
        u = np.arctan2(P[..., 0], P[..., 2]); low = (y < b.waist) * (np.abs(P[..., 0]) < 2.8); return a, 1.4 * cloth_height(P, N, b, seed) + low * .022 * relief * np.sin(u * 26 + .7 * w1) * ease(b.waist - y, .1, 1.2)
    return paint


def slits(cuts):
    """Tears in the cloth: [(x, y, half width, half height, front)]."""
    def c(p):
        out = np.full(len(p), 9.)
        for x, y, w, h, f in cuts: out = np.minimum(out, np.where((p[:, 2] > .15) == bool(f), (np.abs(p[:, 0] - x) / w + np.abs(p[:, 1] - y - .4 * (p[:, 0] - x)) / h - 1) * min(w, h), 9))
        return out
    return c


STITCH = lambda u, v, x: bump(u - x, .008)


def topeng(kind):
    """Our own mask: round hollow eyes under an angry brow and a long sewn-up mouth, one red line through its left eye."""
    base = {0: (.86, .84, .78), 1: (.20, .21, .23), 2: (.72, .62, .47)}[kind]; grin = lambda u: .185 + 1.6 * u ** 2
    eye = lambda u, v: np.sqrt(((np.abs(u) - .125) / .068) ** 2 + ((v - .47) / .060) ** 2) - 1; brow = lambda u, v: v - (.475 + .42 * (np.abs(u) - .125) + .035); hollow = lambda u, v: ease(-np.maximum(eye(u, v) * .06, brow(u, v)), -.006, .012)
    crack = lambda u, v: bump(u + .10 - .05 * np.sin(v * 23) - .3 * (v - .8), .005) * ease(v, .55, .60) + (kind == 2) * bump(u - .17 + .04 * np.sin(v * 31) + .5 * (v - .3), .006) * (v < .42)
    def dents(u, v): return .16 * hollow(u, v) + .035 * bump(v - grin(u), .012) * (np.abs(u) < .20) + .02 * crack(u, v) - .035 * bump(brow(u, v) - .02, .018) * (np.abs(u) > .03) * (np.abs(u) < .22) - .05 * bump(u, .022) * ease(v, .27, .33) * (1 - ease(v, .48, .56))
    def paint(u, v, P, N):
        w1, w2 = waves(P, (.35,) * 3, 3), waves(P, (.10,) * 3, 4); a = np.array(base) * (1 + .05 * w1 + .03 * w2)[..., None]; a = mix(a, (.30, .20, .11), np.clip((.55 if kind == 2 else .18) * ease(w1 + .5 * w2, .5, 1.6) + .35 * ease(np.abs(u), .20, .30), 0, .8) * (kind != 1))
        if kind == 2: a = a * (1 + .12 * np.sin(P[..., 0] * 55 + 3 * waves(P, (.6, 2., .6), 6)))[..., None]
        if kind == 1: a = mix(a, (.45, .28, .16), .5 * ease(w1 + w2, .9, 1.8)); a = mix(a, (.5, .5, .52), np.max([bump(np.hypot(u - x, v - y), .012) for x in (-.22, .22) for y in (.30, .62)] + [bump(np.hypot(u, v - .80), .012)], 0))
        a = mix(a, (.60, .05, .04), .85 * ease(.021 + .005 * w2 - .10 * np.clip(v - .66, 0, 1) - .06 * np.clip(.34 - v, 0, 1) - np.abs(u - .125), -.004, .004) * ((v > .53) | (v < .41)) * (v > .235) * (v < .86)); m = np.abs(u) < .215; g = v - grin(u); a = mix(a, (.05, .02, .02), .95 * bump(g, .011) * m); th = np.max([bump(u - x - .15 * g, .0055) * (np.abs(g) < .042) for x in np.linspace(-.18, .18, 8)], 0); a = mix(a, (.10, .06, .05), .95 * th)
        a = mix(a, (.012, .010, .010), hollow(u, v)); a = mix(a, (.10, .07, .05), .8 * crack(u, v)); drip = np.max([bump(u - x - .01 * np.sin(v * 40), .008 * s) * ease(v, lo, lo + .04) * (1 - ease(v, hi - .02, hi + .02)) for x, lo, hi, s in ((-.12, .22, .42, 1), (-.145, .30, .42, .7), (.02, .55, .93, 1.2), (.06, .68, .93, .8), (-.05, .02, .18, .8))], 0) if kind != 1 else 0 * u
        return mix(a, BLOOD * 1.2, .85 * drip), .012 * th - .01 * bump(g, .02) * m
    return paint, dents


def killer(b, kind):
    """Hooded robe, own mask, gloves, boots and a hunting knife. kind 0: long robe; 1: straps and short coat; 2: in rags."""
    colour = [(.075, .075, .085), (.115, .110, .100), (.125, .100, .085)][kind]; hem = [b.ground + 1.55, b.knee - .05, b.ground + 2.0][kind]; tear = [.55, .75, 1.15][kind]
    r = b.room([-6, hem - 1.2, -2.7], [6, b.base[b.used][:, 1].max() + 1.0, 3.0], .085); wide = [[(0, .15), (.5, .22), (1, .32), (1.5, .55), (2, .80)], [(0, .14), (.5, .16), (1, .17), (1.5, .15), (2, .13)], [(0, .15), (.5, .20), (1, .28), (1.5, .42), (2, .58)]][kind]
    S = shirt_field(b, r, .09, wide, [(hem - 1, .7), (b.hip, .16), (b.waist, .0), (b.shoulder - .6, .08)], neck=.08, folds=.05, square=2.2, skirt=dict(low=hem, hip=.08, flare=[.62, .40, .60][kind], depth=[.42, .30, .42][kind], top=.03))
    at = round_; hem_ = lambda p: p[..., 1] - hem - tear * ragged(at(p), 15, 5 + kind) - .4 * tear * ragged(at(p) + .03, 31, 8); neck = lambda p: b.neck + .25 - p[..., 1]
    clips_ = [neck, hem_, torn_sleeves(b, [1.62, 1.95, 1.55][kind], [.24, .02, .30][kind], 4 + kind, 9)]
    if kind == 1: clips_.append(lambda p: np.where((p[..., 2] > .2) & (p[..., 1] < b.hip + .1), np.abs(p[..., 0]) - .10 - .22 * (b.hip + .1 - p[..., 1]), 9))
    if kind == 2: clips_.append(slits([(-.75, b.shoulder - 1.1, .30, .10, 1), (.62, b.shoulder - 1.75, .26, .09, 1), (-.5, b.hip - 1.1, .32, .16, 1), (.8, b.knee + .5, .22, .32, 1), (-1.0, b.knee - .2, .18, .36, 1), (.5, b.shoulder - 1.3, .34, .11, 0), (-.6, b.hip - 1.3, .28, .22, 0)]))
    stains = [(.35, b.shoulder - 1.5, .24, 1), (-1.0, b.knee + .3, .30, 1), (.8, b.knee - .5, .35, 1)][: [2, 0, 3][kind]]; paint = dark_cloth(b, colour, 71 + kind, .10, (.20, .145, .11) if kind else (.15, .11, .10), hem, stains=stains)
    trousers(b, [.075, .072, .075] if kind != 2 else [.12, .105, .09], [(0, .06), (.5, .08), (1, .10), (1.4, .10), (1.8, .16), (2, .18)], 1.15, b.waist - .25, under=(r, S, hem))
    if kind == 2: undercloth(b, S, r, (.16, .06, .05))
    b.add("Robe", r, S, 13000 if kind != 1 else 10000, paint, clips_, weigh=skirted(b, .75), size=2048 if kind != 1 else 1536, calm=8, hide=.55, crumbs=True)
    p, F, _ = hood(b, r, S, colour, dark_cloth(b, np.array(colour) * 1.05, 81 + kind, .10), tear=[.16, .10, .38][kind], cape=[.50, .35, .70][kind]); draw, dents = topeng(kind); face_mask(b, draw, dents)
    rope = (.24, .185, .125); robe = (r, np.minimum(S, F)); cord(b, r, S, b.waist + .05, rope if kind != 1 else (.10, .075, .055), .062, 2, knot=kind != 1)
    if kind == 1: harness(b, r, S - .02, S)
    b.ink = gloves(b, (.05, .047, .05) if kind != 2 else (.13, .055, .045), start=1.50, dark=1); knife(b, [.55, .35, .85][kind])
    def boot(P, N, c, h, t): y = P[..., 1] - t.low; u = t.u(P); lace = (np.abs(np.sin(y * 26)) > .93) * (u > .42) * (y > .45) * (y < 1.6); return c * (1 + .12 * waves(P, (.5,) * 3, 6) + .5 * lace)[..., None], h + .012 * lace - .012 * bump(u - .74 + .05 * y, .015) - .02 * waves(P, (.6, .16, .6), 7) * bump(y - .8, .4)
    shoes(b, (.055, .050, .048) if kind != 2 else (.135, .085, .060), (.03, .03, .03), top=1.62, low=1.25, mouth=.60, round_=.13, paint=boot, thick=.17, rough=.62)


def undercloth(b, S, r, colour, high=None):
    """A dark layer that shows through the tears."""
    b.add("Undershirt", r, S + .035, 4500, lambda P, N: (np.array(colour) * (1 + .15 * waves(P, (.5,) * 3, 5))[..., None], 0 * P[..., 0]), [lambda p: (high or b.shoulder + .1) - p[..., 1], lambda p: p[..., 1] - b.knee + .3, lambda p: 1.55 - np.abs(p[..., 0])], weigh=skirted(b, .75), size=512, hide=None, calm=8, thick=0)


def cord(b, r, F, y, colour, w=.06, turns=2, knot=True, tail=1.5, name="Tali", x=.18):
    """A rope wound round the waist over the clothes, with two hanging ends."""
    from wear import clear
    parts, ws = [], []; hip = b.bone(Hips=.6, Spine=.4); a = np.linspace(0, 2 * np.pi, 80, endpoint=False); t = np.linspace(.2, 3., 200)
    for i in range(turns):
        c = np.array([0, y - i * 2. * w, .05]); d = np.stack([np.sin(a), .05 * np.sin(a * 2 + i), np.cos(a)], 1); q = r.at(F, (c + d[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(80, -1); R = t[(q > .02).argmax(1)]; R = np.maximum(gaussian_filter(R, 2, mode="wrap"), R); v, f = tube(c + d * (R + w * .6)[:, None], w * (1 + .10 * np.sin(np.arange(80) * 2 * np.pi / 80 * 40)), 7, closed=True); parts.append((v, f)); ws.append(np.tile(hip, (len(v), 1)))
    if knot:
        z = lambda px, py: next((s for s in np.linspace(2.6, .2, 120) if r.at(F, np.array([[px, py, s]]))[0] < .03), .9); import trimesh
        m = trimesh.creation.icosphere(2, 1.); v = m.vertices * [w * 2, w * 1.8, w * 1.6] + [x, y - w, z(x, y - w) + w]; parts.append((v, m.faces)); ws.append(np.tile(hip, (len(v), 1)))
        for s, l in ((-.10, tail), (.13, tail * .8)):
            k = np.linspace(0, 1, 14); c = np.stack([x + s * k ** .6, y - w - l * k, 0 * k], 1); zz = np.array([z(*p[:2]) for p in c]); c[:, 2] = gaussian_filter(np.maximum.accumulate(zz), 1.2, mode="nearest") + w * 1.4; v, f = tube(c, w * np.interp(k, [0, .88, .93, 1], [.8, .8, 1.5, 1.2]), 7); parts.append((v, f)); ws.append(b.body.weights(c, lambda p, q: q[:, b.J["Hips"]] + q[:, b.J["LeftUpLeg"]] > .5)[np.minimum(np.arange(len(v)) // 7, 13)])
    v, f = join(*parts); b.solid(name, v, f, np.vstack(ws), colour, .85)


def harness(b, r, F, S):
    """Two crossed straps, a belt with pouches, wrapped forearms and shoulder plates."""
    leather = (.095, .065, .042); sash(b, r, F, leather, (-.85, b.shoulder + .15), (1.45, b.waist + .02), .13, "Strap"); sash(b, r, F, leather, (.85, b.shoulder + .15), (-1.45, b.waist + .02), .13, "Strap2")
    parts = []; hip = b.bone(Hips=.6, Spine=.4)
    from wear import block
    for a in (-1.25, -.75, .75, 1.25, 2.2, -2.2): d = np.array([np.sin(a), 0, np.cos(a)]); t = np.linspace(.3, 3, 200); c = np.array([0, b.waist - .20, .05]); q = r.at(S, c + d * t[:, None]); R = t[(q > .02).argmax()]; v, f = block((0, 0, 0), (.20, .23, .11)); e = np.cross(Y, d); parts.append((v[:, :1] * e + v[:, 1:2] * Y + v[:, 2:] * d + c + d * (R + .10), f))
    v, f = join(*parts); b.solid("Pouch", v, f, hip, (.10, .072, .05), .7)
    wraps, ws = [], []
    for s in ("Left", "Right"):
        e, h = b.at[s + "ForeArm"], b.at[s + "Hand"]; ax = unit(h - e); a1 = unit(np.cross(ax, Z)); a2 = np.cross(ax, a1); L = np.linalg.norm(h - e); n = 150; t = np.linspace(.36, .92, n); an = np.linspace(0, 2 * np.pi * 7, n); d = a1 * np.cos(an)[:, None] + a2 * np.sin(an)[:, None]; c = e + ax * (t * L)[:, None]; g = np.linspace(.05, .9, 70); q = r.at(S, (c[:, None] + d[:, None] * g[None, :, None]).reshape(-1, 3)).reshape(n, -1); R = gaussian_filter(g[(q > .0).argmax(1)], 2) + .03
        v, f = tube(c + d * R[:, None], np.full(n, .115), 5, flat=.28, out=d); wraps.append((v, f)); ws.append(np.tile(b.bone(**{s + "ForeArm": 1}), (len(v), 1)))
    v, f = join(*wraps); b.solid("Wraps", v, f, np.vstack(ws), (.34, .28, .205), .95)


@outfit
def topeng_jubah(b): killer(b, 0)
@outfit
def topeng_taktis(b): killer(b, 1)
@outfit
def topeng_compang(b): killer(b, 2)


def haunted(b, tone=(.80, .83, .85), sockets=.8, veins=.5, lips=(.10, .05, .06), cracks=0., hands=None, mouth=0., tears=0., seed=3):
    """A dead complexion: grey skin, dark round the eyes, veins, dark lips, and cracks as in old china."""
    eyes = np.array(b.who["portrait"]["eyes"], float); k = b.face.k; m = b.face.mid; ex = abs(eyes[1, 0] - eyes[0, 0]) / 2 * k; ym = (b.who["portrait"].get("mouth", 699) - eyes[:, 1].mean()) * k; net = np.random.default_rng(seed).uniform([-.9, -1.3], [.9, .9], (26, 2)) if cracks else None

    def ink(P, skin):
        x, y, z = np.abs(P[..., 0]), P[..., 1] - m[1], P[..., 2]; w1, w2, w3 = (waves(P, (q,) * 3, seed + i) for i, q in enumerate((.45, .16, .06))); g = skin.mean(-1, keepdims=True); a = (g * .75 + skin * .25) * np.array(tone) * 1.02; face_ = (z > m[2] - .9) * (y > -1.25) * (y < 1.0)
        a = a * (1 + .05 * w1 + .03 * w2)[..., None]; e = np.sqrt(((x - ex) / .20) ** 2 + ((y + .03) / np.where(y > 0, .15, .20)) ** 2); a = mix(a, a * (.16, .10, .11), sockets * (1 - ease(e + .10 * w2, .55, 1.5)) * face_); a = mix(a, a * (.45, .40, .43), .55 * ease(1 - np.sqrt(((x - .44) / .16) ** 2 + ((y + ym - .08) / .28) ** 2), 0, .9) * face_)
        v_ = np.clip(waves(P + .06 * np.stack([w2, w3, w1], -1), (.30, .30, .30), seed + 9, sharp=8), 0, 1); a = mix(a, a * (.55, .50, .62), veins * v_ * ((face_ > 0) | (np.abs(P[..., 0]) > 2.2) | (P[..., 1] < b.knee)))
        lip = np.sqrt((x / .27) ** 2 + ((y + ym) / .075) ** 2); a = mix(a, lips, .80 * (1 - ease(lip, .7, 1.25)) * face_)
        if cracks:                                              # broken into plates
            q = np.stack([P[..., 0] + .05 * w2, y + .05 * w3], -1); d = np.sort(np.linalg.norm(q[..., None, :] - net, axis=-1), -1); a = mix(a, (.05, .03, .03), cracks * (1 - ease(d[..., 1] - d[..., 0], .006, .020 + .012 * w2)) * ease(w1 + .5 * np.sign(P[..., 0] - .1), -.3, .3) * face_)
        if tears: q = np.max([bump(x - ex - o - .015 * np.sin(y * 19 + o * 50), .013 * s) * (y < -.06) * ease(y, -l, -l + .12) for o, l, s in ((0, .95, 1.3), (-.06, .55, .8), (.07, .70, .9))], 0) * face_; a = mix(a, (.045, .02, .025), tears * q)
        if mouth: q = np.sqrt((x / .30) ** 2 + ((y + ym + .06) / .20) ** 2) + .15 * w2; a = mix(a, BLOOD * 1.1, mouth * (1 - ease(q, .7, 1.35)) * face_)
        for s in ("Left", "Right"):                             # hands darker towards the fingertips
            t, r = b.arm(P, s); tip = b.at[s + "HandMiddle3"]; d = np.linalg.norm(P - tip, axis=-1); a = mix(a, hands or (.10, .08, .09), .75 * (1 - ease(d, .35, 1.3)) * (np.sign(P[..., 0]) == (1 if s == "Left" else -1)))
        return np.clip(a, 0, 1)
    return ink


def claws(b, l=.38, colour=(.05, .04, .045), feet=False):
    """Long pointed nails."""
    parts, ws = [], []
    for s in ("Left", "Right"):
        for f in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
            a, c = b.at[f"{s}Hand{f}2"], b.at[f"{s}Hand{f}3"]; d = unit(c - a); L = np.linalg.norm(c - a); v_ = b.base[b.used]; q = (v_ - c) @ d; near = (np.linalg.norm(v_ - c - q[:, None] * d, axis=1) < .16) & (q > 0) & (q < 1.); end = c + d * (q[near].max() if near.any() else L * .8); h = b.at[s + "Hand"]; n = np.cross(b.at[s + "HandIndex1"] - b.at[s + "HandPinky1"], b.at[s + "HandMiddle1"] - h) * (-1 if s == "Left" else 1); n = unit(n - d * (n @ d)); t = np.linspace(0, 1, 9)[:, None]; k = .8 if f == "Thumb" else 1.; v, g = tube(end - d * .13 - n * .035 + d * t * (l * k + .13) + n * (.20 * l * t ** 2), .062 * (1 - t[:, 0] ** 1.7) + .003, 7, flat=.55, out=np.tile(n, (9, 1))); parts.append((v, g)); ws.append(np.tile(b.bone(**{f"{s}Hand{f}3": 1}), (len(v), 1)))
    v, f = join(*parts); b.solid("Kuku", v, f, np.vstack(ws), colour, .35)


def beads(b, r, F, path, size=.05, gap=.12, colour=(.05, .04, .035), charm=True, name="Tasbih"):
    """A string of beads laid over the clothes along `path` (x, y), ending in our own charm: an eye in a ring."""
    import trimesh
    p = np.array(path, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(s[-1] / gap)); q = np.stack([np.interp(np.linspace(0, s[-1], n), s, p[:, i]) for i in (0, 1)], 1); zz = np.linspace(2.9, -.2, 160); Q = np.concatenate([np.repeat(q[:, None], 160, 1), np.broadcast_to(zz[None, :, None], (n, 160, 1))], -1); k = (r.at(F, Q.reshape(-1, 3)).reshape(n, 160) < .02).argmax(1); c = np.column_stack([q, gaussian_filter(zz[k], .8, mode="nearest") + size]); m = trimesh.creation.icosphere(1, 1.)
    parts = [(m.vertices * size * (1 + .25 * (i % 5 == 0)) + a, m.faces) for i, a in enumerate(c)]; w = b.body.weights(c, lambda p_, w_: sum(w_[:, b.J[i + j]] for i in ("Left", "Right") for j in ("Arm", "ForeArm", "Hand")) < .15); ws = [np.tile(w[i], (len(m.vertices), 1)) for i in range(n)]
    if charm:
        e = c[-1] + [0, -.27, .03]; t = np.linspace(0, 2 * np.pi, 28, endpoint=False); parts += [tube(e + .20 * np.stack([np.sin(t), np.cos(t), 0 * t], 1), .032, 7, closed=True), (m.vertices * [.17, .075, .05] + e, m.faces), tube(e + np.array([[0, -.20, 0], [0, -.30, 0], [0, -.52, 0]]), np.array([.035, .05, .006]), 7)]; ws += [np.tile(w[-1], (len(v), 1)) for v, _ in parts[-3:]]
    v, f = join(*parts); b.solid(name, v, f, np.vstack(ws), colour, .4)


def nun(b, kind):
    """Black habit, white coif and long veil, beads, cord. kind 0: neat; 1: torn, clawed; 2: dissolving into shreds of shadow."""
    black = np.array([(.070, .070, .080), (.078, .072, .078), (.042, .042, .052)][kind]); hem = b.ground + [.40, 1.05, .15][kind]; tear = [0, .75, 1.6][kind]; ch, top, zc, front = head_size(b)
    r = b.room([-6, min(hem, b.ground) - .4, -3.1], [6, b.base[b.used][:, 1].max() + .8, 3.0], .085)
    S = shirt_field(b, r, .11, [(0, .10), (.5, .14), (1, .22), (1.5, .36), (1.95, [.42, .50, .60][kind])], [(hem - 1, .8), (b.hip, .28), (b.waist, .11), (b.shoulder - .6, .11)], folds=.075, square=2.15, skirt=dict(low=b.ground + .4, hip=.10, flare=[.72, .85, .95][kind], depth=[.55, .62, .70][kind], top=.08))
    hem_ = (lambda p: p[..., 1] - hem) if not kind else lambda p: p[..., 1] - hem - tear * ragged(round_(p), [0, 15, 21][kind], 5) - .4 * tear * ragged(round_(p) + .02, 37, 8)
    at = [1.90, 1.62, 1.55][kind]; b.add("Robe", r, S, 14000, dark_cloth(b, black, 91 + kind, .08, (.19, .15, .12) if kind == 1 else None, hem if kind == 1 else None, stains=[(.2, b.shoulder - 1.3, .3, 1), (-.9, b.knee - .1, .35, 1)] if kind == 1 else ()), [lambda p: b.neck + .1 - p[..., 1], hem_, torn_sleeves(b, at, [0, .26, .42][kind], 5, 9)], weigh=skirted(b, .75), size=2048, calm=8, hide=.55, crumbs=True)
    from wear import hijab
    dirt = lambda P, N: mix(np.broadcast_to([.80, .785, .74], P.shape) * (1 + .03 * waves(P, (.5,) * 3, 4))[..., None], (.36, .29, .22), np.clip([.10, .42, .30][kind] * ease(waves(P, (.6,) * 3, 6) + .4 * waves(P, (.2,) * 3, 7) + .6 * (b.neck - P[..., 1]), .2, 1.8), 0, .8))
    bib = lambda p: p[..., 1] - (b.shoulder - .62 + .50 * ease(np.abs(p[..., 0]), .5, 1.5)) - (.10 * ragged(round_(p), 11, 4) if kind else 0); side = lambda p: np.minimum(np.interp(p[..., 2] - zc, [.1, .9], [1.22, 1.55]) - np.abs(p[..., 0]), np.where(p[..., 2] < zc - .05, p[..., 1] - b.shoulder - .35, 9))
    p, F = hijab(b, r, S, (.80, .785, .74), lambda q: np.minimum(bib(q), side(q)), folds=.35, tris=6000, name="Wimpel", over=.06, size=1024, wrap=False, paint=dirt, tall=.98)
    x, y, z = np.moveaxis(r.x, -1, 0); long_ = b.waist + [.3, -.1, -.6][kind]; back = smax(smax(np.abs(x) - (1.28 - .12 * ease(b.shoulder - y, 0, 2)), -(z + 1.0 + .10 * ease(b.shoulder - y, 0, 3)), .5), z - .1, .3); sh = smin(F, np.where(y < ch + .5, np.minimum(S, back), 9.), .35) - .09 - .10 * ease(y, ch + 1.0, top) - .05 * waves(r.x, (.32, .06, .32), 21) * ease(ch + .6 - y, 0, 1.2)
    sh = np.minimum(sh, F - .10)
    brim = lambda q: (zc + .46 - .62 * ease(ch + .75 - q[..., 1], 0, 1.5) - .15 * ease(q[..., 1], ch + 1.2, top)) - q[..., 2]; low = lambda q: q[..., 1] - long_ - [.02, .8, 1.5][kind] * ragged(q[..., 0] * .35 + .5, 9, 14); arms = lambda q: 1.55 - np.abs(q[..., 0])
    b.add("Kerudung", r, sh, 7500, dark_cloth(b, black * 1.05, 95 + kind, .06), [brim, low, arms], size=1536, hide=None, calm=16, thick=.045, turn=.07, rough=.9, allow=lambda q, w: sum(w[:, b.J[s + n]] for s in ("Left", "Right") for n in ("Arm", "ForeArm", "Hand")) < .12)
    cord(b, r, S, b.waist + .12, (.055, .045, .04), .055, 2, knot=True, tail=.9, x=.12); O = np.minimum(S, F); beads(b, r, O, [(-.90, b.shoulder + .42), (-.55, b.shoulder - .35), (0, b.shoulder - 1.05)], .042, .105, charm=False); beads(b, r, O, [(.90, b.shoulder + .42), (.55, b.shoulder - .35), (0, b.shoulder - 1.05), (0, b.shoulder - 1.15)], .042, .105, name="Kalung"); beads(b, r, S, [(.55, b.waist), (.62, b.hip - .1), (.58, b.hip - 1.0)], .05, .125, name="Untaian")
    b.ink = haunted(b, [(.86, .87, .86), (.80, .80, .78), (.62, .66, .70)][kind], [.80, .95, .95][kind], [.35, .7, .5][kind], cracks=[.85, .5, .3][kind], tears=[.9, 0, .8][kind], mouth=[0, .8, 0][kind]); claws(b, [.10, .42, .34][kind])
    if kind == 1: fangs(b)
    if kind == 2: smoke(b, r, S)
    if kind == 1: barefoot(b)
    else: shoes(b, (.045, .042, .045), (.03, .03, .03), top=.75, low=.35, mouth=.5, rough=.5)


def fangs(b, n=4):
    """Pointed teeth over her own."""
    m, k = b.face.mid, b.face.k; H = b.who["head"]; ch = np.array([0, m[1] - 1.05, 0]); up, lo = [], []
    from wear import clear
    mouth = b.who["portrait"].get("mouth", 699); ey = np.array(b.who["portrait"]["eyes"], float)[:, 1].mean(); y0 = m[1] - (mouth - ey) * k; v = b.base[b.used]; f = v[(np.abs(v[:, 0]) < .1) & (np.abs(v[:, 1] - (ch[1] + (y0 - ch[1]) * H)) < .12)]; zf = f[:, 2].max(); y0 = ch[1] + (y0 - ch[1]) * H; t = np.linspace(0, 1, 6)[:, None]
    for x in (-.17, -.12, -.06, 0, .06, .12, .17):
        big = 1.7 if abs(abs(x) - .12) < .01 else 1.; z = zf - .20 - 1.6 * x * x; up.append(tube(np.array([x, y0 + .06, z]) + np.array([0, -.13 * big, .01]) * t, .028 * (1 - t[:, 0] ** 1.5) + .002, 6)); lo.append(tube(np.array([x * .92, y0 - .05, z - .03]) + np.array([0, .10 * big, .01]) * t, .026 * (1 - t[:, 0] ** 1.5) + .002, 6))
    v, f = join(*up); b.solid("TaringAtas", v, f, b.bone(Head=1), (.72, .64, .45), .35); b.lower = join(*lo)


def smoke(b, r, S, n=26):
    """Ribbons of shadow that trail from the hem and sleeves."""
    g = np.random.default_rng(6); parts, ws = [], []; hip = b.bone(Hips=1.)
    for i in range(n):
        a = i * 2.4 + g.uniform(-.2, .2); y = b.knee - g.uniform(.2, 1.6); d = np.array([np.sin(a), 0, np.cos(a)]); t = np.linspace(.2, 3.2, 160); q = r.at(S, np.array([0, y, 0]) + d * t[:, None]); R = t[(q > .02).argmax()]; s = np.linspace(0, 1, 22)[:, None]; ph = g.uniform(0, 6); side = np.cross(Y, d); l = g.uniform(1.6, 2.6)
        c = np.array([0, y, 0]) + d * (R - .05 + .5 * s ** 1.5 * g.uniform(.4, 1.)) - Y * (l * .85 * s) + side * (.16 * np.sin(s * 5 + ph) * s + g.uniform(-.5, .5) * s ** 2); c[:, 1] = np.maximum(c[:, 1], b.ground + .08); v, f = tube(c, .22 * np.interp(s[:, 0], [0, .2, .6, 1], [.6, 1, .6, .02]) + .004, 6, flat=.12, out=np.tile(d, (22, 1))); parts.append((v, f)); w = b.bone(Hips=.5, **{("Left" if d[0] > 0 else "Right") + "UpLeg": .5}); ws.append(np.tile(w, (len(v), 1)))
    v, f = join(*parts); b.solid("Asap", v, f, np.vstack(ws), (.05, .05, .065), 1., alpha=.55)


@outfit
def biarawati_retak(b): nun(b, 0)
@outfit
def biarawati_cakar(b): nun(b, 1)
@outfit
def biarawati_bayangan(b): nun(b, 2)


def nurse_cap(b, r, F, colour, tilt=.10, stain=0.):
    """A folded white cap sitting on the hair: a band that rises and widens in front. Our own plain one, without any emblem but a small leaf."""
    ch, top, zc, _ = head_size(b); n = 72; a = np.linspace(0, 2 * np.pi, n, endpoint=False); d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); t = np.linspace(.1, 1.8, 150); y0 = top - .34; low = np.stack([0 * a, y0 + .10 * np.cos(a) - .05, zc + 0 * a], 1); q = r.at(F, (low[:, None] + d[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(n, -1); R = gaussian_filter(t[np.minimum((q > .0).argmax(1), 149)], 3, mode="wrap") + .03; R = np.maximum(R, R[::-1].copy() * 0 + R.mean() * .8)
    f_ = np.cos(a) * .5 + .5; wing = np.abs(np.sin(a)); h = .30 + .34 * f_ + .10 * bump(np.abs(a - np.pi) - np.pi + .55, .25); rows = [(0, 0, 1.), (0, .035, 1.0), (.5, .10, 1.), (1., .15 + .05 * wing, 1.), (1.02, .11 + .05 * wing, 1.), (.62, .02, 1.), (.55, -.25, 1.), (.62, -.55, 1.)]; v = []
    for k, o, _ in rows: rr = np.maximum(R + o * (1 + .6 * f_), .05); v.append(low + d * rr[:, None] + np.array([0, 1, tilt * 1.])[None] * (h * k)[:, None])
    v = np.array(v); m = len(rows); i = np.arange(m * n).reshape(m, n); A_, B_, C_, D_ = (x.ravel() for x in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])); p = v.reshape(-1, 3); f = np.vstack([np.stack([A_, B_, C_], 1), np.stack([A_, C_, D_], 1)]); c = len(p); p = np.vstack([p, v[-1].mean(0)]); f = np.vstack([f, [(i[-1, j], i[-1, (j + 1) % n], c) for j in range(n)]])
    import trimesh
    from tailor import Piece
    if trimesh.Trimesh(p, f, process=False).volume < 0: f = f[:, ::-1]
    z0 = v[2, 0]; up = unit(np.array([0, 1., tilt]))
    def cloth(P, N): w = waves(P, (.3,) * 3, 8); x, y = P[..., 0], (P - z0) @ up; leaf_ = (np.hypot(x / .055, y / .085) < 1) * (P[..., 2] > zc) + 0.; a = np.array(colour) * (1 + .03 * w)[..., None]; a = mix(a, (.34, .24, .17), np.clip(stain * ease(w + .5 * waves(P, (.12,) * 3, 5), .1, 1.3), 0, .7)); return mix(a, (.35, .10, .10), leaf_ * .85), -.006 * bump((P - low[0]) @ up - .16, .012)
    b.pieces.append(Piece("TopiSuster", p, f, np.tile(b.bone(Head=1), (len(p), 1)), cloth, 512, .85, thick=0, fine=0))


def bandage(b, S, r, limbs, colour, seed=4):
    """Strips wound round arms and shins, their ends hanging loose. limbs: [(bone, next bone, from, to)]."""
    g = np.random.default_rng(seed); parts, ws = [], []
    for a_, b_, t0, t1 in limbs:
        e, h = b.at[a_], b.at[b_]; ax = unit(h - e); a1 = unit(np.cross(ax, Z)); a2 = np.cross(ax, a1); L = np.linalg.norm(h - e); n = 130; t = np.linspace(t0, t1, n); an = np.linspace(0, 2 * np.pi * (t1 - t0) * 11, n) + g.uniform(0, 6); d = a1 * np.cos(an)[:, None] + a2 * np.sin(an)[:, None]; c = e + ax * (t * L)[:, None]; q_ = np.linspace(.03, 1., 80); q = r.at(r.d, (c[:, None] + d[:, None] * q_[None, :, None]).reshape(-1, 3)).reshape(n, -1); R = gaussian_filter(q_[(q > .0).argmax(1)], 1.5) + .012; v, f = tube(c + d * R[:, None], np.full(n, .13) * (1 + .12 * np.sin(np.arange(n) * .7)), 5, flat=.16, out=d); parts.append((v, f)); w = np.tile(b.bone(**{a_: 1}), (len(v), 1)); ws.append(w)
        s = np.linspace(0, 1, 9)[:, None]; o = c[-1] + d[-1] * R[-1]; v, f = tube(o + d[-1] * .35 * s + ax * .5 * s + a2 * .12 * np.sin(s * 5), .10 * (1 - .4 * s[:, 0]), 5, flat=.14, out=np.tile(d[-1], (9, 1))); parts.append((v, f)); ws.append(np.tile(b.bone(**{a_: 1}), (len(v), 1)))
    v, f = join(*parts); b.solid("Perban", v, f, np.vstack(ws), colour, .95)


def nurse(b, kind):
    """A hospital uniform gone to ruin, a folded cap, tangled black hair, bare feet. kind 0: uniform; 1: rags and bandages; 2: a pale teal shroud."""
    white = np.array([(.78, .75, .66), (.66, .63, .56), (.60, .76, .74)][kind]); hem = [b.knee - .10, b.knee - .55, b.ground + 1.2][kind]; tear = [.45, .9, .9][kind]
    r = b.room([-6, hem - 1.3, -2.7], [6, b.base[b.used][:, 1].max() + .9, 3.0], .085); sleeve = [[(0, .10), (.5, .14), (1, .17), (2, .2)], [(0, .10), (.5, .14), (1, .18), (2, .2)], [(0, .10), (.5, .14), (1, .22), (1.5, .36), (2, .50)]][kind]
    S = shirt_field(b, r, .10, sleeve, [(hem - 1, .6), (b.hip, .25), (b.waist, .08), (b.shoulder - .6, .10)], folds=.06, square=2.15, skirt=dict(low=hem, hip=.09, flare=[.30, .40, .60][kind], depth=[.22, .28, .42][kind], top=.06)); end = [.62, .50, 1.66][kind]
    def sleeves(p):
        if kind == 2: return torn_sleeves(b, end, .30, 4, 9)(p)
        out = np.full(len(p), 9.)
        for s in ("Left", "Right"): t, q = b.arm(p, s); L = np.linalg.norm(b.at[s + "ForeArm"] - b.at[s + "Arm"]); u = np.arctan2(p[:, 2] - b.at[s + "Arm"][2], p[:, 1] - b.at[s + "Arm"][1]) / (2 * np.pi); out = np.where((q < 1.6) & (t > .2), np.minimum(out, (end + [.05, .26][kind] * ragged(u, 9, 5 + (s == "Left")) - t) * L), out)
        return out
    neck = lambda p: np.where(p[..., 2] > 0, b.shoulder - .30 + .95 * ease(np.abs(p[..., 0]), .05, .60), b.neck + .12) - p[..., 1]; hem_ = lambda p: p[..., 1] - hem - tear * ragged(round_(p), 15, 6 + kind) - .4 * tear * ragged(round_(p) + .03, 31, 9)
    clips_ = [neck, sleeves, hem_] + ([slits([(-.7, b.hip - 1.2, .26, .16, 1), (.75, b.knee + .75, .24, .28, 1), (.6, b.waist + .75, .18, .08, 1), (-.4, b.shoulder - 1.3, .3, .1, 0)])] if kind == 1 else []); spots = [(.5, b.hip - .7, .30, 1), (-.7, b.knee + .7, .42, 1), (-.4, b.shoulder - 1.4, .20, 1), (.3, b.hip - 1.4, .4, 0)][: [2, 4, 0][kind]]; base_ = dark_cloth(b, white, 61 + kind, .05, (.42, .33, .23) if kind != 2 else (.30, .50, .50), hem, stains=spots, relief=.4)
    def cloth(P, N):
        from wear import button
        a, h = base_(P, N); x, y = P[..., 0], P[..., 1]; front = (P[..., 2] > .1) & (np.abs(x) < 1.6)
        if kind < 2:
            h = h - .016 * bump(np.abs(x) - .12, .013) * front * (y < b.shoulder - .4)
            for i in range(8): m, u, _ = button(P, (0, b.shoulder - .75 - .45 * i), .055); m = m & front; a[m] = (.55, .50, .42); h = np.where(m, h + u, h)
            q = np.maximum(np.abs(np.abs(x) - .62) / .30, np.abs(y - b.shoulder + 1.35) / .30); h = h - .012 * bump(q - 1, .03) * front * (x > 0); a = mix(a, a * .86, bump(y - b.waist, .16) * (np.abs(x) < 1.9) * .5); h = h + .02 * ease(.16 - np.abs(y - b.waist), 0, .02) * (np.abs(x) < 1.9)
            for s in ("Left", "Right"): t, q_ = b.arm(P, s); h = h - .012 * bump((t - end + .12) * 2.6, .02) * (q_ < 1.5)
        return a, h
    if kind == 1: undercloth(b, S, r, tuple(white * .55), b.shoulder - .9)
    b.add("Robe", r, S, 14000, cloth, clips_, weigh=skirted(b, .75), size=2048, calm=8, hide=.55, crumbs=True)
    if kind < 2: shirt_leaf(b, r, S, tuple(white * 1.03))
    p = locks(b, r, S, (.050, .050, .058) if kind < 2 else (.045, .065, .07), tris=11000, face_=[(.60, 1.20), (.56, 1.18), (.40, 1.10)][kind]); hood_ = gaussian_filter(r.skin, .12 / r.h) - .20; nurse_cap(b, r, np.where(r.x[..., 1] > b.chin[1] + .6, hood_, 9.), white * 1.04, stain=[.35, .9, .0][kind])
    if kind == 1: bandage(b, S, r, [("LeftForeArm", "LeftHand", .30, .98), ("RightForeArm", "RightHand", .45, .98), ("LeftLeg", "LeftFoot", .45, .92), ("RightLeg", "RightFoot", .30, .80)], (.56, .50, .40))
    b.ink = haunted(b, [(.90, .87, .80), (.86, .83, .77), (.55, .80, .80)][kind], [.95, 1., .95][kind], [.45, .7, .5][kind], lips=(.20, .12, .12), tears=[.75, .9, 0][kind], hands=(.24, .17, .14) if kind < 2 else (.18, .34, .34), seed=5 + kind); claws(b, [.05, .10, .14][kind], (.12, .09, .07) if kind < 2 else (.10, .2, .2)); barefoot(b)


def shirt_leaf(b, r, S, colour):
    """The open collar of a uniform: two flat leaves on the chest."""
    import trimesh
    parts = []; zz = np.linspace(2.6, -.5, 160)
    def on(x, y, up=.05): q = np.array([[x, y, z] for z in zz]); return np.array([x, y, zz[(r.at(S, q) < .01).argmax()] + up])
    for s in (1, -1):
        rim = [(.10 * s, b.shoulder - .34), (.36 * s, b.shoulder - .12), (.62 * s, b.shoulder + .18), (.86 * s, b.shoulder + .02), (.80 * s, b.shoulder - .34), (.52 * s, b.shoulder - .62)]; P = [on(*q) for q in rim]; m = np.mean(P, 0) + [0, 0, .03]; v = np.array(P + [m] + [p - [0, 0, .06] for p in P]); f = []
        for i in range(6): j = (i + 1) % 6; f += [(i, j, 6), (i, 7 + i, 7 + j), (i, 7 + j, j)]
        f = np.array(f); m_ = trimesh.Trimesh(v, f, process=False); parts.append((v, f if m_.face_normals[0][2] > 0 else f[:, ::-1]))
    v, f = join(*parts); w = b.body.weights(v, lambda p, w_: sum(w_[:, b.J[i + j]] for i in ("Left", "Right") for j in ("Arm", "ForeArm", "Hand")) < .2); return b.solid("Kerah", v, f, w, colour, .9)


@outfit
def suster_klasik(b): nurse(b, 0)
@outfit
def suster_perban(b): nurse(b, 1)
@outfit
def suster_gaib(b): nurse(b, 2)


def flesh(P, seed=3):
    w1, w2 = waves(P, (.10,) * 3, seed), waves(P, (.04,) * 3, seed + 1); return np.array([.32, .045, .04]) * (1 + .35 * w1 + .25 * w2)[..., None]


def stumps(b, cut):
    """The neck cut through: a flat red end on the body, and another under the head."""
    n = b.at["Neck"]; r = b.room([-1.1, cut - .8, n[2] - 1.1], [1.1, cut + .8, n[2] + 1.4], .035, .08); c = b.who["portrait"]; b.cut = cut; tone = np.array([.62, .55, .50])
    def raw(up):
        def f(P, N): e = np.abs(P[..., 1] - cut - .02 * waves(P, (.2,) * 3, 4)); d = np.hypot(P[..., 0], P[..., 2] - n[2] - .15); a = flesh(P); a = mix(a, (.66, .58, .44), (1 - ease(np.hypot(P[..., 0], P[..., 2] - n[2] + .02), .13, .16)) * (np.abs(N[..., 1]) > .6)); a = mix(a, (.05, .01, .01), 1 - ease(np.hypot(P[..., 0], P[..., 2] - n[2] - .33), .07, .10)); return mix(a, tone * (1 + .05 * waves(P, (.2,) * 3, 6))[..., None], ease(e, .08, .20) * (np.abs(N[..., 1]) < .75)), .02 * waves(P, (.08,) * 3, 5)
        return f
    ys = r.x[..., 1]; wob = .03 * waves(r.x, (.22,) * 3, 7)
    b.add("BodyStump", r, smax(r.d - .022, ys - cut - wob, .03), 1600, raw(1), [lambda p: p[..., 1] - cut + .42], hide=None, size=512, thick=0, smooth=0, rough=.4)
    b.add("HeadStump", r, smax(r.d - .022, cut - ys + wob, .03), 1600, raw(0), [lambda p: cut + .30 - p[..., 1]], hide=None, size=512, thick=0, smooth=0, rough=.4)


def lantern(b, side="Right", light=(1., .62, .22), frame=(.17, .11, .055)):
    """An oil lantern hanging from the closed hand, its flame lit."""
    import trimesh
    from tailor import Piece
    from carry import Held
    names = list(b.J); H = Held(names, np.array([b.at[n] for n in names]), b.who["carry"]); c = H.palm(side) + [0, -.16, .0]; w = b.bone(**{side + "Hand": 1}); put = lambda v: H.rest(side, v + c)
    def turn(prof, n=20): a = np.linspace(0, 2 * np.pi, n, endpoint=False); v = np.array([[r * np.sin(q), y, r * np.cos(q)] for y, r in prof for q in a]); i = np.arange(len(prof) * n).reshape(-1, n); A_, B_, C_, D_ = (x.ravel() for x in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])); f = np.vstack([np.stack([A_, B_, C_], 1), np.stack([A_, C_, D_], 1)]); return v, f if trimesh.Trimesh(v, f, process=False).volume > 0 else f[:, ::-1]
    t = np.linspace(-.12, np.pi + .12, 22); bail = np.stack([.50 * np.cos(t), -.62 + .74 * np.sin(t), 0 * t], 1); parts = [tube(bail, .028, 6), turn([(-.42, 0), (-.42, .10), (-.50, .13), (-.54, .10), (-.62, .30), (-.70, .33), (-.72, .22), (-.76, .20), (-.76, 0)]), turn([(-1.72, 0), (-1.72, .30), (-1.70, .38), (-1.50, .40), (-1.42, .33), (-1.40, .22), (-1.34, .19), (-1.34, 0)])] + [tube(np.array([[s * .22, -.74, 0], [s * .46, -.80, 0], [s * .47, -1.45, 0], [s * .36, -1.55, 0]]), .045, 7) for s in (1, -1)] + [tube(np.stack([.31 * np.sin(q := np.linspace(0, 2 * np.pi, 24, endpoint=False)), 0 * q - y, .31 * np.cos(q)], 1), .016, 5, closed=True) for y in (.95, 1.18)]
    v, f = join(*parts); b.solid("Lentera", put(v), f, w, frame, .45); v, f = turn([(-1.36, 0), (-1.36, .19), (-1.22, .28), (-1.05, .30), (-.88, .25), (-.75, .17), (-.75, 0)])
    def glass(P, N): y = (P - H.rest(side, c[None])[0]) @ H.W[H.J[side + "Hand"]].T; k = np.exp(-((y[..., 0] / .10) ** 2 + ((y[..., 1] + 1.10) / .17) ** 2)); return np.clip(np.array(light)[None] * (.45 + 1.2 * k)[..., None] + .35 * k[..., None], 0, 1), 0 * k
    p = Piece("Kaca lentera", put(v), f, np.tile(w, (len(v), 1)), glass, 128, .3, thick=0, fine=0); p.glow = True; b.pieces.append(p)


def headless(b, kind):
    """Jeruk Purut: a black cassock with a short cape, cut off at the collar; his head in one hand, a lantern in the other. kind 0: neat; 1: a grave keeper's wrapped rags; 2: mist."""
    black = np.array([(.072, .070, .078), (.120, .105, .090), (.110, .130, .125)][kind]); hem = b.ground + [1.0, 1.9, 1.0][kind]; tear = [0, 1.1, 1.5][kind]; cut = min(b.neck + .42, b.chin[1] - .20); r = b.room([-6, hem - .9, -2.7], [6, cut + 1.6, 3.0], .085)
    S = shirt_field(b, r, .09, [(0, .11), (.5, .14), (1, .20), (1.5, .26), (2, [.28, .40, .42][kind])], [(hem - 1, .7), (b.hip, .16), (b.waist, .0), (b.shoulder - .6, .08)], neck=.07, folds=.05, square=2.2, skirt=dict(low=hem, hip=.08, flare=[.46, .55, .75][kind], depth=[.36, .42, .60][kind], top=.03))
    hem_ = (lambda p: p[..., 1] - hem) if not kind else (lambda p: p[..., 1] - hem - tear * ragged(round_(p), 15, 6 + kind) - .4 * tear * ragged(round_(p) + .03, 31, 9)); base_ = dark_cloth(b, black, 41 + kind, .10, [None, (.22, .16, .11), (.20, .34, .31)][kind], hem if kind else None)
    from wear import button
    def cloth(P, N):
        a, h = base_(P, N); x, y = P[..., 0], P[..., 1]; front = (P[..., 2] > .1) & (np.abs(x) < 1.7)
        if kind != 1:
            h = h - .016 * bump(x - .16, .014) * front
            for i in range(13): m, u, _ = button(P, (0, b.shoulder - .45 - .46 * i), .06); m = m & front; a[m] = (.17, .165, .16); h = np.where(m, h + u, h)
        else: q = (y - b.neck) + 1.05 * (x + .75); h = h + .035 * ease(q, -.03, .03) * front * (y > b.waist); a = a * (1 - .35 * bump(q, .05) * front * (y > b.waist))[..., None]
        return a, h
    trousers(b, [.06, .06, .065] if kind != 1 else [.12, .10, .08], [(0, .05), (.5, .08), (1, .10), (1.4, .10), (1.8, .14), (2, .16)], .75 if kind != 1 else 1.1, b.waist - .25, under=(r, S, hem))
    b.add("Robe", r, S, 13000, cloth, [lambda p: b.neck + .16 - p[..., 1], hem_, torn_sleeves(b, [1.92, 1.75, 1.72][kind], [0, .22, .26][kind], 5, 9)], weigh=skirted(b, .75), size=2048, calm=8, hide=.55, crumbs=True)
    x, y, z = np.moveaxis(r.x, -1, 0); C = S - .10 - [.04, .07, .06][kind] * waves(r.x, (.45, .12, .45), 13) * ease(b.shoulder + .1 - y, 0, 1.2); low = [b.shoulder - 1.15, b.shoulder - 1.1, b.shoulder - 1.2][kind]
    def cape(p):
        o = np.where(p[..., 2] > .2, p[..., 1] - low - [.02, .45, .4][kind] * ragged(round_(p), 13, 4), p[..., 1] - low + [0, 1.0, .3][kind] - [0, .8, .4][kind] * ragged(round_(p), 11, 3))
        for s in ("Left", "Right"): t, q = b.arm(p, s); L = np.linalg.norm(b.at[s + "ForeArm"] - b.at[s + "Arm"]); o = np.where((q < 1.4) & (t > .3) & (np.sign(p[..., 0]) == (1 if s == "Left" else -1)), (.72 + [0, .10, .08][kind] * ragged(p[..., 2] * .4, 5, 2) - t) * L, o)
        return o
    plain_ = dark_cloth(b, black * [.92, .80, .95][kind], 45 + kind, .08)
    def cape_cloth(P, N):
        """Closed in front: an overlapping edge with small buttons."""
        a, h = plain_(P, N); x, y = P[..., 0], P[..., 1]; front = (P[..., 2] > .1) & (np.abs(x) < 1.)
        if kind == 1: return a, h
        k = ease(x - .15, -.012, .012) * front; a = a * (1 - .45 * bump(x - .17, .022) * front)[..., None]; h = h - .02 * k
        for i in range(4): m, u, _ = button(P, (0, b.neck - .30 - .33 * i), .055); m = m & front; a[m] = (.17, .165, .16); h = np.where(m, h + u, h)
        return a, h
    b.add("Mantel", r, C, 6500, cape_cloth, [lambda p: b.neck + .12 - p[..., 1], cape], size=1024, hide=None, calm=12, thick=.045, turn=.07, crumbs=True)
    n = b.at["Neck"]; q = b.room([-1.2, b.neck - .6, n[2] - 1.2], [1.2, cut + .5, n[2] + 1.5], .04, .10); top_ = cut - .07
    if kind != 1:
        tab = lambda P: (np.abs(P[..., 0]) < .16) * (P[..., 2] > n[2]) * 1.; b.add("Kerah", q, q.d - .12, 2200, lambda P, N: (mix(np.broadcast_to(black, P.shape), (.82, .81, .77), tab(P)), .012 * bump(P[..., 1] - top_ + .06, .02)), [lambda p: top_ - .08 * ease(p[..., 2], n[2], n[2] + .7) - p[..., 1], lambda p: p[..., 1] - b.neck + .22], hide=None, size=512, smooth=0, thick=.05, turn=.05)
    if kind == 1: belt(b, b.waist + .02, (.14, .085, .045), (.30, .26, .18), half=.17, over=("Robe",))
    else: sash_band(b, r, S, black * 1.25, kind)
    stumps(b, cut); lantern(b, "Right", [(1., .62, .22), (1., .55, .16), (.35, 1., .62)][kind], [(.17, .11, .055), (.15, .085, .04), (.07, .11, .09)][kind])
    b.ink = haunted(b, [(.86, .84, .80), (.80, .80, .78), (.66, .78, .76)][kind], .75, .4, lips=(.22, .12, .12), hands=(.20, .16, .15), seed=11)
    shoes(b, [(.05, .047, .05), (.17, .105, .065), (.06, .07, .07)][kind], (.03, .03, .03), top=[.95, 1.6, .95][kind], low=[.5, 1.2, .5][kind], mouth=[.5, .6, .5][kind], round_=.11, thick=.14, rough=.5)
    if kind == 2: smoke(b, r, S, 18)


def sash_band(b, r, S, colour, kind):
    """A broad cloth sash with one long end."""
    y0 = b.waist + .10; F = S - .07 - .02 * np.sin(r.x[..., 1] * 22 + 2 * r.x[..., 0]); b.add("Selempang", r, F, 2600, lambda P, N: (np.broadcast_to(colour, P.shape) * (1 + .06 * waves(P, (.6,) * 3, 5))[..., None], .014 * np.sin(P[..., 1] * 26 + 2 * P[..., 0])), [lambda p: np.maximum(.26 - np.abs(p[..., 1] - y0), np.where(p[..., 2] > 0, np.minimum(.17 - np.abs(p[..., 0] - .62 - .03 * (y0 - p[..., 1])), np.minimum(y0 - p[..., 1] + .2, p[..., 1] - b.hip + 1.5)), -1)), lambda p: 1.75 - np.abs(p[..., 0])], weigh=skirted(b, .75), size=512, hide=None, calm=8, thick=.04, turn=.05)


@outfit
def jeruk_purut_jubah(b): headless(b, 0)
@outfit
def jeruk_purut_penjaga(b): headless(b, 1)
@outfit
def jeruk_purut_kabut(b): headless(b, 2)


def organs(n, zc):
    """Windpipe, lungs, heart, liver, stomach and bowels below a neck cut at height `n`: (distance, colour, how it is painted) for each."""
    def ball(c, r, lean=0.):
        c, r = np.array([c[0], n + c[1], zc + c[2]]), np.array(r); cs, sn = np.cos(lean), np.sin(lean)
        def d(p): q = p - c; q = np.stack([q[..., 0] * cs - q[..., 1] * sn, q[..., 0] * sn + q[..., 1] * cs, q[..., 2]], -1); k = np.linalg.norm(q / r, axis=-1); return (k - 1) * r.min() * np.clip(k, .6, 1.6)
        return d
    def pipe(path, rad, bulge=0., each=.3):
        from scipy.interpolate import make_interp_spline
        from scipy.spatial import cKDTree
        p = np.array(path, float) + [0, n, zc]; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, u[-1], 260); q = make_interp_spline(u, p, k=min(3, len(p) - 1))(t); tree = cKDTree(q); rad = np.interp(t, np.linspace(0, u[-1], len(np.atleast_1d(rad))), np.atleast_1d(rad))
        def d(x): e, i = tree.query(x); return (e - rad[i] * (1 + bulge * (np.abs(np.sin(np.pi * t[i] / each)) - .6))).astype(np.float32)
        return d
    lung = lambda s: (lambda p: smax(smin(smin(ball((s * .46, -1.42, -.02), (.46, .80, .56), s * .14)(p), ball((s * .33, -.92, -.04), (.25, .42, .32), s * .2)(p), .14), ball((s * .62, -1.95, -.04), (.48, .52, .58))(p), .15), -ball((.18, -1.72, .55), (.42, .52, .46))(p) - .02, .06))
    snake = [(x * (.44 - .05 * (i % 3)), -3.66 - .150 * i, .18 + .08 * np.sin(i * 1.9)) for i in range(9) for x in ((-1, 1) if i % 2 == 0 else (1, -1))]; deep = [(x * .44, -3.70 - .165 * i, -.16 + .05 * np.sin(i * 2.3)) for i in range(8) for x in ((1, -1) if i % 2 == 0 else (-1, 1))]
    return [(pipe([(0, .35, -.05), (0, -.4, .0), (0, -.95, -.02)], .155, .14, .15), (.66, .50, .42), 1), (pipe([(0, -.90, -.02), (.18, -1.1, 0), (.42, -1.35, 0)], .09), (.60, .40, .34), 1), (pipe([(0, -.90, -.02), (-.18, -1.1, 0), (-.42, -1.35, 0)], .09), (.60, .40, .34), 1), (lung(1), (.64, .34, .31), 2), (lung(-1), (.64, .34, .31), 2),
            (lambda p: smin(ball((.12, -1.72, .42), (.30, .42, .29), .45)(p), ball((.02, -1.45, .40), (.27, .22, .24))(p), .12), (.50, .045, .035), 3), (pipe([(.02, -1.40, .42), (.02, -1.08, .40), (.20, -.95, .30), (.30, -1.15, .12)], [.105, .10, .09, .07]), (.58, .06, .045), 0), (pipe([(-.16, -1.45, .42), (-.18, -1.0, .36), (-.20, -.45, .22), (-.22, .15, .10)], [.08, .07, .055, .05]), (.12, .16, .36), 0), (pipe([(.10, -1.0, .38), (.16, -.5, .24), (.20, .15, .10)], .05), (.52, .05, .04), 0),
            (lambda p: smax(ball((-.28, -2.62, .06), (.92, .40, .56), .16)(p), p[..., 1] - n + 2.32 + .14 * p[..., 0], .10), (.21, .040, .032), 4), (ball((-.28, -2.98, .40), (.13, .24, .13)), (.20, .26, .08), 0), (pipe([(.10, -2.1, -.1), (.36, -2.45, .20), (.62, -2.72, .26), (.52, -3.08, .30), (.08, -3.16, .30), (-.22, -3.05, .24)], [.09, .17, .30, .27, .19, .10]), (.70, .42, .35), 2),
            (pipe([(-.62, -4.62, .10), (-.76, -4.2, .10), (-.74, -3.42, .12), (-.35, -3.40, .30), (.35, -3.44, .30), (.74, -3.36, .10), (.78, -4.1, .08), (.68, -4.70, .06), (.32, -4.88, .02), (.02, -4.98, .0), (.02, -5.55, .02)], [.19, .20, .19, .18, .18, .19, .18, .17, .15, .14, .05], .30, .27), (.64, .33, .28), 5), (pipe(snake, .125, .06, .2), (.76, .47, .39), 5), (pipe(deep, .13, .06, .2), (.68, .39, .33), 5)]


def kuyang(b, kind):
    """A woman's head in the air with her insides hanging below it. kind 0: embers; 1: green night glow, wild hair; 2: the quiet one with long trailing threads."""
    from scipy.spatial import cKDTree
    neck = b.at["Neck"]; cut = b.chin[1] - .36; zc = neck[2] + .12; n = cut - .25; top = b.base[b.used][:, 1].max(); g = np.random.default_rng(4)
    chain = [("Neck", cut)] + [(k, b.at[k][1]) for k in ("Spine2", "Spine1", "Spine")] + [("Hips", b.at["Hips"][1] - .4)]; ys = np.array([y for _, y in chain])[::-1]; eye_ = np.eye(b.w.shape[1])[[b.J[k] for k, _ in chain][::-1]]
    hang = lambda v, w=None: np.stack([np.interp(v[:, 1], ys, eye_[:, j]) for j in range(b.w.shape[1])], 1)
    r = b.room([-1.45, n - 5.9, zc - 1.15], [1.45, cut + .15, zc + 1.2], .042); parts = organs(n, zc); D = np.stack([d(r.x) for d, *_ in parts]); green = kind == 1
    veins = lambda P, k=.22: np.clip(waves(P, (k,) * 3, 21, sharp=7), 0, 1)
    def wet(P, N):
        q = np.stack([d(P) for d, *_ in parts]); i = q.argmin(0); d2 = np.sort(q, 0)[1]; w1, w2, w3 = (waves(P, (k,) * 3, 5 + j) for j, k in enumerate((.35, .12, .05))); v = veins(P); a = np.array([c for _, c, _ in parts])[i]; how = np.array([k for *_, k in parts])[i]; h = .004 * w2
        a = a * (1 + .10 * w1 + .07 * w2 + .04 * w3)[..., None]; ring_ = np.abs(np.sin((P[..., 1] - n) * np.pi / .15)); a = mix(a, a * .62, (how == 1) * (1 - ring_)); a = mix(a, (.40, .05, .05), .60 * v * np.isin(how, (2, 5))); a = mix(a, (.62, .20, .10), .75 * veins(P, .30) * (how == 3)); a = mix(a, (.70, .45, .22), .35 * ease(w1, .5, 1.4) * (how == 3)); a = mix(a, a * 1.7, .25 * ease(w2, .3, 1.2) * (how == 4)); h = h - .012 * v * np.isin(how, (2, 3, 5))
        a = a * (.42 + .58 * ease(d2, .0, .14))[..., None]; a = mix(a, BLOOD * .9, .35 * ease(waves(P, (.25, .5, .25), 9), .5, 1.2)); a = a * [(1.0, 1., 1.), (.82, 1.05, .92), (.92, .92, .94)][kind]
        return np.clip(a, 0, 1), h
    b.add("Organ", r, D.min(0).astype(np.float32), 15000, wet, weigh=hang, whole=True, smooth=0, thick=0, size=2048, hide=None, calm=0, rough=.32, fine=.3)
    if green:                                                # the insides shine faintly on their own
        b.pieces[-1].glow = (.16, .34, .24)
    q = b.room([-1.1, cut - .8, neck[2] - 1.1], [1.1, cut + .8, neck[2] + 1.4], .035, .08); y = q.x[..., 1]; tone = np.array([(.60, .56, .52), (.42, .52, .49), (.62, .57, .52)][kind]); rim = cut + .11 * waves(q.x, (.26, 9., .26), 7)
    def raw(P, N): e = P[..., 1] - cut - .11 * waves(P, (.26, 9., .26), 7); a = flesh(P); a = mix(a, a * .35, 1 - ease(np.hypot(P[..., 0], P[..., 2] - zc), .16, .34)); return mix(a, tone * (1 + .05 * waves(P, (.2,) * 3, 6))[..., None], ease(e + .03 * waves(P, (.1,) * 3, 2), .05, .20) * (np.abs(N[..., 1]) < .75)), .02 * waves(P, (.08,) * 3, 5)
    b.add("Leher", q, smax(smax(q.d - .022, rim - y, .03), np.hypot(q.x[..., 0], q.x[..., 2] - zc) - .56, .04), 1700, raw, [lambda p: cut + .30 - p[..., 1]], hide=None, size=512, thick=0, smooth=0, rough=.4)
    cords = []                                               # veins and sinews torn off at the neck
    for i in range(17): a = i * 2.4; R = .46 * g.uniform(.6, 1.0); l = g.uniform(.35, .95); t = np.linspace(0, 1, 9)[:, None]; e = np.array([np.sin(a), 0, np.cos(a)]); cords.append(tube(np.array([0, cut + .10, zc]) + e * R * (1 - .35 * t) + np.array([0, -l, 0]) * t + np.cross(Y, e) * .05 * np.sin(5 * t + a), (.035 + .02 * (i % 3 == 0)) * (1 - .65 * t[:, 0]), 6))
    v, f = join(*cords); b.solid("Urat", v, f, hang(v), (.40, .05, .045) if not green else (.33, .10, .09), .4)
    if kind < 2:                                             # tongues of light licking up round the bowels
        L = []
        for i in range(20): a = i * 2.4 + g.uniform(-.3, .3); y0 = n - g.uniform(2.6, 5.5) if i % 4 else n - 5.4; e = np.array([np.sin(a), 0, .75 * np.cos(a)]); R = np.interp(n - y0, [2.4, 3.4, 4.6, 5.5], [.85, .90, .85, .12]) * g.uniform(.9, 1.15); l = g.uniform(.6, 1.35); t = np.linspace(0, 1, 13)[:, None]; side = np.cross(Y, e); c = np.array([0, y0, zc + .02]) + e * (R + .30 * np.sin(t * 2.6)) + Y * l * t + side * .20 * np.sin(5.5 * t + i) * t ** .7; L.append(tube(c, .15 * l * np.interp(t[:, 0], [0, .25, .6, 1], [.25, 1, .55, .02]) + .003, 7, flat=.30, out=np.tile(e, (13, 1))))
        v, f = join(*L); b.solid("Bara", v, f, hang(v), [(1., .55, .22), (.45, 1., .72)][kind], 1., alpha=[.62, .42][kind]); b.pieces[-1].glow = [(1., .30, .06), (.16, .85, .48)][kind]
    else:
        L = []
        for i in range(9): x = g.uniform(-.7, .7); y0 = n - g.uniform(2.4, 4.9); l = g.uniform(1.8, 3.6); t = np.linspace(0, 1, 22)[:, None]; L.append(tube(np.array([x, y0, zc - .35]) + np.array([.5 * x, -.75 * l, -.55 * l]) * t + np.stack([.24 * np.sin(6.5 * t + i), 0 * t, .16 * np.cos(5 * t + 2 * i)], -1)[:, 0] * t ** .6, .036 * (1 - .75 * t[:, 0]), 6))
        v, f = join(*L); b.solid("Serabut", v, f, hang(v), (.30, .22, .20), .5)
    h = b.room([[-2.6, -3.6, -3.1][kind], b.chin[1] - 3.4, [-5.2, -5.4, -3.6][kind]], [[2.6, 3.6, 3.1][kind], top + .9, 2.4], .07); below = cut - .1 - h.x[..., 1]; h.skin = np.maximum(h.skin, below); h.d = np.maximum(h.d, below); ch = b.chin[1]; far = np.full(h.skin.shape, 9., np.float32)
    def blown(P, i):
        P = P.copy(); s = np.maximum(0, ch + 1.15 - P[:, 1]); ph = i * 1.7; m = ease(s, .1, 1.4)
        lift, back, wide, sway = [(.22, .62, .10, .17), (.74, .66, .42, .30), (.06, .26, .05, .12)][kind]; amp = 1 + .35 * np.sin(ph * 2.3); P[:, 1] += lift * amp * s * (1 if kind != 1 else .75 + .45 * np.sin(ph)); P[:, 2] -= back * amp * s ** 1.12; P[:, 0] *= 1 + wide * s; P[:, 0] += (.10 * s if kind == 2 else 0) + sway * m * np.sin(2.3 * s + ph); P[:, 1] += .8 * sway * m * np.sin(2.7 * s + 1.7 * ph)
        return P
    def weighed(v, w): a = (.85 * ease(np.linalg.norm(v - [0, ch + 1.1, zc], axis=1), 1.4, 4.4))[:, None]; return b.bone(Head=1) * (1 - a) + b.bone(Neck=.45, Spine2=.55) * a
    locks(b, h, far, [(.050, .048, .055), (.045, .062, .066), (.058, .046, .042)][kind], tris=13000, end=ch - [2.6, 2.2, 3.0][kind], face_=[(.60, 1.20), (.62, 1.22), (.56, 1.16)][kind], blown=blown, weighed=weighed)
    b.ink = haunted(b, [(.88, .87, .82), (.60, .82, .80), (.90, .86, .80)][kind], [.9, 1., .6][kind], [.6, .9, .25][kind], lips=[(.26, .07, .07), (.10, .12, .13), (.30, .15, .14)][kind], tears=[.5, .0, 0][kind], mouth=[.35, .25, 0][kind], seed=15 + kind)
    if kind < 2: fangs(b)
    v = b.base[b.used]; b.sole = v[v[:, 1] < b.ground + .4].copy(); low = b.base[:, 1] < cut + .06      # the body is gone: its skin ends inside the torn neck
    d = b.base[:, [0, 2]] - [0, zc]; R = np.linalg.norm(d, axis=1); slim = (b.base[:, 1] < b.chin[1] - .06) & (R > .53); b.base[np.ix_(slim, [0, 2])] = [0, zc] + d[slim] * (.53 / R[slim])[:, None]
    b.hidden |= set(np.where(low)[0]); b.base[low] = np.stack([b.base[low, 0] * .25, np.full(low.sum(), cut + .06), zc + (b.base[low, 2] - zc) * .25], 1)


@outfit
def kuyang_klasik(b): kuyang(b, 0)
@outfit
def kuyang_cahaya(b): kuyang(b, 1)
@outfit
def kuyang_legenda(b): kuyang(b, 2)
