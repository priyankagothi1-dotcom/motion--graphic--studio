# Nothing More: "It took us five tries."

44.8 s vertical launch film, built in Remotion with ffmpeg and Python.

| Path | What it is |
|---|---|
| `src/Launch.tsx` | The edit: shot list (`SHOTS`), headlines, counter, feedback cards, reveal |
| `src/captions.ts` | Caption text and timing (also feeds the .srt) |
| `src/vo.json` | Voiceover file, and where each phrase sits on the timeline |
| `scripts/prep.py` | Cuts, HDR conversion, stabilising, grading and 4K upscale for each shot |
| `scripts/audio.py` | Original score, sound design, voice processing and mix |
| `scripts/textures.py` | Leaf shadow, grain, logo and screenshot crops |
| `deliverables/` | Cover, subtitles, source and licence manifest (videos are not in git) |

## Rebuild
Client footage and the graded plates are not in git. Put the original clips in one folder, then:

```bash
npm ci
pip install numpy scipy soundfile mido pillow   # plus: apt install ffmpeg fluidsynth fluid-soundfont-gm
python3 scripts/prep.py <clips>; python3 scripts/textures.py <clips>; python3 scripts/audio.py <clips>
npx remotion bundle src/index.ts --out-dir build
scripts/render.sh build pic.mp4 2 13
scripts/finish.sh pic.mp4 deliverables/Nothing_More_Launch_4K.mp4 2160 3840 50
node scripts/srt.mjs
```

## Swapping in Vibha's voice
1. Put the recording in `audio/src/` and set `file` in `src/vo.json`.
2. For each phrase set `in`/`out` (seconds in the recording). `at` is its place in the film.
3. Run `scripts/audio.py`, then render. `audio/stems/music_sfx_no_vo.wav` is the mix without a voice.

## Current cut: Vibha's voice
The edit, captions and `src/vo.json` are timed to her recording, `audio/src/vo_vibha.m4a` (not in git; keep the original). `scripts/voice.py` builds the voice-only soundtrack (set `DEEP_FILTER` to the DeepFilterNet 0.5.6 release binary), `scripts/render.sh` the picture and `scripts/deliver.sh` the 4K and 1080p files. `scripts/silence.sh in.mp4 out.mp4` makes a silent copy of any export.
