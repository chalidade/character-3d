"""A roadside table with fuel in glass bottles: a two-step rack, funnels with a hose, a measuring jug, the cash tin, a hanging sign, a jerry can and a bucket.
meja-bensin.py out.glb"""
import importlib.util
from umum import *

_s = importlib.util.spec_from_file_location("bawaan", os.path.join(os.path.dirname(os.path.abspath(__file__)), "barang-bawaan.py")); bawaan = importlib.util.module_from_spec(_s); _s.loader.exec_module(bawaan)
Goods, outline, FN, A = bawaan.Goods, bawaan.outline, bawaan.FN, np.array
TOP, W, ZB, ZF = .75, 1.57, -.40, .39                                # .004 m to a pixel of the drawing's front view


def weathered(rgb, under, seed, n=768, amount=.5):
    """Old paint, worn through to the wood in streaks along the grain."""
    a, b = (np.asarray(v.resize((n, n)), float) for v in (image(rgb, noise(512, (60, .05), (6, .04), (1, .02), seed=seed)), wood(under)))
    g = noise(n, (26, 1), seed=seed + 3) + .7 * noise(n, (5, 1), seed=seed + 4) + np.asarray(Image.fromarray(noise(n, (2, 1), seed=seed + 5)[:n // 10]).resize((n, n), Image.BICUBIC)) * .9
    k = np.clip((g - 1.9 + amount) * 3, 0, 1)[..., None]; return Image.fromarray((a * (1 - k) + b * k).astype(np.uint8))


class Table(Goods):
    def beam(self, mat, p, q, w, d, side=F, tex=.42):
        """A squared timber from p to q; side: the direction of its width w."""
        p, q, s = (np.asarray(v, float) for v in (p, q, side)); u = q - p; l = np.linalg.norm(u); u /= l; s = s - u * (s @ u); s /= np.linalg.norm(s); n = np.cross(s, u)
        v, k, face = bar(A([w, l, d]), .004); m = np.stack([s, u, n]); uv = np.stack([np.where(face == 0, v[:, 2], v[:, 0]), v[:, 1]], 1) / tex + .3; self.put(mat, turn_in(v @ m + (p + q) / 2, np.arange(len(v)).reshape(-1, 3), k @ m, uv))

    def fuel(self, x, z, y, mat, full=.62, cork=True, turn=0.):
        """A litre bottle: clear glass, the fuel in it, a cork with a scrap of cloth."""
        r = .046; self.lathe("Glass", (x, y, z), [(0, 0), (0, r - .006), (.008, r), (.205, r), (.235, r * .86), (.265, r * .52), (.285, .0165), (.322, .0155), (.324, .019), (.334, .019)], 20)
        h = .205 * full / .62; self.lathe(mat, (x, y, z), [(.006, 0), (.006, r - .008), (.012, r - .004), (h, r - .004), (h, 0)], 18)
        if cork:
            self.lathe("Cloth", (x, y, z), [(.296, .027), (.304, .022), (.318, .0205), (.334, .0225), (.337, .021), (.337, 0)], 9); self.lathe("Cork", (x, y, z), [(.334, .0165), (.362, .0175), (.365, .0155), (.365, 0)], 14)

    def funnel(self, x, z, y):
        """y: where its cone meets the bottle's mouth."""
        self.lathe("Red", (x, y, z), [(-.075, .0105), (-.01, .0145), (.004, .020), (.080, .090), (.088, .096), (.094, .096), (.094, .092), (.085, .088), (.012, .018), (-.005, .0125), (-.075, .0085)], 32)
        self.lathe("Mesh", (x, y, z), [(.040, 0), (.0405, .041)], 24); self.pad("Red", (x + .108, y + .0885, z), R, B, .036, .030, .010, .005, .002)

    def tin(self, x, z, y, r, h, lid=True):
        self.lathe("Zinc", (x, y, z), [(0, 0), (0, r * .90), (.004, r * .92), (h * .5, r * .955), (h * .52, r * .975), (h * .54, r * .957), (h, r), (h + .004, r * 1.03), (h, r * .97), (.006, r * .88), (.006, 0)], 28)
        if lid:
            self.lathe("Zinc", (x, y, z), [(h - .012, r * 1.05), (h + .008, r * 1.05), (h + .014, r * .98), (h + .022, r * .5), (h + .024, .016), (h + .038, .016), (h + .040, 0)], 28)


def main(out):
    H = Table(); M = H.M
    M("Paint", image=weathered((92, 124, 98), (128, 92, 62), 4), rough=.8); M("Wood", image=weathered((150, 104, 66), (104, 70, 46), 9, amount=.2), rough=.78); M("Dark", (.05, .04, .035), .7); M("Zinc", image=image((158, 160, 158), noise(256, (40, .08), (8, .05), (1, .03), seed=4)), rough=.5, metal=.25, double=True)
    M("Glass", (.80, .92, .92), .05, alpha=.26, coat=1., double=True); M("Fuel1", (.62, .66, .05), .12, coat=.8); M("Fuel2", (.055, .075, .30), .12, coat=.8); M("Cork", image=image((186, 142, 96), noise(128, (3, .12), (1, .08), seed=2)), rough=.95); M("Cloth", image=image((198, 176, 138), noise(128, (8, .06), (1, .04), seed=5)), rough=.95)
    M("Red", image=image((196, 52, 40), noise(256, (40, .06), (3, .03), seed=6)), rough=.45, double=True); M("Mesh", image=image((150, 144, 132), noise(128, (1, .25), seed=3)), rough=.9, double=True); M("Hose", image=image((176, 142, 122), noise(128, (12, .05), (1, .03), seed=7)), rough=.5); M("Blue", image=image((62, 102, 142), noise(512, (60, .06), (12, .05), (1, .02), seed=8)), rough=.45); M("Black", (.03, .03, .032), .6); M("Brass", (.62, .44, .15), .3, .9); M("Iron", (.12, .11, .10), .6, .5)
    # table: legs, aprons, braces, stretchers, five planks on top
    lx, lz = .70, .315; ends = [(x, z) for x in (-lx, lx) for z in (-lz, lz)]
    for x, z in ends:
        H.plank(x - .04, x + .04, 0, TOP - .035, z - .04, z + .04, "y", "Paint", .006); H.block(x - .04, x + .04, z - .04, z + .04, TOP)
    for z in (-lz - .02, lz + .02):
        H.plank(-lx + .04, lx - .04, .625, .715, z - .016, z + .016, "x", "Paint", .004)
        [H.beam("Paint", (s * (lx - .02), .44, z), (s * (lx - .215), .65, z), .022, .060, F) for s in (-1, 1)]
    for x in (-lx, lx):
        H.plank(x - .016, x + .016, .625, .715, -lz + .04, lz - .04, "z", "Paint", .004); H.plank(x - .018, x + .018, .145, .205, -lz + .04, lz - .04, "z", "Paint", .004)
        [H.beam("Paint", (x, .45, s * (lz - .02)), (x, .65, s * (lz - .20)), .022, .055, R) for s in (-1, 1)]
    H.plank(-lx - .015, lx + .015, .205, .240, -.05, .03, "x", "Paint", .004); z = ZB; g = np.random.default_rng(3)
    for w in (.165, .150, .160, .155, .160):
        e = g.uniform(-.008, .008, 2); H.plank(-W / 2 + e[0], W / 2 + e[1], TOP - .035, TOP + g.uniform(-.002, .001), z + .002, z + w - .002, "x", "Wood", .005); [H.lathe("Iron", (s * (lx + .01), TOP + .0002, z + w / 2), [(.001, .006), (.0025, .004), (.0028, 0)], 8) for s in (-1, 1)]; z += w
    H.block(-W / 2, W / 2, ZB, ZF, TOP, TOP - .13)
    # rack: two boards with holes, the bottles stand on the table (front) and on a shelf (behind)
    X = np.linspace(-.645, .645, 10); half = .745; steps = ((-.385, -.215, .335, .180), (-.210, -.045, .150, 0))
    for z0, z1, up, low in steps:
        zc = (z0 + z1) / 2; s = rect(-half, -(z1 - z0) / 2, half, (z1 - z0) / 2).difference(unary_union([Point(x, 0).buffer(.0505, 14) for x in X])); H.solid("Wood", s, (0, TOP + up - .018, zc), R, B, .018, tex=.42, back=True)
        for x in (-half + .009, half - .009):
            H.plank(x - .009, x + .009, TOP, TOP + up - .018, z0, z1, "y", "Wood", .002)
        H.plank(-half, half, TOP + up - .030, TOP + up + .002, z1 - .004, z1 + .012, "x", "Wood", .003); H.plank(-half + .018, half - .018, TOP + low + .035 if low else TOP + .055, TOP + low + .058 if low else TOP + .078, z1 - .002, z1 + .010, "x", "Wood", .002)
        [H.plank(x - .011, x + .011, TOP, TOP + up - .03, z1 - .006, z1 + .008, "y", "Wood", .002) for x in ((-half + .011, -.215, .215, half - .011) if low else (-half + .011, half - .011))]
        if low:
            H.plank(-half + .018, half - .018, TOP + low - .016, TOP + low, z0, z1, "x", "Wood", .002)
    H.plank(-half, half, TOP + .14, TOP + .30, -.392, -.380, "x", "Wood", .002)
    funnels = (3, 6); r = np.random.default_rng(8)
    for z0, z1, up, low in steps:
        for i, x in enumerate(X):
            H.fuel(x + r.uniform(-.003, .003), (z0 + z1) / 2, TOP + low, "Fuel1" if i < 5 else "Fuel2", r.uniform(.56, .66), low > 0 or i not in funnels)
    zf = (steps[1][0] + steps[1][1]) / 2; [H.funnel(X[i], zf, TOP + .334 + .008) for i in funnels]
    # hose: hooked in the left funnel, tied at the edge, hanging down in front
    x = X[3]; y = TOP + .43; H.bent("Hose", [(x, y - .035, zf), (x + .012, y + .030, zf + .045), (x + .035, y + .010, zf + .115), (x + .030, y - .11, zf + .175), (x - .02, y - .29, zf + .235), (x - .11, TOP + .016, zf + .34), (x - .165, TOP + .014, ZF - .05), (x - .185, TOP + .008, ZF + .010), (x - .19, TOP - .06, ZF + .026), (x - .195, TOP - .16, ZF + .022), (x - .175, TOP - .245, ZF + .018)], .0125, 12, step=.012)
    c = A([x - .165, TOP + .014, ZF - .05]); t = np.linspace(0, 2 * np.pi, 20)
    for k in (-.012, .004, .018):
        H.bent("Cloth", [c + A([k * 1.2 + .004 * np.sin(2 * v), .004 + .018 * np.sin(v), k * .2 + .019 * np.cos(v)]) for v in t], .0048, 7, step=.008)
    H.bent("Cloth", [c + A([-.075, -.010, .008]), c + A([-.03, -.004, .012]), c + A([0, .012, .010]), c + A([.040, -.004, .014]), c + A([.085, -.010, .004])], .0045, 7)
    # measuring jug and cash tin
    jx, jz = .275, .115; H.lathe("Zinc", (jx, TOP, jz), [(0, 0), (0, .060), (.004, .062), (.150, .056), (.165, .060), (.170, .063), (.166, .057), (.006, .054), (.006, 0)], 30); H.bent("Zinc", [(jx + .056, TOP + .145, jz), (jx + .090, TOP + .148, jz + .01), (jx + .105, TOP + .110, jz + .015), (jx + .095, TOP + .055, jz + .012), (jx + .060, TOP + .035, jz)], .0065, 8, flat=1.7, up=F)
    H.put("Zinc", turn_in(A([[jx - .055, TOP + .168, jz + .030], [jx - .055, TOP + .168, jz - .030], [jx - .098, TOP + .180, jz], [jx - .058, TOP + .115, jz]]), [(0, 2, 3), (2, 1, 3)], A([[-.5, .2, .8], [-.5, .2, -.8], [-1, .3, 0], [-1, -.3, 0]]), np.zeros((4, 2))))
    for i in range(6):
        a = .15; l = .030 if i % 2 else .018; rr = .0625 - .006 * (i + 1) / 7; H.quad("Black", *(A([jx + (rr + .0006) * np.sin(a + u), TOP + .025 + i * .02 + v, jz + (rr + .0006) * np.cos(a + u)]) for u, v in ((0, 0), (l / .06, 0), (l / .06, .0025), (0, .0025))))
    bx, bz = .56, .135; H.pad("Zinc", (bx, TOP, bz), R, B, .215, .135, .010, .072, .003); H.pad("Zinc", (bx, TOP + .073, bz), R, B, .221, .141, .012, .026, .008); H.pad("Black", (bx, TOP + .0992, bz), R, B, .060, .008, .003, .0008, .0003)
    H.pad("Brass", (bx, TOP + .044, bz + .0755), R, UP, .026, .024, .004, .010, .002); H.bent("Iron", [(bx - .008, TOP + .056, bz + .081), (bx - .008, TOP + .074, bz + .081), (bx, TOP + .080, bz + .081), (bx + .008, TOP + .074, bz + .081), (bx + .008, TOP + .056, bz + .081)], .0022, 6, step=.004); H.pad("Zinc", (bx, TOP + .075, bz + .0695), R, UP, .020, .030, .003, .006, .001)
    # sign on two wire hooks
    im = weathered((232, 222, 198), (150, 110, 80), 12, 1024, amount=-.15).resize((1000, 640)); d = ImageDraw.Draw(im); d.rectangle((14, 14, 986, 626), outline=(110, 84, 66), width=7); red = (176, 44, 34); d.text((500, 150), "BENSIN", red, FN(BLACK, 216), "mm"); d.text((500, 350), "ECERAN", red, FN(BLACK, 204), "mm"); d.text((500, 530), "PERTALAMA • PERTAMAHAL", (50, 66, 78), FN(BLACK, 66), "mm")
    sw, sh, sx, sy, sz = .50, .32, 0., TOP - .085 - .32, ZF + .012; H.solid("Wood", rect(-sw / 2, 0, sw / 2, sh), (sx, sy, sz), R, UP, .009, tex=.42, back=True); H.print_("Papan", im, (sx - sw / 2, sy, sz + .0096), R, sw, sh, rough=.7)
    for s in (-1, 1):
        H.bent("Iron", [(s * .20, TOP - .005, ZF - .03), (s * .20, TOP + .005, ZF - .008), (s * .20, TOP - .004, ZF + .008), (s * .20, sy + sh + .01, ZF + .020), (s * .20, sy + sh - .022, ZF + .027), (s * .20, sy + sh - .020, ZF + .008)], .0028, 6, step=.008)
    # a tin with a lid on the right end, a jerry can and a bucket on the ground
    tx, tz = W / 2 + .092, .06; H.tin(tx, tz, .475, .075, .165); t = np.linspace(0, np.pi, 13); H.bent("Iron", np.stack([tx + 0 * t, .62 + .125 * np.sin(t), tz + .078 * np.cos(t)], 1), .003, 6); H.bent("Iron", [(W / 2 - .03, TOP - .018, tz), (W / 2 + .03, TOP - .014, tz), (tx, TOP - .012, tz), (tx + .012, TOP + .002, tz)], .005, 7)
    cx, cz = .49, .435
    body = rect(-.14, 0, .14, .30).union(Polygon([(-.14, .29), (.14, .29), (.14, .335), (.115, .36), (-.06, .36), (-.14, .315)])).buffer(-.022).buffer(.022, 6).difference(Polygon([(-.035, .285), (.095, .285), (.095, .325), (-.035, .325)]).buffer(.006, 4))
    e = .010; H.solid("Blue", body, (cx, .002, cz - .085 + e), R, UP, .17 - 2 * e, tex=.5, back=True)
    for z_, a in ((cz + .085 - e, R), (cz - .085 + e, L)):
        b = body if a == R else affinity.scale(body, -1, 1, origin=(0, 0)); H.solid("Blue", b.buffer(-.006), (cx, .002, z_), a, UP, e * .6, tex=.5); H.solid("Blue", b.buffer(-.012), (cx, .002, z_ + (e * .6 if a == R else -e * .6)), a, UP, e * .4, tex=.5); q = z_ + (e if a == R else -e)
        for s in (-1, 1):                                            # the pressed cross
            for k in (-1, 1):
                H.bent("Blue", [(cx + s * .030, .145 + k * .028, q - np.sign(a[0]) * .003), (cx + s * .085, .145 + k * .092, q - np.sign(a[0]) * .003)], .009, 8, flat=1.2)
        H.bent("Blue", [(cx + .032 * np.cos(v), .145 + .032 * np.sin(v), q - np.sign(a[0]) * .003) for v in np.linspace(0, 2 * np.pi, 21)], .007, 8)
    n = A([-.45, .89, 0]); n /= np.linalg.norm(n); o = A([cx - .098, .335, cz]); H.turned("Black", o, n, [(-.02, .030), (.004, .030), (.004, .034), (.034, .034), (.038, .030), (.038, 0)], 24); H.bent("Zinc", [o + n * .03, o + n * .075, o + n * .10 + A([-.012, .008, 0]), o + n * .12 + A([-.045, .012, 0])], .0125, 12, step=.01)
    H.block(cx - .14, cx + .14, cz - .085, cz + .085, .36); kx, kz = .915, .22; H.lathe("Red", (kx, 0, kz), [(0, 0), (0, .088), (.004, .092), (.205, .120), (.206, .127), (.232, .129), (.234, .122), (.02, .088), (.012, 0)], 36); H.bent("Iron", [(kx + .128 * np.cos(v), .215 - .085 * np.sin(v), kz + .035 + .10 * np.sin(v)) for v in np.linspace(0, np.pi, 15)], .003, 6); H.block(kx - .13, kx + .13, kz - .13, kz + .13, .235)
    H.finish(out, "meja-bensin", (1.95, 1.18, .95), (0, 0, 1.15), kind="furniture", plain=("Glass", "Mesh"))


if __name__ == "__main__":
    main(sys.argv[1])
