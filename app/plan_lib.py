"""plan.json -> edl.json composition plus the field/handle views the app edits. Schema: PLAN_SCHEMA.md."""
import copy
import hashlib
import json
from pathlib import Path

SANS_FONTS = {"coolvetica": "Coolvetica Rg.otf", "inter_black": "Inter-Black.ttf"}
SFX_LEVEL = {"full": 3, "medium": 2, "minimal": 1}
PREVIEW_SIZE = [540, 960]
FINAL_SIZE = [1080, 1920]
POS_TYPES = {"badge", "title", "image", "video", "comment", "text"}
TYPE_LABEL = {"badge": "Huy hiệu số", "title": "Tiêu đề", "image": "Ảnh", "video": "Video", "comment": "Ô bình luận",
              "text": "Dòng chữ", "bullets": "Gạch đầu dòng", "badge_row": "Hàng huy hiệu"}


def load(root):
    return json.loads((Path(root) / "work" / "plan.json").read_text(encoding="utf-8"))


def save(root, plan):
    p = Path(root) / "work" / "plan.json"
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)


def section(plan, sid):
    return next(s for s in plan["sections"] if s["id"] == sid)


def option(plan, sid, oid):
    return next(o for o in section(plan, sid)["options"] if o["id"] == oid)


def compose(plan, picks, size):
    """picks: {section_id: option_id}. Sections not in picks contribute nothing (plain speaker)."""
    st = plan["settings"]
    edl = copy.deepcopy(plan["base"])
    m = edl["meta"]
    m["size"] = list(size)
    m["accent"] = st["accent"]
    m["accent_face"] = st["accent_face"]
    m["fonts"] = {"block_sans": SANS_FONTS[st["sans"]]}
    m.setdefault("text_style", {}).update({"scale": st["scale"], "max_w_fit": st["max_w_fit"]})
    band = m.setdefault("grade", {}).setdefault("band", [0.40, 0.78, 0.70])
    band[2] = st["grade_band"]
    au = edl["audio"]
    au["music"]["under_db"] = st["music_under_db"]
    lvl = SFX_LEVEL[st["sfx"]]
    au["sfx"] = [s for s in au.get("sfx", []) if s.get("lvl", 1) <= lvl]
    for k in ("text", "graphics", "camera", "blur_cuts", "reentry"):
        edl.setdefault(k, [])
    for s in plan["sections"]:
        oid = picks.get(s["id"])
        if not oid:
            continue
        o = option(plan, s["id"], oid)["edl"]
        for k in ("text", "graphics", "camera", "blur_cuts", "reentry"):
            edl[k] += copy.deepcopy(o.get(k, []))
        au["sfx"] += [copy.deepcopy(x) for x in o.get("sfx", []) if x.get("lvl", 2) <= lvl]
    if au["music"].get("off_under_worlds"):  # short-video SFX guide A4: music only under the talking head
        au["music"].setdefault("dropouts", [])
        au["music"]["dropouts"] += [[g["t"], g["out"]] for g in edl["graphics"]
                                    if g["type"] == "world" and g.get("kind") != "split"]
    return edl


