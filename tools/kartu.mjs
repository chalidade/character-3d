// Draw the cards of README.md into docs/kartu/ and write the numbers into the README. Run after demo/katalog.js changes: node tools/kartu.mjs
// Each card is one SVG with its letters and pictures inside, because GitHub shows it as a picture that may load nothing else.
import { readFileSync } from 'node:fs';
import { mkdir, writeFile } from 'node:fs/promises';
import { JENIS, KATALOG } from '../demo/katalog.js';

const root = new URL('..', import.meta.url), b64 = (p) => readFileSync(new URL(p, root)).toString('base64');
const SANS = b64('demo/huruf/geist.woff2'), MONO = b64('tools/geist-mono.woff2');
const INK = '#f2f3f5', SOFT = '#b4b8c1', MUTE = '#8a8e97', POP = '#ff8a3d', DARK = '#1d0e03', TILE = '#15161a', RIM = '#2a2d34';
const ISI = { // picture and one line for each kind
  karakter: ['bu-tini', 'Warga, pedagang, pegawai'], baju: ['pemuda-surjan', 'Baju ganti si Pemuda'], hantu: ['kuntilanak', 'Pocong sampai rangda'], hewan: ['kucing-oren', 'Kucing, sapi, komodo'],
  kendaraan: ['becak', 'Becak, angkot, damkar'], bangunan: ['warung-bu-tini', 'Warung, ruko, sekolah'], lapak: ['gerobak-bakso', 'Gerobak dan reklame'], perabot: ['kipas-meja', 'Kipas, kursi, jemuran'],
  properti: ['pohon-mangga', 'Pohon, tiang, galon'], perintilan: ['perintilan-payung', 'Set barang kecil'],
};

