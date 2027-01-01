# Catatan teknis

## Pakai di project three.js

Cara termudah: ambil file yang dibutuhkan dengan `tools/ambil.mjs` (lihat [pakai.md](pakai.md)). Bisa juga salin `assets/character.glb`, `src/character.js`, `src/materials.js`, `LICENSE.md`, dan `CREDITS.md` ke project tujuan.

```js
import { Character } from './aset-3d/src/character.js';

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
orang.act('Scold');       // gerakan khusus, hanya untuk yang punya (lihat Animasi)
orang.addEventListener('activity', (e) => console.log(e.activity));
```

Naik kendaraan:

```js
import { Vehicle } from './aset-3d/src/vehicle.js';

const motor = await Vehicle.load('/motor-matic.glb');
scene.add(motor.object);
orang.ride(motor.body, 'RideScooter', motor.info.seat); // RideTrail, Pedal (becak), Drive (mobil)
motor.parked = false;
motor.speed = 6;     // m/detik
motor.steer = 0.3;   // -1 kanan, 1 kiri
motor.update(dt, orang); // setiap frame, sebelum orang.update(dt)
orang.leave();       // turun
```

`orang.crawl()` membuat karakter merangkak dan `orang.sitFloor()` duduk di lantai, kalau klipnya ada.

Tinggi kursi yang pas ada di `orang.info.SitIdle.seat` (meter). Karakter tidak mengurus tabrakan; contohnya ada di `demo/main.js`.

Kalau warna baju diganti dengan `material.clone()`, panggil `refineMaterials(orang.object)` dari `src/materials.js` sesudahnya.

## Gerak alami (`Motion`)

Klip saja membuat kaki terpeleset, badan kaku, dan pergantian gerakan terasa patah. `src/motion.js` adalah lapisan di atas klip yang memperbaikinya. Pemakaiannya satu baris, dan tanpa itu `Character` bergerak seperti biasa:

```js
import { Motion } from './aset-3d/src/motion.js';

new Motion(orang, { ground: (x, z, y) => tinggiLantai(x, z, y) }); // ground boleh dikosongkan kalau lantainya rata di 0
```

Setelah itu `orang.update(dt)` mengurus semuanya. Yang dikerjakan:

| Hal | Hasilnya |
| --- | --- |
| Gait, stride warping | Irama dan panjang langkah mengikuti kecepatan, dari pelan sampai lari |
| Foot locking | Telapak yang menapak tetap di tempatnya |
| Counter rotation, kinetic chain | Dada berputar melawan pinggul; pukulan dan tendangan mulai dari pinggul, lalu dada, lalu tangan |
| Overlapping action, additive lean | Kepala dan tangan menyusul badan; badan condong saat mulai jalan, mengerem, dan berbelok |
| Anticipation, hang time, landing recovery | Menekuk dulu sebelum lompat, sedikit lebih lama di puncak, lutut menahan saat mendarat |
| Surface normal | Tiap kaki mencari tinggi lantainya sendiri dan mengikuti kemiringan |
| Hand IK | `motion.hand('Left', titik, normal)` menaruh telapak di sebuah titik, `null` melepasnya |
| Motion warping | `motion.warp({ position, heading, seconds })` membawa badan tepat ke satu tempat; `sit()` memakainya sendiri |
| Inertialization | Pergantian gerakan halus tanpa loncatan |
| Active ragdoll | `hit()` dan `fall()` mendorong badan sungguhan, lalu otot mengembalikannya. `motion.push(vektor)` untuk dorongan sendiri |

Gerakan tambahan:

