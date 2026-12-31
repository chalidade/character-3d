import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { reach } from '../src/character.js';

/** The ten techniques the character is made with, each shown on him. `near`: seen from his face; `dist`: how far the camera stands. */
export const MODE = {
  rangka: { nama: 'Rangka', near: true, icon: 'M12 3l9 16H3zM12 3v16M7.500 11h9M7.500 11L12 19l4.500-8', teks: '<b>Wireframe.</b> Seluruh tubuh tersusun dari segitiga kecil. Makin rapat, makin halus lekuknya.' },
  tulang: { nama: 'Tulang', icon: 'M6 6a2 2 0 1 1 2-2 2 2 0 1 1 1 3l8 8a2 2 0 1 1 1 3 2 2 0 1 1-3-1l-8-8a2 2 0 1 1-1-3z', teks: '<b>Linear blend skinning.</b> Tiap warna adalah satu tulang. Di sendi warnanya bercampur, jadi kulit menekuk dengan halus.' },
  jangkau: { nama: 'Tangan', icon: 'M4 20l5-7 6-1 3-6M18 6a2 2 0 1 0 .1 0M9 13a1 1 0 1 0 .1 0', teks: '<b>Two-bone IK.</b> Bahu dan siku menghitung sendiri sudutnya supaya tangan sampai ke bola.' },
  uv: { nama: 'Kotak UV', near: true, icon: 'M4 4h16v16H4zM4 9.300h16M4 14.700h16M9.300 4v16M14.700 4v16', teks: '<b>UV checker.</b> Cara gambar kulit dibungkus ke tubuh. Makin kecil kotaknya, makin tajam gambar di situ.' },
  relief: { nama: 'Relief', near: true, icon: 'M3 15c3-7 5-7 7-2s4 5 11-6M3 20h18', teks: '<b>Tangent-space normals.</b> Warna menunjukkan arah tiap titik kulit. Pori dan jahitan timbul tanpa menambah segitiga.' },
  kilap: { nama: 'Kilap', near: true, icon: 'M12 3a9 9 0 1 0 9 9M15 5l1 2.500L18.500 8.500 16 9.500 15 12l-1-2.500L11.500 8.500 14 7.500z', teks: '<b>GGX roughness.</b> Gelap berarti licin dan mengilap (hidung, bibir, mata). Terang berarti kusam (kain, rambut).' },
  wajah: { nama: 'Mimik', near: true, icon: 'M12 3a9 9 0 1 0 .1 0M9 9.500v1M15 9.500v1M8 14c1.300 2.600 6.700 2.600 8 0', teks: '<b>Facial blendshapes.</b> Bentuk wajah yang dicampur jadi ekspresi. Sekarang: ' },
  lampu: { nama: 'Tiga lampu', near: true, icon: 'M9 18h6M10 21h4M12 3a6 6 0 0 0-3.500 10.900V16h7v-2.100A6 6 0 0 0 12 3z', teks: '<b>Three-point lighting.</b> ' },
  bayangan: { nama: 'Bayangan', near: true, icon: 'M9 4a5 5 0 1 0 .1 0M8 20c3-2 9-2 13-5', teks: '<b>PCF shadow mapping.</b> ' },
  fokus: { nama: 'Fokus', near: true, icon: 'M4 8V4h4M16 4h4v4M20 16v4h-4M8 20H4v-4M12 9a3 3 0 1 0 .1 0', teks: '<b>Depth of field.</b> Seperti lensa kamera: mata tajam, yang jauh kabur.' },
};
const MIMIK = { smile: 'senyum', smileL: 'senyum kiri', smileR: 'senyum kanan', frown: 'cemberut', mouthOpen: 'mulut terbuka', mouthWide: 'mulut melebar', pucker: 'bibir maju', sneer: 'hidung berkerut', browUp: 'alis naik', browUpL: 'alis kiri naik', browUpR: 'alis kanan naik',
  browInnerUp: 'alis cemas', browDown: 'alis turun', eyesWide: 'mata melotot', squint: 'mata menyipit', blinkL: 'mata kiri tertutup', blinkR: 'mata kanan tertutup', lookLeft: 'melirik ke kiri', lookRight: 'melirik ke kanan', lookUp: 'melirik ke atas', lookDown: 'melirik ke bawah' };

/** Numbered squares, a colour for each part of the picture. */
function checker() {
  const c = document.createElement('canvas'), n = 32, k = 64; c.width = c.height = n * k; const g = c.getContext('2d'); g.font = '600 22px system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const dark = (x + y) % 2; g.fillStyle = `hsl(${(x / n) * 300} ${dark ? 55 : 45}% ${dark ? 38 + (y / n) * 14 : 74 + (y / n) * 12}%)`; g.fillRect(x * k, y * k, k, k);
    g.fillStyle = dark ? '#fff' : '#20262a'; g.fillText(`${String.fromCharCode(65 + (x % 26))}${y + 1}`, (x + 0.5) * k, (y + 0.5) * k);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; return t;
}