/** How many assets each kind has. */
export const jumlah = () => Object.fromEntries(Object.keys(JENIS).map((j) => [j, KATALOG.filter((k) => k.file && k.jenis === j).length]));
export const total = () => KATALOG.filter((k) => k.file).length;

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
const text = (x, y, s, size, { w = 500, c = INK, mono, end, ls = 0 } = {}) => `<text x="${x}" y="${y}" font-size="${size}" font-weight="${w}" fill="${c}"${mono ? ' class="m"' : ''}${end ? ` text-anchor="${end}"` : ''}${ls ? ` letter-spacing="${ls}"` : ''}>${esc(s)}</text>`;
const pic = (id, x, y, s, cls = '') => `<image class="${cls}" href="data:image/webp;base64,${b64(`demo/gambar/${id}.webp`)}" x="${x}" y="${y}" width="${s}" height="${s}"/>`;
const label = (x, y, s, c = POP) => text(x, y, s.toUpperCase(), 12, { mono: true, c, ls: 1.6 });
const rings = (x, y, c = '#fff', o = 0.06) => [70, 115, 160, 205, 250].map((r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="${c}" stroke-opacity="${o}" stroke-width="1.5"/>`).join('');
const arrow = (x, y, c = INK) => `<circle cx="${x}" cy="${y}" r="15" fill="${c}" fill-opacity=".1"/><path d="M${x - 4} ${y + 4}L${x + 4} ${y - 4}M${x - 2} ${y - 4}H${x + 4}V${y + 2}" stroke="${c}" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`;
const svg = (w, h, name, inner, { bg = 'url(#g)', rim = RIM, gx = 0.74, mono = true } = {}) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(name)}">
<style>@font-face{font-family:Geist;font-weight:100 900;src:url(data:font/woff2;base64,${SANS}) format('woff2')}${mono ? `@font-face{font-family:'Geist Mono';font-weight:100 900;src:url(data:font/woff2;base64,${MONO}) format('woff2')}` : ''}text{font-family:Geist,system-ui,sans-serif}.m{font-family:'Geist Mono',ui-monospace,monospace}@keyframes n{50%{transform:translateY(-7px)}}.a{animation:n 5s ease-in-out infinite}.b{animation:n 6s ease-in-out -2s infinite}.c{animation:n 4.4s ease-in-out -1s infinite}@media(prefers-reduced-motion:reduce){.a,.b,.c{animation:none}}</style>
<defs><clipPath id="c"><rect width="${w}" height="${h}" rx="24"/></clipPath><radialGradient id="g" cx="${gx}" cy=".45" r=".7"><stop offset="0" stop-color="#2a2d35"/><stop offset="1" stop-color="${TILE}"/></radialGradient><linearGradient id="o"><stop offset="0" stop-color="#ff7a3d"/><stop offset="1" stop-color="#ffb054"/></linearGradient></defs>
<g clip-path="url(#c)"><rect width="${w}" height="${h}" fill="${bg}"/>${inner}</g>${rim ? `<rect x=".75" y=".75" width="${w - 1.5}" height="${h - 1.5}" rx="23.5" fill="none" stroke="${rim}" stroke-width="1.5"/>` : ''}
</svg>
`;

export function kartu() {
  const n = jumlah(), all = `${Math.max(500, Math.floor(total() / 50) * 50)}+`, out = {};
  out.utama = svg(840, 430, `${all} aset 3D khas Indonesia, siap masuk ke game-mu`, `${rings(660, 215)}
${pic('warung-bu-tini', 470, 20, 330, 'b')}${pic('becak', 430, 205, 215, 'c')}${pic('pemuda', 610, 130, 300, 'a')}${pic('kuntilanak', 545, 165, 200, 'b')}
${label(44, 62, 'chalidade / character-3d')}${text(40, 178, all, 124, { w: 700, ls: -7 })}${text(44, 232, 'aset 3D khas Indonesia,', 34, { w: 620, ls: -1.2 })}${text(44, 272, 'siap masuk ke game-mu', 34, { w: 620, ls: -1.2, c: POP })}
${text(44, 316, 'Karakter, hantu, hewan, kendaraan, dan warung.', 16.5, { c: SOFT })}${text(44, 340, 'Tidak perlu bikin dari nol.', 16.5, { c: SOFT })}${text(44, 390, 'GLB · three.js · Unity · Godot · Unreal · Blender', 12.5, { mono: true, c: MUTE })}`);
  const door = (id, eyebrow, name, sub, o = {}) => { out[id] = svg(270, 132, `${name}. ${sub}`, `${label(24, 38, eyebrow, o.c ?? POP)}${text(24, 78, name, 25, { w: 650, ls: -0.8, c: o.ink })}${text(24, 104, sub, 13.5, { c: o.sub ?? MUTE })}${arrow(238, 32, o.ink)}`, o); };
  door('coba', 'coba', 'Lihat semua aset', 'Langsung di browser');
  door('pasang', 'pasang', 'Ambil asetnya', 'Satu perintah, tanpa clone');
  door('kopi', 'dukung', 'Traktir kopi', 'Biar koleksinya bertambah', { bg: 'url(#o)', rim: '', c: DARK, ink: DARK, sub: '#4a2508' });
  for (const [j, [id, line]] of Object.entries(ISI)) {
    out[`jenis-${j}`] = svg(410, 150, `${n[j]} ${JENIS[j]}: ${line}`, `${pic(id, 262, 6, 140)}${text(26, 78, n[j], 58, { w: 700, ls: -3 })}${text(28, 106, JENIS[j], 18, { w: 620, ls: -0.4 })}${text(28, 128, line, 13.5, { c: MUTE })}`, { gx: 0.8, mono: false });
  }
  const head = (id, name, side) => { out[id] = svg(840, 64, name, `<rect x="28" y="23" width="4" height="19" rx="2" fill="${POP}"/>${text(46, 40, name, 21, { w: 650, ls: -0.5 })}${text(812, 39, side, 12, { mono: true, c: MUTE, end: 'end' })}`, { bg: TILE }); };
  head('judul-isi', 'Ada apa saja di dalamnya', `${total()} aset, terus bertambah`);
  head('judul-claude', 'Suruh Claude yang mengerjakan', 'juga ChatGPT, Cursor, Copilot');
  head('judul-pasang', 'Pasang sendiri', 'butuh Node.js 18+');
  head('judul-pakai', 'Pakai di game-mu', 'three.js, atau engine lain');
  head('judul-lisensi', 'Lisensi', 'boleh komersial');
  const step = (id, no, name, a, b) => { out[id] = svg(270, 168, `${no}. ${name}. ${a} ${b}`, `${text(22, 66, no, 50, { w: 700, ls: -2, c: POP })}${text(24, 102, name, 19, { w: 650, ls: -0.5 })}${text(24, 127, a, 13.5, { c: SOFT })}${text(24, 146, b, 13.5, { c: SOFT })}`, { mono: false }); };
  step('langkah-1', '1', 'Buka project-mu', 'Di Claude Code, atau AI lain', 'yang bisa menjalankan perintah');
  step('langkah-2', '2', 'Tempel pesannya', 'Ganti bagian [dalam kurung]', 'dengan yang kamu mau');
  step('langkah-3', '3', 'Langsung mainkan', 'AI mencari, mengunduh, dan', 'memasang asetnya untukmu');
  const yes = (y, s) => `<path d="M30 ${y - 5}l4.500 4.500 8-9.500" stroke="#7ddf9a" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>${text(56, y, s, 16.5, { c: INK })}`;
  const no = (y, s) => `<path d="M448 ${y - 11}l10 10m0-10l-10 10" stroke="#ff8f7a" stroke-width="2.4" stroke-linecap="round"/>${text(474, y, s, 16.5, { c: INK })}`;
  out.lisensi = svg(840, 200, 'Boleh: dipakai di game atau karya yang dijual, diubah sesuka hati, dibagikan gratis dengan kredit. Tidak boleh: menjual ulang aset 3D-nya, mengaku sebagai pembuatnya.', `<path d="M420 34V166" stroke="${RIM}" stroke-width="1.5"/>${label(30, 50, 'boleh', '#7ddf9a')}${yes(88, 'Dipakai di game atau karya yang dijual')}${yes(120, 'Diubah sesuka hati, tanpa royalti')}${yes(152, 'Dibagikan gratis, dengan kredit')}${label(448, 50, 'tidak boleh', '#ff8f7a')}${no(88, 'Menjual ulang aset 3D-nya')}${no(120, 'Mengaku sebagai pembuatnya')}`, { bg: TILE });
  return out;
}

/** The block of the README that holds the numbers. */
export function isi() {
  const n = jumlah(), rows = Object.keys(ISI).map((j) => `<a href="https://chalidade.github.io/character-3d/"><img src="docs/kartu/jenis-${j}.svg" width="49.3%" alt="${n[j]} ${JENIS[j]}: ${ISI[j][1]}"></a>`);
  return rows.map((r, i) => (i % 2 ? `${r}\n</p>` : `<p align="center">\n${r}`)).join('\n');
}

if (import.meta.url === new URL(process.argv[1], 'file:').href) {
  await mkdir(new URL('docs/kartu/', root), { recursive: true });
  const all = kartu();
  await Promise.all(Object.entries(all).map(([name, s]) => writeFile(new URL(`docs/kartu/${name}.svg`, root), s)));
  const at = new URL('README.md', root), md = readFileSync(at, 'utf8');
  await writeFile(at, md.replace(/(<!-- isi:mulai -->\n)[\s\S]*?(\n<!-- isi:selesai -->)/, (_, a, b) => a + isi() + b));
  console.log(`${Object.keys(all).length} kartu, ${total()} aset`);
}
