import { JENIS, KATALOG } from './katalog.js';

const $ = (s) => document.querySelector(s);
const GRID = 'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z';
const NEXT = 'M9 5l7 7-7 7';
const SHELF = 12; // cards in a row on the first view; the rest is one press away
const FACE = { baju: 'pemuda-batik', bangunan: 'warung-bu-tini', lapak: 'gerobak-bakso', perabot: 'televisi', properti: 'pohon-kelapa', perintilan: 'perintilan-payung' }; // what stands for a kind in the list
const plain = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const icon = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
const make = (tag, props = {}, ...inside) => { const el = Object.assign(document.createElement(tag), props); el.append(...inside); return el; };
const picture = (id) => make('img', { src: `./gambar/${id}.jpg`, alt: '', width: 320, height: 320, loading: 'lazy', decoding: 'async' });

/** The front page: every asset, by kind or by name. It works before anything 3D has arrived. */
export class Pustaka {
  constructor({ pick, close }) {
    this.kind = ''; this.used = new Set(); this.pick = pick;
    this.models = KATALOG.filter((k) => k.file).length;
    this.lists = Object.fromEntries(Object.keys(JENIS).map((jenis) => [jenis,
      [...(jenis === 'baju' ? [{ ...KATALOG.find((k) => k.id === 'pemuda'), nama: 'Baju biasa' }] : []), ...KATALOG.filter((k) => k.jenis === jenis)]]));
    $('#total').textContent = this.models;
    for (const [id, text] of [['', 'Semua aset'], ...Object.entries(JENIS)]) {
      const b = make('button', { type: 'button' }, id ? picture(FACE[id] ?? this.lists[id][0].id) : make('i', { innerHTML: icon(GRID) }),
        make('span', { textContent: text }), make('small', { textContent: id ? this.lists[id].length : this.models }));
      b.dataset.filter = id;
      b.addEventListener('click', () => this.show(id));
      $('#kinds').append(b);
    }
    this.search = $('#cari');
    this.search.addEventListener('input', () => { this.draw(); $('#gallery').scrollTop = 0; });
    $('#wipe').addEventListener('click', () => { this.clear(); this.search.focus(); });
    $('#cards').addEventListener('click', (e) => {
      const b = e.target.closest('button');
      if (b?.dataset.id) pick(b.dataset.id); else if (b?.dataset.all) this.show(b.dataset.all); else if (b) this.show('');
    });
    for (const b of document.querySelectorAll('#close, #play')) b.addEventListener('click', close);
    this.stageSeen = true;
    new IntersectionObserver(([e]) => { this.stageSeen = e.isIntersecting; $('#close').hidden = e.isIntersecting; }, { root: $('#gallery') }).observe($('#stage'));
    this.draw();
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
    return b;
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
