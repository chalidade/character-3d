import * as THREE from 'three';
import { Motion } from '../src/motion.js';
import { Fight, FightView } from '../src/fight.js';
import { denser } from '../src/skin.js';
import { Sway } from '../src/sway.js';

const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

/** A sparring partner: he comes closer, keeps his guard up, hits back now and then, falls when he has had enough and gets up again. */
export class Spar {
  /** @param {{hero: object, foe: object, scene: THREE.Scene, ground: (x: number, z: number, y: number) => number, keep: (p: THREE.Vector3) => void, calm: boolean}} options keep: pushes a point out of everything solid */
  constructor({ hero, foe, scene, ground, keep, calm, fine }) {
    Object.assign(this, { hero, foe, scene, ground, keep, calm });
    if (!foe.motion) new Motion(foe, { ground });
    foe.motion.enabled = true; if (fine && !foe.sway) denser(foe.object); foe.sway ??= new Sway(foe.object, foe.motion.skin);
    foe.state = 'free'; foe.speed = 0; foe.express(null);
    foe.object.traverse((o) => { if (/^(Tongkat|Lilitan)/.test(o.material?.name ?? '')) o.visible = false; }); // bare hands
    scene.add(foe.object);
    this.fight = new Fight([hero, foe]); this.me = this.fight.of(hero); this.it = this.fight.of(foe);
    this.fight.addEventListener('hit', (e) => this.#hit(e));
    this.wait = 2.2; this.more = 0; this.side = 1; this.down = 0; this.combo = 0; this.since = 9; this.shake = 0; this.jolt = new THREE.Vector3(); this.view = null;
    this.flash = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 1 }, turn: { value: 0 } },
      vertexShader: 'varying vec2 at; void main() { at = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'varying vec2 at; uniform float t, turn; void main() { float r = length(at), a = atan(at.y, at.x) + turn, ray = pow(abs(cos(a * 3.5)), 14.0) * (0.55 + 0.45 * cos(a * 2.0)); float ring = smoothstep(0.09, 0.0, abs(r - 0.25 - t * 0.6)) * 0.35; float star = ray * smoothstep(0.2 + t, 0.0, r) * step(t * 0.5, r) + smoothstep(0.3, 0.0, r) * (1.0 - t); gl_FragColor = vec4(vec3(1.0, 0.86, 0.62) * (star + ring) * (1.0 - t), 1.0); }' }));
    this.flash.visible = false; this.flash.renderOrder = 8; scene.add(this.flash);
  }

  #hit(e) {
    const mine = e.by === this.hero;
    this.combo = mine ? (this.since < 1.4 ? this.combo + 1 : 1) : 0; if (mine) this.since = 0;
    if (!this.calm) this.shake = Math.min(1, 0.35 + e.force * 0.12);
    this.flash.position.copy(e.point); this.flash.visible = true; this.flash.material.uniforms.t.value = 0; this.flash.material.uniforms.turn.value = Math.random() * 6; this.flash.scale.setScalar(0.28 + e.force * 0.06);
    if (mine && this.it.health <= 0) { e.down = true; this.down = 1.6; this.foe.move(0, 0); }
    if (!mine) this.me.health = Math.max(this.me.health, 0.5); // the player never loses here
  }

  showBoxes(on) { if (on === Boolean(this.view)) return; if (on) this.view = new FightView(this.fight, this.scene); else { this.view.dispose(); this.view = null; } }

  update(dt, camera) {
    const { hero, foe } = this, p = foe.position, x = hero.position.x - p.x, z = hero.position.z - p.z, d = Math.hypot(x, z), close = d < 3.2;
    this.since += dt;
    hero.motion.ready = close && foe.state !== 'down' && hero.wish.length() < 0.95; foe.motion.ready = true;
    if (foe.state === 'down') { if ((this.down -= dt) < 0 && foe.getUp()) { this.it.health = 1; this.wait = 2; } } else if (foe.state === 'free' || foe.state === 'action') {
      const want = 1.25; let ahead = 0, aside = 0;
      if (d > want + 0.35 || this.coming) { this.coming = d > want + 0.08; ahead = Math.min(1, 0.35 + (d - want) * 0.5); } else if (d < want - 0.35) ahead = -0.35;
      if (!ahead && d < 2.2) { if ((this.turn = (this.turn ?? 2) - dt) < 0) { this.turn = 1.4 + Math.random() * 2; this.side = [-1, 0, 1][Math.floor(Math.random() * 3)]; } aside = this.side * 0.18; }
      const s = Math.sin(Math.atan2(x, z)), c = Math.cos(Math.atan2(x, z));
      if (foe.state === 'free' && !foe.blow) {
        if (ahead > 0) foe.move(s * ahead, c * ahead, d > 5); else { foe.move(0, 0); foe.heading += wrap(Math.atan2(x, z) - foe.heading) * (1 - Math.exp(-7 * dt)); p.x += (s * ahead + c * aside) * 1.4 * dt; p.z += (c * ahead - s * aside) * 1.4 * dt; }
      } else foe.move(0, 0);
      if (d < 1.8 && hero.state !== 'down' && !foe.blow && foe.state === 'free' && this.since > 0.9 && (this.wait -= dt) < 0) { foe[Math.random() < 0.7 ? 'punch' : 'kick'](); this.more = Math.random() < 0.45 ? 1 : 0; this.wait = 1.8 + Math.random() * 2; }
      if (this.more && foe.blow && foe.blow.time > 0.2) { this.more = 0; foe.punch(); }
    }
    this.fight.update(dt);
    this.keep(p); const y = this.ground(p.x, p.z, p.y); p.y += (y - p.y) * (1 - Math.exp(-14 * dt));
    foe.sway.update(this.it.stop > 0 ? 0 : dt);
    this.view?.update();
    const u = this.flash.material.uniforms.t; if (this.flash.visible) { u.value += dt / 0.16; this.flash.quaternion.copy(camera.quaternion); if (u.value >= 1) this.flash.visible = false; }
    this.shake = Math.max(0, this.shake - dt * 5); const k = this.shake * this.shake * 0.05, t = performance.now() / 1000;
    this.jolt.set(Math.sin(t * 91) * k, Math.sin(t * 113 + 1) * k, Math.sin(t * 77 + 2) * k);
  }

  dispose() {
    this.showBoxes(false); this.fight.remove(this.hero); this.fight.remove(this.foe);
    this.scene.remove(this.foe.object, this.flash); this.flash.geometry.dispose(); this.flash.material.dispose(); this.foe.move(0, 0);
  }
}
