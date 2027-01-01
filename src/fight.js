import * as THREE from 'three';

const { min, max, hypot, sin, cos, atan2, exp } = Math, clamp = THREE.MathUtils.clamp, wrap = (a) => atan2(sin(a), cos(a));
const a0 = new THREE.Vector3(), b0 = new THREE.Vector3(), v0 = new THREE.Vector3(), v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), m0 = new THREE.Matrix4();

/** What can be hit: [name, where it counts as, joint at one end, joint at the other, how far along between them]. Measured in `Hurtboxes`. */
const LIMBS = [
  ['LeftArm', 'arms', 'LeftArm', 'LeftForeArm'], ['RightArm', 'arms', 'RightArm', 'RightForeArm'], ['LeftForeArm', 'arms', 'LeftForeArm', 'LeftHand'], ['RightForeArm', 'arms', 'RightForeArm', 'RightHand'],
  ['LeftUpLeg', 'legs', 'LeftUpLeg', 'LeftLeg'], ['RightUpLeg', 'legs', 'RightUpLeg', 'RightLeg'], ['LeftLeg', 'legs', 'LeftLeg', 'LeftFoot'], ['RightLeg', 'legs', 'RightLeg', 'RightFoot'],
];
const TRUNK = [['Spine2', 'chest', /^(Spine2|(Left|Right)Shoulder)$/], ['Spine1', 'belly', /^Spine1?$/], ['Hips', 'hips', /^Hips$/]];

/**
 * The parts of a body that can be hit, each a capsule on its own joint. How long and how thick they are is measured from
 * the skin and the clothes of that person once, so a child and a big man each have their own.
 */
export class Hurtboxes {
  constructor(character) {
    const root = character.object, bones = {}, points = {}, meshes = [];
    root.updateWorldMatrix(true, true);
    root.traverse((o) => { if (o.isBone) bones[o.name] = o; if (o.isSkinnedMesh && !/^(Hair|Bag|Strap|Prop|Tongkat|Lilitan|Eyes|Teeth|Tongue|Lashes|Backpack|Pouch)/.test(o.material.name ?? '')) meshes.push(o); });
    for (const o of meshes) { // the points of each joint, in the space of that joint
      const { position, skinIndex, skinWeight } = o.geometry.attributes, back = o.skeleton.boneInverses.map((m) => new THREE.Matrix4().multiplyMatrices(m, o.bindMatrix));
      for (let i = 0; i < position.count; i += position.count > 6000 ? 5 : 2) for (let k = 0; k < 4; k++) if (skinWeight.getComponent(i, k) > 0.55) { const j = skinIndex.getComponent(i, k); (points[o.skeleton.bones[j].name] ??= []).push(new THREE.Vector3().fromBufferAttribute(position, i).applyMatrix4(back[j])); }
    }
    const most = (list, part) => { const l = [...list].sort((x, y) => x - y); return l[Math.floor((l.length - 1) * part)] ?? 0; };
    /** @type {{name: string, part: string, bone: THREE.Bone, a: THREE.Vector3, b: THREE.Vector3, r: number}[]} */
    this.list = [];
    for (const [name, part, from, to] of LIMBS) {
      const bone = bones[from], end = bones[to].position, l = end.length(), way = end.clone().divideScalar(l);
      const r = most((points[from] ?? []).filter((p) => { const t = p.dot(way); return t > 0.15 * l && t < 0.9 * l; }).map((p) => v0.copy(p).addScaledVector(way, -p.dot(way)).length()), 0.7) || 0.05;
      this.list.push({ name, part, bone, a: way.clone().multiplyScalar(0.05 * l), b: way.clone().multiplyScalar(0.96 * l), r });
    }
    const range = (list, k) => [most(list.map((p) => p[k]), 0.006), most(list.map((p) => p[k]), 0.994)];
    for (const [name, part, re] of TRUNK) { // wider than deep: a capsule that lies across
      const bone = bones[name], list = []; for (const n in points) if (re.test(n)) { const m = m0.copy(bone.matrixWorld).invert().multiply(bones[n].matrixWorld); for (const p of points[n]) list.push(p.clone().applyMatrix4(m)); }
      if (!list.length) continue;
      const [x0, x1] = range(list, 'x'), [y0, y1] = range(list, 'y'), [z0, z1] = range(list, 'z'), r = max((z1 - z0) / 2, (y1 - y0) / 2 * 0.9), y = (y0 + y1) / 2, z = (z0 + z1) / 2, half = max((part === 'chest' ? 0.85 : 1) * (x1 - x0) / 2 - r, 0.01);
      this.list.push({ name, part, bone, a: new THREE.Vector3((x0 + x1) / 2 + half, y, z), b: new THREE.Vector3((x0 + x1) / 2 - half, y, z), r });
    }
    const head = points.Head ?? [new THREE.Vector3(0, 0.1, 0.03)], [x0, x1] = range(head, 'x'), [y0, y1] = range(head, 'y'), [z0, z1] = range(head, 'z'), r = ((x1 - x0) + (z1 - z0)) / 4;
    this.list.push({ name: 'Head', part: 'head', bone: bones.Head, a: new THREE.Vector3((x0 + x1) / 2, y0 + r * 0.8, (z0 + z1) / 2), b: new THREE.Vector3((x0 + x1) / 2, y1 - r, (z0 + z1) / 2), r });
    for (const h of this.list) { h.from = new THREE.Vector3(); h.to = new THREE.Vector3(); }
  }
  /** Bring them to where the joints are now. */
  follow() {
    for (const h of this.list) { h.bone.updateWorldMatrix(true, false); h.from.copy(h.a).applyMatrix4(h.bone.matrixWorld); h.to.copy(h.b).applyMatrix4(h.bone.matrixWorld); h.thick = h.r * h.bone.matrixWorld.getMaxScaleOnAxis(); }
    return this;
  }
  /** The point on the surface of a part that looks towards `eye`. */
  surface(name, eye, out = new THREE.Vector3()) {
    const h = this.list.find((o) => o.name === name); nearest(h.from, h.to, eye, out);
    return out.addScaledVector(v2.subVectors(eye, out).normalize(), h.thick);
  }
}

