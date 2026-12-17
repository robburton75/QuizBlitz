/**
 * A small offline synthesiser used to compose the bundled background music.
 *
 * Everything here is plain arithmetic on sample buffers: no samples, loops or
 * presets from anywhere else go into the tracks, so the result is entirely
 * original and owned by the project (see public/assets/music/LICENSE.md).
 */

export const SR = 44100;
const TAU = Math.PI * 2;

/* ---- Deterministic randomness ------------------------------------------------------------------ */

/** Mulberry32: a tiny seeded PRNG, so every render of a track is bit-identical. */
export const rng = (seed: number) => {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

export const mtof = (midi: number) => 440 * Math.pow(2, (midi - 69) / 12);

/* ---- Building blocks --------------------------------------------------------------------------- */

/** Topology-preserving state-variable filter (Simper). Returns low/band/high outputs. */
export class Svf {
  private ic1 = 0;
  private ic2 = 0;
  lp = 0;
  bp = 0;
  hp = 0;
  process(x: number, cutoff: number, q = 0.707): void {
    const fc = Math.min(Math.max(cutoff, 20), SR * 0.45);
    const g = Math.tan((Math.PI * fc) / SR);
    const k = 1 / q;
    const a1 = 1 / (1 + g * (g + k));
    const a2 = g * a1;
    const a3 = g * a2;
    const v3 = x - this.ic2;
    const v1 = a1 * this.ic1 + a2 * v3;
    const v2 = this.ic2 + a2 * this.ic1 + a3 * v3;
    this.ic1 = 2 * v1 - this.ic1;
    this.ic2 = 2 * v2 - this.ic2;
    this.lp = v2;
    this.bp = v1;
    this.hp = x - k * v1 - v2;
  }
}

/** PolyBLEP correction, removes most aliasing from saw and square waves. */
const blep = (t: number, dt: number): number => {
  if (t < dt) {
    const x = t / dt;
    return x + x - x * x - 1;
  }
  if (t > 1 - dt) {
    const x = (t - 1) / dt;
    return x * x + x + x + 1;
  }
  return 0;
};

/** Band-limited sawtooth oscillator. */
class Saw {
  private phase: number;
  constructor(phase = 0) {
    this.phase = phase;
  }
  next(freq: number): number {
    const dt = freq / SR;
    const v = 2 * this.phase - 1 - blep(this.phase, dt);
    this.phase += dt;
    if (this.phase >= 1) this.phase -= 1;
    return v;
  }
}

/** Band-limited pulse oscillator. */
class Pulse {
  private phase = 0;
  next(freq: number, width = 0.5): number {
    const dt = freq / SR;
    let v = this.phase < width ? 1 : -1;
    v += blep(this.phase, dt);
    v -= blep((this.phase + 1 - width) % 1, dt);
    this.phase += dt;
    if (this.phase >= 1) this.phase -= 1;
    return v;
  }
}

/** Attack / decay / sustain / release envelope evaluated at time t for a note held `hold` seconds. */
const adsr = (t: number, hold: number, a: number, d: number, s: number, r: number): number => {
  const held = (x: number) => (x < a ? x / a : x < a + d ? 1 - (1 - s) * ((x - a) / d) : s);
  if (t < hold) return held(t);
  const level = held(hold);
  const rt = t - hold;
  return rt >= r ? 0 : level * (1 - rt / r);
};

/* ---- Instruments ------------------------------------------------------------------------------- */

/**
 * Every instrument renders one note into a mono buffer. `dur` is how long the
 * note is held in seconds; the buffer may run longer for the release tail.
 */
export type Instrument = (freq: number, dur: number, vel: number, random: () => number) => Float32Array;

const buffer = (seconds: number) => new Float32Array(Math.max(1, Math.ceil(seconds * SR)));

export const kick: Instrument = (_f, _d, vel, random) => {
  const out = buffer(0.5);
  let phase = 0;
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    const f = 46 + 120 * Math.exp(-t * 30);
    phase += f / SR;
    const body = Math.sin(TAU * phase) * Math.exp(-t * 6.5);
    const click = (random() * 2 - 1) * Math.exp(-t * 400) * 0.25;
    out[i] = Math.tanh((body + click) * 1.6) * vel;
  }
  return out;
};

