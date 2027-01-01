# NOTHING MORE — "It Started With Her" launch film
44.5 s, 2160x3840, 30 fps. Cuts sit on a 74.5 BPM grid (`project/timeline.py`).

| Step | Command (run in `project/`) |
|---|---|
| 1 Restore/retime plates | `python3 01_plates.py` |
| 2 Subject mattes + depth | `python3 02_mattes.py KMAEFLDBCG` |
| 3 Score + sound | `python3 03_audio.py` |
| 4 Light preview | `python3 04_comp.py --w 540` (segments in `cache/seg_540`) |
| 5 Final exports | `./05_export.sh` (resumable) |
| 6 Reel cover | `python3 06_cover.py` |

**Add the founder's voiceover:** save a 44.5 s recording as `audio/voiceover.wav`, rerun step 3 (music ducks automatically), then step 5.

Needs: ffmpeg, fluidsynth + fluid-soundfont-gm, `pip install numpy scipy opencv-python-headless onnxruntime pillow mido`,
ONNX models in `cache/models` (BiRefNet_lite, Depth-Anything-V2-small), and piano samples `@audio-samples/piano-velocity{3,5,7,9}` unpacked to `cache/v{3,5,7,9}`.

## Credits and licences
- Score: original composition. Piano samples: Salamander Grand Piano by Alexander Holm (CC BY 3.0, **credit required**). Strings: FluidR3 GM (MIT).
- Ingredient B-roll: Pexels 3191750, 5657574, 1494270 (Pexels licence, free commercial use).
- Fonts: Cormorant Garamond, DM Sans, Allison (SIL OFL).

Footage, voices, logo and renders are deliberately git-ignored: this repository is public.
