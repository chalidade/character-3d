"""The wardrobe: sets of clothes for the main character. Each is a settings file that says "like": "pemuda", so that face and body stay his."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from tailor import join, tube, unit, waves
from wear import (SLACKS, TAPERED, X, Y, Z, arm_line, batik_cloth, belt, block, box, bump, button, canvas_shoes, cloth_height, curve, ease, flap_pocket, head_room, helmet, kemeja, lanyard, on_head, outfit, OUTFITS, peci,
                  rider_jacket, sash, shield, shirt_collar, shirt_field, shoes, smax, smin, stamp, trousers, undershirt, wristwatch, ball_cap)
from wear_more import bands, cargo_paint, held, tall_room
from wear_tokoh import apron, bow, checks, parang, plain_tee, sarong
from wear_warga import GOLD, badge, on_belt, sleeve_mark
from wear_keluarga import cloth_round_neck, dirt, flipflops, last, open_shirt, painted, towel, turned_up, worn_denim

BLACK = np.array([.055, .053, .055])
JEANS = [(0, .05), (.5, .08), (1, .12), (1.4, .13), (1.8, .16), (2, .16)]


def drop_pieces(b, *names):
    b.pieces[:] = [p for p in b.pieces if not p.name.startswith(names)]


def mules(b, colour=(.37, .20, .12), sole=(.55, .36, .22)):
    """Slippers closed over the toes and open behind."""
    bands(b, colour, [lambda u, x, y: u - .47 - .10 * np.abs(x)], sole, .10, .09)


def whistle(b, over, at, colour=(.70, .71, .72)):
    pos, _, w = b.drop(np.array([[*at, 4.0]]), Z[None], over, 4); o = pos[0] + [0, 0, .11]
    b.solid("Whistle", *join(block(o, (.11, .11, .07), 2.4, 16, 8), block(o + [.15, .075, 0], (.115, .04, .055), 5, 12, 6)), w[0], colour, .25)


def cap_badge(b, colour, inner, at=(0, 7.84), size=1.):
    """Our own round badge on the front of a cap."""
    cap = [p for p in b.pieces if p.name in ("Cap", "Beret")]; pos, nn, _ = b.drop(np.array([[*at, 4.0]]), Z[None], cap, 4); e = unit(np.cross(Y, nn[0])); g = np.cross(nn[0], e); q = np.linspace(0, 2 * np.pi, 24, endpoint=False); head = b.bone(Head=1)
    ring = lambda k, up: tube(np.array([pos[0] + nn[0] * (up - .03), pos[0] + nn[0] * up]), k, 24, 1, np.tile(g, (2, 1)))
    b.solid("Emblem", *ring(.17 * size, .025), head, colour, .4); b.solid("EmblemIn", *ring(.125 * size, .034), head, inner, .5); b.solid("EmblemStar", *ring(.05 * size, .044), head, colour, .4)


def waist_bag(b, r, F, over, colour, at, y, size=(.56, .33, .17), strap=(1.2, 1.2), clip=(.40, .40, .40)):
    """A bag on a strap round the hips. at: where the bag sits, in x."""
    c = np.array(colour); sash(b, r, F, c * .85, (-strap[0], y + .06), (strap[1], y - .04), width=.09, name="Strap"); bag_on(b, over, (at, y - .06), c, size, clip)


def bag_on(b, over, at, colour, size, clip, tilt=0.):
    c = np.array(colour); pos, nn, w = b.drop(np.array([[*at, 4.0]]), Z[None], over, 4); turn = np.arctan2(nn[0, 0], nn[0, 2]); o = pos[0] + unit(nn[0] * [1, 0, 1]) * size[2] * .7; k, s = np.cos(turn), np.sin(turn); M = np.array([[k, 0, -s], [0, 1, 0], [s, 0, k]]); ct, st = np.cos(tilt), np.sin(tilt); M = np.array([[ct, st, 0], [-st, ct, 0], [0, 0, 1]]) @ M
    for nm, q, half, col, ro in (("Bag", (0, 0, 0), size, c, .75), ("BagFront", (0, -.06, size[2] * .55), (size[0] * .82, size[1] * .66, size[2] * .72), c * 1.12, .75), ("BagZip", (0, size[1] * .62, size[2] * .92), (size[0] * .74, .018, .03), clip, .35), ("BagLabel", (size[0] * .42, -size[1] * .30, size[2] * 1.26), (.09, .05, .012), clip, .5)):
        v, f = block(q, half, 4, 28, 14); b.solid(nm, v @ M + o, f, w[0], np.minimum(col, 1), ro)


def stitched(P, N, a, h, b, top, colour=None):
    """Front pockets, a fly and back pockets on trousers."""
    x, y = P[..., 0], P[..., 1]; front = N[..., 2] > .1; back = N[..., 2] < -.2
    for s in (1, -1):
        h = h - .016 * bump((s * x - 1.42) * .9 + (top - .3 - y) * .42, .016) * front * (y < top - .28) * (y > top - 1.15); e = np.maximum(np.abs(x - s * .86) - .44, np.abs(y - b.hip - .05) - .46); h = h + back * (.010 * (e < 0) - .015 * bump(e, .015))
        if colour is not None:
            a = np.where(((np.abs(e + .06) < .012) & back)[..., None], colour, a)
    return a, h - .012 * bump(x - .10, .014) * front * (y > b.crotch + .4)


def jeans(b, colour, hem, top, under, fade=.30, dirt_=0., turn=None):
    p = worn_denim(b, fade, dirt_)

    def paint(P, N, c, h):
        c, h = p(P, N, c, h); return stitched(P, N, c, h, b, top, np.array(colour) * 1.7)
    return trousers(b, colour, JEANS, hem, top, paint=paint, under=under, break_=.04)


@outfit
def surjan(b):
    """Javanese dress: striped surjan, batik wrap with a black sash and a gold clasp, blangkon, a kris at the back, leather slippers."""
    wood, dark, sand = np.array([.45, .285, .165]), np.array([.085, .070, .060]), np.array([.66, .47, .28]); top, low = b.waist + .10, b.ground + .85; hem = b.hip - .30; r = tall_room(b, low - .5, 6.3, .09); mid = (b.slice[1](b.hip) + b.slice[2](b.hip)) / 2
    S0 = shirt_field(b, r, .09, [(0, .06), (1, .08)], [(hem - 1, .10), (b.waist, .08), (b.shoulder - .5, .08)], folds=.02, loose=.4)

    def wrap(u, y):
        P = np.stack([np.sin(u / 1.9), y, np.cos(u / 1.9)], -1); return parang(P, low, (.23, .145, .09), (.80, .62, .42), (.55, .33, .17))[0]
    G, _ = sarong(b, r, S0, wrap, top, low, side=.1, roll=.05, room=.24); drop_pieces(b, "SarongRoll")

    def lurik(P, N, a, h):
        x, y = P[..., 0], P[..., 1]; on = np.zeros(x.shape, bool); along = 0 * x; brown_ = (np.abs(a - np.array([.80, .62, .30])).sum(-1) < 1e-6)
        for s in ("Left", "Right"):
            t, q = b.arm(P, s); m = (t > .10) & (q < 1.4) & (np.sign(x) == (1 if s == "Left" else -1)); on |= m; along = np.where(m, t * 2.7, along)
        side = np.abs(N[..., 0]) > .72; u = np.where(on, along, np.where(side, P[..., 2] + 5, x)) / .30; k = u % 1
        c = np.where((k < .30)[..., None], dark, wood); c = np.where((((k > .40) & (k < .45)) | ((k > .85) & (k < .90)))[..., None], sand, c); c = np.where(((k > .62) & (k < .68))[..., None], dark * 1.4, c); c = c * (1 + .05 * np.sin(u * 60) + .06 * waves(P, (.7, .7, .7), 801))[..., None]
        flap = x - np.interp(y, [hem, b.shoulder - 1.2, b.shoulder + .1, b.neck], [.02, -.62, -.80, -.30]); front = (N[..., 2] > .1) & ~on; h = h - .030 * bump(flap, .020) * front + .010 * (flap > 0) * front; c = c * (1 - .45 * bump(flap, .022) * front)[..., None]
        for i in range(5):
            yy = b.shoulder - .10 - i * .52; m, q, _ = button(P, (np.interp(yy, [hem, b.shoulder - 1.2, b.shoulder + .1, b.neck], [.02, -.62, -.80, -.30]) + .13, yy), .06); c[m] = [.72, .55, .26]; h = np.where(m, h + 1.4 * q, h)
        for s in (1, -1):
            e = box(P, (s * 1.0, hem + .72), (.40, .34)); h = h + front * (.008 * (e < 0) - .014 * bump(e, .014)); c = np.where(((np.abs(y - hem - 1.02) < .05) & (np.abs(x - s * 1.0) < .40) & front)[..., None], dark, c)
        return c, h
    p, S = kemeja(b, r, wood, hem, sleeve=1.99, extra=lurik, pockets=(), buttons=(.80, .62, .30), collar_=False, neck_v=-.10, rooms=[(hem - 1, .46), (hem, .44), (b.waist - .1, .38), (b.waist + .6, .18), (b.shoulder - .5, .11)], loose=.7)
    stand_collar(b, r, S, lambda P, N: (np.where((((np.arctan2(P[..., 0], P[..., 2] - b.at["Neck"][2]) * 9) % 1) < .32)[..., None], dark, wood), .006 * waves(P, (1, 1, 1), 802)))
    drop_pieces(b, "Button"); blangkon(b); mules(b); keris(b, last(b, "Shirt"), b.waist + .05)


def stand_collar(b, r, S, paint, high=.40, gap=.16, front=.10):
    """A collar that stands close round the neck and meets in front."""
    n = 60; a = np.linspace(front, 2 * np.pi - front, n); d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); ax = np.array([0, 0, b.at["Neck"][2] + .10]); f = ease(np.cos(a), -.6, .95); y0 = b.neck + .10 - .42 * f; t = np.linspace(.2, 2.4, 110); rows = []
    for k in (0, .35, .7, 1):
        y = y0 + high * k; c = np.stack([0 * a, y, 0 * a + ax[2]], 1); q = r.at(r.d, (c[:, None] + d[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(n, -1); far = gaussian_filter(t[(q > gap - .04 * k).argmax(1)], 2.0, mode="nearest"); rows.append(c + d * far[:, None])
    v = np.vstack(rows); f = np.array([q for i in range(3) for j in range(n - 1) for q in ((i * n + j, i * n + j + 1, (i + 1) * n + j + 1), (i * n + j, (i + 1) * n + j + 1, (i + 1) * n + j))]); w = b.bone(Neck=.6, Spine2=.4)
    from tailor import Piece
    b.pieces.append(Piece("Collar", v, f, np.tile(w, (len(v), 1)), paint, size=512, thick=.05, turn=.04, rough=.9))


def blangkon(b):
    """The Javanese head cloth: pleated batik crossing over the brow, with the knot at the back."""
    r = head_room(b, .055, .16, wide=.6); x, y, z = np.moveaxis(r.x, -1, 0); ch = b.chin[1]; H = b.base[b.used]; H = H[H[:, 1] > ch + 1.2]; top = H[:, 1].max(); zc = (H[:, 2].min() + H[:, 2].max()) / 2; zb = H[:, 2].min()
    edge = lambda p: p[..., 1] - (ch + 1.32 + .78 * ease(p[..., 2], zc - .55, zc + .65)); d = gaussian_filter(r.skin, .22 / r.h); F = np.maximum(d - .17, y - top - .10); knot = (np.sqrt((x / .36) ** 2 + ((y - ch - 1.62) / .27) ** 2 + ((z - zb + .06) / .27) ** 2) - 1) * .27; F = smin(F, knot, .14); F = np.minimum(F, r.d - .05)
    pic = parang

    def cloth(P, N):
        e = edge(P); a, h = pic(P * [1, 1, 1], ch, (.20, .125, .075), (.62, .42, .24), (.42, .25, .13)); front = P[..., 2] > zc; u = P[..., 0]; v = P[..., 1] - ch - 1.95
        for s in (1, -1):                                    # folds crossing over the brow
            k = (v - .20 - .42 * s * u) / .16; m = front & (np.abs(k) < 2.0); a = np.where(m[..., None] & (np.abs(k % 1 - .5) > .42)[..., None], a * .45, a); h = h + m * .022 * np.abs(np.sin(np.pi * k))
        return np.where((e < .09)[..., None], [.12, .075, .05], a), h - .014 * bump(e - .10, .016) + .006 * waves(P, (1.4, 1.4, 1.4), 811)
    b.covered = lambda p: edge(p) > .12
    b.add("Cap", r, F, 2600, cloth, [edge], weigh=on_head(b), size=1024, hide=.2, smooth=1)


def keris(b, shirt, y):
    """A kris in its sheath, tucked slantwise into the back of the sash."""
    v = shirt.outer[0]; z = v[(np.abs(v[:, 0]) < .9) & (np.abs(v[:, 1] - y) < 1.0)][:, 2].min() - .10; ax = unit(np.array([.62, .78, 0])); o = np.array([.05, y, z]); at = lambda t, dx=0: o + ax * t + X * dx; w = b.bone(Spine1=.6, Hips=.4); brown, gold = (.36, .17, .08), (.74, .56, .28)
    b.solid("KerisSheath", *tube(np.array([at(-1.65), at(-1.5), at(-.4), at(.75)]), [.05, .10, .12, .13], 10, .5, np.tile(-Z, (4, 1))), w, gold, .45); b.solid("KerisGuard", *tube(np.array([at(.80, -.42), at(.72, -.15), at(.80, .12), at(.98, .42)]), [.05, .13, .13, .04], 10, .45, np.tile(-Z, (4, 1))), w, brown, .5)
    b.solid("KerisGrip", *tube(np.array([at(.85), at(1.05), at(1.25), at(1.40, -.08), at(1.48, -.20)]), [.05, .08, .085, .09, .05], 10, 1, np.tile(-Z, (5, 1))), w, brown, .45)


@outfit
def pramuka(b):
    """Scout leader: tan shirt with patches of our own, red and white neckerchief, brown cargo trousers, beret, whistle, belt, brown shoes."""
    tan, brown = np.array([.665, .475, .34]), np.array([.255, .155, .115]); y = b.waist + .02; r = tall_room(b, y - .9, 5.4, .085); sh = b.shoulder
    trousers(b, brown, SLACKS, .30, y + .16, rise=.09, folds=.035, paint=lambda P, N, c, h: stitched(P, N, *cargo_paint(b)(P, N, c, h), b, y + .16), crease=.008)

    def marks(P, N, a, h):
        front = N[..., 2] > .15; out = (np.abs(N[..., 0]) > .45) & (np.abs(P[..., 0]) > 1.6); a, h = badge(P, N, a, h, (.86, sh - 1.10), .17, (.42, .24, .12), on=front); e = box(P, (-.86, sh - .44), (.30, .055)); m = (e < 0) & front; a = np.where(m[..., None], [.86, .74, .52], a); h = h + .01 * m
        c = sleeve_mark(b, "Left", .50); a, h = badge(P, N, a, h, c, .21, (.60, .12, .11), axis=2, on=out & (P[..., 0] > 0)); c = sleeve_mark(b, "Right", .50); return badge(P, N, a, h, c, .21, (.30, .20, .12), axis=2, on=out & (P[..., 0] < 0))
    shirt, S = kemeja(b, r, tan, y - .1, tuck=y, sleeve=.86, extra=marks, buttons=tan * .60, epaulettes=tan * .92, neck_v=.20); undershirt(b, r, [.90, .90, .88], over=S)
    belt(b, y, (.13, .085, .06), GOLD, half=.20, out=.29, plate=(.24, .19)); G = np.minimum(S, r.d - .05) - .05
    cloth_round_neck(b, [shirt, last(b, "Collar")], r, G, "Kerchief", (.75, .12, .11), .27, (.46, .10), (sh - 2.05, sh - 2.15), b.neck + .22, .20)

    def merah_putih(P, N):
        x, v = np.abs(P[..., 0]), P[..., 1]; k = ((v + .9 * x) / .62) % 1; back = P[..., 2] < b.at["Neck"][2]; k = np.where(back, .9 * (v > b.neck + .02), k); a = np.where(((k > .60))[..., None], [.90, .89, .87], [.68, .085, .085]); return a, .012 * waves(P, (1.4, .5, 1.4), 821)
    painted(b, "Kerchief", merah_putih); pos, nn, w = b.drop(np.array([[0, sh - .62, 4.0]]), Z[None], [last(b, "Kerchief"), shirt], 4); b.solid("Woggle", *block(pos[0] + [0, 0, .02], (.17, .13, .10), 4, 18, 10), w[0], (.55, .37, .17), .5)
    lanyard(b, [shirt], r, np.minimum(S, r.d - .02), (.80, .76, .66), sh - 1.35, width=.035, half=.52); whistle(b, [shirt, last(b, "Kerchief")], (0.02, sh - 1.48)); beret(b, (.215, .125, .10)); cap_badge(b, GOLD, (.32, .16, .08), at=(-.42, b.chin[1] + 2.18), size=.85)
    shoes(b, (.20, .115, .08), (.10, .065, .05), top=.85, low=.44, mouth=.46, rough=.4)


def beret(b, colour):
    """A soft beret pulled down towards the wearer's left."""
    r = head_room(b, .055, .16, wide=1.0); x, y, z = np.moveaxis(r.x, -1, 0); ch = b.chin[1]; H = b.base[b.used]; H = H[H[:, 1] > ch + 1.2]; top = H[:, 1].max(); zc = (H[:, 2].min() + H[:, 2].max()) / 2; a = np.abs(H[:, 0]).max(); c = np.array(colour)
    edge = lambda p: p[..., 1] - (ch + 1.70 + .34 * ease(p[..., 2], zc - .7, zc + .7)); band = np.maximum(gaussian_filter(r.skin, .16 / r.h) - .12, y - ch - 2.30); tilt = y + .34 * (x - .1) + .06 * z                 # a flat cushion that leans to the left side
    disc = (np.sqrt(((x - .20) / (a + .24)) ** 2 + ((z - zc + .02) / (a + .36)) ** 2 + ((tilt - top + .16) / .34) ** 2) - 1) * .34; F = smin(np.minimum(band, r.d - .05), disc, .34)

    def felt(P, N):
        e = edge(P); return np.where((e < .16)[..., None], c * .55, c * (1 + .06 * waves(P, (.8, .8, .8), 831))[..., None]), -.014 * bump(e - .16, .016) + .014 * waves(P, (.9, .9, .9), 832)
    b.covered = lambda p: edge(p) > .12
    b.add("Beret", r, F, 2600, felt, [edge], weigh=on_head(b), size=512, hide=.2, smooth=1, rough=.95)


