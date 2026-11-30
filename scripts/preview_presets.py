"""Render a Joseph Style preset test sheet over a real background frame.

Usage: python -X utf8 preview_presets.py <video.mp4> <bg_time_s> <out.png> [ref_time_s]
Shows: hook settle + mixed block build (T1), badge birth (G4), glass card (G1),
single-word caption, blue plate. If ref_time_s is given, the original frame at that
time is placed first for side-by-side fidelity checking.
"""
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

import jfx


def grab(video, t, W=720, H=1280):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1",
                          "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3)


def main():
    video, bg_t, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    ref_t = float(sys.argv[4]) if len(sys.argv) > 4 else None
    bg = grab(video, bg_t)
    H, W = bg.shape[:2]
    # V1 hook lockup: "AI [is completely / going to]" / "replace video Editors"
    lines = [[("AI", "HERO", 0.03),
              {"stack": [[("is", "SMALL", 0.40), ("completely", "ACCENT", 1.03)],
                         [("going", "SMALL", 0.60), ("to", "SMALL", 0.70)]]}],
             [("replace", "BIG", 1.55), ("video", "SMALL", 2.40), ("Editors", "ACCENT", 2.80)]]
    block = jfx.layout_block(lines, W, H, "script", center=(0.50, 0.565))
    frames = []
    for t in (0.05, 0.5, 1.2, 3.0):
        s, b = jfx.state_C1(t)
        cam = Image.fromarray(jfx.camera(bg, s, 0, b)).convert("RGBA")
        frames.append((f"C1+T1 t={t}", jfx.draw_block(cam, block, t)))
    cam = Image.fromarray(bg).convert("RGBA")
    bdg = jfx.badge(1, int(0.18 * W), "cyan")
    spk = jfx.sparkle(int(0.06 * W), (255, 255, 255), (100, 210, 230))
    for t in (0.03, 0.2, 0.45):
        c = cam.copy()
        sa, sc = jfx.state_G4(t, 0.0)
        jfx.place(c, spk, 0.21 * W, 0.58 * H, sa)
        jfx.place(c, bdg, 0.21 * W, 0.58 * H, min(1, sc * 1.5), 0, sc)
        title, _ = jfx.text_img("Buy a Course", jfx.tier_font("TITLE", W))
        jfx.place(c, title, 0.36 * W + title.width / 2, 0.58 * H, jfx.prog(t, 0.2, 12, "out_cubic"))
        frames.append((f"G4 badge t={t}", c))
    card = jfx.glass_card(int(0.66 * W), int(0.20 * H), "cyan")
    for t in (0.1, 0.3):
        c = cam.copy()
        op, bl, scl, dy = jfx.state_G1(t, 0.0)
        jfx.place(c, card, 0.5 * W, (0.66 + dy) * H, op, bl, scl)
        frames.append((f"G1 card t={t}", c))
    c = cam.copy()
    word, _ = jfx.text_img("wasted", jfx.tier_font("SINGLE", W))
    jfx.place(c, word, 0.5 * W, 0.575 * H)
    frames.append(("T3 single", c))
    vi = jfx.layout_block([[("Đừng", "ACCENT", 0), {"stack": [[("chỉnh", "SMALL", 0)], [("sửa", "SMALL", 0)]]}, ("chậm", "BIG", 0)],
                            [("thêm", "SMALL", 0), ("nữa", "BIG", 0)]], W, H, "script")
    frames.append(("VI block", jfx.draw_block(cam.copy(), vi, 1.0)))
    frames.append(("W-B blue plate", Image.fromarray(jfx.blue_plate(W, H)).convert("RGBA")))
    if ref_t is not None:
        frames.insert(0, (f"REF t={ref_t}", Image.fromarray(grab(video, ref_t)).convert("RGBA")))
    tw, th, cols = 240, 427, 4
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), "black")
    d = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(frames):
        x, y = (i % cols) * tw, (i // cols) * th
        sheet.paste(im.convert("RGB").resize((tw, th)), (x, y))
        d.rectangle([x, y, x + tw, y + 18], fill="black")
        d.text((x + 4, y + 3), label, fill="yellow")
    sheet.save(out, quality=90)
    print(out)


if __name__ == "__main__":
    main()
