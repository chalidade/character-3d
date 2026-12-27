/** The music of the sound truck: a beat of our own, played by the browser itself. It follows `car.beat`'s tempo and fades with distance. */
export class Horeg {
  constructor(tempo) {
    this.context = new AudioContext();
    const c = this.context;
    this.out = c.createGain();
    this.out.gain.value = 0;
    const squash = c.createDynamicsCompressor();
    this.out.connect(squash).connect(c.destination);
    const samples = c.createBuffer(1, c.sampleRate / 2, c.sampleRate);
    const data = samples.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    this.hiss = samples;
    this.step = 60 / tempo / 4; // a sixteenth
    this.start = c.currentTime + 0.08;
    this.next = 0;
    this.fill = this.fill.bind(this);
    this.timer = setInterval(this.fill, 60);
  }

  /** Beats since the start. */
  get beat() { return Math.max(0, (this.context.currentTime - this.start) / this.step / 4); }

  loudness(v) { this.out.gain.setTargetAtTime(v, this.context.currentTime, 0.15); }

  stop() {
    clearInterval(this.timer);
    this.loudness(0);
    setTimeout(() => this.context.close(), 700);
  }

  tone(t, from, to, long, level, type = 'sine') {
    const c = this.context, o = c.createOscillator(), g = c.createGain();
    o.type = type;
    o.frequency.setValueAtTime(from, t);
    o.frequency.exponentialRampToValueAtTime(to, t + long * 0.6);
    g.gain.setValueAtTime(level, t);
    g.gain.exponentialRampToValueAtTime(0.001, t + long);
    o.connect(g).connect(this.out);
    o.start(t);
    o.stop(t + long);
  }

  noise(t, pitch, long, level) {
    const c = this.context, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = this.hiss;
    f.type = 'bandpass';
    f.frequency.value = pitch;
    g.gain.setValueAtTime(level, t);
    g.gain.exponentialRampToValueAtTime(0.001, t + long);
    s.connect(f).connect(g).connect(this.out);
    s.start(t);
    s.stop(t + long);
  }

  fill() { // schedule a little ahead
    const c = this.context;
    if (this.start + this.next * this.step < c.currentTime - 1) this.next = Math.ceil((c.currentTime - this.start) / this.step); // the tab was asleep
    for (; this.start + this.next * this.step < c.currentTime + 0.25; this.next++) {
      const i = this.next, s = i % 16, bar = Math.floor(i / 16) % 8;
      const t = Math.max(this.start + i * this.step, c.currentTime);
      if (s % 4 === 0) this.tone(t, 150, 42, 0.32, 1);
      if (s % 4 === 2) this.tone(t, [55, 55, 65.4, 49][bar >> 1], [55, 55, 65.4, 49][bar >> 1], 0.2, 0.55, 'triangle'); // bass between the beats
      if (s % 8 === 4) this.noise(t, 1700, 0.14, 0.5);
      if (s % 2 === 0) this.noise(t, 8000, 0.04, s % 4 === 2 ? 0.28 : 0.12);
      if ([3, 6, 11, 14].includes(s)) this.tone(t, s === 6 || s === 14 ? 330 : 210, 150, 0.09, 0.35); // drum by hand
      const note = [0, null, 3, null, 5, 3, null, 7, null, 5, 3, null, 0, null, -2, null][(s + (bar % 2 ? 4 : 0)) % 16];
      if (bar > 1 && note !== null) this.tone(t, 440 * 2 ** (note / 12), 440 * 2 ** (note / 12), 0.16, 0.13, 'square');
    }
  }
}