/** What each blow aims at, how hard it is, how long both stand still when it lands (seconds), and how far it throws him back (metres). */
const BLOWS = {
  jab: { at: 'Head', force: 2.6, stop: 0.055, back: 0.16 }, hook: { at: 'Head', force: 3.4, stop: 0.08, back: 0.24 }, upper: { at: 'Head', force: 4, stop: 0.11, back: 0.34, lift: 0.7 },
  front: { at: 'Spine1', force: 3.2, stop: 0.08, back: 0.42 }, round: { at: 'Spine2', force: 3.8, stop: 0.1, back: 0.4 }, spin: { at: 'Head', force: 5, stop: 0.14, back: 0.6 },
};
const REACH = { jab: 0.78, hook: 0.6, upper: 0.42, front: 0.82, round: 0.78, spin: 0.68 }; // how far ahead of him the wrist or the ankle is when it lands
const OPEN = [-0.07, 0.06]; // seconds around the hit in which a fist or a foot can hurt

/**
 * A fight between people with a Motion. Each blow is given in a step towards whoever is in front, and lands only where the
 * fist or the foot really touches one of his hurtboxes, followed along its whole way between two frames.
 *
 *     const fight = new Fight([hero, other]);
 *     fight.update(dt);                       // instead of hero.update(dt) and other.update(dt)
 *     fight.addEventListener('hit', ({ by, who, part, point, blow }) => …);
 *     fight.near(hero, 3) // the other one, if he is close: then hero.motion.ready puts his fists up
 */
export class Fight extends THREE.EventDispatcher {
  /** @param {import('./character.js').Character[]} people @param {{step?: (who: import('./character.js').Character, dt: number) => void}} [options] step: how to move one of them on, if `update(dt)` is not enough */
  constructor(people, { step = (who, dt) => who.update(dt) } = {}) {
    super();
    this.step = step; this.people = [];
    for (const p of people) this.add(p);
  }
  add(who) {
    const one = { who, hurt: new Hurtboxes(who), stop: 0, dent: null, tip: null, key: null, done: new Set(), shake: new THREE.Vector3(), health: 1 };
    this.people.push(one);
    who.planted = false; who.motion.onblow = (b) => this.#aim(one, b);
  }
  remove(who) {
    const i = this.people.findIndex((o) => o.who === who); if (i < 0) return;
    const one = this.people[i]; this.people.splice(i, 1); this.#still(one); who.planted = false; if (who.motion) { who.motion.onblow = null; who.motion.ready = false; who.motion.aim = null; if (one.dent) who.motion.dent(one.dent.part, one.dent.way, 0); }
  }
  of(who) { return this.people.find((o) => o.who === who); }

