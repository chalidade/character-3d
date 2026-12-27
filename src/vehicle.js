import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

/**
 * A vehicle from tools/vehicle. Set `speed` (m/s) and `steer` (-1 right .. 1 left) and call `update(dt)`;
 * it rolls, turns its wheels and leans if it is a motorbike. Pass the rider to keep pedalling feet on the pedals. `info` holds its sizes, seat and grips in metres.
 */
export class Vehicle {
  /** @param {string|ArrayBuffer} source URL of a vehicle GLB, or its bytes */
  static async load(source) {
    const loader = new GLTFLoader();
    const gltf = typeof source === 'string' ? await loader.loadAsync(source) : await loader.parseAsync(source, '');
    return new Vehicle(gltf.scene);
  }

  constructor(scene) {
    this.object = new THREE.Group();
    this.object.name = 'VehicleRoot';
    this.body = scene; // leans on its own, so that `object` stays upright
    this.object.add(scene);
    this.parts = {};
    scene.traverse((o) => {
      this.parts[o.name] = o;
      if (o.isMesh) {
        const sticker = o.material.transparent && o.material.map;
        o.receiveShadow = true;
        o.castShadow = !sticker;
        if (sticker) o.renderOrder = 1; // on top of the glass it sticks to
      }
    });
    this.info = this.parts.Vehicle.userData;
    this.size = new THREE.Box3().setFromObject(scene).getSize(new THREE.Vector3()); // width, height, length
    this.speed = this.steer = this.angle = 0;
    this.maxSteer = { motorbike: 0.5, becak: 0.6, car: 0.55 }[this.info.kind];
    this.open = {}; // how far each door is open, 0 to 1
    this.openGoal = {};
    this.standing = 1; // side stand: 1 down, 0 folded
    this.parked = true;
    this.crank = 0;
  }

  get position() { return this.object.position; }
  get heading() { return this.object.rotation.y; }
  set heading(a) { this.object.rotation.y = a; }

  /** Open or close DoorFL, DoorFR, DoorRL, DoorRR or Tailgate. */
  door(name, open = !this.openGoal[name]) {
    if (!this.parts[name]) return false;
    this.openGoal[name] = open;
    return true;
  }

  update(dt, rider = null) {
    const { parts, info } = this;
    const ease = 1 - Math.exp(-8 * dt);
    this.angle += (THREE.MathUtils.clamp(this.steer, -1, 1) * this.maxSteer / (1 + Math.abs(this.speed) * 0.12) - this.angle) * ease;
    const yaw = this.speed / info.wheelbase * Math.tan(this.angle);
    this.heading += yaw * dt;
    this.position.x += Math.sin(this.heading) * this.speed * dt;
    this.position.z += Math.cos(this.heading) * this.speed * dt;

    const [front, rear] = [info.wheelRadius].flat().length > 1 ? info.wheelRadius : [info.wheelRadius, info.wheelRadius];
    for (const n in parts) {
      if (/^Wheel(Front|Rear)[LR]?$/.test(n)) parts[n].rotation.x += this.speed * dt / (n.startsWith('WheelFront') ? front : rear);
      if (/^Steer[LR]?$/.test(n)) parts[n].rotation.y = this.angle;
    }
    if (parts.SteeringWheel) parts.SteeringWheel.rotation.z = -this.angle * 5;
    if (parts.Crank) {
      this.crank += this.speed * dt / rear / 2.35; // the gear between pedals and wheel
      parts.Crank.rotation.x = this.crank;
      if (rider?.activity === 'Pedal') {
        const turn = (this.crank - rider.info.Pedal.crank) / (Math.PI * 2);
        rider.actions.Pedal.timeScale = 0;
        rider.actions.Pedal.time = (turn - Math.floor(turn)) * rider.info.Pedal.duration;
      }
    }
    this.standing += ((this.parked ? 1 : 0) - this.standing) * ease;
    if (parts.Stand) parts.Stand.rotation.x = info.standAngle * this.standing;
    if (info.kind === 'motorbike') {
      const lean = THREE.MathUtils.clamp(-Math.atan(yaw * this.speed / 9.8), -0.7, 0.7);
      this.body.rotation.z += (lean - this.body.rotation.z) * ease;
    }
    for (const n in this.openGoal) {
      this.open[n] = (this.open[n] ?? 0) + ((this.openGoal[n] ? 1 : 0) - (this.open[n] ?? 0)) * (1 - Math.exp(-5 * dt));
      parts[n].rotation[n === 'Tailgate' ? 'x' : 'y'] = parts[n].userData.openAngle * this.open[n];
    }
  }
}
