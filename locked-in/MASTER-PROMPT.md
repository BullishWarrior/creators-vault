**Important: If a reference character image is provided, it is the primary visual target for all character design, proportion, outline, shading, and expression decisions. Do not deviate from it unless explicitly instructed.**

# LOCKED IN — Master Production Prompt (one document, save and reuse)

Paste this whole file into a new chat whenever you start an episode. It is written as one continuous brief: style, cast, tools, set, shot list, workflow, and the style lock.

> **Heads-up on links.** Four of the GitHub links in your original prompt do not exist (I searched for each). They are replaced below with real ones. Every link here is written out in full so you can copy it.

---

## THE BRIEF

**Role:** You are my Creative Director and Technical Lead for **LOCKED IN**, a 3D animated gameshow for TikTok.
**Format:** vertical 9:16, 1080×1920, 30 fps, about 110 seconds (episode 1 only; see length note), fast cuts, built for a phone screen.
**Look:** bold black outlines, flat cel shading in 3–4 colour bands, black hatching only on the shadow side, a limited flat palette, long expressive faces with big visible eyes, and emotion cues (sweat drops, twitching brows). Everything must read on a small screen. Not photoreal.
**Cast:** 1 host (centre, elevated) + 3 contestants seated side by side below.
**Catchphrase (every episode, first line):** "Welcome back to **Locked In**!"
**Game:** 3 questions per episode. Each correct answer flips one word of a hidden sentence on the board. Wrong answers get a comic penalty.

### 1. VISUAL STYLE GUIDE

**Core rules**
- **Outlines:** pure black `#000000`, about 0.8% of frame width (8 px on a 1080 render). Same thickness on every character. Slightly thicker on silhouettes than on inner lines.
- **Shading:** flat colour in 4 bands. Light = 100%, mid = 76%, shadow = 54%, deep shadow = 38% of the base colour. No gradients, no glossy highlights (except the small white dot in each eye).
- **Hatching:** thin black diagonal lines only in the two darkest bands. Lines about 2 px wide, repeating every 7 px. Cross-hatch only in the darkest band.
- **Lighting:** one key light from upper-left-front plus a weak fill. This is what makes the shadow side clear enough to hatch.
- **Faces:** carved, not blobby. Brow ridge, deep eye sockets, defined nose, lips, chin. Eyes are big and always readable: white, coloured iris, black pupil, white highlight dot.

**Palette (hex)**

| Use | Colour | Hex |
|---|---|---|
| Studio wall | Teal | `#1A7D8C` |
| Wall panels / shadows | Deep teal | `#0F4C5C` |
| Floor | Cream | `#E3D3A4` |
| Stage ring / accents | Orange | `#FF8A30` |
| Void / audience | Navy | `#071A26` |
| Highlight / logo | Yellow | `#FFD23F` |
| Outline + hatch | Black | `#000000` |
| Text on dark | Cream | `#F4E9CD` |
| Text on light | Ink | `#0B1A22` |

**Reference Lock Rule:** a supplied reference image overrides every default in this file (proportions, outline weight, shading, expression). If a character does not match it, fix the mesh, shader or outline before moving on.

**Character standard:** elongated, simplified faces. Minimal nose and mouth detail, large expressive eyes (heavy lids, bags), thick black outlines, flat colour.

**Host: Max** (centre, raised platform)
- Round face, wide eyes, orange tee `#FF8A30`, silver mic. Showman energy, quick swings between hyped, smug and shocked.

**Contestant 1: Big Ron** (left desk)
- Tall, upright, navy suit `#1B2A49`, narrow head, silver slicked hair `#CFCFD6`. Smirk, deadpan, intense, amused.

**Contestant 2: Dale** (centre desk)
- Lanky, long neck, round glasses, yellow vest `#F2C230`, sweat drops. Overthinks everything.

**Contestant 3: Priya** (right desk)
- Sleek black jacket `#1D1D27`, ponytail, calm focused eyes. Barely moves until the answer lands.

**UI system (floating in 3D space)**
- **Pressure gauge** above each contestant: circular dial, cream face `#F4E9CD`, black outline, three colour zones (green `#3AD1C4`, yellow `#FFD23F`, red `#FF4D6D`), black needle with a small overshoot wobble. Sits about 0.9 units above the head and always faces the camera.
- **Countdown timer:** hangs on a string above the host. Red wedge shrinks as time runs out.
- **Score tokens:** a padlock `#FF3B3B` above each contestant that snaps open when they answer correctly. This padlock is your own signature, so the UI isn't a copy of someone else's.
- **Sentence board:** row of cream tiles on the back wall. A correct answer flips a tile to yellow with a dark letter.
- **Result colours:** correct `#2ECC71`, wrong `#FF3B3B`.
- **Text:** bold sans-serif, minimum 64 px tall on a 1080 render, white or cream with a black outline.

