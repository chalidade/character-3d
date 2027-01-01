import * as THREE from 'three';

const CLOTH = /^(Clothes|Shirt|Tee|Trousers|Jacket|Blouse|Robe|Skirt|Cardigan|Blazer|Hijab|Kerudung|Kain|Kain putih|Mantel|Apron|Hood|Lining|Towel)$/, HAIR = /^(Hair|Locks|Fringe|Tail|Rambut)$/;
const a = new THREE.Vector3(), b = new THREE.Vector3(), { min, max, exp } = Math;
const step = (from, to, x) => THREE.MathUtils.smoothstep(x, from, to);

/**
 * Cloth and hair that come after the body: a loose hem, a sleeve, a trouser leg, the tips of the hair. How loose each
 * point is, is found once from the shape itself: cloth hangs freely near its open edges and lies tight elsewhere, hair is
 * loose away from the head. Every joint then pulls one point on a spring, and the graphics card moves the cloth with it,
 * so a whole outfit costs about ten springs.
 *
 *     const sway = new Sway(hero.object, hero.motion.skin); // in the frame loop, after hero.update(dt): sway.update(dt)
 */
export class Sway {
  /** @param {THREE.Object3D} root a person @param {ReturnType<import('./skin.js').supple>} skin of the same person */
  constructor(root, skin) {
    this.root = root; this.on = true; this.joints = []; this.clock = 0;
    root.updateWorldMatrix(true, true);
    const meshes = [], pulls = new Map();
    root.traverse((o) => { if (o.isSkinnedMesh && !Array.isArray(o.material)) meshes.push(o); });
    const has = (re) => meshes.some((o) => re.test(o.material.name)), tied = { hem: has(/^(Belt|ApronTie|Strap)$/), sleeve: has(/^Cuff/) }, cap = meshes.find((o) => o.material.name === 'HairCap');
    for (const o of meshes) {
      const n = o.material.name, loose = CLOTH.test(n) ? drape(o, tied, /^(Robe|Skirt|Hijab|Kerudung|Mantel|Apron|Towel)/.test(n)) : HAIR.test(n) ? tips(o, cap) : null; if (!loose) continue;
      o.geometry.setAttribute('loose', new THREE.BufferAttribute(loose, 1));
      const { skinIndex, skinWeight, position } = o.geometry.attributes;
      for (let i = 0; i < loose.length; i++) { // where the loose cloth of each joint is, on average
        if (loose[i] < 0.05) continue;
        for (let k = 0; k < 4; k++) {
          const w = skinWeight.getComponent(i, k) * loose[i]; if (w < 0.02) continue;
          const bone = o.skeleton.bones[skinIndex.getComponent(i, k)], e = pulls.get(bone) ?? { at: new THREE.Vector3(), w: 0, back: o.skeleton.boneInverses[skinIndex.getComponent(i, k)], bind: o.bindMatrix };
          e.at.addScaledVector(a.fromBufferAttribute(position, i).applyMatrix4(e.bind).applyMatrix4(e.back), w); e.w += w; pulls.set(bone, e);
        }
      }
    }
    for (const [bone, e] of pulls) {
      if (e.w < 0.5) continue;
      const extra = skin.extra(bone); extra.sway = new THREE.Vector3();
      this.joints.push({ bone, at: e.at.divideScalar(e.w), p: new THREE.Vector3(NaN), v: new THREE.Vector3(), was: new THREE.Vector3(), out: extra.sway, stiff: bone.name === 'Head' ? 20 : 12 });
    }
  }

  update(dt) {
    if (!this.joints.length || dt <= 0) return;
    this.clock += dt; const n = min(4, Math.ceil(dt * 60)), h = dt / n, gust = 0.5 + 0.5 * Math.sin(this.clock * 1.3) * Math.sin(this.clock * 0.47 + 1);
    for (const j of this.joints) {
      const to = a.copy(j.at).applyMatrix4(j.bone.matrixWorld);
      if (!(j.p.distanceToSquared(to) < 1)) { j.p.copy(to); j.v.set(0, 0, 0); j.was.copy(to); }
      const k = j.stiff * j.stiff, c = 0.42 * j.stiff; // it swings past and comes back twice
      for (let i = 1; i <= n; i++) {
        b.lerpVectors(j.was, to, i / n); // where the body is by now
        j.v.x += (k * (b.x - j.p.x) - c * j.v.x + (gust * 0.35) * Math.sin(this.clock * 5.1 + b.y * 4)) * h; j.v.y += (k * (b.y - j.p.y) - c * j.v.y) * h; j.v.z += (k * (b.z - j.p.z) - c * j.v.z) * h;
        j.p.addScaledVector(j.v, h);
      }
      j.was.copy(to); j.out.subVectors(j.p, to);
      const l = j.out.length(), most = 0.085; if (l > 1e-5) j.out.multiplyScalar(this.on ? most * (1 - exp(-l / most)) / l : 0); // never torn off
    }
  }
}

