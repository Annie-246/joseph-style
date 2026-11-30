# Joseph Style — Script → Visual (placement & timing)

This file covers how to turn a new script and its word-level transcript into a Joseph-style edit decision list.
All rules are measured on 9 references unless marked [A].

---

## 1. Sync laws (non-negotiable)

| Element | Lands relative to the spoken word | Evidence |
|---|---|---|
| Block word (T1) | **−2 … +1 f** from the word onset. Fully legible about 0.25 s later | V1 V2 V3 V4 V6 V7 |
| Single-word caption (T3) | ±3 f | V1 V2 V3 V7 |
| Diamond badge (G4) | 0.1–0.5 s **before** the ordinal word ("first", "number two") | V1 V2 V7 V8 V9 |
| Title next to a badge (T5) | Wipe starts 0.2–0.5 s before the topic word | V7 V8 |
| Card / UI for a named thing (G1) | 0.2–0.7 s **before** the noun it illustrates | V1 V3 V4 |
| List item (icon then text) | Icon 0.2–0.35 s before the item word. Text finishes 0–0.3 s after it | V3 V9 |
| Scene / world change | Hard cut 1–3 f before the first word of a new sentence | V4 V5 V6 |
| Count-up / typing | Starts on the trigger word ("dropped", "analyze") | V4 V5 |
| CTA keyword | Appears up to 7 f before it is spoken | V7 V8 |

Rule of thumb: **text arrives with the voice, pictures arrive a beat early.**

## 2. Caption mode decision (per sentence)

Classify each sentence of the transcript into exactly one mode.

| Mode | When | Look |
|---|---|---|
| **BLOCK** (mixed 3-tier, T1 + T2) | Hook sentence, thesis or definition, each "Number N" title, the punch claim, the promise in the outro. About 35–40 % of runtime | Centred chest block, 2–4 lines |
| **SINGLE** (T3) | Connective or explanatory runs between blocks, fast narration, rhetorical asides. About 15–40 % | 1–3 words, hard swaps, y 57.5 % |
| **NONE** | While a card, panel or chart carries the meaning, and during designed worlds whose title already paraphrases the line | — |
| **2-LINE CAPTION** (T1 + T4) | Promo / sales videos (V4 V6) instead of SINGLE. Line 1 small, line 2 has the BIG / ACCENT words | y 61.5 % and 66 % |

Typical rhythm: BLOCK → SINGLE → BLOCK → card (NONE) → SINGLE … The mode changes every 1.3–3 s in the hook and every 3–6 s in the body.

### Tiering words inside a BLOCK (see style-bible §4)
1. Mark the payload words (nouns, numbers, verdicts, products, actions) as **BIG**. Keep it to 1–2 per line.
2. Mark one **ACCENT** word: the opener (with a script face) or the emotional / aspirational word (with serif italic, usually last). Title-case it.
3. Mark everything else **SMALL**.
4. Lay out 2–4 interlocking lines. SMALL words tuck in as super- or subscripts beside BIG words. Keep the block width ≤ 70 % W.
5. Vietnamese adaptation [A]:
   - Tier whole meaning units, not syllables: "chỉnh sửa" goes BIG together.
   - Keep ACCENT words short (1–2 syllables) because script faces get wide.

## 3. Script moment → visual mapping (the lookup table)

