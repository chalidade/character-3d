"""Things people carry: an old leather suitcase, a 19 litre water gallon and a food courier's insulated backpack.
barang-bawaan.py out_folder [koper-lawas|galon-air|tas-antar ...]"""
from umum import *

A = np.array
FN = lambda f_, s: ImageFont.truetype(f_, s)


def outline(w, h, rad, k=6):
    """A rounded rectangle round 0, anticlockwise, closed; the same number of points whatever its size."""
    a = np.linspace(0, np.pi / 2, k); q = np.vstack([np.stack([sx * (w / 2 - rad) + rad * np.cos(a + o), sy * (h / 2 - rad) + rad * np.sin(a + o)], 1) for sx, sy, o in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, np.pi * 1.5))]); return np.vstack([q, q[:1]])


class Goods(Public):
    def pad(self, mat, c, a, b, w, h, rad, t, edge=.006, tex=.3, node="Building", base=0.):
        """A cushion with rounded corners and edges, lying on the plane through c along a and b and rising by t."""
        c, a, b = (np.asarray(v, float) for v in (c, a, b)); n = np.cross(a, b); e = min(edge, t); rows = []
        for d, y in [(0, base)] + [(e * (1 - np.cos(s)), t - e + e * np.sin(s)) for s in np.linspace(0, np.pi / 2, 5)]:
            q = outline(w - 2 * d, h - 2 * d, max(rad - d, .0008)); rows.append(c + q[:, :1] * a + q[:, 1:] * b + n * y)
        g = A(rows); p, tri, m = skin(g)[:3]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(outline(w, h, rad), axis=0), axis=1))]; self.put(mat, turn_in(p, tri, m, np.stack([np.tile(l, len(g)), np.repeat(np.linspace(0, t, len(g)), g.shape[1])], 1) / tex), node=node)
        self.sheet(mat, Polygon(outline(w - 2 * e, h - 2 * e, max(rad - e, .0008))[:-1]), c + n * t, a, b, tex, .5, node)

    def hollow(self, mat, o, a, b, w, h, rad, depth, wall=.006, inner=None, node="Building", tex=.3):
        """A tube with a rounded rectangle as its section, open at both ends, running from o towards a x b."""
        big, small = Polygon(outline(w, h, rad)[:-1]), Polygon(outline(w - 2 * wall, h - 2 * wall, max(rad - wall, .002))[:-1]); self.solid(mat, big.difference(small), o, a, b, depth, tex=tex, node=node, back=True)
        if inner:
            t = .0012; self.solid(inner, small.difference(small.buffer(-t)), o, a, b, depth - .0005, tex=tex, node=node)

    def ribbon(self, mat, path, side, w, t, node="Building", step=.012, tex=.1, taut=False):
        """A strap of width w and thickness t along a path; side: the direction of its width; taut: straight between the points."""
        q = A(path, float) if taut else smooth(path, False, 12); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; k = max(3, int(l[-1] / step)); s = np.linspace(0, l[-1], k); q = np.stack([np.interp(s, l, q[:, i]) for i in range(3)], 1); q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4 if taut else q[1:-1]; d = unit(np.gradient(q, axis=0)); u = np.asarray(side, float); m = unit(np.cross(d, u)); o = outline(w, t, min(w, t) * .42, 4)
        g = q[:, None] + o[None, :, :1] * u + o[None, :, 1:] * m[:, None]; p, tri, nn = skin(g)[:3]; c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]
        if np.einsum("ij,ij->i", nn, p - np.repeat(q, len(o), 0)).mean() < 0:
            tri, nn = tri[:, ::-1], -nn
        self.put(mat, turn_in(p, tri, nn, np.stack([np.tile(c, k), np.repeat(s, len(o))], 1) / tex), node=node)
        for e in (0, -1):
            self.put(mat, turn_in(g[e][:-1], [(0, i, i + 1) if e else (0, i + 1, i) for i in range(1, len(o) - 2)], np.tile(d[e] * (1 if e else -1), (len(o) - 1, 1)), np.zeros((len(o) - 1, 2))), node=node)

    def buckle(self, mat, c, a, b, w, h, t=.004, r=.0022, node="Building", pin=True):
        """A metal frame round a strap with its pin."""
        c, a, b = (np.asarray(v, float) for v in (c, a, b)); n = np.cross(a, b); q = outline(w, h, .008, 5); self.bent(mat, c + n * t + q[:, :1] * a + q[:, 1:] * b, r, 7, node, step=.006)
        if pin:
            self.bent(mat, [c + n * (t + .002) + b * h / 2, c + n * (t + .004), c + n * (t + .001) - b * h / 2], r * .75, 6, node, step=.01)


def leather(rgb, n=1024, seed=3, scratches=70):
    g = np.random.default_rng(seed); im = image(rgb, noise(n, (120, .035), (30, .035), (6, .03), (1, .03), seed=seed)); d = ImageDraw.Draw(im, "RGBA")
    for _ in range(scratches):
        x, y = g.uniform(0, n, 2); t = g.normal(-.8, .35); l = g.uniform(10, 90); d.line([(x, y), (x + np.cos(t) * l, y - np.sin(t) * l)], fill=(214, 160, 118, int(g.uniform(40, 130))) if g.random() < .6 else (70, 36, 22, 90), width=int(g.integers(1, 4)))
    for _ in range(26):
        x, y, r = *g.uniform(0, n, 2), g.uniform(8, 46); d.ellipse((x - r, y - r * .6, x + r, y + r * .6), fill=(90, 46, 28, 26))
    return im


