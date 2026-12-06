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
small thatched huts, a simple village school/house with a blue roof, spread
evenly along the BOTTOM half. Everything ABOVE is ONE flat SOLID BRIGHT MAGENTA
(#FF00FF). Edges connect for seamless looping. Wide landscape.
```
> **Note:** the mid layer was regenerated without any temple/religious building
> so the game is inclusive for children of all backgrounds — a neutral village
> school was used instead. Re-keyed and re-tiled with the same scripts.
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

## 7. Grassy village lane (walking ground)

The flat ground texture (#4) read as a bare brown strip under the character, so
a richer side-view **grassy dirt lane** was generated for the character to walk
on.

### Image-generation prompt (ChatGPT / DALL·E)
```
2D side-scrolling game ground tile, side view (camera facing straight on,
eye-level, NOT top-down). A cheerful Indian village dirt footpath running
horizontally: warm light-brown packed-earth path in the lower half, with a lush
green grass strip with slightly uneven grassy top edge along the upper part.
Scatter small simple wildflowers (pink, white, yellow, orange), little grass
tufts and a few small pebbles on the grass. Bright, flat, clean cartoon style
with bold outlines, children's mobile learning game style. Seamless and tileable
left-to-right. Wide horizontal banner. The area ABOVE the grass is ONE flat
SOLID BRIGHT MAGENTA (#FF00FF). No characters, no buildings, no text.
```

### Claude prompt (processing)
> Key out the magenta so only the grass+dirt strip remains, trim the transparent
> top, and make it tile seamlessly left-to-right. Measure where the solid grass
> line sits so the game can land the character's walking line on the dirt (not on
> the grass edge).

Scripts: `scripts/chroma_key.py`, `scripts/make_seamless.py` (`--axis x`)
Output: `assets/textures/lane.png` (seamless, grass line measured at 16% from top)

---

## 8. Playable demo — Hindi counting game

### Claude prompt (build)
> Build a single-file HTML5 Canvas game (Kiddopia-style) for Grade 3. A village
> child appears and says, in Hindi, "बच्चों, आज हम गिनती सीखेंगे!", walks in and
> jumps once, then stops by the mango tree and says "आम को मटके में डालो". The
> player drags (or taps) each of the 5 mangoes from the tree into a woven basket;
> as each one drops the child pronounces the number out loud in Hindi (एक, दो,
> तीन, चार, पाँच) via the Web Speech API and a big Devanagari digit pops up. When
> all are counted the child says "शाबाश! सब आम गिन लिए!" with confetti and a
> "फिर से खेलें" (play again) button. The character stands on the grassy lane,
> full legs visible on the road, works from file:// with a sound toggle.

Output: `demo/index.html` (the playable counting game)
The earlier side-scroller build is kept as `demo/sidescroller.html`.

### Basket (counting container)
The clay pot from the prop pack (#2) was swapped for a friendlier woven basket.

**Image-generation prompt (ChatGPT / DALL·E):**
```
A single 2D cartoon cane/bamboo basket (Indian woven basket, empty, wide round
opening at the top, slight front angle so you can see into it). Bright flat clean
cartoon style, bold outlines, children's mobile game art. Centered with space
around it. Background is ONE flat SOLID BRIGHT MAGENTA (#FF00FF). No text, no
ground shadow, no other objects.
```
**Claude prompt (processing):** key out the magenta, trim, save as
`assets/props/basket.png`; re-aim the game's mango drop target and the pile of
collected mangoes to the basket's opening.
Scripts: `scripts/chroma_key.py`. Output: `assets/props/basket.png`

### End-of-game quiz (voice answer + tap fallback)
After the 3 trees, the child is asked **"आज हमने कुल कितने आम गिने?"** and answers:
- 🎤 **by voice** — the browser's **Web Speech `SpeechRecognition`** (`lang='hi-IN'`)
  hears the spoken number; Claude's `parseNum()` maps Hindi words (सात), English
  words (seven), and Devanagari/ASCII digits (७ / 7) to a value.
- 🔢 **by tap** — four number buttons (the correct total + nearby distractors),
  always available (works even without a mic).

**3 attempts**: correct → **बहुत बढ़िया!**; wrong → **अरे, ग़लत! फिर से कोशिश करो**
(a heart is lost); after the 3rd miss the correct answer is revealed on screen,
then the tally. The per-tree mango rows are shown as an addition hint.

> **Barrier (documented in LIMITATIONS):** the microphone needs a *secure context*,
> so voice input only works over `http://localhost` / https (not a double-clicked
> `file://`) and in Chrome/Edge. The tap buttons are the universal fallback.

### Sound
- **Number voice (एक–दस) + phrases** — generated as one Hindi TTS file (TTSMaker,
  each item separated by a 1–2 s gap), then **auto-split with ffmpeg** on the
  silences into 16 clips (`assets/audio/n1..n10`, `p1..p6`), trimmed and volume-
  normalised. Played at the matching moment; robotic browser TTS is only a
  fallback for numbers above 10.
- **Quiz voice** — 3 more clips (`q1` = the question, `q2` = "बहुत बढ़िया!",
  `q3` = "अरे, ग़लत! फिर से कोशिश करो"), split from one gapped TTS file the same
  way (the third line's natural pause after "ग़लत!" is kept inside `q3`). If any of
  these files is ever missing the game falls back to browser TTS for that line and
  auto-uses the file once present. **19 voice clips total** in `assets/audio/`.
- **Music + effects** are generated **in code** (WebAudio): a soft looping
  pentatonic melody, a "plop" on drop, a win arpeggio. No files needed.

---
