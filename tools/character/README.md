# Pembuat karakter

`build.py` menyusun `character.glb` dari data CC0 dan gambar model sheet.

1. `face.py` menggeser titik wajah model supaya cocok dengan potret depan, lalu mengecat potret itu ke tekstur kulit. Titik wajahnya ada di bagian `portrait` file setelan.
2. `outfit.py` menggulung lengan, memasukkan kemeja, menambah ikat pinggang, dan mewarnai pakaian.
3. `hair.py` membuat helai rambut belah samping.
4. `anim.py` dan `clips.py` memindahkan rekaman gerak CMU ke rangka karakter.

```sh
pip install numpy scipy pillow trimesh embreex
mkdir src && cd src
git clone --depth 1 https://github.com/makehumancommunity/makehuman
git clone --depth 1 https://github.com/makehumancommunity/mpfb2
git clone --depth 1 https://github.com/una-dinosauria/cmu-mocap
git clone --depth 1 https://github.com/vidya-hub/makehuman-core   # cermin aset MakeHuman lengkap dengan teksturnya
cd ..
python build.py --character characters/pemuda.json --src src --sheet model-sheet.jpeg --out ../../assets/character.glb
```

Gambar model sheet tidak disimpan di repo ini.

## Setelan karakter

Semua angka milik satu orang ada di `characters/<nama>.json`. `characters/pemuda.json` adalah karakter pertama yang sudah disetujui; dengan sheet yang sama hasilnya persis `assets/character.glb`. Jangan diubah, salin untuk karakter baru.

| Bagian | Isi |
| --- | --- |
| `scale`, `head` | ukuran badan, dan besar kepala terhadap model dasar |
| `targets` | bentuk dasar MakeHuman (umur, ras, otot, bahu) dan kekuatannya |
| `slim` | seberapa banyak badan, perut, dan dada dirampingkan |
| `arms`, `legs` | tebal di tiap sendi, tambahan panjang tiap tulang, ukuran tangan |
| `shirt`, `jeans`, `belt` | warna (0 sampai 1), batas gulungan lengan, tebal lengan baju, garis bahu |
| `eyes` | warna iris; `glow` untuk mata hantu yang menyala |
| `wear` | nama baju di `wear.py`, dipotong mengikuti badan; menggantikan `shirt`, `jeans`, `belt` |
| `clips` | gerakan tambahan di luar yang standar, misalnya `Float` (melayang) |
| `portrait` | letak wajah di sheet (`corner`, `zoom`), titik mata, hidung, mulut (`landmarks`), garis rahang, area kulit, dan seberapa jauh garis gambar dihapus (`ink`) |

### Membuat karakter baru

1. Siapkan model sheet dengan potret depan yang jelas.
2. Salin `pemuda.json`, lalu ukur ulang bagian `portrait` dari potret baru. Titiknya dalam piksel potongan potret yang sudah diperbesar `zoom` kali.
3. Sesuaikan bentuk badan dan warna, lalu jalankan `build.py` dengan `--out` ke nama file lain.
4. Bandingkan dengan sheet dari depan dan samping.

`characters/penjaga-safari.json` adalah karakter kedua (hasilnya `assets/penjaga-safari.glb`). Setelan tambahan yang dipakainya, semuanya opsional:

- `portrait.smile`: potret tersenyum dengan gigi digambar ulang jadi mulut tertutup. `portrait.even`, `broad_jaw`, `nostrils`, `lid`, `lower_lash` untuk merapikan potret. `portrait.teeth_back` menarik gigi ke balik bibir yang lebih tipis. `portrait.clean` menghapus noda di pelipis, rahang, dan depan telinga. `portrait.button_nose` membuat hidung kecil dan membulat seperti bayi, `portrait.warm` menghangatkan warna kulit yang terlalu pucat.
- `shirt.short`: lengan pendek, berakhir di bagian ini dari lengan atas. `undershirt`: kaus dalam di kerah yang terbuka.
- `jeans.hem`, `jeans.denim`: tinggi ujung celana dan kuatnya motif denim.
- `hair.style` `swept`, `hair.line`, `hair.crop`: rambut disisir naik, tinggi garis rambut, dan ketebalan sisi.
- `shoes`, `boots`: model sepatu dan sepatu bot. `uniform`: saku, epolet, lambang, papan nama, saku kargo, dan jam tangan (`trim.py`).

Lambang di seragam buatan sendiri. Jangan memakai logo atau nama asli tanpa izin pemiliknya.

Pakaian, rambut, topi, dan sepatu baru ditulis sebagai fungsi `@outfit` di `wear.py`. `portrait.glasses` menghapus kacamata dari potret, `portrait.sockets` menghitamkan sekitar mata.

Setelan lain: `portrait.ease` memindahkan hidung, mulut, dan dagu dari potret kartun ke tempat aslinya di wajah model (`rows`, `across`, `set`), dan `flat` menurunkan ujung bibir yang digambar melengkung. `beard.stubble` untuk jenggot tipis. `peaceful` untuk anak-anak: tanpa gerakan berkelahi. `silver` mengecat semuanya jadi logam. Pakaian yang lebih baru ada di `wear_more.py`.

