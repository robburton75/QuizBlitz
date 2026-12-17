/**
 * Composes the bundled background-music library from scratch.
 *
 *   npm run music:compose                    every track
 *   npm run music:compose -- --only bolt-rush
 *
 * Each track is written note by note below and rendered by ./synth.ts, then
 * loudness-normalised and encoded to MP3 with ffmpeg into
 * public/assets/music/. No third-party samples or loops are used, so the
 * tracks are original works owned by the project: there is nothing for
 * YouTube Content ID, Facebook/Instagram Rights Manager or TikTok to match
 * them against. See public/assets/music/LICENSE.md.
 *
 * The output is deterministic: running this again produces the same audio.
 */
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {
  SR,
  bass,
  bell,
  clap,
  crackle,
  delay,
  encodeWav,
  epiano,
  hat,
  kick,
  lead,
  marimba,
  mtof,
  pad,
  pizz,
  pluck,
  reverb,
  riser,
  rng,
  shaker,
  snap,
  snare,
  softBass,
  stab,
  tom,
  type Instrument,
} from './synth';

const OUT_DIR = path.resolve(__dirname, '..', '..', 'public', 'assets', 'music');
/** Integrated loudness of every track, so the rotation never jumps in volume. */
const TARGET_LUFS = -16;

/* ---- Arrangement engine ------------------------------------------------------------------------ */

type BusName = 'drums' | 'bass' | 'keys' | 'lead' | 'fx';

interface BusSettings {
  gain: number;
  reverb: number;
  delay: number;
  /** 0-1 sidechain ducking from the kick. */
  duck: number;
}

interface NoteOptions {
  bus: BusName;
  pan?: number;
  /** Seconds added to the start (humanise / strum). */
  nudge?: number;
}

class Song {
  readonly beatSeconds: number;
  readonly length: number;
  private readonly buses = new Map<BusName, { L: Float32Array; R: Float32Array }>();
  private readonly kicks: number[] = [];
  private readonly random: () => number;

  constructor(
    readonly bpm: number,
    readonly bars: number,
    seed: number,
    private readonly settings: Record<BusName, BusSettings>,
    /** 0-1: how far 16th-note offbeats are pushed late (0 = straight). */
    private readonly swing = 0,
    private readonly delayBeats = 0.75,
  ) {
    this.beatSeconds = 60 / bpm;
    this.random = rng(seed);
    this.length = Math.ceil((bars * 4 * this.beatSeconds + 3) * SR);
    for (const name of Object.keys(settings) as BusName[]) {
      this.buses.set(name, { L: new Float32Array(this.length), R: new Float32Array(this.length) });
    }
  }

  /** Beat position to seconds, with swing on the off-16ths. */
  time(beat: number): number {
    const sixteenth = Math.round(beat * 4);
    const onGrid = Math.abs(beat * 4 - sixteenth) < 1e-6;
    const swung = onGrid && sixteenth % 2 === 1 ? beat + this.swing * 0.125 : beat;
    return swung * this.beatSeconds;
  }

  play(inst: Instrument, beat: number, lengthBeats: number, midi: number, vel: number, o: NoteOptions): void {
    const start = this.time(beat) + (o.nudge ?? 0);
    const voice = inst(mtof(midi), lengthBeats * this.beatSeconds, vel, this.random);
    if (inst === kick) this.kicks.push(start);
    const bus = this.buses.get(o.bus)!;
    const pan = o.pan ?? 0;
    const gl = Math.cos(((pan + 1) * Math.PI) / 4);
    const gr = Math.sin(((pan + 1) * Math.PI) / 4);
    const offset = Math.round(start * SR);
    for (let i = 0; i < voice.length && offset + i < this.length; i++) {
      if (offset + i < 0) continue;
      bus.L[offset + i] += voice[i] * gl;
      bus.R[offset + i] += voice[i] * gr;
    }
  }

  chord(inst: Instrument, beat: number, lengthBeats: number, notes: number[], vel: number, o: NoteOptions, strum = 0): void {
    notes.forEach((n, i) => this.play(inst, beat, lengthBeats, n, vel, { ...o, nudge: (o.nudge ?? 0) + i * strum, pan: (o.pan ?? 0) + (i - (notes.length - 1) / 2) * 0.18 }));
  }