- **Mendarat di atas benda:** selagi melompat, `motion.height` adalah tinggi kakinya di atas `position.y`. Beri tahu tinggi lantai atau benda di bawahnya dengan `motion.settle(y)` setiap frame: dia mendarat di situ tanpa tersentak. Nilainya `false` kalau dia tidak sedang melompat.
- **Memanjat:** `motion.climb(tujuan, tepi)`: telapak di tepi benda, satu lutut naik, lalu berdiri di `tujuan`.
- **Menunduk dan jongkok:** `motion.posture('duck')`, `motion.posture('crouch')`, `motion.posture(null)`. Jalannya ikut pelan, dan `motion.tall` bagian tinggi badan yang tersisa.
- **Kombo:** panggil `orang.punch()` atau `orang.kick()` lagi selagi atau sesaat sesudah serangan sebelumnya. Urutannya: lurus kanan, lurus kiri, hook, uppercut; tendangan depan kanan, kiri, tendangan samping, tendangan putar. Boleh dicampur. Yang kiri dicerminkan dari gerakan yang sama, jadi tidak ada berkas tambahan. `orang.blow` berisi serangan yang sedang berjalan.
- **Lompat dua kali:** panggil `orang.jump()` sekali lagi selagi di udara. Lompat sambil lari sudah termasuk: `orang.move(x, z, true)` lalu `orang.jump()`.
- **Membawa benda:** `motion.carry(benda, [lebar, tinggi, tebal])` membuat orangnya jongkok, mengangkat, dan membawanya dengan dua tangan. `motion.putDown()` menaruhnya, `motion.drop()` menjatuhkannya, `motion.carrying` benda yang sedang dipegang. Titik asal benda ada di tengah alasnya, dan orangnya berdiri di depannya.

- **Batas sendi:** lutut dan siku hanya menekuk ke arah yang wajar, pergelangan lurus saat pukulan kena, dan tidak ada sendi yang meloncat dalam satu gambar. Ini jalan sendiri.
- **Sendi tidak mengecil:** `src/skin.js` mencampur putaran tulang (dual quaternion), bukan matriksnya. `motion.skin.on = false` untuk membandingkan.
- **Mengambil benda:** sisi kiri dan kanan benda diraba dari bentuk yang terlihat, jadi tangan menempel juga pada benda yang bukan kotak.

Bulu hewan, hanya untuk hewan yang dekat kamera:

```js
const bulu = new Fur(kucing.object, { length: 0.02, shells: 16 }); // di HP cukup 8
bulu.update(dt); // setiap frame
```

Benda yang padat diukur dari bentuk yang terlihat dengan `src/solid.js`, untuk apa saja sampai setinggi 3,2 meter:

```js
const bangku = new Solid(benda);
bangku.keepOut(orang.position, 0.24, tinggiKaki, 1.6 * orang.motion.tall); // tidak bisa ditembus
bangku.topAt(x, z, tinggiKaki + 0.2);                                       // permukaan yang bisa dipijak, atau null
bangku.clear(mata, arah, 5);                                                // jarak bebas untuk kamera
```

### Berkelahi (`Fight`)

```js
import { Fight } from './aset-3d/src/fight.js';
import { Sway } from './aset-3d/src/sway.js';

const laga = new Fight([pemain, lawan]);          // dua-duanya sudah punya Motion
laga.addEventListener('hit', (e) => suara(e.blow)); // e.by, e.who, e.part, e.point, e.force, e.guarded; isi e.down = true supaya dia jatuh
const kain = new Sway(pemain.object, pemain.motion.skin);

laga.update(dt);  // menggantikan pemain.update(dt) dan lawan.update(dt)
kain.update(dt);
pemain.motion.ready = Boolean(laga.near(pemain, 3)); // kuda-kuda
```

Semua keinginan pemain lewat `laga`, karena dia yang tahu kapan orangnya bisa bergerak:

```js
laga.press(pemain, 'punch');            // juga 'kick', 'low' (sapuan bawah), 'throw' (bantingan); disimpan 0,15 detik kalau terlalu cepat
laga.block(pemain, true, bawah);        // panggil tiap frame selama ditahan; `bawah` untuk serangan ke kaki
laga.dodge(pemain, maju, samping);      // -1..1, samping ke kirinya
laga.phase(pemain);                     // { name: 'startup' | 'active' | 'recovery', left, missed }
laga.of(pemain);                        // { health, stamina, … } 0..1

const otak = new Brain(laga, lawan, { style: 'rushdown', level: 'sedang' }); // src/brain.js
otak.update(dt); laga.update(dt);       // urutannya begini
```

