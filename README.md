# character-3d

Karakter manusia 3D yang bisa digerakkan dan dipakai di project mana saja. Dibentuk dari gambar model sheet: wajah, rambut belah samping, kemeja hitam lengan digulung, jeans, ikat pinggang, dan sepatu.

- `assets/character.glb` (pemuda) dan `assets/penjaga-safari.glb`: model, rangka 52 tulang, 21 animasi, dan 13 bentuk wajah dalam satu file (sekitar 5 MB). Bisa dibuka di three.js, Unity, Godot, Unreal, atau Blender.
- `assets/motor-matic.glb`, `motor-trail.glb`, `becak.glb`, `mobil-hatchback.glb`, `mobil-keluarga.glb`: kendaraan dengan roda, setang, pintu, dan standar yang bergerak.
- `assets/motor-bebek-standar.glb`, `motor-bebek-pedagang.glb`, `motor-bebek-harian.glb`: motor bebek tua, polos, dengan dua bronjong bambu, dan untuk harian atau ojek kampung.
- `assets/motor-matic-ramping.glb`, `motor-anti-banjir.glb`, `motor-ojek-paket.glb`: matic ramping untuk macet, bebek trail anti banjir, dan motor ojek dengan tas kirim.
- `src/character.js`: kontrol siap pakai untuk three.js.
- `assets/motor-polisi.glb`: motor polisi. `use()` menyalakan lampu biru dan merah bergantian; bunyi sirene di demo ada di `demo/sirene.js`.
- `assets/sound-horeg.glb`: pikap yang menarik gandengan sound horeg. `use()` menyalakan pertunjukan lampu dan layar, `tempo` mengatur ketukannya, `beat` bisa disamakan dengan musik, dan gandengan ikut berbelok lewat node `Trailer`.
- `assets/spbu.glb`, `reklame-jam.glb`, dan lapak lain di kelompok "Lapak dan papan": gambar iklannya memakai material bernama `Iklan`, jadi mudah diganti. Jam di papan reklame menunjukkan waktu sebenarnya (`showTime()` untuk waktu lain).
- `src/vehicle.js`: kontrol kendaraan untuk three.js.
- `src/building.js`: bangunan yang bisa didatangi: dinding, tangga, dan bendera berkibar.
- `src/materials.js`: pori kulit, cahaya yang menembus kulit, kilau rambut dan mata, serta anyaman kain. Dipasang otomatis oleh `Character.load()`.
- `demo/`: pustaka aset (`demo/pustaka.js`: cari, saring, dan pilih) dan dunia 3D untuk mencoba semua gerakannya. Tombol "Traktir kopi" menuju teer.id/chalidade, dan `demo/pratinjau.jpg` adalah gambar yang muncul saat link dibagikan. Di layar sentuh, semua tombol selain "Lompat" ada di laci "Aksi". Aset baru didaftarkan di `demo/katalog.js`; gambarnya (`demo/gambar/<id>.webp`, tanpa latar) dibuat dengan `node tools/gambar.mjs <id>`.
- `assets/pocong.glb`, `kuntilanak.glb`: hantu, bisa `float()` (melayang). Pocong punya rangka dan gerakan sendiri: dia melompat, dan tidak bisa duduk atau memukul.
- `assets/kucing-oren.glb`: kucing berkaki empat dengan rangka dan gerakan sendiri (jalan, lari, duduk di lantai, lompat, mencakar, meregang, rebahan). Dikendalikan lewat `Character` yang sama.
- `assets/anjing-{kampung,kintamani,hitam}.glb`, `anak-anjing.glb`: anjing dengan rangka dan gerakan sendiri (jalan, lari, duduk, lompat, menggigit, meregang, makan, rebahan).
- `assets/sapi-{bali,po,limosin}.glb`, `kambing-{kacang,etawa}.glb`, `anak-kambing.glb`: ternak dengan rangka dan gerakan sendiri (jalan, lari, merumput, rebahan melipat kaki, menyeruduk). Semua hewan berkaki empat kecuali kucing dibuat dengan `tools/animal/kaki4.py`.
- `assets/ayam-{jago,betina}.glb`, `anak-ayam-{krem,belang,kuning}.glb`, `bebek-{jawa,putih}.glb`, `anak-bebek.glb`, `burung-{gereja,perkutut,kutilang}.glb`: unggas dengan rangka, sayap yang bisa dibuka, dan gerakan sendiri (jalan, lari, mematuk, merapikan bulu, mendekam). Jago bisa berkokok, burung bisa terbang dengan `float()`. Dibuat dengan `tools/animal/unggas.py`.
- `assets/komodo.glb`, `buaya`, `biawak`, `bunglon-hijau`, `tokek`, `cicak`, `cicak-terbang`, `penyu-hijau`, `kura-kura-{kotak,darat}`, `ular-{hijau,king-kobra,kobra-jawa,welang}`: reptil dengan rangka dan gerakan sendiri
- `assets/perintilan-{payung,tas,jas-hujan}.glb`: set barang musim hujan, tiap barang punya nama sendiri di dalam file
- `assets/sangkar-burung.glb`: sangkar bambu, pintunya dibuka dengan `use()`; `perch` di datanya adalah tempat burung bertengger.
- `assets/menara-kaca.glb`, `kantor-tiga-lantai.glb`, `kantor-polisi.glb`: bangunan. Lampu jendela menara menyala lewat `gedung.lights = 1` (malam) dan padam dengan 0.
- Bangunan yang bisa dimasuki: `warteg`, `kedai-kopi`, `minimarket`, `warung-bu-tini`, `sekolah-sd`, `puskesmas`, `kantor-lurah`, `masjid-kampung`, `rental-mobil`, `rumah-ibu`, `markas-pinjol`, `bengkel-tanpa-papan`, `halte-bis`, `terminal-penumpang`, `pangkalan-ojol` (tiga terakhir juga ada sebagai satu lokasi: `simpul-transit`). `gedung.use()` membuka dan menutup pintunya. `gedung.info.slots` berisi tempat parkir `[x, y, z, putar]`, `gedung.info.seats` tempat duduk.
- Properti: `koper-lawas`, `galon-air`, `tas-antar` (ketiganya bisa dibuka), `tiang-listrik`, `pohon-mangga`, `lidah-mertua`, `bougenville`, `paku-hias`, `sirih-gading`. Tiang listrik yang berjajar dengan jarak `info.spacing` (20 m) kabelnya tersambung sendiri. Sirih gading tergantung di tinggi `info.hang[1]`; tiang gantungannya node `Tiang`, boleh disembunyikan.
- `assets/warung-bu-tini.glb`: warung makan yang bisa dimasuki. `use()` membuka dan menutup pintunya, `seats` memberi tempat duduk di bangku dan mejanya untuk `character.sit()`.
- `assets/kipas-angin.glb`, `kasur-busa.glb`, `pintu-kayu.glb`, `rice-cooker.glb`, `bangku-kayu.glb`, `kursi-kayu.glb`: perabot, dikendalikan lewat `src/furniture.js`: `use()` menyalakan kipas atau membuka pintu dan tutup panci, `seats` memberi tempat duduk untuk `character.sit()`.
- `kursi-plastik`, `bangku-bakso`, `bangku-anyaman`: kursi plastik yang bisa diduduki, dan `tumpukan-kursi` untuk warung yang sudah tutup. Dibuat dengan `tools/furniture/plastik.py`.
- `payung-pelangi`, `payung-kotak`, `payung-lusuh`: payung pasar, `use()` membuka dan menutupnya. Bagian yang bentuknya lain waktu tertutup ditandai `shown: "shut"` atau `"open"` di node-nya.
- Jemuran: `jemuran-lipat` dan `jemuran-tarik` bisa dilipat dengan `use()`, `jemuran-tali` untuk gang, `jemuran-bulat` digantung di plafon.
- Toren air: `toren-atap`, `toren-menara`, `toren-gang` (kerannya mengalir dengan `use()`).
- Pikap: `pikap-bak`, `pikap-terpal`, `pikap-warung`; pintu dan bak belakangnya (`Tailgate`) bisa dibuka.
- Pendingin: `ac-dinding`, `ac-plafon`, `ac-portable`, `blower-ac`, `remote-ac`, `kipas-berdiri`, `kipas-meja`, `kipas-dinding`. `use()` menyalakannya: sirip AC terbuka dan angkanya menyala, baling-baling berputar, kipas menoleh kanan kiri. Yang punya `info.hang` (`dinding` atau `plafon`) dipasang di ketinggian `info.high`, punggungnya di z 0. Siku besi blower adalah node `Siku`, sembunyikan kalau blowernya di lantai.
- `assets/pemuda-detail.glb`: karakter pertama untuk dilihat dari dekat (238 ribu segitiga, sekitar 11 MB): pori kulit, alis dan rambut helai demi helai, mata berlapis, jahitan dan kancing, 27 bentuk wajah. Orangnya sama, tanpa gerakan, jadi pinjamkan: `Character.load('assets/pemuda-detail.glb', { clips: pemuda })`, lalu `refineMaterials(...)`. Dibuat ulang dengan `python3 tools/character/nyata.py assets/character.glb assets/pemuda-detail.glb`.
- `assets/ibu-detail.glb`, `bu-tini-detail.glb`, `bang-rompal-detail.glb`: tiga tokoh yang paling sering dilihat dari dekat, dibuat mesin yang sama dari karakter biasanya. Gerakannya juga dipinjam. Cara membuat versi detail orang lain ada di `tools/character/README.md`.
- Tab **Bedah** di demo menunjukkan cara karakter dibuat: rangka segitiga, bobot tulang, jangkauan tangan (IK), kotak UV, relief, kilap, mimik, tiga lampu, bayangan, dan fokus kamera (`demo/bedah.js`).
- `assets/pemuda-*.glb`: lemari baju karakter pertama (surjan, seragam, koko, dan lainnya). Orang dan tulangnya sama, tetapi filenya tidak membawa gerakan. Pinjamkan gerakannya: `Character.load('assets/pemuda-surjan.glb', { clips: pemuda })`.
- `assets/ringan/`: salinan ringan semua karakter untuk adegan ramai: satu mesh, satu gambar, sekitar 10 ribu segitiga, 0,4 sampai 0,8 MB. Gerakannya dipinjam dari karakter pertama: `Character.load(url, { clips: pemuda })`. Dibuat ulang dengan `python3 tools/ringan.py assets assets/ringan`.
- Rumah dan ruko untuk deretan jalan (`ruko-sempit-*`, `rumah-kampung-*`, `rumah-padat-*`, `rumah-gang-*`): hanya bagian luar, dibuat untuk diulang-ulang. Salinan ringannya di `assets/ringan/` (4 sampai 7 ribu segitiga, 0,2 sampai 0,5 MB, tanpa trotoar). Warna tembok = `color` dari material `Cat` (dan `Cat bawah`), gambar papan nama = `map` dari material `Papan` dan `Papan gantung`, jendela menyala malam hari = `emissive` putih pada material `Kaca`. Pohon peneduh `angsana` dan `ketapang-kencana` juga punya salinan ringan.
- Memukul dan menendang bisa sambil jalan atau lari: `punch()` hanya memakai badan atas, dan bisa ditambahkan di tengah `kick()`.
- `assets/film/`: salinan untuk dilihat dari dekat, misalnya di adegan cerita. Bentuk, relief kain, dan semua ekspresinya utuh, hanya penyimpanannya dirapatkan: sekitar 2 MB. Dibuat dengan `python3 tools/film.py assets assets/film ibu`; jalankan lagi kalau karakternya berubah.
- `tools/character/`, `tools/vehicle/`, `tools/building/`, `tools/furniture/`, `tools/ghost/`, dan `tools/animal/`: skrip Python yang membuat file GLB.

