"""Upright roadside billboard with a digital clock on top. 3.7 m high; the clock shows the real time (Building.showTime)."""
import sys
from bagian import *

H = Shop(); M, box = H.M, H.box; S = 3.72 / 990; X = lambda u: (u - 332) * S; Y = lambda v: (1301 - v) * S     # pixels of the front view
r = np.random.default_rng(5); n = 512
rust = np.clip(noise(n, (22, .7), (5, .4), seed=8) - 1.5, 0, 1)[..., None]; a = np.array((190, 62, 54)) * (1 + noise(n, (60, .03), (2, .012), seed=6)[..., None]); worn = Image.fromarray(np.clip(a * (1 - .45 * rust) + np.array((92, 52, 36)) * .45 * rust, 0, 255).astype(np.uint8))
M("Red", image=worn, rough=.55, metal=.1, coat=.15); M("Shade", (.24, .035, .03), .7); M("Concrete", image=stained((156, 155, 150), 3, 512, amount=.8), rough=.95); M("Steel", (.48, .49, .50), .35, .85); M("Dark", (.012, .012, .014), .25, coat=.5); M("Cable", (.10, .10, .11), .5); M("Off", (.045, .010, .010), .5); M("Box", (.42, .43, .44), .55)
M("Led", (.5, .02, .015), .4, glow=(1, .045, .02)); H.quiet += ["Off", "Led"]
T = 2.0

# --- foot and pole ----------------------------------------------------------------------------------------------------
H.lathe("Concrete", (0, 0, 0), [(0, 0), (0, .290), (.085, .292), (.112, .284), (.125, .262), (.125, 0)], 40); y0 = .125
box("Red", -.195, .195, y0, y0 + .022, -.195, .195, T); pole = .088; top = Y(550)
H.lathe("Red", (0, y0, 0), [(0, pole), (top - y0 - .02, pole), (top - y0, pole - .012), (top - y0 + .002, 0)], 28)
for k in range(4):                                                  # ribs and anchor bolts
    t = np.pi / 2 * k; d, e = np.array([np.cos(t), 0, np.sin(t)]), np.array([-np.sin(t), 0, np.cos(t)])
    H.solid("Red", Polygon([(pole - .004, .022), (.185, .022), (.185, .045), (pole + .012, .19), (pole - .004, .19)]), np.array([0, y0, 0]) - e * .006, d, UP, .012, tex=T, back=True) if k % 2 == 0 else H.solid("Red", Polygon([(pole - .004, .022), (.185, .022), (.185, .045), (pole + .012, .19), (pole - .004, .19)]), np.array([0, y0, 0]) - e * .006, d, UP, .012, tex=T, back=True)
    c = (d + e) * .150; H.lathe("Steel", (c[0], y0 + .022, c[2]), [(0, 0), (0, .026), (.005, .026), (.005, .019), (.022, .019), (.022, .011), (.045, .011), (.048, 0)], 6)

# --- panel: a deep frame in front of the pole --------------------------------------------------------------------------
x0, x1, p0, p1 = X(146), X(519), Y(1024), Y(402); zf, zb = pole + .235, pole + .012; w, h = x1 - x0, p1 - p0; t = .062
for q in ((x0, x1, p0, p0 + t), (x0, x1, p1 - t, p1), (x0, x0 + t, p0 + t, p1 - t), (x1 - t, x1, p0 + t, p1 - t)):
    box("Red", *q, zb, zf, T)
for q in ((x0 + t, x1 - t, p0 + t, p0 + t + .016), (x0 + t, x1 - t, p1 - t - .016, p1 - t), (x0 + t, x0 + t + .016, p0 + t, p1 - t), (x1 - t - .016, x1 - t, p0 + t, p1 - t)):
    box("Shade", *q, zf - .045, zf - .012, T)
H.sheet("Red", rect(0, 0, w - 2 * t, h - 2 * t), (x1 - t, p0 + t, zb + .05), L, UP, T)
for v in (562, 713, 862):                                            # back: cross bars
    box("Red", x0 + t, x1 - t, Y(v) - .018, Y(v) + .018, zb + .012, zb + .05, T)
for e, xs in ((L, x0), (R, x1)):                                      # vents in the sides
    for v0 in (463, 922):
        for i in range(5):
            y_ = Y(v0) - i * .034; box("Shade", *sorted((xs, xs + e[0] * .004)), y_ - .006, y_ + .006, zf - .15, zf - .07)

