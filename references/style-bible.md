# Joseph Style — Style Bible (design principles)

Evidence: 9 reference videos (`Joseph Style/Reference Video/1..9.mp4`, 720x1280, 30 fps, 46–69 s).
Tags: **[V]** measured frame-by-frame in ≥1 video · **[V×n]** confirmed in n videos · **[A]** inferred.
Creator-stated facts (V8 voice-over, V5 on-screen PDF) are marked **[S]**.

All positions are % of frame (x from left, y from top). Sizes are % of frame width (W) or height (H).
Durations are frames @30 fps (f).

---

## 1. Core identity (one paragraph)

Vertical 9:16 talking-head videos. The speaker sits at a desk behind a RØDE boom mic in a dark,
coloured studio. The edit is never static: on average **one new visual event every 0.6–1.4 s** [V×9].
Words appear one at a time, exactly when they are spoken, as **mixed-typography blocks**:
- bold sans for the payload word,
- elegant script or serif italic for the emotional or opening word,
- tiny sans for filler words.

Graphics are **glassy, glowing UI cards in a single accent colour that matches the studio light**.
They sit on the chest band (y 50–85 %) and never cover the face. Numbered points use
**glowing diamond badges**. Explanations cut to **full-screen designed "worlds"**: a blue light-ray
plate, a cream Claude-UI canvas, or a gradient slide. These worlds use recreated real UIs (Instagram, Stripe, YouTube,
App Store, Claude chat) driven by a fake cursor. Everything enters with **blur + fade (+ small scale)**.
Big moves carry **motion blur**. Nothing bounces much. Music is a soft lo-fi/hip-hop bed about 10–20 dB under
the voice. SFX are mostly whooshes, booms and UI sounds that describe what is on screen.

---

## 2. Worlds (scene types) and runtime share

| World | Description | Seen in | Runtime share |
|---|---|---|---|
| **W-A: A-roll studio** | Locked medium close-up. Coloured wall (blue / teal / green / purple / black slats), desk + RØDE boom mic, bottom 15–35 % near-black. Captions + overlays live here. | all | 25–100 % |
| **W-B: Blue light-ray plate** | Full-screen vertical gradient. Soft diagonal light streaks 15–20° off vertical, faint square grid, edge vignette, static. Floating cards on it. | V4 V5 V6 | 38–59 % when used |
| **W-C: Split** | Blue plate on top 0–50 %, speaker footage pushed down (not scaled) in the bottom half. Hard edge, no border. | V4 V6 | 11–29 % |
| **W-D: Cream Claude UI** | #F0EFE8 with a faint 48 px grid. Claude asterisk #D77557, white prompt card r≈24 px. Cursor + typing. | V5 | 36 % |
| **W-E: Gradient step slide** | Navy #000B20 → violet #34085B, faint streaks + grain. Glowing cream canvas, badge header, checklist, footer line. | V9 | 44 % |
| **W-F: Pale card-row hook** | Flat #C8D1D6→#D3DDE4. The A-roll frame shrinks into a card inside a perspective row of past videos. | V8 (hook only) | 9 % |

**Rule of thumb [V×9]:**
- Pure talking-head explainers (V1, V2, V3, V7, V8) stay 100 % on W-A and put all graphics on the chest.
- Promo / process videos (V4, V5, V6, V9) spend 44–75 % in designed worlds.
- The speaker returns only for hooks, pivots, "Number N" intros and the CTA.

### A-roll plate presets (sampled)

| Look | Wall | Mid / lit | Bottom | Used in |
|---|---|---|---|---|
| Blue | #061540 / #0A1436 | #1E3663 | #040306 | V1, V2 |
| Teal | #0B192B → #0E324E | #1A435E | #08070C | V3, V8 (#112E4C / #2A3E51) |
| Black slats | #01040B / #08060E | rim blue | #000106 | V4, V5, V6 |
| Green | #264239 / #064326 | #31725F | #010101 | V7 |
| Purple | #18002B → #6B24A6 | — | black desk | V9 |

