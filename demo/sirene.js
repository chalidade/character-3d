/** A police siren of our own, played by the browser itself: a tone that slides up and down. */
export class Sirene {
  constructor() {
    const c = this.context = new AudioContext();
    this.out = c.createGain();
    this.out.gain.value = 0;
    const horn = c.createBiquadFilter(); // the horn lets the middle through
    horn.type = 'bandpass';
    horn.frequency.value = 1100;
    horn.Q.value = 0.8;
    horn.connect(this.out).connect(c.destination);
    const tone = c.createOscillator(), slide = c.createOscillator(), reach = c.createGain(), level = c.createGain();
    tone.type = 'sawtooth';
    tone.frequency.value = 900;
    slide.type = 'triangle';
    slide.frequency.value = 0.28; // up and down once in about three and a half seconds
    reach.gain.value = 330;
    level.gain.value = 0.35;
    slide.connect(reach).connect(tone.frequency);
    tone.connect(level).connect(horn);
    tone.start();
    slide.start();
  }

  loudness(v) { this.out.gain.setTargetAtTime(v, this.context.currentTime, 0.15); }

  stop() {
    this.loudness(0);
    setTimeout(() => this.context.close(), 700);
  }
}
