"""Illustration components in the Joseph look (glass cards, accent glow, blur-in, speech-timed builds).

Maps the shared catalogue `<author-docs, not included>/motion-graphic/kieu-minh-hoa-tong-quat.md` onto edl graphics:
  prompt  -> #11 Tài liệu / prompt box with typewriter (T6) and send click
  doc     -> #11 Tài liệu: title + lines that write themselves (T5 wipe + bars)
  node    -> #1  Sơ đồ biểu tượng: icon chip + label (pair with arrow)
  arrow   -> #1  connector drawn 0->100 % with a glowing head dot (G8/G9)
  cards   -> #15 Trưng bày / #5 list as a staggered row of small glass cards (G13)
  toast   -> G11 notification pill sliding in from the right
  cursor  -> G12 fake cursor along keyframes with click ripples
  mark    -> #14 vẽ đè: ellipse / underline / box drawn over anything (G8)
  compare -> #17 So sánh hai cột: bad (✗, red) vs good (✓, green) columns
Every layer-type graphic accepts "dock": {"t", "pos", "scale"} (G10) and "anim": "G2" + "anchor".
"""
import json
import math
from types import SimpleNamespace
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

import jfx

FPS = jfx.FPS
TYPES = {"prompt", "doc", "node", "arrow", "cards", "toast", "cursor", "mark", "compare",
         "headline", "icon", "outline", "scatter"}
NOT_COUNTED = {"cursor"}  # pointers do not count toward the 3-components-per-frame limit
GREY = (202, 207, 215)
DIM = (120, 126, 140)
RED, GREEN = (255, 84, 87), (75, 232, 58)


def lerp(a, b, k):
    return a + (b - a) * k


@lru_cache(maxsize=256)
def font(face, px, weight=None):
    return jfx.font(face, max(6, int(px)), weight)


@lru_cache(maxsize=512)
def label(text, px, weight=600, color=(255, 255, 255), face="ui_sans"):
    return jfx.text_img(text, font(face, px, weight), color, shadow=0)[0]


def wipe(img, k, feather=0.15):
    if k >= 1:
        return img
    x = np.arange(img.width, dtype=np.float32) / max(1, img.width)
    m = np.clip((k * (1 + feather) - x) / feather, 0, 1)
    out = img.copy()
    out.putalpha(Image.fromarray((np.asarray(img.getchannel("A")) * m[None, :]).astype(np.uint8)))
    return out


