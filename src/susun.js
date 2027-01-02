// Laying out the numbers of a model so that they compress better, and putting them back. Needs nothing else.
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
