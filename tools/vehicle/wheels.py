"""Wheels, brakes, springs and other round parts shared by the vehicles."""
import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from shape import Mesh, box, lathe, line, normals, plate, tube, unit


def tyre(c, r, width, rim, tread="street", seg=100, crown=.5):
    """Tyre around `c` with cut or knobbly tread. rim: radius where it meets the wheel."""
    h = width / 2
    n = 24
    a = np.linspace(-1, 1, n + 1)                               # across the tread, shoulder to shoulder
    drop = (r - rim) * crown
    across = np.sin(a * np.pi / 2) if crown > .3 else np.sign(a) * (1 - (1 - np.abs(a)) ** 1.4)
    rad = r - drop * (1 - np.sqrt(np.clip(1 - np.abs(a) ** (2.2 if crown > .3 else 6), 0, 1)))
    th = np.linspace(0, 2 * np.pi, seg * 2, endpoint=False)
    A, TH = np.meshgrid(a, th, indexing="xy")
    depth = np.zeros_like(A)
    if tread == "street":                                       # sweeping grooves
        for s in (1, -1):
            x = (TH / (2 * np.pi) * 26 + s * A * 1.6 + (.5 if s < 0 else 0)) % 1
            depth += (np.abs(x - .5) < .06) * ((s * A > .10) & (s * A < .85))
        depth *= .022 * r
    elif tread == "car":
        depth += np.isin(np.round((A + 1) * n / 2).astype(int), (7, 10, 14, 17)) * .03 * r
        depth += ((TH / (2 * np.pi) * 60 + .4 * np.abs(A)) % 1 < .18) * (np.abs(A) > .55) * .02 * r
    elif tread == "knobbly":
        row = np.floor((A + 1) / 2 * 5 - 1e-6); u = ((A + 1) / 2 * 5) % 1
        v = (TH / (2 * np.pi) * 34 + .5 * (row % 2)) % 1
        depth += (1 - ((u > .16) & (u < .84) & (v > .22) & (v < .78))) * .055 * r * (np.abs(A) < .999)
    R = rad[None] - depth
    p = np.stack([c[0] + R * np.cos(TH), c[1] + R * np.sin(TH), c[2] + np.broadcast_to(across * h, R.shape)], -1).reshape(-1, 3)
    m, k = R.shape
    i, j = (q.ravel() for q in np.meshgrid(np.arange(m), np.arange(k - 1), indexing="ij")); e = (i + 1) % m
    t = np.vstack([np.stack([i * k + j, e * k + j, e * k + j + 1], 1), np.stack([i * k + j, e * k + j + 1, i * k + j + 1], 1)])
    mesh = Mesh(p, t)
    if (mesh.n[:, :2] * (p[:, :2] - c[:2])).sum() < 0:
        mesh = Mesh(p, t[:, ::-1])
    s0 = rad[0]
    side = [(h, s0), (h * 1.05, rim + (s0 - rim) * .75), (h * 1.04, rim + (s0 - rim) * .45), (h * .92, rim + (s0 - rim) * .12), (h * .82, rim), (h * .6, rim - .01 * r)]
    return mesh + lathe(side, c, seg=72, sharp=60) + lathe([(-a, b) for a, b in side][::-1], c, seg=72, sharp=60)


def rim_ring(c, r, width, deep):
    """The rim: outer radius r, `deep` towards the hub."""
    h = width / 2
    return lathe([(h, r), (h, r * .985), (h * .86, r - deep * .55), (h * .7, r - deep), (-h * .7, r - deep), (-h * .86, r - deep * .55), (-h, r * .985), (-h, r)], c, seg=72, sharp=40)


def disc_brake(c, r, w, thick=4, inner=.62, holes=16, bolts=5):
    """Drilled brake disc with its carrier."""
    ring = Point(0, 0).buffer(r, 32).difference(Point(0, 0).buffer(r * inner, 32))
    dots = [Point(r * q * np.cos(a), r * q * np.sin(a)).buffer(r * .035, 3) for q, o in ((.72, 0), (.81, .5), (.90, .25))
            for a in (np.arange(holes) + o) * 2 * np.pi / holes]
    ring = ring.difference(unary_union(dots))
    put = lambda s: affinity.translate(s, c[0], c[1])
    m = plate(put(ring), w - thick / 2, w + thick / 2)
    arms = [affinity.rotate(Polygon([(r * .2, -r * .09), (r * .68, -r * .05), (r * .68, r * .05), (r * .2, r * .09)]), a * 360 / bolts, origin=(0, 0)) for a in range(bolts)]
    carrier = unary_union(arms + [Point(0, 0).buffer(r * .34, 12)])
    return m, plate(put(carrier), w - thick * .8, w + thick * .8)


