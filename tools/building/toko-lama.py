"""Old street-side shop with a folding gate: one can walk in, and `use()` shuts the gate. .0108 m to a pixel of the front view."""
import sys
from bagian import *

H = Shop(); M, box = H.M, H.box; S = .0108; X = lambda u: (u - 412) * S; Y = lambda v: (701 - v) * S; Z = lambda u: (u - 1073) * S     # pixels of the front and the left view
M("Wall", image=stained((198, 194, 182), 3, amount=1.15), rough=.95); M("Trim", image=stained((184, 180, 168), 12, amount=1.0), rough=.95); M("Foot", image=stained((128, 122, 112), 5, amount=1.4), rough=.95); M("Inner", image=stained((176, 174, 166), 8, amount=.6), rough=.95)
M("Mosaic", image=tiles((150, 172, 206), 512, 6, 6, line=.72, joint=.008, vary=.035), rough=.3, coat=.3); M("Floor", image=tiles((206, 200, 186), 512, 4, 4, line=.62, joint=.008, vary=.02, seed=8), rough=.45); M("Gate", image=image((38, 92, 140), noise(256, (30, .04), (1.5, .03))), rough=.5, metal=.15); M("Dark", (.030, .075, .13), .6)
M("Metal", (.40, .42, .44), .4, .8); M("White", (.80, .80, .78), .45); M("Roof", image=stained((150, 146, 136), 21, amount=1.5), rough=.95); M("Back", image=stained((206, 196, 184), 14, 256, amount=.6), rough=.8, double=True); H.lamp("Lamp", (.93, .95, .92), (1, .97, .88), 1.8)
T = 3.4; x0, x1, c0, c1 = X(166), X(658), X(142), X(683); zb, zf = Z(797), Z(1238); fl = Y(657); top, can, cb = Y(290), Y(347), Y(398); wall = .16; px = .40      # floor, parapet, canopy; the pillars are px wide

# --- steps and floor --------------------------------------------------------------------------------------------------
box("Foot", c0, c1, 0, fl * .5, .0, zf + .13, T, .5, skip="bt"); H.sheet("Floor", rect(0, 0, c1 - c0, zf + .13), (c0, fl * .5, zf + .13), R, B, 1.6, .5)
box("Foot", c0 + .11, c1 - .11, fl * .5, fl, .0, zf - .20, T, .5, skip="bt"); H.sheet("Floor", rect(0, 0, c1 - c0 - .22, zf - .20), (c0 + .11, fl, zf - .20), R, B, 1.6, .5)
H.floor(c0, c1, 0, zf + .13, fl * .5); H.floor(c0 + .11, c1 - .11, -.3, zf - .20, fl); H.floor(x0, x1, zb, 0, fl)

# --- the room -----------------------------------------------------------------------------------------------------------
hh = top - fl; w = x1 - x0
H.sheet("Wall", rect(0, 0, -zb, top), (x0, 0, zb), F, UP, T, .6); H.sheet("Wall", rect(0, 0, -zb, top), (x1, 0, 0), B, UP, T, .6); H.sheet("Wall", rect(0, 0, w, top), (x1, 0, zb), L, UP, T, .6)
for o, a, l in (((x0 - .03, 0, zb - .03), F, -zb + .03), ((x1 + .03, 0, 0), B, -zb + .03), ((x1 + .03, 0, zb - .03), L, w + .06)):
    H.sheet("Foot", rect(0, 0, l, Y(673)), o, a, UP, T, .5); H.sheet("Foot", rect(0, 0, l, .03), np.array(o) + [0, Y(673), 0], a, np.cross(UP, a), T)
ix0, ix1, iz = x0 + wall, x1 - wall, zb + wall; ce = Y(410)
H.sheet("Floor", rect(0, 0, ix1 - ix0, -iz + .02), (ix0, fl, .02), R, B, 1.6, .5); H.sheet("Inner", rect(0, 0, ix1 - ix0, ce - fl), (ix0, fl, iz), R, UP, 2.6, .5); H.sheet("Inner", rect(0, 0, -iz, ce - fl), (ix0, fl, 0), B, UP, 2.6, .5); H.sheet("Inner", rect(0, 0, -iz, ce - fl), (ix1, fl, iz), F, UP, 2.6, .5); H.sheet("Inner", rect(0, 0, ix1 - ix0, -iz), (ix0, ce, iz), R, F, 2.6, .5)
box("White", -.62, .62, ce - .07, ce, -1.6, -1.53); H.rod("Lamp", (-.58, ce - .095, -1.565), (.58, ce - .095, -1.565), .018, 10)
for s, x in ((-1, x0), (1, x1 - px)):                                # pillars, taller than the parapet
    box("Trim", x, x + px, 0, top + .02, -.30, .05, T, .6); box("Trim", x - .04, x + px + .04, top + .02, Y(275) + .02, -.34, .09, T)
