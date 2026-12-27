"""What a shop sells: packets with our own invented names in one picture, and the shelves, chillers and tills they stand in."""
from taman import *

GOODS = (("MIE\nKILAT", (238, 190, 40), (200, 40, 36)), ("KERIPIK\nRAMAI", (222, 70, 40), (250, 220, 80)), ("SUSU\nGIRANG", (240, 244, 250), (40, 110, 190)), ("TEH\nNINGRAT", (60, 130, 70), (246, 232, 180)), ("SABUN\nCEMERLANG", (80, 180, 210), (255, 255, 255)), ("KOPI\nMELEK", (74, 46, 32), (240, 190, 90)),
         ("BISKUIT\nLEGIT", (200, 130, 60), (110, 40, 26)), ("SAMPO\nBADAI", (70, 60, 140), (240, 240, 250)), ("PASTA\nCLING", (244, 248, 250), (210, 40, 60)), ("BERAS\nPULEN", (236, 226, 200), (40, 120, 60)), ("GULA\nMANIS", (250, 250, 246), (220, 90, 130)), ("SAUS\nNENDANG", (190, 26, 26), (255, 240, 200)),
         ("KECAP\nLEGAM", (40, 30, 28), (232, 60, 40)), ("SARDEN\nLAUT", (30, 90, 150), (250, 200, 60)), ("TISU\nLEMBUT", (186, 214, 236), (60, 90, 150)), ("WAFER\nKRIUK", (130, 60, 150), (252, 214, 90)), ("PERMEN\nSEGER", (100, 200, 140), (255, 255, 255)), ("COKLAT\nLUMER", (90, 44, 30), (250, 210, 170)),
         ("ROTI\nEMPUK", (246, 214, 150), (150, 70, 30)), ("MINYAK\nBENING", (244, 200, 60), (40, 110, 60)), ("DETERJEN\nWUSH", (30, 110, 210), (255, 230, 60)), ("NYAMUK\nMINGGAT", (30, 130, 80), (250, 240, 90)), ("POPOK\nKERING", (250, 190, 210), (70, 100, 190)), ("SIRUP\nMERONA", (180, 30, 60), (255, 235, 235)))
C, Q = 6, 4                                                                                    # columns and rows of the picture
WIDE = {0: .15, 1: .19, 2: .085, 3: .10, 4: .10, 5: .10, 6: .20, 7: .075, 8: .17, 9: .24, 10: .13, 11: .07, 12: .075, 13: .11, 14: .22, 15: .16, 16: .13, 17: .12, 18: .20, 19: .10, 20: .18, 21: .11, 22: .26, 23: .08}