## Resep lengkap: dari sheet sampai bergerak seperti karakter utama

Karakter baru tidak perlu mulai dari nol. Bentuk badan, rangka, gerakan, dan cara membuat detailnya sama dengan karakter utama; yang diukur ulang cuma wajah, rambut, dan baju.

1. **Salin setelan yang paling dekat:** badan laki-laki dewasa dari `pemuda.json`, wajah laki-laki dari `dodi.json` (garis rahangnya dari `pemuda.json`), anak-anak dari `anak-sd-cepak.json`, perempuan dari `bu-tini.json` atau perempuan lain yang sudah ada.
2. **Ukur ulang `portrait`, `hair`, dan warna baju** dari sheet baru, lalu jalankan `build.py`.
3. **Periksa wajahnya** dari depan, 40 derajat, samping, dan waktu tertawa, di samping gambar sheet.
4. **Versi detail** (kalau akan dilihat dari dekat): `nyata.py assets/<nama>.glb assets/<nama>-detail.glb`. Tidak ada yang perlu disetel, umur dan brewok dibaca dari json-nya.
5. **Salinan ringan** untuk game dan HP: `tools/ringan.py`.
6. **Gerakan:** tidak ada yang dibuat ulang. Semua karakter memakai rangka yang sama, jadi cukup `new Motion(orang, { ground })` dari `src/motion.js`. Kaki menapak, lompat dua kali, membawa benda, dan jatuhnya langsung ikut, ukurannya menyesuaikan tinggi badan. Lihat `docs/teknis.md`.

## Versi detail untuk dilihat dari dekat

`nyata.py` mengubah karakter yang sudah jadi menjadi versi detail: segitiga lebih rapat, kulit 4096 titik dengan pori, alis dan brewok helai demi helai, kerutan sebagai relief, mata berlapis, dan kain bertenun.

    python3 tools/character/nyata.py assets/ibu.glb assets/ibu-detail.glb

- Berlaku untuk semua karakter orang di `characters/`. Semua orang dibentuk dari satu tubuh, jadi letak mata, bibir, dan pipi di gambar kulitnya sama. Hewan, kendaraan, dan foto tidak bisa.
- Umur, jenis kelamin, dan brewok dibaca dari `characters/<nama>.json`. Kalau perlu disetel sendiri, tambahkan `"detail": { "age": 0.4, "beard": false }`.
- Bekas luka: `"detail": { "scars": [[[[x, y], ...], lebar]] }`, letak dan lebar dalam meter di wajah karakter utama (lihat `bang-rompal.json`).
- Orang dengan riasan (lihat `riasan` di `wear_lapangan.py`): buat dulu model polosnya dengan `"riasan": {"mata": 0, "pipi": 0, "bibir": 0, "tinta_alis": 0}` di salinan json-nya, lalu sebutkan sebagai berkas ketiga: `python3 tools/character/nyata.py assets/freekitiew.glb assets/freekitiew-detail.glb /tmp/polos.glb`. Kulitnya dibaca dari yang polos, riasannya dipasang di atas pori dan rambut alis.
- Waktunya sekitar satu menit dan memorinya sekitar 6 GB per orang. Hasilnya 6 sampai 10 MB, tanpa gerakan.
- Selalu periksa wajahnya dari depan, menyamping, dan waktu tertawa sebelum dipakai. Rambut panjang dan kain dihaluskan saja, bentuknya tetap mengikuti model biasanya.

## Potongan baju laki-laki

`pola-pria.npz` menyimpan jarak kemeja dan jeans karakter pertama dari kulitnya. `wear.py` memakainya untuk semua laki-laki dewasa, supaya bentuk badan, letak sabuk, dan lipatan saat bergerak sama dengan karakter pertama. Buat ulang dengan:

```
python3 build.py --character characters/pemuda.json --src SUMBER --sheet LEMBAR --out x.glb --pattern pola-pria.npz
```

## Wajah anak-anak

`anak-sd-*.json` memakai cara yang sama untuk keempat anak, salin salah satunya untuk anak baru:

- `portrait.draw`: alis dan bibir tidak diambil dari gambar, tapi dilukis ulang di kulit yang bersih (`lips`, `curl`, `brow`, `blush`). Titik wajah (`landmarks`, `jaw`) sama untuk semua anak; yang membedakan mereka lebar rahang, besar mata, mulut, dan alis.
- `neck`: sisa lebar dan tebal leher, supaya kepala bulat berdiri di leher kecil. Bersama target `neck/neck-double-decr`.
- `hair.style` `whorl`: rambut pendek berupa helai yang menyebar dari pusar kepala; bentuknya diatur di `hair.cut`. `hair.trim` memotong ujung rambut di tengkuk, `hair.tone` menggelapkannya.
