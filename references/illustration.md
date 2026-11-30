# Joseph Style — Illustration & frame variety

Source of the catalogue: `<author-docs, not included>/motion-graphic/kieu-minh-hoa-tong-quat.md`.
That file decides **what** to illustrate and **in which form**. This file maps it onto the Joseph look and the renderer.

## 1. Rule: every full-screen world illustrates every phrase

When the edit cuts to a full-screen world (blue plate, violet step slide, split, cardcam), **each spoken phrase gets its own visual**,
starting on its keyword (catalogue §1). A world that only shows a video panel and text bullets is not enough.
"Its own visual" means each key phrase **adds** a piece on its word; it does not mean the frame changes on every phrase.
- **At most 3 main areas ("mảng chính") per illustration frame.** An area is one complete visual cluster: a diagram
  (icon + arrow + icon + labels), a prompt box, a row of shot cards, a real-UI panel with its marks. Give the pieces of one
  cluster the same `"group"` so they count once. Type never counts (headline, text, hollow word), nor do annotations riding on
  an area (mark, cursor). The next phrase replaces or transforms an area instead of adding a fourth one. Enforced by
  `app/plan_lib.py::crowded`; the app flags any option that breaks it.
- **Not everything lives in a card.** Mix card-free pieces (mixed-font headline, big glowing icon, word cloud, hollow word,
  floating curved arrow, red strike) with at most one card or real-UI panel per moment.
- **Pace like the original edit: 1-2 beats per world, every area and headline held at least 2.5 s** (user 2026-11-11:
  swapping the picture on every phrase felt rushed). Inside a beat, pieces build up and stay (prompt → arrow → icon → doc
  appear one by one on their words); between beats an area transforms (the script docks up and fans into shot cards) rather
  than vanishing. Never flash anything shorter than 2.5 s (end-of-world toasts, hollow words, extra headlines). Enforced by
  `app/plan_lib.py::rushed`; the app flags offenders.
- Bullets are allowed only as a recap, never as the only illustration.
- Content must match the words. Real names, logos and numbers only. An example idea typed into a prompt box is fine, an invented
  statistic is not.

Worked example (AI Agents, 7 s, 2 beats): beat 1 builds top to bottom and stays: prompt box types the idea, cursor clicks
send, arrow to a glowing Agent icon, arrow to a "Kịch bản" doc whose scene lines write on the words. Beat 2: the doc docks up
and fans three arrows into 3 shot cards on "từng góc quay". Source: `26.11.10. - video topview Joseph Style/work/make_plan.py` (s3 options d, e).

## 2. Catalogue → Joseph component (`scripts/illus.py`, `scripts/render.py`)

Look table (catalogue §3) for Joseph: navy/dark glass cards with a light stroke and accent glow · plate = blue light-ray, violet
step slide · fonts Inter SemiBold (UI), Coolvetica + script/serif accent (captions) · white line icons · motion = blur-in (G1),
grow-from-point (G2), dock (G10), stroke draw (G8), typewriter (T6), no bounce · SFX by the house guide L1–L23.

| # | Catalogue type | edl `type` | Notes |
|---|---|---|---|
| 1 | Sơ đồ biểu tượng | `node` + `arrow` | node icons: `agent idea doc camera cube check cross film upload motion palette`; arrow draws with a glowing head dot, `bend` for curves |
| 5 | Danh sách | `bullets`, `cards` | cards = staggered glass tiles (icon, title, sub, bars) |
| 6 / 14 | Nhãn chú thích / ảnh UI vẽ đè | `image`/`video` + `mark` + `cursor` | mark: `ellipse` / `underline` / `box`, red or accent |
| 11 | Tài liệu / prompt | `prompt`, `doc` | prompt types (T6) with a send button (`send_t`); doc writes its lines on time |
| 15 | Trưng bày | `cards`, `image` | |
| 17 | So sánh hai cột | `compare` | left (✗ red, dark glass) vs right (✓ green, navy glass), items on time |
| 19 | Câu chốt / câu hỏi | `headline` (+ `outline` behind) | card-free; see §5 |
| 1 (card-free) | icon đứng tự do | `icon` | big white (or `tone` red/green) line icon with glow, sparkle birth with `anim: G2`, optional Coolvetica label |
| 5 / 15 (card-free) | mây chữ | `scatter` | jargon or examples blurring in one by one and drifting |
| — | gạch bỏ | `mark` kind `strike` | red line drawn across a prompt / claim |
| — | Toast / thông báo xong | `toast` | G11 slide from the right, ✓ or ✗ (pair with L10) |
| — | Con trỏ bấm | `cursor` | keyframes `[t, x, y, click]`, ripple on click (pair with L9) |
| 2, 3, 4, 7, 9, 10, 12, 13, 16, 18 | chart, timeline, tree, logos, orbit, cards3d, docgrid, reelgrid, progress, big number | **not built yet** | build in `illus.py` when a script needs one, then add it here |

