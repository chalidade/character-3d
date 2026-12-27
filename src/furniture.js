import * as THREE from 'three';
import { Building } from './building.js';

/**
 * Something to put in a room, from tools/furniture: `position` and `heading` place it, `seats` are the places for
 * `character.sit()`, `keepOut(point)` keeps people out of it. `use()` switches a fan on, opens a door or a lid, and back.
 */
export class Furniture extends Building {
  constructor(scene) {
    super(scene);
    const part = (n) => scene.getObjectByName(n);
    this.on = false;
    this.power = 0; // follows `on` smoothly
    this.blades = part('Blades');
    this.head = part('Head');
    this.lid = part('Leaf') ?? part('Lid');
    this.swing = 0;
  }

  /** What `use()` would do now, for a button, or null if there is nothing to use. */
  get label() { return this.info.use?.[this.on ? 'off' : 'on'] ?? null; }

  get seats() {
    this.object.updateMatrixWorld();
    return (this.info.seats ?? []).map((p) => ({ position: this.object.localToWorld(new THREE.Vector3(...p)), heading: this.heading }));
  }

  /** A shut door is in the way, an open one is not. */
  get blocks() { return this.info.shut && this.power < 0.6 ? [...this.info.blocks, this.info.shut] : this.info.blocks; }

  use(on = !this.on) {
    if (!this.info.use) return false;
    this.on = on;
    return true;
  }

  update(dt) {
    super.update(dt);
    this.power += (Number(this.on) - this.power) * (1 - Math.exp(-(this.blades ? 1.6 : 5) * dt));
    if (this.blades) {
      this.blades.rotation.z -= this.blades.userData.spin * this.power * dt;
      this.swing += this.power * dt;
      this.head.rotation.y = Math.sin(this.swing * 0.8) * this.info.swing;
    }
    if (this.lid) this.lid.rotation[this.lid.name === 'Lid' ? 'x' : 'y'] = this.lid.userData.openAngle * this.power;
  }
}
