"""Football and fishing things: goals with nets, balls, training gear, rods, reels, tackle."""
from ikan import *
from perabotan import _flat, _grain, _wood


def jala_(rgb, n=128, w=.09, dia=False):
    """One mesh of a net; the picture repeats."""
    y, x = np.mgrid[:n, :n] / n
    if dia:
        x, y = (x + y) % 1, (x - y) % 1
    m = np.minimum(np.abs(x - .5), np.abs(y - .5)); a = np.clip((w - m) / .03, 0, 1); return Image.fromarray(np.dstack([np.full((n, n, 3), rgb, np.uint8), (a * 255).astype(np.uint8)]), "RGBA")


def jala(rgb, **k):
    return lambda M, n: M(n, image=jala_(rgb, **k), rough=.7, double=True)


LOOK.update(Jaring=jala((236, 238, 236)), JaringBiru=jala((96, 128, 190)), JaringHitam=jala((60, 62, 60), dia=True, w=.10), JaringCoklat=jala((172, 146, 104)), JaringBola=jala((206, 208, 206), dia=True, w=.07), BesiPutih=_flat((226, 230, 232), .4, coat=.3), Oranye=_flat((230, 104, 44), .5), Gabus2=_grain((196, 152, 104), (40, .10), (5, .05), rough=.7), Karbon=_flat((44, 46, 52), .3, .2, coat=.5), KarbonAbu=_flat((92, 98, 106), .3, .3, coat=.4), Reel=_flat((176, 182, 188), .28, .7), ReelTua=_flat((74, 80, 88), .3, .5), Senar=_flat((214, 206, 150), .4), SenarHijau=_flat((96, 176, 74), .4), SenarBiru=_flat((62, 112, 160), .4), Neon2=_flat((206, 232, 58), .7), NeonOranye=_flat((240, 124, 50), .7), TasTua=_grain((62, 74, 96), (60, .07), rough=.8), TasHijau=_grain((116, 108, 84), (60, .07), rough=.8), Kotak3=_flat((72, 90, 116), .45), KotakAbu=_flat((176, 184, 190), .45))


@part
def jaring(H, mat, a, b, c, d, cell=.12, sag=(0, 0, 0), n=9):
    """A net over the four corners a b c d (round), hanging out by `sag` in the middle."""
    a, b, c, d, s = (np.array(q, float) for q in (a, b, c, d, sag)); u = np.linspace(0, 1, n); g = np.array([[(a * (1 - i) + b * i) * (1 - j) + (d * (1 - i) + c * i) * j + s * 16 * i * (1 - i) * j * (1 - j) for i in u] for j in u]); p, t, m = skin(g)[:3]; w = max(np.linalg.norm(b - a), np.linalg.norm(c - d)); h = max(np.linalg.norm(d - a), np.linalg.norm(c - b)); uv = np.stack([np.tile(u * round(w / cell), n), np.repeat(u * round(h / cell), n)], 1); H.put(mat, turn_in(p, t, m, uv))
    if mat not in H.quiet:
        H.quiet.append(mat)


@part
def gawang(H, w=4.9, h=2.05, d=1.4, top=.55, r=.05, mat="BesiPutih", net="Jaring", cell=.12, pegs=True):
    """A steel goal, its mouth towards +z."""
    a = w / 2
    for s in (-1, 1):
        H.rod(mat, (s * a, 0, 0), (s * a, h, 0), r, 14); H.bent(mat, [(s * a, h - r * .3, 0), (s * a, h - r * .3, -top), (s * a, h * .86, -top - .10), (s * a, .06, -d), (s * a, .04, -d + .06)], r * .5, 8, step=.08); H.rod(mat, (s * a, .03, 0), (s * a, .03, -d), r * .5, 8); H.jaring(net, (s * a, 0, 0), (s * a, 0, -d), (s * a, h - .02, -top), (s * a, h - .02, 0), cell, (0, 0, 0)); H.block(s * a - .06, s * a + .06, -d, .06, h)
    H.rod(mat, (-a - r * .5, h, 0), (a + r * .5, h, 0), r, 14); H.rod(mat, (-a, .03, -d), (a, .03, -d), r * .5, 8); H.rod(mat, (-a, h - .02, -top), (a, h - .02, -top), r * .4, 8); H.jaring(net, (-a, h, 0), (a, h, 0), (a, h - .01, -top), (-a, h - .01, -top), cell, (0, -.05, 0)); H.jaring(net, (-a, h - .01, -top), (a, h - .01, -top), (a, 0, -d), (-a, 0, -d), cell, (0, 0, -.12)); H.block(-a, a, -d - .05, -d + .05, h * .8)
    if pegs:
        [(H.rod("Steel", (s * a, .0, -d - .10), (s * a, .12, -d - .04), .012, 6), H.disc("Steel", s * a, .12, -d - .04, .022, .006, 10)) for s in (-1, 1)]


@part
def gawang_bambu(H, w=3.6, h=1.95, d=1.1):
    a = w / 2; bam = lambda p, q, r=.042: H.turned("Bamboo", p, unit((np.array(q, float) - p)[None])[0], [(0, 0), (0, r), *[(k * L0 + e, r * m) for L0 in (np.linalg.norm(np.array(q, float) - p) / 7,) for k in range(1, 7) for e, m in ((-.012, 1), (0, 1.12), (.012, .98))], (np.linalg.norm(np.array(q, float) - p), r * .95), (np.linalg.norm(np.array(q, float) - p), 0)], 12)
    for s in (-1, 1):
        bam((s * a, 0, 0), (s * a, h + .10, 0)); bam((s * a, 0, -d), (s * a, h - .06, -.03), .034); bam((s * a, .16, .04), (s * a, .16, -d - .06), .028); H.jaring("JaringCoklat", (s * a, 0, 0), (s * a, 0, -d), (s * a, h - .04, -.02), (s * a, h, 0), .14); H.block(s * a - .06, s * a + .06, -d, .06, h); [H.coil("Rope", s * a, y, z, .050, .008, 3, .03) for y, z in ((h - .05, 0), (.15, 0))]
    bam((-a - .14, h, .055), (a + .14, h, .055)); bam((-a - .08, .16, -d + .02), (a + .08, .16, -d + .02), .028); H.jaring("JaringCoklat", (-a, h, .0), (a, h, 0), (a, .10, -d), (-a, .10, -d), .14, (0, -.08, -.10))


