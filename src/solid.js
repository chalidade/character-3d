import * as THREE from 'three';

const SLAB = 0.1, SLABS = 32, NONE = -1e9, { min, max, ceil, floor, hypot, sin, cos, sqrt } = Math;
const p0 = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), m0 = new THREE.Matrix4();

/**
 * What a thing takes up, measured from the triangles that are drawn. It is solid at every height where it has something,
 * one can walk under what hangs high enough, and stand on whatever top is within reach. Works for anything up to 3.2 m.
 *
 *     const bench = new Solid(benchObject);
 *     bench.keepOut(hero.position, 0.24, feet);       // pushed out of it
 *     bench.topAt(x, z, feet + 0.2);                  // the top to stand on, or null
 *
 * The object may be moved and turned afterwards. Call `measure()` again after its own parts have moved.
 */
export class Solid {
  /** @param {THREE.Object3D} object @param {{cell?: number, skip?: (o: THREE.Object3D) => boolean}} [options] */
  constructor(object, { cell = 0.05, skip = null } = {}) {
    Object.assign(this, { object, finest: cell, skip });
    this.measure();
  }

  measure() {
    const { object } = this, meshes = [], box = new THREE.Box3();
    object.updateWorldMatrix(true, true);
    const back = object.matrixWorld.clone().invert();
    const visit = (o) => {
      if (!o.visible && o !== object || this.skip?.(o)) return;
      const ghost = (Array.isArray(o.material) ? o.material[0] : o.material)?.depthWrite === false; // shadows and glows
      if (o.isMesh && !o.isSkinnedMesh && !ghost) meshes.push(o);
      o.children.forEach(visit);
    };
    visit(object);
    const points = [];
    for (const o of meshes) {
      const at = o.geometry.attributes.position, n = at.count, many = o.isInstancedMesh ? o.count : 1;
      for (let i = 0; i < many; i++) {
        const m = m0.multiplyMatrices(back, o.matrixWorld).clone(), list = new Float32Array(n * 3);
        if (o.isInstancedMesh) { const own = new THREE.Matrix4(); o.getMatrixAt(i, own); m.multiply(own); }
        for (let j = 0; j < n; j++) { p0.fromBufferAttribute(at, j).applyMatrix4(m); p0.toArray(list, j * 3); box.expandByPoint(p0); }
        points.push([list, o.geometry.index, n]);
      }
    }
    if (box.isEmpty()) { this.w = this.d = 0; return; }
    const wide = box.max.x - box.min.x, deep = box.max.z - box.min.z;
    this.cell = max(this.finest, sqrt(wide * deep / 20000));
    this.x0 = box.min.x - this.cell / 2; this.z0 = box.min.z - this.cell / 2;
    this.w = ceil(wide / this.cell) + 1; this.d = ceil(deep / this.cell) + 1;
    this.top = box.max.y; this.far = hypot(max(-box.min.x, box.max.x), max(-box.min.z, box.max.z)) + this.cell;
    this.slabs = new Uint32Array(this.w * this.d); // one bit for each 10 cm of height
    this.tops = new Float32Array(this.w * this.d * SLABS).fill(NONE);
    const fine = min(this.cell, SLAB) * 0.7;
    for (const [list, index, n] of points) {
      const count = index ? index.count : n;
      for (let t = 0; t < count; t += 3) {
        a.fromArray(list, (index ? index.getX(t) : t) * 3); b.fromArray(list, (index ? index.getX(t + 1) : t + 1) * 3); c.fromArray(list, (index ? index.getX(t + 2) : t + 2) * 3);
        if (max(a.y, b.y, c.y) < 0.03 || min(a.y, b.y, c.y) > SLAB * SLABS) continue;
        const k = ceil(sqrt(max(a.distanceToSquared(b), b.distanceToSquared(c), c.distanceToSquared(a))) / fine) || 1;
        for (let i = 0; i <= k; i++) for (let j = 0; j <= k - i; j++) {
          const u = i / k, v = j / k, w = 1 - u - v;
          this.#mark(a.x * u + b.x * v + c.x * w, a.y * u + b.y * v + c.y * w, a.z * u + b.z * v + c.z * w);
        }
      }
    }
  }
  #mark(x, y, z) {
    const s = floor(y / SLAB); if (y < 0.03 || s >= SLABS) return;
    const i = floor((z - this.z0) / this.cell) * this.w + floor((x - this.x0) / this.cell);
    this.slabs[i] |= 1 << s;
    if (y > this.tops[i * SLABS + s]) this.tops[i * SLABS + s] = y;
  }

  get shown() { let o = this.object; while (o?.visible) { if (!o.parent) return o.isScene === true; o = o.parent; } return false; }

  /** Too far away to matter; cheap, so that a square full of things costs next to nothing. */
  #away(x, z, more) { const e = this.object.matrixWorld.elements; return hypot(x - e[12], z - e[14]) > (this.far + more) * max(1, e[5]); }

  /** Deepest point of a round body in the filled cells, and the way out. */
  #into(x, z, r, mask) {
    const { cell, w, d, x0, z0, slabs } = this, reach = r + cell / 2;
    const i0 = max(0, floor((x - reach - x0) / cell)), i1 = min(w - 1, floor((x + reach - x0) / cell)), j0 = max(0, floor((z - reach - z0) / cell)), j1 = min(d - 1, floor((z + reach - z0) / cell));
    let deep = 0, nx = 0, nz = 0;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      if (!(slabs[j * w + i] & mask)) continue;
      const dx = x - (x0 + (i + 0.5) * cell), dz = z - (z0 + (j + 0.5) * cell), far = hypot(dx, dz), in_ = reach - far;
      if (in_ <= 0) continue;
      deep = max(deep, in_); nx += dx / (far || 1) * in_; nz += dz / (far || 1) * in_;
    }
    return deep ? { deep, nx, nz } : null;
  }

  /**
   * Move a point out of it.
   * @param {THREE.Vector3} point changed in place @param {number} radius of the body
   * @param {number} [feet] height of the feet; what ends less than `step` above them is stepped on, not walked into
   * @param {number} [tall] height of the body
   * @returns {boolean} true if it had to move
   */
  keepOut(point, radius = 0.24, feet = point.y, tall = 1.6, step = 0.2) {
    if (!this.w || this.#away(point.x, point.z, radius + 1) || !this.shown) return false;
    this.object.updateWorldMatrix(true, false);
    const p = this.object.worldToLocal(p0.set(point.x, feet, point.z)), from = p.y + step, to = p.y + tall;
    if (from >= this.top || p.x < this.x0 - radius || p.z < this.z0 - radius || p.x > this.x0 + this.w * this.cell + radius || p.z > this.z0 + this.d * this.cell + radius) return false;
    let mask = 0;
    for (let s = max(0, floor(from / SLAB + 0.5)); s < SLABS && s * SLAB < to; s++) mask |= 1 << s;
    let hit = false;
    for (let n = 0; n < 4; n++) {
      const o = this.#into(p.x, p.z, radius, mask); if (!o || o.deep < 1e-3) break;
      hit = true;
      const l = hypot(o.nx, o.nz);
      if (o.deep > radius * 0.9 || l < 1e-3) { this.#leave(p, radius, mask); break; } // right inside: the shortest way out
      p.x += o.nx / l * o.deep; p.z += o.nz / l * o.deep;
    }
    if (hit) { this.object.localToWorld(p); point.x = p.x; point.z = p.z; }
    return hit;
  }
  #leave(p, radius, mask) {
    for (let far = 0.05; far < 4; far += 0.05) for (let n = 0; n < 16; n++) {
      const t = n * Math.PI / 8, x = p.x + sin(t) * far, z = p.z + cos(t) * far;
      if (!this.#into(x, z, radius, mask)) { p.x = x; p.z = z; return; }
    }
  }

  /** Height (in the world) of the highest top under a round foot print that lies below `reach`; null: nothing there. */
  topAt(x, z, reach, radius = 0.1) {
    if (!this.w || this.#away(x, z, radius + 1) || !this.shown) return null;
    this.object.updateWorldMatrix(true, false);
    const p = this.object.worldToLocal(p0.set(x, reach, z)), { cell, w, d, x0, z0 } = this, limit = p.y, last = min(SLABS - 1, floor(limit / SLAB));
    if (last < 0) return null;
    let best = NONE;
    for (let j = max(0, floor((p.z - radius - z0) / cell)); j <= min(d - 1, floor((p.z + radius - z0) / cell)); j++) for (let i = max(0, floor((p.x - radius - x0) / cell)); i <= min(w - 1, floor((p.x + radius - x0) / cell)); i++) {
      const n = j * w + i; if (!this.slabs[n]) continue;
      for (let s = last; s >= 0; s--) { const y = this.tops[n * SLABS + s]; if (y > NONE && y <= limit) { best = max(best, y); break; } }
    }
    return best > NONE ? this.object.localToWorld(p0.set(p.x, best, p.z)).y : null;
  }

  /** How far one can see from a point along a direction before it is in the way, at most `far`. */
  clear(from, direction, far) {
    if (!this.w || !this.shown || this.#away(from.x, from.z, far + 1)) return far;
    this.object.updateWorldMatrix(true, false);
    const o = this.object.worldToLocal(new THREE.Vector3().copy(from)), d = this.object.worldToLocal(new THREE.Vector3().copy(from).add(direction)).sub(o), step = this.cell * 0.9;
    for (let t = 0; t < far; t += step) {
      const y = o.y + d.y * t, i = floor((o.x + d.x * t - this.x0) / this.cell), j = floor((o.z + d.z * t - this.z0) / this.cell), s = floor(y / SLAB);
      if (i >= 0 && j >= 0 && i < this.w && j < this.d && s >= 0 && s < SLABS && this.slabs[j * this.w + i] & (1 << s)) return t;
    }
    return far;
  }
}