# the poster
W_, H_ = 768, 1400; im = Image.new("RGB", (W_, H_)); yy, xx = np.mgrid[:H_, :W_]; g = np.clip(1.05 - np.hypot((xx - W_ * .5) / W_, (yy - H_ * .22) / H_ * .8), .35, 1)[..., None]; im = Image.fromarray(np.clip(np.array((214, 30, 42)) * g + 8, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
for q, c in (([(0, 560), (300, 420), (768, 640), (768, 1180), (0, 1260)], (110, 8, 24, 70)), ([(0, 900), (420, 700), (330, 980), (768, 860), (768, 1220), (0, 1260)], (92, 6, 20, 110)), ([(330, 0), (520, 0), (250, 520), (180, 500)], (255, 90, 80, 34)), ([(560, 120), (768, 60), (768, 420), (640, 470)], (255, 90, 80, 26))):
    d.polygon(q, fill=c)
ft = lambda s, b=BLACK: ImageFont.truetype(b, s)
d.rounded_rectangle((36, 40, 266, 70), 4, fill=(255, 160, 150, 120)); d.text((W_ - 36, 72), "Sinyal Sebatang", (255, 255, 255), ft(50, INTER % "BlackItalic"), "rm")
for t_, s, y_ in (("BONUS", 158, 300), ("SETIAP HARI!", 104, 420)):
    a = Image.new("RGBA", (W_, 260), (0, 0, 0, 0)); q = ImageDraw.Draw(a); f_ = ft(s); q.text((W_ / 2 + 5, 137), t_, (110, 6, 20), f_, "mm", stroke_width=11, stroke_fill=(110, 6, 20)); q.text((W_ / 2, 130), t_, (255, 255, 255), f_, "mm"); a = a.rotate(5, resample=Image.BICUBIC); im.paste(a, (0, y_ - 130), a)
d = ImageDraw.Draw(im, "RGBA")
for x_, (a, b, c) in ((170, ("TELEPON", "100", "MENIT")), (W_ - 176, ("INTERNET", "100", "24 JAM"))):
    d.text((x_, 706), a, (255, 255, 255), ft(43, BOLD), "mm"); d.text((x_, 782), b, (255, 255, 255), ft(104), "mm"); d.text((x_, 858), c, (255, 255, 255), ft(43, BOLD), "mm")
d.polygon([(0, 1212), (W_, 1130), (W_, 1240), (0, 1240)], fill=(226, 34, 44)); d.rectangle((0, 1226, W_, H_), fill=(248, 246, 244)); a = Image.new("RGBA", (300, 200), (0, 0, 0, 0)); q = ImageDraw.Draw(a); q.rounded_rectangle((20, 24, 262, 170), 12, fill=(168, 20, 32), outline=(255, 210, 205), width=4)
for i in range(4):
    q.rounded_rectangle((52 + i * 26, 130 - 18 * (i + 1) - 4, 70 + i * 26, 130), 4, fill=(255, 255, 255, 255 if i == 0 else 90))
q.text((246, 152), "SIM", (255, 255, 255), ft(30), "rs"); a = a.rotate(4, resample=Image.BICUBIC); im.paste(a, (14, 1086), a)
d = ImageDraw.Draw(im); d.text((36, 1322), "Jernih di dekat jendela.", (90, 88, 88), ft(27, MEDIUM), "lm"); d.text((36, 1358), "Syarat dan sinyal berlaku.", (140, 138, 138), ft(22, MEDIUM), "lm")
for i in range(4):
    d.rounded_rectangle((548 + i * 16, 1344 - 11 * (i + 1), 559 + i * 16, 1344), 3, fill=(206, 28, 40) if i == 0 else (222, 214, 212))
d.text((W_ - 36, 1330), "Sebatang", (206, 28, 40), ft(26), "rm")
iw, ih = w - 2 * t - .032, h - 2 * t - .032; H.print_("Iklan", im, (x0 + t + .016, p0 + t + .016, zf - .035), R, iw, ih, rough=.3, glow=.9)

# --- back: clamps, hatch, junction box, conduit -----------------------------------------------------------------------
for v in (581, 969):
    y_ = Y(v); H.lathe("Red", (0, y_ - .058, 0), [(0, pole), (0, pole + .012), (.116, pole + .012), (.116, pole)], 28); box("Red", -.165, .165, y_ - .055, y_ + .055, zb - .022, zb + .012, T)
    for x_ in (-.135, .135):
        for o_ in (-.028, .028):
            H.turned("Steel", (x_, y_ + o_, zb - .022), B, [(0, .012), (.010, .012), (.011, 0)], 6)
for e in (-1, 1):                                                   # gussets under the panel
    H.solid("Red", Polygon([(0, 0), (e * .10, .115), (0, .115)] if e > 0 else [(0, 0), (0, .115), (-.10, .115)]), (e * (pole - .01), p0 - .115, pole + .05), R, UP, .012, tex=T, back=True)
bx = lambda u: (1114 - u) * S
box("Red", bx(1056), bx(966), Y(989), Y(880), zb + .02, zb + .036, T); box("Shade", bx(1048), bx(1041), Y(946), Y(924), zb + .008, zb + .02)
for v in (901, 966):
    H.rod("Steel", (bx(966), Y(v) - .03, zb + .018), (bx(966), Y(v) + .03, zb + .018), .012, 8)
box("Red", bx(1266), bx(1217), Y(488), Y(441), zb + .015, zb + .05, T)
for u in (1222, 1261):
    for v in (446, 483):
        H.turned("Steel", (bx(u), Y(v), zb + .015), B, [(0, .008), (.004, .008), (.005, 0)], 8)
cx = bx(1186); H.bent("Cable", [(cx, Y(365), zb - .01), (cx, Y(480), zb - .02), (cx, Y(585), zb - .02), (cx + .02, Y(612), zb - .06), (cx * .5, Y(632), -pole - .05), (.01, Y(650), -pole - .045), (0, Y(690), -pole - .022), (0, Y(900), -pole - .022), (0, Y(1105), -pole - .022)], .013, 8)
for v in (470, 662, 760, 1080):
    y_ = Y(v); z_ = zb - .018 if v < 600 else -pole - .012; q = cx if v < 600 else 0; box("Steel", q - .024, q + .024, y_ - .007, y_ + .007, z_ - .022, z_ + .012)
box("Box", -.060, .060, Y(1155), Y(1105), -pole - .062, -pole + .02); box("Steel", -.052, .052, Y(1151), Y(1109), -pole - .066, -pole - .062)

# --- the clock ------------------------------------------------------------------------------------------------------------
c0, c1, d0, d1 = X(231), X(434), Y(389), Y(311); zc = (zf + zb) / 2; dz = .078
box("Red", c0, c1, d0, d1, zc - dz, zc + dz - .02, T); fr = .028
for q in ((c0, c1, d0, d0 + fr), (c0, c1, d1 - fr, d1), (c0, c0 + fr, d0 + fr, d1 - fr), (c1 - fr, c1, d0 + fr, d1 - fr)):
    box("Red", *q, zc + dz - .02, zc + dz, T, skip="b")
H.sheet("Dark", rect(0, 0, c1 - c0 - 2 * fr, d1 - d0 - 2 * fr), (c0 + fr, d0 + fr, zc + dz - .016), R, UP)
for x_ in (X(260), X(404)):
    box("Red", x_ - .028, x_ + .028, p1, d0, zc - .03, zc + .03, T)
for u in (1043, 1186):
    box("Red", bx(u) - .034, bx(u) + .034, Y(472), Y(352), zb - .014, zb + .004, T)
    for v in (362, 440, 462):
        H.turned("Steel", (bx(u), Y(v), zb - .014), B, [(0, .010), (.007, .010), (.008, 0)], 6)
gh, gw, th = .185, .098, .024; cy = (d0 + d1) / 2; zl = zc + dz - .0135; lean = .06
def seg(k):
    a, b, m, e = gw / 2 - th / 2, gh / 2 - th / 2, th / 2, .003
    hor = lambda y: Polygon([(-a + e, y), (-a + e + m, y + m), (a - e - m, y + m), (a - e, y), (a - e - m, y - m), (-a + e + m, y - m)]); ver = lambda x, y0, y1: Polygon([(x, y0 + e), (x + m, y0 + e + m), (x + m, y1 - e - m), (x, y1 - e), (x - m, y1 - e - m), (x - m, y0 + e + m)])
    return affinity.skew(dict(a=hor(b), g=hor(0), d=hor(-b), f=ver(-a, 0, b), b=ver(a, 0, b), e=ver(-a, -b, 0), c=ver(a, -b, 0))[k], np.degrees(lean), origin=(0, 0))
xs = [-.222, -.092, .092, .222]; i = 0
for j, x_ in enumerate(xs):
    for k in "abcdefg":
        g_ = seg(k); H.sheet("Off", g_, (x_, cy, zl), R, UP); H.pivot(f"Clock{i}", (x_, cy, zl + .001), digit=j, segment=k); H.sheet("Led", g_, (x_, cy, zl + .001), R, UP, node=f"Clock{i}"); i += 1
dots = unary_union([Point(s * .003, s * .042).buffer(.013, 8) for s in (-1, 1)]); H.pivot(f"Clock{i}", (0, cy, zl + .001), digit=-1); H.sheet("Off", dots, (0, cy, zl), R, UP); H.sheet("Led", dots, (0, cy, zl + .001), R, UP, node=f"Clock{i}")
H.block(-.24, .24, -.24, .24, 2.2)
H.finish(sys.argv[1], "reklame-jam", (w, Y(311), zf + .29), (.9, 0, 2.2), kind="furniture", reach=.6, use=dict(on="Nyalakan lampu", off="Matikan lampu"), open=False)
