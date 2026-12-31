# Client reel — editable motion-graphics project

Remotion/React, 1080x1920, 24 fps. Every word, graphic and camera move is a line in `src/scenes.tsx` (one component per shot, times in seconds).

- `src/engine.tsx` — type system, camera with velocity-based motion blur, mattes, tracking
- `src/props.tsx` — glass cards, 3D business cards, torn paper, spheres, neon sign
- `pipeline/` — how the plates and audio were made: matte -> grade -> bake (plate + cut-out + tracking), voice, mix
- `audio/` — final mix and subtitles

`public/seq` (graded frames and cut-outs), `public/broll` and `audio/master.m4a` are not in git (size, and this repo is public). Rebuild them from the raw clips
with `pipeline/` (paths at the top of each script), then:

    npm ci
    npx remotion studio src/index.ts     # edit live
    bash scripts/build.sh                # render + mux to ../renders
