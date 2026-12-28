"""Three haunted houses one can walk into, .06 m to a pixel of the sheet: a colonial mansion with balconies, a wooden village house on stilts, an art deco
town house strangled by roots. And what was left behind: a rocking chair, a lantern, a padlock, a door.
python3 rumah-angker.py OUT.glb belanda|kampung|kota|kursi-goyang|lentera-tua|gembok-tua|pintu-lapuk [--ringan]"""
from tua import *

KIND = sys.argv[2]


def base(H, w, z0, z1, seed=0, bare=.35):
    """Neglected ground: grass, bare earth, fallen tiles."""
    n = 768; g = np.random.default_rng(seed); gr = np.asarray(image((92, 102, 60), noise(n, (60, .12), (12, .12), (2, .14), (1, .10), seed=8)), float); so = np.asarray(image((120, 100, 74), noise(n, (40, .10), (5, .10), (1, .08), seed=9)), float); k = np.clip(noise(n, (90, 1), (20, .6), (5, .3), seed=seed + 3) + bare, 0, 1)[..., None]; H.M("Halaman", image=Image.fromarray((gr * (1 - k) + so * k).clip(0, 255).astype(np.uint8)), rough=1); H.quiet.append("Halaman")
    y, h, d = .02, w / 2, z1 - z0; H.put("Halaman", turn_in([(-h, y, z1), (h, y, z1), (h, y, z0), (-h, y, z0)], [(0, 1, 2), (0, 2, 3)], np.tile(UPv, (4, 1)), [(0, 0), (w / 5, 0), (w / 5, d / 5), (0, d / 5)]))


def weeds(H, rects, n, seed=0):
    """Tufts and ferns along the walls: rects (x0, x1, z0, z1)."""
    g = np.random.default_rng(seed); a = A([(q[1] - q[0] + .2) * (q[3] - q[2] + .2) for q in rects]); 
    for i in range(n):
        q = rects[g.choice(len(rects), p=a / a.sum())]; x, z = g.uniform(q[0], q[1]), g.uniform(q[2], q[3])
        if g.random() < .16: H.fern(x, z, .02, g.uniform(.3, .55), 9, i)
        else: H.tuft(x, z, .02, 20, g.uniform(.22, .5), .15)


def door_leaf(H, node, o, a, x0, x1, y0, y1, hinge=0, angle=1.5, deep=.10, mat="Papan lapuk", panels=3, start=0.):
    """A panelled door that swings; hinge 0 at x0, 1 at x1."""
    o, a = A(o, float), A(a, float); n = np.cross(a, UPv); H.pivot(node, o + a * (x1 if hinge else x0) - n * deep + UPv * y0, openAngle=angle); b = lambda *q, m=mat: H.bar(m, o, a, *q, node=node); b(x0 + .01, x1 - .01, y0 + .015, y1 - .01, -deep - .02, -deep + .02); s = .09; h = (y1 - y0 - s) / panels
    for z0, z1 in ((-deep + .02, -deep + .035), (-deep - .035, -deep - .02)):
        for q in ((x0 + .01, x0 + s, y0 + .015, y1 - .01), (x1 - s, x1 - .01, y0 + .015, y1 - .01), *((x0 + s, x1 - s, y0 + .015 + i * h, y0 + .015 + i * h + s) for i in range(panels)), (x0 + s, x1 - s, y1 - s, y1 - .01)): b(*q, z0, z1)
    k = x0 + .06 if hinge else x1 - .06
    for z in (-deep + .06, -deep - .06): H.turned("Karat", o + a * k + UPv * (y0 + .98) - n * (-z) * 1.0, n * np.sign(z + deep), [(-.03, .010), (0, .012), (.012, .026), (.030, .028), (.044, .018), (.046, 0)], 14, node)