@part
def gawang_lipat(H, w=1.05, h=.68):
    t = np.linspace(0, np.pi, 17); a = w / 2; arc = np.stack([-a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .7, h * np.sin(t) ** .7, 0 * t], 1); arc[:, 1] += .02; H.bent("Oranye", arc, .022, 10, step=.05); back = np.stack([-a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .8, 0 * t + .02, -.55 * np.sin(t) ** .7], 1); H.bent("Oranye", back, .018, 9, step=.05); u = np.linspace(0, 1, 9)[:, None, None]; g = arc[None] * (1 - u) + back[None] * u; g[:, :, 1] -= .16 * np.sin(np.pi * u[:, :, 0]) * np.sin(t)[None]; p, k, m = skin(g)[:3]; H.put("JaringHitam", turn_in(p, k, m, np.stack([np.tile(t / np.pi * 24, 9), np.repeat(np.linspace(0, 11, 9), 17)], 1))); H.quiet.append("JaringHitam"); [H.lump("Dark", (s * a, .02, 0), .07, .035, 0, 0, 1, 1, 0) for s in (-1, 1)]


# --- balls ------------------------------------------------------------------------------------------------------------------------------
def panel_bola(kind, w=512):
    """The 12 five-sided and 20 six-sided pieces of a football, seen from inside as a map."""
    h = w // 2; g = (1 + 5 ** .5) / 2; v = np.array([(0, s, t * g) for s in (-1, 1) for t in (-1, 1)] + [(s, t * g, 0) for s in (-1, 1) for t in (-1, 1)] + [(t * g, 0, s) for s in (-1, 1) for t in (-1, 1)], float); v /= np.linalg.norm(v[0]); f = [(v[i] + v[j] + v[k]) for i in range(12) for j in range(i) for k in range(j) if min(v[i] @ v[j], v[j] @ v[k], v[i] @ v[k]) > .4]; f = np.array([q / np.linalg.norm(q) for q in f])
    y, x = np.mgrid[:h, :w]; a, b = (x + .5) / w * 2 * np.pi, (y + .5) / h * np.pi; p = np.stack([np.sin(b) * np.cos(a), np.cos(b), np.sin(b) * np.sin(a)], -1); s5, s6 = p @ v.T / 2.327, p @ f.T / 2.267; allp = np.concatenate([s5, s6], -1); o = np.sort(allp, -1); who = allp.argmax(-1); seam = np.clip(1 - (o[..., -1] - o[..., -2]) / .0045, 0, 1); five = who < 12; r = np.random.default_rng(2)
    base = dict(hitam=((244, 244, 240), (30, 30, 34)), usang=((206, 196, 172), (70, 62, 52)), tanah=((190, 158, 112), (128, 98, 66)), merah=((208, 58, 54), (190, 46, 44)), warna=((246, 246, 244), (246, 246, 244)))[kind]; im = np.where(five[..., None], base[1], base[0]).astype(float)
    if kind == "warna":
        q = np.sin(3 * a + 4 * np.cos(b)); e = np.sin(4 * b + 3 * np.sin(2 * a))
        for m, c in (((q > .55) & (e > 0), (44, 96, 190)), ((q > .72) & (e <= 0), (230, 70, 150)), ((q < -.70) & (e > .2), (66, 178, 96)), ((q < -.75) & (e <= .2), (242, 190, 50))):
            im[m] = c
    if kind in ("usang", "tanah"):
        n = noise(w, (6, .5), (18, .3), (60, .2), seed=5)[:h]; im = im * (1 - .30 * np.clip(n + .15, 0, 1)[..., None]); im = np.where((r.random((h, w)) > .997)[..., None], im * .6, im)
    im = im * (1 - .55 * seam[..., None]) * (1 - .05 * (p[..., 1:2] < -.3)); return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))


@part
def bola(H, kind="hitam", r=.11, y=0.):
    m = f"Bola {kind}"
    if m not in H.B.mats:
        H.M(m, image=panel_bola(kind), rough=.42, coat=.25)
    a, b = np.linspace(0, 2 * np.pi, 33), np.linspace(0, np.pi, 17); n = np.array([np.stack([np.sin(q) * np.cos(a), 0 * a + np.cos(q), np.sin(q) * np.sin(a)], 1) for q in b]).reshape(-1, 3); t = np.array([q for j in range(16) for i in range(32) for k in (j * 33 + i,) for q in ((k, k + 1, k + 34), (k, k + 34, k + 33))]); H.put(m, turn_in(n * r + [0, y + r, 0], t, n, np.stack([np.tile(a / (2 * np.pi), 17), np.repeat(b / np.pi, 33)], 1)))


@part
def tas_bola(H, r=.11):
    """A net bag full of footballs, tied at the top."""
    for i, (x, y, z) in enumerate(((-.10, 0, .06), (.12, 0, .04), (0, 0, -.13), (-.02, .165, .02), (.10, .17, -.12), (-.12, .175, -.10))):
        with H.at(x, y, z, i * 47, pitch=i * 31, solid=False):
            with H.at(0, 0, 0, solid=False):
                H.bola(("hitam", "usang")[i == 3], r, -0.)
    prof = [(.0, .10), (.03, .20), (.12, .255), (.26, .250), (.38, .19), (.47, .09), (.52, .035), (.55, .06), (.59, .10)]; a = np.linspace(0, 2 * np.pi, 33); g = np.array([np.stack([k * np.cos(a) * (1 + .04 * np.cos(3 * a)), 0 * a + y, -.03 + k * np.sin(a) * (1 + .04 * np.cos(3 * a))], 1) for y, k in prof]); p, t, n = skin(g)[:3]; H.put("JaringBola", turn_in(p, t, n, np.stack([np.tile(a / (2 * np.pi) * 26, len(prof)), np.repeat([y * 16 for y, _ in prof], 33)], 1))); H.quiet.append("JaringBola"); H.coil("Rope", 0, .505, -.03, .040, .006, 3, .02); H.bent("Rope", [(.03, .52, -.02), (.12, .58, .02), (.18, .46, .06), (.22, .30, .10)], .005, 6, step=.03); H.block(-.25, .25, -.27, .22, .5)