@outfit
def pns(b):
    """Civil servant's khaki uniform with a pass on a ribbon."""
    OUTFITS["seragam"](b); drop_pieces(b, "Glass", "Lens", "Frame", "Temple"); shirt = last(b, "Shirt")
    for p in b.pieces:                                      # a paler khaki than the other uniform
        if p.name.startswith(("Shirt", "Trousers", "Collar", "Epaulette")) and p.pic:
            p.pic = Image.fromarray(np.clip(np.asarray(p.pic) * np.array([1.02, 1.09, 1.26]), 0, 255).astype(np.uint8))
    r = tall_room(b, b.waist - .9, 5.0, .085); S = shirt_field(b, r, .11, [(0, .08), (1, .1)], [(b.waist, .06), (b.shoulder - .5, .11)], folds=0, loose=.5)
    lanyard(b, [shirt], r, np.minimum(S, r.d - .02), (.10, .15, .30), b.shoulder - 1.75, card=True, width=.055, half=.50)


@outfit
def ojol_baru(b):
    """Ride-hailing driver: green and black jacket with a silver band, dark jeans, helmet, half gloves, a bag at the waist. The mark is our own."""
    green, dark, silver = np.array([.115, .56, .21]), np.array([.085, .088, .092]), np.array([.80, .82, .83]); chest, back = stamp("OJOL", (.92, b.shoulder - .92), .20), stamp("OJOL", (0, b.shoulder - .55), .36); hem = b.hip - .15

    def marks(P, N, a, h, on, along, trunk, front):
        x, y = P[..., 0], P[..., 1]; ax = np.abs(x); v = y - (b.shoulder - 1.98 + .40 * np.minimum(ax, 1.9)); up = (y > b.shoulder + .28 - .42 * ax + .20) & trunk & front; rib = (y < hem + .42) & trunk
        a = np.where((trunk & (v < 0))[..., None], dark, a); a = np.where((trunk & (v < 0) & (np.abs(ax - 1.62 + .10 * v) < .20))[..., None], green, a); a = np.where((trunk & (np.abs(v) < .115))[..., None], silver * (.92 + .08 * np.sin((x + y) * 60))[..., None], a); a = np.where((trunk & (np.abs(np.abs(v) - .135) < .02))[..., None], green * .6, a)
        a = np.where((on & (along < .52))[..., None], dark, a); a = np.where((on & (np.abs(along - .60) < .055))[..., None], silver, a); a = np.where((on & (along > 1.0) & ((N[..., 2] < -.1)))[..., None], dark, a); a = np.where((rib | (on & (along > 1.84)))[..., None], dark * .9, a)
        shoulder = trunk & (y > b.shoulder + .05 - .30 * (1.7 - ax)) & (ax > .75); a = np.where(shoulder[..., None], dark, a); a = np.where((trunk & (np.abs(y - b.shoulder - .02 + .30 * (1.7 - ax)) < .045) & (ax > .70))[..., None], silver, a)
        a = np.where((trunk & (y > b.neck - .10))[..., None], dark, a); m = (np.maximum(np.abs(x + .90) - .24, np.abs(y - b.shoulder + .92) - .10) < 0) & front & trunk; a = np.where(m[..., None], dark, a); h = h + .008 * m
        ink = (np.where(front, chest(x, y), back(-x, y)) * trunk)[..., None]; return a * (1 - ink) + .95 * ink, h + .006 * (trunk & (np.abs(v) < .115))
    J, r, F = rider_jacket(b, green, marks, legs=lambda r, J, hem: jeans(b, (.135, .165, .235), .28, b.waist - .25, (r, J, hem + .05), .18))
    helmet(b, green, stamp); gloves(b, BLACK, green); waist_bag(b, r, F, [J], (.10, .10, .105), -.62, b.hip + .42, strap=(1.3, 1.3)); sneakers(b, (.105, .105, .11), (.30, .30, .31), (.38, .38, .39))


