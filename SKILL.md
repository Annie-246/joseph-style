---
name: joseph-style
description: Reverse-engineered "Joseph Style" short-form editing (9:16 talking-head in a coloured studio with a RØDE boom mic). Words appear exactly when spoken as mixed 3-tier blocks (bold sans + script/serif-italic accent + tiny stacked words). Glowing glass UI cards and diamond number badges sit on the chest. The edit cuts to blue light-ray / Claude-UI / gradient step-slide worlds with recreated real UIs and a fake cursor, uses blur-based transitions and 1.0↔1.1 push-ins, and runs a lo-fi bed with UI-literal SFX. Use when the user says "Joseph style", "edit theo style Joseph", "dựng như video Joseph", "style kiểu Joseph", gives a script/raw talking-head video and asks for this look, or asks to analyse more Joseph references / refine this skill.
---

# Joseph Style

The skill is built from a frame-by-frame study of 9 reference videos (`<reference-videos>/1..9.mp4`).
Every rule carries an evidence tag:
- **[V]** = measured at 30 fps
- **[S]** = stated by the creator
- **[A]** = inferred

Prefer [V] values. Treat [A] values as starting points to check on the preview.

## Setup (agents: do this first)

Run `python "$SK/scripts/install_fonts.py"` before any preview or render (`$SK` = this skill folder).
It downloads **Coolvetica Rg**, the main caption font, which is not in the repo because its license forbids redistribution.
Tell the user that downloading it means accepting the Typodermic Desktop EULA (saved next to the font).
If the download fails, stop and ask the user for the file. Do not substitute another font silently.

## Read before working
0. **`references/typography-measured.md`**: measured fonts (Coolvetica + Pinyon), size tiers, spacing, staircase and the 5-frame reveal curve. These values **override** the estimates in the other files.
1. `references/style-bible.md`: worlds, colours, typography tiers, components, layering, camera. These are the **design principles**.
2. `references/animation-library.md`: preset ids T*, G*, C* with frames, values and easing. This is the **animation logic**.
3. `references/script-to-visual.md`: sync laws, caption-mode decision, script-moment → visual table, pacing budget, section templates. This covers **placement and timing**.
4. `references/sound-design.md`: music bed and SFX mapped to the house SFX guide (L1–L23).
5. `references/reference-analyses.md`: condensed breakdowns of the 9 videos to use as worked examples.
6. `references/edl-schema.md`: the `edl.json` format that holds every creative decision.
7. **`references/illustration.md`**: every full-screen world illustrates every phrase (not just bullets), the illustration
   components (`scripts/illus.py`), the cardcam frame (head breaking out of the speaker card), and the variety checklist.

`$SK` = this skill folder.
- `assets/presets.json`: all numbers, machine-readable.
- `assets/fonts/`: **Coolvetica Rg** (the original caption font) and **Pinyon Script** (closest to Edwardian Script), both Vietnamese-safe. Inter is kept for UI labels and Playfair Italic for the serif-italic accent.
- `scripts/jfx.py`: the core FX library (easing, preset states, block layout, badge, sparkle, glass card, blue plate, camera).
- `scripts/preview_presets.py`: renders a fidelity test sheet over a real frame.
- `scripts/analyze_reference.py`: extracts frames, contact sheets, cuts and a word transcript to analyse new reference videos.

## The style in 10 rules (signature, ≥3 of 9 videos)
1. **Words on the beat of the voice.** Each word fades in over **5 f (≈167 ms, ease-out quad, slight blur)**, appearing with the voice (whisper onset +1 f). A block hard-clears on the next sentence or jump cut (T2).
2. **Mixed block** (see typography-measured.md):
   - One font, Coolvetica, used at 5 sizes (TINY/SMALL/MED/BIG/HERO). Contrast comes from size, not weight.
   - ONE script accent (Pinyon) per row, either opener or closer. Never put a script word alone on a row.
   - Stacks of small words sit beside big words.
   - Lines almost touch (gap 0.007 W). 2 rows are left-aligned; 3+ rows form a staircase.
   - Alternate blocks with SINGLE-word hard-swap captions (Coolvetica MED).
3. **Chest band only.** Overlays live at y 47–85 % and never on the face. The accent colour follows the wall colour.
4. **Diamond badges** for every numbered point:
   - A badge grows from a sparkle 0.1–0.5 s before the ordinal word (G4).
   - The title soft-wipes in beside it (T5).
   - Then group-fade (G3), jump cut, explanation.