@part
def pompa(H, h=.52, gauge=True):
    """A standing pump."""
    H.box("Dark", -.10, .10, 0, .018, -.045, .045); H.lathe("ReelTua", (0, .018, 0), [(0, .035), (.02, .032), (h * .62, .030), (h * .64, .036), (h * .70, .034), (h * .71, 0)], 20); H.rod("Chrome", (0, h * .7, 0), (0, h, 0), .007, 8); H.turned("Black", (-.13, h, 0), R, [(0, 0), (0, .014), (.02, .017), (.08, .015), (.13, .018), (.18, .015), (.24, .017), (.26, .014), (.26, 0)], 14); H.hose("Black", [(.03, .05, .0), (.10, .10, .04), (.12, .26, .05), (.06, .34, .045), (.036, .30, .03)], .006)
    if gauge:
        H.turned("Dark", (0, .10, .034), F, [(0, .030), (.018, .030), (.020, 0)], 20); H.turned("White", (0, .10, .0545), F, [(0, .025), (.001, .025), (.002, 0)], 20); H.beam("Red", (0, .10, .057), (.012, .115, .057), .003, .001, F)


@part
def pompa_tangan(H, l=.24):
    H.turned("KarbonAbu", (-l / 2, .024, 0), R, [(0, 0), (0, .012), (.01, .023), (l * .7, .023), (l * .72, .018), (l * .73, 0)], 18); H.rod("Chrome", (l * .2, .024, 0), (l * .52, .024, 0), .006, 8); H.rod("Black", (l * .52, .024, -.05), (l * .52, .024, .05), .012, 10); H.hose("Black", [(-l / 2, .024, 0), (-l * .68, .02, .03), (-l * .5, .008, .10), (-l * .12, .007, .10)], .006); H.rod("Chrome", (-l * .12, .007, .10), (-l * .02, .007, .10), .003, 6)


@part
def cakram_latihan(H, n=6, mat="Yellow"):
    for i in range(n):
        H.lathe(("NeonOranye", "Yellow")[i % 2] if mat == "campur" else mat, (0, i * .010, 0), [(0, .098), (.004, .100), (.034, .055), (.040, .034), (.036, .034), (.030, .052), (.001, .094)], 28)


@part
def tangga_latihan(H, n=6, l=1.5, w=.36):
    [H.ribbon("Black", [(-l / 2 - .06, .003, s * w / 2), (0, .003, s * w / 2), (l / 2 + .06, .003, s * w / 2)], (0, 0, 1), .022, .003) for s in (-1, 1)]; [H.box("Yellow", -l / 2 + l * i / (n - 1) - .018, -l / 2 + l * i / (n - 1) + .018, .002, .012, -w / 2 - .01, w / 2 + .01) for i in range(n)]


@part
def rompi(H, mats=("NeonOranye", "Neon2", "NeonOranye", "Neon2")):
    """Folded training bibs."""
    for i, m in enumerate(mats):
        H.soft(m, (.004 * (i % 2), .013 + i * .024, 0), (.32, .026, .25), .012, .3)
    y = .024 * len(mats) + .004; a = np.linspace(np.pi, 2 * np.pi, 13); H.bent("White", np.stack([.055 * np.cos(a), 0 * a + y, -.12 - .055 * np.sin(a) - .055 + .05], 1), .004, 6, step=.02); [H.ribbon("White", [(s * .155, y, -.10), (s * .12, y, 0), (s * .15, y, .10)], (1, 0, 0), .010, .002) for s in (-1, 1)]


def angka(n, back=(38, 40, 46), ink=(244, 244, 238)):
    im = Image.new("RGB", (150, 200), back); d = ImageDraw.Draw(im); d.text((75, 104), str(n), ink, pt(170), "mm"); d.line((0, 100, 150, 100), tuple(int(v * .5) for v in back), 3); return im


@part
def papan_skor(H, a=2, b=1):
    """A flip scoreboard for the edge of the field."""
    for s in (1, -1):
        with H.at(0, 0, 0, 0 if s > 0 else 180, solid=False):
            with H.at(0, 0, .085, pitch=-17, solid=False):
                H.box("Dark", -.23, .23, .0, .30, -.006, 0)
                for x, n in ((-.11, a if s > 0 else b), (.11, b if s > 0 else a)):
                    H.box("Black", x - .080, x + .080, .035, .250, 0, .010); H.pic(f"skor {n}", lambda n=n: angka(n), (x - .072, .045, .0105), R, .144, .195); [H.bent("Steel", [(x + k, .245, .010), (x + k, .272, .004), (x + k, .262, -.010)], .003, 6, step=.01) for k in (-.04, .04)]
    H.block(-.23, .23, -.1, .1, .3)


@part
def peluit(H, tali=True):
    H.turned("Reel", (0, .012, -.009), F, [(0, 0), (0, .013), (.018, .013), (.018, 0)], 20); H.box("Reel", -.002, .038, .012, .024, -.007, .007); H.box("Dark", .003, .012, .0235, .0245, -.006, .006)
    if tali:
        H.bent("Red", [(-.012, .012, 0), (-.05, .003, .02), (-.10, .003, -.02), (-.13, .003, -.10), (-.06, .003, -.15), (.01, .003, -.10), (-.01, .003, -.03), (-.013, .010, 0)], .0028, 5, step=.02)


@part
def kartu_wasit(H):
    for i, (m, a) in enumerate((("Kuning", 14), ("Red", -16))):
        with H.at(-.04 + i * .075, 0, 0, a, solid=False):
            H.box(m, -.038, .038, .001 + i * .002, .003 + i * .002, -.052, .052)