def gloves(b, colour, stripe):
    """Half-finger gloves."""
    c = np.array(colour)
    for s in ("Left", "Right"):
        at = lambda n: b.at[s + "Hand" + n]; h = b.at[s + "Hand"]; ax = unit(at("Middle1") - h); pts = np.array([h, at("Index1"), at("Pinky1"), at("Thumb1"), at("Middle2"), at("Thumb2")]); r = b.room(pts.min(0) - .42, pts.max(0) + .42, .035, .05); L = np.linalg.norm(at("Middle1") - h)
        t = lambda p, h=h, ax=ax: (p - h) @ ax; back = unit(np.cross(at("Index1") - at("Pinky1"), ax)) * (1 if s == "Left" else -1)

        def paint(P, N, t=t, L=L, back=back):
            k = t(P) / L; m = (np.abs(k - .62) < .14) & ((N @ back) > .3); return np.where(m[..., None], stripe, c * np.ones(P.shape)), .014 * m - .012 * bump(k - .05, .02) + .006 * waves(P, (2, 2, 2), 841)
        b.add("Glove" + s, r, r.d - .045, 1500, paint, [lambda p, t=t, L=L: 1.32 * L - t(p), lambda p, t=t: t(p) + .16], size=512, hide=.04, smooth=1, calm=2, thick=.03, turn=.05, rough=.85)


