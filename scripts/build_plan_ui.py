"""Build the interactive edit-plan page (assets/plan_ui_template.html) with embedded thumbnails/font/still.

Usage: python -X utf8 build_plan_ui.py <root> <speaker_time_s> <out.html>
Thumbnails come from the Joseph reference videos (frame-type examples). The page stores choices in the
artifact `db` (plan/meta + beats/*); Claude seeds beats with ArtifactData after publishing and reads them back.
"""
import base64
import json
import os
import subprocess
import sys
from pathlib import Path

SK = Path(__file__).resolve().parent.parent
REF = Path(os.environ.get("JOSEPH_REF_DIR", "reference-videos"))
# frame type -> (reference video, time) used as the visual example in the picker
THUMBS = {"block": (1, 3.0), "single": (3, 12.95), "badge": (7, 5.5), "badge_row": (2, 1.9), "chest_card": (1, 21.6),
          "demo_panel": (8, 9.0), "step_slide": (9, 17.6), "blue_world": (6, 30.0), "split": (4, 22.5),
          "shrink_card": (6, 14.2), "marquee": (1, 1.5), "gauge": (3, 18.6), "chart": (2, 23.2), "toast": (6, 1.7),
          "contrast": (7, 23.0), "thumb_wall": (7, 10.3), "claude_ui": (5, 22.2), "comment": (6, 67.6), "inset": (7, 36.5)}


def jpg(video, t, w, h, q=6):
    return subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(video), "-frames:v", "1", "-vf", f"scale={w}:{h}",
                           "-q:v", str(q), "-f", "image2", "-c:v", "mjpeg", "-"], capture_output=True, check=True).stdout


def main():
    root, t, out = Path(sys.argv[1]), float(sys.argv[2]), Path(sys.argv[3])
    thumbs = {k: base64.b64encode(jpg(REF / f"{v}.mp4", s, 150, 267)).decode() for k, (v, s) in THUMBS.items()}
    speaker = base64.b64encode(jpg(root / "work" / "aroll.mp4", t, 360, 640, 5)).decode()
    font = base64.b64encode((SK / "assets" / "fonts" / "Coolvetica Rg.otf").read_bytes()).decode()
    html = (SK / "assets" / "plan_ui_template.html").read_text(encoding="utf-8")
    html = html.replace("{{THUMBS_JSON}}", json.dumps(thumbs)).replace("{{SPEAKER}}", speaker).replace("{{COOLVETICA}}", font)
    out.write_text(html, encoding="utf-8")
    print(out, round(len(html) / 1024), "KB")


if __name__ == "__main__":
    main()
