"""Market umbrellas from the prop sheet: rainbow parasol on a tyre, square blue tarpaulin on an iron cross, a patched and faded one held down by lumps of concrete. python3 payung.py out-folder [name...]
Drawn open and folded; `use()` shows one or the other."""
import sys
from bagian import *
from scipy.ndimage import gaussian_filter

A = np.array


def rot(rgb, seed=1):
    return image(rgb, noise(512, (40, .10), (6, .10), (1, .06), seed=seed))


def rust(seed=4, base=(112, 112, 108)):
    n = 512; k = np.clip(noise(n, (34, .8), (7, .5), (2, .3), seed=seed) + .25, 0, 1)[..., None]
    return Image.fromarray(np.clip((A(base) * (1 - k) + A((124, 70, 40)) * k) * (1 + noise(n, (1, .08), seed=seed + 1))[..., None], 0, 255).astype(np.uint8))


def cloth(rgb, seed, seam=(240, 240, 236), old=False, n=640):
    """One gore laid flat, hub at the top middle: soft folds towards the ribs, a hem, and for an old one bleaching, dirt and tape."""
    r = np.random.default_rng(seed); y, x = np.mgrid[:n, :n] / n; u = (x - .5) / np.maximum(y * .5, .02); a = noise(n, (70, .05), (18, .03), (1, .015), seed=seed) + .05 * np.sin(u * 9 + seed) * y - .09 * np.exp(-((np.abs(u) - 1) / .05) ** 2)
    c = A(rgb, float) * (1 + a)[..., None]
    if old:
        b = np.clip(noise(n, (90, .30), (34, .16), (8, .05), seed=seed + 3) + .30 + .25 * (.5 - y), 0, .72)[..., None]; c = c * (1 - b) + A((226, 214, 200)) * b; d = np.clip(noise(n, (60, .30), (16, .16), (3, .06), seed=seed + 7) - .16 + .30 * np.clip(y - .75, 0, 1), 0, .5)[..., None]; c = c * (1 - d) + A((146, 112, 78)) * d
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
    if old:
        q = ImageDraw.Draw(im)
        for _ in range(int(r.integers(1, 3))):
            cy, w, h, t = r.uniform(.45, .85) * n, r.uniform(.09, .14) * n, r.uniform(.05, .07) * n, r.uniform(-.7, .7); cx = n / 2 + r.uniform(-.25, .25) * cy; R_ = A([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]); p = [tuple(A([cx, cy]) + R_ @ A(v)) for v in ((-w, -h), (w, -h), (w, h), (-w, h))]; q.polygon(p, fill=(150, 146, 138)); [q.line([p[i], p[(i + 1) % 4]], fill=(112, 106, 98), width=2) for i in range(4)]
            for k in np.linspace(-.8, .8, 9): q.line([tuple(A([cx, cy]) + R_ @ A([k * w, -h])), tuple(A([cx, cy]) + R_ @ A([k * w, h]))], fill=(162, 158, 150), width=1)
    return im


def canopy(H, mats, n, R_, top, drop, flap, turn=0., power=1.6, scallop=.05, hang=.0, start=.02, node="Buka", sag=.03, notch=.10, frayed=None):
    """n gores between ribs of length R_, each with its own flap below the hem. mats: the picture of every gore."""
    s = np.linspace(-1, 1, 13); ends = []
    for i in range(n):
        a0, a1 = (turn + 2 * np.pi * (i + k) / n for k in (0, 1)); d0, d1 = (A([np.sin(a), 0, np.cos(a)]) for a in (a0, a1)); rows, uv = [], []
        rib = lambda v, d: d * R_ * v + A([0, top - drop * v ** power, 0]); mid = (d0 + d1) / np.linalg.norm(d0 + d1)
        for v in np.linspace(start, 1, 15):
            e = v - scallop * (1 - s ** 2) * v ** 6; w = (s + 1) / 2; p = A([rib(ev, d0) * (1 - k) + rib(ev, d1) * k for ev, k in zip(e, w)]); p[:, 1] -= sag * (1 - s ** 2) * v ** 1.5; rows.append(p); uv.append(np.stack([.5 + .48 * s * e, 1 - e * .84], 1))
        edge = rows[-1]; r = np.random.default_rng(i * 7 + 1)
        for q in (.10, .35, .7, 1.):
            hem = 1 - .22 * np.abs(s) ** 6 if frayed is None else 1 - .22 * np.abs(s) ** 6 + r.uniform(-.16, .06, 13) * (q == 1)
            c = 1 - notch * q * .5; m = edge.mean(0); p = m + (edge - m) * A([c, 1, c]) + mid * (.05 * np.sin(q * 1.6) + .012 * q * np.sin(s * 7 + i))[:, None] * 1.0; p[:, 1] = edge[:, 1] - flap * q * hem; rows.append(p); uv.append(np.stack([.5 + .48 * s, 1 - (.84 + .155 * q) + 0 * s], 1))
        m = loft([f(p) for p in rows]); m.uv = np.vstack(uv); H.put(mats[i % len(mats)], m, node=node)
        H.bent("Hem", rows[-1], .0045, 5, node, step=.05); ends.append((d0, rib))
    return ends