| Hal | Aturannya |
| --- | --- |
| Meleset, ditangkis | Pemulihan 0,17 dan 0,13 detik lebih lama, jadi bisa dibalas |
| Tangkis | `BLOWS[…].level`: 'high' dan 'mid' ditahan berdiri, 'low' ditahan jongkok. Mulai kurang dari 0,15 detik sebelum kena: tangkisan pas, penyerang terbuka setengah detik |
| Bantingan | Lewat punggung: dia berputar, membungkuk, dan lawan jatuh telentang di depannya. Menembus tangkisan; kalah dari langkah samping dan dari pukulan |
| Stamina | Serangan, langkah, dan tangkisan memakainya; habis saat menangkis berarti tangkisan jebol |
| Dorongan | Yang kena terdorong; kalau punggungnya mentok, penyerangnya yang mundur |
| Batas kombo | Empat pukulan beruntun, makin lama makin lemah; yang keempat melempar atau menjatuhkan, lalu 0,95 detik dia tidak bisa kena |
| Lawan | `LEVELS` (jeda reaksi, salah tebak, kombo lepas) dan `STYLES` (jarak, pilihan serangan) di `src/brain.js`. Dia ingat delapan serangan terakhir pemain |

| Hal | Hasilnya |
| --- | --- |
| Silhouette | Satu garis dari kaki belakang sampai kepalan; kuda-kuda badan menyamping; di demo kamera melihat dari samping |
| Deformation topology | `denser(orang.object)` dari `src/skin.js` menambah baris titik di sendi, bentuk diamnya tetap |
| Center of gravity | Saat menendang, pinggul bergeser sampai titik berat ada di atas kaki tumpuan |
| Anticipation, follow-through | Ancang-ancang lambat, pukulan cepat, badan lewat sedikit lalu kembali |
| Smear, scale distortion | Kepalan dan kaki yang cepat meninggalkan jejak pendek (paling jauh 3 cm) dan membesar sedikit; bagian yang kena tertekan |
| Freeze frame | Keduanya berhenti 0,05 sampai 0,14 detik, tergantung kerasnya |
| IK/FK switching | Gerakan rekaman berpindah ke titik sasaran menjelang kena, lalu kembali (`motion.aim`) |
| Cloth, hair | Ujung baju, lengan, celana, dan rambut menyusul badan. Dihitung di kartu grafis, sekitar sepuluh pegas per orang |
| Hitbox, hurtbox | 12 hurtbox per orang, diukur dari bentuk badannya; hitbox cuma di kepalan atau kaki, cuma aktif sekitar saat kena. `FightView` menggambarnya |
| Root motion | Tiap serangan melangkah sejauh yang dibutuhkan, kaki belakang menyusul |

Yang lain:

- `motion.blocked(x, z, dt, jarak)` dipanggil setelah tabrakan dengan pergeseran akibat dinding. Orangnya berhenti melangkah di tempat dan menaruh tangan di dinding. `jarak(arah)` memberi jarak ke dinding, atau `null`.
- `motion.enabled = false` mematikannya pelan-pelan, `motion.paused = true` memberi klip polos untuk satu `update` (untuk adegan yang mengatur pose sendiri).
- `motion.airborne = true` selama badan dibawa kode lain, misalnya memanjat. `motion.reset()` setelah orangnya dipindah jauh.
- `new Motion(orang, { detail: 1 })` lebih ringan, untuk orang di sekitar pemain.
- Hewan, hantu yang melayang, dan rangka lain yang tidak lengkap dilewati (`motion.ok` bernilai `false`).

Tombol laptop saat lawan latihan: U dan I pukul (ringan, kuat), J dan K tendang (ringan, kuat), O atau U + J banting, S + J sapuan bawah, mundur atau tahan L menangkis, arah diketuk dua kali menghindar.

