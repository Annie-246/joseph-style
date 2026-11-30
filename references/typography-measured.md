# Joseph Style — Typography & word-reveal, measured (2026-11-10)

This file replaces the estimated type values in style-bible §4 and animation-library T1.

**How it was measured:**
- Full-res 720×1280 frames from 9 reference blocks: V1 3.0 / 8.45 / 11.95, V2 1.2 / 5.2, V3 2.9, V7 2.95 / 33.25, V9 2.6.
- Each known word was re-rendered and its font size and position fitted by template matching (glyph-fit score 0.6–0.92 for sans words).
- Script words were boxed from the residual mask.
- Reveal curves come from per-frame mean luminance inside the word's final glyph mask, anchored on whisper word onsets, with static-camera words only.

**How it was validated:** the blocks were rebuilt with `jfx.layout_block` and compared side by side with the originals (scratch tool `recon.py`). They match in size, rhythm, staircase and overlaps.

All px values below are at 720 width. The engine stores them as fractions of W.

## Fonts (verified)

| Role | Original | Bundled | Evidence |
|---|---|---|---|
| All sans in lockups and single-word captions | **Coolvetica Rg** (Typodermic) | `Coolvetica Rg.otf` (free desktop licence; covers Vietnamese) | Glyph overlay is identical: angled `t`, round `o`, `2026` digits. Creator states it in V8. |
| Script accent | **Edwardian Script ITC** | `PinyonScript-Regular.ttf` (closest free copperplate; covers Vietnamese) | Same copperplate structure, looped `T`/`q`/`E`. Great Vibes is too narrow. |
| Serif italic accent (V4–V6 promo captions) | Instrument Serif Italic class | Playfair Display Italic (Instrument has no Vietnamese) | Visual match only |

**There is no bold/regular weight pair.** Every sans word is the same Coolvetica Rg. The contrast comes from **size**: big words are 1.8–3× the small words, and small Coolvetica reads lighter.

## Size tiers (font px; Coolvetica cap height = 0.66 × px)

| Tier | Measured font px @720 | Cap px | Fraction of W | Example words |
|---|---|---|---|---|
| TINY | 23–26 | 16–17 | 0.035 | "I've heard", "from", stacked "editor/from" |
| SMALL | 39–49 | 26–33 | 0.061 | is, going to, you, think, most editors, still, like, editing |
| MED | 57–68 | 38–45 | 0.085 | become a, beginners, edit, taking, over, scratch |
| BIG | 76–87 | 50–58 | 0.111 | slow, 2026, Editing, skills, "is the" |
| HERO | 100–151 | 66–100 | 0.165 (up to 0.21) | faster, 10x, AI |

**Script size** (`k` × the largest sans px in the same row):
- Inline opener or closer: k ≈ 1.5–1.7. Examples: Why, This, completely, Editors, viral, style, way.
- "In" before a number: k ≈ 1.05 of the number's px.
- Drop opener (a ≤3-letter word such as "If" spanning rows 0–1): px = 2.05 × row-0 px, sitting in a left column. Its baseline sits at 78 % of the way from the row-0 baseline to the row-1 baseline.
- Vietnamese rows that hold only SMALL sans: use k ≈ 2.0, or the script turns thin and illegible.

## Spacing (measured)

| Gap | Measured | Engine value |
|---|---|---|
| Word gap | 0–14 px | 0.20 × the smaller word's px |
| Line gap (upper baseline → lower cap top) | 3–6 px (0.007 W) | **very tight**; lines almost touch |
| Stacked sub-row pitch | 0.80 × px | — |
| Stack vertical placement | bottom-aligned to the row baseline; centred when the big word's cap > 1.15 × stack height (V1 "AI [is completely / going to]") | — |
| Script overlap | Script may rise into the row above only where that row has no ink | Engine pushes a row down only on a real box collision |
| Vietnamese marks | +0.10 × px extra line gap for rows containing marked letters | — |

## Composition
- **2 rows:** both left-aligned (V1 hook).
- **3+ rows:** staircase. Row 0 left, middle rows centred, last row right. Span = widest row + 0.13 W.
- **Drop opener:** rows 0–1 start right after the opener column.
- **Script position:** never alone on a row. It is either the row opener or the row closer, and always paired with sans.
- **Block placement:** ink box centred at x 0.47–0.50 W, y ≈ 0.565 H (on the chest, below the chin). Total width 0.61–0.75 W.