g0, g1 = x0 + px, x1 - px; gt, lt = Y(449), Y(420)                     # gate height, top of the lattice above it
box("Trim", g0, g1, lt, cb + .02, -.22, -.02, T, .6); H.sheet("Mosaic", rect(0, 0, g1 - g0, top - can), (g0, can, -.02), R, UP, .9); box("Trim", x0, x1, top, Y(275), -.24, .04, T, .8)
for y in (gt, lt - .035):
    box("Gate", g0, g1, y, y + .035, -.13, -.07)
k = 26
for i in range(k):                                                     # crossed bars over the gate
    a, b = g0 + (g1 - g0) * i / k, g0 + (g1 - g0) * (i + 1) / k
    H.rod("Gate", (a, gt + .035, -.10), (b, lt - .035, -.10), .009, 5); H.rod("Gate", (b, gt + .035, -.10), (a, lt - .035, -.10), .009, 5)
box("Dark", g0, g1, gt - .012, gt, -.14, -.06); box("Metal", g0, g1, fl, fl + .008, -.115, -.085); half = (g1 - g0) / 2; sc = .69
for n_, o, h_ in (("GateL", g0, 0), ("GateR", 0, 1)):
    H.gate(n_, (o + (0 if h_ == 0 else (g0 + g1) / 2), fl + .012, -.10), R, half, gt - fl - .02, hinge=h_, scale=sc, pleat=.085, deep=.05, lattice=False)
    for i in range(int(half / .17)):                                     # the punched pattern near the top
        x = (o if h_ == 0 else (g0 + g1) / 2) + half * (i + .5) / int(half / .17)
        for j in range(3):
            H.turned("Dark", (x, gt - .20 - j * .062, -.10 + .027), F, [(.0, .027), (.004, .027), (.004, .019), (0, .019)], 10, node=n_); H.rod("Dark", (x - .012, gt - .20 - j * .062, -.072), (x + .012, gt - .20 - j * .062, -.072), .004, 4, n_)
H.pail(X(462), fl, -.62)

# --- canopy with its tiles, brackets and one round column ------------------------------------------------------------------
box("Trim", c0, c1, cb, can, -.28, zf, T, .6, skip="fbt")
H.sheet("Mosaic", rect(0, 0, c1 - c0, can - cb), (c0, cb, zf), R, UP, .9); box("Trim", c0 - .05, c1 + .05, can, Y(334), .0, zf + .05, T, .6); H.sheet("Roof", rect(0, 0, c1 - c0, zf), (c0, Y(334) + .001, zf), R, B, 3.)
for s, x in ((-1, x0), (1, x1)):                                     # the band runs back along the sides
    a, b = sorted((x, x + s * .26)); box("Trim", a, b, cb, can, zb, -.28, T, .6, skip="t"); a, b = sorted((x - s * .02, x + s * .31)); box("Trim", a, b, can, Y(334), zb - .05, .0, T, .6)
for x in (x0 + .02, x1 - .22):
    p = [np.array(v, float) for v in ((x, cb, .05), (x, cb - .27, .05), (x, cb, 1.55))]; e = np.array([.20, 0, 0]); H.quad("Trim", p[1], p[1] + e, p[2] + e, p[2], T); H.put("Trim", turn_in([p[0], p[1], p[2]], [(0, 1, 2)], np.tile([-1., 0, 0], (3, 1)), [(0, 0), (0, .1), (.4, 0)])); H.put("Trim", turn_in([p[0] + e, p[2] + e, p[1] + e], [(0, 1, 2)], np.tile([1., 0, 0], (3, 1)), [(0, 0), (.4, 0), (0, .1)]))
cx, cz = X(531), zf - .36; n = 512; y, x = np.mgrid[:n, :n] / n; rust = np.clip(noise(n, (14, .5), (4, .3), seed=6) + 12 * np.clip(y - .82, 0, 1) - 1.2, 0, 1)[..., None]
col = np.asarray(stained((196, 190, 178), 17, n, amount=.8), float); M("Column", image=Image.fromarray((col * (1 - .6 * rust) + np.array((104, 74, 48)) * .6 * rust).astype(np.uint8)), rough=.9)
a = np.linspace(0, 2 * np.pi, 33); ys = np.linspace(fl * .5, cb, 6); g = np.array([np.stack([cx + .17 * np.cos(a), 0 * a + v, cz - .17 * np.sin(a)], 1) for v in ys]); nn = np.tile(np.stack([np.cos(a), 0 * a, -np.sin(a)], 1), (6, 1)); uv = np.stack(np.meshgrid(np.linspace(0, 1, 33), np.linspace(0, 1, 6)), 2).reshape(-1, 2); i, j = (v.ravel() for v in np.meshgrid(range(5), range(32), indexing="ij")); q = i * 33 + j; H.put("Column", turn_in(g.reshape(-1, 3), np.vstack([np.stack([q, q + 1, q + 34], 1), np.stack([q, q + 34, q + 33], 1)]), nn, uv))

