"""Bicycles that can be ridden: gentleman's, step-through, carrier, folding, mountain, BMX and road. Drawn along x, the front to +x. python3 kayuh.py out [name]"""
import contextlib
from shapely.ops import unary_union
from kamar import *
from perabotan import _flat, _grain, _wood
from ikan import tabung_
from pendingin import skin as kulit

for k, rgb, rough, metal, coat in (("CatHitam", (.014, .015, .017), .30, .2, 1), ("CatMerahS", (.42, .018, .020), .30, .1, 1), ("CatPerakS", (.46, .48, .50), .32, .7, .6), ("CatAbuS", (.050, .054, .060), .42, .3, .4), ("CatPutihS", (.74, .75, .74), .30, .1, 1),
                                   ("CatToska", (.02, .30, .30), .32, .1, 1), ("CatBiruS", (.03, .12, .42), .32, .1, 1), ("CatKuningS", (.72, .42, .03), .34, .1, 1), ("CatPinkS", (.72, .16, .30), .34, .1, 1), ("KulitCokelat", (.20, .075, .028), .50, 0, .3), ("Emas4", (.66, .44, .14), .35, .5, 0), ("KremS", (.78, .72, .58), .45, 0, .3)):
    rgb = tuple(round(255 * (1.055 * v ** (1 / 2.4) - .055)) for v in rgb); LOOK[k] = _flat(rgb, rough, metal, coat=coat) if coat else _flat(rgb, rough, metal)


@contextlib.contextmanager
def bagian(H, name, at, parent=None, tilt=0, on=True):
    """What is drawn inside belongs to a part that turns about `at`."""
    if not on:
        yield; return
    Q, t, s = H.T[-1]; p = Q @ np.array(at, float) * s + t; H.B.node(name, (-p[2], -p[1], p[0]), parent, tilt=tilt); old = H.into; H.into = name; yield; H.into = old


def busur(H, mat, c, r, a0, a1, w=.022, rata=.30):
    """A mudguard: a strip round the wheel at c, from angle a0 to a1 (degrees, 0 = front)."""
    a = np.radians(np.linspace(a0, a1, 26)); q = np.linspace(-1, 1, 7); rows = []
    for v in a:
        d = np.array([np.cos(v), np.sin(v), 0]); rows.append([np.array(c) + d * (r - .010 * k * k) + np.array([0, 0, w * k]) for k in np.concatenate([q, q[::-1]])]); rows[-1][7:] = [p - d * .003 for p in rows[-1][7:]]
    p, t, n, uv = kulit(rows, wrap=True, sharp=50); mid = np.array(c, float)
    k = (n * unit(p - mid)).sum(1)[np.linalg.norm(p[:, :2] - mid[:2], axis=1) > r - .002]
    if k.sum() < 0:
        t, n = t[:, ::-1], -n
    H.put(mat, turn_in(p, t, n, uv))


def sadel(H, at, l=.26, w=.15, t=.05, mat="KulitCokelat", pegas=False, celah=False):
    """A saddle, its middle at `at`, nose to +x."""
    s = np.linspace(0, 1, 22); wide = np.interp(s, [0, .06, .18, .36, .58, .80, .94, 1], [.30, .74, 1, .86, .40, .24, .20, .02]) * w / 2; a = np.linspace(0, 2 * np.pi, 21)[:-1]; rows = []
    for u, b in zip(s, wide):
        th = t * np.interp(u, [0, .05, .3, .8, 1], [.35, .8, 1, .7, .1]); y = .012 * np.cos(u * np.pi * 1.6) + np.where(np.sin(a) > 0, .42, .62) * th * np.sin(a) * np.abs(np.sin(a)) ** .1; z = b * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8; rows.append(np.stack([0 * a - l * .46 + l * u, y - (.010 * (1 - (z / max(b, 1e-3)) ** 2) * (np.sin(a) > 0) if celah and .15 < u < .75 else 0), z], 1) + at)
    p, tr, n, uv = kulit(rows, wrap=True, sharp=70, out=np.array(at)); H.put(mat, turn_in(p, tr, n, uv)); x, y, _ = at
    if pegas:
        for z in (-.045, .045):
            q = np.linspace(0, 8 * np.pi, 66); H.bent("Chrome", np.stack([x - l * .34 + .015 * np.cos(q), y - .020 - q / q[-1] * .055, z + .015 * np.sin(q)], 1), .0032, 6, step=.004); H.rod("Chrome", (x - l * .34, y - .075, z), (x + l * .10, y - .070, z * .4), .004, 6)
        H.bent("Chrome", [(x - l * .34, y - .075, -.05), (x - l * .36, y - .078, 0), (x - l * .34, y - .075, .05)], .0045, 6)
        [H.turned("Emas4", (x - l * .38 + i * .012, y + .018 - .003 * abs(i), z * (.055 - .004 * i)), UP, [(0, .005), (.003, .004), (.004, 0)], 10) for i in range(3) for z in (-1, 1)]
    else:
        [H.rod("Chrome", (x - l * .26, y - .034, z), (x + l * .26, y - .030, z * .5), .0035, 6) for z in (-.022, .022)]