## Pakai di game-mu, atau suruh AI-mu

Tidak perlu clone repo ini (2 GB). Ambil hanya aset yang dibutuhkan:

```sh
curl -O https://raw.githubusercontent.com/chalidade/character-3d/main/tools/ambil.mjs
node ambil.mjs --cari motor
node ambil.mjs pemuda motor-matic --ke public/aset-3d
```

- Tutorial langkah demi langkah, termasuk pesan siap tempel untuk Claude, ChatGPT, atau Cursor: [docs/pakai.md](docs/pakai.md).
- Panduan yang dibaca asisten AI: [AGENTS.md](AGENTS.md). Daftar semua aset untuk mesin: [katalog.json](katalog.json), dibuat ulang dengan `node tools/katalog-json.mjs` setiap `demo/katalog.js` berubah.

## Coba demo

Langsung di browser: https://chalidade.github.io/character-3d/

Atau di komputer sendiri:

```sh
npm install
npm run dev      # buka alamat yang muncul
npm run build    # halaman jadi di dist/, buka lewat server web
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
| J / K | pukul / tendang |
| H / L / U | kena pukul / jatuh dan bangun / angkat tangan |
| R | naik atau turun kendaraan |
| O / B | buka tutup pintu / bagasi |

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
orang.act('Scold');       // gerakan khusus, hanya untuk yang punya (lihat Animasi)
orang.addEventListener('activity', (e) => console.log(e.activity));
```

Naik kendaraan:

```js
import { Vehicle } from 'character-3d/vehicle';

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

Kalau warna baju diganti dengan `material.clone()`, panggil `refineMaterials(orang.object)` dari `character-3d/materials` sesudahnya.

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

Lihat [tools/character/README.md](tools/character/README.md). Sumber data dan lisensinya ada di [CREDITS.md](CREDITS.md).

## Lisensi

Gratis untuk pemakaian nonkomersial dengan kredit ke chalidade. Kalau dijual atau dipakai secara komersial, perlu izin tertulis, kredit, dan royalti yang disepakati. Lengkapnya di [LICENSE.md](LICENSE.md).

## Ukuran halaman demo

Halaman GitHub Pages paling besar 1 GB. Karena itu `npm run build` menaruh model di `dist/` dalam bentuk `.pak` (`tools/pak.mjs`): bagian yang dipakai beberapa model disimpan sekali saja, sisanya dikompres. `demo/pak.js` menyusunnya kembali. Tampilannya sama: gambarnya tidak berubah satu piksel pun, letak titik hanya dibulatkan ke 0,03 mm terdekat. File `.glb` di `assets/` tidak berubah, jadi game dan proyek lain tetap memakainya seperti biasa.
