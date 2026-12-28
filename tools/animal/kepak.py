"""Movements of birds. Feet are put where they should be and the legs bend to reach them; lengths are in units of the leg."""
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from tailor import ease

FPS = 30; tau = 2 * np.pi
bump = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
E3 = lambda x, y, z: Rot.from_euler("yxz", [y, x, z], degrees=True)
ang = lambda v: np.arctan2(v[2], v[1])


class Rig:
    def __init__(self, bird):
        self.b, self.names, self.parent, self.H, self.J = bird, bird.names, bird.parent, bird.heads, bird.J; self.L = self.H[self.J["ThighL"]][1] - self.H[self.J["ToeL"]][1]; self.nose = np.array(bird.nose, float)

    def pose(self, at=(0, 0, 0), bend=None, turn=None, lean=None, feet=None, open=0., beat=0., tip=(0, 0, 0), sweep=0.):
        """at, feet: in legs. open: 0 folded wings to 1 spread; beat: degrees up. tip: (degrees, height, sideways), rolled over."""
        J, H, L = self.J, self.H, self.L; N = len(H); loc = [Rot.identity()] * N; W, P = [None] * N, np.zeros((N, 3)); g = lambda d, n: (d or {}).get(n, 0)
        for n in self.names: loc[J[n]] = E3(g(bend, n), g(turn, n), -g(lean, n))
        for s, k in (("L", 1), ("R", -1)):
            for i in range(4): fan = (6 + 92 * i / 3) * open - sweep; loc[J[f"W{i}{s}"]] = Rot.from_euler("z", k * beat * min(1, open * 1.5), degrees=True) * Rot.from_euler("y", k * -fan, degrees=True) * Rot.from_euler("z", k * 82 * ease(open, 0, .6), degrees=True)
        for i in range(N):
            p = self.parent[i]
            if p < 0: W[i], P[i] = loc[i], H[0] + np.array(at, float) * L
            else: W[i], P[i] = W[p] * loc[i], P[p] + W[p].apply(H[i] - H[p])
        for s in "LR":
            up, low, toe = J["Thigh" + s], J["Shin" + s], J["Toe" + s]; f = (*g(feet, s), 0, 0, 0, 0)[:4] if g(feet, s) else (0, 0, 0, 0); foot = Rot.from_euler("x", f[3], degrees=True); d = H[toe] + np.array(f[:3]) * L - P[up]; a, b = H[low] - H[up], H[toe] - H[low]; d0 = a + b
            roll = Rot.from_euler("z", np.arctan2(d[0], -d[1]) - np.arctan2(d0[0], -d0[1])); d = roll.inv().apply(d); la, lb = np.hypot(a[1], a[2]), np.hypot(b[1], b[2]); ld0 = np.hypot(d[1], d[2]); ld = np.clip(ld0, abs(la - lb) + .03, (la + lb) * .998)
            t1 = ang(d) - (-1) * np.arccos(np.clip((la * la + ld * ld - lb * lb) / (2 * la * ld), -1, 1)); knee = la * np.array([0, np.cos(t1), np.sin(t1)]); t2 = ang(d / ld0 * ld - knee); U, S = roll * Rot.from_euler("x", t1 - ang(a)), roll * Rot.from_euler("x", t2 - ang(b))
            for i, R in ((up, U), (low, S), (toe, foot)): loc[i] = W[self.parent[i]].inv() * R; W[i] = R
        root = P[0]; self.beak = P[J["Head"]] + W[J["Head"]].apply(self.nose - H[J["Head"]])
        if tip[0]: T = Rot.from_euler("z", tip[0], degrees=True); loc[0] = T * loc[0]; root = T.apply(root) + np.array([tip[2], tip[1], 0]) * L
        return np.array([r.as_quat() for r in loc]), root