def sticker(kind, w=300, h=220, seed=1):
    """An old travel label, worn at the edges; all of our own making."""
    g = np.random.default_rng(seed); s = 2; W, Hh = w * s, h * s; im = Image.new("RGB", (W, Hh), (222, 206, 168)); d = ImageDraw.Draw(im); red, blue, ink = (176, 62, 48), (64, 82, 122), (72, 66, 58); mid = lambda y, t, z, c: d.text((W / 2, y), t, c, FN(BLACK, z), "mm")
    if kind == "kereta":
        d.rectangle((14, 14, W - 14, Hh - 14), outline=red, width=8); mid(84, "BATAVIA", 112, red); d.rectangle((90, 214, 420, 290), fill=ink); d.rectangle((400, 170, 500, 290), fill=ink); d.rectangle((130, 160, 160, 220), fill=ink); [d.ellipse((x, 270, x + 62, 332), fill=ink, outline=(222, 206, 168), width=6) for x in (100, 180, 260, 340, 424)]; d.polygon([(500, 300), (548, 332), (490, 332)], fill=ink); [d.ellipse((120 - i * 26, 120 - i * 4, 180 - i * 22, 160 - i * 4), fill=(170, 158, 134)) for i in range(3)]; mid(Hh - 56, "SEPUR LAWAS", 62, red)
    elif kind == "kapal":
        d.rectangle((14, 14, W - 14, Hh - 14), outline=blue, width=6); mid(66, "KAPAL LAUT", 78, blue); d.polygon([(90, 230), (520, 230), (470, 310), (130, 310)], fill=ink); d.rectangle((180, 180, 420, 232), fill=(120, 110, 92)); [d.rectangle((x, 120, x + 36, 184), fill=red) for x in (220, 300, 370)]; [d.arc((x, 300, x + 80, 340), 0, 180, blue, 7) for x in range(50, 540, 80)]; mid(Hh - 56, "NUSANTARA", 66, blue)
    elif kind == "cap":
        d.ellipse((30, 30, W - 30, Hh - 30), outline=blue, width=14); d.ellipse((66, 60, W - 66, Hh - 60), outline=blue, width=6); mid(150, "HOTEL", 74, red); mid(236, "MELATI", 100, blue); mid(316, "1932", 60, red)
    else:
        d.rectangle((14, 14, W - 14, Hh - 14), outline=ink, width=6); d.ellipse((150, 70, W - 150, 330), outline=red, width=10); [d.arc((150 + i * 36, 70, W - 150 - i * 36, 330), 0, 360, ink, 4) for i in (1, 2, 3)]; [d.line((160, y, W - 160, y), fill=ink, width=4) for y in (140, 200, 260)]; mid(Hh - 60, "KELILING JAWA", 58, red)
    a = np.asarray(im, float) * (1 + .10 * noise(512, (18, 1), (2, .5), seed=seed)[np.arange(Hh) % 512][:, np.arange(W) % 512][..., None]); e = Image.new("L", (W, Hh), 0); ImageDraw.Draw(e).polygon([(x + g.uniform(0, 14) * (1 if x < W / 2 else -1), y + g.uniform(0, 14) * (1 if y < Hh / 2 else -1)) for x, y in [(t, 2) for t in np.linspace(4, W - 4, 14)] + [(W - 3, t) for t in np.linspace(8, Hh - 8, 10)] + [(t, Hh - 3) for t in np.linspace(W - 4, 4, 14)] + [(3, t) for t in np.linspace(Hh - 8, 8, 10)]], fill=255)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im.putalpha(e); return im.resize((w, h), Image.LANCZOS)


