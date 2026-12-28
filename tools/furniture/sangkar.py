"""Bamboo bird cage with a door that opens, a perch and two cups; a small bird fits inside. python3 sangkar.py out-folder"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "building"))
from bagian import *
from shape import lathe

A = np.array
UP = A([0, 1., 0])


def sangkar(out):
    H = Shop(); H.M("Bamboo", (.56, .36, .13), .5, coat=.2); H.M("Cane", (.66, .45, .19), .5); H.M("Base", image=wood((176, 124, 66), seed=4), rough=.5); H.M("Dark", (.26, .14, .05), .55); H.M("Brass", (.62, .46, .17), .3, .9); H.M("Cup", (.86, .88, .86), .25, coat=.5); H.M("Seed", (.62, .44, .16), .95); H.M("Water", (.42, .58, .62), .05)
    R, y0, y1, top, n = .165, .085, .385, .515, 40; at = lambda t, r=R, y=0.: A([r * np.sin(t), y, r * np.cos(t)]); gap = 3; door = (y0 + .028, y0 + .150)
    ring = lambda mat, y, r, t, node="Building", arc=None: H.bent(mat, [at(k, r, y) for k in (np.linspace(0, 2 * np.pi, 73) if arc is None else np.linspace(*arc, 13))], t, 8, step=.012, **({} if node == "Building" else dict(node=node)))
    H.turned("Base", (0, .022, 0), UP, [(0, 0), (0, R + .006), (.008, R + .014), (.020, R + .014), (.026, R + .007), (.050, R + .007), (.055, R + .012), (.064, R + .012), (.064, 0)], 64); H.turned("Dark", (0, .046, 0), UP, [(0, R + .0045), (.004, R + .0095), (.010, R + .0095), (.014, R + .0045)], 64)
    for i in range(4): H.turned("Dark", at(np.pi / 4 + i * np.pi / 2, R - .012), UP, [(0, .010), (.004, .014), (.014, .015), (.022, .021), (.022, 0)], 18)
    a = 2 * np.pi / n; dome = lambda t: [at(t, r, y) for r, y in [(R, y1)] + [(R * np.cos(k) ** .82, y1 + (top - y1) * np.sin(k)) for k in np.linspace(.2, 1.45, 8)]]
    H.pivot("Door", at(-(gap + .5) * a, R + .004, 0), openAngle=-1.9)
    for i in range(n):
        t = (i + .5) * a if i < n / 2 else (i + .5 - n) * a; mine = abs(t) < gap * a; path = lambda lo, hi: [at(t, R, y) for y in np.linspace(lo, hi, 3)]
        if mine: H.bent("Cane", path(y0, door[0]), .0021, 6, step=.05); H.bent("Cane", path(door[0] + .004, door[1] - .004), .0021, 6, step=.05, node="Door"); H.bent("Cane", path(door[1], y1) + dome(t)[1:], .0021, 6, step=.02)
        else: H.bent("Cane", path(y0, y1) + dome(t)[1:], .0021, 6, step=.02)
    for y, r, t in ((.092, R, .0048), (.185 + .06, R, .0036), (y1, R, .0052), (y1 + .062, R * .885, .0034), (y1 + .108, R * .615, .0034)): ring("Bamboo", y, r + .001, t)
    e = (gap - .02) * a
    for y in door: ring("Bamboo", y, R + .001, .0030, arc=(-(gap + .5) * a, (gap + .5) * a))
    for y in (door[0] + .006, door[1] - .006): ring("Bamboo", y, R + .001, .0028, node="Door", arc=(-e, e))
    for s in (-1, 1): H.rod("Bamboo", at(s * (gap + .5) * a, R + .001, door[0]), at(s * (gap + .5) * a, R + .001, door[1]), .0032, 8); H.rod("Bamboo", at(s * e, R + .001, door[0] + .006), at(s * e, R + .001, door[1] - .006), .0028, 8, "Door")
    H.turned("Brass", at(e * .86, R + .003, np.mean(door)), at(e * .86, 1), [(0, .005), (.004, .005), (.006, .003), (.012, .006), (.016, .004), (.017, 0)], 14, "Door")
    H.turned("Base", (0, top - .012, 0), UP, [(0, 0), (0, .036), (.007, .040), (.014, .036), (.020, .022), (.030, .017), (.040, .022), (.047, .014), (.052, .006), (.052, 0)], 32); H.turned("Dark", (0, top + .010, 0), UP, [(0, .021), (.003, .0195), (.006, .0190)], 32)
    y = top + .036; H.bent("Brass", [(0, y, 0), (0, y + .030, 0), (.013, y + .043, 0), (.017, y + .060, 0), (.006, y + .076, 0), (-.012, y + .072, 0), (-.017, y + .058, 0)], .0030, 8, step=.006)
    H.rod("Dark", at(np.pi / 2, R - .002, .215), at(-np.pi / 2, R - .002, .215), .0062, 12); H.rod("Dark", at(.35, R - .002, .325), at(np.pi - .35, R - .002, .325), .0050, 10)
    for s, m in ((1, "Seed"), (-1, "Water")): p = at(s * 1.25, R - .034, .222); H.turned("Cup", p - UP * .040, UP, [(0, 0), (0, .021), (.040, .026), (.040, .0235), (.005, .019), (.005, 0)], 24); H.turned(m, p - UP * .012, UP, [(0, .0225), (.0015, 0)], 24); H.bent("Brass", [p + at(s * 1.25 + k, .0265, -.004) for k in np.linspace(0, 2 * np.pi, 21)], .0014, 5, step=.01); H.rod("Brass", p + at(s * 1.25, .026, -.004), p + at(s * 1.25, .036, -.004), .0014, 5)
    H.finish(out, "sangkar-burung", (.38, round(top + .115, 2), .38), (0, 0, .9), kind="furniture", reach=.08, use=dict(on="Buka pintu sangkar", off="Tutup pintu sangkar"), perch=[0, .221, 0])


if __name__ == "__main__":
    sangkar(f"{sys.argv[1]}/sangkar-burung.glb")