5. **Glass UI cards / demo panels** enter with blur-in (G1) or grow from the mic or chest (G2). They group-fade 8–12 f before a cut. Captions are hidden while a card carries the meaning.
6. **Recreated real UIs** (Instagram, Stripe, YouTube, App Store, Claude, comment box) with a fake cursor, clicks and typing for every named tool or proof.
7. **Digital camera only:**
   - Hook settle from 1.30× (C1).
   - 1.00↔1.10 push-in on "Number N" and punch claims (C2).
   - Blur-in on cuts (C4).
   - Defocus push before leaving a world (C6).
8. **Nothing bounces.** Use ease-out, blur and motion blur. Visual events come every 0.6–1.5 s; the screen is never static for more than 1.5 s.
9. **Lo-fi bed 12–18 dB under the voice, no ducking.** Pad-only intro, a riser, and the beat drops on the first section cut. Music drops out before key turns.
10. **CTA bookend.** The hook's card comes back. The keyword is shown in the accent face or in quotes, with a comment pill where the keyword types in and the cursor clicks send.

Use a **one-off** only when the script has that exact moment, and at most one per video. One-offs include:
- behind-head logo marquee
- XP / level card
- gauge count-up
- chart curve
- countdown widget
- whip-pan comparison
- grid zoom-out reveal
- shrink-to-phone hook

## Workflow (new video) — settings locked by the user on 2026-11-10

**Locked settings**
- **Output size: 1080×1920**, 30 fps. All presets are fractions of W and H, so they scale. Measured px values in the references are at 720 W, so multiply them by 1.5.
- **Project folder:**
  ```
  <projects-dir>/yy.mm.dd - <video name>/
    source/   user drops the raw video + script (+ optional logos, screenshots, music). Never modified.
    work/     words.json, edl.json, audio temps, previews
    assets/   UI cards, badges, mattes, chosen music + SFX
    out/      yy.mm.dd - <video name>.mp4  (revisions: "... (v2).mp4"), bang-phan-canh.md, sfx_list.txt
  ```
  Date = the day of the edit. Name files following the project CLAUDE.md. Save only on drive D, and never overwrite the source.
- **Full-screen worlds are allowed.** Use the blue light-ray plate, the violet/navy gradient step slide, the cream Claude UI and the split screen. Choose them from the script with script-to-visual §3: explanations, processes and offers go to a world; hook, pivots, "Number N" and CTA stay on the speaker.
- **Single user checkpoint = the plan app** (step 5). Do NOT stop to ask about the beat map in chat. The app writes `out/bang-phan-canh.md` when the user assembles.
- **Music:** find it yourself. Use a royalty-free lo-fi / chill hip-hop track at 90–125 BPM, from Pixabay Music first, then other free-licence libraries. Record the source and licence in `out/sfx_list.txt`. Do not ask the user for music.

**Inputs:**
- Required: raw talking-head video and a script (.docx, .txt or .md).
- Optional: the CTA keyword, real screenshots or logos, and real numbers.
- Never invent statistics or fake screenshots of real people. If something is missing, ask.

1. **Set up the project.**
   - Create the folders above and copy the inputs into `source/`. Rename to ASCII if needed.
   - Run `ffprobe` to get fps, size and colour. If the source is landscape, crop it to 9:16 around the speaker and tell the user.
   - Pick the **wall → accent** and the **accent face**: script for warm or creative content, serif italic for sales or premium content.
   - Pick the **genre**: talking_head or promo.
2. **Clean first cut (bắt buộc, theo `references/clean-cut.md`).**
   - Transcribe twice: a clean pass, then a verbatim pass that catches false starts and fillers.
   - Detect unworded speech and align the transcript to the script.
   - Remove flubs, retakes, repeats, empty fillers and dead air longer than 0.7 s. Keep natural pauses of 0.25–0.4 s and emphatic pauses.
   - Snap every cut to an energy minimum.
   - Re-transcribe the cut to verify it is clean, and write `work/cut_log.md`.
