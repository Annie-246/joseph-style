# Joseph Style — Animation Library (motion logic)

All values are @30 fps. `f` = frames. Distances are in % of W / H.
- `freq` = how many of the 9 references use the technique.
- **SIG** = signature, used in ≥3 videos. Use by default.
- **REC** = recurring, used in 2 videos. Use when the script fits.
- **ONE** = one-off. Use sparingly, at most one per video, as a "special moment".

Each preset has the same id in `assets/presets.json`. Implementations live in `scripts/jfx.py`.

Easing names, as implemented in jfx.py:

| Name | Formula |
|---|---|
| `linear` | t |
| `out_cubic` | 1-(1-t)^3 |
| `out_quart` | 1-(1-t)^4 |
| `out_expo` | 1-2^(-10t) |
| `in_cubic` | t^3 |
| `inout_cubic` | standard |
| `out_back(s=1.4)` | overshoot, used **rarely** |

Global law: **almost nothing overshoots or springs** [V×8]. Entrances are smooth ease-out with blur. Big moves carry motion blur.

---

## T — Text

| id | Name | Keyframes | Easing | freq | Notes |
|---|---|---|---|---|---|
| **T1** | Word blur-reveal | opacity 0→1, blur 6px→0, scale 1.0 (no move), over **5 f** (range 3–12) | out_cubic | 9/9 SIG | Start at the word onset **−2…+1 f**. Some videos add a rise of 12px→0 (V1) or a grey→white tint (V5 V7). Script words take +1 f. |
| **T2** | Block hard clear | the whole block disappears in 1 f | — | 9/9 SIG | On the next sentence or a jump-cut frame. Alternative: blur-fade over 3–6 f (V1 V5 V9). |
| **T3** | Single-word hard swap | instant on / off, 0 f | — | 6/9 SIG | Word onset ±3 f. Fast phrases merge ("most important"). |
| **T4** | Phrase crossfade | old phrase out over 2–4 f, 4 f overlap | linear | 2/9 REC | Promo videos with 2-line captions (V6). |
| **T5** | Soft L→R wipe | feathered mask (feather ≈15 % W) sweeps across the line in 10–15 f; text may drift −15px | linear→out | 7/9 SIG | Titles next to badges, bullets, labels, footers. Line 2 lags line 1 by about 0.5 s. |
| **T6** | Typewriter | 15–32 chars/s, linear, caret (orange in Claude UI) | linear | 4/9 SIG | Prompts, bios, comment boxes. Starts on the spoken word. Pair with typing SFX. |
| **T7** | Count-up / count-down | 0→N over 36–80 f, S-curve (gauge) or ease-out (XP, money). Countdown: accelerating per-frame step plus growing mosaic | inout / out | 4/9 SIG | Number in BIG sans. Use tick SFX if available. |
| **T8** | Grey→white word (light world) | opacity / colour ramp over 4–6 f | linear | 3/9 SIG | On light backgrounds the text goes grey→#0E1F30. |

## G — Graphics

| id | Name | Keyframes | Easing | freq | Notes |
|---|---|---|---|---|---|
| **G1** | Card blur-in | **9 f**: opacity 0→1, blur 12px→0, scale 0.9→1, y +3 % H→0 | out_cubic | 9/9 SIG | Default entrance for every card, panel, UI or icon. |
| **G2** | Grow-from-point | sparkle on f0, then scale 0.1–0.35→1 + fade over **15–18 f** from an anchor (mic base, chest, fingertip) | out_expo | 5/9 SIG | "Emerges from behind the mic" (V3 V8). Cards V1 V7, logo V3. |
| **G3** | Group fade-out | opacity 1→0 over **8–12 f** (range 4–14), optional blur 0→6px | linear | 9/9 SIG | Ends 0–2 f before the jump cut. No motion. |
| **G4** | Badge birth | sparkle / glow dot 1–3 f, then diamond scale 0→1 over **9–13 f** | out_cubic (V6: out_back 1.1) | 6/9 SIG | Lands on the ordinal word ("first", "number two"), 0.1–0.5 s early. |
| **G5** | Badge row stagger | each badge 4–6 f (scale 0.6→1, y +2 % H→0, glow up); stagger **5 f** (V8: 8 f) | out_cubic | 4/9 SIG | Agenda row under the hook (V1? V2 V8 V9). Comes back in the outro (V2). |
| **G6** | Badge 3-D flip / promote | rotateY 180° (or tumbling extruded tile) while moving from row → header / finger; **17–32 f** | inout_cubic | 2/9 REC | V2, V9. Optional fly-off that wipes the title text. |
| **G7** | Logo / thumbnail marquee | entry from off-screen at about 9 % W/f, decaying ×0.9 per frame (expo-out) → settle; then idle drift about 5 % W/s; exit accelerates to the other side over 1–1.5 s | out_expo / in_expo | 3/9 SIG | Placed **behind the head** (needs a person matte). Hook-only. V1 V7 V9. |
| **G8** | Stroke draw | line / underline / strike / ellipse / leader / connector length 0→100 % over **4–13 f** | out_cubic | 7/9 SIG | Underline grows from the centre (V3). Red strike over the "bad" item (V7). Red ellipse on a scarcity word (V4). |
| **G9** | Arc / curve draw + head dot | trim path 0→100 % over **25–36 f** with a glowing dot riding the tip | inout_cubic | 3/9 SIG | Charts (V2), gauges (V3 V6). |
| **G10** | Dock / slide-aside | element moves (and scales to 0.62) to make room for a list over **9–30 f** | inout_cubic | 5/9 SIG | Gauge → left + bullets (V3), product card → left + syllabus (V3), logo → left + CTA (V3), card → left + bullets (V6). |
| **G11** | Toast / notification slide | x +30 % W→0 with blur, **8 f**, stagger 0.2–0.4 s; Dynamic-Island pill expands over 20 f | out_cubic | 3/9 SIG | Stripe toasts (V6), "is this AI?" (V5), Figma pill (V2). |
| **G12** | Cursor action | curved path 30–40 f with motion blur → click: the target reacts on the same frame; drop → shrinks into a chip over 8 f | inout | 3/9 SIG | V4 V5 V6. Always click / drop SFX. |
| **G13** | Stagger build (grid / list) | items 6–10 f each, 2–4 f apart (grids) or one per spoken item (lists) | out_cubic | 6/9 SIG | Thumbnail grids, icon rows, card stacks. |
| **G14** | Tint pulse | colour → alert red over 3 f, hold 4 f, decay over 7 f, plus an outer ripple ring r 1→1.3 with fade | out | 2/9 REC | V1 tray red, V6 timer alarm. |
| **G15** | Layer-state swap | hard 1–2 f swap of a layer (grid, halftone, shadow, greyscale) with a glitch band | step | 1/9 ONE | V9 canvas build. |

