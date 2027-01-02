# Pakai di Claude web, termasuk yang gratis

Kamu tidak perlu mengunduh apa pun dan tidak perlu memasang program. Cukup salin satu pesan ke [claude.ai](https://claude.ai).

**1. Nyalakan alatnya, sekali saja.** Di Claude, buka **Settings > Capabilities**, lalu nyalakan **Code execution and file creation**. Kalau sudah menyala, lewati.

**2. Salin pesan ini ke obrolan baru.** Ganti bagian dalam kurung siku dengan yang kamu mau.

```text
Buatkan halaman HTML 3D yang bisa dimainkan, pakai aset dari https://github.com/chalidade/character-3d
Baca dulu panduan ini dan ikuti langkahnya: https://raw.githubusercontent.com/chalidade/character-3d/main/web/panduan.txt

Yang saya mau: [pemuda berjalan di depan warung, Bu Tini melambai, ada motor matic di sampingnya].
```

**3. Buka hasilnya.** Claude memberi satu file HTML berisi semuanya. Kalau pratinjaunya kosong atau terlalu berat, unduh file itu lalu klik dua kali: dia terbuka di browser, tanpa internet pun bisa.

Cara main: panah atau WASD untuk jalan, Shift untuk lari, Spasi untuk lompat, geser layar untuk melihat sekeliling. Di HP, geser di sisi kiri layar untuk jalan.

## Kenapa cara biasa tidak jalan di sana?

Pratinjau di Claude web tidak mengizinkan halaman mengambil file dari situs lain, termasuk dari GitHub. Karena itu muncul pesan "Tidak bisa mengambil repo". Repo-nya tidak rusak. Cara di atas memasukkan karakter dan kodenya ke dalam halaman, jadi tidak ada lagi yang perlu diambil.

Karakter, hantu, dan hewan memakai salinan ringannya (sekitar 0,6 MB), supaya halaman tetap kecil.

## Merakit sendiri di komputer

Butuh Node.js 18 dan git. Tulis `halaman.html` seperti contoh di [panduan.txt](../web/panduan.txt), lalu:

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/chalidade/character-3d
git -C character-3d sparse-checkout set web tools src
node character-3d/tools/satu-halaman.mjs halaman.html jadi.html
```

Lisensinya sama: gratis, boleh komersial, tulis kredit, dan aset 3D-nya tidak boleh dijual. Lengkapnya di [LICENSE.md](../LICENSE.md).