Every layer component (`prompt`, `doc`, `node`) accepts `"dock": {"t", "pos", "scale"}` and `"anim": "G2"` + `"anchor"`.

## 3. Frames (where the illustration lives)

| Frame | edl | Use |
|---|---|---|
| Chest overlay on the speaker | graphics on the A-roll | hooks, "Number N", short proofs |
| Full world | `world` kind `blue` / `violet` | process, tool demo, list of steps |
| Split (C8) | `world` kind `split`, `plate` | demo top, speaker bottom, panel pushes down |
| **Cardcam (C11)** | `world` kind `cardcam`, `plate`, optional `card` [x0,y0,x1,y1] and `cut` | graphic in the top half, the speaker shrinks into a rounded card at the bottom and the **head breaks out of the card's top edge**. Children live in y 0.04–0.44. Needs the person matte: `scripts/matte.py`, cached in `work/matte/`. The app computes it automatically, one process at a time, because the model needs several hundred MB |

World transitions: `enter` blur | whip | slide_up · `exit` defocus | slide_up · split and cardcam animate themselves ·
add `"reentry": [t]` to the option's edl for the C7 speaker re-entry (1.14×, −4°) after a world.

## 4. Variety checklist (per video)

The library has about 30 motions. Do not reuse the same 8. Before handing over the plan, check that it uses at least:
- 3 different frames from §3, and every world built per §1.
- 3 different world transitions (blur, whip, slide-up, split push, shrink-to-card, C7 re-entry).
- 4 different illustration types from §2 across the video, never the same type more than twice in a row.
- 2 G-motions beyond G1/G4/G5 (G2 grow, G8 stroke, G10 dock, G11 toast, G12 cursor, G13 stagger).

Across the 2–3 options of one section, vary the frame or the illustration idea, not just the colour.

## 5. World typography

**Even size per line** (user decision 2026-11-10). Running world headlines through the A-roll tier mix (SMALL beside
HERO, staircase) looked chaotic on full-screen slides and was rejected. Inside worlds:

| `headline` style | Renders as |
|---|---|
| any size word (`sans`, `big`, `hero`, `small`, …) | Coolvetica at the line's one size (`size`, default 0.085 W) |
| `accent` | ONE word per line in the video's accent face; Pinyon gets a sub-pixel stroke of 0.6 % of its size, drawn at 3× and reduced. 2.6 % was rejected: the loops merged and the word clogged |
| `kicker` | its own row above: Inter Bold uppercase, wide tracking, accent tint (BƯỚC 2, TRƯỚC ĐÂY) |
| `body` | grey Inter for short plain lists |
| `outline` (component) | one huge hollow word behind a punch moment |

Every word gets a soft dark halo (the blue plate is brighter than the studio) and reveals on its own spoken word (T1).
Headlines swap per phrase in the same slot. Card UI text (prompt, doc, cards) stays Inter. The tier mix stays for the
A-roll captions only.

## 6. Badge title (speaker side)

`title` next to a diamond badge: **Coolvetica 0.074 W** (`font: ["block_sans", 0.074, null, "#FFFFFF"]`) with the sub-line
**Inter SemiBold 0.036 W #D9DCE6** (`sub_font`), placed 0.022 W under the title's baseline (`sub_gap`). The old Inter 600 title
was too light and its sub-line floated too far below.

## 7. Person matte quality (cardcam)

`scripts/matte.py`: BiRefNet-portrait when the machine can allocate it (best on hair), else isnet-general-use; then
largest-region-only (drops furniture next to the hair) and a full-resolution guided filter (edges follow real strands).
BiRefNet needs about 3 GB of free commit memory: if `work/matte/model.txt` says isnet, close heavy apps (browsers) and
re-run matte.py; it rebuilds the cache with the better model automatically.
