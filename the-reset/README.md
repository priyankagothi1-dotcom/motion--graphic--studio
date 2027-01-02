# THE RESET: reusable chapter template

A 35 s, 9:16 cinematic reel built with Remotion and three.js. Chapter 01 is the first configuration of it.

## Run it

```bash
npm i && pip install numpy scipy opencv-python-headless onnxruntime
npm run studio            # edit and scrub in Remotion Studio
npm run preview           # 720p, light on RAM
npm run final             # 4K + 1080p + no-music masters into out/<chapter>/
```

Rendering is split into 60-frame segments. If it stops, run it again and it continues. Delete `out/<chapter>/<mode>/` after changing anything visual. With a GPU, use `GL=angle npm run final`.

`source/`, `public/plates/` and `public/img/` are git-ignored because they contain personal footage. Keep your own copy.

## Change the words, date or numbers

`src/chapters/chapter-01.json` holds the chapter number, date, every headline, and the statistics. Pace and duration are in seconds.

## Make chapter 02

1. Put the clips, `elevator.jpg`, `moon.jpg` and the transparent Strava PNG in `source/`.
2. Set the in/out points and speed ramps in `tools/edl.json`.
3. `MODELS=<folder> python3 tools/plates.py` and `MODELS=<folder> python3 tools/stills.py`. The folder needs `yunet.onnx` (opencv/face_detection_yunet) and `birefnet.onnx` (onnx-community/BiRefNet_lite-ONNX), both on Hugging Face. Matting needs about 9 GB of RAM.
4. Copy the two JSON files in `src/chapters/`, edit them, and add the pair to the list in `src/Root.tsx`.

`tools/stills.py` re-traces the route from the new Strava image. Its axis end points (`A`, `B`) and the spur are set for chapter 01's route, and the elevator geometry (`VX`, `VY`, wall positions in `worldElevator.ts`) is set for that photo, so both need adjusting for new images.

## Add the voiceover

1. Save it as `public/audio/vo.wav` and set `"voiceover": "audio/vo.wav"`. Studio then lowers the music and effects.
2. Transcribe it, then `python3 tools/subtitles.py transcript.srt src/chapters/chapter-01.subtitles.json`.
3. Give the important words a style: `key`, `serif`, `huge` or `accent`.

The exports then include the voice, with the music ducking under it. The no-music file stays voice-free.

## Where things are

| File | What |
|---|---|
| `src/three/engine.ts` | Renderer: averaged sub-frames give motion blur, depth of field and anti-aliasing |
| `src/three/kit.ts` | Metal, orbital rings, tracking points, glass panels, 3D type |
| `src/three/world*.ts` | The four 3D scenes |
| `src/scenes/scenes.tsx` | Scene layouts, footage montage, 2D type |
| `src/Subtitles.tsx` | Subtitle styles and animation |
| `tools/score.py` | Original music and sound design, fully synthesised |
| `tools/luts/*.cube` | The colour grade, usable in other editors |