  mix(): [Float32Array, Float32Array] {
    const L = new Float32Array(this.length);
    const R = new Float32Array(this.length);
    const sendRL = new Float32Array(this.length);
    const sendRR = new Float32Array(this.length);
    const sendDL = new Float32Array(this.length);
    const sendDR = new Float32Array(this.length);

    // Sidechain envelope: dips after every kick so the low end stays clean.
    const duckEnv = new Float32Array(this.length).fill(1);
    for (const k of this.kicks) {
      const start = Math.round(k * SR);
      for (let i = 0; i < SR * 0.3 && start + i < this.length; i++) {
        if (start + i < 0) continue;
        const dip = Math.exp(-(i / SR) * 11);
        duckEnv[start + i] = Math.min(duckEnv[start + i], 1 - dip);
      }
    }

    for (const [name, bus] of this.buses) {
      const s = this.settings[name];
      for (let i = 0; i < this.length; i++) {
        const g = s.gain * (1 - s.duck * (1 - duckEnv[i]));
        const l = bus.L[i] * g;
        const r = bus.R[i] * g;
        L[i] += l;
        R[i] += r;
        sendRL[i] += l * s.reverb;
        sendRR[i] += r * s.reverb;
        sendDL[i] += l * s.delay;
        sendDR[i] += r * s.delay;
      }
    }

    const [dl, dr] = delay(sendDL, sendDR, this.delayBeats * this.beatSeconds);
    for (let i = 0; i < this.length; i++) {
      sendRL[i] += dl[i] * 0.5;
      sendRR[i] += dr[i] * 0.5;
      L[i] += dl[i] * 0.6;
      R[i] += dr[i] * 0.6;
    }
    const [rl, rr] = reverb(sendRL, sendRR);
    let peak = 0;
    for (let i = 0; i < this.length; i++) {
      L[i] += rl[i];
      R[i] += rr[i];
      peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
    }
    // Normalise then soft-clip; ffmpeg sets the final loudness.
    const norm = 0.9 / (peak || 1);
    for (let i = 0; i < this.length; i++) {
      L[i] = Math.tanh(L[i] * norm * 1.1);
      R[i] = Math.tanh(R[i] * norm * 1.1);
    }
    return [L, R];
  }
}

/** A small melody generator: walks through chord tones and scale steps, seeded so phrases repeat. */
const melody = (
  chords: number[][],
  rhythm: Array<[number, number]>,
  scale: number[],
  low: number,
  high: number,
  seed: number,
): Array<{ bar: number; beat: number; len: number; midi: number }> => {
  const random = rng(seed);
  const inRange = (pcs: number[]) => {
    const out: number[] = [];
    for (let m = low; m <= high; m++) if (pcs.includes(((m % 12) + 12) % 12)) out.push(m);
    return out;
  };
  const scaleNotes = inRange(scale);
  let current = Math.round((low + high) / 2);
  const notes: Array<{ bar: number; beat: number; len: number; midi: number }> = [];
  chords.forEach((chord, bar) => {
    const tones = inRange(chord.map((n) => n % 12));
    rhythm.forEach(([beat, len], i) => {
      // Strong beats land on chord tones; the rest may step through the scale.
      const pool = i === 0 || beat % 1 === 0 ? tones : scaleNotes;
      const near = pool.filter((n) => Math.abs(n - current) <= 5 && n !== current);
      const choices = near.length ? near : pool;
      current = choices[Math.floor(random() * choices.length)];
      notes.push({ bar, beat, len, midi: current });
    });
  });
  return notes;
};

/* ---- Chords ------------------------------------------------------------------------------------ */

const triad = (root: number, minor = false) => [root, root + (minor ? 3 : 4), root + 7];
const seventh = (root: number, quality: 'maj7' | 'm7' | '7' | 'm9' | 'maj9' | '13') => {
  switch (quality) {
    case 'maj7':
      return [root, root + 4, root + 7, root + 11];
    case 'm7':
      return [root, root + 3, root + 7, root + 10];
    case '7':
      return [root, root + 4, root + 7, root + 10];
    case 'm9':
      return [root, root + 3, root + 7, root + 10, root + 14];
    case 'maj9':
      return [root, root + 4, root + 7, root + 11, root + 14];
    case '13':
      return [root, root + 4, root + 10, root + 14, root + 21];
  }
};

const C_MAJOR = [0, 2, 4, 5, 7, 9, 11];
const A_MINOR = [9, 11, 0, 2, 4, 5, 7];
const E_MINOR = [4, 6, 7, 9, 11, 0, 2];
const F_MAJOR = [5, 7, 9, 10, 0, 2, 4];

