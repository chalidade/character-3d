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

/**
 * What each blow aims at, how hard it is, how long both stand still when it lands (seconds), how far it throws him back
 * (metres), which guard stops it ('high': standing, 'low': crouched, 'mid': either), and what it costs in stamina.
 */
export const BLOWS = {
  jab: { at: 'Head', force: 2.6, stop: 0.055, back: 0.16, level: 'high', cost: 0.06 }, hook: { at: 'Head', force: 3.4, stop: 0.08, back: 0.24, level: 'high', cost: 0.09 }, upper: { at: 'Head', force: 4, stop: 0.11, back: 0.34, lift: 0.7, level: 'mid', cost: 0.11 },
  front: { at: 'Spine1', force: 3.2, stop: 0.08, back: 0.42, level: 'mid', cost: 0.09 }, round: { at: 'Spine2', force: 3.8, stop: 0.1, back: 0.4, level: 'mid', cost: 0.12 }, spin: { at: 'Head', force: 5, stop: 0.13, back: 0.6, level: 'high', cost: 0.15 },
  low: { at: 'LeftLeg', force: 2.7, stop: 0.07, back: 0.2, level: 'low', cost: 0.09 },
};
/** A throw: how long he reaches, how near he must be, and the way of the other one's hips over his back: [seconds, metres ahead of him, height, degrees over]. */
const THROW = { reach: 0.26, far: 0.74, far_: 0.78, cost: 0.13, hurt: 0.15, times: [[0, -0.5, 0.93, 0], [0.16, -0.4, 0.92, 8], [0.38, -0.3, 0.93, 26], [0.54, -0.2, 1.14, 78], [0.67, 0.13, 1.24, 138], [0.78, 0.55, 0.86, 212], [0.87, 0.78, 0.14, 270]] }, DODGE = { time: 0.27, far: 0.62, cost: 0.07 }, PARRY = 0.15;
const LAG = { miss: 0.17, blocked: 0.13, tired: 0.28, end: 0.3 }; // seconds longer before he can do something else
const STRING = 4; // blows that can follow each other before he is thrown clear
const BUFFER = 0.15; // seconds that a wish is kept while he can't yet
const REACH = { jab: 0.78, hook: 0.6, upper: 0.42, front: 0.82, round: 0.78, spin: 0.68, low: 0.8 }; // how far ahead of him the wrist or the ankle is when it lands
const OPEN = [-0.07, 0.06]; // seconds around the hit in which a fist or a foot can hurt

/**
 * A fight between people with a Motion. Each blow is given in a step towards whoever is in front, and lands only where the
 * fist or the foot really touches one of his hurtboxes, followed along its whole way between two frames.
 *
 *     const fight = new Fight([hero, other]);
 *     fight.update(dt);                       // instead of hero.update(dt) and other.update(dt)
 *     fight.addEventListener('hit', ({ by, who, part, point, blow }) => …);
 *     fight.near(hero, 3) // the other one, if he is close: then hero.motion.ready puts his fists up
 *
 * What he may do goes through the fight, which knows when he can: `fight.press(hero, 'punch')`, also 'kick', 'low' and
 * 'throw', `fight.dodge(hero, ahead, aside)` and `fight.block(hero, true)`. A wish that comes a little early is kept for
 * 0.15 s. `fight.phase(hero)` tells where he is in a blow: startup, active, recovery. Brain (brain.js) plays the other one.
 */
