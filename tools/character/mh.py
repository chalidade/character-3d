"""Readers for the MakeHuman / MPFB CC0 data files (mesh, targets, clothes, rig)."""
import json
import numpy as np


def load_obj(path):
    """Return verts, uvs and faces as [(group, [vi...], [ti...])]."""
    v, vt, faces, group = [], [], [], ""
    for line in open(path, encoding="utf-8", errors="replace"):
        p = line.split()
        if not p:
            continue
        if p[0] == "v":
            v.append([float(x) for x in p[1:4]])
        elif p[0] == "vt":
            vt.append([float(x) for x in p[1:3]])
        elif p[0] == "g":
            group = p[1] if len(p) > 1 else ""
        elif p[0] == "f":
            c = [q.split("/") for q in p[1:]]
            faces.append((group, [int(q[0]) - 1 for q in c],
                          [int(q[1]) - 1 if len(q) > 1 and q[1] else 0 for q in c]))
    return np.array(v), np.array(vt or [[0, 0]]), faces


def apply_target(v, path, amount):
    for line in open(path, encoding="utf-8", errors="replace"):
        p = line.split()
        if len(p) == 4 and not line.startswith("#"):
            v[int(p[0])] += amount * np.array([float(x) for x in p[1:]])


def thicken(v, joints, girth, reach, lead, tail=.3):
    """Scale a limb's girth around the chain of joints, by girth[i] at joint i (linear in between).

    Only vertices within `reach` of the chain move. The effect fades in over the first `lead` of
    the first bone, and out over `tail` past the last joint.
    """
    ease = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    best = np.full(len(v), np.inf)
    move = np.zeros_like(v)
    last = len(joints) - 2
    for i in range(last + 1):
        a, d = joints[i], joints[i + 1] - joints[i]
        t = (v - a) @ d / (d @ d)
        off = v - a - np.outer(t, d)
        near = np.linalg.norm(v - a - np.outer(np.clip(t, 0, 1), d), axis=1)
        gain = girth[i] + (girth[i + 1] - girth[i]) * np.clip(t, 0, 1) - 1
        if i == 0:
            gain = gain * ease(t / lead)
        if i == last:
            gain = gain * (1 - ease((t - 1) / tail))
        gain = gain * (1 - ease((np.linalg.norm(off, axis=1) / reach - .8) / .2))
        m = near < best
        best[m], move[m] = near[m], (off * gain[:, None])[m]
    v += move


def lengthen(v, joints, gain, lead):
    """Change each bone's length by gain[i]: slide everything along the chain, the far end moving rigidly."""
    best = np.full(len(v), np.inf)
    move = np.zeros_like(v)
    past = np.zeros(3)
    for i in range(len(joints) - 1):
        a, d = joints[i], joints[i + 1] - joints[i]
        t = np.clip((v - a) @ d / (d @ d), 0, 1)
        near = np.linalg.norm(v - a - np.outer(t, d), axis=1)
        if i == 0:
            t = t * np.clip(t / lead, 0, 1)
        m = near < best
        best[m], move[m] = near[m], (past + np.outer(t, d) * gain[i])[m]
        past = past + d * gain[i]
    end = np.linalg.norm(v - joints[-1], axis=1) < 2.4
    keep = np.where(end, 1, np.clip((1.1 - best) / .25, 0, 1))
    v += move * keep[:, None]