/* ---- Tracks ------------------------------------------------------------------------------------ */

interface TrackDefinition {
  id: string;
  title: string;
  compose: () => Song;
}

/** 1. Bright, four-on-the-floor pop. */
const boltRush = (): Song => {
  const s = new Song(120, 66, 101, {
    drums: { gain: 0.9, reverb: 0.08, delay: 0, duck: 0 },
    bass: { gain: 0.75, reverb: 0, delay: 0, duck: 0.6 },
    keys: { gain: 0.5, reverb: 0.35, delay: 0, duck: 0.5 },
    lead: { gain: 0.42, reverb: 0.4, delay: 0.3, duck: 0.2 },
    fx: { gain: 0.35, reverb: 0.5, delay: 0, duck: 0 },
  });
  const A = [triad(48), triad(43), triad(45, true), triad(41)]; // C G Am F
  const B = [triad(41), triad(43), triad(40, true), triad(45, true)]; // F G Em Am
  const section = (bar: number) =>
    bar < 4 ? 'intro' : bar < 20 ? 'A' : bar < 28 ? 'B' : bar < 32 ? 'break' : bar < 48 ? 'A' : bar < 56 ? 'B' : bar < 64 ? 'A' : 'end';
  const tune = melody(B, [[0, 1], [1.5, 0.5], [2, 1], [3, 0.5], [3.5, 0.5]], C_MAJOR, 72, 86, 7);
  const hook = melody(A, [[0, 0.75], [0.75, 0.75], [1.5, 1], [3, 1]], C_MAJOR, 72, 84, 11);

  for (let bar = 0; bar < s.bars; bar++) {
    const sec = section(bar);
    const chord = (sec === 'B' ? B : A)[bar % 4];
    const b0 = bar * 4;
    if (sec === 'end') {
      if (bar === 64) {
        s.play(kick, b0, 1, 36, 1, { bus: 'drums' });
        s.chord(pad, b0, 7, triad(60), 0.8, { bus: 'keys' });
        s.play(softBass, b0, 6, 36, 0.9, { bus: 'bass' });
        s.play(bell, b0, 4, 72, 0.7, { bus: 'lead' });
      }
      continue;
    }
    // Pad underneath everything.
    s.chord(pad, b0, 4, chord.map((n) => n + 12), sec === 'A' ? 0.45 : 0.7, { bus: 'keys' });
    // Hats on the offbeats from the start, shaker 16ths in the B section.
    for (let b = 0; b < 4; b++) s.play(hat, b0 + b + 0.5, 0.1, 0, sec === 'break' ? 0.5 : 0.8, { bus: 'drums', pan: 0.25 });
    if (sec === 'B') for (let x = 0; x < 16; x++) s.play(shaker, b0 + x / 4, 0.1, 0, x % 2 ? 0.7 : 0.4, { bus: 'drums', pan: -0.3 });
    if (sec === 'intro' || sec === 'break') {
      for (let x = 0; x < 8; x++) s.play(pluck, b0 + x / 2, 0.4, chord[x % 3] + 24, 0.45, { bus: 'keys', pan: x % 2 ? 0.4 : -0.4 });
      if (bar === 3 || bar === 31) s.play(riser, b0, 4, 0, 0.9, { bus: 'fx' });
      continue;
    }
    for (let b = 0; b < 4; b++) s.play(kick, b0 + b, 1, 36, 1, { bus: 'drums' });
    s.play(clap, b0 + 1, 0.5, 0, 0.8, { bus: 'drums' });
    s.play(clap, b0 + 3, 0.5, 0, 0.8, { bus: 'drums' });
    // Octave-jumping 8th-note bass.
    for (let x = 0; x < 8; x++) s.play(bass, b0 + x / 2, 0.45, chord[0] - 12 + (x % 2 ? 12 : 0), 0.85, { bus: 'bass' });
    // Rolling 16th arpeggio.
    const arp = [0, 1, 2, 1, 0, 1, 2, 3].map((i) => (i === 3 ? chord[0] + 12 : chord[i]) + 24);
    for (let x = 0; x < 16; x++) s.play(pluck, b0 + x / 4, 0.25, arp[x % 8], x % 4 === 0 ? 0.6 : 0.4, { bus: 'keys', pan: x % 2 ? 0.35 : -0.35 });
    const line = sec === 'B' ? tune : bar >= 32 ? hook : [];
    for (const n of line.filter((m) => m.bar === bar % 4)) s.play(bell, b0 + n.beat, n.len, n.midi, 0.75, { bus: 'lead', pan: 0.1 });
  }
  return s;
};

