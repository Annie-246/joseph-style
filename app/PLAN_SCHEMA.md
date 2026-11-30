# plan.json — the edit plan the app shows

`<root>/work/plan.json` holds the plan for one video. The AI writes it. The app (`app/server.py`) renders a
preview clip for every option, the user picks one option per section, and the app composes the chosen options into
`work/edl_final.json` (see `../references/edl-schema.md`) and renders the final video.

```jsonc
{
  "name": "26.11.10 - video topview joseph style",      // output base name; the app adds " (v2)" etc. when taken
  "settings": {                                          // global look, edited in the app's settings drawer
    "accent": "violet",          // cyan | green | violet | red
    "accent_face": "script",     // script (Pinyon) | serif_italic (Playfair)
    "sans": "coolvetica",        // coolvetica | inter_black  (block caption font)
    "scale": 0.95,               // block type size multiplier
    "max_w_fit": 0.80,           // block auto-shrinks only beyond this fraction of W: split lines instead
    "grade_band": 0.70,          // darkness of the chest band behind captions
    "music_under_db": 15,        // music RMS below voice RMS
    "sfx": "full"                // full | medium | minimal  -> keeps sfx with lvl <= 3 | 2 | 1
  },
  "base": { "meta": {...}, "cuts_out": [...], "camera": [...], "audio": {...} },   // shared by every option
  "sections": [
    {
      "id": "s1", "title": "Hook", "t0": 0.0, "t1": 14.02,          // output-timeline span (s)
      "script": "spoken words of this section",
      "choice": "a",                                                // option the user picked (AI sets its pick first)
      "options": [
        {
          "id": "a", "label": "short Vietnamese name", "why": "one Vietnamese sentence: why this fits",
          "tags": ["Khung: …", "Chuyển cảnh: …"],
          "edl": {                                                  // fragments merged into the edl
            "text": [ BLOCK | SINGLE ... ],
            "graphics": [ badge | title | image | video | bullets | badge_row | comment | text | world ... ],
            "camera": [ {"id": "C2", "t_in": .., "t_out": ..} ],
            "blur_cuts": [ t ... ],
            "sfx": [ {"t", "file", "align", "gain_db", "rule", "for", "lvl": 1|2|3} ]
          },
          "notes": [ {"note", "reply", "at"} ]                       // written by the app
        }
      ]
    }
  ]
}
```

Rules for writing options:
- 2–3 options per section, each a genuinely different frame/transition idea that fits the words. Never pad with near-duplicates.
- Every time stays inside the section's `[t0, t1)`. Find times from `work/words_out.json` by text, not by hand.
- Overlays stay in the chest band (y 0.47–0.85) when the speaker is visible. Nothing on the face (y < 0.40).
- SFX `lvl`: 1 = transitions and reveals, 2 = badges, titles and cards, 3 = per-bullet pops.

Illustration graphics (`scripts/illus.py`, see `../references/illustration.md`): `prompt`, `doc`, `node`, `arrow`, `cards`,
`toast`, `cursor`, `mark`, `compare`, plus card-free `headline` (mixed fonts), `icon`, `outline`, `scatter`. Read illus.py for each
one's fields. Inside any full-screen world, give every spoken phrase its own visual, keep **at most 3 main areas per frame**
(a cluster sharing a `group` counts once; text, marks and cursor never count; checked by plan_lib.crowded) and swap pictures per phrase instead of stacking. Typography: illustration.md §5.

World extras implemented in `scripts/render.py` beyond edl-schema.md:
- `"enter"`: `blur` (C4, default) | `whip` (C9, 17 f) | `slide_up` (world rises over the speaker, 20 f).
- `"exit"`: `defocus` (C6, default) | `slide_up` (world leaves upward, 22 f, speaker underneath).
- `"kind": "split"` (C8): a panel pushes down from the top over 40 f and the speaker moves down beneath it.
  `"plate"`: `blue` | `violet` is the panel background. Children are laid out on the top half (y 0–0.5).
- `"kind": "cardcam"` (C11): the speaker shrinks into a rounded card (`card` [0.08, 0.56, 0.92, 0.95]); the head breaks out of
  its top edge (person matte). Children live in y 0.04–0.44.
- Option edl `"reentry": [t]`: C7 speaker re-entry (1.14×, −4°, 8 f) right after a world ends.