def packets(w=170, h=230):
    im = Image.new("RGB", (C * w, Q * h)); d = ImageDraw.Draw(im)
    for i, (t, a, b) in enumerate(GOODS):
        x, y = i % C * w, i // C * h; d.rectangle((x, y, x + w, y + h), fill=a); d.polygon([(x, y + h * .62), (x + w, y + h * .48), (x + w, y + h), (x, y + h)], fill=b); c = tuple(int(v * .82) for v in a); d.rectangle((x, y, x + w, y + 12), fill=c); d.rectangle((x, y + h - 12, x + w, y + h), fill=tuple(int(v * .82) for v in b))
        d.ellipse((x + w * .28, y + h * .56, x + w * .72, y + h * .90), fill=a); d.ellipse((x + w * .36, y + h * .62, x + w * .64, y + h * .84), fill=tuple((p + 255) // 2 for p in b)); s = 60
        while max(d.textlength(q, f_(s)) for q in t.split("\n")) > w * .86:
            s -= 2
        for j, q in enumerate(t.split("\n")):
            d.text((x + w / 2, y + h * (.17 + .19 * j)), q, b, f_(s), "mm")
    return im


class Store(Terrace):
    def __init__(self):
        super().__init__(); self.M("Goods", image=packets(), rough=.45); self.goods = []; self.M("Rack", (.80, .81, .82), .5, .2); self.M("Price", (.93, .78, .16), .6)

    def packet(self, kind, c, face, w, h, d):
        """One packet standing with its front centre at c."""
        f = np.array(face, float); a = np.array([f[2], 0, -f[0]]); c = np.array(c, float); u, v = kind % C / C, 1 - (kind // C + 1) / Q; du, dv = 1 / C, 1 / Q; e = .006; p = lambda x, y, z: c + a * x + np.array(UP) * y - f * z; k = w / 2
        for q, n, uv in (((p(-k, 0, 0), p(k, 0, 0), p(k, h, 0), p(-k, h, 0)), f, (0, 0, 1, 1)), ((p(-k, h, 0), p(k, h, 0), p(k, h, d), p(-k, h, d)), UP, (0, .96, 1, .99)), ((p(k, 0, 0), p(k, 0, d), p(k, h, d), p(k, h, 0)), a, (.02, 0, .06, 1)), ((p(-k, 0, d), p(-k, 0, 0), p(-k, h, 0), p(-k, h, d)), -a, (.02, 0, .06, 1))):
            U = [(u + e * du + du * (1 - 2 * e) * s, v + dv * (e + (1 - 2 * e) * t)) for s, t in ((uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3]))]; self.goods.append((q, n, U))

    def row(self, p, q, face, y, h, d, fill=.94):
        """Packets side by side from p to q (x, z), a few kinds each with several of the same."""
        r = self.r; p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); t = (q - p) / l; s = .01; kind = int(r.integers(len(GOODS))); left = 0
        while True:
            if left <= 0:
                kind = int(r.integers(len(GOODS))); left = int(r.integers(2, 6)); hh = h * r.uniform(.62, .90)
            w = min(WIDE[kind], hh * 1.25); s += w + .008; left -= 1
            if s > l - .005:
                return
            if r.random() < fill:
                c = p + t * (s - w / 2 - .004); o = r.uniform(0, .015); self.packet(kind, (c[0] - face[0] * o, y, c[1] - face[2] * o), face, w - .004, hh, d)

    def stock(self):
        """Put all packets into the model; call once, before finish."""
        P = np.array([g[0] for g in self.goods]).reshape(-1, 3); N = np.repeat([np.array(g[1], float) for g in self.goods], 4, 0); U = np.array([g[2] for g in self.goods]).reshape(-1, 2); k = np.arange(0, len(P), 4); self.put("Goods", turn_in(P, np.concatenate([np.stack([k, k + 1, k + 2], 1), np.stack([k, k + 2, k + 3], 1)]), N, U))

    def rack(self, x0, x1, z0, z1, y, face, levels=(.16, .52, .86, 1.18, 1.48), top=1.75, back=True):
        """One side of a shelf: its back stands at the far side of `face`."""
        f = np.array(face, float); lz = abs(f[2]) > .5; b = self.box
        for i, h in enumerate(levels):
            b("Rack", x0, x1, y + h - .025, y + h, z0, z1, 1, 1.5, skip="d" if i == 0 else "")
            e = .012; q = (x0, x1, z1 if f[2] > 0 else z0 - e, z1 + e if f[2] > 0 else z0) if lz else (x1 if f[0] > 0 else x0 - e, x1 + e if f[0] > 0 else x0, z0, z1); b("Price", q[0], q[1], y + h - .04, y + h, q[2], q[3], 1, 1.5)
            nxt = (levels[i + 1] if i + 1 < len(levels) else top) - h - .04
            p, r_ = ((x0, z1 if f[2] > 0 else z0), (x1, z1 if f[2] > 0 else z0)) if lz else ((x1 if f[0] > 0 else x0, z0), (x1 if f[0] > 0 else x0, z1)); d = (z1 - z0 if lz else x1 - x0) - .04; self.row(p if not lz else p, r_, face, y + h, nxt, d)
        b("Rack", x0, x1, y, y + levels[0] - .025, z0 + (.03 if lz else 0), z1 - (.03 if lz else 0), 1, 1.5)
        if back:
            q = (x0, x1, z0, z0 + .02) if f[2] > .5 else (x0, x1, z1 - .02, z1) if f[2] < -.5 else (x0, x0 + .02, z0, z1) if f[0] > .5 else (x1 - .02, x1, z0, z1); b("Rack", q[0], q[1], y, y + top, q[2], q[3], 1, 1.5)

    def island(self, x, z0, z1, y, d=.38, top=1.50, head=None):
        """A shelf in the middle of the shop, along z, with a rack on both sides and at the end facing the street."""
        lv = (.16, .50, .82, 1.12); self.rack(x, x + d, z0, z1, y, (1, 0, 0), lv, top); self.rack(x - d, x, z0, z1, y, (-1, 0, 0), lv, top); self.rack(x - d, x + d, z1 + .01, z1 + .36, y, (0, 0, 1), lv, top)
        for z in (z0, z1 + .005):
            self.box("Rack", x - d, x + d, y, y + top, z - .012, z, 1, 1.5)
        self.block(x - d, x + d, z0 - .02, z1 + .37, y + top)

    def chiller(self, x0, x1, z, y, h=2.05, d=.62, shelves=5):
        """Glass doors with cold drinks, its back at z, facing the street."""
        b = self.box; n = max(1, round((x1 - x0) / .72)); w = (x1 - x0) / n; f = z + d; b("Black", x0, x1, y, y + .16, z, f, 1, 1.5); b("Rack", x0, x1, y + h - .05, y + h, z, f, 1, 1.5); b("White", x0, x1, y + .16, y + h - .05, z, z + .03, 1, .8, skip="blrtd"); b("Rack", x0 - .04, x0, y, y + h + .22, z, f, 1, 1); b("Rack", x1, x1 + .04, y, y + h + .22, z, f, 1, 1); b("Lamp", x0 + .03, x1 - .03, y + h - .07, y + h - .05, f - .10, f - .06, 1, 1.5)
        for i in range(shelves):
            s = y + .20 + i * (h - .30) / shelves; g = (h - .30) / shelves; b("Rack", x0, x1, s - .012, s, z + .03, f - .08, 1, 1.5); q = .02
            while q < x1 - x0 - .06:
                m = ("Cola", "Teh", "Water", "Orange", "Soda")[int(self.r.integers(5))]
                for _ in range(int(self.r.integers(3, 6))):
                    if q > x1 - x0 - .06:
                        break
                    e = g / .30; self.lathe(m, (x0 + q + .036, s, f - .13), [(0, .028), (.15 * e, .030), (.19 * e, .012), (.215 * e, .012)], 8); self.lathe("Cap", (x0 + q + .036, s + .212 * e, f - .13), [(0, .014), (.018, .014), (.019, 0)], 6); q += .070
        for i in range(n):
            u = x0 + i * w
            for q_ in ((u + .005, u + .045, y + .17, y + h - .06), (u + w - .045, u + w - .005, y + .17, y + h - .06), (u + .045, u + w - .045, y + .17, y + .21), (u + .045, u + w - .045, y + h - .10, y + h - .06)):
                b("Black", q_[0], q_[1], q_[2], q_[3], f - .03, f, 1, 2)
            self.quad("Glass", (u + .04, y + .2, f - .015), (u + w - .04, y + .2, f - .015), (u + w - .04, y + h - .1, f - .015), (u + .04, y + h - .1, f - .015)); b("Metal", u + w - .035, u + w - .015, y + .8, y + 1.2, f + .01, f + .03, 1, 2)
        self.block(x0 - .04, x1 + .04, z, f, y + h)