def frame(H, ends, R_, y0, pole, hub=.045, at=.52, tip=True, node="Buka", under=.018):
    """Ribs under the cloth, stays to the runner, the runner with its pin."""
    for d, rib in ends:
        lift = A([0, under, 0]); H.bent("Rib", [rib(v, d) - lift for v in np.linspace(.03, .995, 9)], .0065, 6, node, step=.12); q = rib(at, d) - lift; H.rod("Rib", d * hub + A([0, y0 + .02, 0]), q, .0055, 6, node); H.turned("Rib", q - A([0, .012, 0]), UP, [(0, 0), (0, .012), (.024, .012), (.024, 0)], 10, node)
        if tip:
            e = rib(1., d); H.turned("Cap", e - d * .01, d, [(0, .010), (.022, .010), (.028, .006), (.028, 0)], 10, node)
    H.turned("Rib", (0, y0, 0), UP, [(-.09, pole), (-.09, pole + .012), (0, pole + .012), (0, hub), (.03, hub), (.03, pole)], 24, node); pin(H, y0 - .05, pole + .012, node)


def pin(H, y, r, node="Building"):
    H.rod("Rib", (0, y, r - .004), (0, y, r + .040), .008, 8, node); H.bent("Rib", [(0, y, r + .036), (0, y - .02, r + .042), (0, y - .055, r + .040)], .007, 7, node, step=.02); H.turned("Rib", (0, y, r - .004), F, [(0, .016), (.012, .016), (.012, 0)], 12, node)


def folded(H, mats, n, top, l, fat, node="Lipat", tie=.42):
    """The cloth wrapped round the pole, held by a band."""
    a = np.linspace(0, 2 * np.pi, n * 12 + 1); g = (a / (2 * np.pi) * n).astype(int) % n; w = (a / (2 * np.pi) * n) % 1; T = np.linspace(0, 1, 23)
    prof = np.interp(T, [0, .04, .15, tie - .08, tie, tie + .08, .8, .97, 1], A([.02, .035, .055, .085, .055, .085, .115, .13, .125]) * fat / .13); rows = []
    for t, r in zip(T, prof):
        star = 1 + (.32 + .10 * t) * (np.abs(np.sin(np.pi * w)) ** .7 - .6) + .05 * np.sin(a * 3 + t * 5); y = top - l * t - .05 * (t > .97) * np.sin(np.pi * w); rows.append(np.stack([r * star * np.sin(a + .5 * t), y, r * star * np.cos(a + .5 * t)], 1))
    for i in range(n):
        k = slice(i * 12, i * 12 + 13); m = loft([f(p[k]) for p in rows]); s = np.linspace(-1, 1, 13); m.uv = np.vstack([np.stack([.5 + .48 * s * max(t, .05), 1 - .98 * t + 0 * s], 1) for t in T]); H.put(mats[i % len(mats)], m, node=node)
    r = fat * .55; H.turned("Hem", (0, top - l * tie, 0), UP, [(-.022, r * .7), (-.018, r * 1.08), (.018, r * 1.08), (.022, r * .7)], 28, node)


def start(mats, hem=(.86, .86, .84)):
    H = Shop(); H.M("Rib", (.60, .61, .62), .35, .75); H.M("Cap", (.72, .72, .70), .5, .2); H.M("Hem", hem, .6); H.M("Conc", image=stained((158, 154, 146), 5, 512, amount=.6), rough=.95)
    for i, im in enumerate(mats): H.M(f"Kain{i}", image=im, rough=.55, double=True); H.quiet.append(f"Kain{i}")
    H.pivot("Buka", (0, 0, 0), shown="shut"); H.pivot("Lipat", (0, 0, 0), shown="open"); return H, [f"Kain{i}" for i in range(len(mats))]