def sneakers(b, colour, sole, mark):
    """Lace-up trainers with a mark of our own."""
    def side(P, N, c, h, t):
        u, y = t.u(P), P[..., 1] - t.low; flank = np.abs(N[..., 0]) > .3; q = (u - .47) / .20; leaf = (np.abs(y - .34 - .10 * q) < .10 * np.clip(1 - q ** 2, 0, 1)) & flank; c = np.where(leaf[..., None], mark, c); lace = (np.abs(((u - .40) / .042) % 1 - .5) < .22) & (u > .38) & (u < .66) & (np.abs(P[..., 0] - t.shape.centroid.x) < .22) & (N[..., 1] > .45)
        return np.where(lace[..., None], np.array(mark) * 1.1, c), h + .02 * lace + .01 * leaf - .014 * bump(u - .72, .012)
    shoes(b, colour, sole, top=.82, low=.48, mouth=.44, paint=side, thick=.24)


@outfit
def koko_sarung(b):
    """For the mosque: cream shirt with embroidery down the front, woven sarong, black cap, prayer beads, leather slippers."""
    cream = np.array([.87, .82, .73]); top, low = b.hip - .02, b.ground + .75; hem = b.crotch + .25; r = tall_room(b, low - .6, 6.3, .09)
    S0 = shirt_field(b, r, .09, [(0, .06), (1, .08)], [(hem - 1, .10), (b.waist, .08), (b.shoulder - .5, .08)], folds=.02, loose=.4); wine, navy, gold = (.36, .085, .105), (.12, .15, .25), (.70, .52, .25)
    sarong(b, r, S0, lambda u, y: checks(u, y, wine, [(.28, .15, navy, .80), (.28, .05, (.24, .30, .42), .6), (.72, .010, gold, .85), (.80, .010, gold, .85), (.07, .010, gold, .7), (.49, .010, gold, .7)], .95), top, low, side=.1, roll=.06, room=.30); drop_pieces(b, "SarongRoll")

    def bordir(P, N, a, h):
        x, y = P[..., 0], P[..., 1]; front = N[..., 2] > .1; ax = np.abs(x); lowest = b.shoulder - 2.15; w = .62 * ease(y, lowest, lowest + 1.2); m = front & (ax < w) & (ax > .17) & (y > lowest); u, v = ax / .26, y / .30; k = np.sin(2 * np.pi * u + 1.8 * np.sin(2 * np.pi * v)) * np.cos(2 * np.pi * v + 1.2 * np.sin(2 * np.pi * u)); t = m & ((np.abs(k) < .22) | (k > .82)); rim = front & (y > lowest) & (np.abs(ax - w - .02 * np.sin(y * 24)) < .022)
        return np.where((t | rim)[..., None], np.array([.70, .60, .46]), a), h + .012 * (t | rim)
    p, S = kemeja(b, r, cream, hem, sleeve=1.99, extra=bordir, pockets=((.95, -1.35),), pocket=lambda P, N, h, q: flap_pocket(P, N, h, q, (.38, .44), flap=False), buttons=(.93, .91, .86), collar_=False, neck_v=-.05, loose=.55, rooms=[(hem - 1, .50), (hem, .50), (b.hip + .5, .42), (b.waist, .13), (b.shoulder - .5, .11)])
    stand_collar(b, r, S, lambda P, N: (cream * np.ones(P.shape), .005 * waves(P, (1, 1, 1), 851)), high=.36); peci(b, (.030, .030, .034)); mules(b, (.22, .14, .10), (.42, .27, .17)); beads(b, "Left")