export const snare: Instrument = (_f, _d, vel, random) => {
  const out = buffer(0.4);
  const f = new Svf();
  let phase = 0;
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    phase += (180 + 40 * Math.exp(-t * 60)) / SR;
    const tone = Math.sin(TAU * phase) * Math.exp(-t * 25) * 0.55;
    f.process(random() * 2 - 1, 2600, 0.6);
    const noise = f.bp * 1.4 * Math.exp(-t * 13);
    out[i] = (tone + noise) * vel;
  }
  return out;
};

export const clap: Instrument = (_f, _d, vel, random) => {
  const out = buffer(0.35);
  const f = new Svf();
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    const bursts = [0, 0.011, 0.022].reduce((s, b) => s + (t >= b ? Math.exp(-(t - b) * 180) : 0), 0);
    const env = Math.max(bursts * 0.6, t > 0.022 ? Math.exp(-(t - 0.022) * 16) * 0.7 : 0);
    f.process(random() * 2 - 1, 1300, 1.2);
    out[i] = f.bp * env * 1.6 * vel;
  }
  return out;
};

/** Short finger snap / rim click. */
export const snap: Instrument = (_f, _d, vel, random) => {
  const out = buffer(0.15);
  const f = new Svf();
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    f.process(random() * 2 - 1, 3200, 2.5);
    out[i] = f.bp * Math.exp(-t * 55) * 2.2 * vel;
  }
  return out;
};

export const hat: Instrument = (_f, dur, vel, random) => {
  const open = dur > 0.2;
  const out = buffer(open ? 0.45 : 0.09);
  const f = new Svf();
  const decay = open ? 9 : 55;
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    f.process(random() * 2 - 1, 8000, 0.8);
    out[i] = f.hp * Math.exp(-t * decay) * 0.55 * vel;
  }
  return out;
};

export const shaker: Instrument = (_f, _d, vel, random) => {
  const out = buffer(0.12);
  const f = new Svf();
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    const env = Math.min(1, t / 0.018) * Math.exp(-t * 32);
    f.process(random() * 2 - 1, 6000, 0.7);
    out[i] = f.hp * env * 0.5 * vel;
  }
  return out;
};

/** Low tom, used for tension hits. */
export const tom: Instrument = (freq, _d, vel) => {
  const out = buffer(0.7);
  let phase = 0;
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    phase += (freq * (1 + 0.5 * Math.exp(-t * 18))) / SR;
    out[i] = Math.tanh(Math.sin(TAU * phase) * 1.4) * Math.exp(-t * 5) * vel;
  }
  return out;
};

/** Saw + sub bass through a filter with a plucky envelope. */
export const bass: Instrument = (freq, dur, vel) => {
  const out = buffer(dur + 0.08);
  const saw = new Saw();
  const f = new Svf();
  let sub = 0;
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    sub += freq / SR;
    const cutoff = 260 + 1100 * Math.exp(-t * 14);
    f.process(saw.next(freq), cutoff, 0.9);
    const amp = adsr(t, dur, 0.004, 0.18, 0.75, 0.06);
    out[i] = (f.lp * 0.7 + Math.sin(TAU * sub) * 0.6) * amp * vel;
  }
  return out;
};

/** Round, warm bass for the slower tracks. */
export const softBass: Instrument = (freq, dur, vel) => {
  const out = buffer(dur + 0.15);
  let p = 0;
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    p += freq / SR;
    const amp = adsr(t, dur, 0.01, 0.3, 0.7, 0.12);
    out[i] = (Math.sin(TAU * p) + 0.25 * Math.sin(2 * TAU * p) * Math.exp(-t * 4)) * amp * vel * 0.8;
  }
  return out;
};

/** Plucked upright / pizzicato string (Karplus-Strong). */
export const pizz: Instrument = (freq, dur, vel, random) => {
  const out = buffer(Math.min(dur, 0.6) + 0.5);
  const n = Math.max(2, Math.round(SR / freq));
  const line = new Float32Array(n);
  for (let i = 0; i < n; i++) line[i] = random() * 2 - 1;
  let idx = 0;
  const f = new Svf();
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    const next = (idx + 1) % n;
    const v = line[idx];
    line[idx] = 0.497 * (v + line[next]);
    idx = next;
    f.process(v, 2200, 0.7);
    out[i] = f.lp * Math.exp(-t * 3.2) * vel * 0.9;
  }
  return out;
};