/** 2. Ticking clock and pulsing minor-key tension, the classic game-show countdown feel. */
const tickTock = (): Song => {
  const s = new Song(126, 70, 202, {
    drums: { gain: 0.85, reverb: 0.12, delay: 0, duck: 0 },
    bass: { gain: 0.75, reverb: 0, delay: 0, duck: 0.5 },
    keys: { gain: 0.5, reverb: 0.3, delay: 0.1, duck: 0.4 },
    lead: { gain: 0.4, reverb: 0.45, delay: 0.25, duck: 0.1 },
    fx: { gain: 0.3, reverb: 0.5, delay: 0, duck: 0 },
  });
  const A = [triad(45, true), triad(45, true), triad(41), triad(40)]; // Am Am F E
  const B = [triad(38, true), triad(45, true), triad(41), triad(40)]; // Dm Am F E
  const section = (bar: number) =>
    bar < 4 ? 'intro' : bar < 20 ? 'A' : bar < 36 ? 'B' : bar < 40 ? 'break' : bar < 56 ? 'A' : bar < 68 ? 'B' : 'end';
  const tune = melody(B, [[0, 2], [2, 1], [3, 1]], A_MINOR, 69, 81, 23);

  for (let bar = 0; bar < s.bars; bar++) {
    const sec = section(bar);
    const chord = (sec === 'B' ? B : A)[bar % 4];
    const b0 = bar * 4;
    if (sec === 'end') {
      if (bar === 68) {
        s.play(tom, b0, 1, 45, 1, { bus: 'drums' });
        s.chord(pad, b0, 6, triad(57, true), 0.7, { bus: 'keys' });
        s.play(softBass, b0, 5, 33, 0.9, { bus: 'bass' });
      }
      continue;
    }
    // The clock: tick-tock on every 8th, never stops.
    for (let x = 0; x < 8; x++) s.play(snap, b0 + x / 2, 0.1, 0, x % 2 ? 0.45 : 0.75, { bus: 'drums', pan: x % 2 ? 0.3 : -0.3 });
    s.chord(pad, b0, 4, chord.map((n) => n + 12), sec === 'break' ? 0.75 : 0.5, { bus: 'keys' });
    if (sec === 'intro' || sec === 'break') {
      if (bar % 2 === 1) s.play(tom, b0 + 3, 1, 43, 0.8, { bus: 'drums' });
      if (bar === 3 || bar === 39) s.play(riser, b0, 4, 0, 0.8, { bus: 'fx' });
      continue;
    }
    for (const b of [0, 1.5, 2, 3.5]) s.play(kick, b0 + b, 1, 36, b % 1 ? 0.75 : 1, { bus: 'drums' });
    s.play(snare, b0 + 1, 0.5, 0, 0.55, { bus: 'drums' });
    s.play(snare, b0 + 3, 0.5, 0, 0.55, { bus: 'drums' });
    for (let x = 0; x < 16; x++) s.play(hat, b0 + x / 4, 0.05, 0, x % 4 === 2 ? 0.55 : 0.25, { bus: 'drums', pan: 0.2 });
    // Pulsing 8th bass on the root.
    for (let x = 0; x < 8; x++) s.play(bass, b0 + x / 2, 0.3, chord[0] - 12, x % 2 ? 0.65 : 0.9, { bus: 'bass' });
    // Syncopated stabs.
    for (const b of [0, 1.5, 3]) s.chord(stab, b0 + b, 0.35, chord.map((n) => n + 12), 0.6, { bus: 'keys' });
    if (bar % 4 === 3) s.play(tom, b0 + 3.5, 0.5, 40, 0.7, { bus: 'drums', pan: -0.2 });
    if (sec === 'B') for (const n of tune.filter((m) => m.bar === bar % 4)) s.play(lead, b0 + n.beat, n.len, n.midi, 0.8, { bus: 'lead' });
  }
  return s;
};