def mansion(out):
    H = Ruin(3, wall=(204, 198, 182)); M = H.M; X_, D, FL, F2, TOP, RY = 5.6, 8.6, .50, 3.55, 6.35, 8.55; W = 2 * X_; base(H, W + 6.4, -D - 3.6, 5.4, 3); M("Tegel", image=weathered((150, 128, 104), .05, 1.0, 10, 81, 512), rough=.9); front, left, right, back = ((-X_, 0, 0), R), ((-X_, 0, -D), F), ((X_, 0, 0), B), ((X_, 0, -D), L); fx = lambda x: x + X_
    H.fl = FL; H.box("Batu", -X_ - .08, X_ + .08, 0, FL, -D - .08, .08, 2.6, skip="d"); H.floor(-X_, X_, -D, 0, FL)
    ww, r1 = .52, .16; win = lambda c, y, h: arched(c - ww, c + ww, y, y + h, r1)                        # windows with a slightly bowed head
    fr = [(-4.55, 1.35), (-3.0, 1.35), (3.0, 1.35), (4.55, 1.35)]; fronts = [win(fx(c), y, 1.75) for c, _ in fr for y in (1.35, 4.25)]; dr = [rect(fx(-.62), FL, fx(.62), 2.95), rect(fx(-.60), F2, fx(.60), 5.85), arched(fx(-1.75), fx(-1.05), F2 + .75, 5.75, .14), arched(fx(1.05), fx(1.75), F2 + .75, 5.75, .14)]
    side = [2.0, 4.4, 6.8]; sides = [win(c, y, 1.75) for c in side for y in (1.35, 4.25)]
    H.hollow(*front, rect(0, FL, W, TOP), fronts + dr, trim=.09); H.hollow(*left, rect(0, FL, D, TOP), sides, trim=.09); H.hollow(*right, rect(0, FL, D, TOP), sides, trim=.09); H.hollow(*back, rect(0, FL, W, TOP), [win(c, 4.25, 1.75) for c in (2.2, 4.6, 6.6, 9.0)] + [rect(W - 3.4, FL, W - 2.5, 2.6)], trim=.09)
    g = np.random.default_rng(4)
    for (o, a), cs, ys in ((front, [fx(c) for c, _ in fr], (1.35, 4.25)), (left, side, (1.35, 4.25)), (right, side, (1.35, 4.25)), (back, (2.2, 4.6, 6.6, 9.0), (4.25,))):
        for c in cs:
            for y in ys:
                H.oldwindow(o, a, c - ww, c + ww, y, y + 1.75, 2, 3, rise=.0, glass=.6); H.bar("Batu", o, a, c - ww - .14, c + ww + .14, y - .10, y - .02, 0, .10); n = np.cross(a, UP); k = A(o) + n * .045
                for s in (-1, 1):
                    q = g.random()
                    if q < .16: continue
                    h_ = k + A(a) * (c + s * (ww + .03)); ang = np.pi - g.uniform(.10, .9) if q < .8 else g.uniform(.6, 1.1); d = np.pi - ang if s > 0 else ang; H.leaf(h_, A(a), .50, y + .02, y + 1.56, d, drop=g.normal(0, .03) if q < .7 else s * .13)
    for (o, a), l in ((front, W), (left, D), (right, D), (back, W)):                                    # string course and cornice
        for y0, y1, z in ((F2 - .34, F2 - .22, .07), (F2 - .22, F2 - .14, .11), (TOP - .30, TOP - .18, .08), (TOP - .18, TOP, .16)): H.bar("Batu", o, a, -z, l + z, y0, y1, 0, z)
        for x in (0, l): [H.bar("Batu", o, a, x - (.0 if x == 0 else .26), x + (.26 if x == 0 else .0), y, y + .22, 0, .035) for y in np.arange(FL + .1, TOP - .5, .44)] if not LIGHT else None
    [H.oldwindow(*front, fx(s * 1.40) - .35, fx(s * 1.40) + .35, F2 + .75, 5.75, 1, 3, glass=.4) for s in (-1, 1)]; H.sheet("Lubang", rect(0, 0, W - .4, D - .4), (-X_ + .2, F2 + .02, -.2), R, B); H.quad("Lubang", (-X_ + .2, F2 - .15, -D + .2), (X_ - .2, F2 - .15, -D + .2), (X_ - .2, F2 - .15, -.2), (-X_ + .2, F2 - .15, -.2))
    # rooms downstairs: tiles, beams, two pillars, a stair that ends nowhere
    H.sheet("Tegel", rect(0, 0, W - .3, D - .3), (-X_ + .15, FL + .004, -.15), R, B, 2.6); [H.bar("Papan gelap", (x, 0, -.16), B, 0, D - .32, F2 - .36, F2 - .15, -.08, .08) for x in np.arange(-X_ + .9, X_, 1.55)]; H.sheet("Dalam", rect(0, 0, 3.4, F2 - FL - .15), (-X_ + .16, FL, -4.6), R, UP, 3.2); H.sheet("Dalam", rect(0, 0, 3.4, F2 - FL - .15), (-X_ + 3.56, FL, -4.72), L, UP, 3.2); H.quad("Dalam", (-X_ + 3.56, FL, -4.6), (-X_ + 3.56, FL, -4.72), (-X_ + 3.56, F2 - .15, -4.72), (-X_ + 3.56, F2 - .15, -4.6), 2.); H.block(-X_, -X_ + 3.56, -4.76, -4.56, 3)
    for z in (-3.0, -6.0): H.stoneblock("Dalam", 1.6, 1.94, FL, F2 - .36, z - .17, z + .17, .02, 1.6); H.stoneblock("Batu", 1.52, 2.02, FL, FL + .16, z - .25, z + .25, .02, 1.6); H.block(1.6, 1.94, z - .17, z + .17, 3)
    for i in range(9):
        if i in (5,): continue
        H.plank(X_ - 1.35, X_ - .18, FL + .30 * (i + 1) - .05, FL + .30 * (i + 1), -2.6 - i * .30 - .32, -2.6 - i * .30, "x", "Papan gelap", tex=.7)
    [H.quad("Papan gelap", (x, FL, -2.55), (x, FL + .2, -2.55), (x, FL + 2.85, -5.3), (x, FL + 2.55, -5.3), .8, both=True) for x in (X_ - 1.36, X_ - .18)]; H.block(X_ - 1.4, X_, -5.4, -2.55, 3)
    H.rocker(-2.9, -3.6, FL, .7); H.info["seats"] = [[-2.9, FL, -3.6, .7]]; H.block(-3.15, -2.65, -3.85, -3.35, FL + .9); H.stoneblock("Papan lapuk", -4.9, -4.1, FL, FL + .5, -4.2, -3.6, .02, .8); H.lantern(-4.5, FL + .5, -3.9, 1.); H.block(-4.9, -4.1, -4.2, -3.6, FL + .5); y = F2 - .16; [H.cobweb((s * (X_ - .17), y, -.17), (-s, 0, 0), (0, -1, 0), .9) or H.cobweb((s * (X_ - .17), y, -D + .17), (0, 0, 1), (0, -1, 0), 1.) for s in (-1, 1)]
    for s, h_ in ((-1, 0), (1, 1)): door_leaf(H, "DoorL" if s < 0 else "DoorR", *front, *((fx(-.62), fx(0)) if s < 0 else (fx(0), fx(.62))), FL, 2.95, h_, 1.35 * -s * -1 if s < 0 else -1.35, .12)
    H.info["shut"] = [[-.62, .62, -.18, -.06, 2.9]]; door_leaf(H, "Pintu balkon", *front, fx(-.6), fx(.6), F2, 5.85, 0, .0001, .12)
    # the portico: three arches on each floor, a balcony, a pediment with a round eye
    PW, PZ = 2.45, 1.85; H.box("Batu", -PW - .05, PW + .05, 0, FL, .08, PZ + .08, 2.6, skip="db"); H.floor(-PW, PW, 0, PZ, FL); H.sheet("Tegel", rect(0, 0, 2 * PW, PZ), (-PW, FL + .004, PZ), R, B, 2.6)
    for i in range(3): H.stoneblock("Lumut" if i == 2 else "Batu", -1.05, 1.05, 0, FL - .125 * (i + 1), PZ + .06 + i * .30, PZ + .38 + i * .30, .02, 1.5); H.floor(-1.05, 1.05, PZ + .08 + i * .3, PZ + .38 + i * .3, FL - .125 * (i + 1))
    def arcade(y0, y1, feet):
        c = 2 * PW / 3; hs = [arched(i * c + .20, (i + 1) * c - .20, y0, y1 - .34) for i in range(3)]; sd = [arched(.24, PZ - .20, y0, y1 - .34)]; T_ = .24
        H.hollow((-PW, 0, PZ), R, rect(0, y0, 2 * PW, y1), hs, inner="Dinding", deep=T_); [H.hollow(o, a, rect(0, y0, PZ, y1), sd, inner="Dinding", deep=T_, inset=0.) for o, a in (((-PW, 0, 0), F), ((PW, 0, PZ), B))]
        for x, z in ((-PW + .11, PZ - .12), (-PW + c, PZ - .12), (PW - c, PZ - .12), (PW - .11, PZ - .12)): [H.stoneblock("Batu", x - w_, x + w_, y0 + a_, y0 + b_, z - w_, z + w_, .015, 1.4) for w_, a_, b_ in ((.26, 0, .14), (.24, y1 - y0 - 1.24, y1 - y0 - 1.12))]; H.block(x - .2, x + .2, z - .2, z + .2, y1, y0)
    arcade(FL, F2 - .14, 0); arcade(F2, TOP - .02, 1); H.box("Batu", -PW - .10, PW + .10, F2 - .15, F2 + .0, 0, PZ + .10, 2.6, skip="b"); H.quad("Dalam", (-PW + .2, F2 - .151, .0), (PW - .2, F2 - .151, .0), (PW - .2, F2 - .151, PZ), (-PW + .2, F2 - .151, PZ), 3.)
    for o, a, l in (((-PW, 0, PZ), R, 2 * PW), ((-PW, 0, 0), F, PZ), ((PW, 0, PZ), B, PZ)):                # balusters, some fallen
        H.bar("Batu", o, a, .1, l - .1, F2 + .82, F2 + .92, -.20, -.02); H.bar("Batu", o, a, .1, l - .1, F2 + .02, F2 + .10, -.20, -.02); o_, a_ = A(o, float), A(a, float); n = np.cross(a_, UPv)
        for i in range(int(l / (.34 if LIGHT else .19))):
            if g.random() < .13: continue
            q = o_ + a_ * (.2 + i * (l - .4) / int(l / (.34 if LIGHT else .19))) - n * .11 + UPv * (F2 + .10); H.turned("Batu", q, UPv, [(0, .05), (.06, .05), (.08, .03), (.22, .062), (.40, .03), (.60, .028), (.66, .05), (.72, .05)], 6 if LIGHT else 10)
    pe = TOP + .0; k = PW + .30; pk = 1.02; H.solid("Dinding", Polygon([(-k + .15, 0), (k - .15, 0), (0, pk)]).difference(Point(0, .40).buffer(.21, 6)), (0, pe, PZ - .10), R, UP, .14, tex=4.); H.quad("Lubang", (-.3, pe + .15, PZ - .08), (.3, pe + .15, PZ - .08), (.3, pe + .65, PZ - .08), (-.3, pe + .65, PZ - .08)); H.solid("Batu", Point(0, .40).buffer(.29, 6).difference(Point(0, .40).buffer(.21, 6)), (0, pe, PZ + .04), R, UP, .04)
    H.bar("Batu", (0, 0, PZ), R, -k, k, pe - .16, pe + .02, -.3, .20); [H.bar("Batu", (s * PW, 0, PZ if s > 0 else 0), B if s > 0 else F, 0, PZ, pe - .16, pe + .02, 0, .20) for s in (-1, 1)]; [H.barge((s * (k + .02), pe + .02, PZ + .16), (0, pe + pk + .10, PZ + .16), (0, 0, 1), .16, "Batu") for s in (-1, 1)]
    # roofs
    e, y = .45, TOP - .02; d = D / 2 + e; sl = (RY - y) / d; zm = -D / 2; hole = [(3.0, 2.6, .55, .45), (8.6, 1.5, .8, .35)]
    H.oldroof([(-X_ - e, y, e), (X_ + e, y, e), (X_ + e - d, RY, zm), (-X_ - e + d, RY, zm)], .025, hole, .30, seed=1); H.oldroof([(X_ + e, y, -D - e), (-X_ - e, y, -D - e), (-X_ - e + d, RY, zm), (X_ + e - d, RY, zm)], .025, [(6, 2.2, .7, .5)], .34, seed=2); H.oldroof([(X_ + e, y, e), (X_ + e, y, -D - e), (X_ + e - d, RY, zm)], .02, (), .34, seed=3); H.oldroof([(-X_ - e, y, -D - e), (-X_ - e, y, e), (-X_ - e + d, RY, zm)], .02, (), .30, seed=4)
    main = lambda yy: e - (yy - y) / sl; M("Ridge", image=weathered((138, 78, 56), 0, .5, 0, 91, 256), rough=.92)
    for s in (-1, 1): q = [(0, pe + pk + .08, PZ + .20), (s * (k + .04), pe - .0, PZ + .20), (s * (k + .04), pe - .0, main(pe)), (0, pe + pk + .08, main(pe + pk + .08))]; H.oldroof([q[1], q[2], q[3], q[0]] if s > 0 else [q[2], q[1], q[0], q[3]], .03, (), .3, seed=5 + s)
    H.ridge((0, pe + pk + .13, PZ + .22), (0, pe + pk + .13, main(pe + pk + .08)), .10); H.ridge((-X_ - e + d, RY + .06, zm), (X_ + e - d, RY + .06, zm), .12); [H.ridge((sx * (X_ + e), y + .05, zz), (sx * (X_ + e - d), RY + .05, zm), .11) for sx in (-1, 1) for zz in (e, -D - e)]
    for o, a, l in (((-X_ - e, 0, e), R, W + 2 * e), ((X_ + e, 0, e), B, D + 2 * e), ((X_ + e, 0, -D - e), L, W + 2 * e), ((-X_ - e, 0, -D - e), F, D + 2 * e)): H.bar("Papan gelap", o, a, 0, l, y - .14, y + .0, -.04, .0)
    H.quad("Papan gelap", (-X_ - e, y - .10, -D - e), (X_ + e, y - .10, -D - e), (X_ + e, y - .10, e), (-X_ - e, y - .10, e), 1.2); cx, cz = 3.0, -5.8; H.stoneblock("Bata", cx - .42, cx + .42, 7.0, 9.1, cz - .36, cz + .36, .02, 3.2); [H.stoneblock("Batu", cx - .42 - v, cx + .42 + v, a, b, cz - .36 - v, cz + .36 + v, .02, 1.4) for v, a, b in ((.05, 7.1, 8.5), (.12, 9.0, 9.14), (.07, 9.14, 9.24))]
    # a lean-to on posts behind
    ZB = -D - 2.4; [H.plank(x - .07, x + .07, 0, 2.45, ZB + .1, ZB + .24, mat="Papan lapuk", tex=.8) for x in (-3.4, -1.2, 1.2, 3.4)]; H.plank(-3.7, 3.7, 2.42, 2.55, ZB + .1, ZB + .24, "x", "Papan lapuk", tex=.8); H.oldroof([(3.9, 2.45, ZB - .2), (-3.9, 2.45, ZB - .2), (-3.9, 3.45, -D), (3.9, 3.45, -D)], .07, [(3., 1.2, .7, .5), (6.2, .8, .5, .4)], .3, .10, seed=9); [H.block(x - .1, x + .1, ZB + .05, ZB + .3, 2.5) for x in (-3.4, -1.2, 1.2, 3.4)]
    # what the years brought
    H.creeper(*left, [(8.2, .1), (7.9, 1.6), (8.1, 3.2), (7.6, 4.8), (7.9, 6.2)], 3, .02, .10, 34, 7); H.creeper(*front, [(10.9, .1), (10.7, 1.2), (10.95, 2.6), (10.5, 3.9), (10.7, 5.4)], 5, .02, .10, 34, 6); H.creeper(*right, [(.4, .1), (.9, 1.4), (.6, 2.9), (1.2, 4.0)], 7, .018, .10, 30, 5); H.creeper(*front, [(.3, .1), (.5, 1.0), (.25, 2.2), (.6, 3.0)], 8, .016, .09, 26, 3)
    for q in ((-X_, X_, -D, -D + .16), (-X_, -X_ + .16, -D, 0), (X_ - .16, X_, -D, 0), (-X_, -.62, -.16, 0), (.62, X_, -.16, 0)): H.block(*q, 6)
    weeds(H, [(-X_ - .6, -PW - .1, .15, .8), (PW + .1, X_ + .6, .15, .8), (-X_ - .8, -X_ - .15, -D, 0), (X_ + .15, X_ + .8, -D, 0), (-7.5, 7.5, 2.6, 5.0)], 40 if LIGHT else 95, 3); H.stones(3.6, .9, 0, 8, .10, .6, 4, "Genteng"); H.finish(out, "rumah-angker-belanda", (W + 6.4, 9.3, D + 9), (0, 0, 5.9), reach=1.2, use=dict(on="Buka pintu", off="Tutup pintu"))


