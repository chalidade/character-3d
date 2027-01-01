import * as THREE from 'three';

const PARS = /* glsl */`
#include <common>
varying float vFur; varying float vTall; varying vec2 vTuft;
attribute float tall; uniform float shells, tuft; uniform vec3 comb; uniform vec3 drag;`;
const GROW = /* glsl */`
#include <begin_vertex>
vFur = (float(gl_InstanceID) + 0.5) / shells; vTall = tall; vTuft = uv * tuft;
{ vec3 way = comb - normal * dot(comb, normal); // the hairs lie along the body, more so at their tips, and trail behind a movement
  transformed += (normal * vFur * (1.0 - 0.3 * vFur) + (way * 0.75 + drag) * vFur * vFur) * tall; }`;
const CUT = /* glsl */`
#include <map_fragment>
{ vec2 cell = floor(vTuft), in_ = fract(vTuft) - 0.5;
  vec3 r = fract(sin(vec3(dot(cell, vec2(127.1, 311.7)), dot(cell, vec2(269.5, 183.3)), dot(cell, vec2(419.2, 371.9)))) * 43758.5453);
  float high = 0.35 + 0.65 * r.x, thick = 0.62 * (1.0 - vFur / high);
  if (vTall < 0.0008 || vFur > high || length(in_ - (r.yz - 0.5) * 0.35) > thick) discard;
  diffuseColor.rgb *= mix(0.62, 1.18, vFur) * (0.86 + 0.28 * r.z); }`;

/**
 * Fur: the skin is drawn a few more times, each time a little further out, and only the hairs are left of it.
 * One extra draw per part, no extra shapes in memory. Short on the face and the paws.
 *
 *     const coat = new Fur(cat.object, { length: 0.016, shells: 14 }); coat.update(dt); // in the frame loop
 */
export class Fur {
  /** @param {THREE.Object3D} root an animal with materials named Fur, EarL, EarR @param {{length?: number, shells?: number, tuft?: number}} [options] tuft: hair tufts per metre */
  constructor(root, { length = 0.014, shells = 14, tuft = 620 } = {}) {
    this.root = root; this.parts = []; this.drag = { value: new THREE.Vector3() }; this.was = new THREE.Vector3(NaN); this.v = new THREE.Vector3(); this.speed = new THREE.Vector3();
    root.updateWorldMatrix(true, true);
    const skins = [], eyes = [];
    root.traverse((o) => { if (!o.isMesh) return; const n = o.material.name; if (/^(Fur|Ear[LR]?)$/.test(n)) skins.push(o); else if (/^Eyes/.test(n)) { o.geometry.computeBoundingSphere(); eyes.push(o.geometry.boundingSphere); } });
    for (const o of skins) this.#cover(o, eyes, length, shells, tuft);
  }