def pole(H, top, r=.021, clamp=1.02, base=.0, mat="Rib"):
    H.turned(mat, (0, 0, 0), UP, [(base, 0), (base, r + .006), (clamp, r + .006), (clamp, r), (top, r), (top, 0)], 20); H.turned(mat, (0, clamp, 0), UP, [(-.04, r + .006), (-.04, r + .015), (.025, r + .015), (.03, r)], 20); pin(H, clamp - .01, r + .015)


def done(H, out, name, size, base, top):
    H.block(-base, base, -base, base, .28); H.block(-.05, .05, -.05, .05, top); H.finish(out, name, size, (1.0, 0, 1.6), kind="furniture", reach=.35, use=dict(on="Tutup payung", off="Buka payung"), pace=9)


def pelangi(out):
    """Rainbow parasol, a tyre full of concrete for a foot."""
    cs = [(206, 40, 38), (238, 192, 38), (36, 84, 178), (40, 146, 74)]; H, m = start([cloth(c, 3 + i) for i, c in enumerate(cs)]); R_, top = 1.16, 2.46; e = canopy(H, m, 8, R_, top, .44, .15, turn=np.pi / 8); frame(H, e, R_, 1.86, .021); pole(H, top - .01, base=.12)
    H.turned("Rib", (0, top - .02, 0), UP, [(0, .05), (.03, .045), (.045, .02), (.075, .016), (.085, 0)], 20); folded(H, m, 8, top - .02, 1.12, .125)
    # the tyre lies flat
    H.M("Rubber", image=image((40, 41, 43), noise(256, (20, .06), (1, .06))), rough=.85); a = np.linspace(0, 2 * np.pi, 29); H.turned("Rubber", (0, 0, 0), UP, [(.004, .16), (.0, .21), (.010, .27), (.030, .296), (.035, .302), (.145, .302), (.150, .296), (.170, .27), (.180, .21), (.176, .165), (.150, .150)], 60)
    for i in range(44):
        for y0, y1, s in ((.036, .084, 1), (.096, .144, -1)):
            t = 2 * np.pi * i / 44; k = .05 * s; p = lambda t_, y, r: (r * np.sin(t_), y, r * np.cos(t_)); w = .050; H.quad("Rubber", p(t, y0, .309), p(t + w * 2, y0, .309), p(t + w * 2 + k, y1, .309), p(t + k, y1, .309)); H.quad("Rubber", p(t, y0, .300), p(t, y0, .309), p(t + k, y1, .309), p(t + k, y1, .300), both=True); H.quad("Rubber", p(t, y1, .309), p(t + w * 2 + k, y1, .309), p(t + w * 2 + k, y1, .300), p(t, y1, .300), both=True)
    H.lathe("Conc", (0, .10, 0), [(0, 0), (0, .155), (.055, .155), (.062, .10), (.066, 0)], 40); done(H, out, "payung-pelangi", (2.35, top + .07, 2.35), .30, top)


def kotak(out):
    """Square tarpaulin with a vent on top, an iron cross with braces."""
    H, m = start([cloth((34, 86, 164), 5 + i) for i in range(4)], (.10, .22, .44)); R_, top = 1.72, 2.46; e = canopy(H, m, 4, R_, top - .05, .44, .15, turn=np.pi / 4, power=1.12, scallop=.012, sag=.035, start=.10, notch=.02); frame(H, e, R_, 1.84, .021, at=.5); canopy(H, m, 4, .40, top + .02, .10, .035, turn=np.pi / 4, power=1.1, scallop=0, sag=.004, notch=.02)
    for i in range(4):                                              # short ribs to the middle of the sides
        d = A([np.sin(i * np.pi / 2), 0, np.cos(i * np.pi / 2)]); q = lambda v: d * R_ * .7071 * v + A([0, top - .05 - .44 * v ** 1.12 - .035 * v ** 1.5 - .02, 0]); H.bent("Rib", [q(v) for v in np.linspace(.04, .98, 8)], .0065, 6, "Buka", step=.12); H.rod("Rib", d * .045 + A([0, 1.86, 0]), q(.5), .0055, 6, "Buka")
    pole(H, top + .03, base=.05); H.turned("Rib", (0, top + .02, 0), UP, [(0, .035), (.02, .03), (.03, .014), (.05, .012), (.056, 0)], 20); folded(H, m, 4, top, 1.25, .14); H.M("Iron", image=rot((78, 80, 83), 6), rough=.6, metal=.4)
    for i in range(4):
        t = np.pi / 4 + i * np.pi / 2; d = A([np.sin(t), 0, np.cos(t)]); s = A([d[2], 0, -d[0]])
        for k in (-1, 1): H.rod("Iron", d * .03 + s * k * .022 + A([0, .05, 0]), d * .44 + s * k * .022 + A([0, .026, 0]), .011, 7)
        H.rod("Iron", d * .032 + A([0, .36, 0]), d * .30 + A([0, .045, 0]), .010, 7); H.soft("Iron", tuple(d * .43 + A([0, .016, 0])), (.09, .032, .09), .008); H.turned("Iron", d * .38 + A([0, .03, 0]), UP, [(0, .010), (.02, .010), (.02, 0)], 6)
    H.turned("Iron", (0, 0, 0), UP, [(.03, 0), (.03, .034), (.42, .034), (.42, .026)], 20); done(H, out, "payung-kotak", (2.46, top + .08, 2.46), .30, top)