def kampung(out):
    H = Ruin(7, tile=(158, 88, 60)); M = H.M; X_, D, FL, EY, RY, ZP = 3.3, 5.0, .82, 3.15, 5.35, 1.75; W = 2 * X_; zm = -1.75; base(H, W + 5.6, -D - 2.6, 4.6, 5, .5); fx = lambda x: x + X_; front, left, right, back = ((-X_, 0, 0), R), ((-X_, 0, -D), F), ((X_, 0, 0), B), ((X_, 0, -D), L); g = np.random.default_rng(3)
    for x in (-3.1, -1.05, 1.05, 3.1):                              # stilts on stones
        for z in (ZP - .15, 0, -2.4, -D + .1): H.taper("Lumut", x, z, 0, .24, .44, .44, .28, .28, 1.); H.sheet("Lumut", rect(-.14, -.14, .14, .14), (x, .24, z), R, B); H.plank(x - .08, x + .08, .22, FL, z - .08, z + .08, mat="Papan lapuk", tex=.8)
    for z in (ZP - .15, 0, -2.4, -D + .1): H.plank(-X_ - .1, X_ + .1, FL - .20, FL - .06, z - .06, z + .06, "x", "Papan lapuk", tex=.8)
    k = 26 if not LIGHT else 12
    for i in range(k):                                              # the floor, a few planks gone, more of them on the porch
        x0, x1 = -X_ + W * i / k + .008, -X_ + W * (i + 1) / k - .008; z1 = ZP + g.uniform(-.05, .05); z0 = -D; H.plank(x0, x1, FL - .05, FL - g.uniform(0, .012), z0, -.02, "z", "Papan gelap", .003, .8)
        if i not in (4, 17, 18): H.plank(x0, x1, FL - .05, FL - g.uniform(0, .015), (.0 if i != 9 else .7), z1, "z", "Papan lapuk", .003, .8)
    H.floor(-X_, X_, -D, ZP, FL); wy = lambda x: 3.35; gt = lambda x: (2.98 + (RY - 2.98) * x / (D + zm) if x < D + zm else EY + (RY - EY) * (D - x) / -zm) - .06; gr = lambda x: gt(D - x); wn = [(fx(-2.35), 1.62, fx(-1.45), 2.72), (fx(1.35), 1.62, fx(2.25), 2.72)]; dr = (fx(-.48), FL, fx(.48), 2.86)
    H.boardwall(*front, W, 3.3, wn + [dr], FL - .05, gone=.05, seed=1); H.boardwall(*back, W, 2.80, [(1.4, 1.7, 2.3, 2.7)], FL - .05, gone=.08, seed=2); H.boardwall(*left, D, gt, [(1.0, 1.7, 1.8, 2.7), (2.9, 1.7, 3.7, 2.7), (3.05, 3.7, 3.45, 4.2)], FL - .05, gone=.06, seed=3); H.boardwall(*right, D, gr, [(1.3, 1.7, 2.1, 2.7), (3.2, 1.7, 4.0, 2.7), (1.55, 3.7, 1.95, 4.2)], FL - .05, gone=.10, seed=4)
    for (o, a), qs in ((front, wn), (left, [(1.0, 1.7, 1.8, 2.7), (2.9, 1.7, 3.7, 2.7)]), (right, [(1.3, 1.7, 2.1, 2.7), (3.2, 1.7, 4.0, 2.7)]), (back, [(1.4, 1.7, 2.3, 2.7)])):
        for q in qs:
            x0, y0, x1, y1 = q; H.oldwindow(o, a, x0, x1, y0, y1, 2, 1, "Papan lapuk", glass=.45, deep=.05); [H.bar("Papan lapuk", o, a, *e, .0, .045) for e in ((x0 - .09, x0, y0 - .09, y1 + .09), (x1, x1 + .09, y0 - .09, y1 + .09), (x0, x1, y1, y1 + .09), (x0 - .03, x1 + .03, y0 - .09, y0))]; n = np.cross(a, UP)
            if g.random() < .75: s = g.choice([-1, 1]); ang = g.uniform(.5, 1.2); H.leaf(A(o) + A(a) * (x0 if s < 0 else x1) + n * .05, A(a), (x1 - x0) * .52, y0 + .02, y1 - .02, ang if s < 0 else np.pi - ang, "Papan lapuk", drop=g.normal(0, .1))
    for x in (0, W): [H.bar("Papan lapuk", o, a, u - .07, u + .07, FL - .1, t_, -.03, .05) for (o, a), l, t_ in ((front, W, 3.3), (back, W, 2.85)) for u in ((.05,) if x == 0 else (l - .05,))]
    [H.bar("Papan lapuk", *front, fx(a), fx(b), c, d, 0, .05) for a, b, c, d in ((-.58, -.48, FL, 2.95), (.48, .58, FL, 2.95), (-.48, .48, 2.86, 2.95))]; door_leaf(H, "DoorL", *front, fx(-.46), fx(.46), FL + .03, 2.82, 0, -1.25 * -1, .02, panels=2)
    H.info["shut"] = [[-.48, .48, -.08, .06, 2.8]]
    # roof: sagging in the middle, holes, sheets of zinc thrown over them
    e = 3.85; EF, ZF = 2.62, ZP + .45; H.oldroof([(-e, EF, ZF), (e, EF, ZF), (e - .1, RY, zm), (-e + .1, RY, zm)], .035, [(2.4, 2.3, .8, .42), (3.4, 3.1, .55, .40), (5.6, 1.0, .5, .35), (6.6, 2.9, .4, .3)], .12, .34, seed=1); H.oldroof([(e, 2.72, -D - .45), (-e, 2.72, -D - .45), (-e + .1, RY, zm), (e - .1, RY, zm)], .035, [(3., 2., .8, .5), (6.0, 3.0, .5, .4)], .18, .34, seed=2)
    rs = [(x, RY + .05 - .34 * np.sin(np.pi * (x + e) / 2 / e), zm) for x in np.linspace(-e + .1, e - .1, 9)]; M("Ridge", image=weathered((140, 80, 58), 0, .5, 0, 91, 256), rough=.92); [H.ridge(p, q, .11) for i, (p, q) in enumerate(zip(rs, rs[1:])) if i != 3]; sp = A([0, RY - EF, zm - ZF]); l_ = np.linalg.norm(sp); u = sp / l_; nn = np.cross(X, u); M("Zinc", image=rusted((150, 154, 154), (126, 74, 48), .3, 9), rough=.6, metal=.25, double=True)
    for x, t, w_, h_, r_ in ((.55, 2.55, .95, 1.3, .12), (2.1, .35, 1.5, .75, -.08), (-1.6, .15, .9, .6, .2)):
        sg = .34 * np.sin(np.pi * (x + w_ / 2 + e) / 2 / e) * (t / l_) ** .7; o = A([x, EF, ZF]) + u * t + nn * .09 - UPv * sg; a_ = X * np.cos(r_) + u * np.sin(r_); H.zinc(o, a_, u * np.cos(r_) - X * np.sin(r_), w_, h_)
    for s in (-1, 1): [H.barge((s * e, a, z), (s * (e - .1), RY - .02, zm), (s, 0, 0), .17, "Papan lapuk") for a, z in ((EF, ZF), (2.72, -D - .45))]
    # porch
    for x in (-3.05, -1.05, 1.05, 3.05): H.rod("Papan lapuk", (x, FL - .05, ZP - .12), (x + (.10 if x == 1.05 else 0), 2.72, ZP - .08), .06, 6); [H.rod("Papan lapuk", (x, 2.25, ZP - .1), (x + s * .42, 2.70, ZP - .1), .032, 4) for s in (-1, 1) if abs(x + s * .42) < 3.3]; H.block(x - .08, x + .08, ZP - .2, ZP, 2.7)
    H.plank(-X_ - .1, X_ + .1, 2.66, 2.78, ZP - .16, ZP - .04, "x", "Papan lapuk", tex=.8)
    def rail(p, q):
        p, q = A(p, float), A(q, float); l = np.linalg.norm(q - p); d = (q - p) / l; [H.rod("Papan lapuk", p + UPv * y, q + UPv * (y + g.normal(0, .04)), .03, 4) for y in (.10, .78)]; n = int(l / (.26 if LIGHT else .15)); [H.rod("Papan lapuk", p + d * l * (i + .5) / n + UPv * .06, p + d * (l * (i + .5) / n + g.normal(0, .02)) + UPv * (.80 if g.random() < .8 else .4), .017, 4) for i in range(n) if g.random() > .15]; lo, hi = np.minimum(p, q), np.maximum(p, q); H.block(lo[0] - .05, hi[0] + .05, lo[2] - .05, hi[2] + .05, FL + .8)
    z = ZP - .12; rail((-3.05, FL, z), (-1.05, FL, z)); rail((1.15, FL, z), (3.05, FL, z)); rail((-3.05, FL, .05), (-3.05, FL, z)); rail((3.05, FL, z), (3.05, FL, .05))
    for i in range(4): H.plank(-.85, .85 - (.5 if i == 2 else 0), FL - .19 * (i + 1) - .045, FL - .19 * (i + 1), ZP + .02 + i * .27, ZP + .30 + i * .27, "x", "Papan lapuk", tex=.8) if i != 9 else None; H.floor(-.85, .85, ZP + i * .27, ZP + .30 + i * .27, FL - .19 * (i + 1))
    [H.quad("Papan lapuk", (s * .87, 0, ZP + 1.16), (s * .87, .14, ZP + 1.20), (s * .87, FL - .06, ZP), (s * .87, FL - .34, ZP), .8, both=True) for s in (-1, 1)]
    # a lean-to at either side
    for s, w_, h0 in ((-1, 1.5, 2.65), (1, 1.35, 2.55)):
        x = s * (X_ + w_); [H.rod("Papan lapuk", (x, 0, zz), (x, 2.05, zz), .05, 5) for zz in (-.6, -3.2)]; H.rod("Papan lapuk", (x, 2.05, -.3), (x, 2.05, -3.5), .045, 4); v = A([s * (w_ + .25), 2.0 - h0, 0]); l = np.linalg.norm(v); H.zinc((s * X_, h0, -.2) if s > 0 else (-X_ - w_ - .25, 2.0, -.2), B if s > 0 else B, v / l if s > 0 else -v / l, 3.4, l) if s > 0 else H.zinc((-X_, h0, -3.6), F, v / l, 3.4, l); [H.block(x - .06, x + .06, zz - .06, zz + .06, 2) for zz in (-.6, -3.2)]
    H.rocker(1.5, -2.2, FL, -.5); H.info["seats"] = [[1.5, FL, -2.2, -.5]]; H.block(1.25, 1.75, -2.45, -1.95, FL + .9); H.plank(-2.8, -1.6, FL + .60, FL + .64, -3.6, -2.9, "x", "Papan lapuk", tex=.8); [H.rod("Papan lapuk", (x, FL, zz), (x, FL + .6, zz), .03, 4) for x in (-2.72, -1.68) for zz in (-3.52, -2.98)]; H.block(-2.8, -1.6, -3.6, -2.9, FL + .64); H.lantern(-2.2, FL + .64, -3.2, 1.); H.cobweb((-X_ + .05, 3.2, -D + .05), (1, 0, 0), (0, -1, 0), .9); H.cobweb((X_ - .05, 3.2, -.05), (0, 0, -1), (0, -1, 0), .9)
    bx, bz = 4.3, 1.5; H.ring("Papan lapuk", (bx, 0, bz), [(0, 0), (0, .25), (.35, .31), (.72, .26), (.72, .23), (.60, .235), (.60, 0)], .9, 12 if LIGHT else 24); [H.ring("Karat", (bx, 0, bz), [(y, r_), (y, r_ + .008), (y + .045, r_ + .008), (y + .045, r_)], 1., 24) for y, r_ in ((.10, .272), (.33, .307), (.56, .285))]; H.block(bx - .3, bx + .3, bz - .3, bz + .3, .72)
    H.creeper(*left, [(.3, FL), (.5, 1.6), (.25, 2.4), (.7, 3.2)], 3, .014, .09, 26, 3); H.creeper(*right, [(4.7, FL), (4.4, 1.7), (4.75, 2.5), (4.3, 3.3)], 5, .014, .09, 26, 3)
    for q in ((-X_, X_, -D, -D + .1), (-X_, -X_ + .1, -D, 0), (X_ - .1, X_, -D, 0), (-X_, -.48, -.1, 0), (.48, X_, -.1, 0)): H.block(*q, 5)
    H.block(-X_, X_, -D, ZP - .3, FL - .06); weeds(H, [(-X_ - .3, -.95, ZP + .1, ZP + 1.), (.95, X_ + .5, ZP + .1, ZP + 1.), (-5.2, -3.5, -5.5, 2.), (3.5, 5.2, -5.5, 2.5), (-3.4, 3.4, -.5, 1.4)], 45 if LIGHT else 110, 5); H.finish(out, "rumah-angker-kampung", (W + 5.6, 5.4, D + 7.2), (0, 0, 4.1), reach=1.0, use=dict(on="Buka pintu", off="Tutup pintu"))