@lru_cache(maxsize=128)
def shell(w, h, r, acc, style="navy", glow=True):
    """Glass card (style-bible §3 fills) with light stroke and accent glow; glow margin is symmetric."""
    c = jfx.accent(acc)
    top, bot = {"navy": ((2, 30, 51), (12, 70, 125)), "dark": ((40, 39, 48), (28, 29, 36)),
                "light": ((250, 250, 248), (234, 234, 230))}[style]
    body = Image.fromarray(jfx._vgrad(w, h, top, bot)).convert("RGBA")
    mask = Image.new("L", (w, h))
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=238)
    body.putalpha(mask)
    ImageDraw.Draw(body).rounded_rectangle([0, 0, w - 1, h - 1], r, outline=c["stroke"] + (215,), width=max(2, w // 240))
    return jfx.glow(body, max(8, w // 36), c["glow"], 0.8) if glow else body


def margin(lay, w):
    return (lay.width - w) // 2


def wrap(text, f, maxw):
    lines, cur = [], ""
    for word in text.split():
        cand = (cur + " " + word).strip()
        if cur and f.getlength(cand) > maxw:
            lines.append(cur)
            cur = word
        else:
            cur = cand
    return lines + ([cur] if cur else [])


# ------------------------------------------------------------------ icons (white line art)
def icon(kind, s, color=(255, 255, 255, 255)):
    ss = 3
    S = s * ss
    img = Image.new("RGBA", (S, S))
    d = ImageDraw.Draw(img)
    lw = max(2, int(S * 0.07))
    c = S / 2
    if kind == "agent":
        k = S * 0.12
        d.polygon([(c, S * 0.05), (c + k, c - k), (S * 0.95, c), (c + k, c + k), (c, S * 0.95), (c - k, c + k), (S * 0.05, c), (c - k, c - k)], fill=color)
    elif kind == "idea":
        d.ellipse([S * 0.22, S * 0.08, S * 0.78, S * 0.64], outline=color, width=lw)
        d.rounded_rectangle([S * 0.36, S * 0.66, S * 0.64, S * 0.9], S * 0.05, outline=color, width=lw)
    elif kind == "doc":
        d.rounded_rectangle([S * 0.2, S * 0.06, S * 0.8, S * 0.94], S * 0.08, outline=color, width=lw)
        for i in range(3):
            y = S * (0.32 + 0.18 * i)
            d.line([(S * 0.32, y), (S * (0.68 if i < 2 else 0.55), y)], fill=color, width=lw)
    elif kind == "camera":
        d.rounded_rectangle([S * 0.06, S * 0.28, S * 0.94, S * 0.84], S * 0.1, outline=color, width=lw)
        d.ellipse([S * 0.33, S * 0.38, S * 0.67, S * 0.72], outline=color, width=lw)
        d.rectangle([S * 0.3, S * 0.16, S * 0.52, S * 0.28], fill=color)
    elif kind == "cube":
        pts = [(c + S * 0.42 * math.cos(math.radians(a)), c + S * 0.42 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
        d.polygon(pts, outline=color, width=lw)
        d.line([pts[3], (c, c)], fill=color, width=lw)
        d.line([pts[1], (c, c)], fill=color, width=lw)
        d.line([pts[5], (c, c)], fill=color, width=lw)
    elif kind == "check":
        d.line([(S * 0.18, S * 0.52), (S * 0.42, S * 0.76), (S * 0.84, S * 0.26)], fill=color, width=int(lw * 1.4), joint="curve")
    elif kind == "cross":
        d.line([(S * 0.24, S * 0.24), (S * 0.76, S * 0.76)], fill=color, width=int(lw * 1.4))
        d.line([(S * 0.76, S * 0.24), (S * 0.24, S * 0.76)], fill=color, width=int(lw * 1.4))
    elif kind == "film":
        d.rounded_rectangle([S * 0.12, S * 0.18, S * 0.88, S * 0.82], S * 0.06, outline=color, width=lw)
        for i in range(4):
            x = S * (0.2 + 0.18 * i)
            d.rectangle([x, S * 0.24, x + S * 0.08, S * 0.32], fill=color)
            d.rectangle([x, S * 0.68, x + S * 0.08, S * 0.76], fill=color)
    elif kind == "upload":
        d.line([(c, S * 0.12), (c, S * 0.62)], fill=color, width=lw)
        d.line([(S * 0.3, S * 0.32), (c, S * 0.12), (S * 0.7, S * 0.32)], fill=color, width=lw, joint="curve")
        d.line([(S * 0.14, S * 0.6), (S * 0.14, S * 0.86), (S * 0.86, S * 0.86), (S * 0.86, S * 0.6)], fill=color, width=lw, joint="curve")
    elif kind == "motion":
        pts = [(S * (0.08 + 0.84 * i / 40), c + S * 0.26 * math.sin(i / 40 * 2 * math.pi * 1.5)) for i in range(41)]
        d.line(pts, fill=color, width=lw, joint="curve")
    elif kind == "palette":
        d.ellipse([S * 0.08, S * 0.1, S * 0.92, S * 0.9], outline=color, width=lw)
        for x, y in ((0.35, 0.32), (0.6, 0.3), (0.72, 0.52)):
            d.ellipse([S * (x - 0.07), S * (y - 0.07), S * (x + 0.07), S * (y + 0.07)], fill=color)
    else:  # "dot"
        d.ellipse([S * 0.3, S * 0.3, S * 0.7, S * 0.7], fill=color)
    return img.resize((s, s), Image.LANCZOS)


# ------------------------------------------------------------------ layer components
def prompt_layer(r, g, t):
    W = r.W
    w, h = int(g.get("w", 0.8) * W), int(g.get("h", 0.2) * W)
    lay = shell(w, h, int(0.035 * W), r.acc, g.get("style", "dark")).copy()
    m = margin(lay, w)
    d = ImageDraw.Draw(lay)
    pad = int(0.045 * W)
    y = m + int(0.035 * W)
    if g.get("label"):
        lab = label(g["label"], 0.028 * W, 600, DIM)
        lay.alpha_composite(lab, (m + pad - 12, y - 12))
        y += lab.height - 14
    f = font("ui_sans", 0.037 * W, 500)
    tt = g.get("t_type", g["t"] + 0.3)
    n = int((t - tt) * g.get("cps", 22)) if t >= tt else 0
    shown = g["text"][:n]
    lines = wrap(shown, f, w - 2 * pad - 0.1 * W) if shown else []
    lh = int(f.size * 1.3)
    if lines:
        for i, ln in enumerate(lines):
            d.text((m + pad, y + i * lh), ln, font=f, fill=(255, 255, 255, 255))
        if n < len(g["text"]) or int(t * 2.5) % 2 == 0:
            cx = m + pad + f.getlength(lines[-1]) + 4
            cy = y + (len(lines) - 1) * lh
            d.line([(cx, cy + 4), (cx, cy + f.size)], fill=jfx.accent(r.acc)["hi"] + (255,), width=max(2, W // 300))
    else:
        d.text((m + pad, y), g.get("placeholder", "Nhập ý tưởng…"), font=f, fill=DIM + (255,))
    bs = int(0.075 * W)
    bx, by = m + w - pad - bs, m + h - pad * 0.7 - bs
    st = g.get("send_t")
    hot = st is not None and st <= t < st + 0.35
    col = jfx.accent(r.acc)["hi" if hot else "core"]
    d.ellipse([bx, by, bx + bs, by + bs], fill=col + (255,))
    d.polygon([(bx + bs * 0.38, by + bs * 0.27), (bx + bs * 0.72, by + bs * 0.5), (bx + bs * 0.38, by + bs * 0.73)], fill=(255, 255, 255, 255))
    return lay


def doc_layer(r, g, t):
    W = r.W
    w, h = int(g.get("w", 0.6) * W), int(g.get("h", 0.5) * W)
    lay = shell(w, h, int(0.03 * W), r.acc, "navy").copy()
    m = margin(lay, w)
    pad = int(0.045 * W)
    y = m + int(0.04 * W)
    ic = icon(g.get("icon", "doc"), int(0.05 * W))
    lay.alpha_composite(ic, (m + pad, y))
    ti = label(g["title"], 0.04 * W, 650)
    lay.alpha_composite(ti, (m + pad + ic.width + int(0.02 * W) - 12, y + ic.height // 2 - ti.height // 2))
    y += ic.height + int(0.035 * W)
    d = ImageDraw.Draw(lay)
    avail = w - 2 * pad
    rng = np.random.default_rng(len(g["title"]))
    for item in g.get("lines", []):
        text, lt = item[0], item[1]
        if t < lt - 0.02:
            break
        k = jfx.prog(t, lt, 10, "out_cubic")
        x = m + pad
        if text:
            tx = label(text, 0.031 * W, 600, (255, 255, 255))
            lay.alpha_composite(wipe(tx, k), (x - 12, y - 12))
            y += tx.height - 16
        for j in range(item[2] if len(item) > 2 else 2):
            bw = avail * (0.55 + 0.4 * rng.random()) * jfx.prog(t, lt + 0.08 * (j + 1), 9, "out_cubic")
            if bw > 2:
                d.rounded_rectangle([x, y, x + bw, y + int(0.012 * W)], int(0.006 * W), fill=GREY + (110,))
            y += int(0.026 * W)
        y += int(0.014 * W)
    return lay


def node_layer(r, g, t):
    W = r.W
    s = int(g.get("size", 0.17) * W)
    c = jfx.accent(r.acc)
    lay = shell(s, s, s // 2, r.acc, "navy").copy()
    m = margin(lay, s)
    ic = icon(g.get("icon", "dot"), int(s * 0.46))
    lay.alpha_composite(ic, (m + (s - ic.width) // 2, m + (s - ic.height) // 2))
    p = g.get("pulse")
    if p is not None and p <= t < p + 0.6:
        k = (t - p) / 0.6
        ring = Image.new("RGBA", lay.size)
        rr = s / 2 * (1 + 0.35 * k)
        cx = lay.width / 2
        ImageDraw.Draw(ring).ellipse([cx - rr, cx - rr, cx + rr, cx + rr], outline=c["hi"] + (int(220 * (1 - k)),), width=max(2, W // 200))
        lay.alpha_composite(ring)
    if not g.get("label"):
        return lay
    lab = label(g["label"], g.get("label_px", 0.034) * W, 600)
    out = Image.new("RGBA", (max(lay.width, lab.width), lay.height + lab.height - m // 2))
    out.alpha_composite(lay, ((out.width - lay.width) // 2, 0))
    out.alpha_composite(wipe(lab, jfx.prog(t, g["t"] + 0.15, 12, "out_cubic")), ((out.width - lab.width) // 2, lay.height - m))
    return out


# ------------------------------------------------------------------ card-free type & icons
# World typography (references/illustration.md §5): Coolvetica payload + ONE accent word in the video's accent face,
# a letter-spaced uppercase kicker, Inter body, Inter Black numbers. Each part reveals on its own word time (T1).
STYLES = {  # face key, size multiplier of the line's base px, weight, colour key
    "sans": ("block_sans", 1.0, None, "white"),
    "small": ("block_sans", 0.55, None, "white"),
    "kicker": ("ui_sans", 0.4, 700, "accent"),
    "body": ("ui_sans", 0.42, 500, "grey"),
    "num": ("sans_black", 1.15, None, "white"),
    "red": ("block_sans", 1.0, None, "red"),
}


def _part_img(r, text, style, base):
    W = r.W
    if style == "accent":
        face, mul, wt, col = r.face, (1.35 if r.face == "script" else 1.08), None, "white"
    else:
        face, mul, wt, col = STYLES[style]
    rgb = {"white": (255, 255, 255), "grey": GREY, "red": RED, "accent": jfx.accent(r.acc)["hi"]}[col]
    f = font(face, base * mul, wt)
    if style == "kicker":  # uppercase, wide tracking, every glyph on one shared baseline (keeps Vietnamese marks aligned)
        text, gap = text.upper(), f.size * 0.28
        asc, desc = f.getmetrics()
        width = sum(f.getlength(ch) + gap for ch in text)
        out = Image.new("RGBA", (int(width + 24), asc + desc + 24))
        d = ImageDraw.Draw(out)
        x = 12
        for ch in text:
            d.text((x, 12 + asc), ch, font=f, fill=rgb + (255,), anchor="ls")
            x += f.getlength(ch) + gap
        return out, 12 + asc
    sh = 0.45 if style in ("sans", "num", "accent", "red") else 0
    if style == "accent" and face == "script":
        # Pinyon is hairline-thin; a sub-pixel stroke (0.6 % of size, drawn at 3x then reduced) firms it up without
        # the loops clogging. 2.6 % was rejected: the strokes merged.
        f3 = font(face, f.size * 3, wt)
        img, bl = jfx.text_img(text, f3, rgb, shadow=sh, stroke=round(0.006 * f3.size))
        img = img.resize((img.width // 3, img.height // 3), Image.LANCZOS)
        return jfx.pad(img, 8), bl // 3 + 8  # restore the 12 px margin callers rely on
    img, baseline = jfx.text_img(text, f, rgb, shadow=sh)
    return img, baseline


def halo(img):
    """Soft dark halo under white type so it stands off the light blue plate (the plate is brighter than the A-roll)."""
    a = img.getchannel("A")
    pad = max(6, img.height // 5)
    big = Image.new("L", (img.width + 2 * pad, img.height + 2 * pad))
    big.paste(a, (pad, pad))
    sh = jfx.blur(Image.merge("RGBA", [Image.new("L", big.size, v) for v in (6, 10, 34)] + [big.point(lambda v: int(v * 0.62))]),
                  pad * 0.55)
    sh.alpha_composite(jfx.pad(img, pad))
    return sh


@lru_cache(maxsize=256)
def _part_haloed(text, style, base, face, acc, W):
    im, bl = _part_img(SimpleNamespace(face=face, acc=acc, W=W), text, style, base)
    return im, bl, halo(im)


EVEN = {"hero": "sans", "big": "sans", "med": "sans", "num": "sans", "tiny": "sans", "small": "sans", "red": "red"}


def _free_rows(r, can, rows, x0, yc, t, op_out, bl_out, align="center", base=None, pitch=0.95):
    """Even-size lines (one Coolvetica size per line + one script accent), centred vertically on yc."""
    W, H = r.W, r.H
    base = base or 0.085 * W
    laid = []
    for line in rows:
        parts = [(_part_haloed(txt, EVEN.get(st, st), base, r.face, r.acc, W), tt) for txt, st, tt in line]
        gap = base * (0.16 if any(st == "accent" for _, st, _ in line) else 0.22)
        width = sum(im.width - 24 for (im, _, _), _ in parts) + gap * (len(parts) - 1)
        asc = max(bl for (_, bl, _), _ in parts)
        desc = max(im.height - bl for (im, bl, _), _ in parts)
        laid.append((parts, gap, width, asc, desc))
    y = yc - sum((a + d) * pitch for *_, a, d in laid) / 2
    for parts, gap, width, asc, desc in laid:
        x = x0 - (width / 2 if align == "center" else 0)
        for (im, bl, hi), tt in parts:
            o, blr, dy = jfx.state_T1(t, tt)
            jfx.place(can, hi, x + im.width / 2 - 12, y + asc - bl + im.height / 2 + dy * H, o * op_out, max(blr, bl_out))
            x += im.width - 24 + gap
        y += (asc + desc) * pitch
    return y


def headline(r, can, g, t, op_out, bl_out):
    """World headline, even size per line (user choice 26.11.10: the A-roll tier mix looked chaotic in worlds).
    lines: [[[text, style, t], ...], ...]; any size style renders as Coolvetica at the line size, 'accent' as the
    thickened script, 'kicker' as the small uppercase label, 'body' as grey Inter. Every word gets a dark halo."""
    W, H = r.W, r.H
    _free_rows(r, can, g["lines"], g["pos"][0] * W, g["pos"][1] * H, t, op_out, bl_out, g.get("align", "center"),
               g.get("size", 0.085) * W, g.get("pitch", 0.95))


@lru_cache(maxsize=64)
def glow_icon(kind, px, acc, tone):
    col = {"white": (255, 255, 255), "red": RED, "green": GREEN}[tone]
    return jfx.glow(icon(kind, px, col + (255,)), max(6, px // 8), jfx.accent(acc)["glow"] if tone == "white" else col, 1.4)


def icon_layer(r, g, t):
    """Big free line icon with glow (no chip), optional Coolvetica label under it."""
    W = r.W
    ic = glow_icon(g["icon"], int(g.get("size", 0.2) * W), r.acc, g.get("tone", "white"))
    if not g.get("label"):
        return ic
    lab = jfx.text_img(g["label"], font("block_sans", 0.06 * W), (255, 255, 255), shadow=0.45)[0]
    out = Image.new("RGBA", (max(ic.width, lab.width), ic.height + lab.height - int(0.04 * W)))
    out.alpha_composite(ic, ((out.width - ic.width) // 2, 0))
    out.alpha_composite(wipe(lab, jfx.prog(t, g["t"] + 0.15, 12, "out_cubic")), ((out.width - lab.width) // 2, ic.height - int(0.04 * W)))
    return out


def outline(r, can, g, t, op_out, bl_out):
    """Huge hollow word behind everything (depth), drifting 1.00 -> 1.05 over its life like a camera exploring."""
    W, H = r.W, r.H
    key = (g["text"], int(g.get("size", 0.3) * W))
    img = _outline_img(*key)
    life = max(0.5, g.get("out", g["t"] + 4) - g["t"])
    sc = 1 + 0.05 * min(1, max(0, (t - g["t"]) / life))
    k = jfx.prog(t, g["t"], 14, "out_cubic")
    jfx.place(can, img, g["pos"][0] * W, g["pos"][1] * H, k * op_out * g.get("alpha", 0.28), max(8 * (1 - k), bl_out), sc)


@lru_cache(maxsize=16)
def _outline_img(text, px):
    f = font("sans_black", px)
    l, tp, rr, b = f.getbbox(text, stroke_width=3)
    img = Image.new("RGBA", (rr - l + 20, b - tp + 20))
    ImageDraw.Draw(img).text((10 - l, 10 - tp), text, font=f, fill=(255, 255, 255, 0), stroke_width=max(2, px // 70),
                             stroke_fill=(255, 255, 255, 255))
    return img


def scatter(r, can, g, t, op_out, bl_out):
    """Word cloud: items [[text, x, y, t, size]] blur in one by one and drift slowly (jargon, examples)."""
    W, H = r.W, r.H
    for i, (text, x, y, ti, *rest) in enumerate(g["items"]):
        if t < ti - 0.05:
            continue
        px = (rest[0] if rest else 0.05) * W
        img = jfx.text_img(text, font("block_sans" if i % 2 == 0 else "ui_sans", px, None if i % 2 == 0 else 500),
                           (255, 255, 255) if i % 2 == 0 else GREY, shadow=0.4)[0]
        o, bl, s1, dy = jfx.state_G1(t, ti)
        drift = 0.012 * math.sin((t - ti) * 0.9 + i)
        jfx.place(can, img, (x + drift) * W, (y + dy) * H, o * op_out * g.get("alpha", 0.85), max(bl, bl_out), s1)


LAYERS = {"prompt": prompt_layer, "doc": doc_layer, "node": node_layer, "icon": icon_layer}


def place_layer(r, can, g, lay, t, op_out, bl_out):
    """Entrance (G1 default or G2 grow-from-anchor), optional dock (G10), group fade (G3)."""
    W, H = r.W, r.H
    x, y = g["pos"]
    sc = 1.0
    d = g.get("dock")
    if d and t >= d["t"]:
        k = jfx.prog(t, d["t"], d.get("dur", 18), "inout_cubic")
        x, y, sc = lerp(x, d["pos"][0], k), lerp(y, d["pos"][1], k), lerp(1, d.get("scale", 1), k)
    if g.get("anim") == "G2":
        k = jfx.prog(t, g["t"], 16, "out_expo")
        if g["type"] == "icon":  # sparkle birth like the badge (G4) before the icon grows
            jfx.place(can, jfx.sparkle(int(0.06 * W), (255, 255, 255), jfx.accent(r.acc)["glow"]), x * W, y * H,
                      (1 - k) * op_out)
        ax, ay = g.get("anchor", g["pos"])
        jfx.place(can, lay, lerp(ax, x, k) * W, lerp(ay, y, k) * H, min(1, k * 2) * op_out, bl_out, sc * (0.2 + 0.8 * k))
        return
    o, bl, s1, dy = jfx.state_G1(t, g["t"])
    jfx.place(can, lay, x * W, (y + dy) * H, o * op_out, max(bl, bl_out), sc * s1)


# ------------------------------------------------------------------ direct-draw components
def _overlay(can, pts, color, width, glow_rgb=None, close=False):
    """Draw a polyline on its own bbox layer with a soft glow, then composite."""
    if len(pts) < 2:
        return
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    pad = width + 4
    x0, y0 = int(min(xs)) - pad, int(min(ys)) - pad
    lay = Image.new("RGBA", (int(max(xs)) - x0 + pad, int(max(ys)) - y0 + pad))
    q = [(x - x0, y - y0) for x, y in pts] + ([(pts[0][0] - x0, pts[0][1] - y0)] if close else [])
    ImageDraw.Draw(lay).line(q, fill=color, width=width, joint="curve")
    if glow_rgb:
        gp = max(4, width * 2)
        lay = jfx.glow(lay, gp, glow_rgb, 1.2)
        x0, y0 = x0 - gp * 3, y0 - gp * 3  # jfx.glow pads px*3 on each side
    cx, cy = max(0, -x0), max(0, -y0)
    can.alpha_composite(lay.crop((cx, cy, lay.width, lay.height)), (max(0, x0), max(0, y0)))


def arrow(r, can, g, t, op):
    W, H = r.W, r.H
    if t < g["t"]:
        return
    k = jfx.prog(t, g["t"], g.get("dur", 10), "out_cubic")
    (x0, y0), (x1, y1) = (g["p0"][0] * W, g["p0"][1] * H), (g["p1"][0] * W, g["p1"][1] * H)
    bend = g.get("bend", 0.0)
    mx, my = (x0 + x1) / 2 - (y1 - y0) * bend, (y0 + y1) / 2 + (x1 - x0) * bend
    n = 32
    pts = []
    for i in range(int(n * k) + 1):
        u = i / n
        pts.append(((1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u ** 2 * x1, (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u ** 2 * y1))
    c = jfx.accent(r.acc)
    a = int(255 * op)
    lw = max(3, int(0.007 * W))
    _overlay(can, pts, c["hi"] + (a,), lw, c["glow"])
    if len(pts) >= 2:
        hx, hy = pts[-1]
        px, py = pts[-2]
        ang = math.atan2(hy - py, hx - px)
        if k >= 0.98:
            L = 0.028 * W
            head = [(hx + math.cos(ang + s) * -L, hy + math.sin(ang + s) * -L) for s in (0.5, -0.5)]
            _overlay(can, [head[0], (hx, hy), head[1]], c["hi"] + (a,), lw, c["glow"])
        else:
            jfx.place(can, jfx.sparkle(int(0.04 * W), (255, 255, 255), c["glow"]), hx, hy, op)


def cards(r, can, g, t, op_out, bl_out):
    W, H = r.W, r.H
    items = g["items"]
    w, h = int(g.get("w", 0.27) * W), int(g.get("h", 0.3) * W)
    gap = g.get("gap", 0.035) * W
    total = len(items) * w + (len(items) - 1) * gap
    x = (W - total) / 2 + w / 2
    for title, sub, ti, *rest in items:
        if t >= ti - 0.05:
            lay = shell(w, h, int(0.025 * W), r.acc, "navy").copy()
            m = margin(lay, w)
            pad = int(0.03 * W)
            ic = icon(rest[0] if rest else "camera", int(0.07 * W))
            lay.alpha_composite(ic, (m + pad, m + pad))
            yy = m + pad + ic.height + int(0.014 * W)
            lay.alpha_composite(label(title, 0.033 * W, 650), (m + pad - 12, yy - 12))  # label() adds a 12 px margin
            yy += int(0.033 * W * 1.4)
            fs = font("ui_sans", 0.026 * W, 500)
            for ln in wrap(sub, fs, w - 2 * pad):
                sb = label(ln, 0.026 * W, 500, GREY)
                lay.alpha_composite(wipe(sb, jfx.prog(t, ti + 0.15, 12, "out_cubic")), (m + pad - 12, yy - 12))
                yy += int(fs.size * 1.25)
            d = ImageDraw.Draw(lay)
            for j in range(2):
                bw = (w - 2 * pad) * (0.8 - 0.25 * j) * jfx.prog(t, ti + 0.3 + 0.1 * j, 9, "out_cubic")
                by = yy + int(0.016 * W) + j * int(0.022 * W)
                if bw > 2 and by < m + h - pad:
                    d.rounded_rectangle([m + pad, by, m + pad + bw, by + int(0.01 * W)], 4, fill=GREY + (100,))
            o, bl, s1, dy = jfx.state_G1(t, ti)
            jfx.place(can, lay, x, (g["y"] + dy) * H, o * op_out, max(bl, bl_out), s1)
        x += w + gap


def toast(r, can, g, t, op_out, bl_out):
    W, H = r.W, r.H
    w, h = int(g.get("w", 0.74) * W), int(0.11 * W)
    lay = shell(w, h, h // 2, r.acc, "dark").copy()
    m = margin(lay, w)
    cs = int(h * 0.62)
    good = g.get("tone", "good") == "good"
    circ = Image.new("RGBA", (cs, cs))
    ImageDraw.Draw(circ).ellipse([0, 0, cs - 1, cs - 1], fill=(GREEN if good else RED) + (255,))
    circ.alpha_composite(icon("check" if good else "cross", int(cs * 0.7)), (int(cs * 0.15), int(cs * 0.15)))
    lay.alpha_composite(circ, (m + int(h * 0.2), m + (h - cs) // 2))
    tx = label(g["text"], 0.036 * W, 600)
    lay.alpha_composite(tx, (m + int(h * 0.2) + cs + int(0.025 * W) - 12, m + (h - tx.height) // 2))
    k = jfx.prog(t, g["t"], 8, "out_cubic")
    x = (g["pos"][0] + 0.3 * (1 - k)) * W
    jfx.place(can, lay, x, g["pos"][1] * H, k * op_out, max(10 * (1 - k), bl_out))


@lru_cache(maxsize=8)
def cursor_img(px):
    S = px * 3
    img = Image.new("RGBA", (S, S))
    pts = [(0.1, 0.05), (0.1, 0.8), (0.3, 0.62), (0.45, 0.95), (0.58, 0.9), (0.44, 0.58), (0.7, 0.58)]
    ImageDraw.Draw(img).polygon([(x * S, y * S) for x, y in pts], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=S // 18)
    img = img.resize((px, px), Image.LANCZOS)
    sh = jfx.blur(jfx.pad(img, 8), 3)
    sh.putalpha(sh.getchannel("A").point(lambda v: v // 2))
    out = Image.new("RGBA", sh.size)
    out.alpha_composite(sh, (3, 4))
    out.alpha_composite(jfx.pad(img, 8))
    return out


def cursor(r, can, g, t, op_out):
    W, H = r.W, r.H
    path = g["path"]
    if t < path[0][0]:
        return
    x, y = path[-1][1], path[-1][2]
    for (ta, xa, ya, _), (tb, xb, yb, _) in zip(path, path[1:]):
        if ta <= t < tb:
            k = jfx.EASE["inout_cubic"](min(1, (t - ta) / max(0.2, min(tb - ta, 0.9))))
            x, y = lerp(xa, xb, k), lerp(ya, yb, k)
            break
    for tk, xk, yk, click in path:
        if click and tk <= t < tk + 0.3:
            k = (t - tk) / 0.3
            rr = (0.015 + 0.04 * k) * W
            ring = Image.new("RGBA", (int(rr * 2 + 8), int(rr * 2 + 8)))
            ImageDraw.Draw(ring).ellipse([4, 4, rr * 2 + 4, rr * 2 + 4], fill=(255, 255, 255, int(110 * (1 - k))))
            jfx.place(can, ring, xk * W, yk * H, op_out)
    img = cursor_img(int(0.05 * W))
    o = jfx.prog(t, path[0][0], 4) * op_out
    jfx.place(can, img, x * W + img.width * 0.3, y * H + img.height * 0.32, o)


def mark(r, can, g, t, op):
    W, H = r.W, r.H
    if t < g["t"]:
        return
    k = jfx.prog(t, g["t"], g.get("dur", 12), "out_cubic")
    x0, y0, x1, y1 = g["rect"][0] * W, g["rect"][1] * H, g["rect"][2] * W, g["rect"][3] * H
    kind = g.get("kind", "ellipse")
    if kind == "ellipse":
        cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        pts = [(cx + rx * math.cos(-2.2 + a), cy + ry * math.sin(-2.2 + a)) for a in np.linspace(0, 2 * math.pi * 1.04 * k, 60)]
    elif kind == "strike":
        cy = (y0 + y1) / 2
        pts = [(x0, cy + (y1 - y0) * 0.08), (x0 + (x1 - x0) * k, cy - (y1 - y0) * 0.08 * (2 * k - 1))]
    elif kind == "underline":
        cx = (x0 + x1) / 2
        pts = [(cx - (cx - x0) * k, y1), (cx + (x1 - cx) * k, y1)]
    else:
        per = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
        L = [math.dist(a, b) for a, b in zip(per, per[1:])]
        left, pts = sum(L) * k, [per[0]]
        for (a, b), l in zip(zip(per, per[1:]), L):
            if left >= l:
                pts.append(b)
                left -= l
            else:
                u = left / l
                pts.append((lerp(a[0], b[0], u), lerp(a[1], b[1], u)))
                break
    col = RED if g.get("color", "red") == "red" else jfx.accent(r.acc)["hi"]
    _overlay(can, pts, col + (int(255 * op),), max(3, int(0.006 * W)), col)


def compare(r, can, g, t, op_out, bl_out):
    W, H = r.W, r.H
    w, h = int(g.get("w", 0.42) * W), int(g.get("h", 0.5) * W)
    for side, cx in (("left", 0.5 - g.get("dx", 0.235)), ("right", 0.5 + g.get("dx", 0.235))):
        col = g[side]
        if t < col["t"] - 0.05:
            continue
        good = col.get("tone", "good") == "good"
        lay = shell(w, h, int(0.03 * W), r.acc, "navy" if good else "dark").copy()
        m = margin(lay, w)
        pad = int(0.035 * W)
        cs = int(0.07 * W)
        circ = Image.new("RGBA", (cs, cs))
        ImageDraw.Draw(circ).ellipse([0, 0, cs - 1, cs - 1], fill=(GREEN if good else RED) + (255,))
        circ.alpha_composite(icon("check" if good else "cross", int(cs * 0.7)), (int(cs * 0.15), int(cs * 0.15)))
        lay.alpha_composite(circ, (m + pad, m + pad))
        ti = label(col["title"], 0.038 * W, 700)
        lay.alpha_composite(ti, (m + pad + cs + int(0.02 * W) - 12, m + pad + (cs - ti.height) // 2))
        y = m + pad + cs + int(0.035 * W)
        for text, it in col.get("items", []):
            if t < it - 0.02:
                break
            f = font("ui_mont", 0.03 * W, 600)
            for ln in wrap(text, f, w - 2 * pad):
                tx = label(ln, 0.03 * W, 600, (255, 255, 255), "ui_mont")
                lay.alpha_composite(wipe(tx, jfx.prog(t, it, 12, "out_cubic")), (m + pad - 12, y - 12))
                y += int(f.size * 1.25)
            y += int(0.018 * W)
        o, bl, s1, dy = jfx.state_G1(t, col["t"])
        jfx.place(can, lay, cx * W, (g["y"] + dy) * H, o * op_out, max(bl, bl_out), s1)


def draw(r, can, g, t, op_out, bl_out):
    typ = g["type"]
    if typ in LAYERS:
        place_layer(r, can, g, LAYERS[typ](r, g, t), t, op_out, bl_out)
    elif typ == "arrow":
        arrow(r, can, g, t, op_out)
    elif typ == "cards":
        cards(r, can, g, t, op_out, bl_out)
    elif typ == "toast":
        toast(r, can, g, t, op_out, bl_out)
    elif typ == "cursor":
        cursor(r, can, g, t, op_out)
    elif typ == "mark":
        mark(r, can, g, t, op_out)
    elif typ == "compare":
        compare(r, can, g, t, op_out, bl_out)
    elif typ == "headline":
        headline(r, can, g, t, op_out, bl_out)
    elif typ == "outline":
        outline(r, can, g, t, op_out, bl_out)
    elif typ == "scatter":
        scatter(r, can, g, t, op_out, bl_out)