# --- roof -----------------------------------------------------------------------------------------------------------------------
H.sheet("Roof", rect(0, 0, w - .3, -zb - .3), (x0 + .15, top - .42, -.15), R, B, 3.6)
for o, a, l in (((x0 + .15, top - .42, -.2), B, -zb - .3), ((x1 - .15, top - .42, zb + .15), F, -zb - .3), ((x0 + .15, top - .42, zb + .15), R, w - .3), ((x1 - .15, top - .42, -.22), L, w - .3)):
    H.sheet("Wall", rect(0, 0, l, .5), o, a, UP, T)
for q in ((x0 - .05, x0 + .16, zb - .05, -.2), (x1 - .16, x1 + .05, zb - .05, -.2), (x0 - .05, x1 + .05, zb - .05, zb + .16)):
    box("Trim", *q[:2], top, Y(275), *q[2:], T, .8)

# --- the old banner: its corner has come loose and hangs over, showing the back ------------------------------------------------------
W_, H_ = 1300, 300; im = Image.new("RGB", (W_, H_), (188, 42, 48)); r = np.random.default_rng(4); q = ImageDraw.Draw(im); q.text((560, 128), "Butut", (246, 238, 226), ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", 250), "mm"); q.text((560, 262), "SEPATU LAMA, RASA BARU", (246, 238, 226), ImageFont.truetype(BOLD, 40), "mm")
a = np.asarray(im, float); fade = np.clip(noise(1300, (30, .8), (6, .4), seed=9)[:H_] - .5, 0, 1.2)[..., None] * .42; im = Image.fromarray((a * (1 - fade) + np.array((214, 160, 148)) * fade).astype(np.uint8)); M("Iklan", image=im, rough=.8, double=True)
bx = lambda u, v: np.array([X(u), Y(v)]); bz = zf + .05
def cloth(mat, corners, bulge, uvs, m=26, k=10, base=0.):
    (p0, p1, p2, p3) = (np.array(c, float) for c in corners); u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, k)); s, t = u[..., None], v[..., None]; f2 = lambda a, b, c, d: (a * (1 - s) + b * s) * (1 - t) + (d * (1 - s) + c * s) * t
    xy = f2(p0, p1, p2, p3); xy[..., 1] += .022 * np.sin(np.pi * u) * (2 * v - 1) + .012 * np.sin(u * 23) * (v < .05); z = bz + base + bulge(u, v); g = np.dstack([xy, z]); du, dv = np.gradient(g, axis=1), np.gradient(g, axis=0); nn = unit(np.cross(du, dv).reshape(-1, 3)); i, j = (c.ravel() for c in np.meshgrid(range(k - 1), range(m - 1), indexing="ij")); q = i * m + j
    H.put(mat, turn_in(g.reshape(-1, 3), np.vstack([np.stack([q, q + 1, q + m + 1], 1), np.stack([q, q + m + 1, q + m], 1)]), nn, f2(*(np.array(c, float) for c in uvs)).reshape(-1, 2)))
wave = lambda u, v: .015 + .030 * np.sin(np.pi * u) + .022 * np.sin(u * 15 + v * 2.5) * (1 - v * .5) + .05 * (1 - v)
full = lambda c: ((c[0] - 238) / 420, (408 - c[1]) / 72)
cs = [(240, 408), (578, 408), (497, 337), (238, 336)]; cloth("Iklan", [bx(*c) for c in cs], wave, [full(c) for c in cs])
cs = [(578, 407), (612, 436), (640, 398), (497, 337)]; cloth("Back", [bx(*c) for c in cs], lambda u, v: .05 + .13 * np.sin(np.pi * u * .5) + .03 * np.sin(v * 3 + u * 2), [(0, 0), (1, 0), (1, 1), (0, 1)], 12, 10)

for q in ((x0, ix0, zb, .05), (ix1, x1, zb, .05), (x0, x1, zb, iz)):
    H.block(*q, top)
m = half * sc; H.block(g0, g0 + m, -.17, -.03, gt); H.block(g1 - m, g1, -.17, -.03, gt); H.block(x0, g0, -.3, .05, top); H.block(g1, x1, -.3, .05, top); H.block(cx - .17, cx + .17, cz - .17, cz + .17, cb); H.info["shut"] = [[round(g0 + m, 3), round(g1 - m, 3), -.17, -.03, round(gt, 3)]]
H.finish(sys.argv[1], "toko-lama", (c1 - c0 + .1, Y(275), zf - zb), (.2, 0, zf + 1.7), use=dict(on="Buka toko", off="Tutup toko"), open=True, plain=("Iklan", "Back", "Gate"))