def gear(H, c, r, z, gigi=40, mat="Chrome", t=.003, lubang=5):
    """A toothed ring with arms."""
    a = np.linspace(0, 2 * np.pi, gigi * 4 + 1)[:-1]; k = np.where((np.arange(gigi * 4) % 4) < 2, r, r - .0055); o = Polygon(np.stack([k * np.cos(a), k * np.sin(a)], 1)); inner = Point(0, 0).buffer(r * .80)
    o = o.difference(inner) if lubang else o
    if lubang:
        o = unary_union([o, Point(0, 0).buffer(r * .24)] + [Polygon([(np.cos(q - .20) * r * .2, np.sin(q - .20) * r * .2), (np.cos(q - .10) * r * .84, np.sin(q - .10) * r * .84), (np.cos(q + .10) * r * .84, np.sin(q + .10) * r * .84), (np.cos(q + .20) * r * .2, np.sin(q + .20) * r * .2)]) for q in np.arange(lubang) * 2 * np.pi / lubang])
    H.solid(mat, o, (c[0], c[1], z), R, UP, t, back=True)


def rantai_(H, bb, rb, ax, ra, z, turun=0):
    """The chain round both gears; `turun`: how far a derailleur pulls it down."""
    bb, ax = np.array(bb[:2]), np.array(ax[:2]); d = unit((bb - ax)[None])[0]; u = np.array([-d[1], d[0]]); f = lambda q: (*q, z)
    front = [bb + rb * (np.cos(v) * d + np.sin(v) * u) for v in np.linspace(np.pi / 2, -np.pi / 2, 12)]
    if turun:
        j = ax + [.015, -ra - .025]; k = ax + [.005, -turun]; line = [ax + ra * u] + front + [k + [.012, -.022], k + [-.010, -.018], k + [-.018, 0], j + [.018, .004]] + [ax + ra * (np.cos(v) * -d + np.sin(v) * -u) for v in np.linspace(.6, -np.pi / 2, 8)]
        for p in (j, k):
            H.turned("BajaGelap", f(p), F, [(-.005, .0), (-.005, .018), (.005, .018), (.005, 0)], 14)
        H.beam("BajaGelap", (*j, z + .010), (*k, z + .010), .016, .004, F); H.soft("BajaGelap", (ax[0] - .004, ax[1] - .035, z + .018), (.034, .050, .020), .006)
    else:
        line = [ax + ra * u] + front + [ax + ra * (np.cos(v) * -d + np.sin(v) * u) for v in np.linspace(-np.pi / 2, np.pi / 2, 9)]
    H.bent("Steel", [f(p) for p in line], .0045, 5, flat=.7, up=F, step=.03) if len(line) else None


J = dict(  # r wheel, w tyre, wb wheelbase, bb, S top of the seat tube, T and L ends of the head, kh drop of the pedal arm, sd saddle, st the bar's clamp
    onthel=dict(r=.345, w=.038, wb=1.14, bb=(.475, .300), S=(.300, .800), T=(.905, .885), L=(.955, .740), arm=.165, sd=(.265, .945), st=(.880, 1.010), cat="CatHitam"),
    jengki=dict(r=.320, w=.038, wb=1.08, bb=(.455, .285), S=(.300, .690), T=(.835, .840), L=(.890, .690), arm=.160, sd=(.265, .870), st=(.805, .985), cat="CatMerahS"),
    lipat=dict(r=.250, w=.042, wb=1.00, bb=(.420, .290), S=(.335, .530), T=(.840, .640), L=(.870, .520), arm=.165, sd=(.215, .890), st=(.760, 1.020), cat="CatPerakS"),
    gunung=dict(r=.345, w=.056, wb=1.12, bb=(.425, .320), S=(.280, .720), T=(.800, .830), L=(.840, .735), arm=.172, sd=(.235, .900), st=(.815, .920), cat="CatAbuS"),
    bmx=dict(r=.255, w=.052, wb=.95, bb=(.370, .285), S=(.265, .500), T=(.715, .600), L=(.745, .490), arm=.172, sd=(.235, .585), st=(.735, .640), cat="CatPerakS"),
    balap=dict(r=.340, w=.025, wb=.99, bb=(.415, .275), S=(.265, .760), T=(.780, .800), L=(.822, .690), arm=.170, sd=(.215, .930), st=(.790, .845), cat="CatPutihS"))
J["angkut"] = {**J["onthel"], "cat": "CatHitam"}