3. **Brainstorm the plan** using script-to-visual §3 and §5. Write it as `work/plan.json` (schema: `app/PLAN_SCHEMA.md`) from a project script `work/make_plan.py`. Worked example: `<example-project>/work/make_plan.py`.
   - Split the video into 6–8 sections by idea: hook, reveal, one per point, CTA.
   - Give each section 2–3 options that differ in a real way: frame (chest card, full-screen world, split, cardcam) or transition (blur, whip, slide-up, shrink-to-card). Never offer near-duplicates, and never dump every Joseph frame on the user.
   - Every full-screen world illustrates each spoken phrase (illustration.md §1). Run the variety checklist (§4) before starting the app.
   - Set `choice` to the option you recommend.
   - Classify every sentence as BLOCK, SINGLE, NONE or CAPTION2, and tier the words in each BLOCK.
   - Find every time from `work/words_out.json` by text.
   - Tag every SFX with `lvl` (1 = transition, 2 = badge/card, 3 = bullet pop).
4. **Build the assets.**
   - Recreate UI cards as PNGs with Pillow or HTML screenshots, using the real brand look.
   - Take logos from official sources.
   - Build the blue plate and the step-slide background with `jfx.py`.
   - Mic matte: one static polygon. Person matte, needed only for behind-head elements: rembg or MediaPipe, per frame.
5. **★ Plan app (the only user checkpoint).** Do NOT publish plan artifacts. The user reviews in the local app.
   - Copy `assets/MO APP PLAN.bat` into the project root, then start the app in the background: `python -X utf8 $SK/app/server.py "<root>"`. It opens http://localhost:8765.
   - The app renders every option of every section at 540×960 with sound, 4 at a time, about 40 s per clip.
   - The user picks options, edits words (tab "Sửa chữ"), drags positions on a real frame (tab "Vị trí"), and writes notes. Each note runs `claude -p` on that one option, and the app re-renders it.
   - Fix bad frames yourself before telling the user the app is ready: soi a few stills with `scripts/render.py <root> x.png <t> --edl <file>`.
   - Never overwrite user work. Re-running `make_plan.py` keeps `settings`, `choice` and every existing option as edited in the app (text, positions, AI notes) and only adds new options. `python make_plan.py s3/e` regenerates the listed options.
6. **Assemble.** The user presses "Chốt & ghép video". The app composes `work/edl_final.json`, renders 1080×1920 in 4 parallel chunks, mixes audio with `scripts/mix.py`, and writes `out/<name> (vN).mp4` plus `out/bang-phan-canh.md`. Run the same flow by hand only if the user asks.
7. **Sound.**
   - Read the house SFX guide first (path in sound-design.md). SFX sources: myinstants first, then ElevenLabs.
   - Set the music 12–18 dB under the voice, with no ducking.
   - Write `out/sfx_list.txt`, one line per SFX: time, file, L-code, event. Add the music source and licence.
8. **Final checks and delivery.**
   - Check the duration and the pacing budget.
   - No overlay on the face.
   - One accent face only.
   - Loudness about −14.5 LUFS.
   - Compare the last frame with the source.
   - Deliver `out/yy.mm.dd - <video name>.mp4`, `bang-phan-canh.md` and `sfx_list.txt`. Later revisions go to `(v2)`, `(v3)` and so on.

## Vietnamese adaptation (the user's scripts are usually Vietnamese) [A]
- Coolvetica and Pinyon both cover Vietnamese diacritics (checked). Edwardian Script ITC (the original) does not ship with Windows here; do not substitute fonts without checking Vietnamese glyph coverage.
- Tier whole meaning units ("chỉnh sửa", "khách hàng") rather than single syllables.
- Keep ACCENT words short, because Great Vibes runs wide.
- Diacritics need about 10 % more line pitch. Check that stacked SMALL words do not collide with the marks above them.

## Fidelity check
Quick test: `python -X utf8 $SK/scripts/preview_presets.py <ref.mp4> <clean_bg_t> <out.png> <ref_t>`.

Verified on 2026-11-10:
- The V1 hook block "AI [is completely / going to] / replace video Editors" matches the original layout and type tiers closely.
- The blue plate matches V6 within about 10–15 RGB levels.

## Known gaps
- Exact SFX types are inferred from spectra, not from listening.
- Tempo for V2, V4 and V6 is low-confidence.
- The chromatic aberration claimed in the creator's PDF was not measured.
- `render.py` and the UI-card recreations are built on the first real project.
