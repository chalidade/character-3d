// What goes into the download of one asset: a small folder that an AI assistant without internet, or a person with a browser, can use at once.
// Runs in the library page and in tools/zip.mjs.
const text = (s) => new TextEncoder().encode(s);

/** Bytes, packed, as the script that web/pakai.js reads. */
export async function naskah(id, glb) {
  const b = new Uint8Array(await new Response(new Blob([glb]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer());
  let s = '';
  for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode(...b.subarray(i, i + 32768));
  return `Character3D.terima(${JSON.stringify(id)},"${btoa(s)}");\n`;
}

const ISI = {
  Character: `dunia.mainkan(aset);   // WASD atau panah, Shift lari, Spasi lompat, geser untuk melihat; di HP geser di sisi kiri layar
aset.wave();           // melambai, kalau punya gerakannya`,
  lain: `dunia.setiap((dt) => aset.update(dt));
dunia.lihat(aset);     // kamera berputar, geser untuk melihat
dunia.renderer.domElement.addEventListener('click', () => aset.use?.());   // ketuk: buka pintu, nyalakan lampu, dan lainnya`,
};

const halaman = (id, nama, kelas) => `<!DOCTYPE html>
<html lang="id">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${nama}</title></head>
<body>
<script src="pakai.js"></script>
<script type="module">
const { panggung, muat } = Character3D;
const dunia = panggung();
const aset = await muat('${id}');
dunia.scene.add(aset.object);
${ISI[kelas] ?? ISI.lain}
</script>
</body>
</html>
`;

/**
 * @param {{id: string, nama: string, kelas: string, glb: ArrayBuffer, pinjam: boolean}} aset `pinjam`: he borrows the movements
 * @param {{pakai: string, gerak: string, rakit: string, panduan: string, lisensi: string, kredit: string}} alat the files of web/, as text
 * @returns {Promise<Record<string, Uint8Array>>} by file name
 */
export async function isi({ id, nama, kelas, glb, pinjam }, alat) {
  const src = halaman(id, nama.replace(/[<>&]/g, ''), kelas), model = await naskah(id, glb), all = [alat.pakai, ...(pinjam ? [alat.gerak] : []), model];
  return {
    'BACA-DULU.txt': text(alat.panduan.replaceAll('<<id>>', id).replaceAll('<<nama>>', nama).replaceAll('<<kelas>>', kelas)),
    'langsung-main.html': text(src.replace('<script src="pakai.js"></script>', () => all.map((p) => `<script>${p}</script>`).join('\n'))),
    'halaman.html': text(src),
    'rakit.mjs': text(alat.rakit),
    'pakai.js': text(alat.pakai),
    ...(pinjam ? { 'aset/_gerak.js': text(alat.gerak) } : {}),
    [`aset/${id}.js`]: text(model),
    [`model/${id}.glb`]: new Uint8Array(glb),
    'LICENSE.md': text(alat.lisensi), 'CREDITS.md': text(alat.kredit),
  };
}

/** The message to paste next to the file. */
export const pesan = (nama) => `Pakai file ZIP yang aku lampirkan, isinya aset 3D "${nama}". Buka dulu BACA-DULU.txt di dalamnya dan ikuti langkahnya.
Buatkan halaman HTML 3D yang bisa dimainkan.

Yang saya mau: [tulis ceritanya di sini].`;