## Word reveal (T1), per frame @30 fps (verified by viewing every frame)

| Word | Frames from the whisper onset | Opacity per frame |
|---|---|---|
| V3 "skill" | first visible +66…+99 ms | ~40 %, ~75 %, ~95 %, then full by +165…+198 ms |
| V3 "never" | from +33 ms | gray → 70 % → 90 % → full (4 frames) |
| V9 "2026" | from 0 ms | 35 % → 60 % → 75 % → 88 % → 95 % → full (6 frames) |
| V7 "scratch" | from +33 ms | 4 frames to full |
| V2 "faster" | from +99 ms | soft and slightly blurred at first; 5 frames to full |

- **Rule:** the word appears with the voice. Whisper onsets run about 1 frame early, so the engine uses lead +1 frame.
- The fade lasts **5 frames (≈167 ms)**, ease-out quad.
- Blur is about 4 px@720 on the first frames, sharp by frame 3.
- There is no vertical movement.
- The block exits with a hard clear in 1 frame on the next sentence or jump cut.
- **Measurement note:** an earlier luminance-curve estimate gave "18 frames". That was wrong, because other motion inside the measured region polluted it. Always verify motion timing by viewing consecutive frames.

## Rendering
- Text is pure white #FFFFFF with crisp edges.
- Shadow: only a faint soft shadow (opacity ≈ 0.35–0.45, radius ≈ 3.5 % of font px). A heavy shadow makes the text look blurry.
- Bright footage: make the chest band darker by grading (vignette + bottom band), not by thickening the shadow.

## Full-screen step slide (V9 17.6 s / 29.9 s, measured on 720×1280)

| Element | Position / size | Font |
|---|---|---|
| Badge | centre (22.5 %, 23.1 %), 18 % W across | — |
| Header text | left x 33.1 %, centred on y 23.1 % | Inter SemiBold, 0.044 W, #E6E4F0 |
| Canvas | x 13.6–52.9 %, y 30.4–69.6 % (portrait); radius 0.022 W; pink-white inner stroke 0.45 % W + violet outer glow | — |
| Bullets | sparkle centre x 58.3 % (size 0.047 W); text left x 62.1 %; first row y 33.6 %; pitch 4.84 % H; wraps at ~0.29 W, 2nd line +1.95 % H | Montserrat Medium, 0.028 W, near-white |
| Footer | centred at y 75.9 % | Inter Medium, 0.032 W, #D8D3E2 |

- **Landscape assets** (16:9 UI clips): keep the same margins (13.6 % each side, panel 0.728 W wide, top at 30.4 % H). Put the bullets **below** the panel at x 16 %, starting 5 % H under it. Keep the same font sizes.
- **Never** make the panel go edge to edge or enlarge the bullet text. The small, airy type is the look.
- Engine: `presets.slide_v9`; `build_edl.py` helpers `header()`, `panel()`, `bullets()`, `footer()` (see the Topview project 26.11.10).

## Perceived weight at 1080p (user feedback 2026-11-10: "chữ hơi nhỏ, nét mảnh")
- Coolvetica strokes in the references are **not** thicker than the font: ref/render stroke ratio is 0.7–1.04.
- They **look** heavier because the references are 720p, compressed and upscaled, while a 1080p render is razor-sharp.
- Edwardian Script also has heavier thick strokes than Pinyon.
- **Defaults for 1080p output** (edl `meta.text_style`):
  - `sans_bold 0.012` (faux-bold outline = 1.2 % of font px)
  - `script_bold 0.013`. At 0.022 the script becomes blotchy and loses its thick-thin contrast.
- If the speaker sits further from the camera than Joseph (smaller in frame), use `scale 1.10–1.15`. Keep the relative tiers.
- **Slide text at 1080p** (user-approved):
  - header Inter 650, 0.05 W
  - bullets Montserrat 600, 0.033 W, pitch 5.5 % H
  - footer Inter 500, 0.035 W
  - These are slightly larger and heavier than the 720p measurement, for the same perceived size.
- Avoid auto-fit shrinking. If a Vietnamese line exceeds 0.86 W, split it into another row instead of letting the engine scale the block down.