@part
def kayuh(H, j="onthel", cat=None, gerak=False, jari=32, s=1., roda="Black", pijak=1):
    """One bicycle, the middle between its wheels at the origin; gerak: every turning part on a node of its own."""
    H.quiet += [m for m in LOOK if m.startswith("Cat") and m not in H.quiet]; J_ = J[j]; cat = cat or J_["cat"]; r, w, wb = J_["r"], J_["w"], J_["wb"]; X = lambda q, z=0.: np.array([q[0] - wb / 2, q[1], z]); ax, fx = X((0, r)), X((wb, r)); bb, S, T_, L_, sd, st = (X(J_[k]) for k in ("bb", "S", "T", "L", "sd", "st")); arm = J_["arm"]
    old = j in ("onthel", "angkut", "jengki"); knob = 2 if j == "gunung" else 1 if j == "bmx" else False; disc = j == "gunung"; tua = "Chrome" if old else "BajaGelap"; gl = dict(jari=jari, r=r, w=w, knob=knob if gerak else False, cakram=disc, hub=.07); zc = -.045        # the chain runs on the far side of z: a rider's right
    zc = .045; du = unit((T_ - L_)[None])[0]; tilt = -np.arctan2(L_[0] - T_[0], T_[1] - L_[1])
    P_ = lambda a, b, r0, r1=None: H.rod(cat, a, b, r0, 12) if r1 is None else tabung_(H, cat, np.linspace(a, b, 6), np.linspace(r0, r1, 6), 14)
    with bagian(H, "WheelRear", ax, on=gerak):
        H.roda_sepeda(x=ax[0], y=r, rim="Roda" if old or j == "bmx" else "BajaGelap" if j != "lipat" else "Roda", **gl); n = 1 if j in ("onthel", "angkut", "jengki", "bmx", "lipat") else 5
        [gear(H, ax, .026 + .006 * i, zc - .001 - .004 * i, 14 + 3 * i, "Steel", .0022, 0) for i in range(n)]
    # frame
    k = .0145 if old else .016; H.turned(cat, bb - [0, 0, .036], F, [(0, .0), (0, .021), (.072, .021), (.072, 0)], 18); H.rod(cat, L_ - du * .012, T_ + du * .012, .019, 16); [H.turned("Chrome", p, du, [(-.006, .021), (.006, .021), (.007, .015)], 18) for p in (L_ - du * .012, T_ + du * .012)]
    if j == "jengki":
        for dy in (0, .085):
            a, b = L_ + du * (.02 + dy * .9), bb + (S - bb) * (.10 + dy * 2.6); m = (a + b) / 2 + [.055, -.075, 0]; q = np.linspace(0, 1, 14)[:, None]; H.bent(cat, (1 - q) ** 2 * a + 2 * q * (1 - q) * m + q * q * b, .0145, 12, step=.03)
        P_(bb, S, k)
    elif j == "lipat":
        a, b = L_ + du * .055, bb + [-.02, .075, 0]; H.bent(cat, [a + [.005, 0, 0], a * .55 + b * .45 + [0, .012, 0], b], .027, 16, step=.05); m = a * .5 + b * .5 + [0, .010, 0]; d = unit((a - b)[None])[0]; [H.turned("BajaGelap", m + d * e, d, [(-.010, .0), (-.010, .034), (.010, .034), (.010, 0)], 20) for e in (-.012, .012)]; H.beam("Chrome", m + d * -.02 + [0, .02, -.036], m + d * .055 + [0, -.01, -.040], .014, .006, F); P_(bb, S, .019); P_(bb + [-.0, .010, 0], a * .4 + b * .6, .012)
    else:
        P_(S - (S - bb) * .045, T_ - du * .030, k if old else .015, k if old else .018); P_(bb, L_ + du * .030, k if old else .019, k if old else .021); P_(bb, S, k)
    H.turned("Chrome", S, unit((S - bb)[None])[0], [(-.018, .0175 if j != "lipat" else .023), (.008, .0175 if j != "lipat" else .023), (.009, .010)], 16); hz = .060 if not disc else .066
    for z in (-1, 1):
        a = ax + [0, 0, z * hz]; q = bb + [-.030, .004, z * .026]; H.bent(cat, [a, a * .45 + q * .55 + [0, -.004, z * .006], q], .0088, 9, step=.04); c = S - (S - bb) * (.05 if old or j == "balap" else .16) + [-.006, 0, z * .013]; H.bent(cat, [a, c * .75 + a * .25 + [0, 0, z * .008], c], .0072, 8, step=.05); H.solid(cat, Polygon([(-.020, -.016), (.030, -.012), (.030, .012), (.004, .030), (-.020, .012)]), (*a[:2], a[2] - .003), R, UP, .006, back=True); H.turned("Chrome", a, F * z if False else (0, 0, z), [(0, .012), (.008, .012), (.009, .006), (.018, .005), (.018, 0)], 10)
    H.rod(cat, ax * .55 + bb * .45 + [0, 0, -.045], ax * .55 + bb * .45 + [0, 0, .045], .006, 8)
    # saddle
    up = unit((S - bb)[None])[0]; top = sd + [0, -.045 if not old else -.080, 0]; H.rod("Chrome" if j != "gunung" else "BajaGelap", S, np.array([top[0], top[1], 0]), .0125 if j != "lipat" else .016, 14); H.soft("Steel" if not old else "Chrome", top + [0, .004, 0], (.040, .024, .046), .006)
    sadel(H, sd, *dict(onthel=(.27, .20, .060), angkut=(.27, .20, .060), jengki=(.26, .19, .070), lipat=(.26, .15, .055), gunung=(.27, .145, .050), bmx=(.24, .13, .045), balap=(.275, .135, .038))[j], "KulitCokelat" if j in ("onthel", "jengki") else "Black", old, j in ("balap", "gunung"))
    if j == "lipat":
        H.soft("BajaGelap", S + [0, .010, 0], (.050, .024, .048), .006); H.beam("Chrome", S + [.02, .010, -.028], S + [-.045, .004, -.032], .012, .005, F)
    # crank
    rb = dict(onthel=.090, angkut=.090, jengki=.082, lipat=.095, gunung=.072, bmx=.062, balap=.098)[j]; zz = zc + .001
    q0 = np.arctan2(-.86, .52)                                     # where the left pedal is at rest
    with bagian(H, "Crank", bb, on=gerak):
        gear(H, bb, rb, zz, max(18, int(rb * 440)), "Chrome" if old or j == "bmx" else "BajaGelap", .003, 5 if j != "bmx" else 4)
        if j in ("gunung", "balap"):
            gear(H, bb, rb * .76, zz - .007, int(rb * 340), "Steel", .003, 5)
        H.rod("Chrome", bb - [0, 0, .062], bb + [0, 0, .062], .009, 12); kaki = []
        for z, q in ((-1, q0), (1, q0 + np.pi)):
            v = np.array([np.cos(q), np.sin(q), 0]); a, b = bb + [0, 0, z * .060], bb + v * arm + [0, 0, z * .070]; H.beam(tua, a, b, .020, .011, (0, 0, 1)); [H.turned(tua, p - [0, 0, .0065], F, [(0, 0), (0, .0135), (.013, .0135), (.013, 0)], 14) for p in (a, b)]; kaki.append(b)
    for n, z, b in (("PedalL", -1, kaki[0]), ("PedalR", 1, kaki[1])):
        with bagian(H, n, b, "Crank", on=gerak):
            H.rod("Chrome", b, b + [0, 0, z * .105], .005, 8); m = b + [0, 0, z * .060]
            if j == "balap":
                H.soft("BajaGelap", m, (.070, .018, .060), .006)
            else:
                [H.soft("Black" if old or j == "bmx" else "BajaGelap", m + [x, 0, 0], (.020, .020, .088), .004) for x in (-.034, .034)]; [H.box("Steel", m[0] - .044, m[0] + .044, m[1] - .008, m[1] + .008, m[2] + o - .0015, m[2] + o + .0015) for o in (-.043, .043)]; [H.box("Orange2", m[0] + x - .001, m[0] + x + .001, m[1] - .006, m[1] + .006, m[2] - .02, m[2] + .02) for x in (-.0445, .0445)]
    if old:                                                       # the chain has a case round it
        d = unit((bb - ax)[None])[0]; case = unary_union([Point(*bb[:2]).buffer(rb + .022, 24), Point(*ax[:2]).buffer(.052, 16), Polygon([bb[:2] + d[:2][::-1] * [-1, 1] * (rb + .022), ax[:2] + d[:2][::-1] * [-1, 1] * .052, ax[:2] - d[:2][::-1] * [-1, 1] * .052, bb[:2] - d[:2][::-1] * [-1, 1] * (rb + .022)])]); mat = cat
        full = j != "jengki"; hole = Point(*bb[:2]).buffer(rb * .52 if full else rb * .7); H.solid(mat, case.difference(hole).buffer(-.003).buffer(.003), (0, 0, zz - .010), R, UP, .020, back=True); H.solid("Emas4" if full else "KremS", case.buffer(-.012).difference(case.buffer(-.0145)).difference(hole.buffer(.004)), (0, 0, zz + .0102), R, UP, .0004)
    else:
        rantai_(H, bb, rb - .003, ax, .040 if n != 1 and j in ("gunung", "balap") else .028, zz + .0015, .135 if j in ("gunung", "balap") else 0)
    # what stands in the head and turns with the bar
    with bagian(H, "Steering", L_, None, tilt, gerak):
        pass
    with bagian(H, "Steer", L_, "Steering", tilt, gerak):
        c = L_ - du * .030; zf = .052 if not disc else .062; hub = [fx + [0, 0, z * zf] for z in (-1, 1)]; H.rod(cat if not disc else "BajaGelap", L_ - du * .035, T_ + du * .02, .013, 12)
        if disc:                                                  # a sprung fork
            H.soft("BajaGelap", c, (.050, .045, .165), .010); q = fx - c; q = q - du * (q @ du); q = unit((fx - c)[None])[0]
            for z, h in zip((-1, 1), hub):
                a = c + [0, .012, z * zf]; H.rod("Chrome", a, a * .5 + h * .5, .0155, 14); H.rod("BajaGelap", a * .56 + h * .44, h + [0, -.012, 0], .0215, 16); H.turned("Black", a * .56 + h * .44, q, [(-.010, .017), (-.004, .023), (.006, .023)], 16)
            H.bent("BajaGelap", [a * .5 + h * .5 + [.03, .02, 0 if z < 0 else -zf * 0] if False else (hub[i] * .52 + (c + [0, .012, (-1, 1)[i] * zf]) * .48) + [.030 * (1 - 0), .020, 0] for i in (0, 1)], .010, 8)
        else:
            H.soft(cat, c, (.040, .034, 2 * zf * .92 + .02), .008); [H.bent(cat, [c + [0, 0, z * zf * .80], c * .45 + h * .55 - [.012, 0, 0], h], .0105 if old else .012, 10, step=.04, flat=.75, up=F) for z, h in zip((-1, 1), hub)]
        for z, h in zip((-1, 1), hub):
            H.turned("Chrome", h, (0, 0, z), [(-.008, .013), (.007, .013), (.008, .006), (.016, .005), (.016, 0)], 10)
        # stem and bar
        if j == "lipat":
            a, b = T_ + du * .035, st - [0, .02, 0]; H.rod("BajaGelap", a, b, .0185, 16); H.rod("Chrome", b, st, .014, 14); H.soft("BajaGelap", a + du * .012, (.055, .040, .052), .008); H.beam("Chrome", a + [-.02, .03, -.034], a + [-.02, .10, -.034], .014, .005, F)
        else:
            a = T_ + du * (.045 if old else .028); H.rod("Chrome" if old or j == "bmx" else "BajaGelap", T_, a, .0135, 14); H.bent("Chrome" if old or j == "bmx" else "BajaGelap", [a - du * .010, a + (st - a) * [.3, .8, 1] if old else (a + st) / 2, st], .0125 if old else .016, 12, step=.03)
        H.soft("Chrome" if old or j == "bmx" else "BajaGelap", st, (.036, .036, .050), .008); bar = "Chrome" if old or j in ("bmx", "lipat") else "BajaGelap"
        if old:
            wd = .275; half = lambda z: [st, st + [.035, .010, z * .06], st + [.040, .050, z * .15], st + [-.010, .070, z * wd * .86], st + [-.095, .052, z * wd], st + [-.185, .030, z * (wd - .006)]]; g = [half(z)[-2:] for z in (-1, 1)]
        elif j == "balap":
            wd = .205; half = lambda z: [st, st + [0, 0, z * .12], st + [.010, 0, z * wd * .95], st + [.070, -.006, z * wd], st + [.095, -.055, z * wd], st + [.065, -.115, z * wd], st + [.0, -.128, z * wd]]; g = [[st + [.045, .010, z * wd], st + [-.015, .006, z * wd]] for z in (-1, 1)]
        elif j == "bmx":
            wd = .345; half = lambda z: [st, st + [0, 0, z * .055], st + [-.010, .10, z * .155], st + [-.022, .205, z * .215], st + [-.060, .215, z * wd]]; g = [half(z)[-2:] for z in (-1, 1)]; H.rod(bar, st + [-.014, .132, -.176], st + [-.014, .132, .176], .009, 10); H.soft("Black", st + [-.014, .132, 0], (.036, .036, .20), .010)
        else:
            wd = .355 if disc else .285; half = lambda z: [st, st + [0, .006, z * .06], st + [-.008, .020 if disc else .004, z * .14], st + [-.035, .024 if disc else .006, z * wd]]; g = [half(z)[-2:] for z in (-1, 1)]
        for z in (-1, 1):
            H.bent(bar, half(z), .0112, 10, step=.02)
            if j == "balap":
                H.bent("Black", [p for p in half(z)[1:]], .0148, 10, step=.02); p = st + [.080, .018, z * wd]; H.soft("Black", p, (.060, .060, .030), .010); H.bent("BajaGelap", [p + [.028, .0, 0], p + [.048, -.045, z * .006], p + [.028, -.115, z * .020]], .006, 8, step=.02, flat=.6)
            else:
                a, b = g[0 if z < 0 else 1]; d = unit((b - a)[None])[0]; l = np.linalg.norm(b - a); p = b - d * min(.125, l * .92); H.rod("KulitCokelat" if j in ("onthel", "angkut") else "Black", p, b + d * .004, .0165, 14); H.turned("KulitCokelat" if j in ("onthel", "angkut") else "Black", b, d, [(0, .019), (.006, .018), (.008, 0)], 14)
                q = p - d * .022 if l > .16 or not old else p - d * .012; H.soft("Chrome" if old else "BajaGelap", q + [.004, -.006, 0], (.028, .026, .024), .006); H.bent("Chrome" if old else "BajaGelap", [q + [.020, -.012, 0], q + d * .05 + [.038, -.022, 0], q + d * .125 + [.030, -.026, 0]], .0045, 7, step=.03)
        H.turned("Chrome", st + [-.004, .022 if j != "balap" else .02, -.075 if j != "balap" else -.05], UP, [(-.010, .006), (0, .006), (.001, .020), (.010, .019), (.018, .011), (.020, 0)], 18) if j != "bmx" else None        # the bell
        # cables
        z0 = .10 if j != "balap" else .05
        for z in (-1, 1) if j != "bmx" else ():
            H.bent("Black", [st + [.02, .0, z * z0 * 1.5], st + [.095, -.055, z * .07], T_ + [.060, -.02, z * .018], L_ + [.018, .0, z * .014], c + [.015, -.02, z * .010]], .0026, 5, step=.03)
        if not disc:                                              # calipers over the wheel
            q = fx + unit((c - fx)[None])[0] * (r + .012); H.soft("Chrome", q + [.018, .012, 0], (.020, .020, .085), .006); [H.soft("Black", fx + unit((c - fx)[None])[0] * (r - .030) + [.022, 0, z * .020], (.030, .012, .012), .003) for z in (-1, 1)]; [H.beam("Chrome", q + [.020, .010, z * .036], fx + unit((c - fx)[None])[0] * (r - .030) + [.024, 0, z * .028], .012, .006, F) for z in (-1, 1)]
        else:
            H.soft("BajaGelap", fx + [-.045, .062, .062], (.040, .055, .032), .008); H.bent("Black", [st + [.04, 0, .05], c + [.05, .02, .07], fx + [-.03, .16, .088], fx + [-.045, .085, .070]], .0028, 5, step=.04)
        if old or j in ("lipat", "gunung"):
            v = {"gunung": (38, 112)}.get(j, (28, 172)); busur(H, cat if old else "Black", fx, r + (.012 if j != "gunung" else .030), *v, w * .62)
            for q in (np.radians(168),) if j != "gunung" else ():
                e = fx + np.array([np.cos(q), np.sin(q), 0]) * (r + .012); [H.rod("Chrome", fx + [0, 0, z * zf], e + [0, 0, z * w * .5], .0025, 5) for z in (-1, 1)]
        if old and j != "jengki":
            p = L_ + [.105, .075, 0]; H.lathe("Chrome", (0, 0, 0), [(0, 0)], 3) if False else None; H.turned("Chrome", p - [.055, 0, 0], R, [(0, 0), (.004, .012), (.022, .034), (.055, .043), (.060, .044), (.062, .041)], 24); H.turned("Lamp", p, R, [(0, .041), (.008, .038), (.014, .022), (.016, 0)], 24); H.bent("Chrome", [L_ + [.018, .06, 0], p + [-.045, -.045, 0], p + [-.040, -.012, 0]], .006, 8)
        elif j != "bmx":
            p = st + [.050, -.012 if j != "jengki" else -.03, .045]; H.turned("Black", p - [.040, 0, 0], R, [(0, 0), (0, .012), (.034, .015), (.040, .017), (.041, .015)], 16); H.turned("Lamp", p + [.0008, 0, 0], R, [(0, .015), (.003, .010), (.004, 0)], 16)
        if j in ("jengki", "angkut"):
            w_, d_, h_ = (.36, .27, .25) if j == "jengki" else (.40, .32, .24)
            with H.at(st[0] + .055 + d_ / 2, st[1] - .265 + .02, 0, 90, solid=False):
                H.keranjang_sepeda(w_, d_, h_, anyam=True)
            y = st[1] - .250; [H.rod("Chrome", hub[i], (fx[0] + .02 + .05, y, z * .10), .005, 7) for i, z in ((0, -1), (1, 1))]; [H.rod("Chrome", (st[0] + .06, y, z), (st[0] + .05 + d_, y, z), .005, 6) for z in (-.10, .10)]; H.rod("Chrome", (fx[0] + .07, y, -.10), (fx[0] + .07, y, .10), .005, 6)
        with bagian(H, "WheelFront", fx, "Steer", tilt, gerak):
            H.roda_sepeda(x=fx[0], y=r, rim="Roda" if old or j in ("bmx", "lipat") else "BajaGelap", **gl)
    # behind
    if old or j in ("lipat", "gunung"):
        busur(H, cat if old else "Black", ax, r + (.012 if j != "gunung" else .030), *((10, 168) if j != "gunung" else (62, 150)), w * .62)
        for q in np.radians([165, 128] if j != "gunung" else [128]):
            e = ax + np.array([np.cos(q), np.sin(q), 0]) * (r + (.012 if j != "gunung" else .030)); [H.rod("Chrome" if old else "Black", ax + [0, .01, z * hz], e + [0, 0, z * w * .5], .0025 if old else .004, 5) for z in (-1, 1)]
    if old or j == "lipat":
        y = 2 * r + .045; l, m = (.40, .15) if j != "angkut" else (.46, .20); x = ax[0] - .045
        with H.at(x, y, 0, solid=False):
            H.boncengan(l, m, "Chrome" if j != "angkut" else "CatHitam")
        [H.rod("Chrome" if j != "angkut" else "CatHitam", ax + [0, .012, z * hz], (x - .08, y, z * m / 2), .005, 7) for z in (-1, 1)]; [H.rod("Chrome", (x + l / 2, y, z * .05), S * .94 + bb * .06 + [0, -.02, z * .012], .004, 6) for z in (-1, 1)]
        H.soft("Black", (x - l / 2 - .004, y - .035, 0), (.022, .040, .075), .006); H.soft("KacaMerah" if "KacaMerah" in LOOK else "MerahAlat", (x - l / 2 - .016, y - .035, 0), (.010, .030, .062), .004)
        if j == "jengki":
            H.soft("Dark", (x - .02, y + .030, 0), (.30, .048, .17), .018)
        if j == "angkut":
            H.solid("Panel", rect(-.21, -.17, .21, .17), (x - .02, y + .008, 0), R, B, .014); y_ = y + .022                                       # a crate on the carrier and one at each side
            with H.at(x - .02, y_, 0, solid=False):
                peti(H, .40, .32, .23, 3)
            for z in (-1, 1):
                with H.at(x - .04, y - .29, z * .20, solid=False):
                    peti(H, .34, .15, .27, 3, "KayuTua" if "KayuTua" in LOOK else "Wood")
            H.beam("CatHitam", (x - .02, y - .012, -.30), (x - .02, y - .012, .30), .03, .012, UP)
    else:
        H.turned("MerahAlat", S + up * .06 - [.010, 0, 0], L, [(0, .0), (.012, .008), (.014, .016), (.026, .016), (.027, 0)], 14) if j != "bmx" else None
    if j == "gunung":
        m = bb * .5 + L_ * .5 + [-.030, .060, 0]; d = unit((L_ - bb)[None])[0]; H.turned("Black", m - d * .07, d, [(0, 0), (0, .034), (.075, .034), (.080, .036), (.125, .036), (.135, .018), (.155, .018), (.156, 0)], 18)
        H.soft("BajaGelap", ax + [.045, .062, .062 * -1 + .124], (.045, .050, .032), .008)
    if j == "balap":
        d = unit((L_ - bb)[None])[0]; m = bb + d * .20 + np.array([-d[1], d[0], 0]) * .062; H.turned("CatMerahS", m - d * .02, d, [(0, 0), (0, .035), (.13, .035), (.145, .022), (.150, .022)], 18); H.turned("Black", m + d * .130, d, [(0, .024), (.022, .022), (.030, .012), (.038, .012), (.038, 0)], 16); [H.bent("BajaGelap", [m - d * .024 + [0, 0, z * .02], m + d * .02 + [0, 0, z * .037], m + d * .09 + [0, 0, z * .037]], .003, 6) for z in (-1, 1)]
    if j == "bmx":
        [H.turned("Chrome", p + [0, 0, z * .075], (0, 0, z), [(0, 0), (0, .019), (.095, .019), (.095, 0)], 16) for p in (ax,) for z in (-1, 1)]; H.soft("Black", S * .5 + T_ * .5 + [0, .0, 0], (.17, .045, .045), .016)
    # the stand it leans on, folded back until it is needed
    if pijak and j not in ("balap", "bmx"):
        a = bb + [-.060, -.012, -.045]; l = a[1] / .955 - .0
        with bagian(H, "Stand", a, on=gerak):
            if gerak:
                b = a + np.array([-l * .965, .02, -.075]); H.bent("Steel", [a, a * .5 + b * .5 + [0, 0, .004], b], .0065, 8); H.soft("Black", b, (.030, .014, .020), .004)
            else:
                b = np.array([a[0] - .08, .008, a[2] - .10]); H.rod("Steel", a, b, .0065, 8); H.soft("Black", b, (.030, .014, .020), .004)
    H.block(ax[0] - r, fx[0] + r, -.12, .12, 1.0)
    return dict(ax=ax, fx=fx, r=r, sd=sd, pedal=arm, grips=[p0 * .45 + p1 * .55 for p0, p1 in g], feet=[b + [0, 0, z * .06] for z, b in ((-1, kaki[0]), (1, kaki[1]))], stand=None)