export class Fight extends THREE.EventDispatcher {
  /** @param {import('./character.js').Character[]} people @param {{step?: (who: import('./character.js').Character, dt: number) => void}} [options] step: how to move one of them on, if `update(dt)` is not enough */
  constructor(people, { step = (who, dt) => who.update(dt) } = {}) {
    super();
    this.step = step; this.people = [];
    for (const p of people) this.add(p);
  }
  add(who) {
    const one = { who, hurt: new Hurtboxes(who), stop: 0, dent: null, tip: null, key: null, done: new Set(), health: 1, stamina: 1, rest: 0, busy: 0, guard: null, since: 9, dash: null, grab: null, held: null, wish: null, landed: null, slide: null, strung: 0, stuffed: 0, safe: 0 };
    this.people.push(one);
    who.planted = false; who.motion.onblow = (b) => this.#aim(one, b);
  }
  remove(who) {
    const i = this.people.findIndex((o) => o.who === who); if (i < 0) return;
    const one = this.people[i]; this.people.splice(i, 1); this.#still(one); who.planted = false; who.lag = 0; if (who.motion) { who.motion.guard = false; who.motion.toss = null; who.motion.flung = null; who.motion.onblow = null; who.motion.ready = false; who.motion.aim = null; if (one.dent) who.motion.dent(one.dent.part, one.dent.way, 0); }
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

  /** Where he is in a blow: { name: 'startup' | 'active' | 'recovery', left: seconds until he can move again, missed }, or null. */
  phase(who) {
    const one = this.of(who), b = who.blow; if (one?.busy > 0) return { name: 'recovery', left: one.busy, missed: true };
    if (one?.grab) return { name: 'startup', left: THROW.reach, style: 'throw' };
    if (!b) return null;
    const t = b.time - who.info[b.kind].hit, end = (b.kind === 'Kick' ? 0.23 : 0.1) + who.lag;
    return t < OPEN[0] ? { name: 'startup', hits: -t, left: end - t, style: one?.style } : t <= OPEN[1] ? { name: 'active', left: end - t, style: one?.style } : { name: 'recovery', left: Math.max(0, end - t), missed: one?.landed !== 'hit', style: one?.style };
  }
  /** Whether he can start something now. A blow that landed may be broken off for it, and so may a wind-up (a feint). */
  able(who, what = 'dodge') {
    const one = this.of(who); if (!one || one.busy > 0 || one.grab || one.held || one.stop > 0 || one.dash && one.dash.t < 0.14) return false;
    if (who.state === 'free') return true;
    const b = who.blow; if (who.state !== 'action' || !b) return false;
    const t = b.time - who.info[b.kind].hit; return t < -0.12 && what !== 'throw' || t > OPEN[1] && one.landed === 'hit' || t > OPEN[1] + who.lag + (b.kind === 'Kick' ? 0.12 : 0.05);
  }

  /** One of his wishes: 'punch', 'kick' (with a style if you like, see Character), 'low', 'throw'. */
  press(who, what, style) { const one = this.of(who); if (!one) return false; if (this.#start(one, what, style)) return true; one.wish = { what, style, left: BUFFER }; return false; }
  #start(one, what, style) {
    const { who } = one;
    if (what === 'dodge') return this.dodge(who, ...style);
    if (one.busy > 0 || one.grab || one.held || one.stop > 0 && !who.blow || one.dash && one.dash.t < 0.12 || who.motion.height > 0.05) return false;
    if (what === 'throw') return this.#reach(one);
    one.guard = null; who.motion.guard = false; if (who.motion.stance === 'crouch' && what !== 'dodge') who.motion.posture(null);
    return what === 'low' ? who.kick('low') : who[what](style);
  }

  /** Forearms up, for as long as it is on: takes blows to the head and body, or crouched (`low`) those to the legs. Raised just before the blow lands it is a parry, unless `late` is false. */
  block(who, on, low = false, late = true) {
    const one = this.of(who); if (!one) return false;
    if (!on) { if (one.guard) { one.guard = null; who.motion.guard = false; if (who.motion.stance === 'crouch') who.motion.posture(null); } return false; }
    if (!one.guard) { if (!this.able(who)) return false; who.cancel(); one.guard = { low, t: late ? 0 : PARRY }; } else if (one.guard.low !== low) { one.guard.low = low; }
    who.motion.guard = true; if (who.motion.stance !== (low ? 'crouch' : null) && who.state === 'free') who.motion.posture(low ? 'crouch' : null);
    return true;
  }

  /** A quick step past, towards or away from whoever he faces. ahead and aside: -1..1, aside to his left. Blows that were aimed at where he stood miss. */
  dodge(who, ahead, aside) {
    const one = this.of(who); if (!one || !this.able(who) || who.motion.height > 0.05) return false;
    who.cancel(); this.block(who, false); this.#pay(one, DODGE.cost);
    const foe = this.near(who, 4), d = foe ? atan2(foe.position.x - who.position.x, foe.position.z - who.position.z) : who.heading, l = hypot(ahead, aside) || 1, far = DODGE.far * who.motion.size * who.motion.scale * (one.stamina < 0.05 ? 0.6 : 1); ahead /= l; aside /= l;
    const to = new THREE.Vector3(who.position.x + (sin(d) * ahead + cos(d) * aside) * far, 0, who.position.z + (cos(d) * ahead - sin(d) * aside) * far);
    who.motion.warp({ position: to, heading: foe ? d + wrap(atan2(foe.position.x - to.x, foe.position.z - to.z) - d) : null, seconds: DODGE.time, firm: true }); who.motion.lurch(ahead, aside);
    one.dash = { t: 0, ahead, aside };
    for (const o of this.people) if (o.target === who && o.who.blow) o.locked = true; // he had aimed already
    return true;
  }

  /** Bantingan: two hands on his shoulders, then over the hip. A guard does not help against it; a step aside or a blow does. */
  #reach(one) {
    const { who } = one, foe = this.near(who, 1.7, 1.2); if (!foe || !this.able(who, 'throw') || this.of(foe).held) return false;
    who.cancel(); this.block(who, false); this.#pay(one, THROW.cost);
    const x = foe.position.x - who.position.x, z = foe.position.z - who.position.z, d = hypot(x, z) || 1, go = clamp(d - 0.5 * who.motion.size * who.motion.scale, -0.2, 0.7);
    who.motion.warp({ position: v0.set(who.position.x + x / d * go, 0, who.position.z + z / d * go), heading: atan2(x, z), seconds: THROW.reach, firm: true }); who.motion.lurch(1, 0);
    one.grab = { foe, t: 0, caught: false }; return true;
  }
  #throwing(one, dt) {
    const { who, grab } = one, { foe } = grab, other = this.of(foe), m = who.motion; grab.t += dt;
    const let_ = () => { one.grab = null; m.toss = null; m.hand('Left', null); m.hand('Right', null); if (other?.held === one) other.held = null; };
    if (!other || who.state !== 'free') { let_(); return; }
    if (grab.caught) { this.#over(one, other, let_); return; }
    const x = foe.position.x - who.position.x, z = foe.position.z - who.position.z, d = hypot(x, z) || 1;
    ['Left', 'Right'].forEach((n, i) => m.hand(n, v0.setFromMatrixPosition(foe.motion.bones[i ? 7 : 11].matrixWorld).addScaledVector(v1.set(-x / d, 0, -z / d), 0.07).setY(v0.y - 0.03), v2.set(-x / d, 0, -z / d)));
    if (!grab.caught) {
      if (grab.t < THROW.reach) return;
      const slipped = other.dash && other.dash.t < 0.3, off = Math.abs(wrap(atan2(x, z) - who.heading)) > 0.9;
      if (d > THROW.far * m.size * m.scale || off || slipped || foe.state !== 'free' && !foe.blow || foe.motion.height > 0.05 || other.busy > 0 && other.held) { let_(); one.busy = 0.42; one.landed = 'miss'; this.dispatchEvent({ type: 'miss', by: who, blow: 'throw' }); return; }
      if (other.grab || other.wish?.what === 'throw') { // both had the same idea: they push each other off
        let_(); if (other.grab) { other.grab = null; foe.motion.hand('Left', null); foe.motion.hand('Right', null); } other.wish = null; this.#shove(one, -0.35, x / d, z / d); this.#shove(other, 0.35, x / d, z / d); one.busy = other.busy = 0.25; this.dispatchEvent({ type: 'escape', by: foe, who }); return;
      }
      foe.cancel(); this.block(foe, false); foe.move(0, 0); grab.caught = true; grab.t = 0; other.held = one; other.wish = null; m.goal = foe.motion.goal = null; foe.motion.posture(null);
      Object.assign(grab, { x: -x / d, z: -z / d, far: d, turn: who.heading, from: foe.position.clone(), face: foe.heading, hips: new THREE.Vector3().setFromMatrixPosition(foe.motion.bones[0].matrixWorld) });
      foe.motion.flung = { over: 0, kick: 0, at: grab.hips.clone() }; foe.motion.airborne = true; foe.fall(); foe.actions.Fall.time = foe.info.Fall.duration - 0.01; // limp from here on; the hips go where he takes them
      return;
    }
  }
  /** Over the shoulder: he turns his back to him, gets under him, and bends. The other one goes up, over and down on his back on the far side. */
  #over(one, other, let_) {
    const { who, grab: g } = one, { foe } = g, m = who.motion, f = foe.motion, k = m.size * m.scale, t = g.t, T = THROW.times, ahead = v1.set(g.x, 0, g.z).clone();
    const q = soft((t - 0.06) / 0.32); who.heading = g.turn + wrap(atan2(g.x, g.z) + Math.PI - g.turn) * soft(t / 0.1) + Math.PI * q;
    m.toss = { sink: hump_(t, 0.06, 0.34, 0.66), bend: t < 0.84 ? soft((t - 0.22) / 0.34) : 1 - soft((t - 0.98) / 0.3) };
    if (!g.down) {
      const way = curve(T, t), lie = f.lie.p, end = THROW.far_ * k; // along, height, over
      const along = way[0] + (-g.far - way[0] * k) / k * (1 - soft(t / 0.3)), high = way[1] * k + (g.hips.y - who.position.y - way[1] * k) * (1 - soft(t / 0.16)), low = lie.y * f.scale, y = who.position.y + high + (low - T.at(-1)[2] * k) * soft((t - 0.7) / 0.18);
      const aside = 0.11 * hump_(t, 0.16, 0.6, 0.86) * k; f.flung.at.set(who.position.x + ahead.x * along * k - ahead.z * aside, y, who.position.z + ahead.z * along * k + ahead.x * aside); // past his right ear
      f.flung.over = way[2] / 270; f.flung.kick = hump_(t, 0.34, 0.6, 0.86);
      const head = atan2(g.x, g.z); foe.heading = g.face + wrap(head - g.face) * soft(t / 0.12);
      const s = soft(t / T.at(-1)[0]), lx = (sin(head) * lie.z + cos(head) * lie.x) * f.scale, lz = (cos(head) * lie.z - sin(head) * lie.x) * f.scale; // where he will be when he lies there
      foe.position.x = g.from.x + (who.position.x + ahead.x * end - lx - g.from.x) * s; foe.position.z = g.from.z + (who.position.z + ahead.z * end - lz - g.from.z) * s;
      // his right arm over the shoulder, both hands on it
      const chest = v0.setFromMatrixPosition(m.bones[11].matrixWorld), hx = sin(who.heading), hz = cos(who.heading);
      if (t > 0.14 && t < 0.84) f.hand('Right', v2.set(chest.x + hx * 0.24 * k, chest.y - 0.1 * k, chest.z + hz * 0.24 * k)); else f.hand('Right', null);
      const grip = (n, bone, part) => { const a = a0.setFromMatrixPosition(f.bones[bone].matrixWorld), b = b0.setFromMatrixPosition(f.bones[bone + 1].matrixWorld); m.hand(n, v2.lerpVectors(a, b, part)); };
      grip('Right', 11, t < 0.14 ? 0.3 : 0.85); grip('Left', t < 0.14 ? 7 : 12, t < 0.14 ? 0.3 : 0.75);
      if (t < T.at(-1)[0]) return;
      g.down = true; f.flung = null; f.airborne = false; f.hand('Right', null); other.held = null; // flat on his back
      other.health = max(0, other.health - THROW.hurt); other.strung = 0; other.safe = 0.8; one.landed = 'hit'; one.stop = other.stop = 0.09; other.struck = null; f.push(v0.set(ahead.x * 0.5, 0.9, ahead.z * 0.5), { at: 'chest' });
      this.dispatchEvent({ type: 'hit', by: who, who: foe, part: 'chest', name: 'Spine2', point: new THREE.Vector3(f.flung?.at.x ?? who.position.x + ahead.x * end, who.position.y + 0.12 * k, who.position.z + ahead.z * end), blow: 'throw', level: 'throw', force: 4.5, guarded: false, parried: false, counter: false, down: true });
    }
    if (t > T.at(-1)[0] + 0.14) { m.hand('Left', null); m.hand('Right', null); }
    if (t > 1.2) { let_(); one.busy = 0.05; }
  }
  #shove(one, far, x, z) { one.who.motion.warp({ position: v0.set(one.who.position.x + x * far, 0, one.who.position.z + z * far), seconds: 0.24, firm: true }); }
  #pay(one, much) { one.stamina = max(0, one.stamina - much); one.rest = 0.45; }