  /** Whoever stands nearest to him and can be hit, at most `far` metres away. */
  near(who, far = 2.4, ahead = Math.PI) {
    let best = null, least = far;
    for (const { who: o } of this.people) {
      if (o === who || o.state === 'down' || o.state === 'getUp' || Math.abs(o.position.y - who.position.y) > 0.6) continue;
      const x = o.position.x - who.position.x, z = o.position.z - who.position.z, d = hypot(x, z);
      if (d < least && Math.abs(wrap(atan2(x, z) - who.heading)) < ahead) { least = d; best = o; }
    }
    return best;
  }

  /** At the start of a blow: turn to him, and step so far that fist or foot will just reach him (root motion). */
  #aim(one, b) {
    const { who } = one, style = b.style ?? (b.kind === 'Kick' ? 'front' : 'jab'), foe = this.near(who, 1.9, 2.2), m = who.motion;
    one.style = style; one.done.clear(); one.target = null; one.tip = null; if (!foe || who.state !== 'action') return;
    one.target = foe; one.part = BLOWS[style].at;
    const d = atan2(foe.position.x - who.position.x, foe.position.z - who.position.z);
    m.warp({ position: this.#place(one, new THREE.Vector3()), heading: style === 'spin' ? null : d, seconds: max(who.info[b.kind].hit - b.time, 0.08) * 0.92, firm: true });
    if (style === 'spin') who.heading = d;
  }
  /** Where he has to stand so that this blow just reaches. */
  #place(one, out) {
    const { who, target: foe, style } = one, m = who.motion, k = m.size * m.scale, at = this.of(foe).hurt.follow().surface(BLOWS[style].at, v0.copy(who.position).setY(who.position.y + 1.3 * k), v1);
    const x = foe.position.x - who.position.x, z = foe.position.z - who.position.z, d = hypot(x, z) || 1, far = (at.x - who.position.x) * x / d + (at.z - who.position.z) * z / d;
    const go = clamp(far - (REACH[style] + 0.08) * k, -0.3, 1.05);
    return out.set(who.position.x + x / d * go, 0, who.position.z + z / d * go);
  }

  update(dt) {
    dt = min(dt, 0.1);
    const n = this.people.some((o) => o.who.blow || o.who.queued) ? Math.max(1, Math.round(dt * 60)) : 1; // a slow computer sees fewer pictures, but every blow lands the same
    for (let i = 0; i < n; i++) this.#tick(dt / n);
  }
  #tick(dt) {
    for (const one of this.people) {
      const { who } = one, m = who.motion; if (one.stop > 0) continue;
      who.planted = Boolean(this.near(who, 1.9, 2.2)) && who.state !== 'free' || Boolean(this.near(who, 1.6, 1.3));
      if (one.target && who.blow) m.aim = this.of(one.target) ? this.of(one.target).hurt.surface(one.part, v0.setFromMatrixPosition(m.bones[who.blow.kind === 'Kick' ? 14 : 3].matrixWorld), m.aim ?? new THREE.Vector3()) : null; else m.aim = null;
      if (m.aim && m.goal?.firm && who.blow.time < who.info[who.blow.kind].hit) this.#place(one, m.goal.position); // he may have moved
    }
    for (const one of this.people) {
      let left = dt;
      if (one.stop > 0) { // freeze frame: both stand still for a blink, and the one who was hit trembles
        const s = min(one.stop, dt); one.stop -= s; left -= s;
        if (one.struck) one.who.object.children[0].position.copy(one.struck).multiplyScalar(0.016 * sin(one.stop * 190));
        if (one.stop <= 0) { this.#still(one); one.dent && (one.dent.t = 0); const go = one.after; one.after = null; go?.(); }
        if (left < 1e-4) continue;
      }
      this.step(one.who, left);
      if (one.dent) { one.dent.t += left; const e = one.dent.t > 0.25 ? 0 : exp(-16 * one.dent.t) * cos(one.dent.t * 30); one.who.motion.dent(one.dent.part, one.dent.way, e > 0 ? e : 0); if (!e) one.dent = null; }
    }
    for (const one of this.people) { one.who.object.updateWorldMatrix(true, true); one.hurt.follow(); }
    for (const one of this.people) if (one.stop <= 0) this.#touch(one);
    this.#apart(dt);
  }
  #still(one) { one.who.object.children[0].position.set(0, 0, 0); one.struck = null; }

