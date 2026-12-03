# Prompts Log

All prompts used in this project — both **image-generation prompts** (run by the
human in AI tools) and **Claude prompts** (instructions given to Claude to write
and run the processing code). Setting: **Indian village**. Audience: Grade 3.

---

## 1. Character

### Image-generation prompt (ChatGPT / DALL·E)
```
Create a 2D side-scrolling game character for a children's learning game.

Character: a cheerful Indian village child, around 8 years old, wearing
simple colourful Indian clothes (kurta), friendly smile, big expressive
eyes, cartoon style suitable for Grade 3 students.

Show TWO views of the SAME character in the SAME art style, side by side:
1. FRONT view (facing the camera)
2. SIDE view (facing right, as if walking right)

Requirements:
- Flat, clean cartoon style with bold outlines and bright colours
- PLAIN SOLID WHITE background, no shadows, no scenery
- Full body visible, standing straight, arms at sides
- Character centred with empty space around it
- High resolution
```

### Claude prompt (processing)
> Remove the white background and export clean transparent PNGs. The pants and
> shoes are white, so use AI subject segmentation (rembg), not white-colour
> keying. Then split the front and side views into separate trimmed files.

Scripts: `scripts/remove_bg.py`, `scripts/split_views.py`
Output: `assets/character/character_front.png`, `character_side.png`, `character_fullsheet.png`

---

## 2. Environment prop pack

### Image-generation prompt (ChatGPT / DALL·E)
```
Create a 2D game asset sheet of Indian village props for a children's
learning game, in a flat cartoon style with bold outlines and bright colours.

Show 10 separate objects in a neat grid with CLEAR EMPTY SPACE around each:
mango tree, village hut with thatched roof, grey rock, blank wooden
signboard, clay water pot (matka), bush, haystack, wooden bullock cart,
village well, single ripe mango.

Requirements:
- PLAIN SOLID WHITE background
- Each object fully visible, upright, not cropped
- Even spacing, grid layout, generous gaps between objects
- No text labels, no ground shadows
- High resolution
```

### Claude prompt (processing)
> Auto-slice this sheet into 10 separate transparent PNGs. Remove the white
> background with rembg, then use connected-components with a small dilation
> so each prop keeps its grass tuft but stays separate from other props.
> Sort in reading order, trim each tightly, and name them.

Script: `scripts/slice_sheet.py`
Output: `assets/props/{mango_tree,hut,rock,signboard,clay_pot,bush,haystack,bullock_cart,well,mango}.png`

---

## 3. Parallax background (4 layers)