- **The accent colour of every graphic follows the wall** [V×9]: blue/cyan on blue/teal, green badge on green, violet on purple.
- Grade: cool shadows, crushed blacks, natural warm skin.
- No added grain on A-roll, no light leaks, no letterbox.

### Blue light-ray plate (W-B) — exact recipe [V×3]
- Vertical gradient: top #66A6E0 / #619FDB → middle #52A0EA / #3885D4 → bottom #3481D4 / #2E7BCC. Edges darker (#1F579F / #377CC9). Base #3B8AD6.
- 6–8 soft diagonal streaks, ≈40 px wide (at 720 W), tilted 15–20°, about +5 % brighter than the gaps.
- Faint grid: 48–60 px squares, 1 px, ≈4 % opacity.
- Side vignette.
- Completely static: frame difference 0. One PNG is enough.

---

## 3. Colour system

- **Text:** pure #FFFFFF on dark. Secondary / sub-lines #CACFD7 / #E2E0E9. Pending or ghost words start grey, then go white.
- **One accent family per video** [V×9]; it matches the wall.

| Accent | Core | Highlight / glow | Dark end | Videos |
|---|---|---|---|---|
| Cyan-blue | #2EADE0 / #0E90CA / #1D8ECA | #64D3D9, #A2E5F2, #6FB5E2 | #094A84 | V1 V2 V3 V6 V8 |
| Green | #1FD208 | #51AF63 | — | V7 |
| Violet | #9928DF | #C87EE8 | #6A29C3 | V9, plus product cards V7 |
| Alarm red | #FF5457 / #D94954 / #E0102A | — | #57161C | strike-through, alarm, scarcity ellipse |

- **Glass card fills:**
  - Navy glass: #021E33 → #062D50 → #093F76 → #0F558B, with cyan bloom at the bottom.
  - Dark glass: #2F2E37 / #3C4048 at 85 %.
  - Frosted white: 25–30 %.
- **Product cards:** black → hue gradient. Lavender #C9A6F0, amber #D79A3C, red #D8322A, violet.
- **UI recreations keep the real brand colours:**
  - Claude #D77557, Instagram white, Stripe dark, YouTube.
  - Send button #3B79D6, PDF red #E53438.

---

## 4. Typography

### Fonts

| Role | Original (creator-stated / identified) | Vietnamese-safe substitute (bundled in `assets/fonts`) |
|---|---|---|
| Caption sans / payload | **Coolvetica** [S V8], SF Pro Display / Inter class [V×9] | **Inter** (Bold/SemiBold/Regular; Black for numbers) |
| Script accent | **Edwardian Script** [S V8], Great Vibes / Pinyon class [V×5] | **Great Vibes** |
| Serif-italic accent | Didone / Instrument Serif / Playfair italic class [V×4] | **Playfair Display Italic** |
| UI / labels | Montserrat / SF Pro | Inter Medium |
| Outline (hollow) title | Bold sans with stroke only | Inter Bold, stroke 2 px, no fill |

- **Accent face per video:** each video uses either script (V1 V2 V3 V7 V8 V9) or serif italic (V4 V5 V6).
- **Never use both in one video** [V×9, S V5 "one accent face per video"].
- Pick script for a "warm / creative" tone and serif italic for "sales / premium" tone.

### The 3-tier mixed block (signature, [V×9])
A block is one phrase or sentence, 2–4 lines, tightly interlocked: line-height 0.85–0.95, ragged edges, and small words tucked in as super- or subscripts beside big words.

