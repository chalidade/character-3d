import * as THREE from 'three';
import { Motion } from '../src/motion.js';
import { Fight, FightView } from '../src/fight.js';
import { Brain, LEVELS, pace } from '../src/brain.js';
import { denser } from '../src/skin.js';
import { Sway } from '../src/sway.js';

const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

const STEPS = Object.keys(LEVELS);

/** A sparring partner who thinks for himself (src/brain.js), in rounds: each one he loses makes him better, each one he wins makes him kinder. */
export class Spar {
  /** @param {{hero: object, foe: object, scene: THREE.Scene, ground: (x: number, z: number, y: number) => number, keep: (p: THREE.Vector3) => void, calm: boolean}} options keep: pushes a point out of everything solid */
  constructor({ hero, foe, scene, ground, keep, calm, fine, level = 'sedang', style = 'rushdown' }) {
    Object.assign(this, { hero, foe, scene, ground, keep, calm });
    if (!foe.motion) new Motion(foe, { ground });
    foe.motion.enabled = true; if (fine && !foe.sway) denser(foe.object); foe.sway ??= new Sway(foe.object, foe.motion.skin);
    foe.state = 'free'; foe.speed = 0; foe.express(null);
    foe.object.traverse((o) => { if (/^(Tongkat|Lilitan)/.test(o.material?.name ?? '')) o.visible = false; }); // bare hands
    scene.add(foe.object);
    this.fight = new Fight([hero, foe]); this.me = this.fight.of(hero); this.it = this.fight.of(foe);
    this.fight.addEventListener('hit', (e) => this.#hit(e));
    this.brain = new Brain(this.fight, foe, { level, style }); this.brain.wait = 1.6; this.round = 1; this.go = { ahead: 0, aside: 0 }; this.guard = false; this.low = false; this.word = null; this.wide = 0; this.combo = 0; this.since = 9; this.shake = 0; this.jolt = new THREE.Vector3(); this.view = null;
    this.flash = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 1 }, turn: { value: 0 } },
      vertexShader: 'varying vec2 at; void main() { at = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'varying vec2 at; uniform float t, turn; void main() { float r = length(at), a = atan(at.y, at.x) + turn, ray = pow(abs(cos(a * 3.5)), 14.0) * (0.55 + 0.45 * cos(a * 2.0)); float ring = smoothstep(0.09, 0.0, abs(r - 0.25 - t * 0.6)) * 0.35; float star = ray * smoothstep(0.2 + t, 0.0, r) * step(t * 0.5, r) + smoothstep(0.3, 0.0, r) * (1.0 - t); gl_FragColor = vec4(vec3(1.0, 0.86, 0.62) * (star + ring) * (1.0 - t), 1.0); }' }));
    this.flash.visible = false; this.flash.renderOrder = 8; scene.add(this.flash);
  }

  #hit(e) {
    const mine = e.by === this.hero;
    this.combo = mine ? (this.since < 1.4 ? this.combo + 1 : 1) : 0; if (mine) this.since = 0;
    if (e.guarded && !e.parried) this.combo = 0;
    if (!this.calm) this.shake = Math.min(1, (e.guarded ? 0.1 : 0.35) + e.force * 0.12);
    const words = e.parried ? 'Tangkisan pas' : e.broken ? 'Tangkisan jebol' : e.blow === 'throw' ? 'Bantingan' : e.counter && mine ? 'Serangan balik' : null; if (words) this.word = { text: words, left: 1.1 };
    this.flash.position.copy(e.point); this.flash.visible = true; this.flash.material.uniforms.t.value = 0; this.flash.material.uniforms.turn.value = Math.random() * 6; this.flash.scale.setScalar(0.28 + e.force * 0.06);
    const one = mine ? this.it : this.me; if (one.health <= 0 && !this.over) { e.down = true; this.over = { won: mine, left: 2.6 }; this.word = { text: mine ? 'Kamu menang' : 'Kamu tumbang', left: 2.6 }; }
  }

  get level() { return this.brain.level; }
  /** What the player asks for. Returns false when it can't be done here. */
  press(what, style) { return this.fight.press(this.hero, what, style); }
  /** Which way he wants to go, seen from the line between them: [ahead, aside]. */
  #ways(x, z, d) { const w = this.hero.wish; return [-(w.x * x + w.z * z) / d, (-w.x * z + w.z * x) / d]; }
  dodge() { this.hop = true; }
  /** The strong punch or kick: one, and when pressed again right after it the next one. */
  heavy(what) {
    const list = what === 'punch' ? ['hook', 'upper'] : ['round', 'spin'], last = this.strong; const style = last && last.what === what && performance.now() - last.at < 1100 ? list[(list.indexOf(last.style) + 1) % 2] : list[0];
    this.strong = { what, style, at: performance.now() }; return this.press(what, style);
  }

  showBoxes(on) { if (on === Boolean(this.view)) return; if (on) this.view = new FightView(this.fight, this.scene); else { this.view.dispose(); this.view = null; } }

  update(dt, camera) {
    const { hero, foe, me, it } = this, p = foe.position, x = hero.position.x - p.x, z = hero.position.z - p.z, d = Math.hypot(x, z) || 1, close = d < 3.4, near = close && foe.state !== 'down';
    this.since += dt; if (this.word && (this.word.left -= dt) < 0) this.word = null;
    hero.motion.ready = near; foe.motion.ready = close || foe.blow !== null;
    // soft lock: near his opponent the player keeps his face to him and steps around him; running away breaks it
    const [ahead, aside] = this.#ways(x, z, d), leaving = hero.running && ahead < -0.4, low = this.auto ? this.fight.phase(foe)?.style === 'low' : this.low;
    if (this.hop) { this.hop = false; this.fight.press(hero, 'dodge', Math.hypot(ahead, aside) > 0.2 ? [ahead, aside] : [-1, 0.25]); }
    // as in the arcade: whoever backs away from a blow guards himself; the button guards always
    const seen = this.fight.phase(foe), back = ahead < -0.55 && d < 2.3 && (seen?.name === 'startup' || seen?.name === 'active') && seen.style !== 'throw'; this.backed = back ? 0.25 : Math.max(0, (this.backed ?? 0) - dt);
    this.fight.block(hero, (this.guard || this.backed > 0) && near && !hero.blow && !me.dash, low);
    if (near && !leaving && hero.state === 'free' && hero.motion.height < 0.05) {
      hero.move(0, 0); const slow = me.guard ? 0.35 : me.grab || me.held || me.dash || me.stop > 0 || me.busy > 0.2 ? 0 : 1; pace(this.fight, hero, this.go, ahead * slow, aside * slow, dt, undefined, Math.atan2(-x, -z));
    } else this.go.ahead = this.go.aside = 0;
    for (const one of [me, it]) if (one.who.state === 'down' && !one.held && !(this.over && this.over.left > 1)) { one.lies = (one.lies ?? 0.5) - dt; if (one.lies < 0 && one.who.getUp()) one.lies = null; } // thrown, not beaten
    if (this.over && (this.over.left -= dt) < 0) { // the next round
      const n = STEPS.indexOf(this.level), { won } = this.over; if (true) this.brain.level = STEPS[Math.min(STEPS.length - 1, Math.max(0, n + (won ? 1 : -1)))];
      for (const one of [me, it]) { one.health = one.stamina = 1; } this.round++; this.over = null; this.brain.wait = 1.2; this.combo = 0; this.word = { text: `Ronde ${this.round}`, left: 1.4 };
    }
    this.brain.on = !this.over; if (this.over) { foe.move(0, 0); if (it.guard) this.fight.block(foe, false); } this.brain.update(dt);
    this.fight.update(dt);
    this.keep(p); const y = this.ground(p.x, p.z, p.y); p.y += (y - p.y) * (1 - Math.exp(-14 * dt));
    foe.sway.update(this.it.stop > 0 ? 0 : dt);
    this.view?.update(); this.apart = Math.hypot(hero.position.x - p.x, hero.position.z - p.z);
    const u = this.flash.material.uniforms.t; if (this.flash.visible) { u.value += dt / 0.16; this.flash.quaternion.copy(camera.quaternion); if (u.value >= 1) this.flash.visible = false; }
    this.shake = Math.max(0, this.shake - dt * 5); const k = this.shake * this.shake * 0.05, t = performance.now() / 1000;
    this.jolt.set(Math.sin(t * 91) * k, Math.sin(t * 113 + 1) * k, Math.sin(t * 77 + 2) * k);
  }

  dispose() {
    this.showBoxes(false); this.brain.dispose(); this.fight.remove(this.hero); this.fight.remove(this.foe);
    this.scene.remove(this.foe.object, this.flash); this.flash.geometry.dispose(); this.flash.material.dispose(); this.foe.move(0, 0);
  }
}
