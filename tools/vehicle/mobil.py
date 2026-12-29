"""Cars of the town, all built the same way from a few lines: a side outline, half-widths, belt, doors and lamps.
mobil.py out-folder [name...]   Pixels of a left view, 470 to the metre; the driver always sits at the same place."""
import sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
import shapely
from shape import box, curve, cut, lathe, line, mapped, panel, plate, poly, rim, solid, tube, turned
from car import Car, Skin, number_plate, sym
from wheels import rod

A = np.array
WHITE, SILVER, BROWN, BLUE, RED, MINT, GREEN = (.80, .80, .78), (.46, .48, .50), (.115, .085, .068), (.015, .11, .42), (.46, .008, .012), (.36, .68, .52), (.035, .075, .035)
NAMES = {}
halus = lambda g, r=10: g.buffer(-r).buffer(2 * r).buffer(-r)
bagi = lambda n, w=.07, r=(.24, .92), twist=0: [([(k * 360 / n - 90, r[0]), (k * 360 / n - 90 + twist, r[1])], w, w * 1.15) for k in range(n)]
kembar = lambda n, d=7, w=.055: [([(k * 360 / n - 90 + s * d * .4, .24), (k * 360 / n - 90 + s * d, .92)], w, w * 1.1) for k in range(n) for s in (1, -1)]