| Script moment | Visual recipe | Refs |
|---|---|---|
| **Hook line** (first 3 s) | C1 hook settle + BLOCK. Add one of these: G7 logo / thumbnail marquee behind the head, a proof UI (Stripe toasts, notification stack, XP / level card counting up), or C11 shrink-to-card into a showcase. The proof element enters by 0.3–0.4 s. | all |
| "Here are **N** things / steps / pillars" | G5 badge row 1…N under the BLOCK (y ≈ 69–74 %) | V2 V8 V9 |
| "Number one / First / Step 2 …" | C2 push-in + G4 badge at (20–23 %, 57–60 %) + T5 title beside it (bold) + grey sub-line. Group fade, jump cut, then the explanation | V1 V2 V6 V7 V8 V9 |
| Explaining a step (talking-head video) | One glass card or demo panel on the chest (G1 or G2) + ✦ bullets per spoken attribute + pointer callouts | V1 V2 V3 V8 |
| Explaining a step (process / tutorial) | Cut to a designed world: W-B blue, W-D Claude UI or W-E step slide. Header + canvas / UI + checklist built one bullet per spoken item + footer | V5 V6 V9 |
| A tool / app / brand named | Real logo in a glass tile, or a recreated real UI card (App Store, YouTube result, Figma notification) | V1 V2 V5 |
| A percentage / stat | Gauge ring with count-up (T7 + G9), then dock left (G10) + ▶ / ✦ bullets with the supporting claims | V3 V6 |
| Money / results / price | White price card + count-up or count-down (T7), money in a white pill, Stripe toast + ka-ching | V4 V6 |
| Process over time / trade-off | Glass chart card: axes draw, curve draw with head dot, one dashed readout per spoken case | V2 |
| Spoken list of 3–5 items | Glass card titled with the topic + ✦ items at a steady 0.7 s cadence, or ▶ bullet rows | V2 V3 V7 |
| Good vs bad / before vs after | Red-sparkle item + red strike (G8) vs green-sparkle item, or two mock UIs joined by a whip-pan (C9) | V6 V7 |
| "A lot of / everything / 100 tutorials" | Thumbnail wall (behind the head) or grid build + zoom-out reveal | V4 V6 V7 |
| Scarcity / deadline | Red hand-drawn ellipse on the word, calendar / countdown widget, alarm pulse | V4 V6 |
| Persistent promise ("in 60 seconds") | Persistent widget docked bottom-left for the whole video, hitting 0 at the CTA | V6 |
| Course / product mention | Dark product card with a colour glow, grows from the mic. Syllabus list docks beside it | V3 V4 V7 |
| Verdict / punch line | BLOCK with the verdict word BIG. C2 push-in. Optional music drop-out just before | V1 V2 |
| CTA "comment X" | Speaker, BLOCK or caption with the keyword in ACCENT or in quotes. Dark comment pill: the keyword types in, the cursor clicks send. Before it, the YouTube / product card from the hook comes back (bookend) | V3 V4 V5 V6 V7 V8 V9 |

**Consistency law:** the same phrase or idea always gets the same visual, and recurring assets come back in the exact state they left (V5 guide, V9 card bookend).

## 4. Pacing budget (per 60 s)

| Metric | Talking-head explainer | Promo / process |
|---|---|---|
| Visual events (any new element or state) | 40–60 (one every 1.0–1.5 s) | 55–85 (one every 0.6–1.0 s) |
| Jump / hard cuts | 12–17 (every 2.8–4.5 s) | 8–13 (every 4–7 s; the rest are moves) |
| Push-in / release pairs | 4–6 | 0–2 |
| Designed-world share | 0–10 % | 44–75 % |
| Longest gap with no new element | ≤ 1.5 s (≤ 5 s absolute) | ≤ 1.5 s |
| Speaker-only time with no overlay | ≤ 4 % | ≤ 4 % |

## 5. Section templates (assemble videos from these)

**HOOK (0–4 s)**
1. C1 settle.
2. BLOCK of the hook line.
3. Proof or marquee element in at 0.3–0.4 s.
4. Music: pad only, riser into …
5. … the first section cut, where the beat drops.

**PROMISE (2–8 s)** (optional): BLOCK with the "N steps" phrase + G5 badge row.

**ITEM (repeat N times, 6–10 s each)**
1. Jump cut + C2 push-in.
2. G4 badge + T5 title (1.7–2 s).
3. G3 fade + jump cut + push release.
4. Explanation as one of:
   - (a) card or panel + bullets,
   - (b) BLOCK + SINGLE run,
   - (c) designed world.
5. G3 fade + cut.

**PIVOT**: speaker, SINGLE or a short BLOCK ("So here's the *Truth*", "Then *Watch* this").

**CTA (last 5–8 s)**
1. Bookend card returns.
2. Push-in.
3. Keyword BLOCK.
4. Comment pill typing + click.
5. Music thins out or cuts dry.

## 6. Spatial grid (720×1280 reference; scale proportionally)

| Zone | Contents |
|---|---|
| y 0–40 % | **face zone**. Never put overlays here, except the behind-head marquee and worlds' headers |
| y 47–68 % | **BLOCK / caption band**, centred (x 13–87 %) |
| y 50–85 % | **card / panel band**, centred, width 33–76 % W |
| x 15–23 %, y 56–63 % | **badge slot**, with the title starting at x 33–37 % |
| x 13.8 %, y 86.9 % | persistent widget dock |
| y 69–75 % | badge row / comment pill / tray |
| Designed worlds | header y 5–16 %, canvas or card y 22–75 %, footer y 76–84 % |
