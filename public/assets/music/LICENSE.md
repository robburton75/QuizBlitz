# Background music: sources and licence

Every track in this folder is an **original composition made for QuizBlitz**. Each one is written note by
note in [`scripts/music/compose.ts`](../../../scripts/music/compose.ts) and rendered by the synthesiser in
[`scripts/music/synth.ts`](../../../scripts/music/synth.ts). No third-party samples, loops, presets, stock
music or AI music services were used. `npm run music:compose` rebuilds the exact same files from the code.

| File | Title | Style | Tempo | Length | Source | Licence |
| --- | --- | --- | --- | --- | --- | --- |
| `bolt-rush.mp3` | Bolt Rush | Bright four-on-the-floor pop, C major | 120 BPM | 2:15 | Original, `scripts/music/compose.ts` (`boltRush`) | Owned by the QuizBlitz project owner. Free for commercial use, monetisation, all platforms, no attribution |
| `tick-tock.mp3` | Tick Tock | Ticking clock and minor-key game-show tension, A minor | 126 BPM | 2:16 | Original, `scripts/music/compose.ts` (`tickTock`) | As above |
| `neon-drive.mp3` | Neon Drive | Retro synthwave, E minor | 100 BPM | 2:17 | Original, `scripts/music/compose.ts` (`neonDrive`) | As above |
| `study-break.mp3` | Study Break | Laid-back swung lo-fi with electric piano, C major / D dorian | 84 BPM | 2:14 | Original, `scripts/music/compose.ts` (`studyBreak`) | As above |
| `puzzle-pieces.mp3` | Puzzle Pieces | Playful pizzicato and marimba, F major | 112 BPM | 2:16 | Original, `scripts/music/compose.ts` (`puzzlePieces`) | As above |

All tracks are loudness-matched to -16 LUFS (true peak -1.5 dBFS), 44.1 kHz stereo MP3, so the rotation
never jumps in volume. Each is longer than the longest video (10 questions, about 2:02), so no video
hears a loop point.

## Why these are safe on YouTube, Facebook, Instagram and TikTok

- **Royalty free and cleared for commercial use.** The project owns the compositions and recordings
  outright, so there is no licence to buy, renew or credit, and no limit on monetised use or platforms.
- **Nothing for Content ID to match.** YouTube Content ID, Meta Rights Manager (Facebook and Instagram)
  and TikTok's audio matching only claim audio that a rights holder has registered with them. These
  tracks have never been registered anywhere and contain no third-party audio, so there is no reference
  file to match against. Stock libraries (including some "royalty-free" ones) are where most surprise
  claims on quiz channels come from, which is why the library is original.
- **Keep it that way.** Don't upload these tracks to a music distributor or a "monetise your music"
  service (DistroKid, CD Baby, etc.) with Content ID switched on: that registers them, and every
  QuizBlitz video would then be matched. If anyone ever does claim one of these videos, dispute it as
  original work and point to this file and the generator script in the repository history.

## Adding or replacing tracks

The library is plain config: `config/video.config.json` → `audio.musicLibrary`. To add a track from
somewhere else, put the file in this folder, add an entry to `musicLibrary`, and add a row to the table
above with where it came from and its licence. Only use music whose licence allows commercial use on all
four platforms; the YouTube Audio Library's terms, for example, cover YouTube but say little about
other platforms, and many stock libraries register their catalogue with Content ID.
