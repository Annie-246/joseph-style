"""Extract analysis data from reference videos (used to build/extend the Joseph Style skill).
Usage: python -X utf8 -I analyze_reference.py <video_dir> <out_dir> [ids...]   (videos named <id>.mp4)
Per video: 4fps frames, 2fps contact sheets (12 tiles = 6 s), scdet cuts, motion energy, word transcript.
For audio stems run: python -m demucs --two-stems=vocals -n htdemucs -o <out> <wav files>
"""
import json, os, subprocess, sys, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont

VID, OUT = sys.argv[1], sys.argv[2]
IDS = sys.argv[3:] or [str(i) for i in range(1, 10)]
FONT = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")


def frames(vid, d, fps=4):
    os.makedirs(d, exist_ok=True)
    if not glob.glob(f"{d}/f_*.jpg"):
        run(["ffmpeg", "-v", "error", "-i", vid, "-vf", f"fps={fps},scale=360:640", "-q:v", "4", f"{d}/f_%05d.jpg"])
    return sorted(glob.glob(f"{d}/f_*.jpg"))


def sheets(files, d, step=2, cols=4, rows=3, fps=4):
    # every `step` frames of the 4fps stream -> 2fps sheets; 12 tiles = 6 s per sheet
    pick = files[::step]
    tw, th = 240, 427
    per = cols * rows
    out = []
    for s in range(0, len(pick), per):
        sheet = Image.new("RGB", (cols * tw, rows * th), "black")
        dr = ImageDraw.Draw(sheet)
        for k, f in enumerate(pick[s:s + per]):
            idx = files.index(f)
            t = idx / fps
            im = Image.open(f).resize((tw, th))
            x, y = (k % cols) * tw, (k // cols) * th
            sheet.paste(im, (x, y))
            dr.rectangle([x, y, x + 70, y + 24], fill="black")
            dr.text((x + 4, y + 2), f"{t:5.2f}", fill="yellow", font=FONT)
        p = f"{d}/sheet_{s // per:02d}.jpg"
        sheet.save(p, quality=82)
        out.append(p)
    return out


def cuts(vid):
    r = run(["ffmpeg", "-i", vid, "-vf", "scale=180:320,scdet=threshold=8", "-f", "null", "-"])
    res = []
    for line in r.stderr.splitlines():
        if "lavfi.scd.time" in line:
            parts = dict(p.split(": ") for p in line.split("] ")[-1].split(", ") if ": " in p)
            res.append((round(float(parts["lavfi.scd.time"]), 3), round(float(parts["lavfi.scd.score"]), 1)))
    return res


def motion(files):
    # mean abs diff between consecutive 4fps frames, downscaled
    prev, out = None, []
    for f in files:
        a = np.asarray(Image.open(f).convert("L").resize((90, 160)), dtype=np.float32)
        out.append(0.0 if prev is None else float(np.abs(a - prev).mean()))
        prev = a
    return [round(x, 1) for x in out]


def transcribe(vid, model):
    segs, info = model.transcribe(vid, word_timestamps=True, vad_filter=False)
    words = []
    for s in segs:
        for w in s.words:
            words.append([round(w.start, 2), round(w.end, 2), w.word.strip()])
    return info.language, words


def main():
    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8")
    for i in IDS:
        vid = f"{VID}/{i}.mp4"
        d = f"{OUT}/v{i}"
        fr = frames(vid, f"{d}/frames")
        sh = sheets(fr, d)
        lang, words = transcribe(vid, model)
        data = {"video": vid, "lang": lang, "cuts": cuts(vid), "motion_4fps": motion(fr),
                "words": words, "sheets": sh}
        json.dump(data, open(f"{d}/data.json", "w", encoding="utf-8"), ensure_ascii=False)
        txt = " ".join(f"[{w[0]:.2f}]{w[2]}" for w in words)
        open(f"{d}/transcript.txt", "w", encoding="utf-8").write(txt)
        print(i, lang, len(words), "words", len(data["cuts"]), "cuts", len(sh), "sheets", flush=True)


main()
