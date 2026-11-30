# Joseph Style — Edit Decision List (EDL) schema

Every project has one `edl.json`. This file is the only place where creative decisions live.
The renderer reads it frame by frame and draws with `scripts/jfx.py` primitives.
Times are in seconds on the **output** timeline, after silence cuts.

```jsonc
{
  "meta": {
    "source": "source/raw.mp4",
    "fps": 30,
    "size": [1080, 1920],
    "wall": "blue",            // blue|teal|black|green|purple → accent via presets.wall_to_accent
    "accent": "cyan",          // override if needed
    "accent_face": "script",   // script (warm/creative) | serif_italic (sales/premium) — ONE per video
    "genre": "talking_head"    // talking_head | promo   (selects pacing budget)
  },
  "cuts": [ {"src_in": 0.00, "src_out": 4.03}, ... ],   // kept source ranges, in order (jump cuts)

  "camera": [                                            // C-presets on the A-roll
    {"id": "C1", "t": 0.0},
    {"id": "C2", "t_in": 4.43, "t_out": 6.30},
    {"id": "C3", "t": 12.43, "step": 0.04}
  ],

  "text": [                                              // caption modes (script-to-visual §2)
    {"mode": "BLOCK", "clear": 4.03, "center": [0.5, 0.565],
     "lines": [[["AI","HERO",0.03], {"stack": [[["is","SMALL",0.40],["completely","ACCENT",1.03]],
                                               [["going","SMALL",0.60],["to","SMALL",0.70]]]}],
               [["replace","MED",1.55],["video","MED",2.40],["Editors","ACCENT",2.80]]]},
    {"mode": "SINGLE", "words": [["Or",4.03,4.23],["is it?",4.23,4.77]]},
    {"mode": "CAPTION2", "lines": [...], "clear": 9.6}                 // promo 2-line style
  ],

  "graphics": [                                          // components + animation ids
    {"type": "badge", "n": 1, "t": 17.47, "anim": "G4", "pos": [0.21, 0.58], "out": 20.63},
    {"type": "title", "text": "Buy a Course", "t": 5.17, "anim": "T5", "pos": [0.36, 0.58], "out": 6.0},
    {"type": "badge_row", "n": 3, "t": 7.37, "anim": "G5", "y": 0.72, "out": 9.4},
    {"type": "card", "asset": "assets/cards/appstore_claude.png", "t": 51.8, "anim": "G2",
     "anchor": [0.53, 0.58], "rect": [0.146, 0.50, 0.854, 0.72], "out": 55.37},
    {"type": "bullets", "items": [["Typography", 41.27], ["Colours", 41.97]], "t": 41.2, "x": 0.66, "y": 0.59},
    {"type": "gauge", "value": 50, "t": 17.07, "dock": {"t": 19.6, "to": [0.285, 0.586]}, "out": 27.5},
    {"type": "marquee", "assets": ["logos/claude.png", "..."], "t": 0.47, "behind_person": true, "out": 4.1},
    {"type": "world", "kind": "blue", "t": 5.83, "until": 9.63, "children": [ ... same graphic types ... ]},
    {"type": "split", "t": 20.5, "until": 24.4}
  ],

  "audio": {
    "music": "assets/music/<file>.mp3", "music_db": -15, "beat_drop": 4.45,
    "dropouts": [[30.8, 32.4]],
    "sfx": [{"t": 4.40, "file": "riser.mp3", "rule": "L3", "for": "cut to step 1"}]
  }
}
```

Validation, done in `check_edl` inside the renderer:
- No element in the face zone (y < 0.40) except marquee and world headers.
- Every BLOCK has ≤ 4 lines, ≤ 1 ACCENT per line, and only one accent face per video.
- Every SFX has a rule code (L1–L23) and an event.
- Pacing is inside the `presets.pacing[genre]` budget.
- Graphic onsets follow the sync laws (script-to-visual §1).