def peti(H, w, d, h, n=3, mat="Panel"):
    """A slatted crate."""
    X, Z = w / 2, d / 2; g = h / n
    for x in (-1, 1):
        for z in (-1, 1):
            H.box(mat, x * X - .012 * (x > 0) * 2, x * X + .012 * (x < 0) * 2, 0, h, z * Z - .024 * (z > 0), z * Z + .024 * (z < 0))
    for i in range(n):
        a, b = i * g + g * .10, i * g + g * .86; [H.box(mat, -X, X, a, b, *((z * Z, z * Z + .010) if z > 0 else (z * Z - .010, z * Z))) for z in (-1, 1)]; [H.box(mat, *((x * X, x * X + .010) if x > 0 else (x * X - .010, x * X)), a, b, -Z, Z) for x in (-1, 1)]
    m = max(3, round(w / .09)); [H.box(mat, -X + i * w / m + .006, -X + (i + 1) * w / m - .006, .0, .010, -Z, Z) for i in range(m)]


@part
def lipat_terlipat(H, cat="CatPerakS"):
    """The folding bicycle packed away: both wheels side by side, bar and saddle down."""
    r, w = .250, .042; ax, fx = np.array([-.03, r, -.07]), np.array([.06, r, .09]); bb = np.array([.38, .27, -.07]); S = np.array([.27, .50, -.07]); K = np.array([.62, .46, .01])
    for c in (ax, fx):
        H.roda_sepeda(r=r, w=w, jari=28, mat="Black", rim="Roda", hub=.07, x=c[0], y=r, z=c[2]); busur(H, "Black", c, r + .012, 10 if c is ax else 30, 168, .026)
        [H.rod("Chrome", c + [0, 0, z * .055], c + [(r + .012) * np.cos(2.6), (r + .012) * np.sin(2.6), z * .02], .0025, 5) for z in (-1, 1)]
    H.bent(cat, [bb + [-.02, .06, 0], K * .6 + bb * .4 + [0, .06, -.03], K + [0, 0, -.035]], .027, 16, step=.04); hd = np.array([.30, .56, .09]); H.bent(cat, [K + [0, 0, .045], (K + hd) / 2 + [0, .02, .06], hd], .027, 16, step=.04); [H.turned("BajaGelap", K + [0, 0, z], F, [(-.010, 0), (-.010, .036), (.010, .036), (.010, 0)], 20) for z in (-.018, .022)]; H.beam("Chrome", K + [.035, .03, 0], K + [.035, -.05, 0], .014, .008, F)
    H.turned(cat, bb - [0, 0, .036], F, [(0, 0), (0, .021), (.072, .021), (.072, 0)], 18); H.rod(cat, bb, S, .019, 14); H.turned("BajaGelap", S, unit((S - bb)[None])[0], [(-.02, .023), (.01, .023), (.011, .01)], 16); sd = S + [-.05, .115, 0]; H.rod("Chrome", S, sd - [0, .04, 0], .016, 14); sadel(H, sd, .26, .15, .055, "Black")
    for z in (-1, 1):
        a = ax + [0, 0, z * .055]; [H.bent(cat, [a, a * .4 + q * .6 + [0, 0, z * .006], q], .0080, 9, step=.04) for q in (bb + [-.03, 0, z * .024], S * .85 + bb * .15 + [0, 0, z * .014])]; H.turned("Chrome", a, (0, 0, z), [(0, .012), (.008, .012), (.016, .005), (.016, 0)], 10)
        b = fx + [0, 0, z * .052]; H.bent(cat, [hd + [-.07, -.10, z * .030], (hd + b) / 2 + [0, 0, z * .030], b], .011, 9, step=.04); H.turned("Chrome", b, (0, 0, z), [(0, .012), (.008, .012), (.016, .005), (.016, 0)], 10)
    H.rod(cat, hd + [.02, .035, 0], hd + [-.075, -.115, 0], .019, 14); a = hd + [.02, .045, 0]; p = np.array([.40, .12, .20]); H.soft("BajaGelap", a, (.055, .045, .055), .008); H.bent("BajaGelap", [a, a + [.03, .02, .07], a * .8 + p * .2 + [.02, 0, .06], p], .0175, 14, step=.03); H.rod("Chrome", p * .75 + a * .25 + [.005, 0, .02], p, .014, 12)
    q = p + [0, -.0, 0]; H.rod("Chrome", q + [-.27, .03, .01], q + [.27, -.02, .01], .0112, 10); [H.rod("Black", q + [z * .27, -z * .025 + .005, .01], q + [z * .145, -z * .0125 + .004, .01], .0165, 14) for z in (-1, 1)]
    gear(H, bb, .095, -.025, 42, "BajaGelap"); rantai_(H, bb, .092, ax, .028, -.0235); e = [(bb + [.09, .14, .062], 1), (bb + [-.09, -.14, -.062], -1)]
    for v, z in e:
        H.beam("BajaGelap", bb + [0, 0, z * .055], v, .020, .011, (0, 0, 1)); H.soft("Black", v + [0, 0, z * .025], (.088, .020, .030), .005)
    with H.at(-.16, 2 * r + .045, -.07, solid=False):
        H.boncengan(.30, .14, "Chrome")
    [H.rod("Chrome", ax + [0, .012, z * .055], (-.18, 2 * r + .045, -.07 + z * .07), .005, 7) for z in (-1, 1)]; H.soft("MerahAlat", (-.32, 2 * r + .01, -.07), (.012, .030, .062), .004); H.block(-.32, .66, -.16, .24, .65)