def spring(a, b, r, turns=8, wire=4):
    """Coil spring from a to b."""
    a, b = np.array(a, float), np.array(b, float)
    ax = unit(b - a); x = unit(np.cross(ax, [0, 0, 1])); y = np.cross(ax, x)
    t = np.linspace(0, 1, turns * 10)
    q = t * turns * 2 * np.pi
    return tube(a + np.outer(t, b - a) + r * (np.outer(np.cos(q), x) + np.outer(np.sin(q), y)), wire, 6, smooth_=False)


def rod(a, b, r, seg=20, bevel=.12):
    """A cylinder between two points with softened ends."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a); e = min(r * bevel, L / 4)
    return lathe([(0, 0), (0, r - e), (e, r), (L - e, r), (L, r - e), (L, 0)], a, b - a, seg, sharp=50)


def bolt(c, r, out, h=None):
    """Hexagon-socket screw head."""
    h = h or r * .7
    return lathe([(0, r), (h * .7, r), (h, r * .8), (h, r * .42), (h * .4, r * .38), (h * .4, 0)], c, out, 14, sharp=40)


def cables(*paths, r=3):
    m = [tube(p, r, 7) for p in paths]
    out = m[0]
    for o in m[1:]:
        out = out + o
    return out


def cast(c, r, width, n=5, hub=34, twin=0):
    """Cast wheel: rim of outer radius r, hub and n spokes. twin: gap between paired spokes at the rim."""
    c = np.array(c, float)
    out = rim_ring(c, r, width * .84, 26) + lathe([(-width * .5, 0), (-width * .5, hub * .7), (-width * .3, hub), (width * .3, hub), (width * .5, hub * .7), (width * .5, 0)], c, seg=32)
    for i in range(n):
        a = i * 2 * np.pi / n + .3
        d = np.array([np.cos(a), np.sin(a), 0]); side = np.array([-d[1], d[0], 0])
        for s in (1, -1) if twin else (0,):
            out = out + tube([c + d * hub * .8, c + d * r * .5 + side * s * twin * .4, c + d * (r - 18) + side * s * twin], [r * .085, r * .06, r * .075], 10, 1.5, up=(0, 0, 1))
    return out


def spokes(c, hub, r, n=32, wide=27, wire=2):
    """Crossed wire spokes from both sides of a hub to the middle of the rim."""
    c = np.array(c, float); out = None
    for i in range(n):
        a = 2 * np.pi * i / n; s = 1 if i % 2 else -1; b = a + (.5 if (i // 2) % 2 else -.5); m = (a + b) / 2
        t = tube([c + [hub * np.cos(a), hub * np.sin(a), s * wide], c + [r * np.cos(m), r * np.sin(m), s * 4]], wire, 5, cap=False)
        out = t if out is None else out + t
    return out


def grip(a, b, r=19):
    """Ribbed rubber grip from a to b."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = int(L / 9) - 3
    return lathe([(0, r * .55), (0, r * 1.2), (6, r * 1.25)] + [q for i in range(n) for q in ((11 + i * 9, r), (15 + i * 9, r), (16 + i * 9, r * .88), (19 + i * 9, r * .88))] + [(L - 8, r), (L - 4, r * 1.2), (L, r * 1.1), (L + 1, r * .4)], a, b - a, 20, 20)


def lever(a, b, r=7):
    """Brake or clutch lever: from its joint a, forward and along the grip, to the ball at b."""
    a, b = np.array(a, float), np.array(b, float)
    return tube([a, a + (b - a) * [-.2, .4, .25] + [-22, 3, 0], a + (b - a) * [.35, .7, .7] + [-12, 0, 0], b], [r, r, r * .85, r * .7], 10, .6, up=(0, 1, 0)) + rod(b - [0, 0, 5], b + [0, 0, 5], r * 1.3)