def beads(b, side):
    """Prayer beads wound round the wrist."""
    e, h = b.at[side + "ForeArm"], b.at[side + "Hand"]; ax = unit(h - e); v = b.base[b.used]; parts = []; u = unit(np.cross(ax, Z)); w = np.cross(ax, u)
    for k in (.10, .19):
        c = h - ax * k; near = v[(np.abs((v - c) @ ax) < .12) & (np.linalg.norm(v - c, axis=1) < .8)]; m = near.mean(0); m = m - ax * ((m - c) @ ax)
        for a in np.linspace(0, 2 * np.pi, 20, endpoint=False):
            d = u * np.cos(a) + w * np.sin(a); parts.append(block(m + d * (np.percentile((near - m) @ d, 97) + .035), (.048,) * 3, 2, 8, 5))
    c = parts[5][0].mean(0); parts += [tube(np.array([c, c - Y * .18, c - Y * .42]), [.02, .035, .05], 7, 1, np.tile(Z, (3, 1)))]; v_, f_ = join(*parts); b.solid("Beads", v_, f_, b.bone(**{side + "ForeArm": .7, side + "Hand": .3}), (.33, .15, .08), .4)


@outfit
def satpam(b):
    """Security guard: cream shirt with patches of our own, dark brown trousers, duty belt with baton and pouch, brown cap, whistle, black shoes."""
    cream, brown = np.array([.80, .69, .52]), np.array([.225, .145, .115]); y = b.waist + .02; r = tall_room(b, y - .9, 5.4, .085); sh = b.shoulder; name, tag = stamp("SATPAM", (.86, sh - .56), .10), stamp("JAGA", (-.86, sh - .46), .075)
    trousers(b, brown, SLACKS, .30, y + .16, rise=.09, crease=.013, paint=lambda P, N, c, h: stitched(P, N, c, h, b, y + .16))

    def marks(P, N, a, h):
        x, yy = P[..., 0], P[..., 1]; front = N[..., 2] > .15; m = (box(P, (.86, sh - .56), (.34, .085)) < 0) & front; k = (name(x, yy) * m)[..., None]; a = np.where(m[..., None], [.93, .92, .88], a); a = a * (1 - k) + .05 * k; h = h + .012 * m; m = (box(P, (-.86, sh - .46), (.30, .065)) < 0) & front; k = (tag(x, yy) * m)[..., None]; a = np.where(m[..., None], [.10, .09, .08], a); a = a * (1 - k) + GOLD * k; h = h + .012 * m
        a, h = badge(P, N, a, h, (.86, sh - .29), .12, (.58, .60, .63), on=front); out = (np.abs(N[..., 0]) > .45) & (np.abs(x) > 1.6); a, h = badge(P, N, a, h, sleeve_mark(b, "Left", .50), .22, (.10, .10, .12), axis=2, on=out & (x > 0)); return badge(P, N, a, h, sleeve_mark(b, "Right", .50), .22, (.55, .22, .10), axis=2, on=out & (x < 0))
    shirt, S = kemeja(b, r, cream, y - .1, tuck=y, sleeve=.86, extra=marks, buttons=cream * .55, epaulettes=cream * .95, neck_v=.20); undershirt(b, r, [.90, .90, .88], over=S); belt(b, y, BLACK, (.10, .10, .105), half=.21, out=.28, plate=(.22, .16))
    lanyard(b, [shirt], r, np.minimum(S, r.d - .02), (.10, .10, .10), sh - 1.45, width=.035, half=.50); whistle(b, [shirt], (0, sh - 1.58)); on_belt(b, "Pouch", -1, .15, (.15, .32, .22), y, BLACK * 1.4, low=.35, flap=BLACK * 1.7); on_belt(b, "PouchBack", -1, -.55, (.13, .25, .20), y, BLACK * 1.4, low=.35, flap=BLACK * 1.7)
    from wear_warga import edge_of_belt
    x = edge_of_belt(b, 1, .05) + .10; b.solid("Truncheon", *join(tube(np.array([[x, y + .50, .06], [x, y + .30, .06], [x + .05, y - .6, .07], [x + .14, y - 2.0, .10]]), np.array([.085, .09, .085, .085]), 12), tube(np.array([[x + .01, y + .10, .06], [x + .05, y + .10, .46]]), .075, 12, 1, np.tile(Y, (2, 1))), tube(np.array([[x + .01, y + .02, .06], [x + .02, y - .06, .06]]), .14, 14)), b.bone(Hips=1), BLACK * 1.2, .4)
    ball_cap(b, brown * 1.05); cap_badge(b, (.62, .64, .67), (.10, .10, .12)); shoes(b, (.035, .034, .036), (.03, .03, .03), top=.90, low=.46, mouth=.45, rough=.32)


