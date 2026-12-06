# What Claude couldn't do well (and the workarounds)

1. **Claude can't generate the art/animation itself** in this environment — image
   and video generation were done by the human in ChatGPT and Kling; Claude only
   processed the results (which is exactly the pipeline's design).
2. **AI animation is the least controllable step** — Kling's output was good, but
   fast-moving limbs pick up motion blur, so rembg cuts those frames as a faint
   semi-transparent "ghost" leg. Workaround: sample evenly-spaced frames and keep
   the count small so the few blurred frames don't dominate the cycle.
3. **Per-frame background removal flickers** — rembg cuts each video frame
   independently, so edges wobble slightly between frames. Workaround: reuse one
   rembg session + bottom-align and centre every frame on a uniform sprite cell.
4. **Seamless loops cross-fade a thin edge band** — guaranteeing no seam slightly
   blends content near the join; invisible on organic textures/scenery, but it
   is a real trade-off versus true hand-painted tiling.
5. **Placed props overlap the parallax mid-layer**, making the scene busy, since
   the generated mid layer already contains huts/trees. Workaround: props are
   foot-anchored on the ground line in front, and kept smaller than the layer art.
6. **Hindi voice depends on the device** — the counting game speaks the numbers
   with the browser's Web Speech API (`lang='hi-IN'`). Claude can't bundle a
   voice, so pronunciation quality varies by device/OS, and a device with no
   Hindi voice falls back to a default one. The on-screen Devanagari digits and
   counting still work regardless.
7. **Voice *input* for the quiz needs a secure context + Chrome** — the end-of-game
   quiz listens with the browser's `SpeechRecognition`, which only runs in
   Chromium browsers (Chrome/Edge) and only over `http://localhost` or https — a
   double-clicked `file://` blocks the microphone, and recognition of a single
   spoken digit can still be misheard. Claude can't change these browser rules, so
   the quiz always offers **tap-the-number** buttons as a universal fallback, and
   gives **3 tries** before revealing the answer.