def mobil(out, name, plat, cat, depan, atas, belakang, bawah, FW, RW, R, W, tw, sabuk, d0, b, pintu, lampu, ekor, kisi, vb=380, sill=746, T=None, kabut=(), garis=(), plat_v=(680, 654), jok=(1420,), lipat=(), ruji=None, velg=None, hitam=False, atap=None, rel=False, spoiler=True, kaca3=None, emblem=(540, 500), gate=(258, 563, 372), rem=True, extra=None, pendek=False, bak=None, arch=30, tutup_isi=(), kap=1., jok_warna=(.10, .095, .09), spion=(640, 385), sabuk_dalam=0, bow=(215, 90, 372, 3.0)):
    hull = np.vstack([line(depan, 8)[:-1], line(atas, 8)[:-1], line(belakang, 8), bawah]); T = T or min(p[1] for p in atas); xr = max(p[0] for p in belakang); x0 = min(p[0] for p in depan); cu, cv = atas[0]
    prof = [(800, W - 22), (740, W - 5), (640, W), (540, W - 1), (vb + 90, W - 9), (vb + 35, W - 28)]; naik = [(vb, W - 47), (vb - (vb - T) * .32, W - 47 - (W - 47 - tw) * .27), (vb - (vb - T) * .76, W - 47 - (W - 47 - tw) * .70), (T, tw)]
    Wv = lambda v: float(np.interp(v, [q[0] for q in sorted(prof + naik)], [q[1] for q in sorted(prof + naik)])); L = xr - x0
    wide = [(u, v, w + d) for u, d in ((x0, -40), (x0 + 240, -4), (x0 + 520, 0), (900, 2), (xr - 420, 0), (xr - 200, -4), (xr, -26)) for v, w in prof] + [(u, v, w + d) for u, d in ((cu - 20, 0), (700, 0), (1100, 2), (max(1300, xr - 380), -6), (xr - 90, -22)) for v, w in naik]
    ring = lambda c, r: LineString([(c[0] + r * np.cos(a), c[1] + r * np.sin(a)) for a in np.linspace(np.pi, 2 * np.pi, 30)])
    sk = Skin(hull, wide, bow, (14, 250), lambda p: np.interp(p[:, 1], [150, 380, 520, 700, 760], [34, 40, 44, 34, 24]), folds=[(line(g, 8), h, r) for g, h, r in lipat] + [(ring(c, R + 34), 7, 34) for c in (FW, RW)])
    C = Car(.00213, (FW[0] + RW[0]) / 2, 885, cat, sk, (FW, RW), R, seat=jok_warna); B, add = C.B, C.B.add; B.material("Plate", image=number_plate(plat), rough=.5); C.kap = kap
    if velg:
        B.material("Alloy", velg, .35, .7, coat=.5)
    B.material("Clad", (.030, .031, .033), .7); H = poly(hull); (bx1, by1), (bx2, by2) = sabuk; at = lambda u: by1 + (by2 - by1) * (u - bx1) / (bx2 - bx1); langit = lambda up: Polygon([(-500, -300), (3000, -300), (3000, at(3000) - up), (-500, at(-500) - up)])
    ujung = kaca3 if kaca3 else xr
    kabin = box2(cu, -300, ujung, 900); zone = halus(H.buffer(-47).intersection(langit(0)).intersection(kabin), 9); kaca = halus(H.buffer(-61).intersection(langit(13)).intersection(kabin), 13); tiang = lambda e: LineString([(b + 16 + e, 60), (b - 16 + e, 800)])
    kiri = Polygon([(-500, 40), (b + 17, 40), (b - 17, 820), (-500, 820)]); badan = H.buffer(-44); lengkung = lambda c, k: Point(c).buffer(R + k, 32); lis = None
    if hitam:                                                        # black mouldings round the wheels and along the sill
        lis = unary_union([lengkung(FW, 64), lengkung(RW, 64), box2(FW[0], sill - 42, RW[0], 900)])
    muka = Polygon([(d0 + 14, -100), (d0 + 14, at(d0) + 20), (d0, 560), (d0 + 4, sill - 60), (d0 + 40, sill), (b + 40, sill), (b + 40, -100)]); fd = badan.intersection(muka).intersection(kiri).difference(lengkung(FW, 40)); fd = halus(fd, 10); pint = [("DoorF", fd, (d0 + 4, 520))]
    if pintu:
        blk = Polygon([(b - 40, -100), (pintu[0][0], -100), *pintu, (pintu[-1][0], sill), (b - 40, sill)]); rd = halus(badan.intersection(blk).difference(kiri.buffer(4.5)).difference(lengkung(RW, 40)), 10); pint.append(("DoorR", rd, (b + 4, 520)))
    if lis is not None:
        pint = [(n, poly(o.difference(lis.buffer(3))), h) for n, o, h in pint]
    rest = C.rest; semua = unary_union([o for _, o, _ in pint])
    for s, e in ((1, "L"), (-1, "R")):
        if lis is not None:
            a, rest = cut(rest, lis, "side", s); _, a = cut(a, unary_union([lengkung(c, arch) for c in (FW, RW)]), "side", s); C.sheet("Body", a.grow(.6), "Clad", None, 12)
        for n, o, hinge in pint:
            n += e; B.node(n, (*hinge, s * (sk.side(A([hinge]))[0] - 14)), "Body", extras=dict(openAngle=round(-s * 1.1, 2))); whole, rest = cut(rest, o, "side", s); door, _ = cut(whole, o.buffer(-2.2), "side", s)
            z = o.intersection(zone); g = kaca.intersection(o.buffer(-12)); g = halus(poly(g), 9); door = C.window(n, door, z, g, s); u = o.bounds[2] - 82 if n[4] == "F" else min(o.bounds[2] - 90, RW[0] - 120); door = C.handle(n, door, (u, at(u) + 66), s); C.sheet(n, door, deep=22)
        if kaca3:                                                    # the fixed side window behind the doors
            q = zone.difference(semua.buffer(9)); q = [p for p in getattr(q, "geoms", [q]) if p.area > 6000 and p.centroid.x > b]
            if q:
                q = max(q, key=lambda p: p.area); g = halus(poly(kaca.intersection(q.buffer(-15))), 8); rest = C.window("Body", rest, q, g, s)
        t, rest = cut(rest, zone, "side", s, .45); add("Body", "Black", t.grow(1))
        for c in (FW, RW):
            k = R + arch; _, rest = cut(rest, Point(c).buffer(k, 24).union(Polygon([(c[0] - k, c[1]), (c[0] + k, c[1]), (c[0] + k - 9, 900), (c[0] - k + 9, 900)])), "side", s); k -= 3; _, rest = cut(rest, Polygon([(c[0] - k, s * 150), (c[0] + k, s * 150), (c[0] + k, s * 500), (c[0] - k, s * 500)]), "top", 1, .8)
    C.rest = rest; fore, aft = lambda p: p[:, 0] < x0 + 460, lambda p: p[:, 0] > xr - 230
    # lamps
    for o, lensa in lampu:
        a = C.lamp(curve(o, 6), C.nose, fore); add("Body", "Lens", a); add("Body", "Housing", a.grow(-20)); g = poly(curve(o, 6)); y = g.centroid.y; g = g.buffer(-11).difference(g.buffer(-20)).intersection(box2(-999, y, 3000, 2000)); g = g if not hasattr(g, "geoms") else max(g.geoms, key=lambda q: q.area); c, _ = cut(a, g, C.nose, fore); add("Body", "Lamp", c.grow(-5))
        for w, v, r in lensa:
            u = sk.front(A([[w, v]]))[0]
            for s in (1, -1):
                add("Body", "Chrome", lathe([(2, r), (-3, r), (10, r * .72)], (u + 8, v, s * w), (-1, 0, 0), 24)); add("Body", "Lamp", lathe([(-2, r * .8), (4, r * .55), (6, 0)], (u + 8, v, s * w), (-1, 0, 0), 24))
    gw, gb, wb = gate; t = T + 64; ga, gm = Wv(t + 14) - 12, Wv(vb - (vb - T) * .3) - 18; pinggir = poly(curve(sym([(0, t), (ga * .6, t + 2), (ga, t + 14), (gm, vb - (vb - T) * .3), (gm + 4, wb), (gw + 10, wb + 50), (gw, gb - 40), (gw - 34, gb), (0, gb + 3)]), 8)) if gate else None
    for o, terang in ekor:
        a = C.lamp(curve(o, 6), C.tail, aft); bagian = cut(a, pinggir, "front", 1) if not bak else (None, a)
        for m, node in zip(bagian, ("Tailgate", "Body")):
            if m is None or not len(m.t):
                continue
            if terang:
                c, m = cut(m, halus(Polygon(terang), 8), C.tail); add(node, "Lamp", c.grow(2))
            add(node, "Red", m.grow(3), rim(m.grow(3), 14))
    rest = C.rest; F = "front"; P2 = lambda p: p[:, [2, 1]]
    # grilles, fog lamps, strips
    for o, isi, deep in kisi:
        o = halus(poly(sym(o)), 14 if isi != "tajam" else 5); a, rest = cut(rest, o, F, -1); add("Body", "Dark", a.grow(-deep)); add("Body", "Black", rim(a, deep)); y0, y1 = o.bounds[1], o.bounds[3]
        for v in np.arange(y0 + 13, y1 - 5, 19 if isi != "jala" else 15):
            g = LineString([(-500, v), (500, v)]).intersection(o.buffer(-4))
            if g.length > 40:
                q = g.bounds; C.strip("Body", "Chrome" if isi == "krom" else "Black", F, [(q[0], v), (0, v), (q[2], v)], 5.5 if isi in ("krom", "palang") else 4, -10, .6)
        if isi in ("jala", "tajam"):
            for w in np.arange(-312, 313, 24):
                g = LineString([(w, 0), (w, 900)]).intersection(o.buffer(-4))
                if g.length > 10:
                    q = g.bounds; C.strip("Body", "Black", F, [(w, q[1]), (w, q[3])], 3, -13)
    for o, w, v, r in kabut:
        for s in (1, -1):
            a, rest = cut(rest, poly(curve([(x * s, y) for x, y in o], 6)), F, -1); add("Body", "Black", a.grow(-14), rim(a, 14)); u = sk.front(A([[w - r, v]]))[0] + 9; add("Body", "Chrome", lathe([(0, r + 5), (6, r + 5), (6, r)], (u, v, s * w), (-1, 0, 0), 28)); add("Body", "Lamp", lathe([(2, r), (5, r * .6), (6, 0)], (u, v, s * w), (-1, 0, 0), 28))
    for mat, where, pts, r, lift in garis:
        node = "Tailgate" if where == "back" and not bak else "Body"; q = A(pts, float); full = q[0][0] == 0
        for s in ((1,) if full else (1, -1)):
            z = np.vstack([(q * [-1, 1])[:0:-1], q]) if full else q * [s, 1] if where != "side" else q; C.strip(node, mat, where, z, r, lift, .8, both=where == "side") if not (where == "side" and s < 0) else None
    lambang(C, 0, emblem[0], F)
    for v, F_ in ((plat_v[0], True), (plat_v[1], False)):
        u = (sk.front if F_ else sk.back)(A([[0., v]]))[0]; s = 1 if F_ else -1; q = Polygon([(-112, v - 34), (112, v - 34), (112, v + 34), (-112, v + 34)]); node = "Body" if F_ or bak or v > gb - 20 else "Tailgate"; add(node, "Plate", mapped(plate(q, u + s * 5, u - s * 8, F), F, (-112 * s, v - 34, 112 * s, v + 34))); add(node, "Black", box((u + s * 3, v, 0), (13, 80, 238), 4))
    # windscreen, tailgate, bonnet, bumper joints
    ws = [(0, T + 41), (tw * .55, T + 43)] + [(Wv(v) * .93 - 5, v) for v in np.linspace(T + 54, cv - 12, 4)] + [(Wv(cv - 12) * .90 - 8, cv - 2), (150, cv - 3), (0, cv - 5)]; rest = C.pane("Body", rest, curve(sym(ws), 8), P2, lambda p: (p[:, 0] > cu - 24) & (p[:, 0] < 900) & (p[:, 1] < cv + 6), 12)
    if not bak:
        B.node("Tailgate", (belakang[0][0] + 2, T + 45, 0), "Body", extras=dict(openAngle=1.25)); whole, rest = cut(rest, pinggir, P2, lambda p: p[:, 0] > belakang[0][0] - 190); g, _ = cut(whole, pinggir.buffer(-2.4), F, 1)
        g = C.pane("Tailgate", g, curve(sym([(0, t + 14), (ga * .55, t + 16), (ga - 14, t + 28), (gm - 12, vb - (vb - T) * .3), (gm - 14, wb - 22), (gm * .55, wb - 3), (0, wb)]), 8), F, 1, 12); C.sheet("Tailgate", g, deep=18); lambang(C, 0, emblem[1], "back", "Tailgate")
        if spoiler:
            u0 = belakang[0][0] - 26; k = ga - 6; sp = curve([(u0, 0), (u0 + 3, k * .5), (u0 + 14, k * .84), (u0 + 46, k * .88), (u0 + 68, k * .76), (u0 + 82, k * .4), (u0 + 84, 0), (u0 + 82, -k * .4), (u0 + 68, -k * .76), (u0 + 46, -k * .88), (u0 + 14, -k * .84), (u0 + 3, -k * .5)], 8); y = T + 36; add("Tailgate", "Black" if atap else "Paint", panel(sp, lambda q: y + (q[:, 0] - u0) * .13 + 20 * (q[:, 1] / 250) ** 2, 26, 12, 9, plane="top", both=False)); add("Tailgate", "Red", box((u0 + 82, y + 22, 0), (10, 13, 170), 4))
        C.strip("Tailgate", "Black", "back", [(20, wb + 18), (0, wb - 16), (-60, wb - 28), (-155, wb - 30)], [9, 9, 6, 4], 12, .8)
    top = lambda p: p[:, [0, 2]]; hb = (x0 + 110, cu + 28)
    rest = C.seams(rest, "Body", top, lambda p: p[:, 1] < vb + 75, *[line([(hb[0], s * W * .66), (hb[0] + (cu - hb[0]) * .4, s * W * .76), (cu - 24, s * W * .78)], 8) for s in (1, -1)])
    if atap:                                                        # a black roof
        q = halus(box2(cu + 330, -(tw + 22), belakang[0][0] + 30, tw + 22), 20); a, rest = cut(rest, q, top, lambda p: p[:, 1] < T + 58); C.sheet("Body", a.grow(1), "Black", None, 6)
    else:
        rest = C.seams(rest, "Body", top, lambda p: p[:, 1] < T + 60, *[line([(830, s * (tw + 26)), (1000, s * (tw + 14)), (max(1200, belakang[0][0] - 180), s * (tw + 2)), (belakang[0][0] - 20, s * (tw - 12))], 10) for s in (1, -1)])
    if rel:
        for s in (1, -1):
            u = np.linspace(840, belakang[0][0] - 70, 7); q = np.stack([u, np.full(7, s * (tw + 4))], 1); y = sk.top(q); add("Body", "Clad" if rel == "hitam" else "Housing", tube([(q[0][0] - 26, y[0] + 4, q[0][1])] + [(a, yy - 26, w) for (a, w), yy in zip(q, y)] + [(q[-1][0] + 26, y[-1] + 4, q[-1][1])], 9, 8, .7)); [add("Body", "Clad", box((a, yy - 12, w), (34, 26, 15), 4)) for (a, w), yy in zip(q[1::2], y[1::2])]
    for s in (1, -1):
        rest = C.seams(rest, "Body", "side", s, line([(x0 + 165, 520), (x0 + 215, 560), (FW[0] - R - 6, 590)], 8), line([(xr - 74, gb - 90), (xr - 112, gb - 30), (RW[0] + R - 6, gb + 24)], 8), width=2.6)
        if rem:
            a, rest = cut(rest, Polygon([(s * (W - 130), 712), (s * (W - 48), 706), (s * (W - 58), 722), (s * (W - 132), 727)]), F, 1); add("Body", "Red", a.grow(1))
    if bak:
        rest = bak(C, rest, Wv, T, xr)
    C.sheet("Body", rest, deep=18); w = Wv(cv - 20) * .9
    C.strip("Body", "Black", F, [(-30, cv - 2), (60, cv - 11), (w * .55, cv - 22)], [6, 5, 3], 8); C.strip("Body", "Black", F, [(150, cv - 2), (w * .75, cv - 4), (w, cv - 12)], [6, 5, 3], 8)
    if not bak:
        u = belakang[0][0] - 130; y = sk.top(A([[u, 0.]]))[0]; add("Body", "Black", solid(curve([(u - 24, y + 6), (u + 10, y - 16), (u + 34, y - 20), (u + 38, y + 6)], 5), 8, 6, 8))
    mu, mv = spion; w = Wv(mv + 20); C.mirrors([(w + 6, mv), (w + 10, mv - 42), (w + 34, mv - 54), (w + 72, mv - 50), (w + 92, mv - 30), (w + 90, mv - 4), (w + 68, mv + 12), (w + 22, mv + 14)], mu, [(mu + 24, mv + 8, w + 26), (mu + 28, mv + 26, w), (mu + 28, mv + 30, w - 24)], mat="Black" if hitam or atap else "Paint")
    # underneath and inside
    m, l = (FW[0] + RW[0]) / 2, RW[0] - FW[0] - 2 * R - 90; add("Body", "Dark", box((m, 780, 0), (l, 16, 2 * W - 90)), box(((x0 + 90 + FW[0] + 170) / 2, 700, 0), (FW[0] + 80 - x0, 150, 2 * W - 420)), box((RW[0] + 40, 726, 0), (300, 80, 2 * W - 450)), *[rod((c[0], c[1], -W + 60), (c[0], c[1], W - 60), 14) for c in (FW, RW)])
    add("Body", "Trim", box((m, 762, 0), (l + 40, 20, 2 * W - 96)), box((565, 600, 0), (20, 330, 2 * W - 130)), box((980, 742, 0), (560, 50, 80), 14)); grips = C.cockpit(half=min(318, W - 74)); k = min(172, W - 220); C.seat(985, 610, k, 98); pen = [(985, 600, k)]
    if not bak:
        add("Body", "Trim", box(((RW[0] + xr) / 2 - 90, 640, 0), (xr - RW[0], 18, 2 * W - 260)))
    for i, u in enumerate(jok):
        last = i > 0; C.seat(u, 600 - 14 * i, 0, min(285, W - 108) - 70 * last, .28, 220, both=False, long=190, head=False); q = 160 - 55 * last; pen += [(u, 590 - 14 * i, q), (u, 590 - 14 * i, -q)]
        for w in (q, -q):
            v = 338 - 14 * i; add("Body", "Seat", solid(curve([(u + 52, v + 22), (u + 58, v - 36), (u + 80, v - 42), (u + 96, v - 26), (u + 90, v + 26)], 6), 52, 14, 14).move((0, 0, w)))
    add("Body", "Black", box((790, T + 88, 0), (12, 34, 104), 6), rod((788, T + 74, 0), (800, T + 44, 0), 5))
    if extra:
        extra(C, sk, Wv)
    C.make_wheels(W - 70, 104 if not hitam else 112, ruji or kembar(5), R + arch - 4); C.save(f"{out}/{name}.glb", dict(kind="car", seat=(985, 600, -k), passengers=pen, grips=grips, lights=[(x0 + 60, lampu[0][1][0][1] if lampu[0][1] else 500, W - 120), (x0 + 60, lampu[0][1][0][1] if lampu[0][1] else 500, -W + 120)]))