def digest(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def preview_edl(plan, sid, oid):
    return compose(plan, {sid: oid}, PREVIEW_SIZE)


# ------------------------------------------------------------------ editable views
def get_path(obj, path):
    for k in path:
        obj = obj[k]
    return obj


def set_path(obj, path, value):
    get_path(obj, path[:-1])[path[-1]] = value


def _is_word(c):
    return isinstance(c, list) and len(c) >= 3 and isinstance(c[0], str) and isinstance(c[1], str)


def _block_words(lines, prefix):
    out = []
    for li, line in enumerate(lines):
        for ci, c in enumerate(line):
            if isinstance(c, dict) and "stack" in c:
                for ri, row in enumerate(c["stack"]):
                    for wi, w in enumerate(row):
                        out.append({"path": prefix + [li, ci, "stack", ri, wi, 0], "value": w[0], "tier": w[1], "t": w[2]})
            elif _is_word(c):
                out.append({"path": prefix + [li, ci, 0], "value": c[0], "tier": c[1], "t": c[2]})
    return out


def block_t0(b):
    return min(f["t"] for f in _block_words(b["lines"], []))


def _graphic_fields(g, prefix):
    typ = g["type"]
    if typ == "world":
        return [x for j, c in enumerate(g.get("children", [])) for x in _graphic_fields(c, prefix + ["children", j])]
    f = []
    if typ in ("title", "text", "comment"):
        f.append({"path": prefix + ["text"], "value": g["text"]})
    if typ == "title" and g.get("sub"):
        f.append({"path": prefix + ["sub"], "value": g["sub"]})
    if typ == "bullets":
        f += [{"path": prefix + ["items", j, 0], "value": it[0]} for j, it in enumerate(g["items"])]
    return [{"label": TYPE_LABEL.get(typ, typ), "t": g["t"], "fields": f}] if f else []


def text_fields(edl):
    """Groups of editable strings in one option's edl, in time order."""
    groups = []
    for i, b in enumerate(edl.get("text", [])):
        if b["mode"] == "BLOCK":
            ws = _block_words(b["lines"], ["text", i, "lines"])
            groups.append({"label": "Khối chữ", "t": min(w["t"] for w in ws), "fields": ws})
        elif b["mode"] == "SINGLE":
            groups.append({"label": "Chữ từng cụm", "t": b["words"][0][1],
                           "fields": [{"path": ["text", i, "words", j, 0], "value": w[0], "t": w[1]} for j, w in enumerate(b["words"])]})
    for i, g in enumerate(edl.get("graphics", [])):
        groups += _graphic_fields(g, ["graphics", i])
    return sorted(groups, key=lambda g: g["t"])


def _graphic_handles(g, prefix, t, out):
    if not (g["t"] - 0.05 <= t < g.get("out", 1e9)):
        return
    typ = g["type"]
    if typ == "world":
        for j, c in enumerate(g.get("children", [])):
            _graphic_handles(c, prefix + ["children", j], t, out)
    elif typ in POS_TYPES:
        name = g.get("text") or Path(g.get("src", "")).name or f"#{g.get('n', '')}"
        out.append({"path": prefix + ["pos"], "kind": "pos", "x": g["pos"][0], "y": g["pos"][1],
                    "label": f"{TYPE_LABEL[typ]}: {name}"[:40]})
    elif typ == "bullets":
        out.append({"path": prefix, "kind": "xy_keys", "x": g["x"], "y": g["y"], "label": "Gạch đầu dòng (điểm đầu)"})
    elif typ == "badge_row":
        out.append({"path": prefix + ["y"], "kind": "y", "x": 0.5, "y": g["y"], "label": "Hàng huy hiệu"})


def handles(edl, t):
    """Draggable anchors of every element visible at output time t."""
    out = []
    for i, b in enumerate(edl.get("text", [])):
        if b["mode"] == "BLOCK" and block_t0(b) - 0.2 <= t < b["clear"]:
            c = b.get("center", [0.5, 0.64])
            first = _block_words(b["lines"], [])[0]["value"]
            out.append({"path": ["text", i, "center"], "kind": "pos", "x": c[0], "y": c[1], "label": f"Khối chữ: {first}…"})
        elif b["mode"] == "SINGLE" and any(a <= t < z for _, a, z in b["words"]):
            out.append({"path": ["text", i, "y"], "kind": "y", "x": 0.5, "y": b.get("y", 0.66), "label": "Chữ từng cụm"})
    for i, g in enumerate(edl.get("graphics", [])):
        _graphic_handles(g, ["graphics", i], t, out)
    return out


# ------------------------------------------------------------------ frame budget (references/illustration.md §1)
MAX_PER_FRAME = 3  # main visual areas ("mảng chính") per illustration frame
UNCOUNTED = {"cursor", "headline", "text", "title", "outline", "mark"}  # type and annotations ride on top of the areas


def crowded(edl, step=0.1):
    """[(t, n)] for the first moment of every stretch where a world shows more than MAX_PER_FRAME main areas.
    Children sharing a "group" (e.g. icon + arrow + icon of one diagram) count as one area."""
    out, prev = [], False
    for w in edl.get("graphics", []):
        if w["type"] != "world":
            continue
        t = w["t"]
        while t < w["out"]:
            groups = {c.get("group", i) for i, c in enumerate(w.get("children", []))
                      if c["type"] not in UNCOUNTED and c["t"] <= t < c.get("out", w["out"])}
            bad = len(groups) > MAX_PER_FRAME
            if bad and not prev:
                out.append((round(t, 2), len(groups)))
            prev = bad
            t += step
    return out


MIN_HOLD = 2.5  # seconds an area or a headline must stay on screen inside a world (user: per-phrase swaps felt rushed)
ANNOTATIONS = {"cursor", "mark"}


def rushed(edl):
    """[(t, kind, seconds)] for every area (group) or headline in a world that lives shorter than MIN_HOLD.
    Things cut short only by the world's own end are measured against the world length instead."""
    out = []
    for w in edl.get("graphics", []):
        if w["type"] != "world":
            continue
        spans = {}
        for i, c in enumerate(w.get("children", [])):
            if c["type"] in ANNOTATIONS:
                continue
            key = ("h", i) if c["type"] in ("headline", "outline") else c.get("group", ("a", i))
            a, b = c["t"], min(c.get("out", w["out"]), w["out"])
            lo, hi, typ = spans.get(key, (a, b, c["type"]))
            spans[key] = (min(lo, a), max(hi, b), typ)
        need = min(MIN_HOLD, (w["out"] - w["t"]) * 0.9)
        out += [(round(a, 2), typ, round(b - a, 2)) for a, b, typ in spans.values() if b - a < need]
    return sorted(out)
