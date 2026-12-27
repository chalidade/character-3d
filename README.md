# character-3d

Karakter manusia 3D yang bisa digerakkan dan dipakai di project mana saja. Dibentuk dari gambar model sheet: wajah, rambut belah samping, kemeja hitam lengan digulung, jeans, ikat pinggang, dan sepatu.

- `assets/character.glb`: model, rangka 52 tulang, dan 9 animasi dalam satu file (sekitar 3 MB). Bisa dibuka di three.js, Unity, Godot, Unreal, atau Blender.
- `src/character.js`: kontrol siap pakai untuk three.js.
- `demo/`: taman kecil untuk mencoba semua gerakan.
- `tools/character/`: skrip Python yang membuat file GLB.

## Coba demo

```sh
npm install
npm run dev      # buka alamat yang muncul
npm run build    # satu file HTML mandiri di dist/index.html
npm test
```

| Tombol | Gerakan |
| --- | --- |
| W A S D atau panah | jalan |
| Shift | lari |
| Spasi | lompat |
| E | duduk di kursi terdekat, atau berdiri |
| Q | berputar 360° |
| 1 / 2 | melambai / joget |

## Pakai di project three.js

```js
import { Character } from 'character-3d';

const orang = await Character.load('/character.glb');
scene.add(orang.object);

// setiap frame
orang.move(x, z, lari);   // arah di dunia, (0, 0) berarti berhenti
orang.update(dt);

// kapan saja
orang.jump();
orang.wave();
orang.dance();
orang.spin(Math.PI / 2);
orang.sit({ position: new THREE.Vector3(2, 0, 1), heading: 0 });
orang.stand();
orang.addEventListener('activity', (e) => console.log(e.activity));
```

Tinggi kursi yang pas ada di `orang.info.SitIdle.seat` (meter). Karakter tidak mengurus tabrakan; contohnya ada di `demo/main.js`.

## Animasi

`Idle`, `Walk`, `Run`, `SitDown`, `SitIdle`, `StandUp`, `Jump`, `Wave`, `Dance`. Jalan dan lari diam di tempat; kecepatan aslinya (m/detik) tersimpan di `extras.speed` tiap animasi. Nama tulang mengikuti Mixamo (`Hips`, `Spine`, `LeftArm`, ...), tetapi pose dasarnya berbeda, jadi animasi Mixamo perlu di-retarget dulu.

## Membuat ulang model

Lihat [tools/character/README.md](tools/character/README.md). Sumber data dan lisensinya ada di [CREDITS.md](CREDITS.md).
