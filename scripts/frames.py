"""Render selected output times as a contact sheet (fast look-dev without encoding video).

Usage: python -X utf8 frames.py <root> <out.jpg> t1 t2 t3 ...
"""
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

from render import Renderer


def main():
    root, out, times = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3:]]
    r = Renderer(root)
    W, H = r.W, r.H
    tw, th = 270, 480
    sheet = Image.new("RGB", (tw * min(len(times), 8), th * ((len(times) + 7) // 8)), "black")
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(times):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", f"{root}/work/aroll.mp4", "-frames:v", "1",
                              "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True, check=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        img = r.frame(fr, t).convert("RGB").resize((tw, th))
        x, y = (i % 8) * tw, (i // 8) * th
        sheet.paste(img, (x, y))
        d.rectangle([x, y, x + 60, y + 16], fill="black")
        d.text((x + 3, y + 2), f"{t:.2f}", fill="yellow")
    sheet.save(out, quality=88)
    print(out)


if __name__ == "__main__":
    main()
