"""Joseph Style renderer: edl.json -> video frames (no audio).

Usage: python -X utf8 render.py <root> <out.mp4> [t0 t1]
Reads <root>/work/edl.json (schema: references/edl-schema.md, subset implemented below) and the cut
A-roll <root>/work/aroll.mp4, composites every frame with jfx primitives, encodes H.264 via ffmpeg.

Implemented element types:
  camera: C1 {t}, C2 {t_in,t_out}; cuts[] (output-time jump cuts) -> C3 micro zoom + optional C4 blur-in
  text:   BLOCK {lines, clear, center}, SINGLE {words:[[text,t0,t1]], y}
  graphics: badge, badge_row, title, image, video, bullets, strike, comment, world{children}
"""
import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import illus  # noqa: E402
import jfx  # noqa: E402

FPS = jfx.FPS


# ------------------------------------------------------------------ helpers
def fade_io(t, t0, out, din=None, dout=10):
    """Generic in/out progress: returns (k_in eased, opacity_out multiplier, blur_out)."""
    if out is None:
        return 1.0, 0.0
    op, bl = jfx.state_G3(t, out - dout / FPS)
    return op, bl


def rounded_mask(w, h, r):
    m = Image.new("L", (w, h))
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    return m


class VideoSrc:
    """Sequential-friendly frame reader for clips shown inside panels (loops)."""

    def __init__(self, path, size):
        self.cap = cv2.VideoCapture(str(path))
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
        self.size, self.idx, self.last = size, -1, None

    def get(self, t_local, offset=0.0, speed=1.0, rng=None):
        """Frame at clip time; optional speed factor and [a,b] loop range (to skip transitions/black frames)."""
        a, b = rng or (0.0, self.n / self.fps)
        want = int((a + ((t_local * speed + offset) % (b - a))) * self.fps) % max(self.n, 1)
        if want < self.idx or want - self.idx > 30:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, want)
            self.idx = want - 1
        while self.idx < want:
            ok, fr = self.cap.read()
            if not ok:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                self.idx = -1
                continue
            self.idx += 1
            self.last = fr
        img = cv2.cvtColor(self.last, cv2.COLOR_BGR2RGB)
        return cover(img, self.size)


def cover(img, size):
    """Resize+center-crop ndarray RGB to size (w,h)."""
    w, h = size
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    img = cv2.resize(img, (max(w, int(iw * s + 0.5)), max(h, int(ih * s + 0.5))), interpolation=cv2.INTER_AREA)
    y0, x0 = (img.shape[0] - h) // 2, (img.shape[1] - w) // 2
    return img[y0:y0 + h, x0:x0 + w]