Each layer generated separately as a wide 16:9 image. Layers 2–4 generated
with a flat **magenta (#FF00FF)** area above their content so Claude could key
it to transparency (DALL·E can't export real transparency).

### Image-generation prompts (ChatGPT / DALL·E)
**Layer 1 — sky:**
```
A wide 2D cartoon sky for a children's village game, warm golden-hour mood.
Smooth gradient from warm peach near the horizon up to clear blue, a gentle
glowing sun, a few soft clouds spread evenly. Flat storybook cartoon style.
NO ground, NO hills — only sky. Left and right edges blend evenly for seamless
looping. Wide landscape image.
```
**Layer 2 — far (hazy hills):**
```
A wide 2D cartoon layer of distant rolling hills with soft atmospheric
perspective: farthest hills pale bluish-green and hazy, nearer hills greener.
Hills along the BOTTOM third. Everything ABOVE the hills is ONE flat SOLID
BRIGHT MAGENTA (#FF00FF). Edges line up for seamless looping. Wide landscape.
```
**Layer 3 — mid (village):**
```
A wide 2D cartoon mid-ground layer of a lively Indian village: leafy trees,
small thatched huts, a temple dome, spread evenly along the BOTTOM half.
Everything ABOVE is ONE flat SOLID BRIGHT MAGENTA (#FF00FF). Edges connect for
seamless looping. Wide landscape.
```
**Layer 4 — near (foreground):**
```
A wide 2D cartoon foreground layer: lush grass tufts, bushes, small flowers and
rocks along the VERY BOTTOM edge, bold saturated greens. Everything ABOVE is
ONE flat SOLID BRIGHT MAGENTA (#FF00FF). Edges match for seamless tiling. Wide.
```

### Claude prompt (processing)
> For layers 2–4 key out the magenta to transparency with soft edges and
> de-spill the magenta fringe. Make every layer loop seamlessly horizontally by
> overlap cross-fading one edge into the other. Scale all to a common height,
> then build an HTML5 canvas demo that tiles and scrolls each layer at a
> different speed (sky slowest, near fastest).

Scripts: `scripts/chroma_key.py`, `scripts/make_seamless.py`, `scripts/build_parallax.py`
Output: `assets/parallax/{sky,far,mid,near}.png` + `layers.json`; demo `demo/parallax.html`

---

## 4. Seamless ground texture

### Image-generation prompt (ChatGPT / DALL·E)
```
A 2D cartoon ground texture tile for a village game — earthy brown mud and soil
with small pebbles, tiny cracks and faint grass specks scattered EVENLY across
the whole image, top-down flat view, flat storybook cartoon style.

Requirements:
- Perfectly SQUARE image
- Even detail everywhere — no single large object, no focal point
- Uniform flat lighting, NO shadows, NO vignette, NO dark border
- Texture fills the ENTIRE frame edge to edge (bleeds off all four edges)
- Bright, clean, child-friendly colours
```

### Claude prompt (processing)
> Make this texture tileable in both directions (offset + edge cross-fade), then
> prove it by repeating it in a 3×3 grid and building an HTML demo with a toggle
> that shows the tile boundaries so we can confirm the seams are invisible.

Scripts: `scripts/make_seamless.py` (`--axis both`), `scripts/tile_grid.py`
Result: edge mismatch L-R 5.7→1.7, T-B 9.6→3.2.
Output: `assets/textures/ground.png`; demo `demo/tile-test.html`

---

## 5. Animated character (walk + wave)

### Animation-generation prompts (Kling — image→video, input = side view padded to 9:16)
**Walk:**
```
The cartoon boy walks in place, smooth looping walk cycle, side view facing
right, arms and legs swinging naturally, body stays centered, camera fixed and
static, plain solid white background, no zoom.
```
**Wave:**
```
The cartoon boy waves his right hand happily, side view, body stays centered,
camera fixed and static, plain solid white background, no zoom.
```
Settings: aspect 9:16, 5s, negative prompt `background change, camera movement, zoom, morphing`.

### Claude prompt (processing — replaces the Blender export step)
> Extract evenly-spaced frames from each clip, remove the background from every
> frame with rembg (reuse one session for consistency), trim and bottom-align
> them, then pack them into a single sprite sheet with one row per animation and
> write a JSON frame map. Also emit a .js wrapper so the single-file demo can
> load the frame map under file://.

Scripts: `scripts/extract_frames.py`, `scripts/build_spritesheet.py`
Output: `assets/sprites/character_spritesheet.png` + `.json` + `.js`

---

## 6. Upscaling & optimisation

### Claude prompt (processing)
> Compress every PNG in assets/ for low-end Android: cap oversized images to a
> sensible max dimension and run pngquant (near-lossless palette compression).
> Keep the whole pack under 5 MB and report the before/after size.

Script: `scripts/optimize.py`
Result: pack **6.33 MB → 1.68 MB** (budget 5 MB).

---

## 7. Playable demo

### Claude prompt (build)
> Build a single-file HTML5 Canvas demo: the character walks across the parallax
> village using the sprite sheet, the ground texture tiles along the bottom, and
> the props are placed in the world. Keyboard + touch controls (walk, jump,
> auto-walk), works from file://.

Output: `demo/index.html`

---
