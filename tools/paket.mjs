// Write the library for pages that may only load scripts: web/pakai.js (kept in the repo) and, with --npm, the npm packages in paket/.
//   node tools/paket.mjs          what is in web/, except rakit.mjs
//   node tools/paket.mjs --npm    also paket/<name>/, ready for `npm publish`
import { build } from 'esbuild';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { cp, mkdir, readdir, readFile, rm, stat, writeFile } from 'node:fs/promises';
import { katalog } from './katalog-json.mjs';
import { bentuk, naskah, TANPA_BADAN } from './naskah.mjs';

const root = new URL('..', import.meta.url), { version } = JSON.parse(readFileSync(new URL('package.json', root), 'utf8'));
const PAKET = { karakter: '', baju: '', hantu: '', hewan: '', kendaraan: '-kendaraan', bangunan: '-bangunan', perabot: '-barang', lapak: '-barang', properti: '-barang', perintilan: '-barang' };
const PENUH = 190e6; // bytes of models in one package, which packed is well under the 150 MB that jsDelivr serves; the next ones go to -2, -3 ...
const KELAS = ['Character', 'Vehicle', 'Building', 'Furniture'];

const clips = (file) => { const b = readFileSync(new URL(file, root)), g = JSON.parse(b.toString('utf8', 20, 20 + b.readUInt32LE(12))); return { names: (g.animations ?? []).map((a) => a.name), person: g.nodes.some((n) => n.name === 'Hips') }; };

/** id -> [class, package, movements borrowed, file]. The light copy where there is one. */
export function daftar() {
  const full = {};
  return Object.fromEntries(katalog().aset.map((a) => {
    const light = a.file.replace('assets/', 'assets/ringan/'), file = existsSync(new URL(light, root)) ? light : a.file;
    let borrows = 0;
    if (a.kelas === 'Character') { const own = clips(file), all = clips(a.gerak ?? a.file); borrows = Number(own.person && all.names.some((n) => !own.names.includes(n))); }
    const kind = PAKET[a.jenis], nth = Math.floor((full[kind] = (full[kind] ?? 0) + statSync(new URL(file, root)).size) / PENUH) + 1;
    return [a.id, [KELAS.indexOf(a.kelas), `character-3d${kind}${nth > 1 ? `-${nth}` : ''}`, borrows, file]];
  }));
}

// Set to true once the packages are on npm (.github/workflows/npm.yml): the guide then tells AI assistants the short way first.
const TERBIT = false;

/** web/panduan.txt: all that an AI assistant in a browser needs, in one small page; with 'zip' the one inside a download of src/zip.js. */
export function panduan(list = daftar(), way = TERBIT ? 'npm' : 'git') {
  const text = readFileSync(new URL('tools/panduan.txt', root), 'utf8'), data = katalog();
  const ids = Object.keys(data.jenis).map((jenis) => `${jenis}: ${data.aset.filter((a) => a.jenis === jenis).map((a) => a.id).join(' ')}`).filter((l) => !l.endsWith(': '));
  return text.replace(/<<([a-z ]+)>>\n([^]*?)<<\/\1>>\n/g, (_, ways, body) => ways.split(' ').includes(way) ? body : '')
    .replace('<<tag>>', way === 'npm' ? '<script src="https://cdn.jsdelivr.net/npm/character-3d@1/pakai.js"></script>' : '<script src="pakai.js"></script>')
    .replace(/\n{3,}/g, '\n\n').replace('<<daftar>>', () => ids.join('\n\n')).replace('<<jumlah>>', Object.keys(list).length);
}

