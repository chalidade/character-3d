import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const PUSH = new THREE.Vector3();

/**
 * A building from tools/building, entrance towards +z. Set its `position` and `heading`, call `update(dt)` to wave its flag,
 * keep people and vehicles out with `keepOut(point, radius)` and stand them on its steps with `floorAt(point)`.
 */
export class Building {
  /** @param {string|ArrayBuffer} source URL of a building GLB, or its bytes */
  static async load(source) {
    const loader = new GLTFLoader();
    const gltf = typeof source === 'string' ? await loader.loadAsync(source) : await loader.parseAsync(source, '');
    return new this(gltf.scene);
  }

  constructor(scene) {
    this.object = scene;
    scene.traverse((o) => {
      if (o.isMesh) {
        o.receiveShadow = true;
        o.castShadow = !(o.material.transparent && o.material.map);
      }
    });
    this.info = scene.getObjectByName('Vehicle').userData; // sizes, blocks [x0, x1, z0, z1, height] and floors [x0, x1, z0, z1, height]
    this.lit = []; // walls whose rooms can light up
    scene.traverse((o) => { if (o.isMesh && o.material.userData.night) this.lit.push(o.material); });
    this.lights = 0;
    this.flag = scene.getObjectByName('Flag');
    const cloth = this.flag?.isMesh ? this.flag : this.flag?.children[0];
    if (cloth) {
      this.cloth = cloth.geometry.attributes.position;
      this.rest = this.cloth.array.slice();
    }
    this.time = 0;
  }

  /** Lights in the windows, 0 by day to 1 at night. */
  get lights() { return this.glow; }
  set lights(v) { this.glow = v; for (const m of this.lit) m.emissiveIntensity = v * m.userData.night; }

  /** What `use()` would do now; null for a building without lights. */
  get label() { return this.lit.length ? (this.glow ? 'Matikan lampu' : 'Nyalakan lampu') : null; }
  use() { if (!this.lit.length) return false; this.lights = this.glow ? 0 : 1; return true; }

  get blocks() { return this.info.blocks; }
  get position() { return this.object.position; }
  get heading() { return this.object.rotation.y; }
  set heading(a) { this.object.rotation.y = a; }

  /** Move a point (and whatever stands there, `radius` wide) out of the walls. Returns true if it had to. */
  keepOut(point, radius = 0.25) {
    this.object.updateMatrixWorld();
    const p = this.object.worldToLocal(PUSH.copy(point));
    let hit = false;
    for (const [x0, x1, z0, z1] of this.blocks) {
      const out = [p.x - x0 + radius, x1 - p.x + radius, p.z - z0 + radius, z1 - p.z + radius];
      const least = Math.min(...out);
      if (least <= 0) continue;
      const i = out.indexOf(least);
      if (i < 2) p.x += i ? least : -least; else p.z += i === 3 ? least : -least;
      hit = true;
    }
    if (hit) {
      this.object.localToWorld(p);
      point.x = p.x; point.z = p.z;
    }
    return hit;
  }

  /** Height of the steps or the plinth under a point. */
  floorAt(point) {
    this.object.updateMatrixWorld();
    const p = this.object.worldToLocal(PUSH.copy(point));
    return (this.info.floors ?? []).reduce((y, [x0, x1, z0, z1, h]) => (p.x > x0 && p.x < x1 && p.z > z0 && p.z < z1 ? Math.max(y, h) : y), 0);
  }

  /** How far one can see from a point along a direction before a wall, at most `far`. */
  clear(from, direction, far) {
    this.object.updateMatrixWorld();
    const o = this.object.worldToLocal(new THREE.Vector3().copy(from));
    const d = new THREE.Vector3().copy(direction).applyQuaternion(this.object.quaternion.clone().invert());
    for (const [x0, x1, z0, z1, h] of this.blocks) {
      let near = 0;
      let end = far;
      for (const [p, v, a, b] of [[o.x, d.x, x0, x1], [o.y, d.y, -1, h], [o.z, d.z, z0, z1]]) {
        if (Math.abs(v) < 1e-6) { if (p < a || p > b) end = -1; continue; }
        const s = (a - p) / v;
        const t = (b - p) / v;
        near = Math.max(near, Math.min(s, t));
        end = Math.min(end, Math.max(s, t));
      }
      if (near < end) far = near;
    }
    return far;
  }

  update(dt) {
    if (!this.cloth) return;
    this.time += dt;
    const { array } = this.cloth;
    for (let i = 0; i < array.length; i += 3) {
      const u = THREE.MathUtils.clamp((this.rest[i] - 0.06) / 2.1, 0, 1);
      array[i + 2] = 0.2 * u ** 0.7 * Math.sin(u * 8 - this.time * 5 + this.rest[i + 1] * 0.7);
      array[i + 1] = this.rest[i + 1] + 0.05 * u * Math.sin(this.time * 2.3 + u * 3);
    }
    this.cloth.needsUpdate = true;
  }
}
