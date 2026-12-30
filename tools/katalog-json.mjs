// Write katalog.json: the list of every asset for programs and AI assistants. Run after demo/katalog.js changes: node tools/katalog-json.mjs
import { statSync } from 'node:fs';
import { writeFile } from 'node:fs/promises';
import { JENIS, KATALOG } from '../demo/katalog.js';

const RAW = 'https://raw.githubusercontent.com/chalidade/character-3d/main/', PAGE = 'https://chalidade.github.io/character-3d/';
const KELAS = { karakter: 'Character', baju: 'Character', hantu: 'Character', hewan: 'Character', kendaraan: 'Vehicle', bangunan: 'Building' }; // everything else is Furniture
const MODUL = { Character: 'src/character.js', Vehicle: 'src/vehicle.js', Building: 'src/building.js', Furniture: 'src/furniture.js' };

/** The catalogue as plain data. */
export function katalog(root = new URL('..', import.meta.url)) {
  return {
    nama: 'character-3d', halaman: PAGE, repo: 'https://github.com/chalidade/character-3d', panduan: `${RAW}AGENTS.md`,
    lisensi: 'CC BY-NC 4.0 untuk model, PolyForm Noncommercial 1.0.0 untuk kode. Pemakaian komersial perlu izin tertulis.',
    kredit: 'Karakter 3D oleh chalidade, https://github.com/chalidade/character-3d (CC BY-NC 4.0)',
    jenis: JENIS, modul: MODUL,
    aset: KATALOG.filter((k) => k.file).map((k) => {
      const kelas = KELAS[k.jenis] ?? 'Furniture';
      return { id: k.id, nama: k.nama, jenis: k.jenis, kelas, file: `assets/${k.file}`, ukuran: statSync(new URL(`assets/${k.file}`, root)).size,
        unduh: `${RAW}assets/${k.file}`, gambar: `${PAGE}gambar/${k.id}.webp`, coba: `${PAGE}#${k.id}`,
        ...(k.jenis === 'baju' || k.gerak || k.pinjam ? { gerak: 'assets/character.glb' } : {}) }; // no clips of its own: it borrows them
    }),
  };
}

if (import.meta.url === new URL(process.argv[1], 'file:').href) {
  const data = katalog();
  await writeFile(new URL('../katalog.json', import.meta.url), `${JSON.stringify(data, null, 1)}\n`);
  console.log(`katalog.json: ${data.aset.length} aset`);
}
