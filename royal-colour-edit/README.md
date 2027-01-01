# The Royal Colour Edit

A 9:16 saree campaign film shot inside a 3D Indian mahal. The sarees are always the original
photographs: nothing about the product is generated or redrawn.

| Step | File |
|---|---|
| Matting (BiRefNet) | `src/matte.py` -> `assets/model-masks` |
| Upscale, colour lock to the original, edge clean-up, depth relief | `src/prep.py` -> `assets/depth-maps` |
| Carved relief, stone, marble and wood maps (procedural) | `src/reliefs.py`, `src/stone_maps.py` -> `assets/textures` |
| The palace set (Blender / Cycles, fully procedural) | `src/mahal.py` |
| Camera and door choreography per shot | `scenes/*.py` |
| Path-traced passes: BG keys + depth, FG frames | `src/render_set.py` |
| Depth reprojection, saree compositing, shadow, lens blur, grade | `src/composite.py` |
| Original score and foley (synthesised, no samples) | `src/score.py` -> `assets/audio` |
| Everything for one shot, in order | `src/build.sh` |

Python packages: `bpy onnxruntime opencv-python-headless scipy pillow OpenEXR`.
Models (not committed): BiRefNet-portrait, Depth-Anything-V2-base, realesr-general-x4v3 (ONNX).

Rendering is resumable: finished frames are skipped. The same renders composite to 1080x1920 or 2160x3840.
