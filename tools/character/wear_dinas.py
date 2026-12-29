"""Two office workers of the state, each with papers under the arm, and a burglar."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from tailor import ease, join, tube, unit, waves
from wear import (OUTFITS, SLACKS, X, Y, Z, belt, block, blouse, bump, button, cloth_height, flats, head_room, hijab, lanyard, on_head, outfit, sash, shirt_field, shoes, trousers)
from wear import arm_line, armhole
from wear_more import cargo_paint, tall_room
from wear_seram import head_size
from wear_warga import on_belt
from wear_lemari import gloves, last

mix = lambda a, b, k: a * (1 - np.asarray(k)[..., None]) + np.asarray(b) * np.asarray(k)[..., None]


def carried(b, side, parts):
    """Things in the hand that carries them all the time. parts: (name, vertices, faces, colour, roughness) round the palm: x away from the body, y up, z ahead."""
    from carry import Held
    names = list(b.J); H = Held(names, np.array([b.at[n] for n in names]), b.who["carry"]); c = H.palm(side); m = np.array([1 if side == "Left" else -1, 1, 1])
    for n, v, f, colour, rough in parts: b.solid(n, H.rest(side, v * m + c), f if m[0] > 0 else f[:, ::-1], b.bone(**{side + "Hand": 1}), colour, rough)


def lean(v, deg):
    a = np.radians(deg); return v @ np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])


@outfit
def berkas(b):
    """The khaki uniform with a pass on a ribbon, and a folder of papers held at the side."""
    OUTFITS["pns"](b); kraft = np.array([.60, .40, .20]); o = np.array([-.20, .95, -.35])
    v, f = join(block((-.075, 0, 0), (.018, 1.48, 1.08), 8), block((.075, 0, .04), (.018, 1.48, 1.08), 8), block((-.055, 1.02, -.62), (.018, .58, .36), 8), block((0, 0, 1.09), (.085, 1.46, .02), 6)); w, g = block((0, .05, -.03), (.055, 1.44, 1.05), 8); s, h = join(tube(np.array([[.11, .62, -1.02], [.11, .62, 1.10]]), .030, 6), tube(np.array([[-.10, .62, -1.02], [-.10, .62, 1.10]]), .030, 6))
    carried(b, "Left", [("Map", lean(v, 8) + o, f, kraft, .8), ("Kertas", lean(w, 8) + o, g, (.92, .91, .86), .9), ("Tali map", lean(s, 8) + o, h, (.30, .07, .05), .7)])


def bunga(u, v):
    """Blue batik of our own: gold sprays between pale leaves, dots all over. Returns the colour."""
    navy, blue, gold, pale = np.array([.030, .070, .235]), np.array([.060, .170, .480]), np.array([.78, .56, .22]), np.array([.46, .62, .86]); size = .86; row = np.floor(v / size); p = u / size + .5 * (row % 2); a, c = (p % 1 - .5) * size, (v / size % 1 - .5) * size; r, t = np.hypot(a, c), np.arctan2(c, a); k = (np.floor(p) + row) % 2
    col = navy + (blue - navy) * np.clip(.55 + .45 * np.sin(u * 5.1 + 1.6 * np.sin(v * 3.3)), 0, 1)[..., None]; stem = np.abs(np.sin(u * 3.65 + 1.3 * np.sin(v * 3.65)) * .5) < .045; col = np.where(stem[..., None], pale * .75, col); dots = np.hypot((u / .15) % 1 - .5, (v / .15) % 1 - .5) < .14; col = np.where((dots & (r > .30))[..., None], pale, col)
    petal = r < .16 + .10 * np.abs(np.cos(2.5 * t)) ** .7; rim = r < .19 + .115 * np.abs(np.cos(2.5 * t)) ** .7; col = np.where(rim[..., None], navy, col); col = np.where(petal[..., None], np.where((k > 0)[..., None], gold, pale), col); col = np.where((petal & (np.abs(np.sin(5 * t)) < .16) & (r > .07))[..., None], navy, col); col = np.where((r < .06)[..., None], np.where((k > 0)[..., None], np.array([.45, .10, .06]), gold), col)
    a2, c2 = ((p + .5) % 1 - .5) * size, ((v / size + .5) % 1 - .5) * size; leaf = (np.abs(np.abs(c2) - .10 - .5 * a2 ** 2) < .055 * np.clip(1 - (a2 / .24) ** 2, 0, 1)); return np.where(leaf[..., None], gold, col)


@outfit
def batik_dinas(b):
    """Navy scarf, blue batik blouse worn loose, navy trousers, a pass on a ribbon, black flats, a clipboard held at the side."""
    from wear_tokoh import along
    hem = b.crotch + .20; r = tall_room(b, hem - .6, 6., .085, 2.9); navy = np.array([.040, .062, .125])
    S = shirt_field(b, r, .10, [(0, .08), (.5, .10), (1, .14), (1.6, .16), (1.9, .11), (2.2, .10)], [(hem - 1, .24), (b.hip, .17), (b.waist, .15), (b.shoulder - .6, .10)], folds=.045, loose=.7, square=2.2); trousers(b, navy, SLACKS, .46, b.waist - .3, crease=.012, under=(r, S, hem))

    def dye(P, N, low):
        u, v = along(b, P); a = bunga(u, v); h = cloth_height(P, N, b) - .010 * arm_line(b, P, 1.84, .03) - .009 * bump(low(P) - .10, .013) - .010 * armhole(b, P, 1.55); front = N[..., 2] > .1; h -= .012 * bump(P[..., 0] - .14, .012) * front
        for i in range(7): m, k, _ = button(P, (0, b.shoulder - .8 - i * .5), .05); a[m] = [.72, .55, .25]; h = np.where(m, h + k, h)
        return a, h
    ring = lambda p: p[..., 1] - (b.shoulder - .95 + .55 * ease(np.abs(p[..., 0]), 0, 1.5)); back = lambda p: p[..., 1] - (b.shoulder - 1.55 + .85 * np.abs(p[..., 0])); drape = lambda p: np.minimum(np.where(p[..., 2] > b.at["Neck"][2] + .05, ring(p), back(p)), 1.72 - np.abs(p[..., 0]))
    top = blouse(b, r, S, hem, dye, size=2048); hijab(b, r, S, tuple(navy * 1.25), drape); scarf = last(b, "Hijab"); lanyard(b, [scarf, top], r, np.minimum(S - .32, r.d - .24), (.16, .33, .66), b.shoulder - 1.95, card=True, width=.055, half=.50); flats(b, (.045, .043, .045), (.03, .03, .03))
    board, paper = np.array([.045, .05, .06]), (.93, .93, .90); o = np.array([-.17, .85, -.30]); v, f = block((0, 0, 0), (.035, 1.55, 1.10), 8); w, g = block((.055, -.08, 0), (.022, 1.38, 1.0), 8); lines = [block((.079, .92 - .17 * i, .10 * (i % 3) * .5), (.002, .022, .80 - .05 * (i % 3)), 6, 8, 4) for i in range(12)]; c, h = join(block((.08, 1.42, 0), (.05, .10, .34), 5), tube(np.array([[.12, 1.54, -.22], [.12, 1.60, 0], [.12, 1.54, .22]]), .035, 7)); l, m = join(*lines)
    carried(b, "Left", [("Papan jepit", lean(v, 8) + o, f, board, .6), ("Kertas", lean(w, 8) + o, g, paper, .9), ("Tulisan", lean(l, 8) + o, m, (.35, .37, .42), .9), ("Jepit", lean(c, 8) + o, h, (.62, .63, .65), .3)])


def beanie(b, colour, cuff=.52):
    """A knitted cap pulled down to the eyebrows, its edge turned up."""
    ch, top, zc, _ = head_size(b); r = head_room(b, .045, soft=.16, wide=.6); H = top - ch; edge = lambda p: p[..., 1] - (ch + .665 * H - .24 * H * ease(zc + .75 - p[..., 2], 0, 1.3)); y = r.x[..., 1]; d = gaussian_filter(np.minimum(r.skin, r.d), .12 / r.h); e = edge(r.x); F = d - .13 - .075 * ease(e, .02, .07) * (1 - ease(e, cuff - .06, cuff)) - .10 * ease(y, top - .5, top); c = np.array(colour)

    def knit(P, N): a = np.arctan2(P[..., 0], P[..., 2] - zc); e = edge(P); k = np.sin(a * 58); return c * (1 + .16 * k + .10 * np.sin(e * 75) * (np.abs(k) > .2))[..., None], .014 * k - .02 * bump(e - cuff, .02) + .004 * np.sin(e * 75)
    b.covered = lambda p: edge(p) > .10; b.add("Cap", r, F, 4200, knit, [edge], weigh=on_head(b), size=1024, hide=.2, smooth=1, thick=.06, rough=.95)


def gaiter(b, colour):
    """A cloth tube over neck, chin and nose."""
    ch, top, zc, front = head_size(b); H = top - ch; r = tall_room(b, b.shoulder - .6, 2.2, .055, 2.6); x, y, z = np.moveaxis(r.x, -1, 0); d = gaussian_filter(np.minimum(r.skin, r.d), .13 / r.h); swag = .035 * np.sin((y + .35 * np.abs(x)) * 13) * (1 - ease(y, ch - .1, ch + .5)); F = d - .085 - .05 * ease(ch - y, .0, .5) - swag; c = np.array(colour)
    up = lambda p: ch + .455 * H - .17 * H * ease(np.abs(p[..., 0]), .12, 1.05) - .05 * H * ease(zc - p[..., 2], 0, .7) - p[..., 1]; low = lambda p: p[..., 1] - (b.neck - .12 - .30 * ease(p[..., 2], -.1, 1.) + .02 * np.sin(p[..., 0] * 9)); wide = lambda p: 1.25 - np.hypot(p[..., 0], p[..., 2] - b.at["Neck"][2] - .1) + 1.2 * ease(p[..., 1], b.neck, b.neck + .4)

    def cloth(P, N): e = up(P); return c * (1 + .07 * waves(P, (.6,) * 3, 5))[..., None], .012 * waves(P, (1.6, .7, 1.6), 6) - .016 * bump(e - .08, .014)
    def weigh(v): k = ease(v[:, 1], ch - .35, ch + .1)[:, None]; return b.bone(Head=1) * k + b.bone(Neck=.7, Spine2=.3) * (1 - k)
    return b.add("Masker", r, F, 5200, cloth, [up, low, wide], weigh=lambda v, *a: weigh(v), size=1024, hide=.12, smooth=1, thick=.05, turn=.05, rough=.95)


def loot(b, r, S, colour):
    """A sack on the back, tied at the neck, hanging from the strap across the chest."""
    import trimesh
    from tailor import Piece
    m = trimesh.creation.icosphere(5, 1.); q = m.vertices; top = ease(q[:, 1], .45, 1.); y0 = b.shoulder - 1.75; probe = np.array([[.12, y0 + k, -z] for k in (-.6, 0, .6) for z in np.linspace(.3, 3, 120)]); zb = -min(np.linspace(.3, 3, 120)[(r.at(S, probe[i * 120:(i + 1) * 120]) > .02).argmax()] for i in range(3)); half = np.array([1.12, 1.42, .74]); ring = 1 - .62 * top ** 1.6; n = .06 * waves(q, (.5,) * 3, 3) + .05 * waves(q, (1.1,) * 3, 4) * (1 - top); v = q * half * (1 + n)[:, None] * np.stack([ring, 0 * ring + 1, ring], 1); an = np.arctan2(q[:, 0], q[:, 2]); v[:, [0, 2]] *= (1 + .09 * np.sin(an * 11) * top)[:, None]; v[:, 2] = np.minimum(v[:, 2], .42); o = np.array([.12, y0, zb - .62]); tilt = np.radians(12); R = np.array([[np.cos(tilt), np.sin(tilt), 0], [-np.sin(tilt), np.cos(tilt), 0], [0, 0, 1]]); c = np.array(colour)
    def jute(P, N): w = np.sin(P[..., 0] * 95) * np.sin(P[..., 1] * 95); return c * (1 + .13 * w + .10 * waves(P, (.6,) * 3, 7))[..., None], .010 * w + .02 * waves(P, (1.1, .5, 1.1), 8)
    bone = b.bone(Spine2=.6, Spine1=.4); put = lambda v: v @ R + o; b.pieces.append(Piece("Karung", put(v), m.faces, np.tile(bone, (len(v), 1)), jute, 1024, .95, thick=0))
    t = np.linspace(0, 2 * np.pi, 40, endpoint=False); tie = tube(np.stack([.36 * np.cos(t), 0 * t + 1.30, .26 * np.sin(t)], 1), .055, 7, closed=True); g = np.linspace(0, 1, 9); a = np.linspace(0, 2 * np.pi, 48, endpoint=False); rad = .30 + .26 * g; frill = np.stack([np.stack([(k * (1 + .16 * np.sin(a * 9))) * np.sin(a), 0 * a + 1.30 + .42 * h + .05 * np.sin(a * 5) * h, .75 * k * (1 + .16 * np.sin(a * 9)) * np.cos(a)], 1) for k, h in zip(rad, g)]); i = np.arange(9 * 48).reshape(9, 48); p, s, u, w = (k.ravel() for k in (i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:])); ff = np.vstack([np.stack([p, s, u], 1), np.stack([p, u, w], 1)]); fr = frill.reshape(-1, 3); b.pieces.append(Piece("Karung", put(fr), ff, np.tile(bone, (len(fr), 1)), jute, 256, .95, thick=.04)); b.solid("Tali karung", put(tie[0]), tie[1], bone, (.16, .10, .06), .9)


@outfit
def maling(b): pencuri(b)


def pencuri(b, cargo_=None, body_=None, sneakers=None):
    """Burglar: beanie, cloth over the face, black jumper with patches, cargo trousers with knee pads, tool belt, strap and sack, half gloves, boots."""
    hem = b.hip + .10; r = tall_room(b, hem - .8, 5.8, .085, 3.0); black, leather = np.array([.125, .132, .150]) if body_ is None else body_, np.array([.30, .20, .12]); neck = lambda p: b.neck + .10 - .22 * ease(p[..., 2], -.4, .9) - p[..., 1]; y = b.waist - .02
    S = shirt_field(b, r, .10, [(0, .10), (.5, .13), (1, .16), (1.6, .17), (1.88, .10), (2.2, .08)], [(hem - 1, .12), (hem, .10), (b.hip + .35, .17), (b.waist, .15), (b.shoulder - .5, .12)], folds=.06, loose=.85, square=2.3); cargo = cargo_paint(b)

    def legs(P, N, c, h):
        c, h = cargo(P, N, c, h); kn = ease(.50 - np.abs(P[..., 1] - b.knee), 0, .03) * (N[..., 2] > .15) * ease(.46 - np.abs(np.abs(P[..., 0]) - np.abs(b.at["LeftLeg"][0])), 0, .03); return mix(c, black * .62, .8 * kn), h + .022 * kn + .008 * kn * np.sin(P[..., 1] * 42)
    trousers(b, black * .92 if cargo_ is None else cargo_, [(0, .06), (.5, .10), (1, .14), (1.4, .15), (1.8, .16), (2, .16)], .62, b.waist - .15, under=(r, S, hem), paint=legs)

    def jumper(P, N, low):
        h = cloth_height(P, N, b) - .010 * armhole(b, P, 1.55); a = black * (1 + .06 * waves(P, (.5,) * 3, 5))[..., None]; rib = np.sin(np.arctan2(P[..., 0], P[..., 2]) * 90)
        for s in ("Left", "Right"):
            t, q = b.arm(P, s); on = (np.sign(P[..., 0]) == (1 if s == "Left" else -1)) & (q < 1.4); e = np.hypot((t - 1.02) / .30, (N[..., 2] + .75) / .55); k = ease(1 - e, 0, .08) * on; a = mix(a, leather * .75, .85 * k); h = h + .018 * k; h = h + .010 * np.sin(t * 130) * on * (t > 1.80)
        k = low(P) < .30; return a, h + .010 * rib * k - .014 * bump(low(P) - .30, .015)
    shirt = blouse(b, r, S, hem, jumper, top=neck, name="Shirt", curve_=0, size=2048, tris=11000, cuff=1.96); belt(b, y, tuple(leather * .9), (.42, .40, .36), half=.20, out=.24, plate=(.20, .15), over=("Shirt",))
    on_belt(b, "Pouch", -1, .15, (.15, .36, .26), y, leather, low=.45, flap=leather * 1.2, rough=.8); on_belt(b, "PouchL", 1, .28, (.14, .30, .22), y, leather, low=.45, flap=leather * 1.2, rough=.8); on_belt(b, "PouchBack", -1, -.55, (.13, .28, .20), y, leather * .85, low=.40, flap=leather, rough=.8)
    from wear_warga import edge_of_belt
    x = edge_of_belt(b, 1, -.35) + .13; b.solid("Senter", *join(tube(np.array([[x, y + .22, -.35], [x + .06, y - .72, -.35]]), .095, 14), tube(np.array([[x + .06, y - .72, -.35], [x + .065, y - .84, -.35], [x + .08, y - 1.10, -.35]]), np.array([.10, .15, .155]), 16)), b.bone(Hips=1), (.07, .072, .08), .35); b.solid("Gelang senter", *tube(np.array([[x + .01, y + .02, -.35], [x + .02, y - .12, -.35]]), .125, 14), b.bone(Hips=1), leather, .8); b.solid("Kaca senter", *tube(np.array([[x + .08, y - 1.10, -.35], [x + .081, y - 1.115, -.35]]), .13, 16), b.bone(Hips=1), (.95, .90, .70), .15)
    sash(b, r, S, tuple(leather), (1.05, b.shoulder + .12), (-1.45, b.waist + .15), .15, "Strap"); sash(b, r, S, tuple(leather * .85), (-1.05, b.shoulder + .12), (1.45, b.waist + .25), .11, "Strap2"); loot(b, r, S, (.50, .40, .26)); gloves(b, black * .9, leather * .9); gaiter(b, black * .85); beanie(b, black * .95)
    def boot(P, N, c, h, t): q = P[..., 1] - t.low; u = t.u(P); lace = (np.abs(np.sin(q * 26)) > .93) * (u > .42) * (q > .45) * (q < 1.5); return mix(c, leather * 1.4, .8 * lace), h + .012 * lace - .012 * bump(u - .74 + .05 * q, .015)
    if sneakers: from wear_perempuan import trainers; return trainers(b, sneakers, (.15, .15, .16))
    shoes(b, tuple(leather * .62), (.03, .03, .03), top=1.45, low=1.1, mouth=.58, round_=.13, paint=boot, thick=.18, rough=.7)
