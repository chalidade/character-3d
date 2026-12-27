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
    this.blades = part('Blades');
    this.head = part('Head');
    this.swing = 0;
  }

  get seats() {
    this.object.updateMatrixWorld();
    return (this.info.seats ?? []).map((p) => ({ position: this.object.localToWorld(new THREE.Vector3(...p)), heading: this.heading }));
  }

  update(dt) {
    super.update(dt);
    if (this.blades) {
      this.blades.rotation.z -= this.blades.userData.spin * this.power * dt;
      this.swing += this.power * dt;
      this.head.rotation.y = Math.sin(this.swing * 0.8) * this.info.swing;
    }
  }
}