## C — Camera & transitions

| id | Name | Keyframes | Easing | freq | Notes |
|---|---|---|---|---|---|
| **C1** | Hook settle | frame 0 at **1.30×** (range 1.26–1.40) with blur, eased to 1.0 over **24–40 f** | out_expo | 6/9 SIG | The video's first frame. Blur fades out over the first 4–6 f. |
| **C2** | Section push-in | 1.00→**1.10** over 20–40 f; hold; release over 25–45 f | in: out_cubic · out: inout | 4/9 SIG | Push on "Number N", the punch claim or the CTA. Release when the explanation graphic starts. About one move every 5–6 s. |
| **C3** | Micro-zoom jump cut | scale step ±3–5 % on the cut frame | step | 3/9 SIG | Alternate 1.0 and 1.04 across consecutive jump cuts. |
| **C4** | Blur-in on cut | incoming shot blur 15–20px→0 over **4–12 f** (opacity 0.6→1) | out_cubic | 5/9 SIG | Every cut into a designed world and every return to the speaker in promo videos. |
| **C5** | Empty beat | 3–5 f of bare background before the first element | — | 3/9 SIG | W-B worlds. |
| **C6** | Pre-cut push / defocus exit | scale 1→1.03–1.05 + blur ≈12px (+ dim 0.8) over **5–9 f**, then a hard cut | in_cubic | 4/9 SIG | Leaving a world. |
| **C7** | Re-entry settle | speaker starts at 1.12–1.15× with −4° rotation and motion blur, then settles over **8 f** | out_cubic | 1–2/9 REC | V9. A stronger version of C4. |
| **C8** | Split push-down | blue panel 0→50 % H while the speaker translates down (no scaling), **40 f**. Back: speaker panel rises 100→47 % over 26 f (out). Split→full: 15–27 f | inout_cubic | 2/9 REC | V4 (identical curve twice), V6. |
| **C9** | Whip-pan | old x 0→−100 %, new +100 %→0, heavy directional blur, **17 f** | inout_cubic | 1/9 ONE | Comparison cheap → premium (V6). |
| **C10** | Slide-up-blur exit | y→−100 % with blur growing, 20–30 f | in_cubic | 3/9 SIG | Walls, phones, carousels leaving (V4 V5 V6). |
| **C11** | Shrink-to-card | full frame → rounded card 34–65 % over **17–34 f**, while a row / grid of siblings appears around it | out_cubic / inout | 3/9 SIG | Hook opener variant (V5 phone, V6 card wall, V8 card row). |
| **C12** | UI punch-in | 1→1.6× in 7 f (motion blur), out over 15 f | out | 1/9 ONE | Typing inside the Claude UI (V5). |
| **C13** | Grid zoom-out reveal | 1→0.45 over 28 f with motion blur; the grid turns out to be one tile of a bigger grid | out_cubic | 1/9 ONE | "A lot of content" (V4). |
| **C14** | Canvas zoom reveal | canvas 0.1→1 (18–19 f, out_quart) or 1.4→1 (30 f, out) | out_quart | 1/9 REC (2× in V9) | Step slides. |

---

## Default "house" timings (use when unsure)
- Word reveal **5 f** · card in **9 f** · badge **3+10 f** · group out **10 f** · blur-in on cut **6 f**
- Push-in **24 f** / release **30 f** · hook settle **30 f** from 1.30×
- Stagger: words = speech-driven · list items = speech-driven · grid tiles = 3 f · badge row = 5 f

## Entrance → exit pairing (keeps the edit coherent)

| Entrance | Exit |
|---|---|
| T1 words | T2 hard clear on the next sentence / cut |
| G1, G2, G4, G5 | G3 group fade 8–12 f, then a jump cut 0–2 f later |
| Designed world (C4 + C5 + G1) | C6 defocus push → hard cut |
| C2 push-in | released when the next graphic group starts |
| G7 marquee | accelerating exit + blur-fade 11 f before the first jump cut |
