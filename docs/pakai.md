# Cara pakai aset ini di game atau project-mu

Ada 500+ aset 3D khas Indonesia di sini. Kamu tidak perlu membuat karakter, motor, atau warung dari nol: ambil yang sudah jadi. Lihat dan coba semuanya dulu di https://3d.covatom.com/

**Boleh dipakai untuk apa?** Gratis dipakai, termasuk untuk karya yang kamu jual, asal menulis kredit. Yang tidak boleh: menjual aset 3D-nya. [Lihat contohnya](#syarat-pakai).

Ada dua cara: menyuruh AI-mu, atau memasang sendiri. Kalau kamu memakai Claude di browser (claude.ai, juga yang gratis), ikuti [panduan yang lebih pendek ini](claude-web.md).

## Cara 1: suruh AI-mu (Claude, ChatGPT, Cursor, dan lainnya)

Buka project-mu di asisten AI yang bisa menjalankan perintah (misalnya Claude Code atau Cursor), lalu tempel pesan ini. Ganti bagian dalam kurung siku dengan kebutuhanmu.

```text
Pakai aset 3D dari repo https://github.com/chalidade/character-3d untuk project ini.
Baca dulu panduannya di https://raw.githubusercontent.com/chalidade/character-3d/main/AGENTS.md
dan daftar asetnya di https://raw.githubusercontent.com/chalidade/character-3d/main/katalog.json
Jangan clone repo-nya, ambil hanya file yang dibutuhkan.

Yang saya mau: [contoh: karakter utama yang bisa jalan dan lari, satu motor yang bisa dinaiki, dan warung di pinggir jalan].
Tambahkan juga kredit untuk chalidade di halaman kredit.
```

AI-mu akan mencari aset yang cocok, mengunduhnya, dan memasang kodenya. Kalau AI-mu hanya bisa mengobrol (tidak bisa menjalankan perintah), pesan yang sama tetap bisa dipakai: dia akan memberi langkah dan kode yang tinggal kamu salin.

Supaya AI-mu selalu ingat, simpan tiga baris pertama pesan di atas ke file aturan project-mu, misalnya `CLAUDE.md` atau `AGENTS.md`.

## Cara 2: pasang sendiri

Yang dibutuhkan: [Node.js](https://nodejs.org) versi 18 atau lebih baru.

**1. Ambil alat pengunduhnya** (satu file kecil):

```sh
curl -O https://raw.githubusercontent.com/chalidade/character-3d/main/tools/ambil.mjs
```

**2. Cari aset yang kamu mau:**

```sh
node ambil.mjs --cari motor
node ambil.mjs --jenis hantu
```

Kata pertama di tiap baris adalah id asetnya. Gambar semua aset ada di halaman demo.

**3. Unduh ke project-mu:**

```sh
node ambil.mjs pemuda motor-matic warung-bu-tini --ke public/aset-3d
```

File modelnya (GLB), kode kontrolnya, dan file lisensi masuk ke folder itu.

**4. Pakai.** Untuk three.js, pasang dulu `npm install three`, lalu:

```js
import { Character } from './aset-3d/src/character.js';

const orang = await Character.load('/aset-3d/character.glb');
scene.add(orang.object);

// setiap frame
orang.move(x, z, lari);
orang.update(dt);
```

Contoh kendaraan, bangunan, dan daftar gerakannya ada di [AGENTS.md](../AGENTS.md) dan [teknis.md](teknis.md).

**Engine lain.** Unity (lewat paket glTFast), Godot, Unreal, dan Blender bisa langsung membuka file GLB-nya. Model, rangka, animasi, dan ekspresi wajahnya ikut. Kode kontrolnya hanya untuk three.js.

## Syarat pakai

Gratis dipakai, termasuk untuk karya yang kamu jual, asal menulis kredit. Yang tidak boleh: menjual aset 3D-nya.

| ✅ Boleh | ❌ Tidak boleh |
| --- | --- |
| Menjual **game** yang di dalamnya ada motor dari sini | Menjual **file motornya** (GLB, FBX, Blender, atau format lain) |
| Dapat uang dari iklan atau langganan di game dan aplikasimu | Mengunggah asetnya ke toko aset untuk dijual |
| Membuat video, film, atau iklan berbayar yang menampilkan asetnya | Memasukkan asetnya ke paket model atau template berbayar |
| Memakainya di pekerjaan klien yang dibayar | Mengganti warna atau bentuknya, lalu menjual modelnya |
| Membagikan asetnya gratis, dengan lisensi dan kreditnya | Menjual mainan atau patung cetak 3D dari modelnya tanpa izin |
| Mencetak 3D modelnya untuk dipakai sendiri | Mengaku sebagai pembuat asetnya |

**Cara gampang mengingatnya:** kalau yang dibeli orang adalah karya jadimu, boleh. Kalau yang dibeli adalah file 3D-nya, tidak boleh. Satu pengecualian: barang cetak 3D dari modelnya, misalnya mainan, baru boleh dijual setelah dapat izin.

Tidak ada royalti, dan selain untuk menjual barang cetak 3D tidak perlu minta izin. Kredit yang ditulis:

```text
Aset 3D oleh chalidade, https://github.com/chalidade/character-3d
```

Lengkapnya di [LICENSE.md](../LICENSE.md).

Terbantu? [Traktir kopi](https://teer.id/chalidade) supaya koleksinya terus bertambah.
