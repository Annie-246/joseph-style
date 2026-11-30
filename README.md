# joseph-style

Claude Code skill: 9:16 talking-head edit style with word-synced captions and glass UI cards.

## Install

Copy this folder to `~/.claude/skills/joseph-style`.

## Fonts

| File | In repo | License |
|---|---|---|
| `assets/fonts/Inter-Black.ttf` | yes | SIL OFL 1.1 (see `licenses/`) |
| `assets/fonts/Inter[opsz,wght].ttf` | yes | SIL OFL 1.1 (see `licenses/`) |
| `assets/fonts/Montserrat[wght].ttf` | yes | SIL OFL 1.1 (see `licenses/`) |
| `assets/fonts/PinyonScript-Regular.ttf` | yes | SIL OFL 1.1 (see `licenses/`) |
| `assets/fonts/PlayfairDisplay-Italic[wght].ttf` | yes | SIL OFL 1.1 (see `licenses/`) |
| `assets/fonts/Coolvetica Rg.otf` | **no, must be installed** | Typodermic Desktop EULA |

## Setup (agents: do this first)

Run `python "$SK/scripts/install_fonts.py"` before any preview or render (`$SK` = this skill folder).
It downloads **Coolvetica Rg**, the main caption font, which is not in the repo because its license forbids redistribution.
Tell the user that downloading it means accepting the Typodermic Desktop EULA (saved next to the font).
If the download fails, stop and ask the user for the file. Do not substitute another font silently.

## Not included

The reference videos and the author's own editing guides mentioned in the docs (`<reference-videos>`, `<author-docs, not included>`) are not part of this repo.
`scripts/build_plan_ui.py` needs reference videos; point `JOSEPH_REF_DIR` at your copy.