def kota(out):
    H = Ruin(12, tile=(94, 92, 84), wall=(196, 190, 172), moss=.28); M = H.M; X_, D, FL, EY, RY = 4.6, 8.4, .30, 3.55, 5.55; W = 2 * X_; YD = 3.3; base(H, W + 3.6, -D - 1.6, YD + 1.4, 9, .7); fx = lambda x: x + X_; front, left, right, back = ((-X_, 0, 0), R), ((-X_, 0, -D), F), ((X_, 0, 0), B), ((X_, 0, -D), L); M("Tegel", image=weathered((132, 124, 108), .12, 1.0, 14, 81, 512), rough=.9); zm = -D / 2; g = np.random.default_rng(6)
    H.box("Batu", -X_ - .06, X_ + .06, 0, FL, -D - .06, .06, 2.6, skip="d"); H.floor(-X_, X_, -D, 0, FL); H.sheet("Tegel", rect(0, 0, W - .3, D - .3), (-X_ + .15, FL + .004, -.15), R, B, 2.6)
    # the left half stands out as a box with a flat top, the right half lies under the roof
    XB, TB, ZB = -.35, 4.75, .55; gd = lambda f: Polygon([(0, FL), (D, FL), (D, EY), (D / 2, RY - .12), (0, EY)]); vent = lambda c: rect(c - .28, 4.15, c + .28, 4.6); w1 = [rect(fx(1.55), 1.15, fx(3.35), 2.55)]; d1 = rect(fx(-.05), FL, fx(.85), 2.60); fw = rect(.75, 1.2, 2.55, 2.5); hi = rect(.75, 3.35, 2.75, 3.75); wb = XB + X_
    H.hollow((-X_, 0, 0), R, rect(wb, FL, W, EY), [*w1, d1], trim=.07); H.hollow((-X_, 0, ZB), R, rect(0, 0, wb, TB), [fw, hi], trim=.07); H.hollow((-X_, 0, -2.2), F, rect(0, 0, 2.2 + ZB, TB), [], ) ; H.hollow((XB, 0, ZB), B, rect(0, 0, 2.2 + ZB, TB), []) ; H.sheet("Dinding", rect(0, EY - .2, wb, TB), (XB, 0, -2.2), L, UP, 5.5); H.hollow(*back, rect(0, FL, W, EY), [rect(1.6, 1.3, 2.7, 2.5), rect(5.6, 1.3, 6.7, 2.5)], trim=.07)
    sw = [rect(1.6, 1.25, 2.8, 2.45), rect(5.0, 1.25, 6.2, 2.45)]; H.hollow(*right, gd(0), sw + [vent(D / 2)], trim=.07); H.hollow(*left, gd(0).intersection(rect(0, 0, D - 2.2, 9)), [rect(1.6, 1.25, 2.8, 2.45), rect(4.2, 1.25, 5.4, 2.45), vent(D / 2)], trim=.07)
    def grille(o, a, x0, x1, y0, y1):                              # rusted iron with scrolls
        o_, a_ = A(o, float), A(a, float); n = np.cross(a_, UPv); q = lambda u, y: o_ + a_ * u + UPv * y + n * .05; [H.rod("Karat", q(x0 - .03, y), q(x1 + .03, y), .013, 4) for y in (y0 + .02, y0 + (y1 - y0) * .33, y0 + (y1 - y0) * .67, y1 - .02)]; m = max(3, round((x1 - x0) / .22))
        for i in range(m + 1):
            u = x0 + (x1 - x0) * i / m; H.rod("Karat", q(u, y0), q(u, y1), .010, 4)
            if i < m and not LIGHT: c = q(u + (x1 - x0) / m / 2, (y0 + y1) / 2); r_ = (x1 - x0) / m * .42; [H.bent("Karat", [c + a_ * r_ * (1 - .55 * k / 7) * np.cos(k) * s_ + UPv * (s_ * .10 + r_ * (1 - .55 * k / 7) * np.sin(k))  for k in np.linspace(0, 7, 13)], .006, 4, step=.05) for s_ in (-1, 1)]
    for (o, a), qs in ((front, [w1[0]]), (((-X_, 0, ZB), R), [fw, hi]), (right, sw), (left, [rect(1.6, 1.25, 2.8, 2.45), rect(4.2, 1.25, 5.4, 2.45)]), (back, [rect(1.6, 1.3, 2.7, 2.5), rect(5.6, 1.3, 6.7, 2.5)])):
        for q in qs:
            x0, y0, x1, y1 = q.bounds; H.oldwindow(o, a, x0, x1, y0, y1, 3 if x1 - x0 > 1.5 else 2, 1 if y1 - y0 < .6 else 2, glass=.6); H.bar("Batu", o, a, x0 - .15, x1 + .15, y0 - .10, y0 - .02, 0, .12); H.bar("Batu", o, a, x0 - .2, x1 + .2, y1 + .08, y1 + .17, 0, .34) if y1 - y0 > .6 and (o, a) != left else None
            if q in (w1[0], fw): grille(o, a, x0, x1, y0, y1)
    [H.louvre(o, a, D / 2 - .28, D / 2 + .28, 4.15, 4.6, "Daun jendela", "Lubang") for o, a in (right, left)]
    for k, (y0, y1, z) in enumerate(((TB - .02, TB + .12, .10), (3.05, 3.15, .08), (4.15, 4.23, .05))): [H.bar("Batu", o, a, -z, l + z, y0, y1, -.18 if k == 0 else 0, z) for o, a, l in (((-X_, 0, ZB), R, wb), ((XB, 0, ZB), B, ZB + (2.2 if k == 0 else 0)), ((-X_, 0, -2.2), F, 2.2 + ZB))]
    H.sheet("Lumut", rect(0, 0, wb, 2.2 + ZB), (-X_, TB - .15, ZB), R, B, 2.); fc = XB - .55
    for i, h_ in enumerate((5.15, 5.45, 5.15)): x = fc + (i - 1) * .30; H.stoneblock("Dinding", x - .12, x + .12, 2.95, h_, ZB - .02, ZB + .22 + .08 * (i == 1), .03, 5.5)                       # the fins
    H.stoneblock("Batu", fc - .50, fc + .50, 2.85, 2.97, ZB - .02, ZB + .36, .02, 1.4); H.bar("Batu", *front, wb, W, EY - .16, EY + .02, 0, .20)
    # roof
    e = .40; s_ = (RY - EY) / (D / 2); y_ = EY - e * s_; H.oldroof([(-X_ - .25, y_, e), (X_ + .3, y_, e), (X_ + .3, RY, zm), (-X_ - .25, RY, zm)], .025, [(6.2, 2.3, .6, .45), (8.4, 1.0, .5, .3)], .42, .05, seed=1) if False else None
    zc = -2.2; yc = EY - zc * s_; H.oldroof([(XB + .02, y_, e), (X_ + .3, y_, e), (X_ + .3, RY, zm), (XB + .02, RY, zm)], .025, [(1.7, 2.7, .55, .42), (3.6, 1.0, .5, .32)], .45, .04, seed=1); H.oldroof([(-X_ - .25, yc, zc), (XB + .02, yc, zc), (XB + .02, RY, zm), (-X_ - .25, RY, zm)], .025, (), .45, seed=3); H.oldroof([(X_ + .3, y_, -D - e), (-X_ - .25, y_, -D - e), (-X_ - .25, RY, zm), (X_ + .3, RY, zm)], .03, [(3., 2.4, .7, .5)], .45, .05, seed=2); M("Ridge", image=weathered((92, 88, 78), 0, .5, 0, 91, 256), rough=.92); H.ridge((-X_ - .28, RY + .05, zm), (X_ + .33, RY + .05, zm), .11)
    for x, n_ in ((X_ + .3, 1), (-X_ - .25, -1)): [H.barge((x, a, z), (x, RY, zm), (n_, 0, 0), .16, "Papan gelap") for a, z in (((y_, e) if n_ > 0 else (yc, zc)), (y_, -D - e))]
    # rusty porch roof over the yard door, a wall with bars and a gate
    v = A([0, -.42, 2.35]); l = np.linalg.norm(v); M("Zinc", image=rusted((150, 140, 128), (132, 72, 46), .5, 5), rough=.65, metal=.2, double=True); H.zinc((-X_ - .1, 2.92, ZB + 2.35), R, -v / l, wb + .5, l); [H.plank(x - .05, x + .05, 0, 2.88, ZB + 2.10, ZB + 2.20, mat="Papan lapuk", tex=.8) for x in (-X_ + .15, XB + .1)]; H.plank(-X_, XB + .3, 2.78, 2.88, ZB + 2.08, ZB + 2.18, "x", "Papan lapuk", tex=.8); [H.block(x - .06, x + .06, ZB + 2.1, ZB + 2.2, 2.8) for x in (-X_ + .15, XB + .1)]
    zf = YD; H.sheet("Tegel", rect(0, 0, W, YD), (-X_, .045, YD), R, B, 2.6); H.stoneblock("Batu", -.25, 1.05, 0, .15, .05, .42, .02, 1.4); H.floor(-.25, 1.05, .05, .42, .15); P = [-X_ + .12, -.62, .95, X_ - .12]
    def post(x, z): H.stoneblock("Dinding", x - .15, x + .15, 0, 1.45, z - .15, z + .15, .015, 5.5); H.stoneblock("Batu", x - .20, x + .20, 1.44, 1.53, z - .20, z + .20, .015, 1.4); H.block(x - .15, x + .15, z - .15, z + .15, 1.5)
    [post(x, zf) for x in P]
    def wall_(p, q, bars=True):
        (xa, za), (xb, zb_) = p, q; H.stoneblock("Dinding", min(xa, xb) - .07, max(xa, xb) + .07, 0, .62, min(za, zb_) - .07, max(za, zb_) + .07, .012, 5.5) if bars else H.stoneblock("Dinding", min(xa, xb) - .07, max(xa, xb) + .07, 0, 1.25, min(za, zb_) - .07, max(za, zb_) + .07, .012, 5.5); H.block(min(xa, xb) - .07, max(xa, xb) + .07, min(za, zb_) - .07, max(za, zb_) + .07, 1.3)
        if bars: a_, b_ = A([xa, 0, za]), A([xb, 0, zb_]); l = np.linalg.norm(b_ - a_); d = (b_ - a_) / l; [H.rod("Karat", a_ + UPv * y, b_ + UPv * y, .016, 4) for y in (.72, 1.18)]; m = int(l / (.24 if LIGHT else .14)); [H.rod("Karat", a_ + d * l * (i + .5) / m + UPv * .62, a_ + d * (l * (i + .5) / m + g.normal(0, .012)) + UPv * 1.30, .010, 4) for i in range(m) if g.random() > .08]
    wall_((P[0] + .15, zf), (P[1] - .15, zf)); wall_((P[2] + .15, zf), (P[3] - .15, zf)); wall_((-X_ + .07, .7), (-X_ + .07, zf - .15), False); wall_((X_ - .07, .1), (X_ - .07, zf - .15), False); n_ = "GateL"; H.pivot(n_, (P[1] + .16, 0, zf), openAngle=1.35); [H.rod("Karat", (P[1] + .18, y, zf), (P[2] - .17, y, zf), .017, 5, n_) for y in (.12, .70, 1.25)]; [H.rod("Karat", (x, .12, zf), (x, 1.25 + .10 * np.sin(np.pi * i / 9), zf), .011, 4, n_) for i, x in enumerate(np.linspace(P[1] + .18, P[2] - .17, 10))]
    H.info["shut"] = [[-.05, .85, -.18, -.04, 2.5], [P[1], P[2], zf - .06, zf + .06, 1.4]]; door_leaf(H, "DoorL", *front, fx(-.03), fx(.83), FL, 2.58, 0, 1.4, .12, panels=2)
    # inside: one dim room and a wall across it
    H.quad("Papan gelap", (-X_ + .16, EY - .12, -D + .16), (X_ - .16, EY - .12, -D + .16), (X_ - .16, EY - .12, -.16), (-X_ + .16, EY - .12, -.16), 1.2); H.quad("Papan gelap", (-X_ + .16, EY - .12, -.16), (XB, EY - .12, -.16), (XB, EY - .12, ZB), (-X_ + .16, EY - .12, ZB), 1.2) if False else None
    for zz, n_, a0 in ((-4.9, F, 0), (-5.02, B, 0)): H.hollow((-X_ + .16, 0, -4.9), R, rect(0, FL, W - .32, EY - .12), [rect(6.2, FL, 7.2, 2.6)], "Dalam", "Dalam", .12) if zz == -4.9 else None
    H.block(-X_, 1.76, -5.02, -4.9, 3); H.block(2.76, X_, -5.02, -4.9, 3); H.rocker(-2.6, -3.5, FL, .5); H.info["seats"] = [[-2.6, FL, -3.5, .5]]; H.block(-2.85, -2.35, -3.75, -3.25, FL + .9); H.stoneblock("Papan lapuk", 2.7, 4.1, FL, FL + .78, -1.5, -.8, .02, .8); H.block(2.7, 4.1, -1.5, -.8, FL + .78); H.lantern(3.3, FL + .78, -1.1, 1.); H.cobweb((-X_ + .17, EY - .13, -4.88), (1, 0, 0), (0, -1, 0), 1.); H.cobweb((X_ - .17, EY - .13, -.17), (0, 0, -1), (0, -1, 0), 1.); H.cobweb((X_ - .17, EY - .13, -D + .17), (-1, 0, 0), (0, -1, 0), 1.)
    # roots over the right front corner and across the roof
    r_ = np.random.default_rng(12); c = A([X_ + .10, 0, .12])
    for i in range(9):
        s = i / 8; z_out = lambda u, y: A([X_ + .06, y, -u]) if i % 2 else A([X_ - u, y, .06]); path = [z_out(.1 + .9 * s + r_.normal(0, .1), 0.), z_out(.06 + .5 * s, .8), z_out(.05 + .35 * s + r_.normal(0, .06), 1.7), z_out(.05 + .25 * s, 2.7), A([X_ + .12, 3.3, .10]) if i < 5 else z_out(.3 + .8 * s, 3.3)]; H.root(path, .075 - .04 * s, .035 - .015 * s)
    for i in range(6):
        t = i / 5; p = [A([X_ + .20, 3.0, .30]), A([X_ + .30 - .3 * t, y_ + .10, e + .02]), A([X_ - .2 - 1.5 * t, EY + 1.1 * s_ + .16, -1.1]), A([X_ - .1 - 2.6 * t + r_.normal(0, .2), EY + 2.4 * s_ + .18, -2.4]), A([X_ + .1 - 3.4 * t, EY + (3.2 + .4 * t) * s_ + .15, -3.2 - .4 * t])]; H.root(p, .055 - .02 * t, .014)
    for i in range(4): a_ = i * 1.3 + .2; H.root([c + A([0, .25, 0]), c + A([np.cos(a_) * .5, .08, np.sin(a_) * .5 + .1]), c + A([np.cos(a_) * 1.1, .0, np.sin(a_) * 1.1 + .1])], .07, .02)
    H.creeper(*front, [(8.9, .3), (8.7, 1.5), (9.0, 2.6), (8.5, 3.3)], 5, .02, .09, 26, 5); H.creeper(*right, [(.4, .3), (.7, 1.3), (.4, 2.4), (1.0, 3.4), (1.9, 3.9)], 7, .02, .09, 26, 6); H.creeper((-X_, 0, ZB), R, [(.2, .1), (.4, 1.2), (.15, 2.4), (.5, 3.6), (.3, 4.5)], 9, .014, .08, 22, 3)
    for q in ((-X_, X_, -D, -D + .16), (-X_, -X_ + .16, -D, ZB), (X_ - .16, X_, -D, 0), (-X_, XB, ZB - .16, ZB), (XB - .0, -.05, -.16, 0), (.85, X_, -.16, 0), (XB - .16, XB, 0, ZB)): H.block(*q, 5)
    weeds(H, [(-X_ - .7, -X_ - .1, -D, 3.), (X_ + .15, X_ + .8, -D, 3.), (-X_, -.8, YD + .25, YD + .9), (1.1, X_, YD + .25, YD + .9), (1.6, 4.2, .3, .9)], 34 if LIGHT else 80, 7); H.finish(out, "rumah-angker-kota", (W + 3.6, 5.7, D + 6.4), (.2, 0, YD + 1.5), reach=1.1, use=dict(on="Buka pintu", off="Tutup pintu"))