def plaid(ground, bands_, size):
    """Woven checks that go round the body and along the sleeves."""
    def at(b, P):
        from wear_tokoh import along
        u, v = along(b, P); return checks(u, v, ground, bands_, size)
    return at


@outfit
def pedagang(b):
    """Street vendor: checked shirt open over a stained white tee and a canvas apron, three-quarter cargo trousers, towel, flip-flops."""
    hem = b.crotch + .15; r = tall_room(b, hem - .6, 6.2, .085); sand = np.array([.60, .49, .345]); T = shirt_field(b, r, .07, [(0, .05), (.5, .05), (1, .05)], [(hem - 1, .12), (b.hip, .12), (b.waist, .11), (b.shoulder - .5, .07)], folds=.03, loose=.5)
    trousers(b, sand, [(0, .07), (.5, .12), (1, .20), (1.4, .20), (2, .2)], 2.95, b.waist - .25, paint=lambda P, N, c, h: (lambda q: (dirt(P, q[0], (.36, .27, .18), .8, 861), q[1]))(cargo_paint(b)(P, N, c, h)), under=(r, T, hem + .15), folds=.05); turned_up(b, b.ground + 3.0, sand * .92, .24)
    tee = plain_tee(b, r, T, (.86, .85, .82), hem, tris=6000, size=1024, cut=.5, paint=lambda P, N, a, h: (dirt(P, a, (.72, .56, .38), .8, 862), h)); w = b.waist + .10

    def pocket(P, N, a, h):
        x, y = P[..., 0], P[..., 1]; e = np.maximum(np.abs(x) - .78, np.abs(y - w + .62) - .36); front = N[..., 2] > 0; return dirt(P, a, (.40, .30, .19), .6, 863), h + front * (.014 * (e < 0) - .018 * bump(e, .015) - .014 * bump(x, .014) * (e < 0))
    pinny, A, _ = apron(b, r, T, (.72, .58, .40), w + .22, max(w - 1.45, hem + .42), w, bib=.95, wide=.18, paint=pocket, tie=False); drop_pieces(b, "ApronStraps"); inner = np.where(r.x[..., 1] < w + .3, np.minimum(T, A), T); gap = lambda y: np.interp(y, [hem, b.waist, b.shoulder - .8, b.neck + .2], [.92, .84, .68, .62])
    weave = plaid((.50, .40, .34), [(.25, .20, (.16, .135, .13), .72), (.75, .035, (.86, .77, .68), .75), (.62, .02, (.86, .77, .68), .55), (.88, .02, (.86, .77, .68), .55)], .82); shirt, S = open_shirt(b, r, (.4, .33, .29), hem - .05, inner, lambda P, N, a, h: (weave(b, P), h), gap); shirt_collar(b, r, S, (.4, .33, .29), .30, tip=.30, paint=lambda P, N: checks(P[..., 0], P[..., 1] - P[..., 2] * .5, (.50, .40, .34), [(.25, .20, (.16, .135, .13), .72), (.75, .035, (.86, .77, .68), .75)], .82))
    G = np.minimum(S, r.d - .05) - .06; towel(b, [shirt, tee, last(b, "Collar")], r, G, (.86, .82, .74), (.78, .70, .58), ends=(b.shoulder - 1.6, b.shoulder - 1.75)); flipflops(b, (.17, .20, .25), (.60, .48, .35))