/** 3. Retro synthwave cruise. */
const neonDrive = (): Song => {
  const s = new Song(
    100,
    56,
    303,
    {
      drums: { gain: 0.85, reverb: 0.25, delay: 0, duck: 0 },
      bass: { gain: 0.75, reverb: 0, delay: 0, duck: 0.55 },
      keys: { gain: 0.5, reverb: 0.4, delay: 0.25, duck: 0.45 },
      lead: { gain: 0.45, reverb: 0.4, delay: 0.35, duck: 0.15 },
      fx: { gain: 0.3, reverb: 0.5, delay: 0, duck: 0 },
    },
    0,
    0.75,
  );
  const A = [triad(40, true), triad(48), triad(43), triad(38)]; // Em C G D
  const B = [triad(48), triad(43), triad(38), triad(40, true)]; // C G D Em
  const section = (bar: number) =>
    bar < 4 ? 'intro' : bar < 20 ? 'A' : bar < 36 ? 'B' : bar < 40 ? 'break' : bar < 52 ? 'A' : 'end';
  const tune = melody(B, [[0, 1.5], [1.5, 1.5], [3, 1]], E_MINOR, 67, 79, 37);

  for (let bar = 0; bar < s.bars; bar++) {
    const sec = section(bar);
    const chord = (sec === 'B' ? B : A)[bar % 4];
    const b0 = bar * 4;
    if (sec === 'end') {
      if (bar === 52) {
        s.play(kick, b0, 1, 36, 1, { bus: 'drums' });
        s.chord(pad, b0, 8, triad(52, true), 0.8, { bus: 'keys' });
        s.play(softBass, b0, 7, 28, 0.9, { bus: 'bass' });
        s.play(lead, b0, 4, 71, 0.6, { bus: 'lead' });
      }
      continue;
    }
    s.chord(pad, b0, 4, chord.map((n) => n + 12), 0.65, { bus: 'keys' });
    // Delayed 8th arpeggio.
    for (let x = 0; x < 8; x++) s.play(pluck, b0 + x / 2, 0.4, chord[x % 3] + 24 + (x >= 6 ? 12 : 0), sec === 'B' ? 0.3 : 0.45, { bus: 'keys', pan: x % 2 ? 0.5 : -0.5 });
    if (sec === 'intro' || sec === 'break') {
      if (bar === 3 || bar === 39) s.play(riser, b0, 4, 0, 0.8, { bus: 'fx' });
      continue;
    }
    s.play(kick, b0, 1, 36, 1, { bus: 'drums' });
    s.play(kick, b0 + 2, 1, 36, 1, { bus: 'drums' });
    s.play(kick, b0 + 2.75, 1, 36, 0.6, { bus: 'drums' });
    s.play(snare, b0 + 1, 0.5, 0, 0.9, { bus: 'drums' });
    s.play(snare, b0 + 3, 0.5, 0, 0.9, { bus: 'drums' });
    for (let x = 0; x < 8; x++) s.play(hat, b0 + x / 2, 0.05, 0, x % 2 ? 0.6 : 0.35, { bus: 'drums', pan: 0.25 });
    // Driving 16th-note octave bass.
    for (let x = 0; x < 16; x++) s.play(bass, b0 + x / 4, 0.2, chord[0] - 12 + (x % 4 === 2 ? 12 : 0), x % 4 === 0 ? 0.9 : 0.6, { bus: 'bass' });
    if (sec === 'B') for (const n of tune.filter((m) => m.bar === bar % 4)) s.play(lead, b0 + n.beat, n.len, n.midi, 0.85, { bus: 'lead' });
  }
  return s;
};