def box2(x0, y0, x1, y1):
    return Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def lambang(C, w, v, where, node="Body"):
    """Our own badge: a ring with a small wave."""
    s = 1 if where == "front" else -1; u = (C.skin.front if s > 0 else C.skin.back)(A([[0., v]]))[0] - s * 5; ax = A([-1. * s, 0, 0]); C.B.add(node, "Chrome", lathe([(0, 27), (4, 27), (7, 24), (7, 19), (4, 17)], (u, v, w), ax, 28), box((u - s * 4, v, w), (6, 7, 38), 2), box((u - s * 4, v - 9, w), (6, 6, 24), 2))


def resep(name):
    def deco(fn):
        NAMES[name] = fn; return fn
    return deco


# ----------------------------------------------------------------------------------------------------------------------------------------
@resep("mobil-lcgc")
def _(out, n):
    mobil(out, n, "B 0021 CTY", BLUE, [(66, 745), (56, 690), (56, 625), (74, 588), (82, 524), (100, 484), (160, 444), (240, 412), (330, 391), (474, 372)], [(474, 372), (600, 284), (720, 216), (820, 170), (920, 145), (1040, 132), (1180, 130), (1340, 137), (1480, 150), (1585, 166)], [(1585, 166), (1642, 250), (1700, 350), (1720, 420), (1726, 500), (1744, 560), (1746, 650), (1736, 735), (1712, 772)], [(1640, 792), (580, 797), (200, 792), (92, 782)], (392, 744), (1500, 744), 138, 388, 214, ((500, 428), (1600, 366)), 596, 1096, [(1500, 260), (1502, 400), (1478, 500), (1430, 575)],
          [([(262, 520), (320, 488), (430, 462), (540, 456), (560, 470), (500, 520), (400, 556), (290, 566)], [(286, 520, 26)])], [([(246, 410), (330, 398), (420, 392), (470, 402), (452, 450), (396, 500), (262, 508)], [(272, 440), (340, 436), (346, 474), (276, 478)])],
          [([(0, 510), (150, 508), (196, 520), (190, 556), (120, 566), (0, 568)], "palang", 24), ([(0, 612), (150, 612), (232, 624), (262, 700), (190, 752), (0, 754)], "jala", 30)], kabut=[([(286, 640), (330, 622), (342, 640), (336, 712), (300, 724)], 316, 672, 17)], garis=[("Chrome", "front", [(0, 540), (100, 536), (190, 520)], 6, 4)], lipat=[([(430, 540), (900, 476), (1500, 420), (1640, 408)], 11, 46), ([(660, 712), (1000, 690), (1360, 640)], 8, 45)], ruji=kembar(7, 6, .05), emblem=(538, 486), kaca3=1580)


