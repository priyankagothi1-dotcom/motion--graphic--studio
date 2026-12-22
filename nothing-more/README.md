# NOTHING MORE — ingredient-to-product film

18.75 s, 9:16, 1080×1920, 24 fps. Final video: `../renders/nothing-more-film.mp4`.

| Time | Scene | What happens |
|---|---|---|
| 0–3 s | The origin | Shea nut, raw butter and oil droplets suspended on brand green; slow macro drift |
| 3–7 s | The ingredient dance | Butter and cream ribbons wind around the orbiting ingredients, oil spirals between them, everything folds together |
| 7–10.5 s | Made from scratch | A whisk works the cream into folds, then lifts a soft peak |
| 10.5–14.5 s | The hero reveal | A piped-cream spiral closes into the exact jar silhouette, the label surfaces, the bamboo lid lands |
| 14.5–18.75 s | The brand moment | Light passes across the jar; logo and "Rooted in care. Made from scratch." |

- **Packaging:** the jar silhouette is measured from `assets/jar-reference.png`. The label art and bamboo edge come from that photo; the logo on the label comes from `assets/logo.jpg`.
- **Ingredients shown:** only what the pack names or pictures: shea nut, butters, natural oils.
- **Font:** Fraunces (SIL Open Font License) for the tagline.
- **Music and sound:** synthesised in `score.py`, so there is nothing to license.

## Rebuild

Python 3.13 and ffmpeg.

```bash
pip install bpy==5.3.1 numpy scipy pillow opencv-python-headless
python3 textures.py                      # label, lid and logo textures
python3 film.py frames all 67 24         # resumable; add 100 48 for full-resolution, higher-quality frames
python3 score.py score.wav
python3 finish.py frames score.wav ../renders/nothing-more-film.mp4
```

`sheet.sh` and `run.sh` are preview helpers.