ALL = {}


def buat(name, j, sandar=0., **k):
    def f(out, n):
        H = Lapak()
        with H.at(0, 0, 0, -90):
            i = H.kayuh(j, gerak=True, **k)
        V = lambda p: [round(float(-p[2]), 4), round(float(p[1]), 4), round(float(p[0]), 4)]
        H.done(out, n, (0, 0, 1.6), "bicycle", reach=.25, wheelRadius=[i["r"]] * 2, wheelbase=J[j]["wb"], seat=V(i["sd"] + [-.04, .02, 0]), grips=[V(p) for p in i["grips"]], feet=[V(p) for p in i["feet"]], pedal=i["pedal"], lean=sandar, standAngle=-1.30)
    ALL[name] = f


for _n, _j, _s in (("sepeda-onthel", "onthel", 0), ("sepeda-jengki", "jengki", 0), ("sepeda-angkut", "angkut", 0), ("sepeda-lipat", "lipat", .10), ("sepeda-gunung", "gunung", .40), ("sepeda-bmx", "bmx", .20), ("sepeda-balap", "balap", .95)):
    buat(_n, _j, _s)

def _(out, n):
    H = Lapak()
    H.lipat_terlipat(); H.done(out, n)


ALL["sepeda-lipat-terlipat"] = _

if __name__ == "__main__":
    for n in sys.argv[2:] or ALL:
        ALL[n](sys.argv[1], n); print(n)