@resep("mobil-kotak")
def _(out, n):
    mobil(out, n, "B 0118 KTK", WHITE, [(74, 745), (64, 690), (64, 606), (74, 560), (82, 486), (98, 446), (150, 408), (260, 380), (360, 362), (446, 344)], [(446, 344), (540, 246), (620, 166), (700, 120), (800, 102), (1000, 94), (1300, 93), (1520, 98), (1636, 110)], [(1636, 110), (1662, 200), (1684, 330), (1694, 420), (1698, 560), (1712, 600), (1712, 690), (1700, 745), (1676, 774)], [(1600, 792), (580, 797), (200, 792), (96, 782)], (378, 752), (1478, 752), 130, 362, 268, ((480, 396), (1620, 372)), 566, 1040, [(1398, 160), (1420, 400), (1410, 520), (1360, 610)],
          [([(226, 470), (330, 452), (420, 446), (438, 470), (426, 540), (330, 560), (236, 566)], [(268, 508, 32)])], [([(286, 330), (320, 322), (364, 326), (374, 480), (366, 566), (296, 566)], [(302, 474), (360, 474), (360, 512), (302, 512)])],
          [([(0, 470), (150, 470), (184, 478), (180, 556), (0, 560)], "krom", 26), ([(0, 640), (170, 640), (210, 652), (200, 726), (0, 730)], "jala", 26)], kabut=[([(240, 640), (296, 634), (304, 650), (300, 706), (246, 712)], 272, 672, 19)], lipat=[([(300, 520), (900, 486), (1600, 470)], 8, 42), ([(560, 700), (1300, 690)], 7, 40)], ruji=bagi(8, .075), rel=False, emblem=(514, 444), kaca3=1615, vb=356, gate=(262, 606, 366), spion=(612, 372), plat_v=(684, 540), bow=(190, 50, 352, 3.2), spoiler=False)