/** Detuned three-oscillator pad with a slow attack. */
export const pad: Instrument = (freq, dur, vel, random) => {
  const out = buffer(dur + 1.2);
  const oscs = [-0.09, 0, 0.08].map(() => new Saw(random()));
  const detune = [Math.pow(2, -9 / 1200), 1, Math.pow(2, 8 / 1200)];
  const f = new Svf();
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    let s = 0;
    for (let k = 0; k < 3; k++) s += oscs[k].next(freq * detune[k]);
    f.process(s / 3, 900 + 500 * Math.sin(TAU * 0.11 * t), 0.6);
    out[i] = f.lp * adsr(t, dur, 0.45, 0.6, 0.8, 1.1) * vel * 0.55;
  }
  return out;
};

/** Bright saw pluck for arpeggios. */
export const pluck: Instrument = (freq, dur, vel, random) => {
  const out = buffer(dur + 0.35);
  const a = new Saw(random());
  const b = new Saw(random());
  const f = new Svf();
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    const s = (a.next(freq) + b.next(freq * 1.006)) * 0.5;
    f.process(s, 500 + 4200 * Math.exp(-t * 18), 1.1);
    out[i] = f.lp * Math.exp(-t * 7) * vel * 0.6;
  }
  return out;
};

/** Short chord stab with a square-wave bite. */
export const stab: Instrument = (freq, dur, vel) => {
  const out = buffer(dur + 0.12);
  const p = new Pulse();
  const f = new Svf();
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    f.process(p.next(freq, 0.35), 700 + 2600 * Math.exp(-t * 22), 1.3);
    out[i] = f.lp * adsr(t, dur, 0.003, 0.12, 0.35, 0.08) * vel * 0.5;
  }
  return out;
};

/** FM electric piano. */
export const epiano: Instrument = (freq, dur, vel) => {
  const out = buffer(dur + 0.8);
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    const index = 0.4 + 1.6 * Math.exp(-t * 6) * vel;
    const mod = Math.sin(TAU * freq * t) * index;
    const tine = Math.sin(TAU * freq * 7 * t) * 0.08 * Math.exp(-t * 18);
    const amp = adsr(t, dur, 0.004, 1.4, 0.35, 0.5) * Math.exp(-t * 0.6);
    out[i] = (Math.sin(TAU * freq * t + mod) + tine) * amp * vel * 0.45;
  }
  return out;
};

/** Marimba: a fundamental plus fast-decaying overtones. */
export const marimba: Instrument = (freq, _d, vel) => {
  const out = buffer(0.9);
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    const s =
      Math.sin(TAU * freq * t) * Math.exp(-t * 5) +
      0.35 * Math.sin(TAU * freq * 3.93 * t) * Math.exp(-t * 18) +
      0.12 * Math.sin(TAU * freq * 9.4 * t) * Math.exp(-t * 40);
    out[i] = s * Math.min(1, t / 0.002) * vel * 0.6;
  }
  return out;
};

/** Glassy FM bell for top-line melodies. */
export const bell: Instrument = (freq, dur, vel) => {
  const out = buffer(dur + 1.0);
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    const mod = Math.sin(TAU * freq * 3.5 * t) * 2.2 * Math.exp(-t * 3);
    const amp = Math.min(1, t / 0.003) * Math.exp(-t * 2.6);
    out[i] = Math.sin(TAU * freq * t + mod) * amp * vel * 0.32;
  }
  return out;
};

/** Soft square lead with vibrato. */
export const lead: Instrument = (freq, dur, vel) => {
  const out = buffer(dur + 0.2);
  const p = new Pulse();
  const f = new Svf();
  for (let i = 0; i < out.length; i++) {
    const t = i / SR;
    const vib = 1 + 0.004 * Math.sin(TAU * 5.2 * t) * Math.min(1, t / 0.3);
    f.process(p.next(freq * vib, 0.42), 2400, 0.7);
    out[i] = f.lp * adsr(t, dur, 0.02, 0.2, 0.7, 0.15) * vel * 0.32;
  }
  return out;
};

