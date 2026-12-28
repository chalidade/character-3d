"""Three village wells: concrete with a pulley, one under a tiled roof with a windlass, an old brick one with a hand pump. The bucket goes down on its rope.
python3 sumur.py OUT.glb timba|genteng|pompa [--ringan]"""
from tua import *

KIND = sys.argv[2]; H = Old(seed=dict(timba=3, genteng=7, pompa=12)[KIND]); M, SEG = H.M, 20 if LIGHT else 56
M("Hijau tosca", (.20, .45, .33), .5); M("Hitam", (.022, .023, .025), .45); M("Seng", image=weathered((150, 154, 156), 0, .5, 0, 9, 256), rough=.45, metal=.55); M("Seng karat", image=weathered((138, 112, 92), 0, .9, 0, 5, 256), rough=.7, metal=.3); M("Tiles", image=roof_tiles((156, 82, 56)), rough=.85); M("Ridge", (.36, .13, .07), .85)


def wall(r0, r1, y0, h, mat="Batu", lip=0., inner="Gelap", low="Lumut"):
    """The round wall of a well, mossy at its foot; r1 is the hole."""
    b = .16; H.ring(low, (0, y0, 0), [(0, r0 + .03), (.02, r0 + .015), (b, r0 + .002)], 1.1, SEG); H.ring(mat, (0, y0, 0), [(b, r0 + .002), (h - (.09 if lip else .02), r0)] + ([] if lip else [(h - .004, r0 - .006), (h, r0 - .025)]), 1.1, SEG)
    if lip: H.ring("Lumut" if lip < .03 else mat, (0, y0, 0), [(h - .09, r0), (h - .09, r0 + lip), (h - .085, r0 + lip + .012), (h - .012, r0 + lip + .012), (h, r0 + lip - .004)], 1.1, SEG)
    H.ring(mat, (0, y0, 0), [(h, r0 + lip - (.004 if lip else .025)), (h, r1 + .012), (h - .012, r1)], 1.1, SEG); H.ring(inner, (0, y0, 0), [(h - .012, r1), (.05, r1)], 1.1, SEG); H.ring("Air", (0, y0 + .17, 0), [(0, r1), (0, 0)], 1., 24)
    t = np.linspace(0, 2 * np.pi, 9)[:-1]; k = r0 * .92; [H.block(np.cos(q) * k * .72 - k * .30, np.cos(q) * k * .72 + k * .30, np.sin(q) * k * .72 - k * .30, np.sin(q) * k * .72 + k * .30, y0 + h) for q in t]


def hung(x, z, top, y, low, **k):
    """A bucket on a rope that `use()` lets down: rope from `top`, the bucket's foot at y, then at `low`."""
    b = k.pop("bail", .16); h = k.get("h", .24); r = k.get("r", .13); l = top - (y + h + b - .015); H.pivot("Tali timba", (x, top, z), openStretch=round((l + y - low) / l, 4)); H.rope([(x, top, z), (x, top - l * .5, z), (x, top - l, z)], node="Tali timba"); H.pivot("Timba", (x, y, z), openShift=[0, round(low - y, 3), 0]); H.bucket((x, y, z), bail=b, node="Timba", **k); H.ring("Tali", (x, y + h + b - .02, z), [(-.022, .006), (-.012, .015), (.004, .016), (.014, .006)], .1, 10, node="Timba")