@resep("mobil-hatchback-merah")
def _(out, n):
    mobil(out, n, "B 0360 URB", RED, [(14, 745), (2, 690), (6, 624), (30, 584), (44, 534), (72, 494), (150, 448), (260, 412), (360, 389), (470, 370)], [(470, 370), (600, 282), (720, 216), (830, 170), (950, 146), (1100, 137), (1280, 143), (1460, 160), (1624, 188)], [(1624, 188), (1720, 276), (1812, 356), (1846, 402), (1854, 480), (1878, 550), (1882, 650), (1870, 740), (1842, 776)], [(1780, 794), (580, 797), (160, 792), (38, 782)], (352, 736), (1578, 736), 150, 398, 214, ((500, 434), (1700, 366)), 586, 1096, [(1560, 260), (1564, 390), (1540, 480), (1490, 560)],
          [([(262, 520), (310, 482), (430, 452), (590, 446), (600, 460), (520, 500), (400, 540), (280, 552)], [(292, 512, 22)])], [([(214, 424), (300, 408), (430, 398), (540, 398), (548, 420), (470, 470), (380, 508), (236, 500)], [(250, 440), (330, 432), (336, 466), (256, 474)])],
          [([(0, 604), (170, 600), (286, 590), (300, 640), (250, 752), (0, 762)], "tajam", 34), ([(0, 524), (150, 522), (214, 528), (180, 552), (0, 560)], "palang", 18)], kabut=[([(318, 640), (352, 610), (364, 640), (356, 730), (306, 744)], 338, 688, 15)], garis=[("Black", "front", [(0, 772), (180, 770), (300, 752)], 9, 5)], lipat=[([(400, 556), (900, 480), (1500, 424), (1780, 410)], 10, 50), ([(640, 728), (1000, 712), (1400, 672)], 7, 50)], ruji=kembar(5, 9, .062), emblem=(536, 470), kaca3=1640, gate=(262, 566, 366), plat_v=(652, 530), velg=(.42, .43, .45))