  /** The hitbox of the blow he is giving: a ball on his knuckles or along his foot. Only while it can hurt. */
  hitbox(one) {
    const { who } = one, b = who.blow, m = who.motion; if (!b || !m.live) return null;
    const t = b.time - who.info[b.kind].hit, kick = b.kind === 'Kick', end = m.bones[(kick ? 16 : 9) + (b.left ? 0 : 4)], k = m.size * m.scale;
    const from = a0.setFromMatrixPosition(end.matrixWorld), to = b0.set(0, 0, 0);
    if (kick) to.setFromMatrixPosition(m.bones[b.left ? 17 : 21].matrixWorld); else { const c = end.children.find((o) => /Middle1$/.test(o.name)); if (c) to.setFromMatrixPosition(c.matrixWorld); else to.copy(from); from.lerp(to, 0.7); }
    return { from, to, r: (kick ? 0.055 : 0.05) * k, early: !kick && t < 0.02, open: t >= OPEN[0] && t <= OPEN[1], key: b.name + who.starts, left: b.left, kind: b.kind };
  }

  #touch(one) {
    const h = this.hitbox(one); if (!h) { one.tip = null; return; }
    if (h.key !== one.key) { one.key = h.key; one.done.clear(); one.tip = null; }
    const was = one.tip, now = one.tip = { from: h.from.clone(), to: h.to.clone() }; if (!h.open || !was) return;
    for (const other of this.people) {
      if (other === one || one.done.has(other) || other.who.state === 'down' || other.who.state === 'getUp') continue;
      let best = null;
      for (let s = 1; s <= 6 && !best; s++) { // on its way from the last frame to this one
        a0.lerpVectors(was.from, now.from, s / 6); b0.lerpVectors(was.to, now.to, s / 6);
        for (const part of other.hurt.list) { if (h.early && one.target === other && part.name !== one.part && part.part !== 'arms') continue; if (part.part === 'arms' && other.who.state !== 'free') continue; /* only arms that are held up stop a blow */ const gap = between(a0, b0, part.from, part.to, v0, v1) - h.r - part.thick; if (gap < (one.target === other ? 0.025 : 0.01) && (!best || gap < best.gap)) best = { gap, part, point: v1.clone().addScaledVector(v2.subVectors(v0, v1).normalize(), part.thick) }; }
      }
      if (best) { one.done.add(other); this.#land(one, other, best, h); }
    }
  }

  #land(one, other, { part, point }, h) {
    const style = one.style ?? 'jab', blow = BLOWS[style], { who } = one, foe = other.who, x = foe.position.x - who.position.x, z = foe.position.z - who.position.z, d = hypot(x, z) || 1;
    const guarded = part.part === 'arms' && foe.motion.ready, soft = guarded ? 0.45 : 1, way = new THREE.Vector3(x / d, 0, z / d);
    if (style === 'hook' || style === 'round') way.addScaledVector(v0.set(z / d, 0, -x / d), h.left ? -0.7 : 0.7).normalize(); // from the side
    const push = way.clone().multiplyScalar(blow.force * soft); push.y = blow.lift ? blow.force * blow.lift : 0.25;
    const where = part.part === 'arms' ? 'chest' : part.part === 'hips' ? 'belly' : part.part;
    one.stop = other.stop = blow.stop * soft; other.struck = way.clone().applyAxisAngle(THREE.Object3D.DEFAULT_UP, -foe.heading);
    other.dent = { part: where, way: way.clone(), t: 0 }; foe.motion.dent(where, way, soft);
    other.health = max(0, other.health - blow.force * soft * 0.035);
    const event = { type: 'hit', by: who, who: foe, part: part.part, name: part.name, point, blow: style, force: blow.force * soft, guarded, down: false };
    this.dispatchEvent(event); // `down` may be set by whoever listens: he falls
    other.after = () => { // when time goes on
      const m = foe.motion; m.taken = { blow: push, part: where };
      const to = new THREE.Vector3().copy(foe.position).addScaledVector(v0.set(x / d, 0, z / d), blow.back * soft); foe.queued = null;
      if (event.down) { if (foe.state === 'free' || foe.state === 'action') foe.fall(); } else if (guarded || !foe.hit()) { m.push(push, { at: where }); m.taken = null; }
      m.warp({ position: to, heading: atan2(-x, -z), seconds: 0.26, firm: true });
    };
  }

  /** Two bodies never stand in one another. */
  #apart() {
    for (let i = 0; i < this.people.length; i++) for (let j = i + 1; j < this.people.length; j++) {
      const a = this.people[i].who, b = this.people[j].who; if (a.state === 'down' || b.state === 'down' || Math.abs(a.position.y - b.position.y) > 1.2) continue;
      const x = b.position.x - a.position.x, z = b.position.z - a.position.z, d = hypot(x, z), least = 0.25 * (a.motion.size + b.motion.size); if (d >= least) continue;
      const k = d > 1e-4 ? (least - d) / d / 2 : 0, free = [this.people[i], this.people[j]].map((o) => (o.stop > 0 ? 0 : 1));
      a.position.x -= x * k * free[0]; a.position.z -= z * k * free[0]; b.position.x += x * k * free[1]; b.position.z += z * k * free[1];
    }
  }
}