if KIND == "timba":
    S, y0, r0, r1, h = 1.42, .14, .80, .62, .74; H.stoneblock("Batu", -S, S, 0, y0, -S, S, .03, 1.8); H.floor(-S, S, -S, S, y0); H.quad("Lumut", (-S + .02, .012, S + .004), (S - .02, .012, S + .004), (S - .02, .05, S + .004), (-S + .02, .05, S + .004), 1.3)
    wall(r0, r1, y0, h); BY = 2.02
    for s in (-1, 1):                                               # two posts, cast against the wall
        x = s * (r0 + .06); H.stoneblock("Batu", x - .13, x + .13, y0 - .02, BY + .14, -.16, .16, .022, 1.3); H.stoneblock("Lumut", x - .137, x + .137, y0, y0 + .16, -.167, .167, .02, 1.2); H.turned("Karat", (x + s * .13, BY, 0), X * s, [(-.32, .026), (.10, .026), (.105, .034), (.13, .034), (.135, 0)], 12); H.block(x - .14, x + .14, -.17, .17, BY + .14)
    H.rod("Karat", (-r0 + .05, BY, 0), (r0 - .05, BY, 0), .022, 10); pc = A([0, BY - .27, 0]); R0 = .125
    H.bent("Karat", [(0, BY + .024, 0), (0, BY + .02, .032), (0, BY - .03, .040), (0, BY - .09, .012), (0, BY - .13, 0)], .010, 8, step=.02); H.bent("Karat", [(0, BY + .024, 0), (0, BY + .02, -.032), (0, BY - .03, -.035)], .010, 8, step=.02)
    for s in (-1, 1): H.bent("Karat", [(0, BY - .12, 0), (0, BY - .15, s * .045), pc + Z * s * .045 + UPv * .06, pc + Z * s * .045], .009, 6, step=.03)
    H.turned("Karat", pc - Z * .055, Z, [(0, 0), (0, .016), (.11, .016), (.11, 0)], 10); H.pivot("Putaran", pc, openAngle=9.4, axis="z")
    H.turned("Karat", pc, Z, [(-.022, R0 - .02), (-.022, R0 + .012), (-.012, R0 + .012), (-.004, R0 - .004), (.004, R0 - .004), (.012, R0 + .012), (.022, R0 + .012), (.022, R0 - .02), (-.022, R0 - .02)], 18 if LIGHT else 40, "Putaran"); H.turned("Karat", pc, Z, [(-.03, 0), (-.03, .028), (.03, .028), (.03, 0)], 14, "Putaran")
    [H.rod("Karat", pc + A([np.cos(t), np.sin(t), 0]) * .02, pc + A([np.cos(t), np.sin(t), 0]) * (R0 - .01), .008, 5, "Putaran") for t in np.arange(5) * 2 * np.pi / 5]
    bx = R0; t = np.linspace(0, np.pi, 12); H.rope([pc + A([bx * np.cos(k), bx * np.sin(k), 0]) for k in t]); H.rope([pc - X * bx, (-bx - .02, 1.2, .02), (-r1 + .05, y0 + h + .03, .10), (-r1 - .06, y0 + h + .012, .14), (-r0 + .02, y0 + h + .012, .20), (-r0 - .035, y0 + h - .06, .24), (-r0 - .04, y0 + .30, .27)]); hung(bx, 0, pc[1], y0 + h + .02, y0 + .12)
    c = (-.10, y0, 1.12); H.ring("Hitam", c, [(0, 0), (0, .15), (.13, .205), (.145, .225), (.155, .222), (.155, .200), (.02, .14), (.02, 0)], .4, 18 if LIGHT else 36); H.ring("Air", (c[0], c[1] + .11, c[2]), [(0, .185), (0, 0)], 1., 24); H.bucket((1.12, y0, .72), .14, .26, "Hitam", water=.8, lean=1.35); H.puddle(.62, 1.02, y0, .42, .17, 3); H.puddle(1.05, .30, y0, .16, .26, 4)
    [H.tuft(x, z, 0, 14, .15, .08, i) for i, (x, z) in enumerate(((-S, S), (-S - .03, .5), (S + .02, -.9), (.3, S + .03), (-.8, -S), (S, S - .1)))]; size, use = (2.9, 2.2, 2.9), dict(on="Turunkan timba", off="Tarik timba")