class Proxy:
    """A .mhclo asset: geometry bound to base-mesh triangles."""

    def __init__(self, folder, name):
        self.folder = folder
        _, self.uv, self.faces = load_obj(f"{folder}/{name}.obj")
        self.scale, self.deleted = {}, set()
        idx, wts, off, mode = [], [], [], None
        for line in open(f"{folder}/{name}.mhclo", encoding="utf-8", errors="replace"):
            p = line.split()
            if not p or p[0].startswith("#"):
                continue
            if p[0] in ("x_scale", "y_scale", "z_scale"):
                self.scale["xyz".index(p[0][0])] = (int(p[1]), int(p[2]), float(p[3]))
            elif p[0] == "verts":
                mode = "verts"
            elif p[0] == "delete_verts":
                mode = "delete"
            elif mode == "verts" and (p[0].isdigit()):
                if len(p) == 1:
                    idx.append([int(p[0])] * 3); wts.append([1, 0, 0]); off.append([0, 0, 0])
                else:
                    idx.append([int(x) for x in p[:3]])
                    wts.append([float(x) for x in p[3:6]])
                    off.append([float(x) for x in p[6:9]] if len(p) >= 9 else [0, 0, 0])
            elif mode == "delete" and p[0].isdigit():
                k = 0
                while k < len(p):
                    if k + 2 < len(p) and p[k + 1] == "-":
                        self.deleted.update(range(int(p[k]), int(p[k + 2]) + 1)); k += 3
                    else:
                        self.deleted.add(int(p[k])); k += 1
        self.idx, self.wts, self.off = np.array(idx), np.array(wts, float), np.array(off, float)

    def fit(self, base):
        s = np.ones(3)
        for ax, (a, b, den) in self.scale.items():
            s[ax] = abs(base[a, ax] - base[b, ax]) / den
        return np.einsum("ij,ijk->ik", self.wts, base[self.idx]) + self.off * s

    def skin(self, weights):
        w = np.einsum("ij,ijk->ik", np.clip(self.wts, 0, None), weights[self.idx])
        return w / np.maximum(w.sum(1, keepdims=True), 1e-9)


def load_rig(path, base, faces):
    """Return names (parents first), parent indices, heads and tails."""
    cubes = {}
    for g, vi, _ in faces:
        if g.startswith("joint-"):
            cubes.setdefault(g, set()).update(vi)
    bones = json.load(open(path))["bones"]

    def pos(e):
        if e["strategy"] == "CUBE":
            return base[sorted(cubes[e["cube_name"]])].mean(0)
        if e["strategy"] == "MEAN":
            return base[e["vertex_indices"]].mean(0)
        return base[e["vertex_index"]]

    order = []

    def visit(n):
        if n not in order:
            if bones[n]["parent"]:
                visit(bones[n]["parent"])
            order.append(n)
    for n in bones:
        visit(n)
    parent = [order.index(bones[n]["parent"]) if bones[n]["parent"] else -1 for n in order]
    return (order, parent, np.array([pos(bones[n]["head"]) for n in order]),
            np.array([pos(bones[n]["tail"]) for n in order]))


def load_weights(path, names, count):
    w = np.zeros((count, len(names)))
    for n, pairs in json.load(open(path))["weights"].items():
        for i, x in pairs:
            if i < count and n in names:
                w[i, names.index(n)] = x
    return w / np.maximum(w.sum(1, keepdims=True), 1e-9)


def plain_chest(v, faces, target, reach=.75, rounds=5, full=.42, width=1.10):
    """Smooth the tips of a woman's chest away, so that clothes lie over a plain round form. target: the file that lists the tips;
    full, width: the even curve given back afterwards, because smoothing alone leaves the chest flat."""
    moved = {int(p[0]) for p in (line.split() for line in open(target, encoding="utf-8", errors="replace") if not line.startswith("#")) if len(p) == 4}
    near = {}
    for grp, vi, _ in faces:
        if grp == "body":
            for a, b in zip(vi, vi[1:] + vi[:1]):
                near.setdefault(a, set()).add(b); near.setdefault(b, set()).add(a)
    tips = moved & set(near); tips |= {j for i in tips for j in near[i]}
    inner = np.array(sorted(tips))
    for _ in range(200):                                     # the tip itself: stretched flat over its rim
        v[inner] = [v[list(near[i])].mean(0) for i in inner]
    mid = [v[inner[v[inner, 0] * s > 0]].mean(0) for s in (1, -1)]
    ids = np.array(sorted(near)); d = np.min([np.linalg.norm(v[ids] - m, axis=1) for m in mid], axis=0); ids, d = ids[d < reach], d[d < reach]
    w = ((1 - (d / reach) ** 2) ** 2)[:, None]
    for _ in range(rounds):                                  # and what lies round it, rounded
        v[ids] += w * (np.array([v[list(near[i])].mean(0) for i in ids]) - v[ids])
    ids = np.array(sorted(near)); push = np.zeros(len(ids))
    for m in mid:
        d = np.linalg.norm((v[ids] - m + [0, .15, 0]) * [1, 1, .6], axis=1) / width; push = np.maximum(push, np.where(d < 1, (1 - d ** 2) ** 2, 0))
    v[ids, 2] += push * full