  #cover(o, eyes, length, shells, tuft) {
    const from = o.geometry, at = from.attributes.position, uv = from.attributes.uv, n = at.count, tall = new Float32Array(n); if (!uv) return;
    const ear = o.material.name !== 'Fur', p = new THREE.Vector3(), step = (a, b, x) => THREE.MathUtils.smoothstep(x, a, b), size = (from.computeBoundingBox(), from.boundingBox.max.y);
    const front = eyes.length ? Math.max(...eyes.map((e) => e.center.z)) : 1e9, high = eyes.length ? eyes[0].center.y : 0;
    for (let i = 0; i < n; i++) {
      p.fromBufferAttribute(at, i); let k = ear ? 0.35 : 1;
      for (const e of eyes) k = Math.min(k, 0.12 + 0.88 * step(e.radius * 1.15, e.radius * 4.5, p.distanceTo(e.center)));
      if (!ear && p.y > high - size * 0.2) k *= 1 - 0.8 * step(front - size * 0.015, front + size * 0.05, p.z); // the muzzle
      k *= 0.3 + 0.7 * step(size * 0.05, size * 0.3, p.y); // paws and lower legs
      tall[i] = k * length;
    }
    // how many metres one unit of the picture is, so that hairs are equally thick everywhere
    const index = from.index, a = [0, 1, 2].map(() => new THREE.Vector3()), b = [0, 1, 2].map(() => new THREE.Vector2()); let area = 0, flat = 0;
    const count = index ? index.count : n;
    for (let t = 0; t < count; t += 3 * 7) { for (let j = 0; j < 3; j++) { const v = index ? index.getX(t + j) : t + j; a[j].fromBufferAttribute(at, v); b[j].fromBufferAttribute(uv, v); } area += a[1].sub(a[0]).cross(a[2].sub(a[0])).length(); flat += Math.abs(b[1].sub(b[0]).cross(b[2].sub(b[0]))); }
    const g = new THREE.InstancedBufferGeometry(); g.index = index; Object.assign(g.attributes, from.attributes); g.morphAttributes = from.morphAttributes; g.morphTargetsRelative = from.morphTargetsRelative;
    g.setAttribute('tall', new THREE.BufferAttribute(tall, 1)); g.instanceCount = shells; g.boundingSphere = from.boundingSphere;
    const m = o.material.clone(), own = o.material.onBeforeCompile, key = o.material.customProgramCacheKey(); m.name = 'Coat';
    const uniforms = { shells: { value: shells }, tuft: { value: tuft * Math.sqrt(area / Math.max(flat, 1e-9)) }, comb: { value: new THREE.Vector3(0, -0.55, -1).normalize() }, drag: this.drag };
    m.onBeforeCompile = function (s, r) {
      own.call(this, s, r); Object.assign(s.uniforms, uniforms);
      s.vertexShader = s.vertexShader.replace('#include <common>', PARS).replace('#include <begin_vertex>', GROW);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vFur; varying float vTall; varying vec2 vTuft;').replace('#include <map_fragment>', CUT);
    };
    m.customProgramCacheKey = () => `${key}-coat`;
    let coat;
    if (o.isSkinnedMesh) { coat = new THREE.SkinnedMesh(g, m); coat.bindMode = o.bindMode; coat.bind(o.skeleton, o.bindMatrix); } else coat = new THREE.Mesh(g, m);
    coat.position.copy(o.position); coat.quaternion.copy(o.quaternion); coat.scale.copy(o.scale);
    coat.receiveShadow = true; coat.castShadow = false; coat.frustumCulled = o.frustumCulled;
    if (o.morphTargetInfluences) { coat.morphTargetInfluences = o.morphTargetInfluences; coat.morphTargetDictionary = o.morphTargetDictionary; }
    o.parent.add(coat); this.parts.push(coat);
  }

  set visible(on) { for (const c of this.parts) c.visible = on; }

  /** Hairs trail behind what he does. */
  update(dt) {
    const e = this.root.matrixWorld.elements, { v, was, speed, drag } = this; v.set(e[12], e[13], e[14]);
    if (Number.isFinite(was.x) && dt > 0) {
      speed.lerp(was.sub(v).divideScalar(dt).clampLength(0, 3), 1 - Math.exp(-7 * dt));
      const s = Math.hypot(e[0], e[1], e[2]); // into the animal's own space
      drag.value.set(speed.x * e[0] + speed.y * e[1] + speed.z * e[2], speed.x * e[4] + speed.y * e[5] + speed.z * e[6], speed.x * e[8] + speed.y * e[9] + speed.z * e[10]).multiplyScalar(0.35 / s);
      this.time = (this.time ?? 0) + dt; drag.value.x += 0.06 * Math.sin(this.time * 2.1); drag.value.z += 0.05 * Math.sin(this.time * 1.3 + 1); // a breath of wind
    }
    was.copy(v);
  }

  dispose() { for (const c of this.parts) { c.removeFromParent(); c.material.dispose(); c.geometry.dispose(); } this.parts.length = 0; }
}