elif KIND == "genteng":
    S, y0, r0, r1, h = 1.40, .10, .72, .57, .80; t = .17; H.box("Batu", -S + .1, S - .1, 0, y0, -S + .1, S - .1, 1.8, skip="d"); H.floor(-S, S, -S, S, y0)
    for x0, x1, z0, z1 in ((-S, -S + t, -S, S), (S - t, S, -S, -.10), (S - t, S, .32, S), (-S + t, S - t, -S, -S + t), (-S + t, S - t, S - t, S)):    # a raised rim of stones with a gap where the water runs out
        along = x1 - x0 > z1 - z0; l = (x1 - x0) if along else (z1 - z0); n = max(1, round(l / .52))
        for i in range(n): a, b = l * i / n + .006, l * (i + 1) / n - .006; H.stoneblock("Lumut" if (i + n) % 3 == 0 else "Batu", *((x0 + a, x0 + b, 0, y0 + .10 + .012 * (i % 2), z0, z1) if along else (x0, x1, 0, y0 + .10 + .012 * (i % 2), z0 + a, z0 + b)), .02, 1.1)
        H.block(x0, x1, z0, z1, y0 + .11)
    wall(r0, r1, y0, h, lip=.05); g = np.random.default_rng(5)
    for a0, y, w, hh in ((.35, .42, .55, .22), (1.35, .30, .35, .16), (2.6, .5, .5, .2), (4.0, .35, .7, .2), (5.3, .52, .4, .16)):                       # plaster gone, bricks showing
        n = 14; k = np.linspace(0, 1, n); hi, lo = (y + s * hh / 2 * (.35 + .65 * np.sin(np.pi * np.clip(k, .06, .94)) ** .5) * (1 + g.normal(0, .12, n)) for s in (1, -1)); q = a0 + k * w; p = lambda q, y: np.stack([np.cos(q) * (r0 + .006), y + y0, np.sin(q) * (r0 + .006)], 1); P = np.vstack([p(q, lo), p(q, hi)]); i = np.arange(n - 1); T = np.vstack([np.stack([i, i + n, i + n + 1], 1), np.stack([i, i + n + 1, i + 1], 1)]); N = P * [1, 0, 1]; N /= np.linalg.norm(N, axis=1)[:, None]; H.put("Bata", turn_in(P, T, N, np.stack([np.r_[q, q] * r0 / 3.2, np.r_[lo, hi] / 3.2], 1)))
    PX, EY, RY, W_, D_ = r0 + .10, 1.98, 2.62, 1.22, .92; M("Wood", image=wood((124, 86, 56)), rough=.85); M("Kayu", image=wood((124, 86, 56)), rough=.85)
    for s in (-1, 1):
        x = s * PX; H.plank(x - .055, x + .055, y0, EY + .52, -.055, .055, tex=.6); H.stoneblock("Batu", x - .10, x + .10, y0, y0 + .12, -.10, .10, .015); H.block(x - .1, x + .1, -.1, .1, 2.2)
        H.plank(x - .045, x + .045, EY - .06, EY + .04, -D_ + .04, D_ - .04, "z", tex=.6)
        for e in (-1, 1):
            H.rod("Kayu", (x, EY - .44, 0), (x, EY - .04, e * .46), .034, 4 if LIGHT else 6); v = A([x, EY + .02, e * (D_ - .02)]), A([x, RY - .06, 0]); H.rod("Kayu", v[0], v[1], .036, 4)
        H.rod("Kayu", (x, EY, 0), (x, RY - .06, 0), .036, 4)
    for z, y in ((0, RY - .09), (.46, (EY + RY) / 2 - .06), (-.46, (EY + RY) / 2 - .06), (.88, EY + .0), (-.88, EY + .0)): H.plank(-W_ + .06, W_ - .06, y - .03, y + .03, z - .03, z + .03, "x", tex=.6)
    [H.slope([(-s * W_, EY, s * D_), (s * W_, EY, s * D_), (s * W_, RY, 0), (-s * W_, RY, 0)], .19, .03, tex=.76) for s in (1, -1)]; H.ridge((-W_ - .02, RY + .03, 0), (W_ + .02, RY + .03, 0), .075)
    [H.quad("Kayu", *[(k * s * W_, y - .035, z) for k, y, z in ((1, EY, s * D_), (-1, EY, s * D_), (-1, RY, 0), (1, RY, 0))], .6) for s in (1, -1)]; [H.barge((s * W_, EY, e * D_), (s * W_, RY, 0), (s, 0, 0), .09, "Kayu") for s in (-1, 1) for e in (-1, 1)]
    WY = 1.42; H.pivot("Putaran", (0, WY, 0), openAngle=-15.7, axis="x"); H.turned("Kayu", (0, WY, 0), X, [(-PX - .10, 0), (-PX - .10, .04), (-PX + .05, .04), (-PX + .055, .085), (PX - .055, .085), (PX - .05, .04), (PX + .12, .04), (PX + .12, 0)], 12 if LIGHT else 20, "Putaran"); [H.turned("Karat", (s * (PX - .12), WY, 0), X, [(-.02, .086), (-.02, .092), (.02, .092), (.02, .086)], 18, "Putaran") for s in (-1, 1)]
    cx = PX + .12; H.bent("Karat", [(cx - .02, WY, 0), (cx + .10, WY, 0), (cx + .13, WY - .03, 0), (cx + .13, WY - .27, 0), (cx + .16, WY - .30, 0), (cx + .32, WY - .30, 0)], .014, 8, "Putaran", step=.03); H.turned("Kayu", (cx + .18, WY - .30, 0), X, [(0, .018), (.02, .024), (.12, .024), (.14, .018)], 12, "Putaran")
    H.wound(-.20, .16, WY, 0, .085, 11, .010, "Putaran"); hung(.17, .092, WY, y0 + h + .06, y0 + .12, mat="Seng", metal=True, r=.115, h=.21, bail=.14); [H.fern(x, z, .02, s, 12, i) for i, (x, z, s) in enumerate(((-S - .06, .55, .46), (-S + .1, S + .12, .36), (-1.0, .95, .30), (S + .10, -.9, .34)))]
    H.puddle(1.0, .12, y0, .34, .22, 6); H.puddle(S + .10, .16, .0, .42, .22, 9); [H.tuft(x, z, 0, 18, .22, .12, i) for i, (x, z) in enumerate(((-S - .05, -.6), (S + .05, .9), (.4, S + .06), (-.5, S + .05), (.9, -S - .05), (S + .06, .42), (-.3, -S - .04)))]
    size, use = (2.9, 2.75, 2.9), dict(on="Turunkan timba", off="Putar timba naik")