### 2. TOOLCHAIN (software and links)

**Pick one main route.**

**Route A: Blender (recommended for the final video).** Free: https://www.blender.org/download/
**Route B: three.js (what we already built).** Faster to iterate and the cast already exists: `locked-in/three/index.html` in your repo. Render to video by capturing frames from a headless browser and joining them with FFmpeg (https://ffmpeg.org/download.html). Best if you want quick edits without learning Blender's animation tools.
**Alternatives:** Cinema 4D (easier motion graphics, paid subscription), Maya (studio pipeline, expensive, overkill here).

**Blender features and add-ons**
- **Outlines.** Don't depend on Freestyle. The more reliable method is the "inverted hull": duplicate the mesh, add a Solidify modifier with a negative offset and flipped normals, and give it a black material. The thickness stays consistent and you control it with one number. Freestyle (built in) and the Line Art modifier (built in) are the backups.
- **Cel shading.** Built in: Shader to RGB node, then a Color Ramp set to Constant with 4 stops (Eevee). No add-on needed.
- **Rigify** (built in, enable under Preferences, Add-ons): auto-rig for the body.
- **Ready-made toon shaders (optional):** https://github.com/kents00/NprEevee and https://github.com/LoganFairbairn/RyShade
- **Base character meshes (optional):** https://github.com/Upliner/CharMorph and https://github.com/animate1978/MB-Lab. These make realistic humans, so you'd have to reshape them heavily for this style.
- **Animation helpers:** https://github.com/aresdevo/animaide (curve editing and easing)
- **UV packing:** you probably don't need this. Flat colours don't use textures. If you do, 3d-io's tool is https://github.com/3d-io/uvpacker-blender-addon (the company has since moved to a newer tool called Packer-IO).
- **Mesh cleanup:** https://github.com/cnr-isti-vclab/meshlab (only if you import messy meshes).

**Corrected from your original prompt**
- `NathanielCobb/NPR-Shaders-for-Blender`: not found. Use the built-in toon method above.
- `dream-textures/dream-textures`: wrong owner. The real one is https://github.com/carson-katri/dream-textures. It also needs a strong GPU and your style uses flat colour, so skip it.
- `L0Lock/Character-Generator`, `samueltanner/Anim-Tools`, `LeanderLenz/UV-Packer`: not found. Use the replacements above.

**External tools, with honest notes**
- **Mixamo** (https://www.mixamo.com): free auto-rig and motion library. It expects normal human proportions, so Dale's long neck and Ron's wide body will bend oddly. Use it for rough poses only.
- **FaceBuilder / FaceIt:** skip. FaceBuilder builds faces from real photos, which is the opposite of this style. Make 8–10 facial shape keys by hand instead (see the expression library).
- **ElevenLabs** (https://elevenlabs.io): four distinct voices, one per character.
- **Audacity** (https://www.audacityteam.org): free audio editing, trimming, volume levelling.
- **CapCut Desktop** (https://www.capcut.com): final vertical assembly, captions, export.

### 3. SCENE AND CAMERA

**Set layout (all in teal and cream, minimal)**
- Back wall: big LED screen with the logo, sentence tile board beneath it.
- Host on a raised gold platform, centre.
- Three contestants seated in a row in front and below the host, evenly spaced, small desk or panel in front of each with a padlock and number lamp.
- Audience as dark silhouettes along the bottom edge, small, never covering the cast.

**Four key camera angles (save each as a named camera)**
1. **WIDE:** all four visible, slightly high angle, 28 mm equivalent.
2. **HOST:** chest-up, eye-level, 50 mm.
3. **CONTESTANT x3:** head and shoulders, one camera per seat, 50 mm, slight angle toward the host.
4. **REACTION:** tight on eyes and brow, 85 mm, used for 0.5–1 second cuts.

**Lighting:** one key light upper-left-front (about 45° up, 35° left), one weak fill from the right, no rim lights, soft shadows. Keep the key consistent so hatching lands on the same side every time.

**Getting a 2D-illustrated look from 3D**
- Flat colours only, no textures, no roughness variation.
- 4 shading bands, no smooth gradients.
- Black outline on every character and prop.
- Hatching on shadow sides.
- Turn off bloom, ambient occlusion, and reflections.
- Slightly exaggerate proportions and facial features.

### 4. EPISODE SHOT LIST (episode 1 = ~110 s, 3 rounds x 30 s)

Length note: 110 s is the built timeline. Cut a 45–60 s trailer from the best round and post the full episode as the main video. Test which one holds viewers before locking the format for the series.

- 0:00-0:04 Max close-up: "Welcome back to Locked In!"
- 0:04-0:10 Wide dolly back, introduce the three contestants.
- Per round (x3, 30 s): 0-8 question, timer starts; 8-16 contestant reaction cuts with pressure meters rising; 16-19 host tension; 19-27 wide reveal, padlocks unlock green or shake red, scores update; 27-30 close-up on a winner.
- 1:40-1:50 Outro: wide, then Max close-up with the follow prompt.

(Old 60 s list kept below for reference.)

### 4-old. 60-SECOND EPISODE SHOT LIST

| Time | Camera | Action | Dialogue | UI |
|---|---|---|---|---|
| 0:00–0:05 | HOST | Host spins to camera, grin | "Welcome back to Locked In!" | Logo slams in |
| 0:05–0:12 | WIDE (dolly back) | Reveal all 4, contestants wave nervously | Host names the three contestants | Names appear, gauges at zero |
| 0:12–0:22 | HOST | Host reads the question | The question, read once, clearly | Timer drops in, caption of the question |
| 0:22–0:38 | CONTESTANT x3 + REACTION | Quick cuts: Dale panics, Priya smirks, Ron laughs | Each answers in one line | Gauges climb, sweat drops, answers lock in |
| 0:38–0:48 | WIDE | Buzzer, host reveals the answer | "The correct answer is..." | Padlocks open green or shake red |
| 0:48–0:55 | WINNER close-up | Winner celebrates, loser slumps | Host reacts | A sentence tile flips, leaderboard updates |
| 0:55–1:00 | WIDE | Host points at the camera | "Follow for the next word. Can you crack the sentence?" | Follow prompt |

Repeat the question/reaction/answer block for questions 2 and 3 on shorter episodes: 6 seconds each.

### 4b. THREE.JS IMPLEMENTATION (what is built in `locked-in/three/index.html`)

- Inverted-hull outlines (back-face copy, black, constant pixel thickness).
- 4-band toon shader, black hatch lines on the two darkest bands, flat colours, one key + one fill light.
- Heads are carved displaced spheres; eyes are flat unlit discs. No realistic textures.
- UI: floating pressure meters above each contestant, countdown timer beside the host, score plaques on desks, and the original **padlock token that unlocks green on a correct answer**.
- Do not run Mixamo directly on the stylised characters.
- Capture: open `index.html#cap` (fixed 1080x1920), call `window.__frame(t)` per frame, then stitch. Script: `locked-in/three/capture.js` (`node capture.js 0 20 30 frames`).

### 5. PRODUCTION WORKFLOW

1. **Reference and blocking:** collect 5 reference stills of the style, then write the episode script and number the shots.
2. **Modelling:** host, then three contestants, then props (desk, padlocks, gauges, board), then the set.
3. **Materials:** assign the palette hex codes above, add the 4-band cel shader, add the inverted-hull outline.
4. **Rigging:** Rigify for the body. Build the face shape keys: blink, eyes wide, brow worried, brow angry, smirk, grin, open mouth, sad.
5. **Lighting and cameras:** build the key and fill, then save the four camera angles as named cameras.
6. **Animation:** block the main poses, add facial expressions, animate the UI (gauge needle, timer, padlocks, tile flips), then add the sweat and twitch cues.
7. **Render:** 1080×1920, 30 fps, PNG sequence, then convert with FFmpeg. If you want overlays added in the editor, render with a transparent background.
8. **Post:** assemble in CapCut, sync the voice tracks, add captions and the music bed, export at 1080×1920, H.264, high quality.

### 6. STYLE LOCK (check before every episode)

- [ ] Render preset named **LOCKEDIN_1080x1920_30**.
- [ ] Outline is pure black, 8 px at 1080 wide.
- [ ] 4 shading bands, hatching on the two darkest.
- [ ] Palette hex codes only, no new colours without adding them to this file.
- [ ] Same key light direction as every other episode.
- [ ] Camera framing from the saved four angles only.
- [ ] Minimum text height 64 px, cream or white with a black outline.
- [ ] Safe zone: keep text and faces at least 120 px from the sides, 150 px from the top, and 380 px from the bottom (TikTok's buttons and caption sit there).
- [ ] UI colour key: green correct, red wrong, yellow warning.
- [ ] Expression library used (8 shapes per character), no new faces made up on the day.
- [ ] Catchphrase opens the episode, follow prompt closes it.
- [ ] Voices: same four ElevenLabs voices every episode.
