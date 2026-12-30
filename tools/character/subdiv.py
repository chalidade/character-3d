"""Finer triangles that follow the curve of the coarse ones (Loop subdivision), for anything stored on the vertices."""
import numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix, diags, eye, vstack


class Mesh:
    """tri: triangles over the shared points, uvt: the same triangles over the picture's points."""

    def __init__(self, pos, uv, tri):
        _, first, self.at = np.unique(pos.round(6), axis=0, return_index=True, return_inverse=True); self.at = self.at.ravel()
        self.first, self.pos, self.tri = first, pos[first].astype(np.float64), self.at[tri]
        _, i, back = np.unique(np.column_stack([self.at, uv.round(6)]), axis=0, return_index=True, return_inverse=True)
        self.uv, self.uvt = uv[i].astype(np.float64), back.ravel()[tri]
        keep = (self.tri[:, 0] != self.tri[:, 1]) & (self.tri[:, 1] != self.tri[:, 2]) & (self.tri[:, 0] != self.tri[:, 2])
        self.tri, self.uvt = self.tri[keep], self.uvt[keep]

    def share(self, a):
        """One value for each shared point, from one for each vertex of the file."""
        return np.asarray(a, np.float64)[self.first]


def edges(tri):
    e = np.sort(tri[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1)
    u, back, n = np.unique(e, axis=0, return_inverse=True, return_counts=True)
    return u, back.ravel().reshape(-1, 3), n


def split(tri, e, n):
    a, b, c = tri.T; x, y, z = (e + n).T
    return np.stack([a, x, z, x, b, y, z, y, c, x, y, z], 1).reshape(-1, 3)


def loop(m, keep=6):
    """Next finer mesh, and `move(values, exact)`: carries values over; exact values pass through the coarse points again."""
    n = len(m.pos); u, e, count = edges(m.tri); k = len(u)
    third = np.zeros((k, 2), int); seen = np.zeros(k, int)
    for j, opp in ((0, 2), (1, 0), (2, 1)):
        for t, i in enumerate(e[:, j]):
            if seen[i] < 2: third[i, seen[i]] = m.tri[t, opp]; seen[i] += 1
    inner = count == 2; r = np.arange(k); rows, cols, vals = [r, r], [u[:, 0], u[:, 1]], [np.where(inner, .375, .5)] * 2
    for j in (0, 1): rows.append(r[inner]); cols.append(third[inner, j]); vals.append(np.full(inner.sum(), .125))
    new = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), (k, n)).tocsr()
    link = lambda q: coo_matrix((np.ones(2 * len(q)), (q.T.ravel(), q[:, ::-1].T.ravel())), (n, n)).tocsr()
    near = link(u); deg = np.asarray(near.sum(1)).ravel(); beta = np.where(deg == 3, 3 / 16, 3 / (8 * np.maximum(deg, 1)))
    even = diags(1 - beta * deg) + diags(beta) @ near
    rim = link(u[count != 2]) if (count != 2).any() else None
    if rim is not None:                                      # an open edge follows only itself
        d = np.asarray(rim.sum(1)).ravel(); on = d > 0; two = (d == 2).astype(float)
        even = diags((~on).astype(float)) @ even + diags(np.where(on, np.where(two > 0, .75, 1.), 0)) + diags(two * .125) @ rim
    S = vstack([even, new]).tocsr()

    def move(a, exact=True):
        a = np.asarray(a, np.float64); c = a.copy()
        for _ in range(keep if exact else 0): c += a - even @ c
        return S @ c
    f = Mesh.__new__(Mesh); f.pos = move(m.pos); f.tri = split(m.tri, e, n)
    uu, ue, _ = edges(m.uvt); f.uv = np.concatenate([m.uv, m.uv[uu].mean(1)]); f.uvt = split(m.uvt, ue, len(m.uv)); f.first = None
    return f, move


def normals(pos, tri):
    q = pos[tri]; c = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n = np.zeros_like(pos)
    for k in range(3):                                       # weighted by the corner's angle: no star shapes
        a, b = q[:, (k + 1) % 3] - q[:, k], q[:, (k + 2) % 3] - q[:, k]
        w = np.arccos(np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-12), -1, 1)); np.add.at(n, tri[:, k], c / np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-12) * w[:, None])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def raster(uv, tri, values, side):
    """values: one row per picture point. Returns their picture, spread past the edges of every piece, and where the pieces are."""
    out = np.zeros((side, side, values.shape[1]), np.float32); hit = np.zeros((side, side), bool)
    q = uv[tri] * side - .5; lo = np.floor(q.min(1)).astype(int).clip(0); hi = np.ceil(q.max(1)).astype(int).clip(max=side - 1)
    a, b, c = q[:, 0], q[:, 1], q[:, 2]; det = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); vals = values[tri]
    for i in np.where(np.abs(det) > 1e-9)[0]:
        X, Y = np.meshgrid(np.arange(lo[i, 0], hi[i, 0] + 1), np.arange(lo[i, 1], hi[i, 1] + 1)); dx, dy = X - c[i, 0], Y - c[i, 1]
        w0 = ((b[i, 1] - c[i, 1]) * dx + (c[i, 0] - b[i, 0]) * dy) / det[i]; w1 = ((c[i, 1] - a[i, 1]) * dx + (a[i, 0] - c[i, 0]) * dy) / det[i]; w2 = 1 - w0 - w1
        k = (w0 > -.002) & (w1 > -.002) & (w2 > -.002)
        if k.any(): out[Y[k], X[k]] = np.stack([w0[k], w1[k], w2[k]], 1) @ vals[i]; hit[Y[k], X[k]] = True
    near = distance_transform_edt(~hit, return_distances=False, return_indices=True)
    return out[near[0], near[1]], hit
