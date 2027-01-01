import * as THREE from 'three';

const { min, max, hypot, sin, cos, atan2, exp, abs } = Math, clamp = THREE.MathUtils.clamp, wrap = (a) => atan2(sin(a), cos(a));

/**
 * How good he is. react: seconds before he answers something sudden; wrong: how often he guesses the wrong height;
 * answer: how often he answers at all; punish: how often he makes use of a miss; drop: how often a combo slips away at
 * each next blow; air: how often he meets a jump; parry: how often a guard is timed so well that it beats the blow aside; rest: seconds to breathe after a string.
 */
export const LEVELS = {
  mudah: { react: [0.35, 0.5], wrong: 0.4, answer: 0.4, punish: 0.25, drop: 0.4, air: 0.15, rest: [0.6, 1.1], tempo: 1.5, parry: 0.03 },
  sedang: { react: [0.18, 0.3], wrong: 0.27, answer: 0.68, punish: 0.55, drop: 0.18, air: 0.4, rest: [0.3, 0.6], tempo: 1, parry: 0.12 },
  sulit: { react: [0.15, 0.22], wrong: 0.2, answer: 0.85, punish: 0.85, drop: 0.05, air: 0.75, rest: [0.3, 0.45], tempo: 0.75, parry: 0.3 },
};
/** near: the distance he likes, in metres; push: how eager he is to go in; tired: below this stamina he backs off. The rest are weights of what he starts with. */
export const STYLES = {
  rushdown: { near: 1.45, push: 0.85, tired: 0.35, plans: { quick: 3, heavy: 1.2, low: 1.4, throw: 1, trap: 1.4, feint: 0.9, kick: 0.8 } },
  seimbang: { near: 1.75, push: 0.55, tired: 0.3, plans: { quick: 2, heavy: 1, low: 1, throw: 0.7, trap: 0.7, feint: 1, kick: 1.4 } },
  'jaga jarak': { near: 2.25, push: 0.3, tired: 0.3, plans: { quick: 0.6, heavy: 0.4, low: 1.3, throw: 0.3, trap: 0.3, feint: 1.2, kick: 2.6 } },
};
/** Strings of blows; after each one he looks whether it landed before he goes on. */
const STRINGS = {
  quick: [['jab', 'cross'], ['jab', 'cross', 'hook'], ['jab', 'jab', 'low'], ['cross', 'hook', 'upper']], heavy: [['hook', 'upper'], ['round'], ['cross', 'spin']],
  low: [['low'], ['low', 'cross'], ['jab', 'low', 'hook']], kick: [['front'], ['front', 'round'], ['round']], punish: [['cross', 'hook', 'upper'], ['jab', 'cross', 'round'], ['hook', 'low']],
};
const KICKS = new Set(['front', 'round', 'spin', 'low']), HEIGHT = { jab: 'high', cross: 'high', hook: 'high', spin: 'high', upper: 'mid', front: 'mid', round: 'mid', low: 'low', throw: 'throw' };

/**
 * Plays one of the people in a Fight, so that it looks like a person and can be beaten. He sees things late, guesses
 * wrong now and then, keeps his distance, comes in at an angle, feints, looks whether a blow landed before he goes on,
 * gets out again to breathe, and slowly learns what the other one repeats.
 *
 *     const brain = new Brain(fight, foe, { style: 'rushdown', level: 'sedang' });
 *     brain.update(dt); fight.update(dt); // in this order
 */