  /** At the start of a blow: turn to him, and step so far that fist or foot will just reach him (root motion). */
  #aim(one, b) {
    const { who } = one, style = b.style ?? (b.kind === 'Kick' ? 'front' : 'jab'), foe = this.near(who, 1.9, 2.2), m = who.motion;
    who.lag = one.stamina < 0.04 ? LAG.tired : 0; one.weak = one.stamina < 0.04; this.#pay(one, BLOWS[style].cost); one.landed = null; one.locked = false; one.judged = false;
    one.style = style; one.done.clear(); one.target = null; one.tip = null; if (!foe || who.state !== 'action') return;
    one.target = foe; one.part = BLOWS[style].at; if (style === 'low') { const [l, r] = ['LeftLeg', 'RightLeg'].map((n) => this.of(foe).hurt.surface(n, who.position, new THREE.Vector3()).distanceTo(who.position)); one.part = l < r ? 'LeftLeg' : 'RightLeg'; }
    const d = atan2(foe.position.x - who.position.x, foe.position.z - who.position.z);
    m.warp({ position: this.#place(one, new THREE.Vector3()), heading: style === 'spin' ? null : d, seconds: max(who.info[b.kind].hit - b.time, 0.08) * 0.92, firm: true });
    if (style === 'spin') who.heading = d;
  }
  /** Where he has to stand so that this blow just reaches. */
  #place(one, out) {
    const { who, target: foe, style } = one, m = who.motion, k = m.size * m.scale, at = this.of(foe).hurt.follow().surface(one.part, v0.copy(who.position).setY(who.position.y + 1.3 * k), v1);
    const x = foe.position.x - who.position.x, z = foe.position.z - who.position.z, d = hypot(x, z) || 1, far = (at.x - who.position.x) * x / d + (at.z - who.position.z) * z / d;
    const go = clamp(far - (REACH[style] + 0.08) * k, -0.3, 1.05);
    return out.set(who.position.x + x / d * go, 0, who.position.z + z / d * go);
  }