@outfit
def kuli_muda(b):
    """Day labourer: stained work shirt open over a dark tee, a belt, trousers rolled up, a towel, a faded cap, flip-flops."""
    grey, mud = np.array([.60, .545, .47]), (.46, .32, .20); hem = b.crotch + .15; r = tall_room(b, hem - .5, 6.2, .085); T = shirt_field(b, r, .07, [(0, .05), (.5, .05), (1, .05)], [(hem - 1, .12), (b.hip, .12), (b.waist, .11), (b.shoulder - .5, .07)], folds=.03, loose=.5); drab = np.array([.33, .295, .255])
    trousers(b, drab, [(0, .06), (.5, .12), (1, .18), (1.4, .20), (1.8, .22), (2, .2)], 1.65, b.waist - .25, paint=lambda P, N, c, h: (lambda q: (dirt(P, q[0], (.52, .40, .25), .9, 871), q[1]))(cargo_paint(b)(P, N, c, h)), under=(r, T, hem + .15), folds=.05, break_=.05); turned_up(b, b.ground + 1.70, (.46, .40, .33), .24)
    tee = plain_tee(b, r, T, (.125, .125, .13), hem + .05, tris=6000, size=1024, cut=.5); gap = lambda y: np.interp(y, [hem, b.waist, b.shoulder - .8, b.neck + .2], [.60, .56, .54, .60]); shirt, S = open_shirt(b, r, grey, hem - .05, T, lambda P, N, a, h: (dirt(P, a, mud, .6 + .35 * (1 - ease(P[..., 1], hem, b.waist + 1)), 872), h), gap); shirt_collar(b, r, S, grey * .97, .30, tip=.30)
    G = np.minimum(S, r.d - .05) - .06; cloth_round_neck(b, [shirt, tee, last(b, "Collar")], r, G, "Towel", (.80, .74, .62), .40, (.62, .92), (b.shoulder - 1.75, b.shoulder - 1.85), b.neck + .26, .24); painted(b, "Towel", lambda P, N: (dirt(P, np.array([.82, .75, .62]) * np.ones(P.shape), (.60, .47, .32), .6, 873), .012 * waves(P, (1.4, .5, 1.4), 874)))
    ball_cap(b, (.60, .47, .30)); flipflops(b, (.15, .20, .30), (.42, .34, .26))


def kawung(u, v, size=.95):
    """Batik of our own: a lattice of crossing bands with a flower in every field."""
    p, q = (u + v) / size, (u - v) / size; a, c = p % 1 - .5, q % 1 - .5; e = np.minimum(.5 - np.abs(a), .5 - np.abs(c)); r, t = np.hypot(a, c), np.arctan2(c, a); dark, rust, pale = np.array([.115, .075, .060]), np.array([.56, .30, .13]), np.array([.78, .56, .33]); col = dark * np.ones(u.shape + (1,))
    lattice = e < .115; col = np.where(lattice[..., None], rust, col); zig = lattice & (np.abs(np.sin((np.where(np.abs(a) > np.abs(c), c, a)) * 34)) > .72); col = np.where(zig[..., None], dark, col); col = np.where((np.abs(e - .125) < .014)[..., None], pale, col); k = (np.floor(p) + np.floor(q)) % 2
    petal = r < np.where(k > 0, .24 * (.62 + .38 * np.abs(np.cos(4 * t))), .22 * (.55 + .45 * np.abs(np.cos(2 * t + np.pi / 4)))); col = np.where(petal[..., None], np.where((k > 0)[..., None], pale, rust), col); col = np.where((petal & (np.abs(np.sin(8 * t)) < .22) & (r > .08))[..., None], dark, col); col = np.where((r < .065)[..., None], dark, col); return np.where((r < .035)[..., None], pale, col)