/** web/pakai.js as text. */
export async function pakai(list = daftar()) {
  const loader = { name: 'gambar', setup(b) { // pictures inside a model: by <img>, as such pages refuse to fetch even their own blobs
    b.onResolve({ filter: /GLTFLoader\.js$/ }, (a) => a.importer.endsWith('pemuat.js') ? undefined : { path: new URL('tools/pemuat.js', root).pathname });
  } };
  const out = await build({
    stdin: { contents: "export * from './src/pakai.js';", resolveDir: root.pathname }, bundle: true, minify: true, format: 'iife', globalName: 'Character3D', write: false, target: 'es2022', charset: 'utf8', legalComments: 'none', plugins: [loader],
    define: { VERSI: JSON.stringify(version), DAFTAR: JSON.stringify(Object.fromEntries(Object.entries(list).map(([id, row]) => [id, row.slice(0, 3)]))) },
    banner: { js: '/* character-3d oleh chalidade, https://github.com/chalidade/character-3d. Gratis dengan kredit; aset 3D-nya tidak boleh dijual. Berisi three.js (MIT, https://threejs.org). */' },
  });
  return out.outputFiles[0].text.replaceAll('</script', '<\\/script');
}

if (import.meta.url === new URL(process.argv[1], 'file:').href) {
  const list = daftar(), js = await pakai(list);
  await mkdir(new URL('web/', root), { recursive: true });
  await writeFile(new URL('web/pakai.js', root), js);
  await writeFile(new URL('web/daftar.json', root), `{\n${Object.entries(list).map(([id, row]) => `${JSON.stringify(id)}: ${JSON.stringify(row)}`).join(',\n')}\n}\n`);
  await writeFile(new URL('web/panduan.txt', root), panduan(list));
  await writeFile(new URL('web/panduan-zip.txt', root), panduan(list, 'zip'));
  await writeFile(new URL('web/gerak.js', root), naskah('_gerak', await bentuk(TANPA_BADAN(await readFile(new URL('assets/character.glb', root))))));
  console.log(`web/pakai.js ${Math.round(js.length / 1000)} KB, ${Object.keys(list).length} aset`);
  if (process.argv.includes('--npm')) {
    const to = new URL('paket/', root);
    await rm(to, { recursive: true, force: true });
    await mkdir(new URL('node_modules/.cache/pak/', root), { recursive: true });
    for (const name of new Set(Object.values(list).map((row) => row[1]))) {
      const dir = new URL(`${name}/`, to);
      await mkdir(new URL('aset/', dir), { recursive: true });
      await writeFile(new URL('package.json', dir), `${JSON.stringify({ name, version, description: 'Aset 3D khas Indonesia untuk three.js, dimuat lewat satu tag script', license: 'SEE LICENSE IN LICENSE.md', repository: { type: 'git', url: 'git+https://github.com/chalidade/character-3d.git' }, homepage: 'https://3d.covatom.com/', ...(name === 'character-3d' ? { main: 'pakai.js', jsdelivr: 'pakai.js', unpkg: 'pakai.js' } : {}) }, null, 2)}\n`);
      for (const f of ['LICENSE.md', 'CREDITS.md', 'LICENSES']) await cp(new URL(f, root), new URL(f, dir), { recursive: true });
      await cp(new URL('docs/claude-web.md', root), new URL('README.md', dir));
    }
    await writeFile(new URL('character-3d/pakai.js', to), js);
    await cp(new URL('katalog.json', root), new URL('character-3d/katalog.json', to));
    await cp(new URL('web/gerak.js', root), new URL('character-3d/aset/_gerak.js', to));
    const rest = Object.entries(list);
    await Promise.all(Array.from({ length: 4 }, async () => { for (let next; (next = rest.shift());) { const [id, [, pack, , file]] = next; await writeFile(new URL(`${pack}/aset/${id}.js`, to), naskah(id, await bentuk(await readFile(new URL(file, root))))); } }));
    for (const name of await readdir(to)) {
      const sizes = await Promise.all((await readdir(new URL(`${name}/aset/`, to))).map(async (f) => (await stat(new URL(`${name}/aset/${f}`, to))).size)), mb = sizes.reduce((a, b) => a + b, 0) / 1e6;
      console.log(`${name}: ${sizes.length} aset, ${Math.round(mb)} MB, terbesar ${(Math.max(...sizes) / 1e6).toFixed(1)} MB`);
      if (mb > 145) { console.error(`${name} terlalu besar untuk jsDelivr (batas 150 MB)`); process.exitCode = 1; }
    }
  }
}
