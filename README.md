<p align="center">
<a href="https://3d.covatom.com/"><img src="docs/kartu/utama.svg" width="100%" alt="500+ aset 3D khas Indonesia, siap masuk ke game-mu"></a>
</p>

<p align="center">
<a href="https://3d.covatom.com/"><img src="docs/kartu/coba.svg" width="32%" alt="Coba: lihat semua aset langsung di browser"></a>
<a href="#pasang"><img src="docs/kartu/pasang.svg" width="32%" alt="Pasang: ambil asetnya dengan satu perintah"></a>
<a href="https://teer.id/chalidade"><img src="docs/kartu/kopi.svg" width="32%" alt="Dukung: traktir kopi"></a>
</p>

<p align="center">
<a href="https://3d.covatom.com/video/peluncuran.mp4"><img src="docs/video/cuplikan.webp" width="100%" alt="Video peluncuran: karakter joget, motor dinaiki, damkar, hantu, hewan, dan warung. Klik untuk menonton lengkap dengan suara."></a>
<br><sub><a href="https://3d.covatom.com/video/peluncuran.mp4">▶ Tonton video lengkapnya, 42 detik dengan suara</a></sub>
</p>

Mau bikin game atau adegan 3D berlatar Indonesia? Orang, warung, angkot, sampai kuntilanaknya sudah ada di sini. Kamu tinggal ambil, lalu pakai. Semua modelnya berformat GLB, dan karakternya sudah punya rangka, animasi, serta ekspresi wajah.

<a name="isi"></a>

<p align="center"><img src="docs/kartu/judul-isi.svg" width="100%" alt="Ada apa saja di dalamnya"></p>

<!-- isi:mulai -->
<p align="center">
<a href="https://3d.covatom.com/"><img src="docs/kartu/jenis-karakter.svg" width="49.3%" alt="83 Karakter: Warga, pedagang, pegawai"></a>
<a href="https://3d.covatom.com/"><img src="docs/kartu/jenis-baju.svg" width="49.3%" alt="11 Lemari baju Pemuda: Baju ganti si Pemuda"></a>
</p>
<p align="center">
<a href="https://3d.covatom.com/"><img src="docs/kartu/jenis-hantu.svg" width="49.3%" alt="33 Hantu: Pocong sampai rangda"></a>
<a href="https://3d.covatom.com/"><img src="docs/kartu/jenis-hewan.svg" width="49.3%" alt="39 Hewan: Kucing, sapi, komodo"></a>
</p>
<p align="center">
<a href="https://3d.covatom.com/"><img src="docs/kartu/jenis-kendaraan.svg" width="49.3%" alt="45 Kendaraan: Becak, angkot, damkar"></a>
<a href="https://3d.covatom.com/"><img src="docs/kartu/jenis-bangunan.svg" width="49.3%" alt="109 Bangunan: Warung, ruko, sekolah"></a>
</p>
<p align="center">
<a href="https://3d.covatom.com/"><img src="docs/kartu/jenis-lapak.svg" width="49.3%" alt="43 Lapak dan papan: Gerobak dan reklame"></a>
<a href="https://3d.covatom.com/"><img src="docs/kartu/jenis-perabot.svg" width="49.3%" alt="27 Perabot: Kipas, kursi, jemuran"></a>
</p>
<p align="center">
<a href="https://3d.covatom.com/"><img src="docs/kartu/jenis-properti.svg" width="49.3%" alt="54 Properti: Pohon, tiang, galon"></a>
<a href="https://3d.covatom.com/"><img src="docs/kartu/jenis-perintilan.svg" width="49.3%" alt="62 Perintilan: Set barang kecil"></a>
</p>
<!-- isi:selesai -->