@part
def tas_duffel(H, l=.56, r=.15, mat="TasTua", tali=True):
    x = np.r_[-l / 2, -l / 2, np.linspace(-l / 2 + .02, l / 2 - .02, 9), l / 2, l / 2]; k = np.r_[0, r * .86, np.full(9, r), r * .86, 0]; tabung_(H, mat, np.stack([x, 0 * x + r * .9, 0 * x], 1), k, 28, .9); y = r * 1.8
    H.box("Black", -l * .42, l * .42, y - .004, y + .002, -.008, .008)
    for s in (-1, 1):
        H.bent("Black", [(-l * .22, .02, s * r * .85), (-l * .22, r * .9, s * r * 1.03), (-l * .20, y, s * r * .52), (-l * .10, y + .10, s * .02), (l * .10, y + .10, s * .02), (l * .20, y, s * r * .52), (l * .22, r * .9, s * r * 1.03), (l * .22, .02, s * r * .85)], .010, 8, step=.04)
    H.soft("Black", (0, y + .10, 0), (.10, .035, .05), .015)
    if tali:
        H.ribbon("Black", [(-l / 2, r, 0), (-l * .62, r * .5, r * .8), (-l * .40, .006, r * 1.6), (0, .006, r * 1.9), (l * .40, .006, r * 1.6), (l * .62, r * .5, r * .8), (l / 2, r, 0)], (0, .3, 1), .032, .003)
    H.block(-l / 2, l / 2, -r, r, y)


@part
def kotak_p3k(H, w=.30, h=.17, d=.17):
    H.soft("White", (0, h * .5, 0), (w, h, d), .02, .5); H.box("LightGrey", -w / 2 - .001, w / 2 + .001, h * .66, h * .68, -d / 2 - .001, d / 2 + .001); H.bent("LightGrey", [(-.05, h - .005, 0), (-.045, h + .03, 0), (.045, h + .03, 0), (.05, h - .005, 0)], .008, 8, step=.02); [H.box("MerahM", *q, d / 2, d / 2 + .002) for q in ((-.010, .010, h * .18, h * .52), (-.029, .029, h * .29, h * .41))]; [H.box("Tin", s * w * .3 - .012, s * w * .3 + .012, h * .60, h * .76, d / 2, d / 2 + .005) for s in (-1, 1)]


