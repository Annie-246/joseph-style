"""Joseph Style core FX library (PIL + numpy + cv2).

Primitives that reproduce the signature look measured from the 9 references:
easing, preset-driven animation states, mixed 3-tier text blocks, diamond badges,
sparkles, glass cards, the blue light-ray plate and digital camera moves.
Preset values come from ../assets/presets.json (ids match references/animation-library.md).
"""
import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SK = Path(__file__).resolve().parent.parent
P = json.loads((SK / "assets" / "presets.json").read_text(encoding="utf-8"))
FPS = P["fps"]

# ---------------------------------------------------------------- easing
EASE = {
    "linear": lambda t: t,
    "out_cubic": lambda t: 1 - (1 - t) ** 3,
    "out_quart": lambda t: 1 - (1 - t) ** 4,
    "out_expo": lambda t: 1.0 if t >= 1 else 1 - 2 ** (-10 * t),
    "in_cubic": lambda t: t ** 3,
    "in_expo": lambda t: 0.0 if t <= 0 else 2 ** (10 * t - 10),
    "inout_cubic": lambda t: 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2,
    "out_back": lambda t: 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2,
    "out_sine": lambda t: math.sin(t * math.pi / 2),
    "out_quad": lambda t: 1 - (1 - t) ** 2,
}


def prog(t, t0, dur_f, ease="linear"):
    """Eased progress 0..1 of an animation starting at t0 (s) lasting dur_f frames."""
    if dur_f <= 0:
        return 1.0 if t >= t0 else 0.0
    x = min(1.0, max(0.0, (t - t0) * FPS / dur_f))
    return EASE[ease](x)


def lerp(a, b, k):
    return a + (b - a) * k


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def accent(name):
    return {k: hex2rgb(v) for k, v in P["accents"][name].items()}


# ---------------------------------------------------------------- animation states
def state_T1(t, onset):
    """Word blur-reveal -> (opacity, blur_px, dy_frac_h)."""
    a = P["anim"]["T1"]
    k = prog(t, onset + a["lead"] / FPS, a["dur"], a["ease"])
    return k, a["blur"] * STYLE.get("px_scale", 1.0) * (1 - k), a["rise_h"] * (1 - k)


def state_G1(t, t0):
    """Card blur-in -> (opacity, blur, scale, dy_frac_h)."""
    a = P["anim"]["G1"]
    k = prog(t, t0, a["dur"], a["ease"])
    return k, a["blur"] * (1 - k), lerp(a["scale0"], 1, k), a["rise_h"] * (1 - k)


def state_G3(t, t0):
    """Group fade-out -> (opacity, blur)."""
    a = P["anim"]["G3"]
    k = prog(t, t0, a["dur"], a["ease"])
    return 1 - k, a["blur"] * k


def state_G4(t, t0):
    """Badge birth -> (sparkle_alpha, badge_scale)."""
    a = P["anim"]["G4"]
    sp = a["sparkle"] / FPS
    spark = 1.0 if t0 <= t < t0 + sp else max(0.0, 1 - prog(t, t0 + sp, 4))
    return (spark if t >= t0 else 0.0), prog(t, t0 + sp, a["dur"], a["ease"])


def state_C1(t, t_start=0.0):
    """Hook settle -> (scale, blur)."""
    a = P["anim"]["C1"]
    k = prog(t, t_start, a["dur"], a["ease"])
    kb = prog(t, t_start, a["blur_dur"], "linear")
    return lerp(a["scale0"], 1.0, k), a["blur0"] * (1 - kb)


def state_C2(t, t_in, t_out=None):
    """Section push-in / release -> scale."""
    a = P["anim"]["C2"]
    s = lerp(1.0, a["scale"], prog(t, t_in, a["in_dur"], a["in_ease"]))
    if t_out is not None and t >= t_out:
        s = lerp(a["scale"], 1.0, prog(t, t_out, a["out_dur"], a["out_ease"]))
    return s