def koper_lawas(out):
    """An old leather suitcase with brass corners that lies down and opens. .0012 m to a pixel of the drawing."""
    H = Goods(); M = H.M; W, HH, D, y0 = .56, .31, .222, .008; zs, zb, zf, yc = D / 2 - .068, -D / 2, D / 2, .008 + .155; t = .007
    M("Leather", image=leather((158, 88, 54)), rough=.62, coat=.12); M("Strap", image=leather((112, 58, 34), 512, 5, 14), rough=.55, coat=.15); M("Seam", (.50, .30, .17), .8); M("Brass", image=image((176, 142, 76), noise(256, (26, .12), (3, .05), (1, .03), seed=4)), rough=.34, metal=.85); M("BrassDark", (.22, .16, .07), .5, .7); M("Dark", (.02, .016, .012), .7)
    n = 512; y, x = np.mgrid[:n, :n]; c = np.full((n, n, 3), (226, 218, 192), float)
    for k, (q, col) in enumerate(((x, (122, 156, 172)), (y, (122, 156, 172)))):
        for off, wid in ((0, 26), (40, 8), (-22, 8)):
            m = ((q - 64 - off) % 128) < wid; c[m] = c[m] * .55 + A(col) * .45
    im = Image.fromarray((c * (1 + .03 * noise(n, (1, 1)))[..., None]).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for i in range(4):
        for j in range(4):
            u, v = i * 128 + 8, j * 128 + 8; [d.ellipse((u + 12 * np.cos(a) - 8, v + 12 * np.sin(a) - 8, u + 12 * np.cos(a) + 8, v + 12 * np.sin(a) + 8), fill=(186, 146, 96)) for a in np.arange(5) * 1.2566]
    M("Lining", image=im, rough=.95); M("Elastic", (.20, .15, .10), .9)
    H.pivot("Putar", (0, 0, -(D + HH) / 4), openAngle=3.1416, axis="y"); H.pivot("Rebah", (0, .0, zb), "Putar", openAngle=-1.5708, axis="x"); H.pivot("Lid", (0, y0 + .004, zs), "Rebah", openAngle=1.98, axis="x"); BODY, LID = "Rebah", "Lid"
    H.hollow("Leather", (0, yc, zb), R, UP, W, HH, .014, D - .068 - .001, t, node=BODY); H.hollow("Leather", (0, yc, zs + .001), R, UP, W, HH, .014, .067, t, node=LID)
    H.pad("Leather", (0, yc, zb + .004), L, UP, W, HH, .014, .004, .004, node=BODY); H.pad("Leather", (0, yc, zf - .004), R, UP, W, HH, .014, .004, .004, node=LID)
    # lining: four sides and the bottom of both halves, all facing inwards
    w, h = W / 2 - t - .001, HH / 2 - t - .001; q = lambda *p, N: H.quad("Lining", *[(px, yc + py, pz) for px, py, pz in p], tex=.17, node=N)
    for N, z0, z1, bz in ((BODY, zb + .005, zs - .002, 1), (LID, zf - .005, zs + .002, -1)):
        P = [(-w, -h), (w, -h), (w, h), (-w, h)]
        for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
            c4 = [(ax, ay, z0), (ax, ay, z1), (bx, by, z1), (bx, by, z0)]; q(*(c4 if bz > 0 else c4[::-1]), N=N)
        c4 = [(*p, z0) for p in P]; q(*(c4 if bz > 0 else c4[::-1]), N=N)
    # pocket in the lid, straps in the body
    g = A([[(-u * .42, yc - .095 + (.125 - .018 * np.sin(np.pi * (u + .5))) * v, zf - .006 - .012 * np.sin(np.pi * (u + .5)) * (.4 + .6 * v) * (1 + .25 * np.sin(u * 60) * v)) for u in np.linspace(-.5, .5, 40)] for v in np.linspace(0, 1, 6)]); pp = skin(g, False); H.put("Lining", turn_in(pp[0], pp[1], pp[2], pp[3] * [2.4, .8]), node=LID); H.bent("Elastic", g[-1], .0028, 6, LID, step=.012)
    for s in (-1, 1):
        H.ribbon("Elastic", [(s * .13, yc - h + .004, zs - .035), (s * .13, yc - h + .005, zb + .010), (s * .13, yc + h - .005, zb + .010), (s * .13, yc + h - .004, zs - .035)], R, .026, .003, BODY, taut=True); H.buckle("Brass", (s * .13, yc - .03, zb + .010), R, UP, .036, .026, node=BODY)
    # seams along the edges
    for N, z in ((BODY, zs - .006), (BODY, zb + .016), (LID, zs + .008), (LID, zf - .014)):
        o = outline(W + .0012, HH + .0012, .0145)
        for i in range(len(o) - 1):
            l = np.linalg.norm(o[i + 1] - o[i])
            if l > .1:
                k = int(l / .011); [H.rod("Seam", (*(o[i] + (o[i + 1] - o[i]) * (j + .2) / k + [0, yc]), z), (*(o[i] + (o[i + 1] - o[i]) * (j + .75) / k + [0, yc]), z), .0009, 4, N) for j in range(k)]
    for N, z in ((LID, zf + .0004), (BODY, zb - .0004)):
        o = outline(W - .026, HH - .026, .012)
        for i in range(len(o) - 1):
            l = np.linalg.norm(o[i + 1] - o[i])
            if l > .1:
                k = int(l / .011); [H.rod("Seam", (*(o[i] + (o[i + 1] - o[i]) * (j + .2) / k + [0, yc]), z), (*(o[i] + (o[i + 1] - o[i]) * (j + .75) / k + [0, yc]), z), .0009, 4, N) for j in range(k)]
    # brass corners: a flap on each of three faces, rounded where they end, with rivets
    s_, r_ = .054, .0028; flap = Polygon([(0, 0), (s_, 0), (s_, .020), *[(.020 + .034 * np.cos(a) * 1.0, .020 + .034 * np.sin(a)) for a in np.linspace(.1, np.pi / 2 - .1, 9)], (.020, s_), (0, s_)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz, N in ((1, LID), (-1, BODY)):
                X, Y, Z = sx * (W / 2 + .0022), yc + sy * (HH / 2 + .0022), sz * (D / 2 + .0022)
                for o, a, b, u, v, nn in (((0, 0, Z - sz * r_), A(R) * sz, A(UP), X * sz, Y, (0, 0, sz)), ((X - sx * r_, 0, 0), A(B) * sx, A(UP), -Z * sx, Y, (sx, 0, 0)), ((0, Y - sy * r_, 0), A(R) * sy, A(B), X * sy, -Z, (0, sy, 0))):
                    pts = A(flap.exterior.coords) * [-np.sign(u - (0 if abs(u) > 1e-9 else 0)), -np.sign(v - (yc if v == Y and nn[1] == 0 else 0))] + [u, v]; H.solid("Brass", Polygon(pts), o, a, b, r_, tex=.2, node=N)
                    for e, g_ in ((.012, .012), (.042, .012), (.012, .042), (.034, .034)):
                        pp = A([u - np.sign(u) * e, v - np.sign(v - (yc if nn[1] == 0 else 0)) * g_]); H.turned("Brass", A(o, float) + a * pp[0] + b * pp[1] + A(nn) * r_, nn, [(0, .0036), (.0012, .0032), (.002, .0016), (.0022, 0)], 10, N)
                for ax in range(3):                                      # round the sharp edges off
                    e = np.zeros(3); e[ax] = -[sx, sy, sz][ax] * s_; k = .0012; p = A([X - sx * k, Y - sy * k, Z - sz * k]); H.rod("Brass", p, p + e, .0022, 8, N)
    # straps with buckles, anchor plates and loops
    for s in (-1, 1):
        x = s * .129; sw = .034; H.ribbon("Strap", [(x, yc + HH / 2 + .0025, zs + .002), (x, yc + HH / 2 + .0026, zf - .004), (x, yc + HH / 2 - .004, zf + .0028), (x, yc, zf + .0028), (x, yc - HH / 2 + .008, zf + .0028), (x, yc - HH / 2 - .002, zf - .008), (x, yc - HH / 2 - .0022, zs + .002)], R, sw, .0045, LID, taut=True, step=.006)
        H.ribbon("Strap", [(x, yc + HH / 2 + .0025, zs - .001), (x, yc + HH / 2 + .0026, zb + .004), (x, yc + HH / 2 - .004, zb - .0028), (x, yc, zb - .0028), (x, yc - HH / 2 + .008, zb - .0028), (x, yc - HH / 2 - .002, zb + .008), (x, yc - HH / 2 - .0022, zs - .001)], R, sw, .0045, BODY, taut=True, step=.006)
        yb = yc + .058; H.ribbon("Strap", [(x, yb + .03, zf + .006), (x, yb + .006, zf + .0095), (x, yb - .03, zf + .0080), (x, yb - .075, zf + .0085), (x, yb - .098, zf + .011)], R, .027, .0035, LID); H.solid("Strap", Point(0, 0).buffer(.0134, 8), (x, yb - .096, zf + .0085), R, UP, .0036, node=LID); H.buckle("Brass", (x, yb, zf + .006), R, UP, .044, .036, .006, .0026, LID); H.soft("Strap", (x, yb - .036, zf + .009), (.040, .011, .009), .002, .1, LID)
        [H.solid("Dark", Point(0, 0).buffer(.0022, 4), (x, yb - v, zf + .0102 + (.001 if v > .06 else 0)), R, UP, .0006, node=LID) for v in (.022, .055, .072, .088)]
        dm = Polygon([(-.040, 0), (-.030, .012), (-.018, .010), (-.012, .013), (.012, .013), (.018, .010), (.030, .012), (.040, 0), (.030, -.012), (.018, -.010), (.012, -.013), (-.012, -.013), (-.018, -.010), (-.030, -.012)]); H.solid("Strap", dm, (x, yc - .093, zf + .0045), R, UP, .0035, node=LID); [H.turned("Brass", (x + e * .028, yc - .093, zf + .008), F, [(0, .0045), (.0015, .004), (.0024, 0)], 12, LID) for e in (-1, 1)]
        H.solid("Strap", dm, (x, yc + HH / 2 + .0045, -.012), R, B, .0035, node=BODY); [H.turned("Brass", (x + e * .028, yc + HH / 2 + .008, -.012), UP, [(0, .0045), (.0015, .004), (.0024, 0)], 12, BODY) for e in (-1, 1)]
        # latches: a lock plate and a hinged hasp, on the front and across the split on top
        X = s * .198; hs = Polygon([(-.018, .012), (-.012, .020), (.012, .020), (.018, .012), (.008, .002), (.008, -.026), (-.008, -.026), (-.008, .002)])
        for o, a, b, n_, N1, N2, y1, y2 in (((X, yc + .071, zf + .0004), R, UP, F, LID, LID, 0, .034), ((X, yc + HH / 2 + .0004, zs + .010), R, B, UP, BODY, LID, .040, .006)):
            o, a, b, n_ = (A(v, float) for v in (o, a, b, n_)); H.pad("Brass", o + b * y1, a, b, .060, .040, .004, .004, .0012, node=N1); [H.turned("Brass", o + b * (y1 + v) + a * u + n_ * .004, n_, [(0, .0032), (.001, .0028), (.0018, 0)], 9, N1) for u in (-.025, .025) for v in (-.015, .015)]; k = o + b * y1 - a * s * .012 + n_ * .004
            H.turned("Brass", k, n_, [(0, .0095), (.0018, .0090), (.0022, .0072), (.001, .0068), (.001, 0)], 24, N1); H.solid("Dark", unary_union([Point(0, .0015).buffer(.0022, 5), Polygon([(-.0010, 0), (.0010, 0), (.0018, -.0045), (-.0018, -.0045)])]), k + n_ * .0012, a, b, .0003, node=N1)
            if N1 == LID:
                H.solid("Brass", hs, o + b * y2 + a * s * .008 + n_ * .0044, a, b, .0026, tex=.2, node=N2); H.rod("Brass", o + b * (y2 + .002) + a * (s * .008 - .009) + n_ * .008, o + b * (y2 + .002) + a * (s * .008 + .009) + n_ * .008, .0028, 8, N2)
            else:
                H.solid("Brass", affinity.scale(hs, 1, -1, origin=(0, 0)), o - b * .020 + a * s * .008 + n_ * .0044, a, b, .0026, tex=.2, node=N2); H.rod("Brass", o - b * .018 + a * (s * .008 - .009) + n_ * .008, o - b * .018 + a * (s * .008 + .009) + n_ * .008, .0028, 8, N2)
        # handle fittings
        hx, ty = s * .072, yc + HH / 2; H.pad("Strap", (s * .083, ty, -.030), R, B, .046, .026, .010, .004, .0015, node=BODY); H.turned("Brass", (s * .096, ty + .004, -.030), UP, [(0, .0045), (.0015, .004), (.0024, 0)], 12, BODY); H.bent("Brass", [(hx, ty + .002, -.043), (hx - s * .001, ty + .020, -.043), (hx - s * .003, ty + .034, -.040), (hx - s * .003, ty + .036, -.030), (hx - s * .003, ty + .034, -.020), (hx - s * .001, ty + .020, -.017), (hx, ty + .002, -.017)], .0026, 8, BODY, step=.006)
        for z in (-.07, .06, .0):
            [H.turned("Brass", (s * (W / 2 + .0002), yc + v, z), (s, 0, 0), [(0, .0036), (.0014, .003), (.0022, 0)], 9, LID if z > zs else BODY) for v in (-.10, 0, .10) if not (z == 0 and v)]
    p = [(-.076, ty + .024, -.030), (-.072, ty + .040, -.030), (-.050, ty + .054, -.030), (0, ty + .061, -.030), (.050, ty + .054, -.030), (.072, ty + .040, -.030), (.076, ty + .024, -.030)]; H.bent("Strap", p, [.0075, .0085, .0105, .0115, .0105, .0085, .0075], 14, BODY, step=.008); q_ = smooth(p, False, 14)
    for e in (-1, 1):
        [H.rod("Seam", q_[i] + A([0, .0015, e * .0112]), q_[i] + (q_[i + 1] - q_[i]) * .6 + A([0, .0015, e * .0112]), .0009, 4, BODY) for i in range(14, len(q_) - 15, 1)]
    # labels from its travels
    for i, (kind, px, py, w_, tl) in enumerate((("kereta", -.056, .024, .078, .26), ("kapal", .052, .088, .070, -.28), ("kereta", .062, -.058, .080, .20), ("cap", -.206, -.045, .072, .10), ("bumi", .196, -.055, .060, -.35))):
        a, b = A([np.cos(tl), np.sin(tl), 0]), A([-np.sin(tl), np.cos(tl), 0]); h_ = w_ * 220 / 300; H.print_(f"Label{kind}", sticker(kind, seed=i + 2), A([px, yc + py, zf + .0007 + i * .0001]) - a * w_ / 2 - b * h_ / 2, a, w_, h_, b, .85, node=LID)
    H.quiet += ["Lining"]
    # luggage tag on a string round the right strap
    im = Image.new("RGB", (260, 460), (214, 186, 140)); d = ImageDraw.Draw(im); d.ellipse((60, 150, 200, 290), outline=(90, 80, 66), width=5); d.text((130, 220), "13", (90, 80, 66), FN(BLACK, 60), "mm"); [d.line((40, y, 220, y), fill=(120, 104, 80), width=4) for y in (330, 364, 398)]; d.text((130, 120), "MILIK", (150, 60, 44), FN(BLACK, 40), "mm"); M("Tag", image=image((214, 186, 140), noise(128, (9, .06))), rough=.95); M("TagPrint", image=im, rough=.95); M("String", (.52, .42, .27), .95)
    tl = -.22; a, b = A([np.cos(tl), np.sin(tl), 0]), A([-np.sin(tl), np.cos(tl), 0]); o = A([.172, yc + .012, zf + .006]); H.solid("Tag", Polygon([(-.019, -.034), (.019, -.034), (.019, .024), (.009, .034), (-.009, .034), (-.019, .024)]), o, a, b, .0012, node=LID, back=True); H.print_("TagPrint", None, o + A(F) * .0014 - a * .0175 - b * .033, a, .035, .055, b, node=LID)
    H.solid("Strap", Point(0, .027).buffer(.0042, 8), o + A(F) * .001, a, b, .0008, node=LID); e = o + b * .027 + A(F) * .0022; H.bent("String", [e, e + (-.006, .018, .002), (.146, yc + .055, zf + .010), (.129, yc + .100, zf + .0075), (.110, yc + .098, zf + .003), (.112, yc + .092, zf + .002), (.129, yc + .092, zf + .0085), (.150, yc + .052, zf + .008), e + (.003, .012, .001), e], .0011, 5, LID, step=.008)
    [H.soft("Strap", (sx * .23, .004, sz * .085), (.024, .008, .018), .003, node=BODY) for sx in (-1, 1) for sz in (-1, .4)]
    H.finish(out, "koper-lawas", (.57, .40, .24), (.70, 0, .35), kind="furniture", reach=.05, plain=("Lining", "Elastic"), use=dict(on="Buka koper", off="Tutup koper"), open=True)


def galon_air(out):
    """A 19 litre gallon of drinking water with a handle in its back. .00125 m to a pixel of the drawing."""
    H = Goods(); M = H.M; Y = lambda v: (688 - v) * .00125
    M("Botol", (.10, .36, .74), .10, coat=.5, alpha=.50); M("Air", (.07, .30, .66), .08, alpha=.42); M("Cap", (.07, .20, .52), .38, coat=.2); M("Emboss", (.80, .92, 1.0), .2, alpha=.75)
    prof = [(688, 86), (686, 98), (680, 107), (668, 111), (650, 111), (640, 108), (634, 103), (626, 102), (540, 102), (533, 104), (527, 109), (520, 111), (504, 111), (497, 109), (492, 104), (486, 102), (452, 102), (446, 104), (440, 109), (432, 111), (416, 111), (408, 107), (400, 98), (388, 84), (378, 68), (366, 50), (354, 38), (342, 31), (334, 28.5), (326, 28), (324, 31), (320, 31), (318, 28), (300, 27)]
    v = A(prof, float); k = np.linspace(0, len(v) - 1, 150); vy, vr = (np.interp(k, np.arange(len(v)), gaussian_1(v[:, i], k)) for i in (0, 1)); n = 128; a = np.linspace(0, 2 * np.pi, n + 1); s, c = np.sin(a), np.cos(a)
    def radius(y, r):                                               # a hollow in the back where the hand goes in, a flat wall behind the handle
        t = np.clip((Y(468) - y) / .022, 0, 1) * np.clip((y - Y(612)) / .022, 0, 1); t = t * t * (3 - 2 * t); flat = .050 / np.maximum(-c, 1e-3); e = np.clip((-c - .38) / .30, 0, 1); e = e * e * (3 - 2 * e); return r * (1 - t * e) + np.minimum(r, flat) * t * e
    g = A([np.stack([radius(Y(y), r * .00125) * s, 0 * s + Y(y), radius(Y(y), r * .00125) * c], 1) for y, r in zip(vy, vr)]); p, tri, m = skin(g)[:3]
    if (m * (p - A([0, 1, 0]) * p[:, 1:2])).sum(1).mean() < 0:
        tri, m = tri[:, ::-1], -m
    H.put("Botol", turn_in(p, tri, m, np.zeros((len(p), 2)))); H.sheet("Botol", Point(0, 0).buffer(.107, 24), (0, .0015, 0), R, F, 1., 1.)
    gi = g[4:104] * [.965, 1, .965] + [0, .002, 0]; p, tri, m = skin(gi)[:3]
    if (m * (p - A([0, 1, 0]) * p[:, 1:2])).sum(1).mean() < 0:
        tri, m = tri[:, ::-1], -m
    H.put("Air", turn_in(p, tri, m, np.zeros((len(p), 2))))
    H.bent("Botol", [(0, Y(470), -.098), (0, Y(480), -.121), (0, Y(500), -.127), (0, Y(520), -.125), (0, Y(545), -.127), (0, Y(570), -.125), (0, Y(592), -.127), (0, Y(608), -.120), (0, Y(618), -.098)], [.002, .017, .0155, .0145, .0158, .0145, .0158, .017, .002], 18, flat=1.0, step=.006)
    w, h = 1024, 580; im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im); [d.line((0, y, w, y), fill=tuple(int(q) for q in A([232, 245, 252]) * (1 - y / h) + A([120, 190, 230]) * y / h)) for y in range(h)]; hill = lambda pts, col: d.polygon([tuple(q) for q in pts], fill=col)
    hill([(300, 215), (400, 120), (440, 150), (520, 50), (590, 130), (630, 105), (740, 215)], (92, 150, 196)); [hill(q, (250, 253, 255)) for q in ([(520, 50), (480, 100), (506, 96), (520, 118), (540, 92), (562, 98)], [(400, 120), (372, 147), (394, 142), (410, 156), (424, 138)], [(630, 105), (606, 126), (630, 124), (646, 138), (658, 124)])]
    x = np.linspace(0, w, 60)
    for b_, am, ph, col in ((420, 36, 0, (52, 132, 192)), (462, 34, 1.6, (22, 92, 158)), (504, 26, 3.0, (12, 60, 120))):
        hill([(0, h), *zip(x, b_ + am * np.sin(x / 165 + ph)), (w, h)], col)
    d.rounded_rectangle((26, 24, 200, 78), 10, fill=(22, 92, 158)); d.text((113, 51), "SUMBER ALAM", (255, 255, 255), FN(BLACK, 21), "mm"); d.text((w / 2, 268), "AIR MINERAL", (14, 66, 128), FN(BLACK, 92), "mm"); d.text((w / 2, 362), "ALAMI", (14, 66, 128), FN(BLACK, 92), "mm"); d.text((w - 110, 510), "19L", (255, 255, 255), FN(BLACK, 84), "mm"); d.text((40, 514), "Isi bersih 19 liter", (225, 240, 250), FN(BOLD, 30), "lm"); d.rectangle((0, 0, w - 1, h - 1), outline=(22, 92, 158), width=9); M("Iklan", image=im, rough=.35, coat=.3)
    def patch(mat, y0, y1, half, rad, up=2):
        u = np.linspace(-half, half, 30); g_ = A([np.stack([rad * np.sin(u), 0 * u + y, rad * np.cos(u)], 1) for y in np.linspace(y0, y1, up)]); q = skin(g_, False); fl = (q[2] * q[0] * [1, 0, 1]).sum(1).mean() < 0; H.put(mat, turn_in(q[0], q[1][:, ::-1] if fl else q[1], -q[2] if fl else q[2], q[3] * .996 + .002))
    patch("Iklan", Y(624), Y(542), .70, .1290)
    im = Image.new("RGBA", (256, 128), (225, 243, 255, 0)); d = ImageDraw.Draw(im); d.text((128, 64), "19 L", (225, 243, 255, 40), FN(BLACK, 100), "mm", stroke_width=6, stroke_fill=(235, 248, 255, 235)); M("Timbul", image=im, rough=.2); patch("Timbul", Y(486), Y(454), .26, .1288)
    # cap with fine ribs and its tear strip
    H.pivot("Tutup", (0, Y(326), 0), openShift=[0, .10, 0]); N = "Tutup"; H.turned("Cap", (0, Y(329), 0), UP, [(0, .0350), (.0, .0372), (.008, .0372), (.0092, .0362), (.0102, .0362), (.0112, .0372), (.036, .0366), (.0405, .0345), (.0420, .030), (.0408, .0285), (.0408, 0)], 48, N); H.turned("Cap", (0, Y(329), 0), UP, [(.040, 0), (0.0, .0)], 8, N)
    for i in range(60):
        t = i * np.pi / 30; H.rod("Cap", (.0368 * np.sin(t), Y(329) + .013, .0368 * np.cos(t)), (.0364 * np.sin(t), Y(329) + .035, .0364 * np.cos(t)), .0009, 4, N)
    H.ribbon("Cap", [(.0355, Y(329) + .010, .014), (.0385, Y(329) + .002, .015), (.0400, Y(329) - .008, .0155), (.0400, Y(329) - .015, .0155)], unit(A([[-.4, 0, 1.]]))[0], .013, .0022, N, .004)
    H.turned("Botol", (0, Y(302), 0), UP, [(-.02, .0325), (.008, .0325), (.008, .029), (-.02, .029)], 32)
    H.finish(out, "galon-air", (.28, .49, .28), (.55, 0, .25), kind="furniture", reach=.05, plain=("Botol", "Air", "Emboss", "Timbul", "Cap"), use=dict(on="Buka tutup", off="Tutup lagi"), open=True)


def gaussian_1(a, k):
    from scipy.ndimage import gaussian_filter1d
    fine = np.interp(np.linspace(0, len(a) - 1, len(a) * 8), np.arange(len(a)), a); return np.interp(np.arange(len(a)), np.linspace(0, len(a) - 1, len(a) * 8), gaussian_filter1d(fine, 3, mode="nearest"))


def tas_antar(out):
    """A courier's insulated backpack whose lid opens on a foil inside with a divider and a cup holder. .0018 m to a pixel of the drawing."""
    H = Goods(); M = H.M; n = 256; y, x = np.mgrid[:n, :n]; W, D, yl, yt, rad = .42, .27, .425, .478, .035
    weave = .06 * np.where((x // 4 + y // 4) % 2, 1, -1) + noise(n, (40, .05), (9, .03), (1, .025)); M("Green", image=image((46, 146, 62), weave), rough=.55, coat=.12); M("GreenDark", image=image((34, 112, 48), weave), rough=.6); M("Black", image=image((40, 42, 45), .10 * np.where((x // 8) % 2, 1, -1) + noise(n, (1, .05))), rough=.8); M("Plastic", (.035, .037, .040), .42); M("Pad", image=image((62, 64, 67), .16 * np.cos(x * np.pi / 8) * np.cos(y * np.pi / 8) + noise(n, (1, .05))), rough=.9); M("Metal", (.62, .64, .66), .3, .9); M("Zip", (.16, .17, .18), .45, .5); M("Reflect", (.78, .80, .80), .25, .35)
    f_ = noise(512, (26, .03), (7, .05), (2, .04), seed=6); yy, xx = np.mgrid[:512, :512]; quilt = np.minimum(np.abs((xx + yy) % 64 - 32), np.abs((xx - yy) % 64 - 32)) < 2; M("Foil", image=image((206, 210, 214), f_ - .22 * quilt), rough=.34, metal=.35, double=True); M("Paper", (.94, .94, .91), .9)
    net = np.zeros((128, 128, 4), np.uint8); yy, xx = np.mgrid[:128, :128]; net[..., :3] = 34; net[..., 3] = np.where((np.abs((xx + yy) % 16 - 8) < 2.4) | (np.abs((xx - yy) % 16 - 8) < 2.4), 235, 60); M("Net", image=Image.fromarray(net), rough=.8); M("Window", (.72, .90, .74), .12, coat=.8, alpha=.38)
    ring = lambda y, w, d, r, k=8: (lambda q: np.stack([q[:, 0], 0 * q[:, 0] + y, -q[:, 1]], 1))(outline(w, d, r, k)); zf, zb = D / 2, -D / 2
    H.hollow("Green", (0, .006, 0), R, B, W, D, rad, yl - .006, .010, "Foil"); H.pad("Black", (0, 0, 0), R, B, W - .004, D - .004, rad, .010, .003); H.quad("Foil", (-W / 2 + .01, .014, zf - .01), (W / 2 - .01, .014, zf - .01), (W / 2 - .01, .014, zb + .01), (-W / 2 + .01, .014, zb + .01), .2)
    for y_ in (.012, yl - .004):
        H.bent("Black", ring(y_, W + .003, D + .003, rad), .0042, 7, step=.02)
    for sx in (-1, 1):                                              # piping down the corners
        for z in (zf - .010, zb + .010):
            H.rod("Black", (sx * (W / 2 - .008), .012, z + .002 * np.sign(z)), (sx * (W / 2 - .008), yl, z + .002 * np.sign(z)), .0040, 7)
    # the lid
    H.pivot("Lid", (0, yl, zb + .004), openAngle=-1.75, axis="x"); N = "Lid"; H.pad("Green", (0, yl + .012, 0), R, B, W + .004, D + .004, rad, yt - yl - .012, .016, node=N); H.sheet("Foil", Polygon(outline(W - .01, D - .01, rad)[:-1]), (0, yl + .0045, 0), R, F, .2, .5, N); H.bent("Plastic", ring(yl + .0075, W + .005, D + .005, rad), .0072, 8, N, step=.02); H.bent("Zip", ring(yl + .0075, W + .0185, D + .0185, rad + .005), .0016, 5, N, step=.03); H.bent("Black", ring(yt - .010, W - .003, D - .003, rad), .0032, 6, N, step=.02)
    for s in (-1, 1):
        H.soft("Metal", (s * .012, yl + .007, zf + .013), (.013, .015, .008), .003, node=N); H.bent("Metal", [(s * .013, yl, zf + .017), (s * .019, yl - .018, zf + .018), (s * .022, yl - .036, zf + .016)], .0040, 7, N, step=.006, flat=1.6)
    H.soft("Black", (0, yt + .0012, 0), (W - .03, .0036, .042), .0015, .1, N); [H.pad("Black", (s * .115, yt + .002, 0), R, B, .050, .046, .004, .0032, .001, node=N) for s in (-1, 1)]
    for s in (-1, 1):                                               # stitched crosses
        [H.rod("Metal", (s * .115 - .017, yt + .0055, -.015 * k), (s * .115 + .017, yt + .0055, .015 * k), .0006, 4, N) for k in (-1, 1)]
    H.ribbon("Black", [(-.098, yt + .005, 0), (-.080, yt + .022, 0), (-.050, yt + .036, 0), (0, yt + .040, 0), (.050, yt + .036, 0), (.080, yt + .022, 0), (.098, yt + .005, 0)], F, .026, .005, N); H.bent("Green", [(-.052, yt + .0355, 0), (0, yt + .041, 0), (.052, yt + .0355, 0)], .0115, 12, N, step=.01, flat=1.25, up=UP)
    # front: receipt window, pocket with the lettering
    fy = lambda v: (617 - v) * .0018; zc = zf + .0005; H.pad("Black", (0, fy(437), zc), R, UP, .222, .134, .008, .004, .0015); H.pad("Green", (0, fy(437), zc + .0012), R, UP, .206, .118, .006, .0036, .001); H.quad("Paper", (-.090, fy(471), zc + .0056), (-.012, fy(471), zc + .0056), (-.012, fy(402), zc + .0056), (-.090, fy(402), zc + .0056)); im = Image.new("RGB", (300, 400), (244, 244, 238)); d = ImageDraw.Draw(im); d.text((150, 40), "PESANAN", (40, 40, 40), FN(BLACK, 38), "mm")
    for i, (a, b) in enumerate((("Nasi goreng", "18.000"), ("Es teh", "5.000"), ("Kerupuk", "2.000"), ("Ongkir", "8.000"), ("TOTAL", "33.000"))):
        d.text((26, 110 + i * 48), a, (60, 60, 60), FN(BOLD, 26), "lm"); d.text((274, 110 + i * 48), b, (60, 60, 60), FN(BOLD, 26), "rm")
    d.line((26, 278, 274, 278), fill=(60, 60, 60), width=3); [d.rectangle((40 + i * 9, 340, 40 + i * 9 + (3 if i % 3 else 6), 385), fill=(40, 40, 40)) for i in range(24)]; H.print_("Struk", im, (-.089, fy(470), zc + .0060), R, .076, .124); H.quad("Window", (-.098, fy(470), zc + .0072), (.098, fy(470), zc + .0072), (.098, fy(404), zc + .0072), (-.098, fy(404), zc + .0072))
    pc = fy(549); H.pad("Green", (0, pc, zf), R, UP, .372, .236, .030, .050, .014); o = outline(.374, .238, .030, 8); H.bent("Plastic", np.stack([o[:, 0], o[:, 1] + pc, 0 * o[:, 0] + zf + .024], 1), .0060, 8, step=.02); H.bent("Zip", np.stack([o[:, 0] * 1.028, o[:, 1] * 1.044 + pc, 0 * o[:, 0] + zf + .024], 1), .0014, 5, step=.03)
    q = outline(.352, .216, .022, 8); H.bent("Black", np.stack([q[:, 0], q[:, 1] + pc, 0 * q[:, 0] + zf + .0475], 1), .0026, 6, step=.02); H.pad("Reflect", (0, fy(523), zf + .0496), R, UP, .345, .026, .002, .0014, .0005); H.soft("Metal", (-.192, fy(545), zf + .024), (.009, .014, .012), .003); H.bent("Metal", [(-.196, fy(549), zf + .024), (-.198, fy(562), zf + .025), (-.197, fy(574), zf + .025)], .0036, 6, step=.006)
    im = Image.new("RGBA", (1024, 400), (255, 255, 255, 0)); d = ImageDraw.Draw(im); d.text((512, 130), "DELIVERY", (255, 255, 255, 255), FN(BLACK, 205), "mm"); d.text((512, 310), "ANTAR MAKANAN", (255, 255, 255, 255), FN(BLACK, 116), "mm"); H.print_("Iklan", im, (-.146, fy(607), zf + .0504), R, .292, .114)
    # sides: strap with a clip, net pocket above a green one
    sy = lambda v: (617 - v) * .0018
    for s in (-1, 1):
        a, n_, X = (B if s > 0 else F), A([s, 0, 0.]), s * W / 2; a = A(a, float); P = lambda u, v, w=0.: A([X, sy(v), 0]) + a * u + n_ * w
        H.pad("Black", P(0, 414), a, UP, .205, .038, .003, .004, .0015); H.ribbon("Black", [P(0, 402, .006), P(0, 440, .008), P(0, 480, .007), P(0, 556, .006)], a, .034, .004)
        H.pad("Plastic", P(0, 408, .008), a, UP, .040, .040, .006, .008, .003); H.pad("Plastic", P(0, 434, .008), a, UP, .034, .030, .004, .007, .003); H.pad("Black", P(0, 409, .016), a, UP, .018, .022, .003, .001, .0005); H.pad("Plastic", P(0, 464, .009), a, UP, .042, .016, .003, .005, .002)
        g = A([[P(u, 556 - 74 * t, .004 + .020 * np.cos(u / .24 * np.pi) * (1 - .2 * t)) for u in np.linspace(-.115, .115, 14)] for t in np.linspace(0, 1, 5)]); r = skin(g, False, True); H.put("Net", turn_in(r[0], r[1], r[2], r[3] * [7, 4])); H.bent("Black", g[-1], .0055, 7, step=.012, flat=1.3)
        g = A([[P(u, 612 - 58 * t, .003 + (.020 * np.cos(u / .24 * np.pi) + .001) * min(1, t * 3 + .15)) for u in np.linspace(-.115, .115, 14)] for t in np.linspace(0, 1, 9)]); r = skin(g, False); H.put("Green", turn_in(r[0], r[1], r[2], r[3] * [.8, .4])); H.bent("Black", g[-1], .0034, 6, step=.012)
    # back: pads, two shoulder straps, chest and hip belts
    H.pad("Pad", (0, .205, zb), L, UP, .350, .385, .05, .010, .006); Q = lambda x_, v, w: (x_, sy(v), zb - w)
    for s in (-1, 1):
        H.pad("Green", (s * .182, .215, zb), L, UP, .040, .38, .012, .012, .005); H.pad("Pad", (s * .088, .235, zb - .009), L, UP, .100, .270, .030, .016, .012)
        x0, x1 = s * .092, s * .118; H.ribbon("Green", [Q(x0, 352, .004), Q(x0, 346, .040), Q(x0, 366, .082), Q(x0, 410, .112), Q((x0 + x1) / 2, 460, .118), Q(x1, 505, .100)], R, .060, .013, tex=.3); H.ribbon("Pad", [Q(x0, 358, .004), Q(x0, 355, .036), Q(x0, 373, .073), Q(x0, 412, .100), Q((x0 + x1) / 2, 460, .106), Q(x1, 503, .088)], R, .070, .010)
        H.ribbon("Black", [Q(x0, 350, .006), Q(x0, 342, .040), Q(x0, 363, .090), Q(x0, 410, .121), Q((x0 + x1) / 2, 460, .127), Q(x1, 508, .108)], R, .024, .004); q_ = smooth([Q(x0, 352, .004), Q(x0, 346, .040), Q(x0, 366, .082), Q(x0, 410, .112), Q((x0 + x1) / 2, 460, .118), Q(x1, 505, .100)], False, 12); H.ribbon("Reflect", q_[39:46], R, .0605, .0155, taut=True, step=.004)
        H.pad("Plastic", Q(x1, 512, .096), L, UP, .040, .030, .004, .008, .003); H.ribbon("Black", [Q(x1, 515, .100), Q(x1 + s * .010, 545, .070), Q(x1 + s * .018, 575, .030), Q(x1 + s * .022, 592, .004)], R, .024, .003); H.ribbon("Black", [Q(x1, 517, .108), Q(x1 + s * .004, 548, .106), Q(x1 + s * .010, 585, .092), Q(x1 + s * .008, 612, .094)], R, .022, .003); H.pad("Green", (s * .150, .060, zb), L, UP, .066, .070, .012, .012, .005)
        H.ribbon("Black", [Q(s * .118, 484, .110), Q(s * .060, 488, .116), Q(s * .020, 490, .118)], UP, .020, .003); H.ribbon("Black", [Q(s * .165, 588, .010), Q(s * .100, 592, .034), Q(s * .030, 595, .042)], UP, .034, .005); H.pad("Plastic", Q(s * .064, 488, .114), L, UP, .016, .028, .003, .007, .002); H.pad("Plastic", Q(s * .066, 593, .036), L, UP, .018, .042, .003, .009, .002)
    H.pad("Plastic", Q(0, 490, .114), L, UP, .046, .026, .006, .010, .004); H.pad("Plastic", Q(0, 595, .036), L, UP, .062, .040, .008, .014, .005); g = A([[(-u * .30, .075 + .10 * np.sqrt(max(0, 1 - (u * 2) ** 2)) * t, zb - .011 - .008 * np.sin(np.pi * t)) for u in np.linspace(-.5, .5, 24)] for t in np.linspace(0, 1, 5)]); r = skin(g, False); H.put("Pad", turn_in(r[0], r[1], r[2], r[3] * 3)); H.bent("Black", g[-1], .0035, 6, step=.02)
    # inside: a shelf over the back half, a cup in its holder
    H.pad("Foil", (0, .205, -.055), R, B, W - .024, .125, .004, .008, .002, tex=.2, base=-.001); H.quad("Foil", (-W / 2 + .012, .204, -.118), (W / 2 - .012, .204, -.118), (W / 2 - .012, .204, .007), (-W / 2 + .012, .204, .007), .2)
    c = A([-.11, .014, .062]); M("Cup", (.93, .93, .91), .4); H.lathe("Cup", c, [(0, 0), (0, .030), (.115, .041), (.115, 0)], 24); H.lathe("Plastic", c + (0, .115, 0), [(0, .043), (.006, .044), (.012, .040), (.016, .039), (.016, 0)], 24); H.bent("Black", [c + A([.041 * np.sin(t), .070, .041 * np.cos(t)]) for t in np.linspace(0, 2 * np.pi, 25)], .0045, 6, step=.01, flat=2.2, up=UP)
    M("Kraft", image=image((190, 146, 96), noise(256, (20, .04), (1, .04))), rough=.9); H.soft("Kraft", (.085, .068, .035), (.150, .105, .130), .004); H.soft("Green", (.085, .122, .035), (.030, .002, .132), .0008)
    H.finish(out, "tas-antar", (.45, .53, .46), (.62, 0, .40), kind="furniture", reach=.06, plain=("Foil", "Net", "Window", "Paper", "Lid"), use=dict(on="Buka tas", off="Tutup tas"), open=True)


ALL = {"koper-lawas": koper_lawas, "galon-air": galon_air, "tas-antar": tas_antar}
if __name__ == "__main__":
    for n_ in sys.argv[2:] or ALL:
        ALL[n_](f"{sys.argv[1]}/{n_}.glb")
