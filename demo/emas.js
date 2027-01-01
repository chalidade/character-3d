// Golden hour: the last light before sunset. A low warm sun, long shadows, haze, a glow around the sun and dust in the air.
import * as THREE from 'three';
import { SUN } from './world.js';

const DAY = { sun: SUN.clone(), color: new THREE.Color('#fff0e0'), power: 2.2, around: 1.25, photo: new THREE.Color(0.88, 0.88, 0.88), look: 1.12 };
const GOLD = { sun: new THREE.Vector3(0.79, 0.27, 0.61).normalize(), color: new THREE.Color('#ffb064'), power: 4.2, around: 0.95, photo: new THREE.Color(1.02, 0.74, 0.5), look: 1.06 };

export class GoldenHour {
  /** @param {{scene: THREE.Scene, sun: THREE.DirectionalLight, photo: THREE.Mesh, renderer: THREE.WebGLRenderer, warm: () => THREE.Texture}} stage warm: the sky as light in its full colours */
  constructor(stage) { Object.assign(this, stage); this.on = false; this.k = 0; this.cool = this.scene.environment; }

  toggle() {
    this.on = !this.on;
    if (this.on && !this.haze) this.#make();
    this.scene.environment = this.on ? this.warmed : this.cool;
    return this.on;
  }

  #make() {
    this.warmed = this.warm();
    const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    r.addColorStop(0, 'rgba(255,236,196,1)'); r.addColorStop(0.12, 'rgba(255,205,130,.55)'); r.addColorStop(0.4, 'rgba(255,160,80,.16)'); r.addColorStop(1, 'rgba(255,140,60,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128);
    const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace;
    this.glow = new THREE.Sprite(new THREE.SpriteMaterial({ map, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true, opacity: 0 })); this.glow.scale.setScalar(46);
    const n = 90, at = new Float32Array(n * 3); for (let i = 0; i < n; i++) at.set([(Math.random() - 0.5) * 12, Math.random() * 3.2, (Math.random() - 0.5) * 12], i * 3);
    const dust = new THREE.BufferGeometry(); dust.setAttribute('position', new THREE.BufferAttribute(at, 3));
    this.dust = new THREE.Points(dust, new THREE.PointsMaterial({ map, color: '#ffd9a0', size: 0.035, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })); this.dust.frustumCulled = false;
    this.haze = new THREE.Fog('#e9a765', 14, 150); this.photo.material.fog = false; this.photo.material.needsUpdate = true;
    this.scene.add(this.glow, this.dust);
  }

  /** @param {THREE.Vector3} camera where one looks from */
  update(dt, camera) {
    const k0 = this.k; this.k = THREE.MathUtils.clamp(this.k + (this.on ? dt : -dt) / 1.4, 0, 1); // the light changes, it does not switch
    if (this.haze && this.k) {
      this.glow.position.copy(camera).addScaledVector(SUN, 70); this.glow.material.opacity = 0.85 * this.k; this.dust.material.opacity = 0.5 * this.k;
      const a = this.dust.geometry.attributes.position; this.time = (this.time ?? 0) + dt;
      for (let i = 0; i < a.count; i++) { a.setXYZ(i, a.getX(i) + 0.05 * dt * Math.sin(this.time * 0.6 + i), (a.getY(i) + 0.03 * dt + 3.2) % 3.2, a.getZ(i) + 0.05 * dt * Math.cos(this.time * 0.5 + i * 2)); }
      a.needsUpdate = true; this.dust.position.set(Math.round(camera.x / 4) * 4, 0, Math.round(camera.z / 4) * 4);
    }
    if (k0 === this.k) return;
    const k = this.k * this.k * (3 - 2 * this.k), mix = (n) => DAY[n] + (GOLD[n] - DAY[n]) * k;
    SUN.lerpVectors(DAY.sun, GOLD.sun, k).normalize(); this.sun.color.lerpColors(DAY.color, GOLD.color, k); this.sun.intensity = mix('power');
    this.scene.environmentIntensity = mix('around'); this.photo.material.color.lerpColors(DAY.photo, GOLD.photo, k); this.renderer.toneMappingExposure = mix('look');
    if (this.haze) { this.glow.visible = this.dust.visible = k > 0; this.scene.fog = k > 0.02 ? this.haze : null; this.haze.far = 150 + 500 * (1 - k); }
  }
}