@part
def botol_olahraga(H, mats=("Soda", "Orange2", "SenarBiru", "Pink")):
    for i, m in enumerate(mats):
        x, z = (i % 2) * .075 - .037, (i // 2) * .08 - .04; H.lathe(m, (x, 0, z), [(0, 0), (0, .030), (.05, .032), (.09, .027), (.13, .031), (.16, .024), (.17, .013)], 18); H.lathe("Dark", (x, .17, z), [(0, .015), (.016, .015), (.018, .007), (.030, .007), (.031, 0)], 14); H.lathe("White", (x, .092, z), [(0, .0276), (.030, .0312)], 18)


@part
def bendera_sudut(H, h=1.5, tancap=False):
    H.rod("Reel" if tancap else "White", (0, 0, 0), (0, h, 0), .013, 10); g = np.array([[(.012 + .34 * u, h - .03 - .26 * v - .02 * u, .025 * np.sin(u * 6)) for u in np.linspace(0, 1, 9)] for v in (0, .5, 1)]); p, t, n = skin(g)[:3]; H.put("KainBendera", turn_in(p, t, n, p[:, :2] * 3))
    if tancap:
        [H.lathe("Dark", (0, .04 + i * .022, 0), [(0, .010), (.006, .024), (.012, .010)], 14) for i in range(5)]


LOOK["KainBendera"] = lambda M, n: M(n, lin((206, 48, 44)), .8, 0, double=True)


@part
def gerobak_garis(H):
    """The cart that paints the white lines; its handle towards -x."""
    H.tub("KotakAbu", .10, .16, 0, .36, .26, .20, .80, .006, "White", .7); H.box("KotakAbu", -.10, .30, .13, .165, -.11, .11)
    for x, r in ((-.08, .11), (.30, .085)):
        H.rod("Steel", (x, r, -.17), (x, r, .17), .010, 8)
        for s in (-1, 1):
            H.turned("Rubber", (x, r, s * .17 - .02), F, [(0, 0), (0, r * .7), (.004, r), (.036, r), (.04, r * .7), (.04, 0)], 26); H.turned("Reel", (x, r, s * .17 - .024), F, [(0, 0), (0, r * .5), (.048, r * .5), (.048, 0)], 18)
    for s in (-1, 1):
        H.bent("Reel", [(-.02, .20, s * .12), (-.22, .55, s * .13), (-.42, .92, s * .14), (-.50, .98, s * .14)], .012, 8, step=.05); H.rod("Black", (-.50, .98, s * .14), (-.62, .99, s * .14), .017, 10)
    [H.rod("Reel", (-.22 - i * .11, .55 + i * .205, -.13), (-.22 - i * .11, .55 + i * .205, .13), .010, 8) for i in (0, 1)]; H.disc("White", .30, .001, 0, .06, .002)


@part
def pasak(H):
    """Net pegs on a ring."""
    a = np.linspace(0, 2 * np.pi, 21); H.bent("Steel", np.stack([.05 * np.cos(a), 0 * a + .012, .05 * np.sin(a) - .10], 1), .005, 7, step=.02)
    for i, q in enumerate((-24, -6, 10, 28)):
        with H.at(.012 * (i - 1.5), .010, -.055, q, solid=False):
            H.turned("Steel", (0, 0, 0), F, [(0, 0), (0, .010), (.01, .012), (.03, .007), (.16, .007), (.20, 0)], 10)


@part
def gulung_tali(H, mat="Rope", r=.045, h=.13):
    H.disc("Oak", 0, 0, 0, r * 1.35, .010); H.disc("Oak", 0, h - .010, 0, r * 1.35, .010); H.lathe(mat, (0, .01, 0), [(k * .008 + e, r * (1.02 if e else .96)) for k in range(int((h - .02) / .008)) for e in (0, .004)], 20)


@part
def jarum_jaring(H):
    H.solid("Oak", Polygon([(-.09, -.009), (.06, -.009), (.10, 0), (.06, .009), (-.09, .009), (-.075, 0)]), (0, .001, 0), R, B, .004, back=True); H.bent("Rope", [(-.08, .005, 0), (-.14, .004, .04), (-.09, .004, .09), (-.03, .004, .05), (-.08, .004, .01), (-.13, .004, .07)], .004, 6, step=.02)


@part
def bal_jaring(H):
    """A bundled net tied with rope."""
    for i in range(3):
        H.soft("KainRajut", (0, .035 + i * .055, 0), (.36 - .02 * i, .075, .20 - .015 * i), .035, .14)
    [H.bent("Rope", [(x, .002, .105), (x, .10, .115), (x, .185, .08), (x, .185, -.08), (x, .10, -.115), (x, .002, -.105)], .006, 6, step=.03) for x in (-.09, .09)]


LOOK["KainRajut"] = lambda M, n: M(n, image=image((214, 214, 206), -.35 * ((np.mgrid[:256, :256].sum(0) % 21 > 14) ^ ((np.mgrid[:256, :256][0] - np.mgrid[:256, :256][1]) % 21 > 14)) * 1.), rough=.9)


@part
def sarung_kiper(H, mat="Yellow2", s=1., side=1):
    """One goalkeeper's glove, fingers up, its back to +z."""
    H.soft("Black", (0, .035, 0), (.085 * s, .07, .060), .020); H.soft(mat, (0, .11, 0), (.105 * s, .115, .055), .024)
    for i, (x, l, a) in enumerate(((-.040, .075, 7), (-.014, .090, 2), (.014, .088, -3), (.040, .068, -9))):
        with H.at(x * s, .155, 0, roll=a, solid=False):
            q = np.linspace(0, 1, 7); tabung_(H, mat, np.stack([0 * q, l * q, 0 * q], 1), .0155 * np.array([.9, 1, 1, 1, .95, .75, .05]), 12)
    with H.at(side * .050 * s, .085, .005, roll=-42 * side, solid=False):
        q = np.linspace(0, 1, 7); tabung_(H, mat, np.stack([0 * q, .085 * q, 0 * q], 1), .018 * np.array([.9, 1, 1, 1, .95, .75, .05]), 12)
    H.soft("Black", (0, .115, .024), (.070 * s, .06, .014), .006)


@part
def krat_air(H, mat="Sky"):
    H.krat(mat, .42, .31, .27)
    for i in range(4):
        for j in range(3):
            with H.at(-.145 + i * .097, .02, -.095 + j * .095, solid=False):
                H.lathe("WaterBlue", (0, 0, 0), [(0, 0), (0, .032), (.20, .032), (.235, .014), (.26, .013)], 12); H.lathe("BiruM", (0, .26, 0), [(0, .016), (.018, .016), (.018, 0)], 12)


@part
def bangku_pemain(H, l=1.5):
    [H.P(-l / 2, l / 2, .42, .455, -.17 + i * .115, -.17 + i * .115 + .105, "x", "Panel") for i in range(3)]
    for s in (-1, 1):
        x = s * (l / 2 - .16); [H.box("Hitam3", x - .02, x + .02, 0, .42, z - .02, z + .02) for z in (-.13, .13)]; H.box("Hitam3", x - .02, x + .02, .38, .42, -.16, .16); H.box("Hitam3", x - .02, x + .02, .10, .14, -.13, .13)
    H.box("Hitam3", -l / 2 + .16, l / 2 - .16, .10, .13, -.015, .015); H.block(-l / 2, l / 2, -.18, .18, .455); H.info["seats"] += [[x, .455, 0, 0] for x in (-l * .3, 0, l * .3)]


# --- fishing ----------------------------------------------------------------------------------------------------------------------------
@part
def ril(H, kind="pancing", mat="Reel", senar="Senar"):
    """A reel hanging under the origin; the rod runs along x, its tip at +x."""
    if kind == "pancing":
        H.beam(mat, (0, -.002, 0), (-.005, -.045, 0), .016, .008, F); H.lump(mat, (-.018, -.060, 0), .040, .018, 0, 0, 1.1, 1, 0); H.turned("ReelTua", (.004, -.062, 0), R, [(0, 0), (0, .026), (.012, .028), (.022, .027), (.024, 0)], 24); H.turned(senar, (.026, -.062, 0), R, [(0, .018), (.022, .018)], 20); H.turned("Brass", (.048, -.062, 0), R, [(0, .022), (.004, .023), (.008, .014), (.016, .012), (.017, 0)], 22); a = np.linspace(-1.5, 1.5, 11); H.bent("Chrome", np.stack([.022 + .024 * np.cos(a), -.062 + .030 * np.sin(a), 0 * a + .030 * np.cos(a)], 1), .0018, 5, step=.01); H.bent(mat, [(-.018, -.060, -.012), (-.018, -.060, -.038), (-.012, -.095, -.045)], .0038, 7, step=.01); H.rod("Black", (-.012, -.095, -.040), (-.012, -.095, -.068), .008, 9)
    else:
        big = 1.35 if kind == "laut" else 1.
        with H.at(0, .010, 0, solid=False, s=big):
            H.box("ReelTua", -.022, .022, -.012, .006, -.018, .018); [H.turned(mat, (0, .024, s * .024 - .004), F, [(0, 0), (0, .024), (.002, .027), (.006, .027), (.008, .024), (.008, 0)], 26) for s in (-1, 1)]; H.turned(senar, (0, .024, -.020), F, [(0, .017), (.04, .017)], 20); [H.rod("Chrome", (.022 * np.cos(a), .024 + .022 * np.sin(a), -.02), (.022 * np.cos(a), .024 + .022 * np.sin(a), .02), .0022, 6) for a in (.4, 2.7)]; H.turned("Black", (0, .024, .032), F, [(0, 0), (0, .012), (.006, .012), (.006, 0)], 10); H.beam("Chrome", (-.028, .040, .040), (.028, .008, .040), .008, .003, F); [H.turned("Black", (x, y, .040), F, [(0, 0), (0, .005), (.006, .008), (.018, .008), (.020, 0)], 10) for x, y in ((-.028, .040), (.028, .008))]


@part
def joran(H, kind="gabus", l=1.9, reel="pancing", bow=0., lay=0.):
    """A rod along +x from the origin, its rings below; bow: how far the tip bends down."""
    f = lambda q: np.array([l * q, -bow * q ** 2.6, 0]); t = np.linspace(0, 1, 26); grip = {"gabus": "Gabus2", "hitam": "Hitam2", "laut": "Hitam2", "tegek": "Bamboo"}[kind]; stick = {"gabus": "Karbon", "hitam": "Karbon", "laut": "KarbonAbu", "tegek": "Bamboo"}[kind]
    if kind == "tegek":
        r = np.interp(t, (0, .28, .281, .60, .601, .85, .851, 1), (.015, .013, .011, .009, .007, .005, .0022, .0012)); tabung_(H, stick, np.array([f(q) for q in t[:22]]), r[:22], 10); tabung_(H, "Red", np.array([f(q) for q in t[21:]]), r[21:], 6); [H.turned("Oak" if q < .2 else "Dark", f(q), R, [(0, .0165), (.012, .0165)], 12) for q in (.0, .14, .28)]; H.bent("Senar", [f(1), f(.86) + [0, -.05, .03], f(.70) + [0, -.02, .05]], .0009, 4, step=.05); return
    tabung_(H, stick, np.array([f(q) for q in t]), np.interp(t, (0, .2, 1), (.0095, .0085, .0018)), 9); g = [(0, 0), (0, .014), (.01, .0155), (.10, .013), (.18, .0125)]; H.turned(grip, (0, 0, 0), R, g, 14); H.turned("Dark", (.18, 0, 0), R, [(0, .0125), (.10, .0115), (.10, .010)], 12); H.turned("Chrome", (.19, 0, 0), R, [(0, .0135), (.012, .0135)], 12); H.turned(grip, (.28, 0, 0), R, [(0, .0115), (.02, .0145), (.12, .0125), (.17, .0085), (.17, 0)], 14)
    up = 1 if reel in ("ril", "laut") else -1
    for i, q in enumerate((.30, .44, .57, .69, .80, .90, 1.)):
        p = f(q); rr = (.017, .013, .010, .008, .007, .006, .005)[i]; a = np.linspace(0, 2 * np.pi, 13); c = p + [.006, up * (rr + .008), 0]; H.bent("Dark", np.stack([0 * a + c[0], c[1] + rr * np.sin(a), rr * np.cos(a)], 1), .0016, 5, step=.006); [H.rod("Dark", p + [-.012, up * .003, 0], c + [0, -up * rr * .7, s * rr * .6], .0012, 4) for s in (-1, 1)]
    pts = [f(q) + [.006, up * (.022 - .017 * q), 0] for q in (.30, .44, .57, .69, .80, .90, 1.)]; H.bent("Senar", [(.255, up * .040, 0), *pts], .0007, 3, step=.2)
    if reel:
        with H.at(.235, up * .012 if up > 0 else -.010, 0, solid=False):
            H.ril(reel, "Reel")


@part
def rak_joran(H, n=6, w=.80, d=.30, h=.86):
    a = w / 2
    for s in (-1, 1):
        H.P(s * a - .02, s * a + .02, 0, h, -.05, .05, "y", "Panel"); H.P(s * a - .025, s * a + .025, 0, .05, -d / 2, d / 2, "z", "Panel")
    H.P(-a, a, .10, .125, -.07, .07, "x", "Panel"); H.P(-a, a, h - .09, h - .05, -.045, .0, "x", "Panel"); H.P(-a, a, h, h + .03, -.05, .05, "x", "Panel"); H.P(-a, a, .40, .44, -.045, -.02, "x", "Panel")
    for i in range(n):
        x = -a + w * (i + .5) / n; [H.box("Panel", x + s * .026 - .010, x + s * .026 + .010, h - .09, h - .055, 0, .05) for s in (-1, 1)]; H.disc("Dark", x, .125, .02, .025, .004)
        with H.at(x, .13, .022, 90, roll=90, solid=False):
            H.joran(("gabus", "hitam")[i % 2], 1.45 + .07 * (i % 3), ("pancing", "ril", "pancing")[i % 3])
    H.block(-a, a, -d / 2, d / 2, 1.5)


@part
def tripod(H, h=.80):
    for i in range(3):
        a = i * 2.094 + .5; d = np.array([np.cos(a), 0, np.sin(a)]); H.beam("Reel", (0, h * .74, 0), d * .34 + [0, .01, 0], .018, .010, unit(np.cross(d, UP)[None])[0]); H.beam("Reel", d * .16 + [0, h * .36, 0], (0, h * .32, 0), .010, .005, unit(np.cross(d, UP)[None])[0]); H.lump("Black", d * .34 + [0, .012, 0], .035, .016, 0, 0, 1, 1, 0)
    H.lathe("Reel", (0, h * .30, 0), [(0, 0), (0, .012), (h * .70, .012)], 12); H.lathe("Dark", (0, h * .68, 0), [(0, .024), (.10, .028), (.11, .012)], 14); H.rod("Reel", (-.16, h, 0), (.16, h, 0), .009, 8); [H.bent("Black", [(x - .03, h + .045, 0), (x - .02, h + .005, 0), (x + .02, h + .005, 0), (x + .03, h + .045, 0)], .006, 7, step=.01) for x in (-.13, .13)]; H.block(-.2, .2, -.2, .2, h)


@part
def joran_tancap(H, l=1.7, lonceng=True):
    """A rod in a ground spike, bent under the pull, a bell on its tip."""
    H.rod("Steel", (0, 0, 0), (0, .34, 0), .010, 8); [H.bent("Steel", [(-.016 + .0, y, -.02), (0, y - .004, 0), (.016, y, .02)], .006, 6, step=.01) for y in (.34,)]; r = np.radians(62); d = np.array([np.cos(r), np.sin(r), 0]); q = np.array([0, .38, 0]) - d * .20
    with H.at(*q, 0, roll=62, solid=False):
        H.joran("gabus", l, "pancing", bow=.42)
        if lonceng:
            H.lathe("Brass", (l * .985, -.42 - .06, 0), [(0, .022), (.004, .020), (.03, .012), (.040, .004), (.045, 0)], 16)
    H.block(-.06, .06, -.06, .06, 1.)


@part
def sandaran_bambu(H, h=.95):
    for s in (-1, 1):
        p, q = np.array([-s * .22, 0, s * .02]), np.array([s * .06, h, s * .02]); L0 = np.linalg.norm(q - p); H.turned("Bamboo", p, (q - p) / L0, [(0, 0), (0, .017), *[(k * L0 / 6 + e, .017 * m) for k in range(1, 6) for e, m in ((-.008, 1), (0, 1.18), (.008, 1))], (L0, .016), (L0, 0)], 12)
    H.coil("Rope", -.0, h * .765, 0, .032, .006, 3, .03); H.block(-.22, .22, -.05, .05, h)


@part
def tas_joran(H, l=1.05):
    r = .085; x = np.r_[-l / 2, -l / 2, np.linspace(-l / 2 + .03, l / 2 - .03, 9), l / 2, l / 2]; tabung_(H, "TasHijau", np.stack([x, 0 * x + r, 0 * x], 1), np.r_[0, r * .8, np.linspace(r, r * .85, 9), r * .65, 0], 22, .85); [H.turned("Brown2", (q, r, 0), R, [(0, r * .96), (.02, r * .96)], 22) for q in (-l * .28, l * .22)]; H.soft("TasHijau", (-l * .08, r * .95, r * .85), (l * .34, r * 1.1, .05), .02, .3); H.bent("Brown2", [(-.10, r * 1.85, 0), (-.08, r * 1.85 + .07, 0), (.08, r * 1.85 + .07, 0), (.10, r * 1.80, 0)], .010, 8, step=.03); H.ribbon("Brown2", [(-l * .28, .10, r), (-l * .1, .006, r + .14), (l * .1, .006, r + .14), (l * .22, .10, r * .9)], (0, .5, 1), .028, .003)


@part
def jepit_joran(H):
    """A rod holder that clamps to a boat or table."""
    H.box("Dark", -.035, .035, 0, .016, -.03, .03); H.rod("Dark", (0, .016, 0), (0, .08, 0), .012, 10); H.turned("ReelTua", (0, .09, -.025), F, [(0, 0), (0, .022), (.05, .022), (.05, 0)], 16)
    with H.at(0, .115, 0, roll=28, solid=False):
        a = np.linspace(-.6, 3.74, 13); [H.bent("Dark", np.stack([0 * a + x, .034 + .030 * -np.sin(a) * -1 * -1, .030 * np.cos(a)], 1), .009, 7, step=.012) for x in (-.10, 0, .10)]; H.soft("Dark", (0, .004, 0), (.26, .020, .040), .008)
    H.rod("Reel", (.0, .03, .03), (0, .03, .075), .006, 8); H.turned("Dark", (0, .03, .075), F, [(0, 0), (0, .016), (.012, .016), (.012, 0)], 12)


@part
def umpan(H, k=0, s=1.):
    """A lure or float lying down along x."""
    m = ("Neon2", "Red", "SenarBiru", "Oranye", "SenarHijau")[k % 5]
    if k % 3 == 0:
        t = np.linspace(0, 1, 9); tabung_(H, m, np.stack([-.03 + .06 * t, .009 + 0 * t, 0 * t], 1) * s, .0085 * s * np.array([.1, .75, 1, 1, .95, .8, .6, .4, .1]), 10, 1.1); [H.lump("Mata1", (-.021 * s, .011 * s, e * .007 * s), .006 * s, .0028 * s, 0, 0, 1, 1, 0) for e in (-1, 1)]; [H.bent("Steel", [(x * s, .003 * s, 0), (x * s, .002 * s, .010 * s), ((x + .009) * s, .003 * s, .013 * s), ((x + .012) * s, .004 * s, .006 * s)], .0009 * s, 4, step=.004) for x in (-.005, .026)]
    elif k % 3 == 1:
        H.turned(m, (-.012 * s, .010 * s, 0), R, [(0, 0), (.004 * s, .008 * s), (.012 * s, .010 * s), (.020 * s, .008 * s), (.026 * s, .003 * s), (.027 * s, 0)], 12); H.turned("White", (.0 * s, .010 * s, 0), R, [(0, .0103 * s), (.004 * s, .0100 * s)], 12); H.rod("Red", (-.035 * s, .010 * s, 0), (.035 * s, .010 * s, 0), .0016 * s, 5)
    else:
        H.lump("ReelTua", (0, .006 * s, 0), .020 * s, .006 * s, 0, 0, 1, 1, 0); H.bent("Steel", [(.010 * s, .006 * s, 0), (.030 * s, .005 * s, 0), (.036 * s, .005 * s, .006 * s), (.030 * s, .005 * s, .011 * s), (.025 * s, .005 * s, .007 * s)], .0010 * s, 4, step=.004)


@part
def kotak_pancing(H, w=.40, d=.22, h=.17):
    """A tackle box, its lid up and its trays drawn out."""
    a, b = w / 2, d / 2; H.tub("Kotak3", 0, 0, 0, w, d, h, .97, .006); [H.box("Tin", s * .11 - .015, s * .11 + .015, h - .05, h + .004, b - .004, b + .004) for s in (-1, 1)]
    with H.at(0, h, -b, pitch=-105, solid=False):
        H.tub("KotakAbu", 0, -.0, b, w, d, .055, .95, .005)
        H.bent("Dark", [(-.06, -.0, b), (-.05, -.03, b), (.05, -.03, b), (.06, -.0, b)], .008, 8, step=.02)
    def rak(y, z, k):
        H.tub("KotakAbu", 0, y, z, w - .03, .095, .030, .98, .003); [H.box("KotakAbu", x - .001, x + .001, y, y + .026, z - .045, z + .045) for x in np.linspace(-a + .07, a - .07, 6)]
        for i in range(7):
            with H.at(-a + .042 + i * .0525, y + .006, z, 60 + 25 * (i % 3), solid=False):
                H.umpan(i + k, .85)
    rak(h + .055, .035, 0); rak(h + .125, -.06, 2)
    for s in (-1, 1):
        [H.beam("Steel", (s * (a - .006), h - .01, z), (s * (a - .006), h + .15, z - .11), .012, .002, R) for z in (.05, .0)]
    for i in range(9):
        with H.at(-a + .05 + (i % 5) * .075, h * .55, b - .05 - .05 * (i // 5), 30 * i, solid=False):
            H.umpan(i * 3 % 7, 1.)
    H.box("Dark", -a + .01, a - .01, h * .4, h * .5, -b + .01, b - .01); H.block(-a, a, -b, b, h + .15)


@part
def serok_ikan(H, l=.72, r=.17):
    """A landing net lying down, handle along +x."""
    a = np.linspace(0, 2 * np.pi, 29); c = np.array([-r, .012, 0]); H.bent("Karbon", np.stack([c[0] + r * np.cos(a), 0 * a + c[1] + .16, r * .9 * np.sin(a)], 1), .009, 8, step=.04); g = np.array([np.stack([c[0] + k * r * np.cos(a), 0 * a + .172 - y, k * r * .9 * np.sin(a)], 1) for k, y in ((1, 0), (.96, .06), (.85, .11), (.62, .150), (.30, .165), (.02, .168))]); p, t, n = skin(g)[:3]; H.put("JaringHitam", turn_in(p, t, n, np.stack([np.tile(a * 4.5, 6), np.repeat([0, 2, 4, 6, 8, 10], 29)], 1))); H.quiet.append("JaringHitam"); H.turned("Reel", (0, .172, 0), unit(np.array([[l, -.155, 0.]]))[0], [(0, 0), (0, .013), (.05, .013), (.05, .010), (l * .72, .010), (l * .72, .014), (l, .015), (l, 0)], 12); H.turned("Black", (l * .72, .172 - .155 * .72, 0), unit(np.array([[l, -.155, 0.]]))[0], [(0, .0152), (l * .28, .0158), (l * .285, 0)], 12)


@part
def kepis(H, w=.30, h=.24, d=.20):
    """A bamboo creel with a lid and a leather strap."""
    a = np.linspace(0, 2 * np.pi, 41); sq = lambda k, y: np.stack([k * w / 2 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .75, 0 * a + y, k * d / 2 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .75], 1); g = np.array([sq(*q) for q in ((.02, .0), (.86, 0), (1.05, h * .30), (1.0, h * .62), (.80, h * .88), (.82, h * .90), (.80, h * .97), (.02, h))]); p, t, n = skin(g)[:3]
    if (n[:, 1] * p[:, 1]).sum() < 0:
        t, n = t[:, ::-1], -n
    H.put("Anyam", turn_in(p, t, n, np.stack([np.arctan2(p[:, 2], p[:, 0]) * .3, p[:, 1] * 2], 1))); H.bent("Panel", sq(.835, h * .885), .006, 6, step=.03); [H.ribbon("Kulit", [(s * .05, h + .004, -.05), (s * .05, h + .003, .04), (s * .05, h * .8, d * .46), (s * .05, h * .55, d * .54)], (1, 0, 0), .024, .003) for s in (-1, 1)]; H.ribbon("Kulit", [(-w * .46, h * .75, 0), (-w * .62, h * .5, .06), (-w * .55, .006, .13), (0, .006, .20), (w * .55, .006, .13), (w * .62, h * .5, .06), (w * .46, h * .75, 0)], (0, .4, 1), .026, .003); H.block(-w / 2, w / 2, -d / 2, d / 2, h)


@part
def kelos(H, senar="SenarHijau", r=.045, h=.075):
    H.lathe("Reel", (0, 0, 0), [(0, 0), (0, r), (.005, r), (.008, r * .55), (h - .008, r * .55), (h - .005, r), (h, r), (h, r * .3), (h * .7, r * .28), (h * .7, 0)], 26); H.lathe(senar, (0, .008, 0), [(0, r * .84), (h - .016, r * .84)], 24)


@part
def bangku_pancing(H, w=.36, h=.36, d=.30):
    a, b = w / 2, d / 2; [H.bent("Reel", [(s * (a - .012), h, -k * b), (s * (a - .012), .012, k * b)], .009, 8, step=.1) for s in (-1, 1) for k in (-1, 1)]; [H.rod("Reel", (-a, .012, k * b), (a, .012, k * b), .009, 8) for k in (-1, 1)]; [H.rod("Reel", (-a, h, k * b), (a, h, k * b), .009, 8) for k in (-1, 1)]; g = np.array([[(x, h + .010 - .045 * (1 - (z / b) ** 2), z) for x in (-a + .02, 0, a - .02)] for z in np.linspace(-b, b, 9)]); p, t, n = skin(g)[:3]; H.put("KanvasHijau", turn_in(p, t, n * np.sign(n[:, 1:2]), p[:, [0, 2]] * 2)); H.block(-a, a, -b, b, h); H.info["seats"].append([0, h - .02, 0, 0])


LOOK["KanvasHijau"] = lambda M, n: M(n, lin((122, 116, 92)), .85, 0, double=True)


@part
def tang(H, l=.16, mat="Black"):
    """Pliers lying down, a little open."""
    for s in (-1, 1):
        H.beam("Reel", (0, .008, 0), (l * .36, .008, s * .006), .012, .008, UP); H.bent(mat, [(0, .008, 0), (-l * .15, .008, -s * .016), (-l * .40, .008, -s * .024), (-l * .62, .008, -s * .018)], .006, 8, step=.02)
    H.turned("Reel", (0, .002, 0), UP, [(0, 0), (0, .010), (.014, .010), (.014, 0)], 14)


@part
def timbang_saku(H):
    H.soft("Dark", (0, .012, 0), (.115, .024, .055), .010); H.box("LayarHijau", -.04, .005, .024, .0252, -.017, .017); [H.disc("MerahM" if i else "LightGrey", .022 + .016 * i, .024, 0, .0055, .002, 10) for i in (0, 1)]; H.bent("Steel", [(-.058, .012, 0), (-.085, .010, 0), (-.105, .008, .010), (-.115, .006, -.006), (-.100, .006, -.016)], .0028, 6, step=.008); H.bent("Dark", [(.055, .010, -.012), (.085, .006, -.016), (.085, .006, .016), (.055, .010, .012)], .004, 6, step=.01)


LOOK["LayarHijau"] = _flat((150, 176, 140), .25)


@part
def mata_kail(H, n=5):
    for i in range(n):
        with H.at(.03 * (i - n / 2), 0, .014 * (i % 2), 70 + 20 * i, solid=False):
            H.bent("Steel", [(-.022, .002, 0), (.012, .002, 0), (.022, .002, .008), (.014, .002, .017), (.004, .003, .013)], .0012, 5, step=.004)


@part
def cutter(H, mat="Red"):
    H.soft(mat, (0, .009, 0), (.12, .018, .022), .007); H.box("Dark", -.02, .04, .0175, .0195, -.004, .004); H.solid("Steel", Polygon([(.058, -.007), (.095, -.007), (.083, .007), (.058, .007)]), (0, .008, 0), R, B, .0012, back=True)
