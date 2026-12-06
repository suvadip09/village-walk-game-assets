# 🏞️ Village Walk — AI Game Asset Pipeline (Indian Village)

A complete 2D side-scrolling learning-game asset pack for **Grade 3** students,
built with an **AI-for-generation / code-for-everything-else** pipeline.

> **The rule of this project:** AI tools are used **only to generate images and
> animations**. Every processing step after that — background removal, slicing,
> tiling, sprite-sheet building, compression, and the playable demo — is a
> **script Claude wrote and ran**. No Photopea, Blender, or Microsoft Photos.

**Theme:** an Indian village. **Demo:** a **Hindi counting game** (Kiddopia-style)
— a village child greets the player, walks the village lane, then the player drags
mangoes from the tree into a woven basket while the child counts them aloud in Hindi
(एक, दो, तीन…). The earlier walk-across side-scroller is kept as
`demo/sidescroller.html`.

---

## 🎮 The demos
| File | What it shows |
|---|---|
| `demo/index.html` | **The playable game** — fullscreen Hindi counting game: the child greets you, walks a scrolling village lane and jumps, stopping at **3 mango trees** (each with a random **2–7** mangoes). At each tree you drag/tap the mangoes into the basket and the child counts them aloud in Hindi with a big Devanagari digit. A tally screen sums every tree, then an **end quiz** asks *"आज हमने कुल कितने आम गिने?"* — the child answers **by voice** (🎤 Web Speech, hi-IN) **or by tapping a number** (3 tries, then the answer is revealed), finishing with confetti and *फिर से खेलें*. Pause/resume + sound toggle. Single file, works from `file://` (voice input needs `localhost`). |
| `demo/sidescroller.html` | The earlier walk-across side-scroller build (kept for reference). |
| `demo/parallax.html` | The 4 background layers scrolling at different speeds. |
| `demo/tile-test.html` | The ground texture tiled 3×3 with a toggle proving no seams. |

Open any of them in a browser (works straight from `file://`).

---

## 🏗️ Pipeline — step by step

Each row shows **what AI generated**, **which Claude script processed it**, and
roughly **how long it took** (generation = time in the AI tool incl. retries;
processing = script runtime).

| # | Step | AI tool (generate) | Claude script (process) | Output | Time |
|---|------|--------------------|-------------------------|--------|------|
| 1 | **Character** | ChatGPT — front+side on white | `remove_bg.py` (rembg, keeps white pants) → `split_views.py` | `assets/character/*.png` | gen ~5 min · proc ~30 s |
| 2 | **Prop pack** | ChatGPT — 10 props on white | `slice_sheet.py` (rembg + connected-components + dilation) | `assets/props/*.png` (×10) | gen ~5 min · proc ~40 s |
| 3 | **Parallax (4 layers)** | ChatGPT — sky + 3 magenta-keyed layers | `chroma_key.py` → `make_seamless.py` → `build_parallax.py` | `assets/parallax/*.png` + `demo/parallax.html` | gen ~12 min · proc ~20 s |
| 4 | **Seamless texture** | ChatGPT — 1 ground tile | `make_seamless.py --axis both` → `tile_grid.py` | `assets/textures/ground.png` + `demo/tile-test.html` | gen ~3 min · proc ~10 s |
| 4b | **Grassy lane** | ChatGPT — side-view grass+dirt path on magenta | `chroma_key.py` → `make_seamless.py --axis x` | `assets/textures/lane.png` (the walking ground) | gen ~3 min · proc ~15 s |
| 5 | **Animated character** | Kling — walk + wave (image→video, 9:16) | `extract_frames.py` (OpenCV + rembg) → `build_spritesheet.py` | `assets/sprites/character_spritesheet.png` + `.json` | gen ~30–90 min (queue) · proc ~1 min |
| 6 | **Optimise** | — | `optimize.py` (resize caps + pngquant) | whole `assets/` pack | proc ~20 s |
| 7 | **Playable demo** | — | hand-written `demo/index.html` (Canvas 2D + Web Speech API: Hindi TTS + voice-answer `SpeechRecognition`) | the Hindi counting game + end quiz | — |

### Why key choices were made
- **rembg (AI segmentation), not white-colour keying** for the character —
  because the character's **pants and shoes are white**; colour keying would
  delete them.
- **Magenta (#FF00FF) chroma backgrounds** for parallax layers 2–4 — the scene
  is full of green and blue, so a green/blue key would eat the trees and sky;
  magenta never appears in the art, so it keys perfectly.
- **Dilation before connected-components** when slicing props — so each prop
  keeps its little grass tuft but stays separate from its neighbours.
- **Overlap cross-fade** for seamless loops — guarantees a tile/layer connects
  to itself with no visible seam.

---

## 🧰 Tech stack
- **Python**: Pillow, NumPy, OpenCV, rembg (onnxruntime), pngquant
- **Web**: HTML5 Canvas 2D + vanilla JavaScript (no engine, no build step)
- **AI generation**: ChatGPT/DALL·E (images), Kling (animation)

## 📦 Pack size
Compressed with `optimize.py` to **well under the 5 MB** low-end-Android budget.
Run `python3 scripts/optimize.py` to re-check. Raw AI outputs are kept in
`raw_uploads/` for provenance; final game assets are in `assets/`.

## ▶️ Reproduce
```bash
pip install pillow numpy opencv-python-headless rembg onnxruntime
# (pngquant via system package manager)

python3 scripts/remove_bg.py raw_uploads/character/character_raw.webp assets/character/character_fullsheet.png
python3 scripts/split_views.py assets/character/character_fullsheet.png assets/character character_front character_side
python3 scripts/slice_sheet.py raw_uploads/props/props_raw.webp assets/props --names mango_tree hut rock signboard clay_pot bush haystack bullock_cart well mango
python3 scripts/build_parallax.py
python3 scripts/make_seamless.py raw_uploads/texture/ground_raw.webp assets/textures/ground.png --axis both
python3 scripts/chroma_key.py raw_uploads/texture/lane_raw.webp assets/textures/lane.png   # grassy walking lane
python3 scripts/make_seamless.py assets/textures/lane.png assets/textures/lane.png --axis x
python3 scripts/extract_frames.py raw_uploads/animation/walk.mp4 assets/sprites/walk_frames --frames 5,12,19,26,33,40,47,54  # one clean walk cycle (avoids moonwalk)
python3 scripts/extract_frames.py raw_uploads/animation/wave.mp4 assets/sprites/wave_frames --count 5
python3 scripts/build_spritesheet.py assets/sprites/character_spritesheet.png assets/sprites/character_spritesheet.json --anim walk:assets/sprites/walk_frames --anim wave:assets/sprites/wave_frames
python3 scripts/optimize.py
# then open demo/index.html
```

## ⚠️ What Claude couldn't do well
See [`LIMITATIONS.md`](LIMITATIONS.md).

## 📁 Layout
```
assets/     final PNGs, sprite sheet + JSON, texture
scripts/    all processing scripts
demo/       index.html (game) + parallax.html + tile-test.html
raw_uploads/ original AI generations (provenance)
prompts.md  every prompt used (image + Claude)
```
