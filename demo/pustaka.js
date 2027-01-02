import { JENIS, KATALOG } from './katalog.js';
import { unduh } from './unduh.js';

const $ = (s) => document.querySelector(s);
const NEXT = 'M9 5l7 7-7 7', OUT = 'M7 17L17 7M9 7h8v8';
const CUP = 'M5 9h11v5a5 5 0 0 1-5 5h-1a5 5 0 0 1-5-5zM16 10.500h1.500a2.500 2.500 0 0 1 0 5H15.800M8.500 3v3M12.500 3v3';
const DOWN = 'M12 4v11M7 10.500l5 5 5-5M5 20h14';
const KOPI = 'https://teer.id/chalidade';
const SHELF = 12; // cards in a row on the first view; the rest is one press away
const FRONT = { karakter: 'bu-tini', kendaraan: 'becak', hantu: 'kuntilanak', bangunan: 'warung-bu-tini' }; // the four doors next to the window, and who stands in them
const plain = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const icon = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
const make = (tag, props = {}, ...inside) => { const el = Object.assign(document.createElement(tag), props); el.append(...inside); return el; };

/** The picture of an asset: cut out of its background, or the older photo where there is none yet. */
export function gambar(img, id) {
  img.classList.remove('foto');
  img.onerror = () => { img.onerror = null; img.classList.add('foto'); img.src = `./gambar/${id}.jpg`; };
  img.src = `./gambar/${id}.webp`;
  return img;
}
const picture = (id, lazy = true) => gambar(make('img', { alt: '', width: 480, height: 480, loading: lazy ? 'lazy' : 'eager', decoding: 'async' }), id);