# ------------------------------------------------------------------ renderer
class Renderer:
    def __init__(self, root, edl_path=None):
        self.root = Path(root)
        self.edl = json.loads(Path(edl_path or self.root / "work" / "edl.json").read_text(encoding="utf-8"))
        m = self.edl["meta"]
        self.W, self.H = m["size"]
        self.acc = m.get("accent", "violet")
        self.face = m.get("accent_face", "script")
        self.grade = m.get("grade", {})
        jfx.P["fonts"].update(m.get("fonts", {}))
        ts = m.get("text_style", {})
        if "max_w_fit" in ts:
            jfx.P["type_tiers"]["block_max_w_fit"] = ts["max_w_fit"]
        jfx.STYLE.update(ts)
        jfx.STYLE["px_scale"] = self.W / 720
        self.cuts = sorted(self.edl.get("cuts_out", []))
        self.videos = {}
        self.matte = Matte(self.root)
        self._grade_maps()
        self.blocks = [self._prep_block(b) for b in self.edl.get("text", []) if b["mode"] == "BLOCK"]
        self.singles = [b for b in self.edl.get("text", []) if b["mode"] == "SINGLE"]

    # ---------- grade (bright home footage -> moody studio look)
    def _grade_maps(self):
        g, W, H = self.grade, self.W, self.H
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        vig = 1 - g.get("vignette", 0.35) * (((xx / W - 0.5) * 2) ** 2 * 0.6 + ((yy / H - 0.45) * 2) ** 2 * 0.4)
        b0, b1, ba = g.get("band", [0.52, 0.86, 0.55])
        band = np.clip((yy / H - b0) / (b1 - b0), 0, 1) ** 1.2 * ba
        self.mul = (vig * (1 - band))[..., None]
        self.tint = np.array(jfx.hex2rgb(g.get("shadow_tint", "#140A2A")), np.float32)
        self.band = band[..., None]

    def apply_grade(self, fr):
        g = self.grade
        f = fr.astype(np.float32) / 255
        f = np.clip((f - 0.5) * g.get("contrast", 1.12) + 0.5, 0, 1) * g.get("exposure", 0.82)
        sat = g.get("saturation", 0.88)
        lum = f.mean(-1, keepdims=True)
        f = lum + (f - lum) * sat
        f = f * 255 * self.mul + self.tint * self.band * 0.9 + self.tint * (1 - f) * 0.25
        return np.clip(f, 0, 255).astype(np.uint8)

    # ---------- camera
    def cam_scale(self, t):
        s = 1.0
        blur = 0.0
        for c in self.edl.get("camera", []):
            if c["id"] == "C1" and t >= c["t"]:
                sc, bl = jfx.state_C1(t, c["t"])
                s *= sc
                blur = max(blur, bl)
            elif c["id"] == "C2" and t >= c["t_in"]:
                end = c.get("t_out")
                if end is None or t < end + 2:
                    s *= jfx.state_C2(t, c["t_in"], end)
        # C3 micro zoom: alternate segments between jump cuts
        seg = sum(1 for x in self.cuts if x <= t)
        if seg % 2 == 1:
            s *= 1 + self.edl["meta"].get("micro_zoom", 0.04)
        # C4 blur-in on listed cuts
        for x in self.edl.get("blur_cuts", []):
            if x <= t < x + 0.4:
                blur = max(blur, 18 * (1 - jfx.prog(t, x, jfx.P["anim"]["C4"]["dur"], "out_cubic")))
        return s, blur

    # ---------- text
    def _prep_block(self, b):
        lines = [[c if isinstance(c, dict) else tuple(c) for c in line] for line in b["lines"]]
        for line in lines:
            for i, c in enumerate(line):
                if isinstance(c, dict):
                    c["stack"] = [[tuple(w) for w in row] for row in c["stack"]]
        placed = jfx.layout_block(lines, self.W, self.H, self.face, center=tuple(b.get("center", (0.5, 0.64))))
        t0 = min(p["onset"] for p in placed)
        return {"placed": placed, "t0": t0, "clear": b["clear"], "fade": b.get("fade_out", 0)}

    @lru_cache(maxsize=512)
    def _single_img(self, text, tier):
        """Single-word captions: Coolvetica at the measured MED size (V1/V2/V3/V7 single words)."""
        px = jfx.P["block_tiers"].get(tier if tier in jfx.P["block_tiers"] else "MED") * self.W
        return jfx.text_img(text, jfx.font("block_sans", round(px * jfx.STYLE["scale"])),
                            stroke=round(jfx.STYLE.get("sans_bold", 0) * px))[0]

    def draw_text(self, can, t):
        for b in self.blocks:
            if b["t0"] - 0.2 <= t < b["clear"]:
                op = 1.0
                if b["fade"]:
                    op, _ = jfx.state_G3(t, b["clear"] - b["fade"] / FPS)
                for p in b["placed"]:
                    o, bl, dy = jfx.state_T1(t, p["onset"])
                    jfx.place(can, p["img"], p["cx"], p["cy"] + dy * self.H, o * op, bl)
        for s in self.singles:
            for text, a, z in s["words"]:
                if a <= t < z:
                    img = self._single_img(text, s.get("tier", "SINGLE"))
                    jfx.place(can, img, self.W / 2, s.get("y", 0.66) * self.H)

    # ---------- graphics
    @lru_cache(maxsize=256)
    def _badge(self, n, px, acc):
        return jfx.badge(n, px, acc)

    @lru_cache(maxsize=64)
    def _sparkle(self, px, acc):
        c = jfx.accent(acc)
        return jfx.sparkle(px, (255, 255, 255), c["glow"])

    @lru_cache(maxsize=256)
    def _text(self, text, tier, color=(255, 255, 255), max_w=0.80):
        """UI text (titles, bullets, labels): not affected by the block type scale; shrinks to fit max_w*W."""
        old = jfx.STYLE["scale"]
        jfx.STYLE["scale"] = 1.0
        try:
            img = jfx.text_img(text, jfx.tier_font(tier, self.W, self.face), color)[0]
            lim = max_w * self.W
            if img.width > lim:
                jfx.STYLE["scale"] = lim / img.width
                img = jfx.text_img(text, jfx.tier_font(tier, self.W, self.face), color)[0]
            return img
        finally:
            jfx.STYLE["scale"] = old

    @lru_cache(maxsize=256)
    def _ftext(self, text, face, px_w, weight=None, color="#FFFFFF", wrap_w=None, line_h=1.22):
        """Text with an explicit measured font spec (face key in presets.fonts, px as fraction of W).
        wrap_w (fraction of W) wraps into lines; returns one RGBA image."""
        f = jfx.font(face, round(px_w * self.W), weight)
        col = jfx.hex2rgb(color)
        words, lines, cur = text.split(), [], ""
        for w in words:
            cand = (cur + " " + w).strip()
            if wrap_w and cur and f.getlength(cand) > wrap_w * self.W:
                lines.append(cur)
                cur = w
            else:
                cur = cand
        lines.append(cur)
        if len(lines) == 1:
            return jfx.text_img(text, f, col)[0]
        imgs = [jfx.text_img(ln, f, col)[0] for ln in lines]
        lh = int(f.size * line_h)
        out = Image.new("RGBA", (max(i.width for i in imgs), imgs[0].height + lh * (len(imgs) - 1)))
        for k, im in enumerate(imgs):
            out.alpha_composite(im, (0, k * lh))
        return out

    def _spec_text(self, g, text, max_w):
        fs = g.get("font")
        if fs:
            return self._ftext(text, fs[0], fs[1], fs[2] if len(fs) > 2 else None, fs[3] if len(fs) > 3 else "#FFFFFF",
                               g.get("wrap_w"))
        return self._text(text, g.get("tier", "TITLE"), max_w=max_w)

    @lru_cache(maxsize=64)
    def _frame_deco(self, w, h, r, acc, glow=True):
        """Stroke + outer glow ring for a panel of size w,h (transparent inside)."""
        c = jfx.accent(acc)
        ring = Image.new("RGBA", (w, h))
        # V9 canvas: light pink-white inner stroke (~0.45 % W) + strong accent outer glow
        ImageDraw.Draw(ring).rounded_rectangle([0, 0, w - 1, h - 1], r, outline=c["hi"] + (240,),
                                               width=max(3, int(0.0045 * self.W)))
        if glow:
            ring = jfx.glow(ring, max(16, int(0.02 * self.W)), c["core"], 1.8)
        return ring

    @lru_cache(maxsize=64)
    def _image(self, src, w, h, r):
        img = Image.open(self.root / src).convert("RGB")
        arr = cover(np.asarray(img), (w, h))
        out = Image.fromarray(arr).convert("RGBA")
        out.putalpha(rounded_mask(w, h, r))
        return out

    def _panel(self, g, t):
        """Image or video inside a rounded glowing frame -> RGBA layer."""
        w, h = int(g["w"] * self.W), int(g["w"] * self.W / g.get("aspect", 16 / 9))
        r = int(g.get("radius", 0.022) * self.W)
        if g["type"] == "video":
            key = g["src"]
            if key not in self.videos:
                self.videos[key] = VideoSrc(self.root / g["src"], (w, h))
            arr = self.videos[key].get(t - g["t"], g.get("offset", 0), g.get("speed", 1.0), g.get("range"))
            body = Image.fromarray(arr).convert("RGBA")
            body.putalpha(rounded_mask(w, h, r))
        else:
            body = self._image(g["src"], w, h, r)
        deco = self._frame_deco(w, h, r, self.acc, g.get("glow", True))
        lay = Image.new("RGBA", deco.size)
        lay.alpha_composite(body, ((deco.width - w) // 2, (deco.height - h) // 2))
        lay.alpha_composite(deco)
        return lay

    def draw_graphic(self, can, g, t):
        if t < g["t"] - 0.05 or ("out" in g and t >= g["out"]):
            return
        W, H, typ = self.W, self.H, g["type"]
        op_out, bl_out = fade_io(t, g["t"], g.get("out"))
        if typ in illus.TYPES:
            illus.draw(self, can, g, t, op_out, bl_out)
        elif typ == "badge":
            px = int(g.get("size", 0.17) * W)
            sa, sc = jfx.state_G4(t, g["t"])
            x, y = g["pos"][0] * W, g["pos"][1] * H
            jfx.place(can, self._sparkle(int(0.07 * W), self.acc), x, y, sa * op_out)
            jfx.place(can, self._badge(g["n"], px, self.acc), x, y, min(1, sc * 1.6) * op_out, bl_out, max(sc, 0.02))
        elif typ == "badge_row":
            px = int(g.get("size", 0.11) * W)
            n = g["n"]
            for i in range(n):
                ti = g["t"] + i * jfx.P["anim"]["G5"]["stagger"] / FPS
                k = jfx.prog(t, ti, jfx.P["anim"]["G5"]["dur"] + 3, "out_cubic")
                x = (0.5 + (i - (n - 1) / 2) * g.get("pitch", 0.2)) * W
                y = (g["y"] + 0.02 * (1 - k)) * H
                jfx.place(can, self._badge(i + 1, px, self.acc), x, y, k * op_out, bl_out, 0.6 + 0.4 * k)
        elif typ == "title":
            x0, y = g["pos"][0] * W, g["pos"][1] * H
            img = self._spec_text(g, g["text"], 0.94 - g["pos"][0])
            k = jfx.prog(t, g["t"], jfx.P["anim"]["T5"]["dur"], "out_cubic")
            jfx.place(can, wipe(img, k), x0 + img.width / 2, y, op_out, bl_out)
            if g.get("sub") and g.get("sub_font"):  # sub-line tucked right under the title's baseline
                face, px, wt, col = (g["sub_font"] + [None, "#FFFFFF"])[:4]
                sub = self._ftext(g["sub"], face, px, wt, col)
                tf = jfx.font(g["font"][0], round(g["font"][1] * W), g["font"][2] if len(g["font"]) > 2 else None)
                title_base = y - img.height / 2 + 12 - tf.getbbox(g["text"])[1] + tf.getmetrics()[0]  # text_img crops to the ink top
                sub_top = title_base + g.get("sub_gap", 0.022) * W  # ink top of the sub-line
                k2 = jfx.prog(t, g["t"] + 0.2, 14, "out_cubic")
                jfx.place(can, wipe(sub, k2), x0 + sub.width / 2, sub_top - 12 + sub.height / 2, op_out, bl_out)
            elif g.get("sub"):
                sub = self._text(g["sub"], "SMALL", (217, 211, 232), max_w=0.94 - g["pos"][0])
                k2 = jfx.prog(t, g["t"] + 0.25, 14, "out_cubic")
                jfx.place(can, wipe(sub, k2), x0 + sub.width / 2, y + img.height * 0.5 + sub.height * 0.55, op_out, bl_out)
        elif typ in ("image", "video"):
            lay = self._panel(g, t)
            cx, cy = g["pos"][0] * W, g["pos"][1] * H
            if g.get("anim", "G1") == "G2":
                ax, ay = g.get("anchor", g["pos"])
                k = jfx.prog(t, g["t"], jfx.P["anim"]["G2"]["dur"], "out_expo")
                sc = 0.2 + 0.8 * k
                px, py = ax * W + (cx - ax * W) * k, ay * H + (cy - ay * H) * k
                jfx.place(can, lay, px, py, min(1, k * 2) * op_out, bl_out, sc)
            else:
                o, bl, sc, dy = jfx.state_G1(t, g["t"])
                jfx.place(can, lay, cx, cy + dy * H, o * op_out, max(bl, bl_out), sc)
        elif typ == "bullets":
            x, y, pitch = g["x"] * W, g["y"] * H, g.get("pitch", 0.055) * H
            spw, tdx = g.get("sparkle_w", 0.045), g.get("text_dx", 0.045)
            for i, (text, ti, *rest) in enumerate(g["items"]):
                color = rest[0] if rest else None
                img = self._spec_text(g, text, 0.92 - g["x"] - tdx)
                nl = max(1, round(img.height / max(1, self._spec_text(g, "Ag", 1).height)))
                yc = y + (img.height - self._spec_text(g, "Ag", 1).height) / 2 if nl > 1 else y
                if t >= ti - 0.05:
                    sp = self._sparkle(int(spw * W), color or self.acc)
                    ks = jfx.prog(t, ti, 5, "out_cubic")
                    jfx.place(can, sp, x, y, ks * op_out, 0, 0.3 + 0.7 * ks)
                    k = jfx.prog(t, ti + 0.1, jfx.P["anim"]["T5"]["dur"], "linear")
                    jfx.place(can, wipe(img, k), x + tdx * W + img.width / 2 - 12, yc, op_out, bl_out)
                    st = g.get("strike", {}).get(str(i))
                    if st is not None and t >= st:
                        kk = jfx.prog(t, st, 7, "out_cubic")
                        d = ImageDraw.Draw(can)
                        x1 = x + tdx * W
                        d.line([(x1, y + 2), (x1 + (img.width - 24) * kk, y + 2)], fill=(255, 84, 87, int(255 * op_out)), width=max(3, int(W * 0.004)))
                y += pitch + (nl - 1) * g.get("line_h", 0.0195) * H
        elif typ == "comment":
            self._comment(can, g, t, op_out)
        elif typ == "text":
            img = self._spec_text(g, g["text"], 0.9)
            o, bl, dy = jfx.state_T1(t, g["t"])
            jfx.place(can, img, g["pos"][0] * W, g["pos"][1] * H, o * op_out, max(bl, bl_out))

    def _comment(self, can, g, t, op_out):
        W, H = self.W, self.H
        w, h = int(0.78 * W), int(0.075 * H)
        o, bl, sc, dy = jfx.state_G1(t, g["t"])
        pill = Image.new("RGBA", (w, h))
        d = ImageDraw.Draw(pill)
        d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=jfx.hex2rgb("#18171C") + (235,))
        d.ellipse([w - h + 14, 14, w - 14, h - 14], fill=jfx.hex2rgb("#3B79D6") + (255,))
        d.polygon([(w - h / 2 - 9, h / 2 - 14), (w - h / 2 + 13, h / 2), (w - h / 2 - 9, h / 2 + 14)], fill=(255, 255, 255, 255))
        n = int(max(0, t - g["t_type"]) * jfx.P["anim"]["T6"]["cps"]) if t >= g["t_type"] else 0
        txt = g["text"][:n]
        f = jfx.font("sans", int(h * 0.36), 500)
        shown = txt if txt else g.get("placeholder", "Thêm bình luận...")
        col = (255, 255, 255, 255) if txt else (150, 150, 160, 255)
        d.text((int(h * 0.45), h // 2), shown, font=f, fill=col, anchor="lm")
        if txt and int(t * 2) % 2 == 0:
            tw = d.textlength(txt, font=f)
            d.line([(h * 0.45 + tw + 4, h * 0.3), (h * 0.45 + tw + 4, h * 0.7)], fill=(255, 255, 255, 255), width=3)
        jfx.place(can, pill, g["pos"][0] * W, (g["pos"][1] + dy) * H, o * op_out, max(bl, 0), sc)

    # ---------- worlds
    @lru_cache(maxsize=8)
    def _plate(self, kind):
        W, H = self.W, self.H
        if kind == "blue":
            return jfx.blue_plate(W, H)
        c = jfx.P["colors"]["step_slide"]
        top, mid, bot = (np.array(jfx.hex2rgb(c[k]), np.float32) for k in ("top", "mid", "bottom"))
        k = np.linspace(0, 1, H)[:, None, None]
        col = np.where(k < 0.5, top + (mid - top) * k * 2, mid + (bot - mid) * (k - 0.5) * 2)
        img = np.repeat(col, W, axis=1)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u = xx - yy * math.tan(math.radians(16))
        pitch = 0.22 * W
        ph = (u % pitch) / pitch - 0.5
        rays = np.exp(-(ph / 0.22) ** 2) * np.clip(1 - yy / (0.8 * H), 0, 1) ** 1.4
        img += rays[..., None] * np.array([10, 6, 22], np.float32)
        rng = np.random.default_rng(3)
        img += rng.normal(0, 3.0, (H, W, 1))
        return np.clip(img, 0, 255).astype(np.uint8)

    def world_at(self, t):
        for w in self.edl.get("graphics", []):
            if w["type"] == "world" and w["t"] <= t < w["out"]:
                return w
        return None

    def render_world(self, w, t, aroll):
        """World canvas. kind 'split' (C8): plate panel pushes down from the top, speaker translates down beneath it.
        kind 'cardcam' (C11): the speaker shrinks into a rounded card at the bottom, head breaking out of its top edge."""
        kind = w.get("kind", "violet")
        if kind == "cardcam":
            return self._cardcam(w, t, aroll)
        if kind != "split":
            can = Image.fromarray(self._plate(kind)).convert("RGBA")
            for g in w.get("children", []):
                self.draw_graphic(can, g, t)
            return np.asarray(can.convert("RGB"))
        W, H = self.W, self.H
        k = jfx.prog(t, w["t"], 40, "inout_cubic") * (1 - jfx.prog(t, w["out"] - 26 / FPS, 26, "inout_cubic"))
        d = int(0.5 * H * k)
        panel = Image.fromarray(self._plate(w.get("plate", "blue"))).convert("RGBA")
        for g in w.get("children", []):
            self.draw_graphic(panel, g, t)
        speaker = self.speaker(aroll, t, graphics=False)
        out = np.empty_like(speaker)
        out[d:] = speaker[:H - d]
        if d:
            out[:d] = np.asarray(panel.convert("RGB"))[H // 2 - d:H // 2]
            c = jfx.accent(self.acc)["hi"]
            out[max(0, d - 2):d + 2] = c
        return out

    def speaker(self, aroll, t, graphics=True):
        s, blur = self.cam_scale(t)
        rot = 0.0
        for x in self.edl.get("reentry", []):  # C7: speaker returns from a world at 1.14x, -4 deg, settling in 8 f
            if x <= t < x + 0.5:
                k = jfx.prog(t, x, 8, "out_cubic")
                s, rot, blur = s * (1.14 - 0.14 * k), -4 * (1 - k), max(blur, 14 * (1 - k))
        fr = jfx.camera(self.apply_grade(aroll), s, rot, blur, center=(0.5, 0.36))
        if not graphics:
            return fr
        behind = [g for g in self.edl.get("graphics", []) if g["type"] == "marquee" and g["t"] - 0.05 <= t < g["out"]]
        if behind:  # G7: tiles scroll on the wall, the person (matte) stays in front of them
            wall = Image.fromarray(fr).convert("RGBA")
            for g in behind:
                self._marquee(wall, g, t)
            m = jfx.camera((self.matte.get(aroll, t, (self.W, self.H)) * 255).astype(np.uint8)[..., None].repeat(3, 2),
                           s, rot, blur, center=(0.5, 0.36))[..., :1].astype(np.float32) / 255
            fr = (np.asarray(wall.convert("RGB"), np.float32) * (1 - m) + fr * m).astype(np.uint8)
        can = Image.fromarray(fr).convert("RGBA")
        for g in self.edl.get("graphics", []):
            if g["type"] not in ("world", "marquee"):
                self.draw_graphic(can, g, t)
        return np.asarray(can.convert("RGB"))

    def _marquee(self, can, g, t):
        """G7 behind-head marquee: a row of glowing image tiles drifting right-to-left across the wall.
        Fields: assets [paths], y (centre, fraction of H, default 0.2), size (tile width, fraction of W, default 0.3),
        aspect (w/h, default 1), gap (fraction of W), speed (fraction of W per s)."""
        W, H = self.W, self.H
        tw = int(g.get("size", 0.3) * W)
        pitch = tw + int(g.get("gap", 0.04) * W)
        tiles = [self._panel({"type": "image", "src": a, "w": g.get("size", 0.3), "aspect": g.get("aspect", 1.0),
                              "radius": 0.03}, t) for a in g["assets"]]
        x = W * 0.08 - (t - g["t"]) * g.get("speed", 0.12) * W
        op_out, bl_out = fade_io(t, g["t"], g.get("out"))
        k = jfx.prog(t, g["t"], 8, "out_cubic")
        row = Image.new("RGBA", (W, tiles[0].height))
        n0 = int(math.floor(-x / pitch)) - 1
        for i in range(n0, n0 + W // pitch + 3):
            tile = tiles[i % len(tiles)]
            xi = int(x + i * pitch - (tile.width - tw) / 2)
            if -tile.width < xi < W:
                row.alpha_composite(tile, (xi, 0))
        jfx.place(can, row, W / 2, g.get("y", 0.2) * H, k * op_out, max(10 * (1 - k), bl_out))

    def _cardcam(self, w, t, aroll):
        W, H = self.W, self.H
        x0, y0, x1, y1 = w.get("card", [0.08, 0.56, 0.92, 0.95])
        cut = w.get("cut", 0.42)  # source-frame row (fraction of H) that lands on the card's top edge
        k = jfx.prog(t, w["t"], 26, "inout_cubic") * (1 - jfx.prog(t, w["out"] - 22 / FPS, 22, "inout_cubic"))
        kp = jfx.prog(t, w["t"] + 0.6, 8, "out_cubic")  # stays on while the card grows back: the head ends up inside it
        s = 1 + ((x1 - x0) - 1) * k
        ox, oy = x0 * W * k, (y0 - (x1 - x0) * cut) * H * k
        cx0, cy0, cx1, cy1 = x0 * W * k, y0 * H * k, W + (x1 * W - W) * k, H + (y1 * H - H) * k
        rad = int(0.045 * W * k)
        bg = Image.fromarray(self._plate(w.get("plate", "blue"))).convert("RGBA")
        for g in w.get("children", []):
            self.draw_graphic(bg, g, t)
        out = np.asarray(bg.convert("RGB")).copy()
        sw, sh = max(2, int(W * s)), max(2, int(H * s))
        content = np.zeros_like(out)
        paste(content, cv2.resize(self.speaker(aroll, t, graphics=False), (sw, sh), interpolation=cv2.INTER_AREA), ox, oy)
        mask = Image.new("L", (W, H))
        ImageDraw.Draw(mask).rounded_rectangle([cx0, cy0, cx1 - 1, cy1 - 1], rad, fill=255)
        m = (np.asarray(mask, np.float32) / 255)[..., None]
        out = (out * (1 - m) + content * m).astype(np.uint8)
        if k > 0.02:
            ring = Image.fromarray(out).convert("RGBA")
            lay = Image.new("RGBA", (W, H))
            ImageDraw.Draw(lay).rounded_rectangle([cx0, cy0, cx1 - 1, cy1 - 1], rad, outline=jfx.accent(self.acc)["hi"] + (int(230 * k),),
                                                  width=max(2, int(0.004 * W)))
            ring.alpha_composite(lay)
            out = np.asarray(ring.convert("RGB")).copy()
        if kp > 0:
            mt = np.zeros((H, W), np.float32)
            paste(mt, cv2.resize(self.matte.get(aroll, t, (W, H)), (sw, sh)), ox, oy)
            region = np.zeros((H, W), np.float32)
            region[: int(cy1), int(cx0): int(cx1)] = 1
            a = (mt * region * kp)[..., None]
            out = (out * (1 - a) + content * a).astype(np.uint8)
        return out

    @staticmethod
    def hblur(arr, px, vertical=False):
        px = int(px)
        if px < 2:
            return arr
        k = np.ones((px, 1) if vertical else (1, px), np.float32) / px
        return cv2.filter2D(arr, -1, k)

    def world_frame(self, w, aroll, t):
        """World + its enter (blur | whip | slide_up) and exit (defocus | slide_up) transitions."""
        W, H = self.W, self.H
        enter, leave = w.get("enter", "blur"), w.get("exit", "defocus")
        if w.get("kind") in ("split", "cardcam"):  # C8 / C11 animate themselves
            enter, leave = "self", "self"
        k_in = jfx.prog(t, w["t"], 17 if enter == "whip" else 20, "inout_cubic" if enter == "whip" else "out_cubic")
        k_out = jfx.prog(t, w["out"] - 22 / FPS, 22, "in_cubic") if leave == "slide_up" else 0.0
        need_speaker = (enter in ("whip", "slide_up") and k_in < 1) or k_out > 0
        sp = self.speaker(aroll, t) if need_speaker else None
        prev = next((p for p in self.edl.get("graphics", []) if p["type"] == "world" and abs(p["out"] - w["t"]) < 0.05), None)
        if prev is not None and enter in ("whip", "slide_up") and k_in < 1:  # world -> world: the old world leaves, not the speaker
            sp = self.render_world(prev, prev["out"] - 1 / FPS, aroll)
        arr = self.render_world(w, t, aroll)
        if enter == "blur":
            arr = jfx.camera(arr, 1, 0, 18 * (1 - jfx.prog(t, w["t"], jfx.P["anim"]["C4"]["dur"], "out_cubic")))
        elif enter in ("whip", "slide_up") and k_in < 1:
            mb = math.sin(math.pi * k_in) * 0.09 * W
            if enter == "whip":
                dx = int(W * (1 - k_in))
                out = np.empty_like(arr)
                out[:, :dx] = sp[:, W - dx:]
                out[:, dx:] = arr[:, :W - dx]
                arr = self.hblur(out, mb)
            else:
                dy = int(H * (1 - k_in))
                out = sp.copy()
                out[dy:] = self.hblur(arr[:H - dy], mb * 0.6, vertical=True)
                arr = out
        if leave == "defocus":
            c6 = jfx.P["anim"]["C6"]
            k6 = jfx.prog(t, w["out"] - c6["dur"] / FPS, c6["dur"], "in_cubic")
            if k6 > 0:
                arr = jfx.camera(arr, 1 + (c6["scale1"] - 1) * k6, 0, c6["blur1"] * k6)
                arr = (arr * (1 - (1 - c6["dim1"]) * k6)).astype(np.uint8)
        elif k_out > 0:
            dy = int(H * k_out)
            out = sp.copy()
            out[:H - dy] = self.hblur(arr[dy:], math.sin(math.pi * min(1, k_out * 1.2)) * 0.06 * W, vertical=True)
            arr = out
        return arr

    # ---------- frame
    def frame(self, aroll, t):
        w = self.world_at(t)
        arr = self.world_frame(w, aroll, t) if w is not None else self.speaker(aroll, t)
        can = Image.fromarray(arr).convert("RGBA")
        self.draw_text(can, t)
        return can


def paste(dst, src, ox, oy):
    """Copy src into dst at integer offset (ox, oy), clipped to dst."""
    ox, oy = int(round(ox)), int(round(oy))
    H, W = dst.shape[:2]
    h, w = src.shape[:2]
    xa, ya, xb, yb = max(0, ox), max(0, oy), min(W, ox + w), min(H, oy + h)
    if xa < xb and ya < yb:
        dst[ya:yb, xa:xb] = src[ya - oy:yb - oy, xa - ox:xb - ox]


class Matte:
    """Per-frame person matte (rembg isnet-general-use at 540x960), cached as work/matte/<frame>.png."""

    def __init__(self, root):
        self.dir = Path(root) / "work" / "matte"
        self.sess = None

    def get(self, raw, t, size):
        i = int(round(t * FPS))
        p = next((self.dir / f"{j:06d}.png" for j in (i, i - 1, i + 1) if (self.dir / f"{j:06d}.png").exists()),
                 self.dir / f"{i:06d}.png")  # matte.py writes every 2nd frame
        if p.exists():
            m = Image.open(p).convert("L")
        else:
            from rembg import new_session, remove
            if self.sess is None:
                self.sess = new_session("isnet-general-use")
            self.dir.mkdir(parents=True, exist_ok=True)
            m = remove(Image.fromarray(raw).resize((540, 960), Image.BILINEAR), session=self.sess, only_mask=True).convert("L")
            m.save(p)
        return np.asarray(m.resize(size, Image.BILINEAR), np.float32) / 255


def wipe(img, k, feather=0.15):
    """Soft left-to-right reveal (T5)."""
    if k >= 1:
        return img
    w = img.width
    x = np.arange(w, dtype=np.float32) / w
    edge = k * (1 + feather)
    m = np.clip((edge - x) / feather, 0, 1)
    a = np.asarray(img.getchannel("A")).astype(np.float32) * m[None, :]
    out = img.copy()
    out.putalpha(Image.fromarray(a.astype(np.uint8)))
    return out


def main():
    """render.py <root> <out.mp4|out.png> [t0 [t1]] [--edl path]. A .png out renders the single frame at t0."""
    args = sys.argv[1:]
    edl_path = None
    if "--edl" in args:
        i = args.index("--edl")
        edl_path = args[i + 1]
        del args[i:i + 2]
    root, out = args[0], args[1]
    r = Renderer(root, edl_path)
    W, H = r.W, r.H
    aroll = Path(root) / "work" / "aroll.mp4"
    t0 = float(args[2]) if len(args) > 2 else 0.0
    if out.lower().endswith(".png"):
        buf = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", str(aroll), "-frames:v", "1",
                              "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True, check=True).stdout
        r.frame(np.frombuffer(buf, np.uint8).reshape(H, W, 3), t0).convert("RGB").save(out)
        print("done", out)
        return
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(aroll)],
                               capture_output=True, text=True).stdout)
    t1 = float(args[3]) if len(args) > 3 else dur
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", str(aroll), "-t", f"{t1 - t0:.3f}",
                            "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                            "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    n = int(round((t1 - t0) * FPS))
    for i in range(n):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        t = t0 + i / FPS
        enc.stdin.write(np.asarray(r.frame(fr, t).convert("RGB")).tobytes())
        if i % 15 == 0:
            print(f"PROGRESS {i} {n}  ({t:7.2f}s / {t1:.2f})", flush=True)
    enc.stdin.close()
    enc.wait()
    dec.kill()
    print("done", out)


if __name__ == "__main__":
    main()
