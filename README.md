# character-3d

Karakter manusia 3D yang bisa digerakkan dan dipakai di project mana saja. Dibentuk dari gambar model sheet: wajah, rambut belah samping, kemeja hitam lengan digulung, jeans, ikat pinggang, dan sepatu.

- `assets/character.glb`: model, rangka 52 tulang, 9 animasi, dan 13 bentuk wajah dalam satu file (sekitar 5 MB). Bisa dibuka di three.js, Unity, Godot, Unreal, atau Blender.
- `src/character.js`: kontrol siap pakai untuk three.js.
- `src/materials.js`: pori kulit, cahaya yang menembus kulit, kilau rambut dan mata, serta anyaman kain. Dipasang otomatis oleh `Character.load()`.
- `demo/`: taman kecil untuk mencoba semua gerakan.
- `tools/character/`: skrip Python yang membuat file GLB.

## Coba demo

Langsung di browser: https://chalidade.github.io/character-3d/

Atau di komputer sendiri:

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
| F | dekatkan kamera ke wajah |
| 3 / 4 / 5 / 6 | senyum / sedih / marah / kaget |
| 7 | ngomong |

## Pakai di project three.js

```sh
npm install github:chalidade/character-3d#a140700 three
```

`a140700` adalah versi 1.0. Bisa juga salin `assets/character.glb`, `src/character.js`, `src/materials.js`, `LICENSE.md`, dan `CREDITS.md` ke project tujuan.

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
orang.express('happy');    // neutral, happy, sad, angry, surprised, thinking; null = ikut gerakan
orang.express('sad', 3);  // kembali biasa setelah 3 detik
orang.talk(4);            // mulut bergerak 4 detik
orang.addEventListener('activity', (e) => console.log(e.activity));
```

Tinggi kursi yang pas ada di `orang.info.SitIdle.seat` (meter). Karakter tidak mengurus tabrakan; contohnya ada di `demo/main.js`.

Kalau warna baju diganti dengan `material.clone()`, panggil `refineMaterials(orang.object)` dari `character-3d/materials` sesudahnya.

## Pakai di engine lain

Impor `assets/character.glb` seperti model biasa (Godot dan Blender langsung bisa, Unity lewat paket glTFast, Unreal lewat glTF Importer). Model, rangka, animasi, ekspresi, dan teksturnya ikut. Kontrol gerak dan efek di `src/` hanya untuk three.js, jadi di engine lain perlu dibuat ulang.

## Animasi

`Idle`, `Walk`, `Run`, `SitDown`, `SitIdle`, `StandUp`, `Jump`, `Wave`, `Dance`. Jalan dan lari diam di tempat; kecepatan aslinya (m/detik) tersimpan di `extras.speed` tiap animasi. Nama tulang mengikuti Mixamo (`Hips`, `Spine`, `LeftArm`, ...), tetapi pose dasarnya berbeda, jadi animasi Mixamo perlu di-retarget dulu.

## Ekspresi

Model punya 13 bentuk wajah (morph target): `blinkL`, `blinkR`, `eyesWide`, `squint`, `browUp`, `browInnerUp`, `browDown`, `smile`, `frown`, `mouthOpen`, `mouthWide`, `pucker`, `sneer`. Campuran untuk tiap ekspresi ada di `EXPRESSIONS` di `src/character.js`. Kedipan jalan sendiri.

## Tampilan realistis

Hasil terbaik butuh `scene.environment` dari foto HDR, satu `DirectionalLight` dengan bayangan, dan renderer dengan `antialias: true` (ujung rambut memakainya). Contohnya ada di `demo/main.js`. Relief kulit, kilap kulit, dan bayangan di lipatan tersimpan di GLB, jadi ikut terbawa ke engine lain. Efek di `src/materials.js` hanya untuk three.js.

## Membuat ulang model

Lihat [tools/character/README.md](tools/character/README.md). Sumber data dan lisensinya ada di [CREDITS.md](CREDITS.md).

## Lisensi

Gratis untuk pemakaian nonkomersial dengan kredit ke chalidade. Kalau dijual atau dipakai secara komersial, perlu izin tertulis, kredit, dan royalti yang disepakati. Lengkapnya di [LICENSE.md](LICENSE.md).
