import { zipSync } from 'three/addons/libs/fflate.module.js';
import { isi, pesan } from '../src/zip.js';

const RAW = 'https://raw.githubusercontent.com/chalidade/character-3d/main/'; // the models as they are in the repo; this page holds them packed another way
const WEB = document.documentElement.dataset.web, KELAS = ['Character', 'Vehicle', 'Building', 'Furniture'];
const $ = (s) => document.querySelector(s);

async function get(url, note) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url}: ${res.status}`);
  const parts = [], total = res.headers.get('content-encoding') ? 0 : Number(res.headers.get('content-length'));
  let have = 0;
  for (const reader = res.body.getReader(); ;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value); have += value.length; note?.(total ? have / total : 0);
  }
  return new Blob(parts);
}
const text = async (name) => (await get((name.endsWith('.md') ? RAW : WEB) + name)).text();

let tools;
const alat = () => tools ??= Promise.all(['pakai.js', 'gerak.js', 'rakit.mjs', 'panduan-zip.txt', 'LICENSE.md', 'CREDITS.md', 'daftar.json'].map(text))
  .then(([pakai, gerak, rakit, panduan, lisensi, kredit, daftar]) => ({ pakai, gerak, rakit, panduan, lisensi, kredit, daftar: JSON.parse(daftar) }))
  .catch((e) => { tools = null; throw e; });

/** One asset as a ZIP, with all that is needed to use it on its own. */
async function zip(k, note) {
  const kit = await alat(), [kelas, , pinjam, file] = kit.daftar[k.id];
  const glb = await (await get(RAW + file, note)).arrayBuffer();
  return new Blob([zipSync(await isi({ id: k.id, nama: k.nama, kelas: KELAS[kelas], glb, pinjam: Boolean(pinjam) }, kit), { level: 6 })], { type: 'application/zip' });
}

const box = $('#unduh');
let now = 0; // which request the box shows; an older one that ends late is ignored

/** Ask what to do with an asset: fetch it, and how to hand it to Claude. */
export function unduh(k) {
  const mine = ++now, go = $('#unduh-zip'), say = $('#unduh-kata');
  $('#unduh-nama').textContent = k.nama;
  $('#unduh-pesan').textContent = pesan(k.nama);
  $('#unduh-salin').textContent = 'Salin pesan';
  go.disabled = false; go.textContent = 'Unduh ZIP'; say.textContent = '';
  go.onclick = async () => {
    go.disabled = true; go.textContent = 'Menyiapkan…'; say.textContent = '';
    try {
      const file = await zip(k, (part) => { if (mine === now && part) go.textContent = `Mengunduh ${Math.round(part * 100)}%`; });
      const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(file), download: `${k.id}.zip` });
      document.body.append(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 60000);
      if (mine === now) { go.textContent = 'Unduh lagi'; say.textContent = `${k.id}.zip, ${(file.size / 1e6).toFixed(1).replace('.', ',')} MB, tersimpan di folder unduhanmu.`; }
    } catch (e) {
      console.error(e);
      if (mine === now) { go.textContent = 'Coba lagi'; say.textContent = 'Gagal mengunduh. Periksa internetmu, lalu coba lagi.'; }
    }
    if (mine === now) go.disabled = false;
  };
  box.showModal();
}

$('#unduh-tutup').addEventListener('click', () => box.close());
box.addEventListener('click', (e) => { if (e.target === box) box.close(); });
box.addEventListener('keydown', (e) => e.stopPropagation()); // the keys of the 3D world stay out of it
$('#unduh-salin').addEventListener('click', async (e) => {
  try { await navigator.clipboard.writeText($('#unduh-pesan').textContent); e.target.textContent = 'Tersalin'; } catch { getSelection().selectAllChildren($('#unduh-pesan')); e.target.textContent = 'Tekan lama, lalu salin'; }
});
