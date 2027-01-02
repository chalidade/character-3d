#!/usr/bin/env node
// The same ZIP as the download button of the library, made here. Also for a character that is not in the library, for example one
// made for one person: that file goes to that person only, so never save it inside this repo.
//   node tools/zip.mjs bang-udin /tmp/bang-udin.zip
//   node tools/zip.mjs ../budi.glb ../budi.zip "Budi"
import { readFileSync, writeFileSync } from 'node:fs';
import { basename } from 'node:path';
import { zipSync } from 'three/addons/libs/fflate.module.js';
import { isi } from '../src/zip.js';
import { katalog } from './katalog-json.mjs';

const root = new URL('..', import.meta.url), read = (f) => readFileSync(new URL(f, root), 'utf8');
const KELAS = ['Character', 'Vehicle', 'Building', 'Furniture'];
export const alat = () => ({ pakai: read('web/pakai.js'), gerak: read('web/gerak.js'), rakit: read('web/rakit.mjs'), panduan: read('web/panduan-zip.txt'), lisensi: read('LICENSE.md'), kredit: read('CREDITS.md') });

/** The files of the ZIP for an id of the library, or for a character's own GLB. */
export async function berkas(what, nama) {
  if (/\.glb$/i.test(what)) {
    const id = basename(what).slice(0, -4).toLowerCase().replace(/[^a-z0-9]+/g, '-'), glb = readFileSync(what);
    if (!JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12))).nodes?.some((n) => n.name === 'Hips')) throw new Error(`${what} bukan karakter dari character-3d: rangkanya tidak ditemukan.`);
    return isi({ id, nama: nama ?? id, kelas: 'Character', glb, pinjam: true }, alat());
  }
  const row = JSON.parse(read('web/daftar.json'))[what], a = katalog().aset.find((k) => k.id === what);
  if (!row) throw new Error(`Tidak ada aset "${what}".`);
  return isi({ id: what, nama: a.nama, kelas: KELAS[row[0]], glb: readFileSync(new URL(row[3], root)), pinjam: Boolean(row[2]) }, alat());
}

if (import.meta.url === new URL(process.argv[1], 'file:').href) {
  const [what, to, nama] = process.argv.slice(2);
  if (!what || !to) { console.error('Pakai: node tools/zip.mjs <id atau file.glb> <hasil.zip> ["Nama"]'); process.exit(1); }
  const zip = zipSync(await berkas(what, nama), { level: 6 });
  writeFileSync(to, zip);
  console.log(`${to}: ${(zip.length / 1e6).toFixed(1)} MB`);
}