@resep("mobil-listrik-mini")
def _(out, n):
    def port(C, sk, Wv):                                             # the charging port under its open lid, on the left front wing
        c = (566, 476); u = sk.side(A([c]))[0]; add = C.B.add; add("Body", "Dark", lathe([(-2, 0), (-2, 36), (4, 36), (4, 31)], (c[0], c[1], u), (0, 0, 1), 28)); add("Body", "Lamp", lathe([(4, 31), (6, 33), (4, 36)], (c[0], c[1], u), (0, 0, 1), 28)); [add("Body", "Chrome", lathe([(0, 6), (5, 6), (5, 0)], (c[0] + x, c[1] + y, u), (0, 0, 1), 10)) for x, y in ((-10, -9), (10, -9), (-14, 8), (0, 12), (14, 8))]
    mobil(out, n, "B 0007 EVE", MINT, [(214, 745), (204, 700), (204, 606), (214, 548), (228, 476), (260, 424), (320, 396), (404, 372)], [(404, 372), (490, 272), (576, 186), (650, 144), (760, 124), (950, 115), (1200, 115), (1410, 122), (1512, 134)], [(1512, 134), (1546, 220), (1568, 340), (1576, 440), (1582, 600), (1592, 660), (1586, 740), (1564, 776)], [(1500, 792), (700, 796), (340, 792), (236, 782)], (408, 766), (1352, 766), 119, 366, 262, ((430, 420), (1560, 404)), 588, 1100, None,
          [([(178, 520), (270, 504), (330, 500), (344, 516), (330, 566), (270, 580), (186, 586)], [(224, 546, 24)])], [([(150, 470), (300, 456), (346, 460), (350, 486), (300, 496), (150, 502)], None)], [([(0, 676), (180, 676), (240, 686), (220, 742), (0, 748)], "palang", 22)], garis=[("Lamp", "front", [(0, 474), (150, 474), (262, 468)], 6, 4), ("Black", "front", [(0, 520), (90, 520), (134, 526)], 11, 2), ("Black", "front", [(0, 580), (90, 580), (138, 576)], 11, 2)],
          jok=(1330,), ruji=bagi(4, .13, (.2, .9)) + bagi(4, .05, (.3, .92), 45), emblem=(550, 560), kaca3=1500, vb=372, spion=(560, 384), gate=(256, 606, 384), plat_v=(640, 660), spoiler=False, bow=(170, 60, 352, 3.2), extra=port, jok_warna=(.45, .43, .38), rem=True, atap=None)


@resep("mobil-crossover-retro")
def _(out, n):
    mobil(out, n, "B 0088 RTR", (.02, .15, .36), [(66, 736), (56, 680), (58, 606), (66, 560), (76, 474), (100, 432), (190, 406), (320, 386), (456, 364)], [(456, 364), (560, 280), (660, 206), (750, 162), (880, 142), (1050, 136), (1300, 139), (1480, 150), (1572, 162)], [(1572, 162), (1636, 240), (1700, 330), (1728, 390), (1738, 480), (1756, 560), (1758, 650), (1750, 730), (1724, 762)], [(1640, 776), (580, 780), (200, 776), (90, 766)], (386, 738), (1526, 738), 148, 392, 238, ((470, 420), (1600, 384)), 588, 1090, [(1492, 240), (1510, 400), (1486, 500), (1436, 580)],
          [([(206, 476), (330, 460), (430, 456), (446, 476), (432, 548), (330, 566), (214, 570)], [(258, 516, 34)])], [([(262, 416), (380, 406), (450, 408), (460, 440), (446, 510), (370, 520), (270, 520)], [(296, 446), (366, 444), (366, 484), (298, 486)])],
          [([(0, 478), (150, 478), (174, 486), (170, 554), (150, 560), (0, 562)], "jala", 28), ([(0, 640), (190, 640), (240, 654), (226, 722), (0, 728)], "jala", 28)], kabut=[([(272, 630), (330, 620), (342, 640), (336, 704), (280, 712)], 308, 666, 20)], garis=[("Chrome", "front", [(0, 520), (100, 520), (168, 519)], 6, 4), ("Housing", "front", [(0, 742), (150, 742), (250, 730)], 13, 6)], lipat=[([(300, 470), (900, 456), (1660, 440)], 9, 44)], ruji=bagi(5, .13, (.22, .92)), velg=(.05, .05, .055), hitam=True, atap=True, rel="hitam", emblem=(520, 480), kaca3=1572, gate=(262, 572, 376), plat_v=(690, 556), spion=(618, 384), sill=742)