/** Filtered noise swell leading into a section. */
export const riser: Instrument = (_f, dur, vel, random) => {
  const out = buffer(dur);
  const f = new Svf();
  for (let i = 0; i < out.length; i++) {
    const x = i / out.length;
    f.process(random() * 2 - 1, 400 + 7000 * x * x, 1.5);
    out[i] = f.bp * x * x * vel * 0.5;
  }
  return out;
};

/** Quiet vinyl-style crackle bed for the lo-fi track. */
export const crackle: Instrument = (_f, dur, vel, random) => {
  const out = buffer(dur);
  const f = new Svf();
  for (let i = 0; i < out.length; i++) {
    f.process(random() * 2 - 1, 3500, 0.5);
    const pop = random() < 0.0004 ? (random() * 2 - 1) * 0.6 : 0;
    out[i] = (f.lp * 0.025 + pop) * vel;
  }
  return out;
};

/* ---- Effects ----------------------------------------------------------------------------------- */

/** Freeverb-style reverb (8 damped combs + 4 allpasses per side). */
export const reverb = (L: Float32Array, R: Float32Array, size = 0.84, damp = 0.3): [Float32Array, Float32Array] => {
  const combs = [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617];
  const allpasses = [556, 441, 341, 225];
  const side = (input: Float32Array, spread: number): Float32Array => {
    const out = new Float32Array(input.length);
    for (const len of combs) {
      const n = len + spread;
      const buf = new Float32Array(n);
      let idx = 0;
      let store = 0;
      for (let i = 0; i < input.length; i++) {
        const y = buf[idx];
        store = y * (1 - damp) + store * damp;
        buf[idx] = input[i] * 0.015 + store * size;
        idx = (idx + 1) % n;
        out[i] += y;
      }
    }
    for (const len of allpasses) {
      const n = len + spread;
      const buf = new Float32Array(n);
      let idx = 0;
      for (let i = 0; i < out.length; i++) {
        const b = buf[idx];
        buf[idx] = out[i] + b * 0.5;
        out[i] = b - out[i];
        idx = (idx + 1) % n;
      }
    }
    return out;
  };
  return [side(L, 0), side(R, 23)];
};

/** Ping-pong feedback delay. */
export const delay = (L: Float32Array, R: Float32Array, seconds: number, feedback = 0.38): [Float32Array, Float32Array] => {
  const n = Math.round(seconds * SR);
  const oL = new Float32Array(L.length);
  const oR = new Float32Array(R.length);
  const f = new Svf();
  for (let i = n; i < L.length; i++) {
    // Darken the repeats a little each pass.
    f.process(R[i - n] + oR[i - n] * feedback, 3500);
    oL[i] = f.lp;
    oR[i] = L[i - n] + oL[i - n] * feedback;
  }
  return [oL, oR];
};

/* ---- WAV output -------------------------------------------------------------------------------- */

export const encodeWav = (L: Float32Array, R: Float32Array): Buffer => {
  const frames = L.length;
  const out = Buffer.alloc(44 + frames * 4);
  out.write('RIFF', 0);
  out.writeUInt32LE(36 + frames * 4, 4);
  out.write('WAVE', 8);
  out.write('fmt ', 12);
  out.writeUInt32LE(16, 16);
  out.writeUInt16LE(1, 20);
  out.writeUInt16LE(2, 22);
  out.writeUInt32LE(SR, 24);
  out.writeUInt32LE(SR * 4, 28);
  out.writeUInt16LE(4, 32);
  out.writeUInt16LE(16, 34);
  out.write('data', 36);
  out.writeUInt32LE(frames * 4, 40);
  for (let i = 0; i < frames; i++) {
    const clamp = (v: number) => Math.max(-1, Math.min(1, v));
    out.writeInt16LE(Math.round(clamp(L[i]) * 32767), 44 + i * 4);
    out.writeInt16LE(Math.round(clamp(R[i]) * 32767), 46 + i * 4);
  }
  return out;
};
