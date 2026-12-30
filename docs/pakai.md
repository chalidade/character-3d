# Cara pakai aset ini di game atau project-mu

Ada 500+ aset 3D khas Indonesia di sini. Kamu tidak perlu membuat karakter, motor, atau warung dari nol: ambil yang sudah jadi. Lihat dan coba semuanya dulu di https://chalidade.github.io/character-3d/

Ada dua cara: menyuruh AI-mu, atau memasang sendiri.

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

Contoh kendaraan, bangunan, dan daftar gerakannya ada di [AGENTS.md](../AGENTS.md) dan [README.md](../README.md).

**Engine lain.** Unity (lewat paket glTFast), Godot, Unreal, dan Blender bisa langsung membuka file GLB-nya. Model, rangka, animasi, dan ekspresi wajahnya ikut. Kode kontrolnya hanya untuk three.js.

## Syarat pakai

- Gratis untuk pemakaian nonkomersial, asal menulis kredit: `Karakter 3D oleh chalidade, https://github.com/chalidade/character-3d (CC BY-NC 4.0)`.
- Kalau hasilnya dijual atau menghasilkan uang (termasuk dari iklan), minta izin dulu. Caranya ada di [LICENSE.md](../LICENSE.md).
- Terbantu? [Traktir kopi](https://teer.id/chalidade) supaya koleksinya terus bertambah.
