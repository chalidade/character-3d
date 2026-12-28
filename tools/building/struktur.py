"""What stalls, carts and tents are built of: bodies with panels, posts, zinc and plank roofs, cloth awnings and tents, glass cases, signs.
Everything stands round the origin, x along the front, +z towards the customer. Same rules as perkakas.py."""
from alat import *

WIDE, HIGH = np.array(R, float), np.array(UP, float)


# --- signs ---------------------------------------------------------------------------------------------------------------------------------
def nama(words, sub=None, back=(240, 226, 192), ink=(128, 40, 30), w=1024, h=200, edge=(112, 74, 46), wood_=False, rule=True):
    """A sign: one or more lines of large letters and a small line, on paint or on boards."""
    L_ = [words] if isinstance(words, str) else list(words); im = (wood(back, seed=5) if wood_ else image(back, noise(512, (90, .04), (7, .02), (1.5, .015), seed=len(L_[0])))).resize((w, h)); d = ImageDraw.Draw(im); tot = len(L_) + (.55 if sub else 0); y = h * .10; u = h * .80 / tot
    for i, t in enumerate(L_):
        s = next(q for q in range(int(u * .98), 8, -1) if d.textlength(t, font=pt(q, BLACK)) < w * .90); d.text((w / 2, y + u * .52), t, ink, pt(s, BLACK), "mm"); y += u
    if sub:
        s = next(q for q in range(int(u * .46), 8, -1) if d.textlength(sub, font=pt(q)) < w * .88); d.text((w / 2, y + u * .24), sub, tuple(int(c * .75) for c in ink), pt(s), "mm")
    if rule:
        k = max(4, h // 32); d.rectangle((k, k, w - k, h - k), outline=edge, width=max(3, h // 50))
    return im


@part
def papan(H, key, words, w, h, sub=None, depth=.022, frame="Wood", glow=0, both=False, **k):
    """A sign standing on y = 0 against z = 0, its face to +z. Its picture is a material of its own, to be swapped."""
    H.box(frame, -w / 2, w / 2, 0, h, 0, depth); m = .010; n = 1024; H.pic("Papan " + key, lambda: nama(words, sub, w=n, h=int(n * h / w), **k), (-w / 2 + m, m, depth + .0012), R, w - 2 * m, h - 2 * m, glow=glow)
    if both:
        H.pic("Papan " + key, None, (w / 2 - m, m, -.0012), L, w - 2 * m, h - 2 * m, glow=glow)


# --- bodies ----------------------------------------------------------------------------------------------------------------------------------
@part
def panel(H, mat, o, a, w, h, boards=True, t=.018, pitch=.115):
    """A wall seen from both sides, of upright boards or flat; its outside at o."""
    o, a = np.array(o, float), np.array(a, float); n = np.cross(a, HIGH)
    if boards:
        c = max(1, round(w / pitch)); p = w / c
        for i in range(c):
            q = o + a * (i * p + .0025); H.solid(mat, rect(0, 0, p - .005, h), q - n * t, a, UP, t, back=True, tex=.42, grid=.16)
        H.sheet("Dark", rect(0, 0, w, h), o - n * t * .6, a, UP, 1.)
    else:
        H.solid(mat, rect(0, 0, w, h), o - n * t, a, UP, t, back=True, tex=1., grid=.16)


@part
def badan(H, w, d, y0, h, frame="Wood", body="Panel", boards=True, back="rak", bar=.045, open_=None, pitch=.115, front=True, inner=None):
    """The lower half of a cart or counter: a frame of bars with panels between. back: rak (open with a shelf and drawers), pintu, tutup or None.
    open_: (x0, x1) of the front where one looks inside."""
    b = bar; X, Z = w / 2, d / 2; y1 = y0 + h
    for x in (-X, X - b):
        for z in (-Z, Z - b):
            H.box(frame, x, x + b, y0, y1, z, z + b)
    for y in (y0, y1 - b):
        for z in (-Z, Z - b):
            H.box(frame, -X + b, X - b, y, y + b, z, z + b)
        for x in (-X, X - b):
            H.box(frame, x, x + b, y, y + b, -Z + b, Z - b)
    H.box(inner or frame, -X + b, X - b, y0 + b * .5, y0 + b, -Z + b, Z - b); i = .010; ph = h - 2 * b
    if front:
        for a, c in ([(-X + b, X - b)] if not open_ else [q for q in ((-X + b, open_[0]), (open_[1], X - b)) if q[1] - q[0] > .06]):
            H.panel(body, (a, y0 + b, Z - i), R, c - a, ph, boards, pitch=pitch)
        for x in open_ or ():
            if -X + 2 * b < x < X - 2 * b:
                H.box(frame, x - b / 2, x + b / 2, y0 + b, y1 - b, Z - b, Z)
    H.panel(body, (X - i, y0 + b, Z - b), B, d - 2 * b, ph, boards, pitch=pitch); H.panel(body, (-X + i, y0 + b, -Z + b), F, d - 2 * b, ph, boards, pitch=pitch)
    if back == "tutup":
        H.panel(body, (X - b, y0 + b, -Z + i), L, w - 2 * b, ph, boards, pitch=pitch)
    elif back == "pintu":
        n = max(2, round(w / .45)); p = (w - 2 * b) / n
        for k in range(n):
            x = -X + b + p * k; H.P(x + .006, x + p - .006, y0 + b + .006, y1 - b - .006, -Z + .004, -Z + .022, "y", inner or body, .004); H.turned("Steel", (x + (p - .05 if k % 2 == 0 else .05), y0 + h * .55, -Z + .004), B, [(0, .010), (.018, .010), (.019, 0)], 10)
    elif back == "rak":
        m = inner or frame; H.box(m, open_[1] if open_ else -X + b, X - b, y0 + h * .42, y0 + h * .42 + .018, -Z + .02, Z - .05); H.box(m, -.012, .012, y0 + h * .42, y1 - b, -Z + .01, Z - .05)
        for s in (-1, 1):
            c = s * (X - b) / 2; k = (X - b) - .02; H.P(c - k / 2, c + k / 2, y1 - b - .15, y1 - b - .006, -Z + .004, -Z + .022, "x", inner or body, .004); H.turned("Steel", (c, y1 - b - .078, -Z + .004), B, [(0, .012), (.018, .012), (.019, 0)], 10)
    H.block(-X, X, -Z, Z, y1)


@part
def meja(H, w, d, y, t=.035, mat="Top"):
    """A counter top, its upper face at y."""
    n = max(1, round(d / .24)); p = d / n; [H.P(-w / 2, w / 2, y - t, y, -d / 2 + p * i + (.0012 if i else 0), -d / 2 + p * (i + 1) - .0012, mat=mat, bevel=.004) for i in range(n)] if mat not in ("Ash", "Steel", "Tin") else H.soft(mat, (0, y - t / 2, 0), (w, t, d), .008, .8)


@part
def tiang4(H, w, d, y0, y1, mat="Wood", t=.045, back=None):
    """Four posts at the corners of w by d; back: another top for the two at the back."""
    for x in (-1, 1):
        for z in (-1, 1):
            u, v = x * (w / 2 - t / 2), z * (d / 2 - t / 2); H.box(mat, u - t / 2, u + t / 2, y0, y1 if z > 0 or back is None else back, v - t / 2, v + t / 2)


@part
def kotak_isi(H, w, d, h, n=2, mat="Crate"):
    """Crates and tins on a shelf inside a cart."""
    for i in range(n):
        x = (i - (n - 1) / 2) * w / n; k = w / n * .82
        for q in range(3):
            H.box(mat, x - k / 2, x + k / 2, h * q / 3 + .004, h * (q + 1) / 3 - .006, d / 2 - .012, d / 2); H.box(mat, x - k / 2, x + k / 2, h * q / 3 + .004, h * (q + 1) / 3 - .006, -d / 2, -d / 2 + .012)
        [H.box(mat, x + s * k / 2 - .008, x + s * k / 2 + .008, 0, h, -d / 2, d / 2) for s in (-1, 1)]; H.box(mat, x - k / 2, x + k / 2, .0, .012, -d / 2, d / 2)


@part
def dorongan(H, x, y, z, l=.40, mat="Wood", bar_=True):
    """Two shafts to push with, sticking out to -x from x."""
    for s in (-1, 1):
        H.bent(mat, [(x + .25, y, s * z), (x, y, s * z), (x - l + .06, y + .012, s * z), (x - l, y + .002, s * z)], .023, 9, step=.1)
    if bar_:
        H.rod(mat, (x - l + .09, y + .008, -z), (x - l + .09, y + .008, z), .018, 9)


@part
def roda(H, x, z, r, spokes=24, names=("RodaDepan", "RodaBelakang")):
    """A pair of spoked wheels on both sides of a cart, with their axle."""
    H.wheel(names[0], x, z, r, 1, spokes); H.wheel(names[1], x, -z, r, -1, spokes); H.rod("Iron", (x, r, -z), (x, r, z), .013, 8)


@part
def kastor(H, x, y, z, r=.08, yaw=.4):
    """A swivel caster under a plate at height y."""
    H.caster(x, z, y, r, yaw)


# --- roofs --------------------------------------------------------------------------------------------------------------------------------------
@part
def pelana(H, w, d, ye, yr, mat="Zinc", ox=.18, oz=.22, wood="Wood", gable="Panel", under=True, boards=True, cap=True, thick=.03):
    """A gable roof over w by d with its ridge along x; ye, yr: the height of eaves (over the posts) and ridge."""
    s = (yr - ye) / (d / 2); Z = d / 2 + oz; y0 = ye - oz * s; l = np.hypot(Z, yr - y0); X = w / 2 + ox; zinc = mat.startswith("Zinc")
    for e in (1, -1):
        o = np.array([-X * e, y0 + .03, Z * e]); a = np.array([e, 0, 0.]); b = np.array([0, yr - y0, -Z * e]) / l
        if zinc:
            H.zinc(o, a, b, 2 * X, l, mat)
        else:
            n = max(2, round(l / .16)); p = l / n; m = np.cross(a, b)
            for i in range(n):
                H.solid(mat, rect(0, 0, 2 * X, p - .004), o + b * p * i, a, b, thick, back=True, tex=.42)
    if zinc and cap:
        k = np.array([[(-X * 1.004 + 2 * X * 1.004 * u, yr + .042 - abs(v) * s * .10 + .012, v * .10) for u in (0, 1)] for v in (1, .4, 0, -.4, -1)]); H.put(mat, turn_in(*skin(k, False, True)))
    if under:
        for x in np.linspace(-w / 2 + .03, w / 2 - .03, max(2, round(w / .8) + 1)):
            [H.beam(wood, (x, y0 - .02, e * Z * .97), (x, yr - .025, 0), .032, .045, R) for e in (1, -1)]
        for e in (1, -1):
            H.box(wood, -X + .02, X - .02, y0 - .010, y0 + .025, e * (Z - .03) - .014, e * (Z - .03) + .014); H.box(wood, -w / 2, w / 2, ye - .055, ye - .005, e * (d / 2 - .025) - .02, e * (d / 2 - .025) + .02)
        H.box(wood, -X + .02, X - .02, yr - .065, yr - .015, -.02, .02)
    if gable:
        for e in (1, -1):
            x = e * (w / 2 - .02); q = d / 2
            if boards:
                n = max(2, round((yr - ye) / .11)); g = Polygon([(-q, 0), (q, 0), (0, yr - ye)]); [H.solid(gable, unary_union(p), (x, ye - .01, 0), np.array(B) * e, UP, .014, back=True, tex=.42) for i in range(n) for p in [g.intersection(rect(-q, (yr - ye) * i / n, q, (yr - ye) * (i + 1) / n - .004))] if p.area > 1e-5]
            else:
                H.solid(gable, Polygon([(-q, 0), (q, 0), (0, yr - ye)]), (x, ye - .01, 0), np.array(B) * e, UP, .014, back=True)
            [H.beam(wood, (x + e * (ox - .02), y0 + .002, k * Z), (x + e * (ox - .02), yr + .002, 0), .022, .085, R) for k in (1, -1)]


@part
def miring(H, w, d, yb, yf, mat="Zinc", ox=.12, ob=.10, of=.25, wood="Wood", beams=None, thick=.03):
    """A lean-to roof over w by d: yb and yf are its heights over the back and the front posts."""
    s = (yf - yb) / d; z0, z1 = -d / 2 - ob, d / 2 + of; y = lambda z: yb + s * (z + d / 2); p, q = np.array([0, y(z0), z0]), np.array([0, y(z1), z1]); l = np.linalg.norm(q - p); b = (p - q) / l; X = w / 2 + ox
    if mat.startswith("Zinc"):
        H.zinc(q + [-X, .030, 0], np.array(R, float), b, 2 * X, l, mat)
    else:
        n = max(2, round(l / .16)); k = l / n; [H.solid(mat, rect(0, 0, 2 * X, k - .004), q + [-X, 0, 0] + b * k * i, R, b, thick, back=True, tex=.42) for i in range(n)]
    for x in np.linspace(-w / 2 + .03, w / 2 - .03, beams or max(2, round(w / .8) + 1)):
        H.beam(wood, p + [x, -.025, .03], q + [x, -.025, -.03], .034, .048, R)
    for z in (z0 + .03, z1 - .03):
        H.box(wood, -X + .02, X - .02, y(z) - .012, y(z) + .020, z - .015, z + .015)


@part
def tenda_depan(H, w, l=.55, drop=.24, mat="Awning", rep=.60, flap=.13, scallop=True, arms=True, arm="Steel", n=None):
    """A cloth awning: hinged along x at the origin, running down to +z, with a hanging edge."""
    n = n or max(4, round(w / .115)); x = np.linspace(-w / 2, w / 2, n * 6 + 1); u = (x + w / 2) / rep; rows, uv = [], []
    for v in np.linspace(0, 1, 4):
        rows.append(np.stack([x, 0 * x - drop * v - .012 * np.sin(np.pi * v), 0 * x + l * v], 1)); uv.append(np.stack([u, 0 * u + v * .8], 1))
    for v in (.5, 1.):
        k = 1 - .30 * (1 - np.abs(np.sin(np.pi * n * (x + w / 2) / w)) ** .6) * scallop; rows.append(np.stack([x, -drop - flap * v * (k if v == 1 else 1) + 0 * x, 0 * x + l + .012 * v], 1)); uv.append(np.stack([u, 0 * u + .8 + .2 * v], 1))
    p, t, q, _ = skin(np.array(rows), False, True); g = np.concatenate(uv); H.put(mat, turn_in(p, t, q, np.concatenate([g] * (len(p) // len(g)))))
    for s in (-1, 1):
        if arms:
            H.rod(arm, (s * (w / 2 - .02), -drop - .06, .01), (s * (w / 2 - .02), -drop - .012, l), .010, 7)
    if arms:
        H.rod(arm, (-w / 2, -drop - .008, l), (w / 2, -drop - .008, l), .011, 8)


@part
def terpal(H, grid, mat="TarpBlue", tex=1.0, sag=.0, seed=1, both=True):
    """A sheet of cloth through a grid of points (rows by columns), its picture laid over it once per `tex` of the sheet."""
    g = np.array(grid, float); m, n = g.shape[:2]; a, b = 5, 5; i = np.linspace(0, m - 1, (m - 1) * a + 1); j = np.linspace(0, n - 1, (n - 1) * b + 1); I, J = np.meshgrid(i, j, indexing="ij"); i0, j0 = np.minimum(I.astype(int), m - 2), np.minimum(J.astype(int), n - 2); u, v = (I - i0)[..., None], (J - j0)[..., None]
    p = g[i0, j0] * (1 - u) * (1 - v) + g[i0 + 1, j0] * u * (1 - v) + g[i0, j0 + 1] * (1 - u) * v + g[i0 + 1, j0 + 1] * u * v; r = np.random.default_rng(seed); p[..., 1] -= sag * (4 * u * (1 - u) + 4 * v * (1 - v))[..., 0] / 2; k = np.pi * 2; p[1:-1, 1:-1] += np.stack([0 * I, .010 * np.sin(I * 2.1 + seed) * np.sin(J * 3.3), .008 * np.sin(J * 2.6 + seed)], -1)[1:-1, 1:-1]
    q, t, nn, _ = skin(p, False, both); uv = np.stack([J / (n - 1) / tex, I / (m - 1) / tex], -1).reshape(-1, 2); H.put(mat, turn_in(q, t, nn, np.concatenate([uv] * (len(q) // len(uv)))))


@part
def atap_terpal(H, w, d, ye, yr, mat="TarpBlue", ox=.18, oz=.25, hem=.16, sag=.05, seed=1, bays=3):
    """A tarpaulin over a ridge pole along x, sagging between its poles, with a loose hem."""
    s = (yr - ye) / (d / 2); X = w / 2 + ox; x = np.linspace(-X, X, bays + 1); k = lambda y, z, e=0.: [(u, y - e * abs(np.sin(i * 2.3 + seed)), z) for i, u in enumerate(x)]; Z = d / 2 + oz
    H.terpal([k(ye - oz * s - hem, Z + .02, .05), k(ye - oz * s, Z), k(ye, d / 2), k(yr, 0), k(ye, -d / 2), k(ye - oz * s, -Z), k(ye - oz * s - hem, -Z - .02, .05)], mat, 1., sag, seed)


@part
def dinding_terpal(H, w, h, mat="TarpOrange", seed=2, wave=.05, tex=1.):
    """A tarpaulin wall in the x-y plane, standing on y = 0, hanging in soft folds."""
    x = np.linspace(-w / 2, w / 2, max(3, round(w / .45) + 1)); H.terpal([[(u, h * v, wave * np.sin(i * 2.4 + seed) * (1 - v) ** .5 * 1.) for i, u in enumerate(x)] for v in (0, .5, 1.)], mat, tex, 0, seed)


# --- cases and shelves ----------------------------------------------------------------------------------------------------------------------------
@part
def etalase(H, w, d, h, shelves=2, fill=(), frame="Steel", lean=0., base=True, bar=.012, back=False):
    """A glass case standing on y = 0. fill: for each shelf, from below, a function (H, w, d) that lays things on it."""
    b = bar; X, Z = w / 2, d / 2; T = Z - lean
    for x in (-X, X):
        for z, zt in ((-Z, -Z), (Z, T)):
            H.rod(frame, (x, 0, z), (x, h, zt), b, 4)
        for y, z in ((b, Z), (h, T)):
            H.rod(frame, (x, y, -Z), (x, y, z), b, 4)
        H.sheet("Glass", Polygon([(-Z, 0), (Z, 0), (T, h), (-Z, h)]), (x, 0, 0), F, UP)
    for y, z in ((b, Z), (h, T)):
        [H.rod(frame, (-X, y, k), (X, y, k), b, 4) for k in (-Z, z)]
    H.quad("Glass", (-X, 0, Z), (X, 0, Z), (X, h, T), (-X, h, T)); H.quad("Glass", (-X, h, T), (X, h, T), (X, h, -Z), (-X, h, -Z)); H.box(frame, -X, X, 0, .012, -Z, Z)
    for i in range(shelves):
        y = .014 + (h - .02) * i / shelves; q = Z - lean * y / h - .02
        if i:
            H.box("Glass", -X + .01, X - .01, y - .006, y, -Z + .01, q); H.rod(frame, (-X, y - .003, q), (X, y - .003, q), .005, 4)
        if i < len(fill) and fill[i]:
            with H.at(0, y, (q - Z) / 2 + .0, solid=False):
                fill[i](H, w - .05, q + Z - .05)


def jejer(n, draw, rows=1, jitter=0.):
    """Lay the same thing in n places next to each other, in rows, over the space of a shelf."""
    def lay(H, w, d):
        for j in range(rows):
            for i in range(n):
                with H.at((i - (n - 1) / 2) * w / n, 0, (j - (rows - 1) / 2) * d / rows, H.r.uniform(-1, 1) * jitter, solid=False):
                    draw(H)
    return lay


def nampan(what, n=2, h=.0):
    return lambda H, w, d: [H.nampan_at(what, (i - (n - 1) / 2) * w / n, w / n - .02, d - .02) for i in range(n)]


@part
def nampan_at(H, what, x, w, d):
    """A tray filled with one food, sized to its shelf."""
    with H.at(x, 0, 0, solid=False):
        if what in DISH:
            H.dish(what, 0, 0, 0, w, d)
        else:
            H.tray(0, 0, 0, w, d, .024); a, b = max(2, int(w / .066)), max(1, int(d / .075))
            for l in range(2):
                for i in range(a - l):
                    for j in range(b - l * (b > 1)):
                        p = ((i - (a - l - 1) / 2) * (w - .02) / a, .022 + l * .028, (j - (b - l * (b > 1) - 1) / 2) * (d - .02) / b)
                        if what in ("Tofu", "Butter", "Choc", "Pancake"):
                            H.P(p[0] - .026, p[0] + .026, p[1] - .016, p[1] + .016, p[2] - .028, p[2] + .028, mat=what, bevel=.005)
                        elif what == "Drum":
                            H.drumstick(np.array(p) + [0, .01, 0], H.r.uniform(-.4, .4) + 1.2, .8) if j == 0 or l == 0 else None
                        else:
                            H.lump(what, p, .074, .031, H.r.uniform(0, 3), H.r.uniform(-.2, .2), .5, i * 7 + j + l, .12)


@part
def rak_dinding(H, w, h, d=.22, levels=3, mat="Wood", fill=None):
    """Open shelves with their back at z = 0; fill(H, level, width)."""
    for s in (-1, 1):
        H.box(mat, s * w / 2 - .012, s * w / 2 + .012, 0, h, 0, d)
    for i in range(levels):
        y = h * i / (levels - .4 if levels > 1 else 1); H.box(mat, -w / 2, w / 2, y, y + .018, 0, d)
        if fill:
            with H.at(0, y + .018, d / 2, solid=False):
                fill(H, i, w - .05)


@part
def renteng(H, n=5, strips=4, gap=.10, k=0, up=None):
    """Strips of sachets hanging from y = 0, side by side along x."""
    for i in range(strips):
        H.strip((i - (strips - 1) / 2) * gap, 0, 0, i + k, n)


@part
def gantung_alat(H, w=.4, kinds=("sutil", "centong", "serokan")):
    """A rail with hooks and tools hanging from it, the rail at the origin."""
    H.rod("Steel", (-w / 2, 0, 0), (w / 2, 0, 0), .006, 7)
    for i, k in enumerate(kinds):
        with H.at((i - (len(kinds) - 1) / 2) * w / len(kinds), -.30, 0, 90, roll=0, solid=False):
            with H.at(0, 0, 0, 0, roll=90, solid=False):
                {"sutil": lambda: H.sutil(.29, .07), "centong": lambda: H.centong(.22, .040), "serokan": lambda: H.serokan(.29, .055)}[k]()


@part
def termos_air(H, mat="Dark", h=.42, r=.12):
    """A drinks barrel of steel and black plastic with a tap."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, r), (.05, r), (.05, r * .96)], 28); H.lathe("Ash", (0, .05, 0), [(0, r * .95), (h * .66, r * .95)], 30); H.lathe(mat, (0, .05 + h * .66, 0), [(0, r), (.03, r), (.05, r * .85), (.06, .03), (.08, .03), (.082, 0)], 28); H.turned("Black", (0, .09, r * .95), F, [(0, .014), (.045, .014), (.046, 0)], 10); H.rod("Black", (0, .09, r + .030), (0, .06, r + .034), .010, 8); H.rod("Red", (0, .10, r + .028), (0, .128, r + .034), .006, 6); H.box("Sky", -.006, .006, .10, h * .60, r * .95, r * .955)


@part
def blender(H):
    H.soft("Dark", (0, .055, 0), (.14, .11, .14), .015, .3); H.turned("Steel", (0, .05, .070), F, [(0, .018), (.012, .016), (.013, 0)], 14); H.lathe("Clear", (0, .11, 0), [(0, .045), (.18, .070)], 20); H.lathe("Milk", (0, .112, 0), [(0, 0), (0, .042), (.07, .052), (.071, 0)], 18); H.lathe("Dark", (0, .29, 0), [(0, .072), (.02, .072), (.022, .03), (.035, .03), (.036, 0)], 20)


@part
def mesin_kopi(H, w=.42):
    """An espresso machine with two groups."""
    H.soft("Ash", (0, .20, -.04), (w, .32, .26), .02, .4); H.box("Dark", -w / 2 + .02, w / 2 - .02, .0, .05, -.15, .20); H.box("Steel", -w / 2 + .03, w / 2 - .03, .05, .056, .06, .19); H.soft("Ash", (0, .315, .05), (w, .10, .26), .02, .4)
    for x in (-w * .22, w * .22):
        H.turned("Chrome", (x, .265, .12), DOWN_, [(0, .036), (.03, .036), (.032, 0)], 20); H.rod("Black", (x, .245, .15), (x, .235, .26), .012, 8); H.cup("White", x, .057, .12, .024, .034, .05, .003, 16, "Soy", .8)
    [H.turned("Red" if i == 0 else "Grey", (-w * .3 + i * .05, .325, .18), F, [(0, .010), (.006, .009), (.007, 0)], 12) for i in range(4)]; H.turned("Sheet", (w * .3, .325, .18), F, [(0, .022), (.006, .022), (.007, 0)], 18); H.bent("Chrome", [(w * .46, .26, .16), (w * .49, .20, .19), (w * .49, .11, .19)], .006, 6)
    for i in range(6):
        H.lathe("White", (-w * .36 + i * w * .145, .366, -.02), [(0, 0), (0, .022), (.05, .032), (.05, .029), (.006, .019)], 14)


DOWN_ = (0, -1, 0)


@part
def gelas_kopi(H, n=10, r=.040):
    """Paper cups in one another."""
    H.lathe("Card", (0, 0, 0), [(0, r + .003), (.004, r + .003), *[q for i in range(n) for q in ((.006 + i * .012, r), (.014 + i * .012, r * .985), (.0145 + i * .012, r + .002))], (.006 + n * .012 + .085, r * .74), (.006 + n * .012 + .087, 0)], 20)


@part
def botol_pompa(H, mat="Tea", h=.20):
    """A syrup bottle with a pump."""
    H.lathe(mat, (0, 0, 0), [(0, 0), (0, .032), (h * .7, .032), (h * .85, .014), (h * .9, .013)], 18); H.lathe("White", (0, h * .88, 0), [(0, .015), (.02, .015), (.022, .005), (.07, .005), (.071, .010), (.084, .010), (.085, 0)], 12); H.rod("White", (0, h * .88 + .078, 0), (.05, h * .88 + .070, 0), .005, 6)


@part
def kasir(H):
    """A small till with a screen."""
    H.soft("Dark", (0, .04, 0), (.30, .08, .32), .008, .3); H.box("Steel", -.012, .012, .035, .045, .16, .165); H.beam("Dark", (0, .08, -.06), (0, .20, -.08), .05, .03)
    with H.at(0, .25, -.06, solid=False, pitch=-16):
        H.soft("Dark", (0, 0, 0), (.30, .21, .025), .008, .3); H.pic("layar kasir", lambda: _till(), (-.138, -.092, .0135), R, .276, .184, glow=.8)


def _till():
    im = Image.new("RGB", (420, 280), (232, 238, 240)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 420, 40), fill=(52, 92, 120)); d.text((14, 20), "KASIR", (255, 255, 255), pt(24), "lm"); c = ((222, 124, 60), (90, 150, 110), (200, 76, 66), (76, 126, 172), (222, 178, 72), (140, 110, 170))
    [d.rounded_rectangle((14 + i % 3 * 86, 54 + i // 3 * 72, 90 + i % 3 * 86, 116 + i // 3 * 72), 8, fill=c[i]) for i in range(6)]; d.rectangle((282, 50, 408, 210), fill=(255, 255, 255)); [d.line((292, 70 + i * 22, 396, 70 + i * 22), fill=(170, 176, 180), width=5) for i in range(5)]; d.text((210, 244), "Rp 25.000", (40, 44, 48), pt(38, BLACK), "mm"); return im


@part
def saus_meja(H, kinds=("Soy", "Chilisauce", "Mustard")):
    """Sauce bottles side by side."""
    for i, m in enumerate(kinds):
        with H.at((i - (len(kinds) - 1) / 2) * .072, 0, 0, solid=False):
            H.botol_saus(m, ("Red", "Yellow", "Green")[i % 3], "White", 1.)


@part
def kerupuk_gantung(H, n=5):
    """Bags of crackers in a bunch that hangs from the origin."""
    for i in range(n):
        a = i * 2.4; H.crackers(.08 * np.cos(a) * (i > 0), -.02 - i * .085, .07 * np.sin(a) * (i > 0), .85)


@part
def kursi_plastik(H, mat="Grey", face=None):
    """A stacking chair with arms, looking to +z."""
    h = .43; H.P(-.215, .215, h - .014, h + .014, -.19, .23, mat=mat, bevel=.010)
    for s in (-1, 1):
        H.beam(mat, (s * .19, h, .20), (s * .23, 0, .25), .040, .030); H.beam(mat, (s * .18, h, -.18), (s * .22, 0, -.24), .040, .030); H.bent(mat, bend([(s * .215, h, .18), (s * .225, .64, .17), (s * .205, .67, -.20)], .06), .019, 6, step=.12); H.beam(mat, (s * .18, h, -.17), (s * .165, .84, -.27), .040, .026)
    H.P(-.185, .185, .765, .855, -.274, -.250, mat=mat, bevel=.009); [H.beam(mat, (x, h, -.175), (x, .78, -.255), .040, .012) for x in (-.10, 0, .10)]; H.block(-.22, .22, -.24, .23, h)
    if face is not None:
        H.info["seats"].append([0., h + .01, .02, face])


@part
def stol_bar(H, h=.68, r=.16, mat="Wood", metal=False, face=None, back=False):
    """A tall round stool."""
    H.lathe(mat, (0, h - .035, 0), [(0, 0), (0, r - .01), (.008, r), (.030, r), (.035, r - .008), (.035, 0)], 28); m = "Black" if metal else mat
    for a in np.arange(4) * np.pi / 2 + np.pi / 4:
        c, s = np.cos(a), np.sin(a); H.rod(m, (c * r * .72, h - .03, s * r * .72), (c * r * 1.15, 0, s * r * 1.15), .010 if metal else .017, 8)
    t = np.linspace(0, 2 * np.pi, 21); H.bent(m, np.stack([r * 1.0 * np.cos(t), 0 * t + h * .32, r * 1.0 * np.sin(t)], 1), .009, 6, step=.05); H.block(-r, r, -r, r, h)
    if face is not None:
        H.info["seats"].append([0., h, 0., face])


@part
def cerobong(H, h=.42, r=.055, bow=True):
    """A stove pipe."""
    H.rod("Tin", (0, 0, 0), (0, h, 0), r, 18)
    if bow:
        H.bent("Tin", [(0, h, 0), (0, h + .05, .005), (0, h + .10, .06), (0, h + .10, .14)], r, 18, step=.03)
    else:
        H.lathe("Tin", (0, h, 0), [(0, r * 1.05), (.03, r * 1.05), (.03, r * 1.9), (.05, r * 1.9), (.13, .012), (.135, 0)], 22)


@part
def talang_kompor(H, w=.55, d=.40, n=2, h=.70, pans=("wajan", "wajan"), gas=True):
    """A steel stand with gas rings and pans on it."""
    H.legs("Steel", w - .05, d - .05, h - .03, .014); H.soft("Ash", (0, h - .02, 0), (w, .04, d), .008, .5); H.box("Ash", -w / 2 + .03, w / 2 - .03, .20, .215, -d / 2 + .03, d / 2 - .03); H.block(-w / 2, w / 2, -d / 2, d / 2, h)
    for i in range(n):
        with H.at((i - (n - 1) / 2) * w / n, h, 0, solid=False):
            H.burner(0, 0, 0, .12)
            with H.at(0, .042, 0):
                {"wajan": lambda: H.wajan(min(.21, w / n * .46), oil=i == 0), "dandang": lambda: H.dandang(min(.17, w / n * .45), .26, 1), "ceret": lambda: H.ceret(.09), "panci": lambda: H.pot(0, 0, 0, .12, .13)}[pans[i % len(pans)]]()
    if gas:
        with H.at(w * .20, 0, -.02):
            H.tabung()


@part
def mi_instan(H, n=4, rows=1, cols=2):
    """Packets of our own instant noodles in stacks."""
    def draw(c, e):
        im = Image.new("RGB", (300, 200), c); d = ImageDraw.Draw(im); d.ellipse((20, 50, 280, 210), fill=(240, 206, 120)); [d.arc((40 + i * 14, 70 + (i % 3) * 14, 150 + i * 14, 180), 20, 320, fill=(214, 160, 70), width=6) for i in range(9)]; d.rectangle((0, 0, 300, 58), fill=e); d.text((150, 30), "MI SEDEP", (255, 255, 255), pt(44, BLACK), "mm"); return im
    for k, (c, e) in enumerate((((236, 196, 60), (196, 44, 38)), ((120, 170, 80), (40, 110, 66)), ((226, 120, 52), (150, 40, 30)))):
        m = f"Mi {k}"
        if m not in H.B.mats:
            H.M(m, image=draw(c, e), rough=.35, coat=.3)
    for i in range(cols):
        for j in range(rows):
            for l in range(n):
                m = f"Mi {(i + j) % 3}"; x, z = (i - (cols - 1) / 2) * .135, (j - (rows - 1) / 2) * .10; y = l * .026; H.soft(m, (x, y + .013, z), (.128, .025, .092), .008, .128)