export class Brain {
  /** @param {import('./fight.js').Fight} fight @param {import('./character.js').Character} who @param {{style?: keyof STYLES, level?: keyof LEVELS, random?: () => number}} [options] */
  constructor(fight, who, { style = 'rushdown', level = 'sedang', random = Math.random } = {}) {
    Object.assign(this, { fight, who, random, style, level });
    this.on = true; this.reset();
    fight.addEventListener('hit', this.heard = (e) => this.#felt(e));
  }
  dispose() { this.fight.removeEventListener('hit', this.heard); }
  /** What he has learnt goes, for a new opponent. */
  forget() { this.seen = []; }
  reset() {
    /** neutral, attack, defend, retreat or far: for a HUD, and for looking. */
    this.mode = 'neutral'; this.clock = 0; this.plan = null; this.at = 0; this.wait = 0.8; this.move = { ahead: 0, aside: 0, left: 0 }; this.go = { ahead: 0, aside: 0 }; this.pending = null; this.cover = 0; this.side = this.random() < 0.5 ? 1 : -1; this.past = []; this.noticed = null; this.breath = 0; this.heat = 0; this.seen ??= [];
  }

  #between([a, b]) { return a + (b - a) * this.random(); }
  #chance(p) { return this.random() < p; }
  #pick(weights) { let n = 0; for (const k in weights) n += max(0, weights[k]); n *= this.random(); for (const k in weights) { n -= max(0, weights[k]); if (n <= 0) return k; } return Object.keys(weights)[0]; }

  /** How much of what the other one did lately was this height: 0..1, once there is enough to go by. */
  habit(height) { return this.seen.length < 4 ? 0 : this.seen.filter((h) => h === height).length / this.seen.length; }

  #felt(e) {
    if (e.who === this.who) { // it hurt: whatever he had in mind is gone
      if (!e.guarded) { this.plan = null; this.wait = 0.15 + 0.3 * this.random(); this.#walk(-1, this.side * 0.5, 0.35); if (this.#chance(LEVELS[this.level].answer)) this.stung = { guard: this.#chance(0.75) }; return; }
      this.cover = max(this.cover, 0.4); this.back = { t: e.parried ? 0.02 : this.#between(LEVELS[this.level].react) * 0.7, sure: e.parried }; // after a good guard it is his turn
    } else if (e.by === this.who && this.plan) this.plan.felt = e.parried ? 'parried' : e.guarded ? 'blocked' : 'hit';
  }

  update(dt) {
    const { who, fight } = this, one = fight.of(who); if (!one || !this.on) return;
    this.clock += dt; const foe = fight.near(who, 30), skill = LEVELS[this.level], taste = STYLES[this.style];
    if (!foe || who.state === 'down' || who.state === 'getUp') { this.plan = null; this.pending = null; this.mode = 'neutral'; who.move(0, 0); if (one.guard) fight.block(who, false); this.wait = max(this.wait, 0.5); if (!foe) this.#travel(dt, null); return; }
    const other = fight.of(foe), x = foe.position.x - who.position.x, z = foe.position.z - who.position.z, d = hypot(x, z) / (who.motion.size * who.motion.scale), phase = fight.phase(foe);
    this.#watch(dt, foe, other, d, phase, skill);
    this.heat *= exp(-dt / 2.2); // how much he is under fire
    this.wait = max(0, this.wait - dt); this.breath = max(0, this.breath - dt);
    if (this.cover > 0) { this.cover -= dt; this.mode = 'defend'; if (!fight.block(who, this.cover > 0, this.low, false) && this.cover > 0.1 && !fight.able(who)) this.cover = 0; }
    if (this.back && (phase === null || phase.name === 'recovery' || this.back.sure) && (this.back.t -= dt) < 0) { // his turn: a short answer, or out of reach
      const { sure } = this.back; this.back = null; this.cover = 0; fight.block(who, false);
      if (d < 1.9 && one.stamina > 0.15 && this.#chance(sure ? 0.95 : skill.punish * 0.9)) this.#begin('punish'); else if (this.#chance(0.6)) fight.dodge(who, -0.5, this.#turn()); else this.wait = 0.2;
    }
    if (this.stung && who.state === 'free' && fight.able(who)) { const { guard } = this.stung; this.stung = null; if (guard) { this.low = this.habit('low') > 0.5; this.cover = 0.5 + 0.4 * this.random(); } else fight.dodge(who, -0.8, this.#turn()); } // out of it as soon as he can
    if (this.plan) { this.mode = 'attack'; this.#attack(dt, one, foe, other, d, skill); } else if (!(this.cover > 0)) this.#neutral(one, foe, other, d, phase, skill, taste);
    this.#travel(dt, { x, z, d, foe });
  }

  /** What the other one does reaches him a moment later. */
  #watch(dt, foe, other, d, phase, skill) {
    const what = phase?.name === 'startup' ? `${phase.style}${foe.starts}${other.grab ? 'g' : ''}` : foe.current === 'Jump' && foe.state === 'action' ? `jump${foe.starts}` : phase?.missed && phase.left > 0.06 ? `miss${foe.starts}` : null;
    if (what && what !== this.noticed) {
      this.noticed = what; const style = phase?.style, kind = what.startsWith('jump') ? 'jump' : what.startsWith('miss') ? 'miss' : 'blow', height = HEIGHT[style];
      const known = kind === 'blow' ? this.habit(height) : 0; // the same thing again and again: he sees it coming
      if (kind === 'blow') { this.heat++; this.seen.push(height); if (this.seen.length > 8) this.seen.shift(); }
      this.pending = { kind, style, height, known, t: this.#between(skill.react) * (known > 0.6 ? 0.65 : 1) };
    }
    const p = this.pending; if (!p || (p.t -= dt) > 0) return; this.pending = null;
    const { who, fight } = this, one = fight.of(who), busy = this.plan && who.blow && !fight.able(who);
    if (p.kind === 'miss') { if (d < 2 && !this.plan && one.stamina > 0.12 && this.#chance(skill.punish)) this.#begin('punish'); return; }
    if (p.kind === 'jump') { if (d < 1.9 && !busy && this.#chance(skill.air)) { this.#begin('air'); } else if (d < 1.6 && !busy) fight.dodge(who, -1, this.#turn() * 0.4); return; }
    if (d > 2.1 || busy || !fight.able(who)) return;
    if (this.cover > 0) { this.cover = max(this.cover, 0.4); return; } // his arms are up already
    if (!this.#chance(min(0.96, skill.answer + 0.3 * max(0, p.known - 0.45)))) return; // too late, or not looking
    const wrong = this.#chance(skill.wrong * (p.known > 0.6 ? 0.35 : 1)), seen = wrong ? (p.height === 'low' ? 'high' : this.#chance(0.7) ? 'low' : 'high') : p.height, tired = one.stamina < STYLES[this.style].tired;
    this.plan = null;
    if (seen === 'throw') { this.#pick({ off: 0.6, hit: 0.25, grab: 0.15 }) === 'off' ? fight.dodge(who, -1, this.#turn() * 0.5) : this.#begin('quick'); return; }
    const act = this.#pick({ block: 0.65 - (tired ? 0.25 : 0), step: 0.25 + (tired ? 0.2 : 0) + 0.3 * max(0, p.known - 0.5), hit: 0.1 * (tired ? 0.3 : 1) });
    if (act === 'step') { fight.dodge(who, this.style === 'rushdown' ? 0.35 : -0.35, this.#turn()); if (this.#chance(skill.punish)) this.back = { t: 0.22 + 0.1 * this.random() }; } else if (act === 'hit') this.#begin('quick'); else { this.low = seen === 'low'; this.cover = 0.45 + 0.35 * this.random(); this.mode = 'defend'; fight.block(who, true, this.low, this.#chance(skill.parry + (p.known > 0.6 ? 0.2 : 0))); }
  }
  /** To which side: mostly the same way round for a while, now and then the other. */
  #turn() { if (this.#chance(0.3)) this.side *= -1; return this.side; }

  /** Nobody hits: keep the distance, circle, test him, go in at an angle, or just look. */
  #neutral(one, foe, other, d, phase, skill, taste) {
    const { who, fight } = this, tired = one.stamina < taste.tired, hurt = one.health < 0.28, near = taste.near + (tired ? 0.9 : 0) + (hurt ? 0.35 : 0) + (this.breath > 0 ? 0.7 : 0);
    this.mode = d > 3.6 ? 'far' : tired || this.breath > 0 ? 'retreat' : 'neutral';
    if (foe.state === 'getUp') { if (d < 1.7) this.#walk(-0.7, this.side * 0.4, 0.3); return; }
    if (this.move.left > 0) return;
    if (d > 3.6) { this.#walk(1, this.side * 0.45, 0.5 + 0.4 * this.random()); if (this.#chance(0.4)) this.side *= -1; return; } // never in a straight line
    if (this.wait <= 0 && !tired && this.breath <= 0) {
      const open = other.busy > 0 || phase?.missed || other.stamina < 0.06 && this.#chance(skill.punish), go = taste.push * (hurt ? 0.5 : 1) * (one.stamina * 0.5 + 0.6) / skill.tempo;
      if (d < 2.15 && (open || this.#chance(go * 0.9 * (this.heat > 2 && phase ? 0.3 : 1)))) { this.#begin(this.#choose(taste, other, d)); return; }
      if (d < 3.2 && d > near && this.#chance(go * 0.85)) { fight.dodge(who, 1, this.#turn() * (0.5 + 0.5 * this.random())); this.wait = 0.08 + 0.2 * this.random(); if (this.#chance(0.3)) this.cover = 0.3; return; } // in, past his shoulder; sometimes that was the bait
    }
    const off = d - near, act = this.#pick({ circle: 2.4, still: 0.9 * skill.tempo, in: off > 0.1 ? 1.6 : 0.3, out: off < -0.15 ? 2.2 : 0.3, bait: tired ? 0 : 0.5, step: one.stamina > 0.5 && d < 2.4 ? 0.5 : 0, guard: (tired || hurt ? 0.9 : 0.15) + (d < 2.1 ? 9 * max(0, this.heat - 0.8) * skill.answer ** 2 : 0) });
    if (act === 'circle') this.#walk(clamp(off, -0.6, 0.6), this.#turn(), 0.35 + 0.6 * this.random());
    else if (act === 'still') this.#walk(0, 0, 0.12 + 0.25 * this.random()); // thinking
    else if (act === 'in') this.#walk(0.9, this.side * 0.6, 0.18 + 0.2 * this.random());
    else if (act === 'out') this.#walk(-1, this.side * 0.4, 0.2 + 0.25 * this.random());
    else if (act === 'bait') { this.#walk(1, this.side * 0.3, 0.16); this.then = [-1, this.side * 0.6, 0.28]; } // half a step into reach, and out again
    else if (act === 'step') { fight.dodge(who, clamp(off, -1, 0.5) * 0.6, this.#turn()); this.#walk(0, 0, 0.1); } else { this.low = this.#chance(this.heat > 1 ? this.habit('low') : 0.3); this.cover = 0.3 + (this.heat > 1 ? 1 : 0.4) * this.random(); this.#walk(-0.3, this.side * 0.5, this.cover); }
  }

  #choose(taste, other, d) {
    const w = { ...taste.plans }; if (other.guard || this.#guards() > 0.5) { w.throw *= 3; w.low *= 2; w.quick *= 0.6; } if (d > 1.7) { w.throw = 0; w.kick *= 1.6; }
    for (let i = 0; i < 9; i++) { const k = this.#pick(w); if (!(this.past.at(-1) === k && this.past.at(-2) === k)) return k; } // never three times the same
    return this.past.at(-1) === 'low' ? 'quick' : 'low';
  }
  #guards() { const l = this.blocked ?? []; return l.length < 3 ? 0 : l.filter(Boolean).length / l.length; }

  #begin(kind) {
    const list = { throw: ['throw'], air: this.random() < 0.5 ? ['upper'] : ['round'], feint: ['feint', ...[['low'], ['throw'], ['cross', 'hook']][Math.floor(this.random() * 3)]], trap: ['jab', 'pause', 'cross', 'low'] }[kind] ?? STRINGS[kind][Math.floor(this.random() * STRINGS[kind].length)];
    const key = list.join(); if (kind !== 'punish' && this.last === key && this.twice === key) return this.#begin(kind === 'kick' ? 'low' : 'kick'); // nor the same string
    this.twice = this.last; this.last = key;
    this.past.push(kind); if (this.past.length > 4) this.past.shift();
    this.cover = 0; this.back = null; this.fight.block(this.who, false); this.move.left = 0;
    this.plan = { kind, list, n: 0, felt: null, t: 0, hold: 0 };
  }
  #end(far) { const rest = this.#between(LEVELS[this.level].rest); this.plan = null; this.wait = rest; this.breath = rest + (this.fight.of(this.who).stamina < STYLES[this.style].tired ? 0.5 : 0); if (far && !(this.fight.dodge(this.who, -1, this.#turn() * (0.3 + 0.9 * this.random())))) this.out = 0.35; }

  #attack(dt, one, foe, other, d, skill) {
    const { who, fight, plan: p } = this; p.t += dt; p.hold -= dt;
    if (foe.state === 'down' || d > 3 || p.t > 1.6) { this.#end(false); return; }
    if (p.hold > 0) return;
    const b = who.blow, t = b ? b.time - who.info[b.kind].hit : 9;
    if (p.running === 'feint') { if (b && t > -0.17) { who.cancel(); p.running = null; p.t = 0; p.hold = 0.08 + 0.1 * this.random(); } else if (!b) p.running = null; return; }
    if (p.running) { // he looks what became of it
      if (b && t < 0.02 || one.grab || one.stop > 0) return;
      if (b && !p.felt && t < 0.075) return;
      if (p.running !== 'throw') { (this.blocked ??= []).push(p.felt === 'blocked'); if (this.blocked.length > 6) this.blocked.shift(); }
      const felt = p.felt; p.felt = null; p.running = null; p.t = 0;
      if (!felt && !other.guard || felt === 'parried') { if (p.list[p.n] !== 'pause') { this.#end(d < 1.6); return; } }
      if (felt === 'blocked' && p.list[p.n] !== 'pause') { const k = this.#pick({ leave: 1.3, trap: 0.9, throw: 0.7 }); if (k === 'leave' || p.again) { this.#end(true); return; } p.again = true; p.list = [...p.list.slice(0, p.n), ...(k === 'trap' ? ['pause', 'cross'] : ['throw'])]; }
      if (felt === 'hit' && p.list[p.n] && this.#chance(skill.drop)) { this.#end(this.#chance(0.6)); return; } // it slipped
    }
    const next = p.list[p.n]; if (!next) { this.#end(this.#chance(0.75)); return; }
    if (next === 'pause') { p.n++; p.hold = 0.1 + 0.14 * this.random(); return; } // long enough for him to think that it is his turn
    if (one.stamina < 0.1 && p.n) { this.#end(true); return; }
    const reach = next === 'throw' ? 1.35 : KICKS.has(next) ? 1.95 : 1.75; if (!p.n && d > reach) { if (this.move.left <= 0) this.#walk(1, this.side * 0.55, 0.12); return; }
    const done = next === 'throw' ? fight.press(who, 'throw') : next === 'feint' ? fight.press(who, this.random() < 0.6 ? 'punch' : 'kick') : fight.press(who, KICKS.has(next) ? 'kick' : 'punch', next);
    if (done) { p.running = next; p.n++; p.t = 0; }
  }

  #walk(ahead, aside, left) { this.move.ahead = ahead; this.move.aside = aside; this.move.left = left; }
  /** Short steps, always facing him, speeding up and slowing down like somebody with weight. */
  #travel(dt, to) {
    const { who, go, move } = this, one = this.fight.of(who);
    if ((move.left -= dt) <= 0) { if (this.then) { this.#walk(...this.then); this.then = null; } else move.ahead = move.aside = 0; }
    if (this.out > 0) { this.out -= dt; if (this.fight.dodge(who, -1, this.side * 0.5)) this.out = 0; }
    if (!to || who.state !== 'free' || one.grab || one.held || one.dash && one.dash.t < 0.26 || one.stop > 0 || one.busy > 0.25) { go.ahead = go.aside = 0; if (who.state === 'free' || !to) who.move(0, 0); return; }
    const a = atan2(to.x, to.z), slow = this.cover > 0 ? 0.35 : 1, k = 1 - exp(-11 * dt);
    if (to.d > 3.6) { const off = move.aside * 0.5; who.move(sin(a + off), cos(a + off), to.d > 6); go.ahead = 1; go.aside = 0; return; }
    who.move(0, 0); pace(this.fight, who, go, move.ahead * slow, move.aside * slow, dt, k, a);
  }
}

/** Steps on the spot of a fight: he moves ahead (1), back (-1) or to his left (1) and keeps his face to direction a. For the player as well. */
export function pace(fight, who, go, ahead, aside, dt, k = 1 - exp(-11 * dt), a = 0) {
  const l = max(1, hypot(ahead, aside)); go.ahead += (ahead / l - go.ahead) * k; go.aside += (aside / l - go.aside) * k;
  who.heading += wrap(a - who.heading) * (1 - exp(-9 * dt));
  const fast = (go.ahead > 0 ? 1.7 : 1.35) * who.motion.scale, side = 1.3 * who.motion.scale; // backwards is slower
  who.position.x += (sin(a) * go.ahead * fast + cos(a) * go.aside * side) * dt; who.position.z += (cos(a) * go.ahead * fast - sin(a) * go.aside * side) * dt;
  if (abs(go.ahead) + abs(go.aside) < 0.01) go.ahead = go.aside = 0;
}