# ---------------------------------------------------------------- image ops
def blur(img, px):
    """Gaussian blur an RGBA PIL image (premultiplied to avoid dark fringes)."""
    if px < 0.3:
        return img
    a = np.asarray(img).astype(np.float32) / 255
    rgb, al = a[..., :3] * a[..., 3:], a[..., 3:]
    k = int(px * 3) | 1
    rgb = cv2.GaussianBlur(rgb, (k, k), px)
    al = cv2.GaussianBlur(al, (k, k), px)[..., None]
    out = np.concatenate([rgb / np.maximum(al, 1e-4), al], -1)
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")


def pad(img, px):
    """Add transparent margin so blur/glow is not clipped."""
    w, h = img.size
    out = Image.new("RGBA", (w + 2 * px, h + 2 * px))
    out.paste(img, (px, px))
    return out


def place(canvas, layer, cx, cy, opacity=1.0, blur_px=0.0, scale=1.0, rot=0.0):
    """Alpha-composite `layer` centred at (cx, cy) px with FX. canvas: RGBA."""
    if opacity <= 0.004 or scale <= 0.01:
        return canvas
    lay = layer
    if blur_px > 0.3:
        lay = blur(pad(lay, int(blur_px * 3)), blur_px)
    if abs(scale - 1) > 1e-3:
        lay = lay.resize((max(1, int(lay.width * scale)), max(1, int(lay.height * scale))), Image.LANCZOS)
    if abs(rot) > 0.01:
        lay = lay.rotate(rot, Image.BICUBIC, expand=True)
    if opacity < 1:
        a = lay.getchannel("A").point(lambda v: int(v * opacity))
        lay = lay.copy()
        lay.putalpha(a)
    canvas.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))
    return canvas


def glow(img, px, color, strength=1.0):
    """Coloured outer glow under an RGBA shape."""
    base = pad(img, px * 3)
    a = np.asarray(base.getchannel("A")).astype(np.float32)
    k = int(px * 3) | 1
    g = cv2.GaussianBlur(a, (k, k), px) * strength
    col = Image.new("RGBA", base.size, color + (0,))
    col.putalpha(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)))
    col.alpha_composite(base)
    return col