@resep("mobil-suv")
def _(out, n):
    mobil(out, n, "B 0412 SUV", SILVER, [(-20, 706), (-34, 640), (-34, 564), (-22, 522), (-8, 454), (20, 414), (110, 384), (240, 364), (360, 349), (462, 334)], [(462, 334), (590, 244), (710, 170), (810, 124), (920, 101), (1080, 91), (1300, 89), (1600, 94), (1780, 104), (1868, 116)], [(1868, 116), (1918, 210), (1968, 320), (1986, 380), (1990, 460), (2006, 520), (2010, 620), (2000, 704), (1974, 742)], [(1880, 754), (580, 760), (120, 752), (4, 738)], (322, 722), (1590, 722), 163, 412, 248, ((490, 402), (1860, 366)), 570, 1080, [(1500, 160), (1530, 380), (1516, 480), (1470, 560)],
          [([(240, 478), (330, 446), (470, 426), (640, 424), (650, 438), (560, 476), (420, 508), (262, 520)], [(286, 484, 26)])], [([(196, 392), (300, 380), (440, 374), (560, 374), (566, 398), (480, 440), (330, 470), (208, 472)], [(232, 410), (310, 404), (314, 440), (236, 446)])],
          [([(0, 444), (160, 442), (200, 452), (190, 540), (140, 566), (0, 568)], "krom", 30), ([(0, 612), (190, 612), (262, 624), (240, 694), (0, 700)], "jala", 28)], kabut=[([(300, 590), (350, 570), (368, 590), (360, 670), (310, 684)], 334, 630, 21)], garis=[("Housing", "front", [(0, 722), (180, 720), (290, 704)], 13, 8), ("Chrome", "back", [(0, 480), (120, 480), (230, 470)], 8, 6)], lipat=[([(330, 480), (900, 440), (1500, 410), (1900, 396)], 12, 46), ([(600, 660), (1100, 644), (1440, 600)], 10, 46)], ruji=kembar(6, 7, .06), hitam=True, rel=True, emblem=(492, 440), jok=(1430, 1760), kaca3=1870, vb=348, sill=716, gate=(286, 570, 350), plat_v=(652, 520), spion=(630, 366), bow=(226, 80, 392, 3.0))


@resep("mobil-mpv-besar")
def _(out, n):
    mobil(out, n, "B 0707 MPV", BROWN, [(-62, 740), (-76, 690), (-76, 606), (-60, 556), (-40, 486), (-4, 444), (100, 406), (240, 378), (360, 357), (456, 338)], [(456, 338), (590, 240), (710, 164), (820, 113), (940, 89), (1100, 78), (1350, 76), (1650, 80), (1860, 91), (1966, 106)], [(1966, 106), (2016, 220), (2062, 340), (2078, 420), (2082, 520), (2100, 590), (2102, 680), (2090, 740), (2064, 774)], [(1980, 790), (580, 795), (120, 790), (-40, 778)], (304, 738), (1600, 738), 149, 412, 256, ((490, 414), (1960, 382)), 566, 1086, [(1520, 160), (1552, 380), (1540, 500), (1484, 590)],
          [([(256, 494), (340, 462), (480, 444), (640, 442), (652, 456), (580, 500), (440, 528), (270, 540)], [(300, 504, 25)])], [([(232, 410), (320, 398), (424, 392), (432, 420), (392, 452), (366, 556), (258, 564)], [(276, 480), (346, 478), (340, 512), (278, 514)])],
          [([(0, 458), (180, 456), (222, 470), (200, 640), (170, 652), (0, 654)], "krom", 34), ([(0, 706), (190, 706), (250, 710), (230, 746), (0, 750)], "jala", 24)], kabut=[([(300, 620), (356, 600), (372, 620), (364, 716), (312, 730)], 338, 672, 20)], garis=[("Chrome", "front", [(0, 446), (180, 444), (224, 454)], 8, 5), ("Chrome", "side", [(560, 408), (1100, 396), (1930, 374)], 5, 2), ("Chrome", "back", [(0, 530), (120, 530), (240, 522)], 9, 6)], lipat=[([(300, 520), (900, 478), (1600, 446), (2000, 432)], 12, 48), ([(600, 716), (1200, 700), (1480, 640)], 9, 46)], ruji=kembar(5, 10, .065), emblem=(540, 480), jok=(1440, 1800), kaca3=1962, vb=356, gate=(296, 596, 372), plat_v=(690, 566), spion=(630, 376), rel=False, bow=(226, 70, 392, 3.0), jok_warna=(.30, .24, .17))