export class Bedah {
  constructor({ renderer, scene, camera, sun, sky }) { Object.assign(this, { renderer, scene, camera, sun, sky }); this.mode = null; this.time = 0; this.undo = []; }

  /** Show one technique on him, or none. Returns the one that is on. */
  set(id, hero) {
    for (const f of this.undo.splice(0).reverse()) f();
    this.mode = id && hero && MODE[id] ? id : null; this.hero = hero; this.time = 0; this.text = null;
    if (this.mode) this[`_${id}`]();
    return this.mode;
  }

  meshes() { const all = []; this.hero.object.traverse((o) => { if (o.isMesh && o.visible) all.push(o); }); return all; }

  /** Another material on every part, until the next `set`. */
  dress(make) {
    for (const m of this.meshes()) {
      const own = m.material, draw = m.onBeforeRender; m.material = [own].flat().map((q) => make(q, m)); if (!Array.isArray(own)) m.material = m.material[0]; m.onBeforeRender = () => {};
      this.undo.push(() => { for (const q of [m.material].flat()) q.dispose(); m.material = own; m.onBeforeRender = draw; });
    }
  }

  cut(own) { return { alphaMap: null, alphaTest: own.alphaTest, side: own.side, transparent: false }; }

  _rangka() {
    const lines = new THREE.MeshBasicMaterial({ color: '#5ff0ff', wireframe: true, transparent: true, opacity: 0.3, depthWrite: false });
    for (const m of this.meshes()) {
      if (/^(Hair|Lashes|Basah)$/.test(m.name)) continue;
      const o = m.isSkinnedMesh ? new THREE.SkinnedMesh(m.geometry, lines) : new THREE.Mesh(m.geometry, lines);
      if (m.isSkinnedMesh) o.bind(m.skeleton, m.bindMatrix);
      o.morphTargetDictionary = m.morphTargetDictionary; o.morphTargetInfluences = m.morphTargetInfluences; // the same list: they move together
      o.frustumCulled = false; o.renderOrder = 5; o.position.copy(m.position); o.quaternion.copy(m.quaternion); o.scale.copy(m.scale); m.parent.add(o);
      const mats = [m.material].flat(); for (const q of mats) Object.assign(q, { polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
      this.undo.push(() => { o.removeFromParent(); for (const q of mats) q.polygonOffset = false; });
    }
    this.undo.push(() => lines.dispose());
    const n = this.meshes().filter((m) => m.material !== lines).reduce((s, m) => s + (m.geometry.index?.count ?? m.geometry.attributes.position.count) / 3, 0);
    this.text = `${MODE.rangka.teks} Yang ini ${Math.round(n / 1000)} ribu segitiga.`;
  }

  _tulang() {
    this.dress((own, m) => {
      const q = new THREE.MeshStandardMaterial({ ...this.cut(own), map: own.alphaTest ? own.map : null, roughness: 0.75 });
      if (m.isSkinnedMesh) q.onBeforeCompile = (s) => {
        s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
          varying vec3 boneTint;
          vec3 tint(float i) { float h = fract(i * 0.381966); return 0.16 + 0.75 * clamp(abs(fract(h + vec3(0.0, 0.6667, 0.3333)) * 6.0 - 3.0) - 1.0, 0.0, 1.0); }`)
          .replace('#include <begin_vertex>', '#include <begin_vertex>\nboneTint = tint(skinIndex.x) * skinWeight.x + tint(skinIndex.y) * skinWeight.y + tint(skinIndex.z) * skinWeight.z + tint(skinIndex.w) * skinWeight.w;');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 boneTint;').replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb = boneTint;');
      };
      q.customProgramCacheKey = () => `bedah-tulang-${m.isSkinnedMesh}`; return q;
    });
    const h = new THREE.SkeletonHelper(this.hero.object); h.setColors?.(new THREE.Color('#ffffff'), new THREE.Color('#ffffff')); h.renderOrder = 9; this.scene.add(h); this.undo.push(() => { h.removeFromParent(); h.dispose(); });
  }

  _jangkau() {
    const ball = new THREE.Mesh(new THREE.SphereGeometry(0.055, 32, 24), new THREE.MeshStandardMaterial({ color: '#f0b429', roughness: 0.35 })); ball.castShadow = true;
    const bones = ['RightArm', 'RightForeArm', 'RightHand'].map((n) => this.hero.object.getObjectByName(n)), dots = bones.map(() => new THREE.Mesh(new THREE.SphereGeometry(0.018, 16, 12), new THREE.MeshBasicMaterial({ color: '#5ff0ff', depthTest: false, transparent: true })));
    const line = new THREE.Line(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)), new THREE.LineBasicMaterial({ color: '#5ff0ff', depthTest: false, transparent: true })); line.frustumCulled = false; line.renderOrder = 9;
    for (const d of dots) d.renderOrder = 10; this.scene.add(ball, line, ...dots);
    this.arm = { ball, line, bones, dots, kept: null }; this.undo.push(() => { this.before(); for (const o of [ball, line, ...dots]) { o.removeFromParent(); o.geometry.dispose(); o.material.dispose(); } this.arm = null; });
  }

  _uv() { const map = checker(); this.undo.push(() => map.dispose()); this.dress((own) => new THREE.MeshStandardMaterial({ ...this.cut(own), alphaTest: 0, map, roughness: 0.8 })); }

  _relief() { this.dress((own) => new THREE.MeshNormalMaterial({ side: own.side, normalMap: own.normalMap ?? null, normalScale: own.normalScale ?? new THREE.Vector2(1, 1) })); }

  _kilap() {
    this.dress((own) => {
      const q = new THREE.MeshBasicMaterial({ ...this.cut(own), map: own.roughnessMap ?? (own.alphaTest ? own.map : null), toneMapped: false }), k = own.roughness ?? 1, has = Boolean(own.roughnessMap);
      q.onBeforeCompile = (s) => { s.uniforms.rough = { value: k }; s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float rough;\nvoid main() {').replace('#include <map_fragment>', `#include <map_fragment>\nfloat dull = ${has ? 'texture2D(map, vMapUv).g * rough' : 'rough'}; diffuseColor.rgb = mix(vec3(0.02, 0.05, 0.12), vec3(1.0, 0.93, 0.80), pow(clamp((dull - 0.05) / 0.9, 0.0, 1.0), 1.5));`); };
      q.customProgramCacheKey = () => `bedah-kilap-${has}`; return q;
    });
  }

  _wajah() { this.shapes = Object.keys(MIMIK).filter((n) => n in this.hero.face); }

  _lampu() {
    const { scene, sun } = this, photo = this.sky(), was = { env: scene.environmentIntensity, sun: sun.intensity };
    const room = new THREE.Mesh(new THREE.SphereGeometry(7, 32, 16), new THREE.MeshBasicMaterial({ color: '#15181c', side: THREE.BackSide })), floor = new THREE.Mesh(new THREE.CircleGeometry(7, 48).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#2a2e33', roughness: 0.9 })); floor.receiveShadow = true;
    const set = new THREE.Group(); set.position.copy(this.hero.position); set.rotation.y = this.hero.heading; floor.position.y = 0.012; set.add(room, floor);
    this.lamps = [['Lampu utama', '#ffe2c0', 34, [1.5, 2.3, 1.9]], ['Lampu pengisi', '#a9c8ff', 7, [-1.9, 1.7, 1.6]], ['Lampu tepi', '#ffffff', 46, [-1.1, 2.3, -1.9]]].map(([name, color, power, at], i) => {
      const l = new THREE.SpotLight(color, 0, 9, 0.42, 0.6); l.position.set(...at); l.target.position.set(0, 1.55, 0); l.castShadow = i === 0; if (!i) { l.shadow.mapSize.set(1024, 1024); l.shadow.normalBias = 0.01; l.shadow.radius = 4; }
      set.add(l, l.target); return { l, name, power };
    });
    scene.add(set); scene.environmentIntensity = 0.06; sun.intensity = 0; photo.visible = false;
    this.undo.push(() => { set.removeFromParent(); for (const { l } of this.lamps) l.dispose(); room.geometry.dispose(); room.material.dispose(); floor.geometry.dispose(); floor.material.dispose(); scene.environmentIntensity = was.env; sun.intensity = was.sun; photo.visible = true; });
  }

  _bayangan() { const { sun } = this, r = sun.shadow.radius; this.undo.push(() => { sun.shadow.radius = r; }); }

  _fokus() {
    const { renderer, scene, camera } = this, size = renderer.getDrawingBufferSize(new THREE.Vector2()), target = new THREE.WebGLRenderTarget(size.x, size.y, { type: THREE.HalfFloatType, samples: 4 });
    const c = this.film = new EffectComposer(renderer, target); c.setPixelRatio(1); c.setSize(size.x, size.y); this.lens = new BokehPass(scene, camera, { focus: 1, aperture: 0.012, maxblur: 0.011 });
    c.addPass(new RenderPass(scene, camera)); c.addPass(this.lens); c.addPass(new OutputPass()); this.undo.push(() => { this.lens.dispose(); c.dispose(); target.dispose(); this.film = null; });
  }

  /** Before he moves: give the arm back the pose of his own movement, which the mixer does not write again while it stays the same. */
  before() { const a = this.arm; if (a?.kept) { a.bones.forEach((b, i) => b.quaternion.copy(a.kept[i])); a.kept = null; } }

  /** After he moved. Returns the line of text under the picture when it changes. */
  after(dt) {
    if (!this.mode) return null;
    this.time += dt; const t = this.time, { hero, mode } = this; let text = this.text ?? MODE[mode].teks;
    if (this.arm) {
      const a = this.arm; a.kept = a.bones.map((b) => b.quaternion.clone()); hero.object.updateMatrixWorld(true); const tall = Math.min(hero.height / 1.5, 1.1); // a child gets a ball within reach
      a.ball.scale.setScalar(tall); a.ball.position.copy(hero.object.localToWorld(new THREE.Vector3(-0.26 + 0.24 * Math.sin(t * 0.9), 1.28 + 0.26 * Math.sin(t * 1.37), 0.5 + 0.08 * Math.cos(t * 0.8)).multiplyScalar(tall)));
      const from = a.bones[0].getWorldPosition(new THREE.Vector3()), way = a.ball.position.clone().sub(from), grip = a.ball.position.clone().addScaledVector(way.normalize(), -0.17 * tall); reach(...a.bones, grip);
      // the wrist goes along with the forearm, as at rest, then bends a little towards the ball: never further than a real one
      const hand = a.bones[2], knuckle = hand.children.find((o) => /Middle/.test(o.name)) ?? hand.children[0]; hand.quaternion.copy(a.kept[2]); hand.updateWorldMatrix(false, true);
      if (knuckle) {
        const at = hand.getWorldPosition(new THREE.Vector3()), now = knuckle.getWorldPosition(new THREE.Vector3()).sub(at).normalize(), axis = now.clone().cross(way.copy(a.ball.position).sub(at).normalize()), angle = Math.min(now.angleTo(way), 0.45);
        if (axis.lengthSq() > 1e-8) { const up = hand.parent.getWorldQuaternion(new THREE.Quaternion()); hand.quaternion.premultiply(up.clone().invert().multiply(new THREE.Quaternion().setFromAxisAngle(axis.normalize(), angle)).multiply(up)); hand.updateWorldMatrix(false, true); }
      }
      const p = a.line.geometry.attributes.position; a.bones.forEach((b, i) => { b.getWorldPosition(a.dots[i].position); p.setXYZ(i, ...a.dots[i].position.toArray()); }); p.needsUpdate = true;
    }
    if (mode === 'wajah' && this.shapes.length) {
      const n = this.shapes[Math.floor(t / 1.5) % this.shapes.length], k = THREE.MathUtils.smoothstep(Math.sin((t % 1.5) / 1.5 * Math.PI), 0, 0.7); text += `<b>${MIMIK[n]}</b>.`;
      for (const m of hero.faces) for (const [q, i] of Object.entries(m.morphTargetDictionary)) m.morphTargetInfluences[i] = q === n ? k : 0;
    }
    if (mode === 'lampu') {
      const step = Math.min(Math.floor((t % 9) / 1.8), 3); this.lamps.forEach(({ l, power }, i) => { l.intensity += ((i <= step ? power : 0) - l.intensity) * (1 - Math.exp(-7 * dt)); });
      text += ['Lampu utama memberi bentuk.', 'Ditambah lampu pengisi, sisi gelapnya jadi terbaca.', 'Ditambah lampu tepi, tubuhnya lepas dari latar.'][Math.min(step, 2)];
    }
    if (mode === 'bayangan') { const soft = Math.floor(t / 2.5) % 2 === 1; this.sun.shadow.radius = soft ? 3 : 0; text += soft ? 'Sekarang <b>lembut</b>: tepi bayangan dihaluskan dari beberapa titik.' : 'Sekarang <b>kasar</b>: tepi bayangan bergerigi.'; }
    return text;
  }

  /** Draw the picture through the lens. false: nothing special, draw as always. */
  draw() {
    if (!this.film) return false;
    const { renderer, camera, hero, film, lens } = this, size = renderer.getDrawingBufferSize(new THREE.Vector2());
    if (film._width !== size.x || film._height !== size.y) film.setSize(size.x, size.y);
    const eye = hero.object.getObjectByName('Head').getWorldPosition(new THREE.Vector3()).addScaledVector(new THREE.Vector3(Math.sin(hero.heading), 0, Math.cos(hero.heading)), 0.1);
    lens.uniforms.focus.value = -eye.applyMatrix4(camera.matrixWorldInverse).z; lens.uniforms.aspect.value = camera.aspect; lens.uniforms.nearClip.value = camera.near; lens.uniforms.farClip.value = camera.far; film.render(); return true;
  }
}