Semuanya bisa dicari dan dicoba dulu di **[halaman demo](https://3d.covatom.com/)**: jalankan orangnya, naiki motornya, atau bedah modelnya.

<a name="claude"></a>

<p align="center"><img src="docs/kartu/judul-claude.svg" width="100%" alt="Suruh Claude yang mengerjakan. Bisa juga ChatGPT, Cursor, atau Copilot."></p>

<p align="center">
<img src="docs/kartu/langkah-1.svg" width="32%" alt="1. Buka project-mu di Claude Code atau AI lain yang bisa menjalankan perintah">
<img src="docs/kartu/langkah-2.svg" width="32%" alt="2. Tempel pesannya, ganti bagian dalam kurung siku dengan yang kamu mau">
<img src="docs/kartu/langkah-3.svg" width="32%" alt="3. Langsung mainkan: AI mencari, mengunduh, dan memasang asetnya">
</p>

Salin pesan ini (tombol salin ada di pojok kanan atas kotaknya):

```text
Pakai aset 3D dari https://github.com/chalidade/character-3d untuk project ini.
Baca dulu panduannya: https://raw.githubusercontent.com/chalidade/character-3d/main/AGENTS.md
Jangan clone repo-nya, ambil hanya file yang dibutuhkan.

Yang saya mau: [pemuda naik motor ke warung, lalu Bu Tini melambai].
Tulis juga kredit untuk chalidade di halaman kredit.
```

Claude akan membaca [panduan khusus AI](AGENTS.md) dan [daftar semua aset](katalog.json), jadi dia tahu file mana yang dipakai dan cara menggerakkannya.

**Pakai Claude di browser, termasuk yang gratis?** Ada pesan khusus yang hasilnya satu halaman siap main, tanpa mengunduh aset: **[Pakai di Claude web](docs/claude-web.md)**.

**Supaya selalu ingat**, simpan baris ini di `CLAUDE.md` project-mu (atau `AGENTS.md` untuk AI lain):

```text
Untuk aset 3D, pakai https://github.com/chalidade/character-3d dan ikuti AGENTS.md di sana.
```

<a name="pasang"></a>

<p align="center"><img src="docs/kartu/judul-pasang.svg" width="100%" alt="Pasang sendiri, butuh Node.js 18 atau lebih baru"></p>

Tidak perlu clone (repo ini sekitar 2 GB). Buka terminal di folder project-mu.

**1. Ambil pengunduhnya**, satu file kecil:

```sh
curl -O https://raw.githubusercontent.com/chalidade/character-3d/main/tools/ambil.mjs
```

**2. Cari aset yang kamu mau.** Kata pertama di tiap baris hasilnya adalah id aset:

```sh
node ambil.mjs --cari motor
```

**3. Unduh**, boleh beberapa sekaligus:

```sh
node ambil.mjs pemuda motor-matic warung-bu-tini --ke public/aset-3d
```

Model, kode kontrol, dan lisensinya langsung masuk ke folder itu.

<a name="pakai"></a>

<p align="center"><img src="docs/kartu/judul-pakai.svg" width="100%" alt="Pakai di game-mu, dengan three.js atau engine lain"></p>

**three.js.** Jalankan `npm install three`, pindahkan folder `public/aset-3d/src` ke kode project-mu, lalu:

```js
import { Character } from './aset-3d/src/character.js';
import { Vehicle } from './aset-3d/src/vehicle.js';

const pemuda = await Character.load('/aset-3d/character.glb');
const motor = await Vehicle.load('/aset-3d/motor-matic.glb');
scene.add(pemuda.object, motor.object);

pemuda.wave();                 // melambai; ada juga jump(), dance(), sit(), talk()
pemuda.express('happy');       // tersenyum

pemuda.ride(motor.body, 'RideScooter', motor.info.seat);   // naik motor
motor.parked = false;
motor.speed = 6;               // meter per detik

// di setiap frame
motor.update(dt, pemuda);
pemuda.update(dt);
```

**Unity, Godot, Unreal, Blender.** Buka file GLB-nya seperti model biasa. Rangka, animasi, ekspresi, dan teksturnya ikut. Kode kontrolnya hanya untuk three.js.

| Mau tahu lebih banyak? | |
| --- | --- |
| [Tutorial lengkap](docs/pakai.md) | dari memilih aset sampai muncul di layar |
| [Pakai di Claude web](docs/claude-web.md) | satu pesan, langsung jadi halaman 3D, juga di paket gratis |
| [Catatan teknis](docs/teknis.md) | animasi, ekspresi, cahaya, naik kendaraan |
| [Penjelasan tiap aset](docs/aset.md) | mana yang bisa dibuka, dinyalakan, atau diduduki |
| [Membuat model sendiri](tools/character/README.md) | alat yang dipakai untuk membuat karakternya |

<a name="lisensi"></a>

<p align="center"><img src="docs/kartu/judul-lisensi.svg" width="100%" alt="Lisensi: gratis, boleh komersial"></p>

**Gratis dipakai, termasuk untuk karya yang kamu jual, asal menulis kredit. Yang tidak boleh: menjual aset 3D-nya.**

| ✅ Boleh | ❌ Tidak boleh |
| --- | --- |
| Menjual **game** yang di dalamnya ada motor dari sini | Menjual **file motornya** (GLB, FBX, Blender, atau format lain) |
| Dapat uang dari iklan atau langganan di game dan aplikasimu | Mengunggah asetnya ke toko aset untuk dijual |
| Membuat video, film, atau iklan berbayar yang menampilkan asetnya | Memasukkan asetnya ke paket model atau template berbayar |
| Memakainya di pekerjaan klien yang dibayar | Mengganti warna atau bentuknya, lalu menjual modelnya |
| Membagikan asetnya gratis, dengan lisensi dan kreditnya | Menjual mainan atau patung cetak 3D dari modelnya tanpa izin |
| Mencetak 3D modelnya untuk dipakai sendiri | Mengaku sebagai pembuat asetnya |

**Cara gampang mengingatnya:** kalau yang dibeli orang adalah karya jadimu, boleh. Kalau yang dibeli adalah file 3D-nya, tidak boleh. Satu pengecualian: barang cetak 3D dari modelnya, misalnya mainan, baru boleh dijual setelah dapat izin.

Tidak ada royalti, dan selain untuk menjual barang cetak 3D tidak perlu minta izin. Cukup tulis kredit ini di tempat yang terlihat, misalnya layar kredit atau deskripsi:

```text
Aset 3D oleh chalidade, https://github.com/chalidade/character-3d
```

Lengkapnya di [LICENSE.md](LICENSE.md) ([English](LICENSE.md#in-english)). Bahan dari pihak lain ada di [CREDITS.md](CREDITS.md).

---

<p align="center">Terbantu? <a href="https://teer.id/chalidade"><b>Traktir kopi</b></a> supaya koleksinya terus bertambah, atau beri bintang di repo ini.</p>

<sub>Menjalankan demo di komputer sendiri: <code>npm install</code>, lalu <code>npm run dev</code>. Setelah menambah aset di <code>demo/katalog.js</code>: <code>node tools/gambar.mjs &lt;id&gt;</code>, <code>node tools/katalog-json.mjs</code>, <code>node tools/kartu.mjs</code>, <code>node tools/paket.mjs</code>, lalu <code>npm test</code>.</sub>