else:
    S, y0, r0, r1, h = 1.55, .09, .74, .54, .74; g = np.random.default_rng(8); H.box("Lumut", -S + .1, S - .1, 0, y0 - .012, -S + .1, S - .1, 1.8, skip="d"); H.floor(-S, S, -S, S, y0)
    cut = [Polygon([(-S + .1, -S + .1), (S - .1, -S + .1), (S - .1, S - .1), (-S + .1, S - .1)])]                                             # crazy paving
    for _ in range(13):
        p = g.uniform(-S * .8, S * .8, 2); t = g.uniform(0, np.pi); d = A([np.cos(t), np.sin(t)]) * 6; l = shapely.LineString([p - d, p + d]); big = max(range(len(cut)), key=lambda i: cut[i].area); from shapely.ops import split; cut = [q for i, c in enumerate(cut) for q in ([c] if c.area < .45 or (i != big and g.random() < .55) else split(c, l).geoms)]
    [H.solid("Batu", c.buffer(-.016), (0, y0 - .02, 0), X, -Z, .02 + g.uniform(-.004, .006), tex=1.7) for c in cut if c.area > .01]
    for k in range(4):                                              # kerb of stones, one corner broken off
        n = 5; a = k * np.pi / 2; u, v = A([np.cos(a), 0, -np.sin(a)]), A([np.sin(a), 0, np.cos(a)])
        for i in range(n):
            if (k, i) in ((0, 2),): H.stones(*(v * S * .97 + u * .05)[[0, 2]], 0, 5, .07, .2, 3); continue
            c = v * (S - .08) + u * ((i + .5) / n * 2 - 1) * (S - .08) ; w = 2 * (S - .08) / n - .015; e = np.abs(u) * w + np.abs(v) * .17; hh = .17 + g.uniform(-.015, .015); H.soft("Lumut" if g.random() < .4 else "Batu", c + UPv * hh / 2, (e[0], hh, e[2]), .02, 1.1)
        lo, hi = np.minimum(v * S - u * S, v * (S - .17) + u * S), np.maximum(v * S - u * S, v * (S - .17) + u * S); H.block(lo[0], hi[0], lo[2], hi[2], .17)
    # brick wall under broken plaster, and a rim of bricks on end
    n = 88; a = np.linspace(0, 2 * np.pi, n + 1); q = lambda r, y: np.stack([np.cos(a) * r, np.full(n + 1, y), np.sin(a) * r], 1)
    def band(mat, r, lo, hi, tex, keep=None, m=9):
        ys = np.linspace(lo, hi, m); P = np.vstack([q(r, y) for y in ys]); i, j = (k.ravel() for k in np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij")); s = i * (n + 1) + j; T = np.vstack([np.stack([s, s + n + 1, s + n + 2], 1), np.stack([s, s + n + 2, s + 1], 1)]); N = P * [1, 0, 1]; N /= np.linalg.norm(N, axis=1)[:, None]; w = max(1, round(2 * np.pi * r / tex)); uv = np.stack([np.tile(a / 2 / np.pi * w, m), P[:, 1] / tex], 1)
        if keep is not None: c = P[T].mean(1); T = T[keep(np.arctan2(c[:, 2], c[:, 0]), c[:, 1])]
        H.put(mat, turn_in(P, T, N, uv))
    band("Bata", r0 - .012, y0, y0 + h - .10, 3.2); band("Lumut", r0 + .004, y0, y0 + h - .10, 1.1, lambda t, y: np.sin(2 * t + 1) + .7 * np.sin(5 * t + 2) + .5 * np.sin(11 * t + 14 * y) + (y0 + .33 - y) * 3.2 * np.sign(.1 + np.abs(y0 + .33 - y)) * .0 + np.abs(y - y0 - .34) * 5 > .72, 13)
    k = 26
    for i in range(k):
        t = 2 * np.pi * (i + .5) / k; d = A([np.cos(t), 0, np.sin(t)]); s = A([-np.sin(t), 0, np.cos(t)]); y = y0 + h - .10; w0, w1 = np.pi * r1 / k - .004, np.pi * (r0 + .035) / k - .004; v = [d * r + s * w * e + UPv * yy for yy in (y, y + .10 + g.uniform(-.006, .006)) for r, w in ((r1 - .01, w0), (r0 + .035, w1)) for e in (-1, 1)]; m = "Bata rim"
        for f_4 in ((4, 5, 7, 6), (2, 6, 7, 3), (0, 1, 5, 4), (0, 4, 6, 2), (1, 3, 7, 5)):
            c = [v[j] for j in f_4]; mid = sum(v) / 8; o = np.cross(c[1] - c[0], c[2] - c[0]) @ (sum(c) / 4 - mid); H.quad(m, *(c if o > 0 else c[::-1]), .5)
    M("Bata rim", image=weathered((146, 86, 64), .18, .5, 3, 4, 512), rough=.95); H.ring("Gelap", (0, y0, 0), [(h - .1, r0 + .02), (h - .1, r1)], 1., SEG) ; H.ring("Gelap", (0, y0, 0), [(h - .03, r1), (.05, r1)], 1.1, SEG); H.ring("Air", (0, y0 + .15, 0), [(0, r1), (0, 0)], 1., 24); [H.block(np.cos(b) * .5 - .22, np.cos(b) * .5 + .22, np.sin(b) * .5 - .22, np.sin(b) * .5 + .22, y0 + h) for b in np.arange(8) * np.pi / 4]
    PX, BY = r0 + .09, 1.86
    for s in (-1, 1):
        x = s * PX; H.plank(x - .065, x + .065, y0, BY + .20, -.055, .055, tex=.6, mat="Kayu", bevel=.014); H.block(x - .07, x + .07, -.06, .06, 2.); H.stones(x, .12, y0, 3, .06, .1, 5 + s)
        for i in range(2): H.creeper((x, y0, .062), X, [(-.05 + .1 * i, 0), (.05 - .1 * i, .5), (-.05 + .09 * i, 1.0), (.04 - .06 * i, 1.35 + .25 * i)], 3 * s + i + 9, .006, .065, 30, 2)
        H.creeper((x + s * .066, y0, 0), -Z * s, [(-.03, 0), (.04, .5), (-.03, 1.1), (.03, 1.5)], 17 + s, .006, .06, 26, 1)
    H.plank(-PX - .17, PX + .17, BY - .055, BY + .055, -.05, .05, "x", tex=.6, mat="Kayu", bevel=.016); H.wound(-.12, .12, BY, 0, .058, 8, .010); H.rope([(-.12, BY - .06, .05), (-.13, 1.4, .06), (-.15, y0 + .16, .05)]); hung(.10, .07, BY, y0 + h + .10, y0 + .10, mat="Seng karat", metal=True, r=.12, h=.22, bail=.15)
    # hand pump on a plinth
    M("Pompa", image=weathered((62, 88, 80), 0, .7, 0, 11, 256), rough=.5, metal=.35); px, pz = 1.08, .22; H.stoneblock("Lumut", px - .19, px + .19, y0, y0 + .40, pz - .19, pz + .19, .03, 1.); b = A([px, y0 + .40, pz]); H.turned("Pompa", b, UPv, [(0, 0), (0, .13), (.025, .13), (.03, .065), (.05, .058), (.30, .058), (.31, .085), (.34, .085), (.36, .078), (.56, .078), (.57, .10), (.60, .10), (.63, .07), (.66, .03), (.70, .028), (.70, 0)], 14 if LIGHT else 28)
    d = unit(A([[-.55, 0, .85]]))[0]; o = b + UPv * .44; tip = o + d * .235 - UPv * .085; H.bent("Pompa", [o + d * .06, o + d * .14 + UPv * .012, o + d * .20 - UPv * .015, tip], .030, 10, step=.03); H.turned("Pompa", tip + UPv * .012, -UPv, [(0, .036), (.022, .038), (.026, .022)], 14)
    e = -d; piv = b + UPv * .72 + e * .10; H.bent("Pompa", [b + UPv * .58 + e * .07, b + UPv * .66 + e * .11, piv], .017, 7, step=.03); H.pivot("Gagang", piv, openAngle=.62, axis="z"); H.bent("Pompa", [b + UPv * .75, piv + UPv * .035, piv + e * .12 + UPv * .05, piv + e * .27 - UPv * .02, piv + e * .33 - UPv * .20, piv + e * .33 - UPv * .37, piv + e * .37 - UPv * .42], .015, 7, "Gagang", step=.03); H.rod("Pompa", b + UPv * .68, b + UPv * .77, .012, 7)
    M("Air mancur", (.62, .80, .90), .08, alpha=.5, double=True); H.pivot("Air mengalir", (0, 0, 0), shown="open"); bx = A([tip[0], y0, tip[2]]); H.bucket(tuple(bx), .15, .27, "Seng karat", metal=True, water=.72, lean=1.3); H.turned("Air mancur", bx + UPv * .20, UPv, [(0, .026), (.05, .017), (tip[1] - y0 - .22, .020)], 12, "Air mengalir"); H.puddle(bx[0] - .1, bx[2] + .18, y0 + .004, .30, .20, 7); H.block(px - .2, px + .2, pz - .2, pz + .2, 1.2)
    [H.fern(x, z, y0, s, 12, i) for i, (x, z, s) in enumerate(((-1.22, .75, .34), (-.55, 1.22, .26), (-1.2, -.9, .3)))]; [H.tuft(x, z, y0 if abs(x) < S and abs(z) < S else 0, 18, .22, .11, i) for i, (x, z) in enumerate(((-1.30, .2), (-S - .04, 1.1), (.05, S + .05), (S + .05, .8), (.9, -S - .04), (-.9, .95), (.55, 1.25), (S, -S)))]
    size, use = (3.2, 2.1, 3.2), dict(on="Pompa air dan turunkan timba", off="Hentikan pompa")
H.finish(sys.argv[1], f"sumur-{KIND}", size, (0, 0, 2.6), kind="furniture", reach=.6, use=use, pace=2.2)
