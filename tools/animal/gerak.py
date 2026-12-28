"""Movements of the cat, and with other settings of dogs, cattle and goats. Paws are put where they should be and the legs bend to reach them.
Lengths are those of a cat; `size` is how much larger the animal is."""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial.transform import Rotation as Rot
from tailor import ease

FPS = 30
X = lambda a: Rot.from_euler("x", a, degrees=True)
ang = lambda v: np.arctan2(v[2], v[1])                                  # a turn about x adds to this


class Rig:
    def __init__(self, names, parent, heads, paws, size=1, leg=1.72, knees=False, swish=1):
        """leg: from the hip to the ankle, standing. knees: the front leg bends at a knee that points forward, as with hoofed animals."""
        self.size, self.leg, self.knees, self.swish = size, leg, knees, swish; self.names, self.parent, self.heads = names, parent, heads
        self.J = {n: i for i, n in enumerate(names)}
        self.paws = {n: np.array(p) for n, p in paws.items()}

    def pose(self, at=(0, 0, 0), bend=None, turn=None, lean=None, tail=(0, 0), feet=None, wag=0.0, tip=(0, 0, 0), after=None, slack=None):
        """at: the hips' offset. bend, turn, lean: degrees per bone (nose down, to its left, over to its left).
        feet: {paw bone: (dx, dy, dz, pitch)} from where it stands. tip = (degrees, height, sideways): rolled over, legs and all."""
        J, H = self.J, self.heads; k = self.size; at = tuple(v * k for v in at); feet = {n: (*(v * k for v in f[:3]), *f[3:]) for n, f in (feet or {}).items()}; tip = (tip[0], tip[1] * k, tip[2] * k)
        local = [Rot.identity()] * len(self.names)
        e = {n: [0.0, 0.0, 0.0] for n in self.names}
        for k, d in enumerate((bend, turn, lean)):
            for n, a in (d or {}).items(): e[n][k] = a
        for i in range(6):
            up, side = tail; up = up * self.swish
            e[f"Tail{i}"][0] -= up; e[f"Tail{i}"][1] += side * (.5 + .25 * i) + wag * np.sin(i * .9)
        for n in self.names:
            b, t, l = e[n]
            local[J[n]] = Rot.from_euler("yxz", [t, b, -l], degrees=True)
        W, P = [None] * len(H), np.zeros((len(H), 3))

        def place(i):
            p = self.parent[i]
            if p < 0: W[i], P[i] = local[i], H[0] + np.array(at, float)
            else: W[i], P[i] = W[p] * local[i], P[p] + W[p].apply(H[i] - H[p])
        for i in range(len(H)): place(i)
        for paw, (up, low, last) in {"HandL": ("ArmL", "ForeL", None), "HandR": ("ArmR", "ForeR", None), "ToeL": ("ThighL", "ShinL", "HockL"), "ToeR": ("ThighR", "ShinR", "HockR")}.items():
            dx, dy, dz, pitch = (*((feet or {}).get(paw, (0, 0, 0, 0))), 0)[:4]
            foot = X(pitch); ankle = H[J[paw]] + [dx, dy, dz]            # the joint above the paw; pitch turns the toes down round it
            if last:                                                    # the long hind foot: standing it is steep, crouched it lies down
                hip = P[J[up]]; reach = np.clip((hip[1] - ankle[1]) / self.leg, .2, 1.15)
                rest = H[J[last]] - H[J[paw]]
                lay = np.interp(reach, [.2, .45, 1.0, 1.15], [-66, -48, 0, 10]) + (slack or {}).get(paw, 0) + .45 * pitch
                goal = ankle + X(lay).apply(rest); hock = X(lay)
            else:
                goal = ankle
            s, a, b = P[J[up]], H[J[low]] - H[J[up]], H[J[last or paw]] - H[J[low]]
            d = goal - s; d0 = a + b
            side = np.arctan2(d[0], -d[1]) - np.arctan2(d0[0], -d0[1]); roll = Rot.from_euler("z", side)
            d = roll.inv().apply(d)
            la, lb, ld = np.hypot(a[1], a[2]), np.hypot(b[1], b[2]), np.hypot(d[1], d[2])
            ld = np.clip(ld, abs(la - lb) + .02, (la + lb) * .998)
            c = np.arccos(np.clip((la * la + ld * ld - lb * lb) / (2 * la * ld), -1, 1)) * (1 if last or self.knees else -1)
            t1 = ang(d) - c                                              # elbows point back, knees forward
            knee = la * np.array([0, np.cos(t1), np.sin(t1)]); t2 = ang(d / np.hypot(d[1], d[2]) * ld - knee)
            U, L = roll * Rot.from_euler("x", t1 - ang(a)), roll * Rot.from_euler("x", t2 - ang(b))
            chain = [(up, U), (low, L)] + ([(last, hock)] if last else []) + [(paw, foot)]
            for n, R in chain:
                local[J[n]] = W[self.parent[J[n]]].inv() * R; W[J[n]] = R
        root = H[0] + np.array(at, float)
        if tip[0]:
            T = Rot.from_euler("z", tip[0], degrees=True); local[0] = T * local[0]; root = T.apply(root) + [tip[2], tip[1], 0]
        return np.array([r.as_quat() for r in local]), root