/** How loose cloth is: 1 at an open edge below the body it covers, 0 a hand's width further in. */
function drape(mesh, tied, wide) {
  const { position, skinIndex, skinWeight } = mesh.geometry.attributes, index = mesh.geometry.index, n = position.count, out = new Float32Array(n);
  const ids = new Map(), id = new Int32Array(n), points = []; // points of a seam lie twice on one place
  for (let i = 0; i < n; i++) { a.fromBufferAttribute(position, i); const key = `${Math.round(a.x * 5e3)},${Math.round(a.y * 5e3)},${Math.round(a.z * 5e3)}`; let at = ids.get(key); if (at === undefined) { ids.set(key, at = points.length); points.push({ p: a.clone(), i, near: new Map(), far: Infinity, from: null }); } id[i] = at; }
  const count = index ? index.count : n;
  for (let t = 0; t < count; t += 3) for (let k = 0; k < 3; k++) { const u = id[index ? index.getX(t + k) : t + k], v = id[index ? index.getX(t + (k + 1) % 3) : t + (k + 1) % 3]; if (u === v) continue; points[u].near.set(v, (points[u].near.get(v) ?? 0) + 1); points[v].near.set(u, (points[v].near.get(u) ?? 0) + 1); }
  const names = mesh.skeleton.bones.map((o) => o.name), main = (i) => { let best = 0; for (let k = 1; k < 4; k++) if (skinWeight.getComponent(i, k) > skinWeight.getComponent(i, best)) best = k; return names[skinIndex.getComponent(i, best)]; };
  const hips = mesh.skeleton.bones.find((o) => o.name === 'Hips'), chest = mesh.skeleton.bones.find((o) => o.name === 'Spine2'); if (!hips || !chest) return null;
  const y0 = rest(mesh, hips).y, y1 = rest(mesh, chest).y;
  const queue = [];
  points.forEach((o) => {
    const edge = [...o.near].filter(([, c]) => c === 1); if (!edge.length) return;
    const part = main(o.i); let above = 0; for (const v of o.near.keys()) above += points[v].p.y - o.p.y;
    const sleeve = /Arm|Hand/.test(part), leg = /Leg|Foot|Toe/.test(part) && o.p.y < y0 * 0.75, neck = /Shoulder|Neck|Head/.test(part);
    if (!sleeve && (above < 0 || neck && !wide)) return; // the top of trousers, a collar
    Object.assign(o, { far: 0, tie: sleeve ? tied.sleeve : !leg && tied.hem, much: sleeve ? 0.55 : leg ? 0.5 : wide ? 1 : 1 - step(y0 + 0.25 * (y1 - y0), y1, o.p.y), reach: sleeve ? 0.1 : leg ? 0.16 : wide ? 0.5 : 0.2 }); o.from = o; queue.push(o);
  });
  for (let head = 0; head < queue.length; head++) { const o = queue[head]; for (const v of o.near.keys()) { const t = points[v], d = o.far + o.p.distanceTo(t.p); if (d < t.far - 1e-4 && d < o.from.reach) { t.far = d; t.from = o.from; queue.push(t); } } if (queue.length > 4e5) break; }
  let any = 0;
  for (let i = 0; i < n; i++) {
    const o = points[id[i]]; if (!o.from) continue;
    const x = o.far / o.from.reach; out[i] = o.from.much * (o.from.tie ? 0.55 * Math.sin(Math.PI * min(1, x)) ** 2 : (1 - x) ** 1.4); any = max(any, out[i]); // tucked in: it billows above the belt
  }
  return any > 0.05 ? out : null;
}

/** How loose hair is: the further from the skull, the more. */
function tips(mesh, cap) {
  const position = mesh.geometry.attributes.position, n = position.count, out = new Float32Array(n), head = mesh.skeleton.bones.find((o) => o.name === 'Head'); if (!head) return null;
  const mid = rest(mesh, head); mid.y += 0.1; const M = 24, skull = new Float32Array(M * M).fill(0), cell = (p) => min(M - 1, Math.floor((Math.atan2(p.x, p.z) / Math.PI / 2 + 0.5) * M)) + M * min(M - 1, Math.floor(Math.acos(THREE.MathUtils.clamp(p.y / (p.length() || 1), -1, 1)) / Math.PI * M));
  if (cap) { const c = cap.geometry.attributes.position; for (let i = 0; i < c.count; i++) { a.fromBufferAttribute(c, i).sub(mid); const k = cell(a); skull[k] = max(skull[k], a.length()); } }
  for (let i = 0; i < n; i++) {
    a.fromBufferAttribute(position, i); const low = mid.y - 0.12 - a.y; a.sub(mid);
    out[i] = max(0.4 * step(0.004, 0.035, a.length() - (skull[cell(a)] || 0.1)), low > 0 ? step(0, 0.3, low) : 0); // long hair hangs free below the neck
  }
  return out;
}

/** Where a joint is in the mesh's own space while it is not posed. */
function rest(mesh, bone) { const i = mesh.skeleton.bones.indexOf(bone); return new THREE.Vector3().setFromMatrixPosition(new THREE.Matrix4().copy(mesh.skeleton.boneInverses[i]).invert()).applyMatrix4(new THREE.Matrix4().copy(mesh.bindMatrix).invert()); }