def clips(bird):
    g, rig = bird.g, Rig(bird); L, sc = rig.L, bird.scale; b = bird

    def emit(name, fr, **x):
        q = np.array([f[0] for f in fr]); r = np.array([f[1] for f in fr])
        for i in range(1, len(q)): q[i] = np.where((q[i] * q[i - 1]).sum(1)[:, None] < 0, -q[i], q[i])
        g.animation(name, np.arange(len(q)) / FPS, q, r * .1 * sc, dict(duration=round((len(q) - 1) / FPS, 3), **x)); print(f"  {name:8s}{(len(q) - 1) / FPS:.2f}s", x)
    def loop(name, T, f, **x): n = round(T * FPS); emit(name, [f(i / n % 1) for i in range(n + 1)], loop=True, **x)
    def once(name, T, f, **x): n = round(T * FPS); emit(name, [f(min(i / FPS, T)) for i in range(n + 1)], **x)

    # how far must it bow to touch the ground?
    bow = lambda s, y=0: dict(at=(0, y - .10 * s, .05 * s), bend=dict(Hips=b.bow[0] * s, Neck=b.bow[1] * s, Neck2=b.bow[2] * s, Head=b.bow[3] * s, Tail=-8 * s))
    grid = np.linspace(.2, 1.6, 57); reach = next((s for s in grid if rig.pose(**bow(s)) is not None and rig.beak[1] < .06), 1.6); print("  tunduk", reach, rig.beak.round(2))

    look = lambda t, T=1: 26 * (ease(t, .10, .12) - ease(t, .26, .28)) - 32 * (ease(t, .42, .44) - ease(t, .63, .65)) + 15 * (ease(t, .78, .80) - ease(t, .92, .94))      # birds move their heads in jerks
    nod = lambda t: 10 * (ease(t, .33, .35) - ease(t, .50, .52)) - 8 * (ease(t, .70, .72) - ease(t, .86, .88))
    def idle(t): br = np.sin(3 * tau * t); return rig.pose(at=(0, .006 * br, 0), bend=dict(Chest=.8 * br, Neck=-.6 * br, Head=nod(t), Tail=4 * bump(t, .3, .015) + 4 * bump(t, .345, .015)), turn=dict(Neck2=.3 * look(t), Head=.7 * look(t)), lean=dict(Head=.35 * look(t)))
    loop("Idle", 6., idle)
    low = -(b.belly - b.sit_y) / L
    def rest(k, t=0): br = np.sin(3 * tau * t); return dict(at=(0, low * k + .006 * br, 0), bend=dict(Hips=(0 if b.flies else -4) * k, Tail=(24 if b.flies else 0) * k, Neck=(-6) * k, Neck2=8 * k, Head=nod(t) * .6 * k, Chest=.8 * br * k), turn=dict(Neck2=.25 * look(t) * k, Head=.6 * look(t) * k), lean=dict(Head=.3 * look(t) * k), feet=dict(L=(0, 0, .25 * k), R=(0, 0, .25 * k)))
    loop("SitIdle", 6., lambda t: rig.pose(**rest(1, t)), floor=True, back=0, seat=.05)
    once("SitDown", .8, lambda t: rig.pose(**rest(ease(t, .05, .75)), open=.10 * bump(t, .45, .15))); once("StandUp", .7, lambda t: rig.pose(**rest(1 - ease(t, .05, .65)), open=.12 * bump(t, .35, .15)))

    def gait(name, speed, T, duty, lift, bob, fwd, spread=0.):
        D = speed * 10 * T / sc / L * duty
        def f(t):
            feet = {}
            for s, p in (("L", 0), ("R", 0. if b.hop else .5)):
                u = (t - p) % 1
                if u < duty: feet[s] = (0, 0, D * (.5 - u / duty), 0)
                else: v = (u - duty) / (1 - duty); feet[s] = (0, lift * np.sin(np.pi * v), D * (-.5 + ease(v, 0, 1)), 55 * np.sin(np.pi * v) * (1 - .55 * v))
            c = np.cos(2 * tau * t); w = np.sin(tau * (t + .12)); hop = np.sin(np.pi * np.clip((t - duty) / (1 - duty), 0, 1)) if b.hop else 0
            return rig.pose(at=(-.05 * b.waddle * w / 6 if not b.hop else 0, -.03 + .025 * c + (lift * .9 * hop), 0), bend=dict(Hips=fwd - 5 * hop, Neck=bob * c - fwd * .5, Neck2=-bob * 1.1 * c, Head=-fwd * .5 + .15 * bob * c, Tail=3 * c), turn=dict(Hips=-.8 * b.waddle * w, Neck=.8 * b.waddle * w), lean=dict(Hips=-b.waddle * w, Neck=b.waddle * w), feet=feet, open=spread, beat=6 * c * bool(spread))
        loop(name, T, f, speed=speed)
    gait("Walk", *b.walk, .62 if not b.hop else .45, .24 if not b.hop else .30, 0 if b.hop else b.bob, 3); gait("Run", *b.run, .48 if not b.hop else .38, .34 if not b.hop else .42, b.bob * .5, 12, .0 if b.hop else .22)

    peck = lambda t, at: sum(bump(t, a, .055) for a in at)
    def eat(t): s = ease(t, .05, .5) * (1 - ease(t, 3.1, 3.7)); p = np.clip(peck(t, (.75, 1.05, 1.6, 1.9, 2.2, 2.75)), 0, 1); return rig.pose(**bow(reach * s * (.80 + .20 * p)), feet=dict(L=(0, 0, .12 * s), R=(0, 0, -.12 * s)), turn=dict(Neck=9 * np.sin(2.1 * t) * s))
    once("Eat", 3.8, eat)
    def hit(t): a, h = ease(t, 0, .20) * (1 - ease(t, .24, .32)), ease(t, .24, .32) * (1 - ease(t, .42, .75)); return rig.pose(at=(0, .05 * a + .02 * h, -.15 * a + .45 * h), bend=dict(Hips=-8 * a + 16 * h, Neck=-25 * a + 28 * h, Neck2=18 * a - 4 * h, Head=8 * a - 6 * h), open=.35 * a + .45 * h, beat=25 * a - 5 * h, feet=dict(L=(0, .12 * np.sin(np.pi * ease(t, .2, .36)), .4 * h), R=(0, 0, 0)))
    once("Punch", .85, hit, hit=.32, reach=round(.1 * sc * (rig.nose[2] + .6 * L), 2), label="Patuk")
    def preen(t): s = ease(t, .1, .7) * (1 - ease(t, 3., 3.6)); n = np.sin(t * 13) * s * ease(t, .7, .9) * (1 - ease(t, 2.8, 3.)); a, c, d, e = b.preen; return rig.pose(at=(0, -.03 * s, 0), bend=dict(Hips=-3 * s, Neck=a * .35 * s, Neck2=(18 + 3 * n) * s, Head=(e + 6 * n) * s), turn=dict(Chest=8 * s, Neck=a * s, Neck2=c * s, Head=d * s), open=.10 * s, beat=4 * n)
    once("Stretch", 3.7, preen, label="Rapikan bulu")

    def leap(t):
        T0, T1 = .14, .85 if b.flies else .70; c = ease(t, 0, .12) * (1 - ease(t, .14, .22)) + .8 * bump(t, T1 + .08, .06); x = np.clip((t - T0) / (T1 - T0), 0, 1); h = 4 * x * (1 - x); o = ease(t, .10, .24) * (1 - ease(t, T1 - .12, T1 + .12)); return rig.pose(at=(0, -.22 * c + b.leap * h, 0), bend=dict(Hips=-10 * o, Neck=6 * o), open=.95 * o, beat=48 * np.cos(tau * (t - .14) / .17) * o, feet=dict(L=(0, b.leap * h * .92, -.12 * h, 50 * h), R=(0, b.leap * h * .92, -.12 * h, 50 * h)))
    once("Jump", 1.1, leap)
    def topple(k, wild=0): return dict(at=(0, -.15 * k, 0), bend=dict(Neck=10 * k, Head=-8 * k), feet=dict(L=(0, .12 * k, .30 * k, 35 * k), R=(0, .05 * k, .20 * k, 35 * k)), tip=(-88 * k, b.half / L * np.sin(np.pi / 2 * k), 0), open=.18 * k + .5 * wild, beat=30 * wild)
    once("Fall", 1., lambda t: rig.pose(**topple(ease(t, .08, .55), bump(t, .30, .12)))); once("GetUp", .9, lambda t: rig.pose(**topple(1 - ease(t, .15, .7), bump(t, .4, .15))))
    if b.crow:
        def crow(t): s = ease(t, .75, 1.05) * (1 - ease(t, 2.5, 2.9)); f = ease(t, .05, .2) * (1 - ease(t, .7, .9)); q = np.sin(t * 31) * s; return rig.pose(at=(0, .06 * s + .03 * f, .05 * s), bend=dict(Hips=-13 * s - 6 * f, Neck=-14 * s, Neck2=16 * s + .8 * q, Head=-34 * s + q, Tail=10 * s), open=.75 * f, beat=45 * np.sin(tau * t / .2) * f)
        once("Crow", 3., crow)
    if b.flies:
        T = b.beat_time; loop("Float", T * 6, lambda t: (lambda w: rig.pose(at=(0, b.high / L + .10 * np.sin(tau * t) - .10 * w[1], 0), bend=dict(Hips=b.level, Neck=-.55 * b.level, Neck2=-.2 * b.level, Head=-.2 * b.level, Tail=-3 * w[1]), feet=dict(L=(0, b.high / L + .42, -.75, 80), R=(0, b.high / L + .42, -.75, 80)), open=.95, beat=10 + 46 * w[0], sweep=6 * w[1]))((np.cos(tau * 6 * t), np.sin(tau * 6 * t))), speed=b.flight, label="Terbang")