  update(dt) {
    dt = min(dt, 0.1);
    const n = this.people.some((o) => o.who.blow || o.who.queued || o.grab) ? Math.max(1, Math.round(dt * 60)) : 1; // a slow computer sees fewer pictures, but every blow lands the same
    for (let i = 0; i < n; i++) this.#tick(dt / n);
  }
  #tick(dt) {
    for (const one of this.people) {
      const { who } = one, m = who.motion; if (one.stop > 0) continue;
      this.#live(one, dt);
      who.planted = Boolean(this.near(who, 1.9, 2.2)) && who.state !== 'free' || Boolean(this.near(who, 1.6, 1.3));
      if (one.locked) { /* it goes where he was */ } else if (one.target && who.blow) m.aim = this.of(one.target) ? this.of(one.target).hurt.surface(one.part, v0.setFromMatrixPosition(m.bones[who.blow.kind === 'Kick' ? 14 : 3].matrixWorld), m.aim ?? new THREE.Vector3()) : null; else m.aim = null;
      if (m.aim && !one.locked && m.goal?.firm && who.blow.time < who.info[who.blow.kind].hit) this.#place(one, m.goal.position); // he may have moved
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
    for (const one of this.people) if (one.slide) this.#corner(one, dt);
    this.#apart(dt);
  }
  /** Time that passes for one of them: getting his breath back, guard, steps, throws, and wishes that had to wait. */
  #live(one, dt) {
    const { who } = one, b = who.blow;
    one.safe = max(0, one.safe - dt); one.busy = max(0, one.busy - dt); one.rest = max(0, one.rest - dt); one.since += dt; if (one.since > 0.75 || one.guard) one.strung = 0;
    if (!one.rest && !b) one.stamina = min(1, one.stamina + dt * (one.guard ? 0.12 : 0.3));
    if (one.dash && (one.dash.t += dt) > 0.4) one.dash = null;
    if (one.guard) { one.guard.t += dt; if (who.state !== 'free') this.block(who, false); }
    if (one.grab) this.#throwing(one, dt);
    if (b && !one.judged && b.time - who.info[b.kind].hit > OPEN[1]) { one.judged = true; if (one.weak) { who.queued = null; one.wish = null; } // out of breath: one blow at a time
      if (!one.landed) { one.landed = 'miss'; if (one.target) who.lag = max(who.lag, LAG.miss); this.dispatchEvent({ type: 'miss', by: who, blow: one.style }); } }
    if (!b) { one.locked = false; if (!who.queued) who.lag = 0; }
    if (one.wish && ((one.wish.left -= dt) < 0 || this.#start(one, one.wish.what, one.wish.style))) one.wish = null;
  }
  /** With his back against something he can't give way: then the other one has to. */
  #corner(one, dt) {
    const s = one.slide; if ((s.t -= dt) > 0) return; one.slide = null;
    const went = (one.who.position.x - s.x) * s.way.x + (one.who.position.z - s.z) * s.way.z; if (went > s.far * 0.55 || s.by.who.blow || s.by.grab || s.by.dash || s.by.who.state !== 'free') return;
    this.#shove(s.by, -(s.far - went), s.way.x, s.way.z);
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
      if (other === one || one.done.has(other) || other.safe > 0 || other.who.state === 'down' || other.who.state === 'getUp') continue;
      let best = null;
      for (let s = 1; s <= 6 && !best; s++) { // on its way from the last frame to this one
        a0.lerpVectors(was.from, now.from, s / 6); b0.lerpVectors(was.to, now.to, s / 6);
        for (const part of other.hurt.list) { if (h.early && one.target === other && part.name !== one.part && part.part !== 'arms') continue; if (part.part === 'arms' && (other.who.state !== 'free' || one.style === 'low')) continue; /* only arms that are held up stop a blow */ const gap = between(a0, b0, part.from, part.to, v0, v1) - h.r - part.thick; if (gap < (one.target === other ? 0.025 : 0.01) && (!best || gap < best.gap)) best = { gap, part, point: v1.clone().addScaledVector(v2.subVectors(v0, v1).normalize(), part.thick) }; }
      }
      if (best) { one.done.add(other); this.#land(one, other, best, h); }
    }
  }

