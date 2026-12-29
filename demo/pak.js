import { gunzipSync } from 'three/addons/libs/fflate.module.js';

/** Download a file. `note(bytes)` hears how much has arrived. */
export async function bytes(url, note) {
  const res = await fetch(new URL(url, document.baseURI));
  if (!res.ok) throw new Error(`${url}: ${res.status}`);
  const parts = [];
  for (const reader = res.body.getReader(); ;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value); note?.(value.length, Number(res.headers.get('content-encoding') ? 0 : res.headers.get('content-length')));
  }
  return new Blob(parts).arrayBuffer();
}

const unzip = async (b) => typeof DecompressionStream === 'undefined' ? gunzipSync(new Uint8Array(b))
  : new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());

const LIST = { 1: Uint8Array, 2: Uint16Array, 4: Uint32Array };

/** Lay out numbers so that they compress better: all first bytes together, then all second bytes; way 2 stores the steps between them. */
export function shuffle(b, way, wide, size) {
  let a = Uint8Array.from(b);
  if (way === 2) {
    const u = new LIST[size](a.buffer), last = 8 * size - 1;
    for (let i = u.length - 1; i >= 0; i--) { const d = u[i] - (i >= wide ? u[i - wide] : 0) | 0, s = d << 31 - last >> 31; u[i] = d << 1 ^ s; }
  }
  const w = wide * size, n = a.length / w, out = new Uint8Array(a.length);
  for (let k = 0, o = 0; k < w; k++) for (let i = 0, p = k; i < n; i++, p += w) out[o++] = a[p];
  return out;
}

/** The numbers as they were before `shuffle`. */
export function unshuffle(b, way, wide, size) {
  const w = wide * size, n = b.length / w, out = new Uint8Array(b.length);
  for (let k = 0, o = 0; k < w; k++) for (let i = 0, p = k; i < n; i++, p += w) out[p] = b[o++];
  if (way === 2) { const u = new LIST[size](out.buffer); for (let i = 0; i < u.length; i++) u[i] = (u[i] >>> 1 ^ -(u[i] & 1)) + (i >= wide ? u[i - wide] : 0); }
  return out;
}

/** Undo `shuffle` everywhere in a GLB, in place. */
export function restore(buffer) {
  const n = new DataView(buffer).getUint32(12, true), j = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, n)));
  for (const { byteOffset = 0, byteLength, extras } of j.bufferViews ?? []) if (extras?.pak) { const b = new Uint8Array(buffer, 28 + n + byteOffset, byteLength); b.set(unshuffle(b, ...extras.pak)); }
  return buffer;
}

/** Put a model together again: its own bytes, with the shared parts [place, bytes] back in between. */
export function join(own, parts) {
  const all = new Uint8Array(parts.reduce((n, [, p]) => n + p.length, own.length));
  let from = 0, to = 0;
  for (const [place, part] of parts) {
    all.set(own.subarray(from, from += place - to), to);
    all.set(part, place); to = place + part.length;
  }
  all.set(own.subarray(from), to);
  return all.buffer;
}

/** Download a model. On the page it comes packed by tools/pak.mjs, while developing it is the GLB itself. `note(megabytes, share)` hears of the progress. */
export async function model(folder, file, note) {
  let size = 0;
  const [own, ...shared] = window.PAK?.[file] ?? [];
  const total = own && shared.reduce((n, [, , s]) => n + s, own);
  const count = (n, length) => { size += n; note?.(size / 1e6, total || length ? Math.min(size / (total || length), 1) : 0); };
  if (!own) return bytes(folder + file, count);
  const get = async (path) => unzip(await bytes(folder + path, count));
  const [first, ...parts] = await Promise.all([get(file.replace(/\.glb$/, '.pak')), ...shared.map(async ([place, name]) => [place, await get(`bagian/${name}.pak`)])]);
  return restore(join(first, parts));
}
