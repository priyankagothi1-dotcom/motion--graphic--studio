# @social.priyanka — 3D reel

An original 18-second vertical (1080×1920, 30 fps) 3D motion-graphics reel for Instagram Reels, TikTok and Shorts.
The final video is **`renders/social-priyanka-3d-reel.mp4`**.

## Shot list (cuts land on the beat, 120 BPM)

| Time | Scene | B-roll | On-screen text |
|---|---|---|---|
| 0–3 s | 01 Origin | 9,000 particles swirl in and form a chrome torus knot with neon halo rings | A NEW DIMENSION OF / **MOTION** |
| 3–6 s | 02 Velocity | Fly-through of a neon ring tunnel with speed streaks and barrel roll | **IDEAS** / **IN MOTION** |
| 6–9 s | 03 Waveform | 900-block grid rippling like an audio waveform, orbiting camera | DESIGN → ANIMATE → RENDER |
| 9–12 s | 04 Liquid | Morphing liquid-chrome iridescent blob with orbiting spheres | **3D THAT STOPS THE SCROLL** |
| 12–15 s | 05 Identity | 520 shards fly in to ring a 3D chrome “SP” monogram | SOCIAL PRIYANKA |
| 15–18 s | CTA | Shockwave burst, logo spin and rise, pulsing rings | **FOLLOW FOR MORE** · @social.priyanka · LIKE · SAVE · SHARE |

Every cut gets a whip zoom, RGB split and a flash. A camera-viewfinder HUD with the @social.priyanka handle, timecode and a progress bar runs throughout.
The soundtrack (`reel/music.py`) is synthesised from scratch, so it is royalty-free.

## Rebuild

Needs Node 18+, Python 3 with NumPy, ffmpeg and Playwright Chromium.

```bash
cd reel && npm ci && ./build.sh
```

Edit the words in the `word(...)` calls near the bottom of `reel/main.js`, the handle in the `HUD` section, and the 3D monogram in `sceneLogo`.

## Raw B-roll

`renders/raw/` has each 3D scene on its own with no text, HUD, flashes or music, ready to re-edit:
`01-origin-particle-knot.mp4`, `02-velocity-neon-tunnel.mp4`, `03-waveform-block-grid.mp4`,
`04-liquid-chrome-blob.mp4` (3 s each) and `05-identity-sp-logo.mp4` (6 s), plus `soundtrack-120bpm.wav`.
Re-render them with `QUERY='?clean' node render.js <dir> 0 540`.

---

# THE RESET

A reusable cinematic reel template (Remotion + three.js) lives in [`the-reset/`](the-reset/README.md).