  #land(one, other, { part, point }, h) {
    const style = one.style ?? 'jab', blow = BLOWS[style], { who } = one, foe = other.who, x = foe.position.x - who.position.x, z = foe.position.z - who.position.z, d = hypot(x, z) || 1;
    const faces = Math.abs(wrap(atan2(-x, -z) - foe.heading)) < 1.3, held = other.guard && faces && (blow.level === 'mid' || (blow.level === 'low') === other.guard.low), parried = held && other.guard.t < PARRY;
    const guarded = held || part.part === 'arms' && foe.motion.ready, was = this.phase(foe), counter = !guarded && was?.name === 'startup', soft = (held ? 0.3 : guarded ? 0.45 : counter ? 1.25 : was?.name === 'recovery' ? 1.1 : 1) * (one.weak ? 0.45 : 1), way = new THREE.Vector3(x / d, 0, z / d);
    if (style === 'hook' || style === 'round' || style === 'low') way.addScaledVector(v0.set(z / d, 0, -x / d), h.left ? -0.7 : 0.7).normalize(); // from the side
    const push = way.clone().multiplyScalar(blow.force * soft); push.y = blow.lift && !held ? blow.force * blow.lift : 0.25;
    const where = part.part === 'arms' ? 'chest' : part.part === 'hips' ? 'belly' : part.part;
    one.stop = other.stop = parried ? 0.13 : max(0.05, blow.stop * (guarded ? 0.6 : counter ? 1.2 : 1)); other.struck = way.clone().applyAxisAngle(THREE.Object3D.DEFAULT_UP, -foe.heading);
    other.dent = { part: where, way: way.clone(), t: 0 }; foe.motion.dent(where, way, guarded ? 0.4 : 1);
    if (!guarded) other.strung++; const ends = other.strung >= STRING; // no endless combos: each further blow does less, and the last one throws him out of reach
    if (!parried) other.health = max(0, other.health - blow.force * (held ? 0.08 : soft * 0.86 ** max(0, other.strung - 1)) * 0.027);
    let broken = false; if (held && !parried) { this.#pay(other, blow.force * 0.03); broken = other.stamina <= 0; } // a guard costs breath, and without any it breaks
    one.landed = parried ? 'parried' : held ? 'blocked' : guarded ? 'touched' : 'hit'; who.lag = max(who.lag, parried ? 0.5 : held ? LAG.blocked : ends ? LAG.end : 0); if (ends) { other.strung = 0; who.queued = null; } other.since = one.since = 0; one.stuffed = held ? one.stuffed + 1 : 0; if (one.stuffed > 1) { who.queued = null; one.wish = null; who.lag = max(who.lag, LAG.end); one.stuffed = 0; } // hammering on a guard gets him nowhere
    if (other.grab) { other.grab = null; foe.motion.toss = null; foe.motion.hand('Left', null); foe.motion.hand('Right', null); } if (other.held && !other.held.grab) other.held = null;
    const event = { type: 'hit', by: who, who: foe, part: part.part, name: part.name, point, blow: style, level: blow.level, force: blow.force * soft, guarded, parried, counter, broken, down: ends && /^(upper|round|spin)$/.test(style) };
    if (ends) other.safe = 0.95; // time to get himself together
    this.dispatchEvent(event); // `down` may be set by whoever listens: he falls
    if (parried) { one.after = () => { who.cancel(); one.busy = 0.5; who.motion.push(way.clone().multiplyScalar(-2), { at: 'chest' }); this.#shove(one, -0.22, x / d, z / d); }; foe.motion.lurch(0.8, 0); return; } // the blow is beaten aside: now he is open
    if (held) one.after = () => { if (!who.queued) this.#shove(one, -0.16, x / d, z / d); };
    other.after = () => { // when time goes on
      const m = foe.motion; m.taken = { blow: push, part: where }; if (broken) { this.block(foe, false); other.busy = 0.6; }
      const back = held ? blow.back * 0.7 : blow.back * soft + (ends ? 0.55 : 0), to = new THREE.Vector3().copy(foe.position).addScaledVector(v0.set(x / d, 0, z / d), back); foe.queued = null; if (!held) this.block(foe, false);
      if (event.down) { if (foe.state === 'free' || foe.state === 'action') foe.fall(); } else if (held && !broken || guarded && !broken || !foe.hit()) { m.push(push, { at: where }); m.taken = null; }
      m.warp({ position: to, heading: atan2(-x, -z), seconds: 0.26, firm: true });
      other.slide = { t: 0.28, x: foe.position.x, z: foe.position.z, way: { x: x / d, z: z / d }, far: back, by: one };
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

const soft = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); }, hump_ = (t, a, b, c) => soft((t - a) / (b - a)) * (1 - soft((t - b) / (c - b)));
/** A smooth way through points [time, ...values]. */
function curve(points, t) {
  let i = 0; while (i < points.length - 2 && t > points[i + 1][0]) i++;
  const [a, b, c, d] = [points[max(0, i - 1)], points[i], points[i + 1], points[min(points.length - 1, i + 2)]], l = c[0] - b[0], x = clamp((t - b[0]) / l, 0, 1), slope = (p, q, n) => (q === p ? 0 : (q[n] - p[n]) / (q[0] - p[0]));
  return b.slice(1).map((_, n) => { n++; const u = slope(a, c, n) * l, v = slope(b, d, n) * l, y = c[n] - b[n]; return b[n] + u * x + (3 * y - 2 * u - v) * x * x + (u + v - 2 * y) * x * x * x; });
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