| Tier | Style | Size (cap height) | Which words |
|---|---|---|---|
| **BIG** | Bold sans, white | 6.5–7.5 % W (numbers up to 11 %) | Concrete payload: nouns, numbers, verdicts, products, actions ("AI", "wrong", "2026", "patterns", "skill", "10x") |
| **ACCENT** | Script or serif italic, white, Title-Case even mid-sentence | 1.5–2× the small tier, often the largest glyph | Sentence openers (The, If, Why, This, It's, People) **and** the one emotional / abstract / aspirational word (completely, Forever, Master, Brand, Premium, style, Object, viral) |
| **SMALL** | Regular / Medium sans, white or #E2E0E9 | 3.2–4.7 % W | Function words: is, to, the, of, you, going to, that they |

Rules:
- At most **1 BIG phrase + 1 ACCENT word per line** ([V V6] "one bold + one serif max").
- With serif italic the accent is usually the **last word** of the phrase; with script it is usually the **first word**.
- Numbers always go BIG sans, never script.
- Contrast pairs mirror the layout ("If you think AI **is** going to replace editors → *wrong*").

Placement:
- Block centred around (50 %, 55–60 %), footprint x 13–87 %, y 47–68 % [V×7].
- In promo videos, captions sit as 1–2 lines centred at y≈61.5 % and ≈66 %.
- Blocks sit over the chest / mic area, never over the face.

### Single-word caption mode [V×5]
- One to three words, white Inter SemiBold/Bold, ≈5–6 % W.
- Centred at (50 %, 57.5 %).
- No box, stroke or animation: hard swap on each word.
- Spelled-out numbers allowed ("ten").

### Other text
- **Section title next to a badge:** Inter SemiBold ≈5–7 % W, white fading to grey (#959499) on the right, plus a grey sub-line #CACFD7 at ≈3.6 % W.
- **Slide header:** SemiBold ≈5 % W, top 22 %. Checklist ≈2.8 % W. Footer ≈3.3 % W at y≈76 %.
- **Pointer / callout labels:** ≈3.3 % W, two lines (light + bold).

---

## 5. Components (graphic kit)

| Component | Spec | Seen |
|---|---|---|
| **Diamond number badge** | Rounded square rotated 45°, ≈17–19 % W across (7 % in agenda rows). Vertical gradient in the accent colour (cyan #2EADE0→#094A84, green #1FD208, violet #9928DF→#6A29C3). 3–4 px white / near-white stroke (in V8 offset ≈4 px outside the fill). Outer glow 10–15 px. Bold white numeral. Placed left (x 15–23 %, y 56–63 %) beside a title, or centred on the chest, or anchored to a raised finger. | V1 V2 V6 V7 V8 V9 |
| **Glass UI card** | Radius 10–22 px. Navy / dark glass gradient, 1–2 px light stroke (#6FB5E2 / #81B9CE / #1A66A9), outer glow 6–15 px in the accent, backdrop blur 10–15 px where it overlaps the body. Width 33–69 % W. | all |
| **Demo panel** | Same as the glass card but holds a playing clip. Landscape 58×17 % (x 20.8–79.2 %, y 50.8–67.3 %); portrait 33×32 %. | V8 |
| **Logo tile row / marquee** | Glass tiles 25–28 % W × 21–25 % H, radius ≈10. Stroke #6FB5E2 or white 3 px plus glow. Brand logos centred. | V1 V9 V7 |
| **Gauge ring** | Ø 42 % W. 14 px round-cap arc in the accent with glow on a dark translucent track. Number centred (SemiBold 7 % W) with a 2-line sub-label. | V3 V2 V6 |
| **Countdown timer** | Navy disc, 6 px white progress arc, white number. Large D 22 % W, then docked D 11.4 % W at (13.8 %, 86.9 %). | V6 |
| **Sparkle bullet ✦** | 4-point star, ≈3–4 % W, glow, in the accent (or red / green for bad / good). The text that follows soft-wipes in. | V3 V6 V7 V8 V9 |
| **▶ arrow bullet** | Play triangle ≈40 px, white→cyan gradient plus glow. | V3 |
| **Pointer callout** | Thin white line 1–4 px, 60–80 px long at ≈60°, plus a 2-line label. | V8 V9 |
| **Red strike / ellipse** | Hand-drawn red line or ellipse (#D94954, 3 px) drawn over a word. | V4 V7 |
| **Recreated real UI** | Instagram profile, Stripe toast, Reels feed, YouTube result card, App Store card, Claude chat, comment box, PDF / doc pages. Real brand look, radius 8–30 px, soft shadow on light worlds. | V1 V4 V5 V6 V9 |
| **Cursor + touch dot** | macOS black arrow ≈22 px with motion blur; touch dot 43 px translucent white. | V4 V5 V6 |
| **Comment CTA pill** | Dark pill #18171C / #1B1D22 at 85 %, ≈66–80 % W at y≈71–75 %, avatar on the left, blue send button #3B79D6. | V4 V5 V6 |
| **Price / stat card** | White, radius ≈24, big navy #1B4690 digits, blue pill button. | V4 |

---

## 6. Depth and layering [V]

Order from back to front:
1. Studio plate.
2. **Behind-head layer**: logo marquee and thumbnail wall. These need a person matte; seen in V1, V7, V9.
3. Speaker.
4. **Chest overlays**: blocks, cards, panels.
5. **Mic + boom-arm matte**: the mic sits in front of the overlays in V3 and V8.
6. Single-word captions, gauge and badges in front of everything.

Notes:
- The mic matte is a static rotoscope, because the mic does not move. Recreate it with one hand-drawn polygon mask, or with rembg/SAM on one frame.
- The person matte for behind-head elements needs a per-frame segmentation such as rembg / MediaPipe selfie.
- Designed worlds fake depth with blur-as-distance, soft shadows, parallax drift and greyed / blurred background objects.

---

## 7. Camera and framing [V×9]

- One locked camera, medium close-up: head top 5–16 % H, eyes 13–30 % H, mic head 42–55 % H.
- All "camera moves" are digital:
  - **Hook settle:** the first frame starts at 1.29–1.40× with blur, then eases out to 1.0 over 24–30 f, expo-out. Seen in V1, V3, V7, V9; it is the signature opener.
  - **Section push-in:** 1.00 → 1.09–1.10 over 20–35 f (ease-in-out), held for the section, released over 25–45 f. Seen in V1 and V7; about one move every 5–6 s.
  - **Micro zoom jump cut:** ±3–5 % scale step on a cut (V3, V8).
  - **Re-entry from a world:** the speaker comes back at 1.12–1.15× with −4° rotation and motion blur, settling in 8 f (V9). Simpler variant: blur → sharp in 4–12 f (V4, V5, V6).
  - **Pre-cut push:** 1 → 1.03–1.10 with blur over 5–9 f, then a hard cut (V4, V5, V9).
- Jump cuts every 2.8–5.3 s. They act as **text resets**: a block clears on the cut frame.

---

## 8. Secondary evidence — the creator's own style guide (V5, on screen 12.9–18.1 s)

V5 shows a PDF "Short-Form Style Guide" that the creator reverse-engineered from another creator's
8 videos. It is useful as a statement of intent, but it does **not** describe these 9 videos exactly. For example, it says
"no A-roll subtitles in 7/8 videos", while all 9 references caption the A-roll.
Use only the rules below, which the references also confirm:
- One accent face per video; one accent colour per world.
- Blur and exposure used as transitions.
- A scene is a canvas the camera explores, and it returns in its exact end state (continuity).
- Image state language: pixelated = upcoming, greyscale = done / recap, sharp + glow = active.
- A-roll uses two framing levels (1.0 and ≈1.1–1.17).
- Hooks are 68–80 % designed when the video is a showcase.
- A named skill or tool gets a badge (star / brain icon + typed name) 0.3–1.0 s before the name.
- The same phrase always gets the same visual.