/** Draws every hurtbox (green, yellow for the one last hit) and the hitbox of a blow (red while it can hurt). For looking, not for playing. */
export class FightView {
  constructor(fight, scene) {
    this.fight = fight; this.root = new THREE.Group(); this.root.name = 'Hitbox'; scene.add(this.root); this.parts = new Map();
    this.mats = Object.fromEntries([['hurt', '#37d67a'], ['hit', '#ff3b30'], ['idle', '#ff9f43'], ['last', '#ffe14d']].map(([n, color]) => [n, new THREE.MeshBasicMaterial({ color, transparent: true, opacity: n === 'hurt' ? 0.22 : 0.55, depthWrite: false, depthTest: false })]));
    fight.addEventListener('hit', this.heard = (e) => { this.last = { who: e.who, name: e.name, t: performance.now() }; });
  }
  #put(key, from, to, r, mat) {
    let g = this.parts.get(key); if (!g) { g = new THREE.Mesh(new THREE.CapsuleGeometry(1, 1, 5, 12), mat); g.renderOrder = 9; this.parts.set(key, g); this.root.add(g); }
    const at = g.geometry.attributes.position, own = g.own ??= at.array.slice(), l = from.distanceTo(to); // one shape, its two caps moved apart
    for (let i = 0; i < at.count; i++) { const y = own[i * 3 + 1]; at.setXYZ(i, own[i * 3] * r, y > 0 ? (y - 0.5) * r + l / 2 : (y + 0.5) * r - l / 2, own[i * 3 + 2] * r); } at.needsUpdate = true; g.frustumCulled = false;
    g.position.lerpVectors(from, to, 0.5); g.quaternion.setFromUnitVectors(THREE.Object3D.DEFAULT_UP, l > 1e-5 ? v0.subVectors(to, from).normalize() : THREE.Object3D.DEFAULT_UP); g.material = mat; g.visible = true;
  }
  update() {
    for (const g of this.parts.values()) g.visible = false;
    for (const one of this.fight.people) {
      for (const h of one.hurt.list) this.#put(one.who.object.uuid + h.name, h.from, h.to, h.thick, this.last?.who === one.who && this.last.name === h.name && performance.now() - this.last.t < 350 ? this.mats.last : this.mats.hurt);
      const b = this.fight.hitbox(one); if (b) this.#put(`${one.who.object.uuid}blow`, b.from, b.to, b.r, b.open ? this.mats.hit : this.mats.idle);
    }
  }
  dispose() { this.fight.removeEventListener('hit', this.heard); this.root.removeFromParent(); for (const g of this.parts.values()) g.geometry.dispose(); for (const n in this.mats) this.mats[n].dispose(); }
}

/** Point of a line piece nearest to p. */
function nearest(a, b, p, out) { const x = b.x - a.x, y = b.y - a.y, z = b.z - a.z, l = x * x + y * y + z * z, t = l > 1e-9 ? clamp(((p.x - a.x) * x + (p.y - a.y) * y + (p.z - a.z) * z) / l, 0, 1) : 0; return out.set(a.x + x * t, a.y + y * t, a.z + z * t); }
/** Distance between two line pieces; p and q become the nearest points on each. */
function between(a, b, c, d, p, q) {
  const ux = b.x - a.x, uy = b.y - a.y, uz = b.z - a.z, vx = d.x - c.x, vy = d.y - c.y, vz = d.z - c.z, wx = a.x - c.x, wy = a.y - c.y, wz = a.z - c.z;
  const A = ux * ux + uy * uy + uz * uz, B = ux * vx + uy * vy + uz * vz, C = vx * vx + vy * vy + vz * vz, D = ux * wx + uy * wy + uz * wz, E = vx * wx + vy * wy + vz * wz, n = A * C - B * B;
  let s = n > 1e-9 ? clamp((B * E - C * D) / n, 0, 1) : 0; const t = C > 1e-9 ? clamp((B * s + E) / C, 0, 1) : 0; s = A > 1e-9 ? clamp((B * t - D) / A, 0, 1) : 0;
  p.set(a.x + ux * s, a.y + uy * s, a.z + uz * s); q.set(c.x + vx * t, c.y + vy * t, c.z + vz * t); return p.distanceTo(q);
}
export const shapes = { nearest, between };