@outfit
def batik_muda(b):
    """Short-sleeved batik shirt worn loose, black chinos, a watch with a leather strap, black loafers."""
    hem = b.crotch - .02; r = tall_room(b, hem - .5, 5.2, .085); from_ = (.12, .09, .08)
    from wear_tokoh import along

    def dye(P, N, a, h):
        m = np.abs(a - np.array(from_)).sum(-1) < 1e-6; u, v = along(b, P); return np.where(m[..., None], a, kawung(u, v)), h
    shirt, S = kemeja(b, r, [.5, .4, .3], hem, sleeve=.86, extra=dye, buttons=from_, pockets=((.86, -1.12),), pocket=lambda P, N, h, q: flap_pocket(P, N, h, q, (.40, .46), flap=False), neck_v=.24, collar_=False); shirt_collar(b, r, S, [.5, .4, .3], .24, paint=lambda P, N: kawung(P[..., 0] * 1.0 + .2, P[..., 1] - P[..., 2] * .5))
    trousers(b, [.075, .075, .08], TAPERED, .34, b.waist - .3, crease=.008, under=(r, S, hem + .05), paint=lambda P, N, c, h: stitched(P, N, c, h, b, b.waist - .3)); wristwatch(b, "Left", (.33, .17, .09)); last(b, "WatchFace").colour = (.88, .87, .83)

    def moc(P, N, c, h, t):
        u, y = t.u(P), P[..., 1] - t.low; strap = (np.abs(u - .56) < .055) & (N[..., 1] > .1); seam = bump(np.hypot((u - .74) * 2.6, (P[..., 0] - t.shape.centroid.x) * 1.0) - .30, .016) * (N[..., 1] > .2) * (u > .60); return c * (1 + .25 * strap)[..., None], h + .022 * strap - .02 * seam
    shoes(b, (.050, .046, .045), (.40, .24, .13), top=.72, low=.44, mouth=.48, rough=.38, paint=moc)


@outfit
def komuter(b):
    """Commuter: olive jacket over a printed tee, blue jeans, a bag across the chest, black canvas shoes."""
    olive = np.array([.225, .245, .160]); sh = b.shoulder; inner = []

    def print_(P, N, a, h):                                  # our own print: a rider against the sun
        x, y = P[..., 0], P[..., 1] - sh + 1.35; front = N[..., 2] > .1; d = np.hypot(x, y); sun = (d < .42) & front; a = np.where(sun[..., None], np.where((y > .02 + .02 * np.sin(x * 30))[..., None], [.80, .36, .12], [.68, .14, .10]), a); a = np.where((sun & (np.abs((y / .10) % 1 - .5) < .10) & (y < 0))[..., None], [.80, .75, .66], a)
        w = [np.hypot(x - s * .20, y + .24) for s in (1, -1)]; bike = ((np.minimum(*w) < .12) & (np.minimum(*w) > .06)) | ((np.abs(y + .13) < .05) & (np.abs(x) < .25)) | (np.hypot(x + .02, y - .10) < .075) | ((np.abs(x + .02 - .1 * y) < .06) & (y > -.13) & (y < .08)); return np.where((bike & front)[..., None], [.07, .06, .06], a), h
    kota = stamp("JALANAN", (0, sh - .78), .115); kaki = stamp("SINCE TADI PAGI", (0, sh - 1.90), .058)

    def tee_(P, N, a, h):
        a, h = print_(P, N, a, h); k = (np.maximum(kota(P[..., 0], P[..., 1]), kaki(P[..., 0], P[..., 1])) * (N[..., 2] > .1))[..., None]; return a * (1 - k) + np.array([.10, .09, .09]) * k, h

    def legs(r, J, hem):
        S = shirt_field(b, r, .07, [(0, .05), (.5, .05), (1, .05)], [(hem - 1, .10), (b.hip, .10), (b.waist, .10), (sh - .5, .07)], folds=.03, loose=.5); S = np.maximum(S, J + .13); inner.append(S); jeans(b, (.225, .335, .505), .28, b.waist - .25, (r, S, hem + .05), .40); plain_tee(b, r, S, (.76, .71, .62), hem - .10, tris=6000, size=2048, cut=.5, paint=tee_)

    def marks(P, N, a, h, on, along_, trunk, front):
        for s in (1, -1):
            h = flap_pocket(P, N, h, (s * 1.12, sh - 1.15), (.36, .42))
        grid = .006 * (np.maximum(np.abs(np.sin(P[..., 1] * 42)), np.abs(np.sin((P[..., 0] + P[..., 2]) * 42))) > .97); return a * (1 + .05 * waves(P, (.6, .6, .6), 881))[..., None], h + grid
    split = lambda p: np.maximum(np.abs(p[..., 0]) - np.interp(p[..., 1], [b.hip - .3, b.waist, sh - .8, b.neck + .2], [.50, .54, .58, .62]), np.where(p[..., 2] > .2, -9, 9)); J, r, F = rider_jacket(b, olive, marks, lambda p: b.neck + .30 - .52 * ease(p[..., 2], -.4, .9) - p[..., 1], split, legs); shirt_collar(b, r, F, olive * .92, .34, tip=.32)
    sash(b, r, F, (.10, .105, .08), (-1.05, sh + .55), (1.45, b.waist + .1), width=.085, name="Strap"); bag_on(b, [J], (1.02, b.waist + .45), (.20, .215, .145), (.56, .32, .17), (.36, .33, .28), tilt=-.38); canvas_shoes(b, (.07, .07, .075))