/** The front page: every asset, by kind or by name. It works before anything 3D has arrived. */
export class Pustaka {
  constructor({ pick, close }) {
    this.kind = ''; this.used = new Set(); this.pick = pick;
    this.models = KATALOG.filter((k) => k.file).length;
    const total = `${Math.max(500, Math.floor(this.models / 50) * 50)}+`; // more are on their way, and nobody counts to the last one
    this.lists = Object.fromEntries(Object.keys(JENIS).map((jenis) => [jenis,
      [...(jenis === 'baju' ? [{ ...KATALOG.find((k) => k.id === 'pemuda'), nama: 'Baju biasa' }] : []), ...KATALOG.filter((k) => k.jenis === jenis)]]));
    for (const el of document.querySelectorAll('.total')) el.textContent = total;
    for (const [id, text] of [['', 'Semua'], ...Object.entries(JENIS)]) {
      const b = make('button', { type: 'button' }, make('span', { textContent: text }), make('small', { textContent: id ? this.lists[id].length : total }));
      b.dataset.filter = id;
      b.addEventListener('click', () => this.show(id));
      $('#kinds').append(b);
    }
    for (const [jenis, id] of Object.entries(FRONT)) {
      const b = make('button', { type: 'button', className: 'tile jenis' }, make('b', { textContent: JENIS[jenis] }), make('small', { textContent: `${this.lists[jenis].length} aset` }),
        make('span', { className: 'go', innerHTML: icon(OUT) }), picture(id, false));
      b.addEventListener('click', () => this.show(jenis));
      $('#four').append(b);
    }
    this.search = $('#cari');
    this.search.addEventListener('input', () => { this.draw(); $('#gallery').scrollTop = 0; });
    $('#wipe').addEventListener('click', () => { this.clear(); this.search.focus(); });
    $('#semua').addEventListener('click', () => $('#kinds').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }));
    $('#izin').addEventListener('click', () => $('#lisensi').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }));
    $('#cards').addEventListener('click', (e) => {
      const b = e.target.closest('button');
      if (b?.dataset.zip) unduh(KATALOG.find((k) => k.id === b.dataset.zip)); else if (b?.dataset.id) pick(b.dataset.id); else if (b?.dataset.all) this.show(b.dataset.all); else if (b) this.show('');
    });
    for (const b of document.querySelectorAll('#close, #play')) b.addEventListener('click', close);
    $('footer').prepend(this.ask());
    this.stageSeen = true;
    new IntersectionObserver(([e]) => { this.stageSeen = e.isIntersecting; $('#close').hidden = e.isIntersecting; }, { root: $('#gallery') }).observe($('#stage'));
    this.draw();
  }

  /** The invitation to buy a coffee. */
  ask() {
    return make('aside', { className: 'ajak' }, make('div', {}, make('strong', { textContent: 'Suka asetnya? Traktir kopi, yuk.' }),
      make('p', { textContent: 'Semua aset di sini gratis dipakai. Secangkir kopi darimu bikin koleksinya terus bertambah.' })),
    make('a', { href: KOPI, target: '_blank', rel: 'noopener', innerHTML: `${icon(CUP)}<span>Traktir kopi di Teer</span>` }));
  }

  /** One kind, or everything with ''. */
  show(kind) {
    this.kind = kind; this.search.value = '';
    this.draw();
    $('#gallery').scrollTop = 0;
    const b = $(`[data-filter="${kind}"]`), row = $('#kinds');
    row.scrollLeft = b.offsetLeft - (row.clientWidth - b.offsetWidth) / 2;
  }

  clear() { this.search.value = ''; this.draw(); }

  card(k, note) {
    const b = make('button', { type: 'button' }, make('span', { className: 'pic' }, picture(k.id)), make('b', { textContent: k.nama }));
    if (note) b.append(make('small', { textContent: note }));
    b.dataset.id = k.id;
    b.setAttribute('aria-pressed', this.used.has(k.id));
    if (!k.file) return b;
    const down = make('button', { type: 'button', className: 'down', title: 'Unduh ZIP', innerHTML: icon(DOWN) });
    down.dataset.zip = k.id; down.setAttribute('aria-label', `Unduh ${k.nama}`);
    return make('div', { className: 'aset' }, b, down);
  }

  draw() {
    const words = plain(this.search.value).split(/\s+/).filter(Boolean), kind = words.length ? null : this.kind;
    $('#wipe').hidden = !this.search.value;
    $('#stage').hidden = kind !== '';
    for (const b of document.querySelectorAll('[data-filter]')) b.setAttribute('aria-pressed', b.dataset.filter === kind);
    const title = (text, n) => make('h2', {}, text, make('small', { textContent: n }));
    const grid = (list, note) => make('div', { className: 'cards grid' }, ...list.map((k) => this.card(k, note?.(k))));
    const out = [];
    if (words.length) {
      const found = KATALOG.filter((k) => { const text = plain(`${k.nama} ${JENIS[k.jenis]} ${k.id}`); return words.every((w) => text.includes(w)); });
      out.push(title(found.length ? `Hasil untuk “${this.search.value.trim()}”` : `“${this.search.value.trim()}” belum ada`, found.length || ''));
      if (found.length) out.push(grid(found, (k) => JENIS[k.jenis]));
      else out.push(make('p', { textContent: 'Coba kata yang lebih pendek, misalnya “motor”, “warung”, atau “kucing”.' }), make('button', { type: 'button', className: 'soft', textContent: 'Lihat semua aset' }));
    } else if (kind) out.push(title(JENIS[kind], this.lists[kind].length), grid(this.lists[kind]));
    else for (const [jenis, list] of Object.entries(this.lists)) {
      const few = list.length <= SHELF ? list : Array.from({ length: SHELF }, (_, i) => list[Math.floor(i * list.length / SHELF)]); // a taste of the whole kind, not only its oldest
      const all = make('button', { type: 'button', className: 'all', innerHTML: `<span>Lihat semua</span>${icon(NEXT)}` });
      all.dataset.all = jenis; all.setAttribute('aria-label', `Lihat semua ${JENIS[jenis]}`);
      out.push(make('section', {}, make('div', { className: 'head' }, title(JENIS[jenis], list.length), all), make('div', { className: 'cards shelf' }, ...few.map((k) => this.card(k)))));
      if (out.length === 2) out.push(this.ask()); // after two rows, while they are still looking
    }
    $('#cards').replaceChildren(...out);
    this.progress(this.loading);
  }

  /** What is on stage now. */
  mark(ids) {
    this.used = new Set(ids);
    for (const b of document.querySelectorAll('#cards [data-id]')) b.setAttribute('aria-pressed', this.used.has(b.dataset.id));
  }

  /** The card that is being fetched, and how much of it is here (0 to 1). */
  progress(id, part = 0) {
    this.loading = id;
    for (const b of document.querySelectorAll('#cards [data-id]')) {
      b.classList.toggle('loading', b.dataset.id === id);
      if (b.dataset.id === id) b.style.setProperty('--done', part);
    }
    $('#busy').style.setProperty('--done', part);
  }

  say(text) { $('#busy').hidden = !text; $('#busy span').textContent = text ?? ''; }
}