def props(out):
    H = Ruin(5)
    if KIND == "kursi-goyang": H.M("Papan lapuk", image=wood((118, 84, 58)), rough=.8); H.rocker(0, .05); H.block(-.27, .27, -.40, .30, .43); H.info["seats"] = [[0, 0, .05]]; H.finish(out, KIND, (.6, 1.2, 1.0), (0, 0, 1.2), kind="furniture", reach=.35)
    elif KIND == "lentera-tua": H.lantern(0, 0, 0, 1.); H.finish(out, KIND, (.22, .45, .2), (0, 0, .7), kind="furniture", reach=.12, use=dict(on="Nyalakan lentera", off="Padamkan lentera"))
    elif KIND == "gembok-tua":
        H.M("Karat", image=weathered((74, 68, 62), 0, 1., 0, 5, 256), rough=.5, metal=.6); s = Polygon([(-.05, 0), (.05, 0), (.058, .012), (.058, .075), (.05, .088), (-.05, .088), (-.058, .075), (-.058, .012)]); H.solid("Karat", s, (0, 0, -.015), R, UP, .03, back=True, tex=.2); H.solid("Karat", s.buffer(-.008), (0, 0, .015), R, UP, .004, tex=.2); H.solid("Lubang", Point(0, .048).buffer(.009, 5).union(Polygon([(-.004, .045), (.004, .045), (.007, .020), (-.007, .020)])), (0, 0, .019), R, UP, .0006); H.pivot("Tangkai", (-.036, .09, 0), openShift=[0, .030, 0]); t = np.linspace(0, np.pi, 15); H.bent("Karat", [(.036, .055, 0), (.036, .11, 0), *[(.036 * np.cos(k), .125 + .036 * np.sin(k), 0) for k in t], (-.036, .11, 0), (-.036, .055, 0)], .0085, 12, "Tangkai", step=.008)
        [H.turned("Karat", (x, y, .015), Z, [(0, .006), (.004, .005), (.0055, 0)], 10) for x in (-.046, .046) for y in (.014, .074)]; H.finish(out, KIND, (.12, .17, .04), (0, 0, .5), kind="furniture", reach=.05, use=dict(on="Buka gembok", off="Kunci gembok"))
    else:
        w, h = .92, 2.1; [H.plank(*q, -.07, .05, a_, "Papan lapuk", .004, .8) for q, a_ in (((-w / 2 - .10, -w / 2, 0, h + .10), "y"), ((w / 2, w / 2 + .10, 0, h + .10), "y"), ((-w / 2, w / 2, h, h + .10), "x"))]; H.M("Pintu", image=wood((104, 66, 42)), rough=.85); door_leaf(H, "DoorL", (-w / 2, 0, 0), R, 0, w, .01, h, 0, 1.75, .02, "Pintu", 3); [H.bar("Papan lapuk", (-w / 2, 0, 0), R, 0, w, 0, .02, -.07, .05)]; H.info["shut"] = [[-w / 2, w / 2, -.07, .05, h]]; [H.block(*q, -.07, .05, h) for q in ((-w / 2 - .1, -w / 2), (w / 2, w / 2 + .1))]; H.cobweb((-w / 2, h, .052), (1, 0, 0), (0, -1, 0), .36); H.finish(out, KIND, (1.12, 2.2, .14), (0, 0, 1.4), kind="furniture", reach=.4, use=dict(on="Buka pintu", off="Tutup pintu"))


dict(belanda=mansion, kampung=kampung, kota=kota).get(KIND, props)(sys.argv[1])