def camera(frame, scale=1.0, rot=0.0, blur_px=0.0, center=(0.5, 0.515)):
    """Digital zoom/rotate around center (fractions) on an RGB ndarray, plus optional blur."""
    h, w = frame.shape[:2]
    if abs(scale - 1) > 1e-4 or abs(rot) > 1e-3:
        M = cv2.getRotationMatrix2D((center[0] * w, center[1] * h), rot, scale)
        frame = cv2.warpAffine(frame, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if blur_px > 0.3:
        k = int(blur_px * 3) | 1
        frame = cv2.GaussianBlur(frame, (k, k), blur_px)
    return frame


# ---------------------------------------------------------------- fonts & text
@lru_cache(maxsize=64)
def font(face, px, weight=None):
    path = SK / "assets" / "fonts" / P["fonts"][face]
    f = ImageFont.truetype(str(path), int(px))
    if weight is not None:
        try:
            axes = f.get_variation_axes()
            vals = []
            for ax in axes:
                name = ax.get("name", b"")
                name = name.decode() if isinstance(name, bytes) else str(name)
                vals.append(weight if "eight" in name.lower() else ax["default"])
            f.set_variation_by_axes(vals)
        except (OSError, AttributeError):
            pass
    return f


# Per-project text tuning (set by the renderer from edl meta):
# scale = global type size multiplier, pitch = line-pitch multiplier (Vietnamese diacritics need ~1.3),
# shadow = drop-shadow opacity (bright footage needs ~0.8).
STYLE = {"scale": 1.0, "pitch": 1.0, "shadow": 0.35}


def tier_font(tier, W, accent_face="script"):
    """Resolve a type tier (BIG/NUM/ACCENT/SMALL/SINGLE) to a font sized by cap height."""
    spec = P["type_tiers"][tier]
    face = accent_face if spec["face"] == "accent" else spec["face"]
    cap = spec["cap_w"] * W * STYLE["scale"]
    ratio = {"script": 0.62, "serif_italic": 0.70}.get(face, 0.73)  # cap height / font px
    return font(face, round(cap / ratio), spec.get("weight"))


def text_img(text, fnt, color=(255, 255, 255), shadow=None, stroke=0):
    """Tight RGBA image of text with the soft shadow seen on references (opacity STYLE['shadow']).
    stroke = faux-bold outline in px (same colour) to match the heavier look of the 720p references."""
    shadow = STYLE["shadow"] if shadow is None else shadow
    l, t, r, b = fnt.getbbox(text, stroke_width=stroke)
    m = 12
    img = Image.new("RGBA", (r - l + 2 * m, b - t + 2 * m))
    d = ImageDraw.Draw(img)
    d.text((m - l, m - t), text, font=fnt, fill=color + (255,), stroke_width=stroke, stroke_fill=color + (255,))
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sh.putalpha(img.getchannel("A").point(lambda v: int(v * shadow)))
        sh = blur(sh, max(2, fnt.size * 0.035))
        sh.alpha_composite(img)
        img = sh
    return img, (m - t) + fnt.getmetrics()[0]  # image, baseline y inside image


M_PAD = 12  # margin text_img adds around glyphs
VN_TOP = set("ÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴĐ"
             "àáảãăằắẳẵâầấẩẫèéẻẽêềếểễìíỉĩòóỏõôồốổỗơờớởỡùúủũưừứửữỳýỷỹ")


def _bm(key):
    return P["block_metrics"][key]


def _sans(text, tier, onset, W):
    """Block sans word (Coolvetica). Size = measured font px as fraction of W (references, 720 px frames)."""
    px = P["block_tiers"][tier] * W * STYLE["scale"]
    img, base = text_img(text, font("block_sans", round(px)), stroke=round(STYLE.get("sans_bold", 0) * px))
    return {"img": img, "baseline": base, "px": px, "cap": _bm("sans_cap") * px, "w": img.width - 2 * M_PAD,
            "onset": onset, "tier": tier, "vn": any(c in VN_TOP for c in text)}


def _script(text, px, onset):
    img, base = text_img(text, font("script", round(px)), stroke=round(STYLE.get("script_bold", 0) * px))
    return {"img": img, "baseline": base, "px": px, "cap": _bm("script_cap") * px, "w": img.width - 2 * M_PAD,
            "onset": onset, "tier": "ACCENT", "vn": False}


def _stack_cell(sub, gapk):
    parts, width = [], 0.0
    pitches = [_bm("stack_pitch") * max(p["px"] for p in r if p["tier"] != "ACCENT") for r in sub]
    ys = [0.0]
    for k in range(1, len(sub)):
        ys.append(ys[-1] + pitches[k])
    ys = [v - ys[-1] for v in ys]  # last sub-row baseline = 0
    for r, by in zip(sub, ys):
        x = 0.0
        for p in r:
            parts.append(dict(p, dx=x, bdy=by))
            x += p["w"] + gapk * p["px"]
        width = max(width, x - gapk * r[-1]["px"])
    hs = -ys[0] + max(p["cap"] for p in sub[0] if p["tier"] != "ACCENT")
    return {"w": width, "cap": hs, "parts": parts, "stack": True,
            "px": max(p["px"] for r in sub for p in r if p["tier"] != "ACCENT")}


def layout_block(lines, W, H, accent_face="script", center=None, gap_w=None):
    """Joseph-style interlocked lockup, measured on 9 references (see references/typography-measured.md).

    lines: list of rows; a row is a list of cells:
      ("word", TIER, onset)                       sans word, TIER in TINY/SMALL/MED/BIG/HERO
      ("word", "ACCENT", onset, {"k": 1.5})       script word, px = k * largest sans px in the row
      ("If", "ACCENT", onset, {"drop": True})     drop opener in row 0: left column spanning rows 0-1
      {"stack": [[cells], [cells]]}               small sans words stacked beside a big word
    Line gap 0.007 W (upper baseline -> lower cap top) + extra for Vietnamese marks.
    Staircase: row 0 left, middle rows centred, last row right; span = widest + 0.13 W.
    """
    cx0, cy0 = center or P["type_tiers"]["block_center"]
    gapk = _bm("word_gap")
    opener, rows = None, []
    for ri, line in enumerate(lines):
        items = []
        for c in line:
            if isinstance(c, dict):
                sub = []
                for row in c["stack"]:
                    sans = [_sans(*w[:3], W=W) if w[1] != "ACCENT" else None for w in row]
                    spx = max([q["px"] for q in sans if q] or [P["block_tiers"]["SMALL"] * W * STYLE["scale"]])
                    sub.append([q if q else _script(w[0], (w[3] if len(w) > 3 else {}).get("k", _bm("script_k")) * spx, w[2])
                                for q, w in zip(sans, row)])
                items.append({"stack": sub})
            elif c[1] == "ACCENT":
                opt = c[3] if len(c) > 3 else {}
                if opt.get("drop") and ri == 0:
                    opener = {"text": c[0], "onset": c[2]}
                    continue
                items.append({"script": c, "opt": opt})
            else:
                items.append(_sans(*c[:3], W=W))
        sans_px = [it["px"] for it in items if "px" in it]
        sans_px += [p["px"] for it in items if "stack" in it for r in it["stack"] for p in r if p["tier"] != "ACCENT"]
        rpx = max(sans_px) if sans_px else P["block_tiers"]["BIG"] * W * STYLE["scale"]
        spx = rpx
        cells = []
        for it in items:
            if "script" in it:
                w, _, onset = it["script"][:3]
                s = _script(w, it["opt"].get("k", _bm("script_k")) * spx, onset)
                cells.append({"w": s["w"], "cap": 0, "px": s["px"],
                              "parts": [dict(s, dx=0, bdy=it["opt"].get("dy", 0) * s["cap"])]})
            elif "stack" in it:
                cells.append(_stack_cell(it["stack"], gapk))
            else:
                cells.append({"w": it["w"], "cap": it["cap"], "parts": [dict(it, dx=0, bdy=0)], "px": it["px"]})
        big = max((c["cap"] for c in cells if not c.get("stack")), default=0)
        for c in cells:  # stacks: bottom-aligned, or centred against a much taller word
            if c.get("stack") and big > _bm("stack_center_ratio") * c["cap"]:
                for p in c["parts"]:
                    p["bdy"] -= (big - c["cap"]) / 2
        x, prev = 0.0, None
        for c in cells:
            if prev is not None:
                x += gapk * min(prev["px"], c["px"])
            c["x"] = x
            x += c["w"]
            prev = c
        cap = max([c["cap"] for c in cells] + [0])
        if cap == 0:  # script-only row (avoid; Joseph always pairs script with sans)
            cap = 0.6 * max(p["cap"] for c in cells for p in c["parts"])
        rows.append({"cells": cells, "w": x, "cap": cap, "px": rpx,
                     "vn": any(p.get("vn") for c in cells for p in c["parts"])})

    op = _script(opener["text"], _bm("drop_k") * rows[0]["px"], opener["onset"]) if opener else None
    n = len(rows)
    widest = max(r["w"] for r in rows)
    left0 = (op["w"] + _bm("drop_gap_w") * W) if op else 0.0
    span = widest + _bm("stair_w") * W if n > 2 or op is not None else widest
    span = max(span, left0 + max(r["w"] for r in rows[:2]))
    for i, r in enumerate(rows):
        if n == 1:
            r["x0"] = left0 if op else (span - r["w"]) / 2
        elif n == 2 and op is None:
            r["x0"] = 0.0  # measured V1: two-row lockups are left-aligned (no staircase)
        elif op is not None and i < 2:
            r["x0"] = left0
        elif i == 0:
            r["x0"] = 0.0
        elif i == n - 1:
            r["x0"] = span - r["w"]
        else:
            r["x0"] = (span - r["w"]) / 2

    # vertical: tight sans pitch (line gap 0.007 W), then push a row down only where its script / marked
    # glyphs would actually collide with ink of the row above (Joseph lets script tuck into empty space).
    def boxes(r, b):
        out = []
        for c in r["cells"]:
            for p in c["parts"]:
                x = r["x0"] + c["x"] + p["dx"]
                out.append((x, x + p["w"], b + p["bdy"] - (p["baseline"] - M_PAD),
                            b + p["bdy"] + (0.12 * p["px"] if p["tier"] != "ACCENT" else 0.05 * p["px"]), p))
        return out

    lg = _bm("line_gap_w") * W
    base = [0.0]
    for i in range(1, n):
        extra = _bm("vn_extra") * rows[i]["px"] if rows[i]["vn"] else 0
        b = base[-1] + lg + rows[i]["cap"] + extra
        upper = boxes(rows[i - 1], base[-1])
        for (x0_, x1_, top, _, p) in boxes(rows[i], b):
            for (u0, u1, _, ubot, q) in upper:
                if min(x1_, u1) - max(x0_, u0) > 0.02 * W and top < ubot + lg:
                    b += ubot + lg - top
                    top = ubot + lg
        base.append(b)
    if op is not None:
        b1 = base[1] if n > 1 else base[0] + rows[0]["cap"]
        op["by"] = base[0] + _bm("drop_base") * (b1 - base[0])

    placed = []
    for r, b in zip(rows, base):
        for c in r["cells"]:
            for p in c["parts"]:
                top = b + p["bdy"] - p["baseline"]
                placed.append({"img": p["img"], "cx": r["x0"] + c["x"] + p["dx"] + p["w"] / 2,
                               "cy": top + p["img"].height / 2, "onset": p["onset"], "tier": p["tier"]})
    if op is not None:
        placed.append({"img": op["img"], "cx": op["w"] / 2, "cy": op["by"] - op["baseline"] + op["img"].height / 2,
                       "onset": op["onset"], "tier": "ACCENT"})
    x0 = min(q["cx"] - q["img"].width / 2 + M_PAD for q in placed)
    x1 = max(q["cx"] + q["img"].width / 2 - M_PAD for q in placed)
    y0 = min(q["cy"] - q["img"].height / 2 + M_PAD for q in placed)
    y1 = max(q["cy"] + q["img"].height / 2 - M_PAD for q in placed)
    max_w = P["type_tiers"].get("block_max_w_fit", 0.88) * W
    if x1 - x0 > max_w:  # auto-fit to the safe width
        old = STYLE["scale"]
        STYLE["scale"] = old * max_w / (x1 - x0) * 0.98
        try:
            return layout_block(lines, W, H, accent_face, center, gap_w)
        finally:
            STYLE["scale"] = old
    dx, dy = cx0 * W - (x0 + x1) / 2, cy0 * H - (y0 + y1) / 2
    for q in placed:
        q["cx"] += dx
        q["cy"] += dy
    return placed


def draw_block(canvas, placed, t, clear_at=None):
    """Render a laid-out block at time t with T1 reveals; hard clear (T2) at clear_at."""
    if clear_at is not None and t >= clear_at:
        return canvas
    H = canvas.height
    for p in placed:
        op, bl, dy = state_T1(t, p["onset"])
        place(canvas, p["img"], p["cx"], p["cy"] + dy * H, op, bl)
    return canvas


# ---------------------------------------------------------------- components
def _vgrad(w, h, top, bottom):
    k = np.linspace(0, 1, h)[:, None, None]
    g = np.array(top)[None, None, :] * (1 - k) + np.array(bottom)[None, None, :] * k
    return np.repeat(g, w, axis=1).astype(np.uint8)


def badge(num, size_px, acc="cyan", ss=3):
    """Diamond number badge: rotated rounded square, accent gradient, offset white stroke, glow."""
    c = accent(acc)
    S = int(size_px / math.sqrt(2)) * ss  # side of the square before rotation
    m = int(S * 0.12)
    full = S + 2 * m
    r = int(S * P["components"]["badge"]["radius_frac"])
    mask = Image.new("L", (full, full))
    ImageDraw.Draw(mask).rounded_rectangle([m, m, m + S, m + S], r, fill=255)
    fill = Image.fromarray(_vgrad(full, full, c["top"], c["bottom"])).convert("RGBA")
    fill.putalpha(mask)
    st = P["components"]["badge"]
    ring = Image.new("RGBA", (full, full))
    g = (st["stroke_gap_px"] + st["stroke_px"]) * ss
    ImageDraw.Draw(ring).rounded_rectangle([m - g, m - g, m + S + g, m + S + g], r + g,
                                           outline=(236, 248, 255, 235), width=st["stroke_px"] * ss)
    ring.alpha_composite(fill)
    ring = ring.rotate(45, Image.BICUBIC, expand=True)
    d = ImageDraw.Draw(ring)
    f = font("sans", int(S * 0.62), 800)
    d.text((ring.width / 2, ring.height / 2), str(num), font=f, fill=(255, 255, 255, 255), anchor="mm")
    ring = ring.resize((ring.width // ss, ring.height // ss), Image.LANCZOS)
    return glow(ring, st["glow_px"], c["glow"], 1.2)


def sparkle(size_px, color=(255, 255, 255), glow_rgb=None):
    """4-point star (the ✦ used for bullets and badge births)."""
    s = size_px * 4
    img = Image.new("RGBA", (s, s))
    c, k = s / 2, s * 0.12
    pts = [(c, 0), (c + k, c - k), (s, c), (c + k, c + k), (c, s), (c - k, c + k), (0, c), (c - k, c - k)]
    ImageDraw.Draw(img).polygon(pts, fill=color + (255,))
    img = img.resize((size_px, size_px), Image.LANCZOS)
    return glow(img, max(3, size_px // 4), glow_rgb or color, 1.5)


def glass_card(w, h, acc="cyan", style="navy"):
    """Rounded glass card: vertical gradient, light stroke, accent glow."""
    c = accent(acc)
    cfg = P["components"]["glass_card"]
    r = int(cfg["radius_w"] * P["frame"][0])
    stops = [hex2rgb(x) for x in P["colors"]["glass_navy"]] if style == "navy" else [hex2rgb(P["colors"]["glass_dark"])] * 2
    body = Image.fromarray(_vgrad(w, h, stops[0], stops[-1])).convert("RGBA")
    mask = Image.new("L", (w, h))
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=int(255 * (0.92 if style == "navy" else P["colors"]["glass_dark_alpha"])))
    body.putalpha(mask)
    ImageDraw.Draw(body).rounded_rectangle([0, 0, w - 1, h - 1], r, outline=c["stroke"] + (200,), width=cfg["stroke_px"])
    return glow(body, cfg["glow_px"], c["glow"], 0.8)


def blue_plate(W, H, seed=7):
    """Static blue light-ray plate (world W-B): gradient + diagonal streaks + faint grid + vignette."""
    bp = P["colors"]["blue_plate"]
    k = np.linspace(0, 1, H)[:, None]
    top, mid, bot = (np.array(hex2rgb(bp[x]), np.float32) for x in ("top", "mid", "bottom"))
    col = np.where(k[..., None] < 0.5, top + (mid - top) * (k[..., None] * 2), mid + (bot - mid) * ((k[..., None] - 0.5) * 2))
    img = np.repeat(col, W, axis=1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rng = np.random.default_rng(seed)
    u = xx - yy * math.tan(math.radians(16))  # evenly spaced streaks tilted ~16 deg
    pitch = 0.17 * W
    phase = ((u + rng.uniform(0, pitch)) % pitch) / pitch - 0.5
    rays = np.exp(-(phase / 0.24) ** 2)
    rays *= np.clip(1.0 - yy / (0.75 * H), 0.0, 1.0) ** 1.3  # strongest at top, gone by ~75% H
    img += rays[..., None] * np.array([13, 15, 17], np.float32)
    grid = ((xx % 54 < 1) | (yy % 54 < 1)).astype(np.float32) * 7
    img += grid[..., None]
    vig = 1 - 0.30 * (np.abs(xx / W - 0.5) * 2) ** 2.5
    img *= vig[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)