def clips(g, names, parent, heads, paws, kind="cat", size=1, scale=1, walk=None, run=None, graze=None, tail=None, **rigged):
    """kind: cat, dog or hoof. scale: of the finished model against its drawing. walk, run: (speed, seconds). graze: degrees for chest, neck and head to reach the ground.
    tail: degrees added to the tail's bones when sitting."""
    rig = Rig(names, parent, heads, paws, size, **rigged); hoof = kind == "hoof"

    def emit(name, frames, **extra):
        q = np.array([f[0] for f in frames]); r = np.array([f[1] for f in frames])
        for i in range(1, len(q)):
            q[i] *= np.where((q[i] * q[i - 1]).sum(1, keepdims=True) < 0, -1, 1)
        g.animation(name, np.arange(len(q)) / FPS, q, r * .1 * scale, dict(duration=round((len(q) - 1) / FPS, 3), **extra))
        print(f"  {name:9s} {(len(q) - 1) / FPS:.2f}s", extra)

    def loop(name, seconds, f, **extra):
        n = round(seconds * FPS); emit(name, [f(i / n % 1) for i in range(n + 1)], loop=True, **extra)

    def once(name, seconds, f, **extra):
        n = round(seconds * FPS); emit(name, [f(i / FPS) for i in range(n + 1)], **extra)

    tau = 2 * np.pi; bump = lambda x, c, w: np.exp(-((x - c) / w) ** 2)

    def mix(a, b, k):
        """Between two sets of settings for `pose`."""
        if isinstance(a, dict) or isinstance(b, dict):
            a, b = a or {}, b or {}; return {n: mix(a.get(n, 0 if not isinstance(b.get(n), (tuple, list)) else (0,) * len(b[n])), b.get(n, 0 if not isinstance(a.get(n), (tuple, list)) else (0,) * len(a[n])), k) for n in {**a, **b}}
        if isinstance(a, (tuple, list)): return tuple(mix(x, y, k) for x, y in zip(a, b))
        return a + (b - a) * k

    # --- standing and sitting
    def idle(t):
        a = t * tau; look = 16 * (ease(t, .15, .22) - ease(t, .42, .50)) - 12 * (ease(t, .60, .66) - ease(t, .82, .90)); br = np.sin(3 * a)
        return dict(at=(.02 * np.sin(a), .012 * br, 0), bend=dict(Chest=.5 * br, Neck=-.6 * br - .1 * abs(look), Head=2, EarL=0), turn=dict(Neck=look * .5, Head=look * .6, EarL=22 * bump(t, .3, .012), EarR=-22 * bump(t, .72, .012)),
                    lean=dict(Head=.35 * look), tail=(-6 + 3 * np.sin(a), 6 * np.sin(2 * a)), wag=6 * np.sin(2 * a + 1))
    loop("Idle", 7, lambda t: rig.pose(**idle(t)))

    def sit(t):
        a = t * tau; look = 18 * (ease(t, .30, .37) - ease(t, .60, .68)); br = np.sin(3 * a)
        return dict(at=(0, -1.36 + .008 * br, .62), bend=dict(Hips=-42, Spine=-6, Chest=4 + .6 * br, Neck=20 - .6 * br, Head=26), turn=dict(Neck=.5 * look, Head=.6 * look, EarL=22 * bump(t, .2, .012)), lean=dict(Head=7 * np.sin(a) + .4 * look),
                    tail=(0, 13 + 5 * np.sin(2 * a)), wag=3 * np.sin(2 * a),
                    feet=dict(HandL=(-.05, 0, .06, 0), HandR=(.05, 0, .06, 0), ToeL=(.17, -.06, 1.42, 0), ToeR=(-.17, -.06, 1.42, 0)), slack=dict(ToeL=-14, ToeR=-14))

    def lie(t):
        """Down on the belly, legs folded under it, as cattle and goats rest."""
        a = t * tau; look = 14 * (ease(t, .30, .40) - ease(t, .60, .72)); br = np.sin(3 * a); drop, fz, by, bz = rested
        return dict(at=(0, -drop + .006 * br, 0), bend=dict(Chest=.4 * br, Neck=-3 - .5 * br, Head=4), turn=dict(Neck=.6 * look, Head=.5 * look, EarL=20 * bump(t, .2, .012), EarR=-20 * bump(t, .5, .012)) , lean=dict(Head=.3 * look), tail=(0, 4 * np.sin(2 * a)),
                    feet=dict(HandL=(0, by, fz, 100), HandR=(0, by, fz + .12, 100), ToeL=(.10, by, bz, -8), ToeR=(-.10, by, bz, -8)), slack=dict(ToeL=-44, ToeR=-44))
    if hoof:
        rested = tail["rest"]                                       # how far down, and where the fetlocks lie: front (z), both (y), hind (z)

    def tail_down(s):
        """Lay the tail on the floor behind a sitting cat."""
        if kind != "cat":
            s["bend"] = {**s["bend"], **tail["bend"]}; return s
        s["bend"] = {**s["bend"], "Tail0": 78, "Tail1": 13, "Tail2": 8, "Tail3": -5, "Tail4": -22, "Tail5": -30}; return s
    sit_ = lambda t: tail_down(lie(t) if hoof else sit(t))
    loop("SitIdle", 7, lambda t: rig.pose(**sit_(t)), floor=True, back=0, seat=.1)

    def between(t, T, a, b):
        k = float(ease(t, .05, T - .05)); s = mix(a, b, k); steps = np.sin(np.pi * np.clip(t / T, 0, 1))
        f = dict(s["feet"])
        for n, c in (("ToeL", .42), ("ToeR", .62)):                       # the hind feet step in one after the other
            k2 = float(ease(t / T, c - .28, c + .28)); fa, fb = (a.get("feet") or {}).get(n, (0,) * 4), (b.get("feet") or {}).get(n, (0,) * 4)
            f[n] = mix(fa, fb, k2); f[n] = (f[n][0], f[n][1] + .22 * np.sin(np.pi * k2), *f[n][2:])
        s["feet"] = f; return s
    once("SitDown", .9, lambda t: rig.pose(**between(t, .9, idle(0), sit_(0))))
    once("StandUp", .8, lambda t: rig.pose(**between(t, .8, sit_(0), idle(0))))

    # --- getting about
    flex = dict(cat=1, dog=.75, hoof=.40)[kind]
    def gait(name, speed, T, duty, phase, lift, body, curl):
        stride = speed * 10 * T / size / scale; reach = stride * duty

        def f(t):
            feet = {}
            for n, p in phase.items():
                u = (t - p) % 1; front = n.startswith("Hand")
                if u < duty:
                    z = reach * (.5 - u / duty); y = 0; k = np.clip((u / duty - .72) / .28, 0, 1); pitch = 34 * k ** 2; y = (.06 if front else .10) * k ** 2
                else:
                    w = (u - duty) / (1 - duty); z = reach * (-.5 + (w - np.sin(tau * w) / tau * .85)); y = lift * np.sin(np.pi * w ** .85) ** 1.3 + (.08 * (1 - w) ** 4); pitch = curl * np.sin(np.pi * w ** .7) + 34 * (1 - w) ** 6 - 10 * w ** 4 * (1 - w) * 6
                feet[n] = (-.09 * np.sign(rig.paws[n][0]), y, z + (.10 if front else .05), pitch)
            return rig.pose(feet=feet, **body(t))
        loop(name, T, f, speed=speed)
    gait("Walk", *(walk or (.75, .5333)), .62, dict(ToeL=0, HandL=.25, ToeR=.5, HandR=.75), .30,
         lambda t: dict(at=(.035 * np.sin(tau * t), -.10 + .03 * np.sin(2 * tau * t), 0), bend=dict(Chest=1.5 * np.sin(2 * tau * t), Neck=7 + 1.5 * np.sin(2 * tau * t + 1), Head=-5 - 1.5 * np.sin(2 * tau * t + .6)),
                        turn=dict(Hips=4 * np.cos(tau * t), Spine=-4 * np.cos(tau * t), Chest=-4 * np.cos(tau * t), Neck=4 * np.cos(tau * t)), lean=dict(Hips=2.5 * np.sin(tau * t), Chest=-3 * np.sin(tau * t)), tail=(-27, 3 * np.sin(tau * t)), wag=4 * np.sin(tau * t)), 48)

    def bound(t):
        c = np.cos(tau * (t - .14)) * flex; s = np.sin(tau * (t - .14)) * flex  # c = 1: gathered, hind feet under the chest
        return dict(at=(0, -.22 + .20 * np.sin(2 * tau * (t - .12)), .10 * c), bend=dict(Hips=9 * s - 7 * c, Spine=17 * c, Chest=9 * c - 9 * s, Neck=6 - 10 * c, Head=-6 - 8 * c), tail=(-15 + 9 * s, 0), wag=3 * s)
    gait("Run", *(run or (3.2, .3667)), .24 if not hoof else .30, dict(ToeL=.02, ToeR=.09, HandL=.50, HandR=.60), .62, bound, 62)

    # --- one at a time
    def keys(ts, **rows):
        return {n: PchipInterpolator(ts, r) for n, r in rows.items()}
    k = keys((0, .22, .34, .42, .60, .78, .86, .98, 1.25), y=(0, -.62, -.55, .35, 1.0, .35, -.15, -.40, 0), hips=(0, 6, -16, -26, 0, 20, 14, 4, 0), arch=(0, 12, 6, -8, 8, 6, 4, 8, 0), head=(0, -14, 0, 14, -4, -16, -14, -6, 0), tl=(-6, -10, 0, 14, -10, -30, -24, -12, -6),
             hy=(0, 0, 0, 0, 0, 0, 0, 0, 0), fy=(0, 0, .18, .95, 1.55, .35, 0, 0, 0), fz=(0, 0, .25, .62, .55, .42, .10, .05, 0), by=(0, 0, 0, .10, 1.35, .95, .35, 0, 0), bz=(0, 0, 0, -.50, -.35, .70, .30, .05, 0), fp=(0, 0, 30, 40, 55, -12, 0, 0, 0), bp=(0, 0, 14, 62, 70, 20, 0, 0, 0))

    def jump(t):
        v = {n: float(c(t)) for n, c in k.items()}
        if kind != "cat": v.update({n: v[n] * .6 for n in ("y", "hips", "arch", "head", "fy", "by", "fz", "bz")})
        feet = {n: (0, v["fy"], v["fz"], v["fp"]) for n in ("HandL", "HandR")}; feet.update({n: (0, v["by"], v["bz"], v["bp"]) for n in ("ToeL", "ToeR")})
        return rig.pose(at=(0, v["y"], 0), bend=dict(Hips=v["hips"], Spine=v["arch"], Chest=v["arch"] * .5, Neck=v["head"] * .5, Head=v["head"]), tail=(v["tl"], 0), feet=feet)
    once("Jump", 1.25, jump)

    def swipe(t):                                                       # right paw: up beside the head, then down across
        up, hit = ease(t, .05, .24) * (1 - ease(t, .55, .85)), ease(t, .26, .36) * (1 - ease(t, .50, .80))
        return rig.pose(at=(.05 * up, -.10 * up, -.10 * up + .10 * hit), bend=dict(Hips=-7 * up, Chest=3 * up, Neck=8 * up, Head=6 * up), turn=dict(Chest=-10 * up + 18 * hit, Neck=8 * up - 12 * hit, EarL=-35 * up, EarR=35 * up), lean=dict(Chest=6 * up),
                        tail=(-10, 14 * np.sin(t * 9) * up), wag=8 * up, feet=dict(HandR=(.10 * up + .30 * hit, 1.55 * up - .55 * hit, .55 * up + .75 * hit, 70 * up - 105 * hit)))
    def lunge(t):                                                       # dogs snap, cattle and goats butt: back on the haunches, then forward with the head
        back, hit = ease(t, .02, .30) * (1 - ease(t, .30, .44)), ease(t, .30, .44) * (1 - ease(t, .55, .95)); down = 1 if hoof else -.35
        return rig.pose(at=(0, -.10 * back - .06 * hit, -.30 * back + .42 * hit), bend=dict(Hips=-3 * back + 4 * hit, Chest=-4 * back + 6 * hit * down, Neck=(-16 * back + 34 * hit) * (1 if hoof else .5), Head=(20 * back + 26 * hit) * down), tail=(-6, 0), wag=5 * back,
                        feet=dict(HandL=(0, .18 * np.sin(np.pi * hit) * (t < .44), .30 * hit, 0), HandR=(0, 0, .12 * hit, 0)))
    if kind == "cat": once("Punch", .9, swipe, hit=.33, reach=.35)
    else: once("Punch", 1.05, lunge, hit=.42, reach=round(.085 * (max(h[2] for h in heads) + 2.5 * size) * scale, 2), label="Seruduk" if hoof else "Gigit")

    def stretch(t):                                                     # chest to the ground, rump up, as on the sheet
        s = ease(t, .1, .9) * (1 - ease(t, 2.6, 3.3)); w = np.sin(t * 5) * s
        return rig.pose(at=(0, .06 * s, -.18 * s), bend=dict(Hips=37 * s, Spine=6 * s, Chest=-14 * s + .6 * w, Neck=-12 * s, Head=-18 * s), lean=dict(Head=2 * w), tail=(-6 - 32 * s, 0), wag=5 * w,
                        feet=dict(HandL=(.02 * s, 0, 1.05 * ease(t, .1, .55) * (1 - ease(t, 2.7, 3.1)), 0), HandR=(-.02 * s, 0, 1.12 * ease(t, .35, .85) * (1 - ease(t, 2.9, 3.3)), 0)))
    if not hoof: once("Stretch", 3.4, stretch)

    def eat(t):                                                         # nose to the ground, a few bites, a look round while chewing
        s = ease(t, .1, 1.0) * (1 - ease(t, 4.3, 5.2)); bite = np.sin(t * 7.5) * s * ease(t, .9, 1.3) * (1 - ease(t, 4.0, 4.4)); c, n, h = graze
        return rig.pose(at=(0, -.12 * s, .05 * s), bend=dict(Hips=.35 * c * s, Chest=.65 * c * s, Neck=n * s + 1.5 * bite, Head=h * s - 4 * bite), turn=dict(Neck=5 * np.sin(t * 1.3) * s, Head=5 * np.sin(t * 1.3 + .5) * s, EarL=20 * bump(t, 2.2, .1), EarR=-20 * bump(t, 3.1, .1)), tail=(-6, 8 * np.sin(t * 2.4)), wag=5 * np.sin(t * 2.4),
                        feet=dict(HandL=(0, 0, .22 * s, 0), HandR=(0, 0, -.12 * s, 0)))
    if graze: once("Eat", 5.4, eat)

    lying = dict(at=(0, 0, 0), bend=dict(Hips=4, Spine=8, Chest=8, Neck=2, Head=4), turn=dict(), tail=(-9, 0), feet=dict(HandL=(-.05, .30, .75, 20), HandR=(.05, .45, .45, 40), ToeL=(-.05, .20, .55, 30), ToeR=(.05, .35, .25, 40)))

    def flop(k, dip, t=0):
        """k: how far over on its left side."""
        s = mix(dict(at=(0, 0, 0), bend={}, turn={}, tail=(-6, 0), feet={}), lying, k); s["at"] = (0, -dip, 0)
        s["lean"] = dict(Neck=9 * k, Head=14 * k); s["wag"] = 5 * np.sin(t * 2.2) * k
        a = -90 * k; h = 2.1 - dip                                       # the middle of the trunk comes down to its half width
        c = Rot.from_euler("z", a, degrees=True).apply([0, h - .2, 0]); low = np.interp(k, [0, .3, .7, 1], [h - .2, h - .42, .78, .53])
        return rig.pose(tip=(a, low - c[1], -c[0] * .5), **s)
    once("Fall", 1.1, lambda t: flop(float(ease(t, .22, .80)) + .03 * np.sin(np.clip((t - .80) / .25, 0, 1) * np.pi), .55 * float(ease(t, 0, .30)) * (1 - float(ease(t, .4, .9))), t))
    once("GetUp", 1.0, lambda t: flop(1 - float(ease(t, .10, .70)), .55 * float(ease(t, .2, .55)) * (1 - float(ease(t, .65, 1.0))), 1.1 + t))
