"""Plastic seats from the prop sheet: the armchair of every party tent, the bakso stall's square stool, the stool with a woven print, and both kinds stacked. python3 plastik.py out-folder [name...]"""
import sys
import numpy as np
from PIL import Image
from cetak import ease, mould, path, pour, rbox, smax, smin, strip
from perabot import Thing
from build import image, noise

A = np.array


def scuffed(rgb, seed=1, n=768):
    """Moulded plastic that has been dragged about: faint clouds and thin pale scratches."""
    r = np.random.default_rng(seed); from PIL import ImageDraw
    im = image(rgb, noise(n, (60, .035), (9, .015), (1, .012), seed=seed)); d = ImageDraw.Draw(im, "RGBA")
    for _ in range(46):
        x, y, a, l = r.uniform(0, n), r.uniform(0, n), r.normal(.4, .9), r.uniform(8, 60); q = [(x, y), (x + l * np.cos(a), y + l * np.sin(a) + r.normal(0, 2))]
        d.line(q, fill=(*(int(c + (255 - c) * .45) for c in rgb), int(r.uniform(40, 120))), width=1)
    return im


def woven(n=1024, k=16):
    """Printed rattan: flat strips that go over and under in turn, two to a step."""
    y, x = np.mgrid[:n, :n] / n * k; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x % 1, y % 1; across = ((i // 2 + j) % 2) == 0
    uu = ((x + 0) % 2) / 2; a = np.where(across, v, u); b = np.where(across, uu, v); shade = .55 + .62 * np.clip(np.sin(np.pi * np.clip(a, .02, .98)), 0, 1) ** .55; shade *= .78 + .24 * np.sin(np.pi * np.clip(b, .03, .97)) ** .6
    r = np.random.default_rng(3); tone = 1 + .10 * r.standard_normal((k, k))[j % k, i % k] * .8; grain = 1 + .05 * np.sin(a * 40)
    rgb = np.where(across[..., None], A([176, 118, 66.]), A([156, 100, 54.])) * (shade * tone * grain)[..., None] * (1 + noise(n, (1, .03), seed=5))[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


TALL = .455


def stool(hole, tris=10800):
    """A square shell, open below, with a window and an arch in every side and a folded lip along all edges."""
    wide = lambda y: .143 + (.198 - .143) * (1 - y / TALL) ** 1.05

    def f(p):
        x, y, z = (p[..., i] for i in range(3)); w = wide(np.clip(y, 0, TALL)); a, b = np.abs(x), np.abs(z); cr = .040; q = np.stack([a - w + cr, b - w + cr], -1); side = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - cr
        side = smax(side, (a + b) - (2 * w - .036), .012)                                 # corners cut off, as a stool's legs are
        foot = .010 * (1 - ease(y, .02, .10)) * ease(np.minimum(a, b), .10, .15); side = side - foot
        outer = smax(side, y - TALL, .022); u = np.where(a > b, b, a)                      # u: along the side one looks at
        k = np.clip((y - .165) / .24, 0, 1); win = rbox(np.stack([u, y - .278], -1), (1, .128), .001); half = .108 - .026 * k; win = smax(np.abs(y - .283) - .118, u - half, .06)
        low = smax(y - .100 + .012, u - .122 + .10 * y, .035); edge = np.minimum(win, low)
        t = .0062 + .009 * (1 - ease(edge, .004, .010)) + .012 * (1 - ease(y, .004, .012)) * 0; shell = np.maximum(outer, -(smax(side, y - TALL, .02) + t))
        shell = np.maximum(shell, -edge); shell = np.maximum(shell, -y)
        r1 = np.maximum(np.minimum(np.abs(np.abs(x) - .055), np.abs(np.abs(z) - .055)) - .0022, np.maximum(side + .002, np.maximum(y - TALL + .002, TALL - .024 - y))); shell = np.minimum(shell, r1)      # ribs under the seat
        if hole:
            shell = smax(shell, -(np.hypot(np.maximum(np.abs(x) - .022, 0), z) - .0135), .004)
        return shell
    return mould(f, (-.215, -.004, -.215), (.215, TALL + .008, .215), .0026, tris)


def armchair(tris=17000, step=.0034):
    """One piece of plastic: arched back with fanned slats that runs on into the arms and down the front legs."""
    m = lambda q: [(-x, y, z) for x, y, z in q[::-1]]
    half = [(0, .820, -.300), (.075, .812, -.297), (.150, .780, -.283), (.205, .728, -.255), (.240, .672, -.200), (.258, .640, -.110), (.264, .632, .00), (.262, .626, .105), (.258, .600, .172)]
    rail = path(m(half[1:]) + half, 150); n = len(rail); s = np.abs(np.linspace(-1, 1, n)); out = A([0, 0, 1.])
    # the way the rail's flat side looks: forward at the top of the back, upwards along the arms
    k = ease(s, .28, .62)[:, None]; up = (1 - k) * A([0, .22, 1.]) + k * A([0, 1, .08]) + k * (1 - k) * 1.0 * np.stack([-np.sign(np.linspace(-1, 1, n)), 0 * s, 0 * s], 1)
    wide = .023 + .006 * ease(s, .5, .8); seat = lambda x, z: .428 + .016 * ease(z, .10, .23) * 0 + .016 * (np.abs(x) / .22) ** 2.4 - .020 * ease(-z, -.16, .16) + .010 * ease(-z, .12, .24) - .030 * ease(z, .200, .245)
    legs = []
    for e in (-1, 1):
        legs.append((path([(e * .258, .612, .168), (e * .258, .52, .186), (e * .258, .30, .204), (e * .264, .006, .226)], 60), (e * .45, 0, 1.), np.interp(np.linspace(0, 1, 60), [0, .3, 1], [.030, .034, .022]), e))
        legs.append((path([(e * .205, .425, -.150), (e * .214, .28, -.190), (e * .228, .006, -.262)], 50), (e * .55, 0, -1.), np.interp(np.linspace(0, 1, 50), [0, .3, 1], [.040, .036, .022]), e))
    slats = []
    for i, x in enumerate(np.linspace(-.118, .118, 7)):
        t = x * 1.22; y = np.interp(abs(t), [0, .075, .150], [.812, .804, .772]); slats.append((path([(x * .92, .425, -.190), (x * .98, .55, -.232), (x * 1.10, .69, -.264), (t, y, -.295 + abs(t) * .06)], 50), (0, .22, 1.), .0118))

    def f(p):
        x, y, z = (p[..., i] for i in range(3)); d = strip(p, rail, up, wide, .0095, .008)
        for c, u, w, e in legs:                                                              # angled legs: two flat faces with a fold between them
            d = smin(d, strip(p, c, u, w, .0065, .005), .014); d = smin(d, strip(p, c + A([e * .012, 0, 0]) * 0, (e * 1., 0, 0), w * .62, .0060, .005), .010)
        for c, u, w in slats:
            d = smin(d, strip(p, c, u, w, .0055, .0045), .010)
        h = seat(x, z); hw = .222 + .012 * ease(z, -.1, .2); zb = -.205 + .55 * np.maximum(np.abs(x) - .10, 0) ** 1.5; plan = smax(smax(np.abs(x) - hw, z - .238, .06), zb - z, .05)
        pan = smax(np.abs(y - h) - .0050 , plan, .006); rim = np.maximum(np.maximum(np.abs(plan + .004) - .004, y - h - .003), h - .034 - y); pan = smin(pan, rim, .006)
        for i in range(-3, 4):
            sx = x - i * .040 * (1 + .30 * (z + .05)); slot = np.hypot(sx, np.maximum(np.abs(z - (.012 if abs(i) < 3 else -.005)) - (.088 - .006 * abs(i)), 0)) - .0052; pan = smax(pan, -slot, .003)
        web = np.maximum(np.maximum(np.minimum(np.abs(x), np.minimum(np.abs(np.abs(x) - .10), np.abs(z - .13))) - .002, plan + .01), np.maximum(y - h, h - .020 - y))
        for i in range(-3, 4):
            sx = x - i * .040 * (1 + .30 * (z + .05)); web = np.maximum(web, -(np.hypot(sx, np.maximum(np.abs(z - .012) - .09, 0)) - .009))
        d = smin(d, np.minimum(pan, web), .010)
        side = [strip(p, path([(e * .226, .418, .190), (e * .222, .412, 0), (e * .206, .418, -.165)], 40), (e, 0, 0.), .021, .005, .004) for e in (-1, 1)]; d = smin(smin(d, side[0], .01), side[1], .01)
        return np.maximum(d, -y)
    return mould(f, (-.31, -.006, -.325), (.31, .845, .262), step, tris)


def grip(n=768):
    """The raised lattice on a stool's seat."""
    y, x = np.mgrid[:n, :n] / n - .5; x, y = x * .30, y * .30; e = np.maximum(np.abs(x), np.abs(y)); r = np.hypot(np.maximum(np.abs(x) - .085, 0), np.maximum(np.abs(y) - .085, 0)); on = (r < .024) & (e < .109)
    a, b = ((x + y) * 58) % 1, ((x - y) * 58) % 1; d = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)); lit = np.where(d < .10, -.20, .0) + np.where((d >= .10) & (d < .19), .10, 0); rim = np.exp(-((r - .024) / .0016) ** 2) * (e < .113) * -.16
    return image((38, 104, 178), np.where(on, lit, 0) + rim + noise(n, (60, .03), (1, .012), seed=4))


def flat_top(H, skin, at=(0, 0, 0), turn=None):
    v, f, cn, fn = skin; top = (fn[:, 1] > .85) & (v[f][:, :, 1].min(1) > TALL - .012); pour(H, "Blue", skin, .6, at=at, turn=turn, keep=~top); pour(H, "Seat", (v + [.15, 0, .15], f, cn, fn), .30, at=A(at) - (A([.15, 0, .15]) if turn is None else A(turn) @ [.15, 0, .15]), turn=turn, keep=top)


def colours(H):
    H.M("Red", image=scuffed((186, 44, 38), 2), rough=.38, coat=.12); H.M("Blue", image=scuffed((38, 104, 178), 3), rough=.38, coat=.12); H.M("Seat", image=grip(), rough=.42, coat=.1); H.M("Rattan", image=woven(), rough=.62)


def kursi(out):
    H = Thing(); colours(H); pour(H, "Red", armchair(), .8)
    H.save(out, dict(name="kursi-plastik", kind="furniture", size=[.58, .83, .56], blocks=[[-.27, .27, -.28, .23, .5]], seats=[[0, -.02, .03]], stand=[.75, 0, .5]), .25)


def bakso(out):
    H = Thing(); colours(H); flat_top(H, stool(True))
    H.save(out, dict(name="bangku-bakso", kind="furniture", size=[.41, .46, .41], blocks=[[-.18, .18, -.18, .18, .47]], seats=[[0, .005, 0]], stand=[.65, 0, .45]), .2)


def anyam(out):
    H = Thing(); colours(H); pour(H, "Rattan", stool(False), .20)
    H.save(out, dict(name="bangku-anyaman", kind="furniture", size=[.41, .46, .41], blocks=[[-.18, .18, -.18, .18, .47]], seats=[[0, .005, 0]], stand=[.65, 0, .45]), .2)


def tumpukan(out):
    """After closing time: stools in one stack, chairs in the next."""
    H = Thing(); colours(H)
    a, b = stool(True, 3600), armchair(5200); r = np.random.default_rng(2)
    for i in range(6):
        t = r.normal(0, .012); flat_top(H, a, at=(-.36 + r.normal(0, .002), i * .052, r.normal(0, .002)), turn=[[np.cos(t), 0, np.sin(t)], [0, 1, 0], [-np.sin(t), 0, np.cos(t)]])
    for i in range(5):
        pour(H, "Red", b, .8, at=(.32, i * .066, i * .022 - .03))
    H.save(out, dict(name="tumpukan-kursi", kind="furniture", size=[1.2, 1.12, .66], blocks=[[-.56, -.16, -.2, .2, .75], [.04, .60, -.32, .28, 1.1]], stand=[0, 0, .9]), .25)


ALL = {"kursi-plastik": kursi, "bangku-bakso": bakso, "bangku-anyaman": anyam, "tumpukan-kursi": tumpukan}
if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](f"{sys.argv[1]}/{n}.glb")