@resep("mobil-kabin-ganda")
def _(out, n):
    X1, X2, VB = 1590, 2330, 366
    def bak(C, rest, Wv, T, xr):
        """The open load bed: its lid cut away, walls and ribbed floor inside, a tailgate, a roll bar."""
        B, add = C.B, C.B.add; w = 318; top = lambda p: p[:, [0, 2]]; rest = C.pane("Body", rest, curve(sym([(0, T + 60), (190, T + 62), (226, T + 80), (268, VB - 34), (240, VB - 24), (0, VB - 24)]), 8), lambda p: p[:, [2, 1]], lambda p: (p[:, 0] > 1420) & (p[:, 0] < 1700) & (p[:, 1] < VB - 5), 12)
        _, rest = cut(rest, halus(box2(X1, -w, X2, w), 14), top, lambda p: (p[:, 1] < VB + 60) & (p[:, 0] > X1 - 5)); f = 560
        add("Body", "Clad", box(((X1 + X2) / 2, f, 0), (X2 - X1 + 20, 14, 2 * w + 20)), box((X1 - 4, (VB + f) / 2, 0), (12, f - VB, 2 * w + 14)), box((X2 + 4, (VB + f) / 2, 0), (12, f - VB, 2 * w + 14)), *[box(((X1 + X2) / 2, (VB + f) / 2, s * (w + 4)), (X2 - X1 + 20, f - VB, 12)) for s in (1, -1)], *[box(((X1 + X2) / 2, f - 10, z), (X2 - X1, 8, 30), 3) for z in np.arange(-270, 271, 60)], *[box((1718, 500, s * 268), (330, 130, 100), 20) for s in (1, -1)])
        add("Body", "Clad", *[box(((X1 + X2) / 2, VB - 6, s * (w + 32)), (X2 - X1 + 30, 12, 52), 5) for s in (1, -1)], box((X2 + 22, VB - 6, 0), (40, 12, 2 * w + 40), 5))
        [add("Body", "Chrome", tube(q, 15, 12)) for q in ([(X1 + 90, VB - 4, -w + 6), (X1 + 60, T + 130, -w + 30), (X1 + 50, T + 58, -w + 90), (X1 + 50, T + 50, 0), (X1 + 50, T + 58, w - 90), (X1 + 60, T + 130, w - 30), (X1 + 90, VB - 4, w - 6)],)]; [add("Body", "Chrome", tube([(X1 + 62, T + 130, s * (w - 28)), (X1 + 200, T + 200, s * (w - 14)), (X1 + 420, VB - 4, s * (w - 4))], 13, 10)) for s in (1, -1)]; add("Body", "Chrome", rod((X1 + 66, T + 160, -w + 24), (X1 + 66, T + 160, w - 24), 10))
        rest = C.seams(rest, "Body", "front", 1, [(-330, VB + 14), (-330, 610), (330, 610), (330, VB + 14)], width=3.4); [rest := C.seams(rest, "Body", "side", s, [(X1 - 26, 60), (X1 - 26, 700)], width=5) for s in (1, -1)]
        u = C.skin.back(A([[0., 430.]]))[0]; add("Body", "Clad", box((u + 1, 430, 0), (10, 34, 130), 5)); add("Body", "Housing", box((u - 4, 622, 0), (62, 54, 690), 12)); add("Body", "Clad", box((u - 2, 594, 0), (56, 8, 420), 3)); return rest
    def depan(C, sk, Wv):                                            # side steps, a steel guard in front
        add = C.B.add; [add("Body", "Clad", box((1000, 742, s * 402), (900, 18, 66), 7)) for s in (1, -1)]; u = sk.front(A([[0., 640.]]))[0]; add("Body", "Clad", tube([(u + 60, 660, -260), (u - 16, 650, -220), (u - 26, 648, 0), (u - 16, 650, 220), (u + 60, 660, 260)], 17, 10))
    mobil(out, n, "B 0444 DBK", GREEN, [(-92, 690), (-108, 630), (-108, 546), (-94, 496), (-78, 426), (-44, 386), (60, 356), (200, 337), (340, 324), (446, 310)], [(446, 310), (560, 218), (670, 144), (770, 103), (880, 85), (1050, 79), (1300, 80), (1440, 90), (1506, 108)], [(1506, 108), (1544, 200), (1562, 290), (1568, 340), (1590, 360), (1700, 364), (2000, 364), (2330, 362), (2356, 380), (2364, 520), (2364, 600), (2346, 650)], [(2200, 690), (1700, 716), (580, 722), (100, 716), (-60, 706)], (264, 708), (1720, 708), 177, 424, 252, ((480, 376), (1560, 366)), 556, 1046, [(1452, 120), (1478, 300), (1490, 420), (1500, 560)],
          [([(226, 456), (330, 426), (470, 408), (600, 406), (614, 422), (550, 462), (420, 492), (248, 506)], [(280, 468, 30)])], [([(330, 396), (380, 392), (420, 398), (424, 556), (384, 568), (334, 566)], [(346, 500), (410, 500), (410, 534), (346, 534)])],
          [([(0, 418), (150, 416), (186, 428), (180, 540), (140, 556), (0, 558)], "krom", 32), ([(0, 590), (200, 590), (262, 602), (244, 676), (0, 682)], "jala", 28)], kabut=[([(306, 568), (366, 552), (380, 570), (370, 650), (318, 662)], 344, 608, 22)], lipat=[([(300, 460), (1000, 430), (2300, 420)], 11, 46), ([(600, 640), (1450, 630)], 9, 46)], ruji=bagi(6, .11, (.22, .92)), velg=(.06, .06, .065), hitam=True, emblem=(474, 480), jok=(1400,), kaca3=None, vb=330, sill=706, gate=(330, 610, 366), plat_v=(636, 520), spion=(618, 342), bak=bak, extra=depan, spoiler=False, bow=(230, 30, 404, 3.0), rem=False)


if __name__ == "__main__":
    for n in sys.argv[2:] or NAMES:
        NAMES[n](sys.argv[1], n); print(n)