/** 4. Laid-back, swung lo-fi hip-hop. */
const studyBreak = (): Song => {
  const s = new Song(
    84,
    46,
    404,
    {
      drums: { gain: 0.8, reverb: 0.1, delay: 0, duck: 0 },
      bass: { gain: 0.8, reverb: 0, delay: 0, duck: 0.3 },
      keys: { gain: 0.6, reverb: 0.3, delay: 0, duck: 0.3 },
      lead: { gain: 0.4, reverb: 0.4, delay: 0.3, duck: 0 },
      fx: { gain: 1, reverb: 0, delay: 0, duck: 0 },
    },
    0.55,
    0.75,
  );
  const prog = [seventh(50, 'm9'), seventh(43, '13'), seventh(48, 'maj9'), seventh(45, 'm7')]; // Dm9 G13 Cmaj9 Am7
  const section = (bar: number) => (bar < 2 ? 'intro' : bar < 18 ? 'A' : bar < 34 ? 'B' : bar < 44 ? 'A' : 'end');
  const tune = melody(prog, [[0.5, 0.5], [1, 1], [2.5, 0.5], [3, 1]], C_MAJOR, 72, 84, 41);

  s.play(crackle, 0, s.bars * 4 + 2, 0, 1, { bus: 'fx' });
  for (let bar = 0; bar < s.bars; bar++) {
    const sec = section(bar);
    const chord = prog[bar % 4];
    const b0 = bar * 4;
    if (sec === 'end') {
      if (bar === 44) {
        s.chord(epiano, b0, 6, seventh(62, 'm9'), 0.6, { bus: 'keys' }, 0.03);
        s.play(softBass, b0, 5, 38, 0.8, { bus: 'bass' });
      }
      continue;
    }
    // Lazy strummed Rhodes chords with an anticipation into the next bar.
    const voicing = chord.map((n) => n + 12);
    s.chord(epiano, b0, 2.4, voicing, 0.55, { bus: 'keys' }, 0.025);
    s.chord(epiano, b0 + 2.75, 1.1, voicing.slice(1), 0.4, { bus: 'keys' }, 0.02);
    if (sec === 'intro') continue;
    s.play(kick, b0, 1, 36, 0.9, { bus: 'drums' });
    s.play(kick, b0 + 1.75, 1, 36, 0.6, { bus: 'drums' });
    s.play(kick, b0 + 2.5, 1, 36, 0.8, { bus: 'drums' });
    s.play(snare, b0 + 1, 0.5, 0, 0.5, { bus: 'drums', nudge: 0.012 });
    s.play(snare, b0 + 3, 0.5, 0, 0.5, { bus: 'drums', nudge: 0.012 });
    for (let x = 0; x < 8; x++) s.play(hat, b0 + x / 2, 0.05, 0, x % 2 ? 0.35 : 0.55, { bus: 'drums', pan: 0.3 });
    s.play(softBass, b0, 1.8, chord[0] - 12, 0.9, { bus: 'bass' });
    s.play(softBass, b0 + 2.5, 1.2, chord[0] - 12 + 7, 0.7, { bus: 'bass' });
    if (sec === 'B') for (const n of tune.filter((m) => m.bar === bar % 4)) s.play(bell, b0 + n.beat, n.len, n.midi, 0.6, { bus: 'lead', pan: -0.15 });
  }
  return s;
};

/** 5. Playful pizzicato and marimba, light and bouncy. */
const puzzlePieces = (): Song => {
  const s = new Song(112, 62, 505, {
    drums: { gain: 0.75, reverb: 0.12, delay: 0, duck: 0 },
    bass: { gain: 0.9, reverb: 0.05, delay: 0, duck: 0.2 },
    keys: { gain: 0.6, reverb: 0.25, delay: 0, duck: 0.2 },
    lead: { gain: 0.45, reverb: 0.35, delay: 0.2, duck: 0 },
    fx: { gain: 0.3, reverb: 0.5, delay: 0, duck: 0 },
  });
  const A = [triad(41), triad(38, true), triad(46), triad(48)]; // F Dm Bb C
  const B = [triad(46), triad(48), triad(45, true), triad(38, true)]; // Bb C Am Dm
  const section = (bar: number) =>
    bar < 4 ? 'intro' : bar < 20 ? 'A' : bar < 36 ? 'B' : bar < 40 ? 'break' : bar < 56 ? 'A' : bar < 60 ? 'B' : 'end';
  const hook = melody(A, [[0, 0.5], [0.5, 0.5], [1, 0.5], [2, 0.5], [2.5, 0.5], [3, 1]], F_MAJOR, 72, 86, 53);
  const counter = melody(B, [[0, 1.5], [2, 2]], F_MAJOR, 76, 88, 59);

  for (let bar = 0; bar < s.bars; bar++) {
    const sec = section(bar);
    const chord = (sec === 'B' ? B : A)[bar % 4];
    const b0 = bar * 4;
    if (sec === 'end') {
      if (bar === 60) {
        s.chord(marimba, b0, 1, triad(65), 0.8, { bus: 'keys' }, 0.04);
        s.play(pizz, b0, 1, 41, 0.9, { bus: 'bass' });
        s.chord(pad, b0, 5, triad(53), 0.4, { bus: 'keys' });
      }
      continue;
    }
    // Walking pizzicato bass: root, fifth, octave, fifth.
    [0, 7, 12, 7].forEach((step, b) => s.play(pizz, b0 + b, 0.9, chord[0] + step, 0.85, { bus: 'bass' }));
    s.chord(pad, b0, 4, chord.map((n) => n + 12), 0.25, { bus: 'keys' });
    if (sec !== 'break') for (const n of hook.filter((m) => m.bar === bar % 4)) s.play(marimba, b0 + n.beat, n.len, n.midi, 0.8, { bus: 'keys', pan: 0.15 });
    if (sec === 'intro' || sec === 'break') {
      for (let x = 0; x < 4; x++) s.play(shaker, b0 + x + 0.5, 0.1, 0, 0.5, { bus: 'drums', pan: -0.3 });
      if (bar === 3 || bar === 39) s.play(riser, b0 + 2, 2, 0, 0.6, { bus: 'fx' });
      continue;
    }
    s.play(kick, b0, 1, 36, 0.85, { bus: 'drums' });
    s.play(kick, b0 + 2, 1, 36, 0.85, { bus: 'drums' });
    s.play(snap, b0 + 1, 0.1, 0, 0.9, { bus: 'drums', pan: 0.1 });
    s.play(snap, b0 + 3, 0.1, 0, 0.9, { bus: 'drums', pan: 0.1 });
    for (let x = 0; x < 8; x++) s.play(shaker, b0 + x / 2, 0.1, 0, x % 2 ? 0.6 : 0.35, { bus: 'drums', pan: -0.3 });
    if (sec === 'B') for (const n of counter.filter((m) => m.bar === bar % 4)) s.play(bell, b0 + n.beat, n.len, n.midi, 0.7, { bus: 'lead', pan: -0.2 });
  }
  return s;
};

