"""Precompute the per-frame person matte used by cardcam worlds (head breaking out of the speaker card).

Usage: python -X utf8 matte.py <root> <t0> <t1> [<t0> <t1> ...]
Writes <root>/work/matte/<frame>.png at the A-roll's full size for every missing frame in the ranges.

Quality chain (hair and edges):
  1. model: BiRefNet-portrait (best on hair) through onnxruntime with the memory arena off; if the machine cannot
     allocate it, fall back to rembg isnet-general-use. work/matte/model.txt records which one made the cache, and a
     cache made by the fallback is rebuilt as soon as BiRefNet loads.
  2. keep only the largest connected region (drops shelf objects the model grabbed next to the hair).
  3. guided filter on the full-resolution frame (snaps the edge to real hair strands), then a slight choke against halos.
One process at a time: the models need several hundred MB to a few GB.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

FPS = 30
STEP = 2  # matte every 2nd frame; render.py's Matte uses the nearest one (the head barely moves in 1/30 s), halves CPU time
MODELS = ["birefnet-portrait", "isnet-general-use"]


def free_commit_gb():
    import ctypes

    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [
            (n, ctypes.c_ulonglong) for n in ("ullTotalPhys", "ullAvailPhys", "ullTotalPageFile", "ullAvailPageFile",
                                              "ullTotalVirtual", "ullAvailVirtual", "ullAvailExtendedVirtual")]
    m = MS()
    m.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPageFile / 2 ** 30


NEED_GB = {"birefnet-portrait": 4.0, "isnet-general-use": 0.8}


class Segmenter:
    def __init__(self, tries=6):
        import gc
        import time
        self.name, self.sess = None, None
        for attempt in range(tries):
            for name in MODELS:
                if free_commit_gb() < NEED_GB[name]:  # trying a model that cannot fit only fragments memory for the next one
                    continue
                try:
                    self._load(name)
                    self.predict(np.zeros((64, 64, 3), np.uint8))  # the big buffers are allocated on the first run
                    self.name = name
                    return
                except Exception as e:  # noqa: BLE001  (out of memory -> try the next model)
                    print(f"{name} unavailable: {str(e)[-120:]}", flush=True)
                    self.sess = None
                    gc.collect()
            print(f"waiting for memory ({free_commit_gb():.1f} GB free)", flush=True)
            time.sleep(15)
        raise RuntimeError("no segmentation model could be loaded: close heavy apps (browsers) and retry")

    def _load(self, name):
        if name.startswith("birefnet"):
            import onnxruntime as ort
            so = ort.SessionOptions()
            so.enable_cpu_mem_arena = False
            so.enable_mem_pattern = False
            self.sess = ("ort", ort.InferenceSession(os.path.expanduser(f"~/.u2net/{name}.onnx"), so, providers=["CPUExecutionProvider"]))
        else:
            from rembg import new_session
            self.sess = ("rembg", new_session(name))

    def predict(self, rgb):
        kind, s = self.sess
        h, w = rgb.shape[:2]
        if kind == "rembg":
            from rembg import remove
            return np.asarray(remove(Image.fromarray(rgb), session=s, only_mask=True).convert("L"), np.float32) / 255
        x = cv2.resize(rgb, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
        y = s.run(None, {s.get_inputs()[0].name: x})[0][0, 0]
        return cv2.resize(1 / (1 + np.exp(-y)), (w, h), interpolation=cv2.INTER_LINEAR)


def refine(rgb, a):
    """Largest region only, guided-filter edges on the full-res frame, slight choke."""
    n, lab, stats, _ = cv2.connectedComponentsWithStats((a > 0.5).astype(np.uint8), 8)
    if n > 2:
        keep = (lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
        keep = cv2.dilate(keep, np.ones((25, 25), np.uint8))  # keep the soft hair fringe around the body
        a = a * keep
    g = cv2.ximgproc.guidedFilter(rgb.astype(np.float32) / 255, a.astype(np.float32), 6, 1e-3)
    return np.clip((g - 0.06) / 0.9, 0, 1)


def main():
    root = Path(sys.argv[1])
    spans = [(float(a), float(b)) for a, b in zip(sys.argv[2::2], sys.argv[3::2])]
    out = root / "work" / "matte"
    out.mkdir(parents=True, exist_ok=True)
    seg = None
    tag = out / "model.txt"
    for t0, t1 in spans:
        idx = [i for i in range(int(t0 * FPS), int(np.ceil(t1 * FPS)) + 1) if i % STEP == 0]
        made_by = tag.read_text().strip() if tag.exists() else ""
        if made_by != MODELS[0] and seg is None:  # a fallback cache: try to upgrade it
            seg = Segmenter()
            if seg.name != made_by:
                shutil.rmtree(out)
                out.mkdir(parents=True)
                tag.write_text(seg.name)
        todo = [i for i in idx if not (out / f"{i:06d}.png").exists()]
        if not todo:
            continue
        seg = seg or Segmenter()
        tag.write_text(seg.name)
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                                str(root / "work" / "aroll.mp4")], capture_output=True, text=True).stdout.split()[0]
        w, h = map(int, probe.split(","))
        n = todo[-1] - todo[0] + 1
        # stream frame by frame: decoding the whole span into RAM next to BiRefNet ran the machine out of memory
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{todo[0] / FPS:.4f}", "-i", str(root / "work" / "aroll.mp4"),
                                "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        want = set(todo)  # only every STEP-th frame
        for k in range(n):
            buf = dec.stdout.read(w * h * 3)
            if len(buf) < w * h * 3:
                break
            i = todo[0] + k
            if i in want:
                fr = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
                try:
                    a = seg.predict(fr)
                except Exception as e:  # noqa: BLE001  out of memory mid-run -> drop to the light model
                    print(f"{seg.name} failed ({str(e)[-80:]}), switching to {MODELS[-1]}", flush=True)
                    seg.sess = None
                    seg._load(MODELS[-1])
                    seg.name = MODELS[-1]
                    tag.write_text(seg.name)
                    a = seg.predict(fr)
                Image.fromarray((refine(fr, a) * 255).astype(np.uint8)).save(out / f"{i:06d}.png")
            if k % 5 == 0:
                print(f"PROGRESS {k} {n}", flush=True)
        dec.kill()
    print("done", seg.name if seg else "cached")


if __name__ == "__main__":
    main()