def lusuh(out):
    """Bleached by the sun, patched with tape, with bags of goods on hooks."""
    cs = [(206, 96, 92), (222, 210, 194)] * 4; H, m = start([cloth(c, 20 + i, old=True) for i, c in enumerate(cs)], (.72, .62, .54)); R_, top = 1.18, 2.42; e = canopy(H, m, 8, R_, top, .42, .15, turn=np.pi / 8, scallop=.06, sag=.05, frayed=1); H.M("Iron", image=rust(8), rough=.75, metal=.25); frame(H, e, R_, 1.82, .021); pole(H, top - .01, base=.05, mat="Iron")
    H.turned("Iron", (0, top - .02, 0), UP, [(0, .05), (.03, .045), (.045, .02), (.07, .016), (.08, 0)], 20); folded(H, m, 8, top - .02, 1.12, .125); H.M("Bag", (.80, .84, .86), .15, alpha=.42, double=True); H.M("Chili", (.62, .09, .05), .5); H.M("Shallot", (.42, .12, .18), .5); r = np.random.default_rng(5)
    for i, (ix, load) in enumerate(((0, "Chili"), (1, "Shallot"), (6, None), (7, "Shallot"), (3, None))):
        d, rib = e[ix]; q = rib(.93, d) - A([0, .03, 0]); H.bent("Iron", [q, q - A([0, .05, 0]), q + A([.012, -.085, 0]), q + A([.028, -.075, 0]), q + A([.026, -.058, 0])], .0028, 6, "Buka", step=.015)
        if load:
            c = q - A([0, .085, 0]); H.turned("Bag", c, (0, -1, 0), [(0, .004), (.03, .010), (.05, .008), (.09, .035), (.15, .058), (.21, .060), (.235, .040), (.24, 0)], 16, "Buka")
            for _ in range(9):
                p = c + A([r.normal(0, .020), -.20 + r.uniform(0, .07), r.normal(0, .020)]); H.soft(load, tuple(p), (.030, .022, .026) if load == "Shallot" else (.052, .010, .012), .005, node="Buka")
    for t in (.35, .35 + np.pi / 2):
        d = A([np.cos(t), 0, np.sin(t)]); s = A([-d[2], 0, d[0]]); a = [d * k * .36 + s * w * .035 for k, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; H.solid("Iron", Polygon([(p[0], -p[2]) for p in a]), (0, .004 if t < 1 else .012, 0), R, B, .03)
    H.turned("Iron", (0, 0, 0), UP, [(.03, 0), (.03, .036), (.30, .036), (.30, .027)], 20); H.rod("Iron", (0, .60, 0), (-.26, .20, -.10), .009, 6)
    for (x, z, w, h, d, t, y) in ((-.24, -.06, .24, .22, .20, .5, .04), (.20, .10, .26, .16, .19, -.35, .04), (.19, .11, .19, .13, .15, .3, .20)):       # broken lumps of concrete
        rr = np.random.default_rng(int(abs(x) * 100) + int(h * 100)); c = A([(a, b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) * [w / 2, d / 2] * rr.uniform(.86, 1.08, (4, 1)); R2 = A([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]); lo, hi = c @ R2.T, (c * rr.uniform(.80, .97, (4, 1))) @ R2.T; hh = h * rr.uniform(.88, 1.05, 4)
        v0, v1 = [A([x + p[0], y, z - p[1]]) for p in lo], [A([x + p[0], y + q, z - p[1]]) for p, q in zip(hi, hh)]; [H.quad("Conc", v0[i], v0[(i + 1) % 4], v1[(i + 1) % 4], v1[i]) for i in range(4)]; H.quad("Conc", *v1)
    done(H, out, "payung-lusuh", (2.4, top + .06, 2.4), .34, top)


ALL = {"payung-pelangi": pelangi, "payung-kotak": kotak, "payung-lusuh": lusuh}
if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](f"{sys.argv[1]}/{n}.glb")