Di demo, tombol **Gerak alami** menyalakan dan mematikannya supaya bedanya kelihatan. Di sisi taman ada tangga dan tanjakan kecil untuk mencobanya.

## Pakai di engine lain

Impor `assets/character.glb` seperti model biasa (Godot dan Blender langsung bisa, Unity lewat paket glTFast, Unreal lewat glTF Importer). Model, rangka, animasi, ekspresi, dan teksturnya ikut. Kontrol gerak dan efek di `src/` hanya untuk three.js, jadi di engine lain perlu dibuat ulang.

## Animasi

`Idle`, `Walk`, `Run`, `SitDown`, `SitIdle`, `StandUp`, `Jump`, `Wave`, `Dance`, `Punch`, `Kick`, `HitReact`, `Fall`, `Lying`, `GetUp`, `HandsUp`, `RideScooter`, `RideTrail`, `Pedal`, `Drive`. Jalan dan lari diam di tempat; kecepatan aslinya (m/detik) tersimpan di `extras.speed` tiap animasi. Nama tulang mengikuti Mixamo (`Hips`, `Spine`, `LeftArm`, ...), tetapi pose dasarnya berbeda, jadi animasi Mixamo perlu di-retarget dulu.

Gerakan khusus, dipanggil dengan `act(nama)` dan bernilai `false` kalau orangnya tidak punya: `Scold` (ibu kos), `Cheer` (wisudawan, wisudawati, sambil mengangkat ijazah), `Salute` (manusia silver), `Direct`, `Phone`, `Count` (tukang parkir), `Greet` (memberi salam: Ibu, Bapak petani, ibu belanja), `Selfie` dan `Peace` (mbak-mbak muda: foto selfie dan pose dua jari), `Sweep` (Ibu menyapu), `Hoe` (Bapak petani mencangkul), `Smoke` (Om Gun merokok). Barang yang selalu dibawa (`Bawaan_*`: tas belanja, karung) disembunyikan saat kedua tangan dipakai, misalnya naik motor. Barang di tangan hanya muncul selama gerakan itu. Anak-anak tidak punya gerakan berkelahi, terluka, atau mengemudi.

## Ekspresi

Model punya 13 bentuk wajah (morph target): `blinkL`, `blinkR`, `eyesWide`, `squint`, `browUp`, `browInnerUp`, `browDown`, `smile`, `frown`, `mouthOpen`, `mouthWide`, `pucker`, `sneer`. Campuran untuk tiap ekspresi ada di `EXPRESSIONS` di `src/character.js`. Kedipan jalan sendiri.

## Tampilan realistis

Hasil terbaik butuh `scene.environment` dari foto HDR, satu `DirectionalLight` dengan bayangan, dan renderer dengan `antialias: true` (ujung rambut memakainya). Contohnya ada di `demo/main.js`. Relief kulit, kilap kulit, dan bayangan di lipatan tersimpan di GLB, jadi ikut terbawa ke engine lain. Efek di `src/materials.js` hanya untuk three.js.

## Membuat ulang model

Lihat [tools/character/README.md](../tools/character/README.md). Sumber data dan lisensinya ada di [CREDITS.md](../CREDITS.md).

## Ukuran halaman demo

Halaman GitHub Pages paling besar 1 GB. Karena itu `npm run build` menaruh model di `dist/` dalam bentuk `.pak` (`tools/pak.mjs`): bagian yang dipakai beberapa model disimpan sekali saja, sisanya dikompres. `demo/pak.js` menyusunnya kembali. Tampilannya sama: gambarnya tidak berubah satu piksel pun, letak titik hanya dibulatkan ke 0,03 mm terdekat. File `.glb` di `assets/` tidak berubah, jadi game dan proyek lain tetap memakainya seperti biasa.

## Tombol di demo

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
| J / K | pukul / tendang |
| H / L / U | kena pukul / jatuh dan bangun / angkat tangan |
| R | naik atau turun kendaraan |
| O / B | buka tutup pintu / bagasi |