const TRACKS: TrackDefinition[] = [
  { id: 'bolt-rush', title: 'Bolt Rush', compose: boltRush },
  { id: 'tick-tock', title: 'Tick Tock', compose: tickTock },
  { id: 'neon-drive', title: 'Neon Drive', compose: neonDrive },
  { id: 'study-break', title: 'Study Break', compose: studyBreak },
  { id: 'puzzle-pieces', title: 'Puzzle Pieces', compose: puzzlePieces },
];

/* ---- Encoding ---------------------------------------------------------------------------------- */

const ffmpeg = (args: string[]): void => {
  try {
    execFileSync('ffmpeg', args, { stdio: ['ignore', 'ignore', 'pipe'] });
  } catch (err) {
    if ((err as NodeJS.ErrnoException).code !== 'ENOENT') throw err;
    // No system ffmpeg: use the one that ships with Remotion.
    execFileSync('npx', ['remotion', 'ffmpeg', ...args], { stdio: ['ignore', 'ignore', 'pipe'] });
  }
};

const main = () => {
  const argv = process.argv.slice(2);
  if (argv.includes('--help')) {
    console.log('Usage: npm run music:compose [-- --only <id,id>]\nTracks: ' + TRACKS.map((t) => t.id).join(', '));
    return;
  }
  const onlyIdx = argv.indexOf('--only');
  const only = onlyIdx >= 0 ? argv[onlyIdx + 1]?.split(',') : undefined;
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'quizblitz-music-'));
  fs.mkdirSync(OUT_DIR, { recursive: true });
  for (const track of TRACKS.filter((t) => !only || only.includes(t.id))) {
    const started = Date.now();
    const song = track.compose();
    const [L, R] = song.mix();
    const wav = path.join(tmp, `${track.id}.wav`);
    fs.writeFileSync(wav, encodeWav(L, R));
    const mp3 = path.join(OUT_DIR, `${track.id}.mp3`);
    ffmpeg([
      '-y', '-hide_banner', '-i', wav,
      '-af', `highpass=f=28,loudnorm=I=${TARGET_LUFS}:TP=-1.5:LRA=11`,
      '-ar', String(SR), '-c:a', 'libmp3lame', '-b:a', '160k',
      '-metadata', `title=${track.title}`, '-metadata', 'artist=QuizBlitz', '-metadata', 'comment=Original composition for QuizBlitz',
      mp3,
    ]);
    console.log(`${track.id}: ${(L.length / SR).toFixed(1)} s, ${song.bpm} BPM -> ${path.relative(process.cwd(), mp3)} (${((Date.now() - started) / 1000).toFixed(1)} s)`);
  }
  fs.rmSync(tmp, { recursive: true, force: true });
};

main();
