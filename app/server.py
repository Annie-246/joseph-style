"""Joseph Style plan app: local web UI to compare pre-rendered options per section, edit them and assemble the video.

Usage: python -X utf8 server.py "<project root>" [port]
Data: <root>/work/plan.json (see PLAN_SCHEMA.md). Previews: <root>/work/app/previews/<sec>_<opt>.mp4 (+ .json hash).
"""
import json
import mimetypes
import re
import shutil
import subprocess
import sys
import threading
import time
import traceback
import uuid
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

APP = Path(__file__).resolve().parent
SK = APP.parent
sys.path.insert(0, str(APP))
import plan_lib as pl  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
PORT = next((int(a) for a in sys.argv[2:] if a.isdigit()), 8765)
WORK = ROOT / "work" / "app"
PREV = WORK / "previews"
for d in (WORK, PREV, WORK / "edl", WORK / "tmp", WORK / "stills", WORK / "logs"):
    d.mkdir(parents=True, exist_ok=True)
PY = [sys.executable, "-X", "utf8"]
RENDER, MIX = str(SK / "scripts" / "render.py"), str(SK / "scripts" / "mix.py")
MATTE = str(SK / "scripts" / "matte.py")
LOCK = threading.RLock()
MATTE_LOCK = threading.Lock()  # the segmentation model is too big to load in parallel workers
JOBS = {}
POOL = ThreadPoolExecutor(max_workers=2)  # more ran out of RAM next to a heavy browser; wait_for_memory gates each job
FINAL_POOL = ThreadPoolExecutor(max_workers=4)


def read_plan():
    with LOCK:
        return pl.load(ROOT)


def mutate(fn):
    with LOCK:
        plan = pl.load(ROOT)
        res = fn(plan)
        pl.save(ROOT, plan)
        return res


# ------------------------------------------------------------------ jobs
def new_job(kind, **kw):
    jid = uuid.uuid4().hex[:8]
    JOBS[jid] = dict(id=jid, kind=kind, status="queued", progress=0.0, msg="", started=time.time(), **kw)
    return JOBS[jid]


def free_commit_gb():
    """Commit memory Windows can still hand out (what 'bad allocation' / MemoryError actually run out of)."""
    import ctypes

    class MS(ctypes.Structure):
        _fields_ = [(n, ctypes.c_ulonglong if n != "dwLength" and n != "dwMemoryLoad" else ctypes.c_ulong)
                    for n in ("dwLength", "dwMemoryLoad", "ullTotalPhys", "ullAvailPhys", "ullTotalPageFile",
                              "ullAvailPageFile", "ullTotalVirtual", "ullAvailVirtual", "ullAvailExtendedVirtual")]
    m = MS()
    m.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPageFile / 2 ** 30


def wait_for_memory(job, need_gb=1.5, timeout=600):
    t0 = time.time()
    while free_commit_gb() < need_gb and time.time() - t0 < timeout:
        job["msg"] = f"Chờ RAM trống (còn {free_commit_gb():.1f} GB)"
        time.sleep(4)
    job["msg"] = ""


def run_logged(cmd, job, log, span=(0.0, 1.0)):
    """Run a subprocess, mapping its 'PROGRESS i n' lines onto job progress within span."""
    with open(log, "a", encoding="utf-8") as lf:
        lf.write("\n$ " + " ".join(cmd) + "\n")
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                             errors="replace", cwd=str(ROOT))
        for line in p.stdout:
            lf.write(line)
            m = re.match(r"PROGRESS (\d+) (\d+)", line)
            if m and job is not None:
                job["progress"] = span[0] + (span[1] - span[0]) * int(m.group(1)) / max(1, int(m.group(2)))
        if p.wait():
            raise RuntimeError(f"{Path(cmd[3] if len(cmd) > 3 else cmd[0]).name} failed, see {log}")


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True, capture_output=True)


def ensure_matte(edl, t0, t1, log):
    """Person matte for cardcam worlds, computed serially before any parallel render reads it."""
    spans = [(max(g["t"], t0), min(g["out"], t1)) for g in edl.get("graphics", [])
             if ((g["type"] == "world" and g.get("kind") == "cardcam") or (g["type"] == "marquee" and g.get("behind_person")))
             and g["out"] > t0 and g["t"] < t1]
    if spans:
        with MATTE_LOCK:
            run_logged(PY + [MATTE, str(ROOT)] + [f"{x:.3f}" for sp in spans for x in sp], None, log)


def preview_state(plan, sec, opt):
    h = pl.digest(pl.preview_edl(plan, sec["id"], opt["id"]))
    side = PREV / f"{sec['id']}_{opt['id']}.json"
    done = side.exists() and json.loads(side.read_text())["hash"] == h
    return h, done


def active_job(kind, **match):
    return next((j for j in JOBS.values() if j["kind"] == kind and j["status"] in ("queued", "running")
                 and all(j.get(k) == v for k, v in match.items())), None)


def enqueue_preview(sid, oid):
    plan = read_plan()
    sec, opt = pl.section(plan, sid), pl.option(plan, sid, oid)
    h, done = preview_state(plan, sec, opt)
    if done or active_job("preview", sec=sid, opt=oid, hash=h):
        return
    job = new_job("preview", sec=sid, opt=oid, hash=h)
    POOL.submit(do_preview, job)


def do_preview(job):
    job["status"] = "running"
    sid, oid = job["sec"], job["opt"]
    tag = f"{sid}_{oid}_{job['hash']}"
    log = WORK / "logs" / f"{sid}_{oid}.log"
    try:
        plan = read_plan()
        sec = pl.section(plan, sid)
        edl = pl.preview_edl(plan, sid, oid)
        if pl.digest(edl) != job["hash"]:
            job.update(status="done", msg="superseded")
            enqueue_preview(sid, oid)
            return
        ep = WORK / "edl" / f"{tag}.json"
        ep.write_text(json.dumps(edl, ensure_ascii=False), encoding="utf-8")
        vid, wav = WORK / "tmp" / f"{tag}.mp4", WORK / "tmp" / f"{tag}.wav"
        t0, t1 = sec["t0"], sec["t1"]
        wait_for_memory(job)
        job["msg"] = "Đang tách nền người"
        ensure_matte(edl, t0, t1, log)
        job["msg"] = ""
        run_logged(PY + [RENDER, str(ROOT), str(vid), f"{t0:.3f}", f"{t1:.3f}", "--edl", str(ep)], job, log, (0, 0.9))
        run_logged(PY + [MIX, str(ROOT), str(ep), str(wav)], None, log)
        out = PREV / f"{sid}_{oid}.mp4"
        ffmpeg("-i", str(vid), "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", str(wav), "-map", "0:v", "-map", "1:a",
               "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out))
        ffmpeg("-ss", f"{min(1.5, (t1 - t0) / 2):.2f}", "-i", str(out), "-frames:v", "1", "-q:v", "4", str(PREV / f"{sid}_{oid}.jpg"))
        (PREV / f"{sid}_{oid}.json").write_text(json.dumps({"hash": job["hash"]}))
        vid.unlink(missing_ok=True)
        wav.unlink(missing_ok=True)
        job.update(status="done", progress=1.0)
    except Exception as e:  # noqa: BLE001  (surface any failure in the UI)
        oom = any(k in log.read_text(encoding="utf-8", errors="replace")[-3000:] for k in ("MemoryError", "bad allocation", "Memory allocation"))
        if oom and job.get("tries", 0) < 6:  # transient: another process held the RAM; retry instead of showing an error
            time.sleep(15)
            retry = new_job("preview", sec=sid, opt=oid, hash=job["hash"], tries=job.get("tries", 0) + 1)
            job.update(status="done", msg="retried")
            POOL.submit(do_preview, retry)
            return
        job.update(status="error", msg=str(e))
        traceback.print_exc()
        return
    enqueue_preview(sid, oid)  # the plan may have changed while this job rendered


def enqueue_all_stale():
    plan = read_plan()
    for s in plan["sections"]:
        order = sorted(s["options"], key=lambda o: o["id"] != s.get("choice"))  # chosen option renders first
        for o in order:
            enqueue_preview(s["id"], o["id"])


# ------------------------------------------------------------------ notes -> claude -p
NOTE_PROMPT = """You are editing one option of a Joseph Style video edit plan in this project folder.
Plan file: work/plan.json. Schema: {schema}. Element types and animation ids: {edl_schema}.
Word timings of the voice (output timeline, seconds): work/words_out.json ("words": [start, end, text]).

Change ONLY sections[id="{sid}"].options[id="{oid}"] (its "edl", and "label"/"why"/"tags" if the idea changes)
so it satisfies this note from the user (Vietnamese):
<<<
{note}
>>>
Section "{title}" spans {t0:.2f}-{t1:.2f} s. Keep every time inside that span. Keep work/plan.json valid JSON.
Do not render anything and do not touch other sections, settings or base.
Finish with ONE short Vietnamese sentence saying what you changed."""


def do_note(job):
    job["status"] = "running"
    sid, oid = job["sec"], job["opt"]
    log = WORK / "logs" / f"note_{sid}_{oid}.log"
    bak = WORK / "plan.bak.json"
    try:
        plan = read_plan()
        sec = pl.section(plan, sid)
        shutil.copy(ROOT / "work" / "plan.json", bak)
        prompt = NOTE_PROMPT.format(schema=APP / "PLAN_SCHEMA.md", edl_schema=SK / "references" / "edl-schema.md",
                                    sid=sid, oid=oid, note=job["note"], title=sec["title"], t0=sec["t0"], t1=sec["t1"])
        exe = shutil.which("claude") or "claude"
        p = subprocess.run([exe, "-p", "--permission-mode", "acceptEdits", "--allowedTools", "Read,Edit,Write,Grep,Glob"],
                           input=prompt, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           cwd=str(ROOT), timeout=900)
        log.write_text(prompt + "\n\n---\n" + p.stdout + "\n" + p.stderr, encoding="utf-8")
        try:
            new = read_plan()
            pl.option(new, sid, oid)
            pl.preview_edl(new, sid, oid)
        except Exception as e:  # noqa: BLE001  (Claude left the plan broken: roll back)
            shutil.copy(bak, ROOT / "work" / "plan.json")
            raise RuntimeError(f"Plan hỏng sau khi AI sửa, đã khôi phục bản cũ ({e})")
        if p.returncode:
            raise RuntimeError(f"claude thoát mã {p.returncode}: {p.stderr[-300:]}")
        reply = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else "(AI không trả lời)"

        def add_log(plan):
            pl.option(plan, sid, oid).setdefault("notes", []).append({"note": job["note"], "reply": reply, "at": time.strftime("%H:%M")})
        mutate(add_log)
        job.update(status="done", progress=1.0, msg=reply)
        enqueue_preview(sid, oid)
    except Exception as e:  # noqa: BLE001
        job.update(status="error", msg=str(e))
        traceback.print_exc()


# ------------------------------------------------------------------ final assembly
def next_output(name):
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    p, v = out / f"{name}.mp4", 2
    while p.exists():
        p, v = out / f"{name} (v{v}).mp4", v + 1
    return p


def beat_sheet(plan):
    rows = ["# Bảng phân cảnh (phương án đã chốt)", "", "| Đoạn | Thời gian | Phương án | Ghi chú |", "|---|---|---|---|"]
    for s in plan["sections"]:
        o = pl.option(plan, s["id"], s["choice"])
        rows.append(f"| {s['title']} | {s['t0']:.2f}–{s['t1']:.2f} s | {o['label']} | {', '.join(o.get('tags', []))} |")
    return "\n".join(rows) + "\n"


def do_final(job):
    job["status"] = "running"
    log = WORK / "logs" / "final.log"
    try:
        plan = read_plan()
        picks = {s["id"]: s["choice"] for s in plan["sections"]}
        edl = pl.compose(plan, picks, pl.FINAL_SIZE)
        ep = ROOT / "work" / "edl_final.json"
        ep.write_text(json.dumps(edl, ensure_ascii=False, indent=1), encoding="utf-8")
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(ROOT / "work" / "aroll.mp4")], capture_output=True, text=True).stdout)
        job["msg"] = "Đang tách nền người"
        ensure_matte(edl, 0, dur, log)
        job["msg"] = ""
        n = int(dur * 30)
        bounds = [round(n * k / 4) / 30 for k in range(5)]
        parts = [WORK / "tmp" / f"final_{k}.mp4" for k in range(4)]
        sub = [dict(progress=0.0) for _ in range(4)]

        def chunk(k):
            run_logged(PY + [RENDER, str(ROOT), str(parts[k]), f"{bounds[k]:.4f}", f"{bounds[k + 1]:.4f}", "--edl", str(ep)],
                       sub[k], log)

        futs = [FINAL_POOL.submit(chunk, k) for k in range(4)]
        while not all(f.done() for f in futs):
            job["progress"] = 0.9 * sum(s["progress"] for s in sub) / 4
            time.sleep(1)
        for f in futs:
            f.result()
        job["msg"] = "Đang trộn âm thanh"
        run_logged(PY + [MIX, str(ROOT), str(ep)], None, log)
        lst = WORK / "tmp" / "final_list.txt"
        lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
        out = next_output(plan["name"])
        ffmpeg("-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(ROOT / "work" / "mix.wav"), "-map", "0:v", "-map", "1:a",
               "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out))
        (ROOT / "out" / "bang-phan-canh.md").write_text(beat_sheet(plan), encoding="utf-8")
        for p in parts:
            p.unlink(missing_ok=True)
        job.update(status="done", progress=1.0, msg=str(out.relative_to(ROOT)), out=str(out.relative_to(ROOT).as_posix()))
    except Exception as e:  # noqa: BLE001
        job.update(status="error", msg=str(e))
        traceback.print_exc()


# ------------------------------------------------------------------ API
def state():
    plan = read_plan()
    secs = []
    for s in plan["sections"]:
        opts = []
        for o in s["options"]:
            h, done = preview_state(plan, s, o)
            j = active_job("preview", sec=s["id"], opt=o["id"])
            nj = active_job("note", sec=s["id"], opt=o["id"])
            err = next((x["msg"] for x in JOBS.values() if x["kind"] in ("preview", "note") and x.get("sec") == s["id"]
                        and x.get("opt") == o["id"] and x["status"] == "error"), None)
            prev = PREV / f"{s['id']}_{o['id']}.mp4"
            opts.append({k: o.get(k) for k in ("id", "label", "why", "tags", "notes")} | {
                "fresh": done, "has_video": prev.exists(),
                "video": f"/files/work/app/previews/{s['id']}_{o['id']}.mp4?v={h if done else 'old'}",
                "job": j and {"status": j["status"], "progress": j["progress"]},
                "note_job": nj and {"status": nj["status"]}, "error": None if done else err,
                "crowded": pl.crowded(o["edl"]), "rushed": pl.rushed(o["edl"])})
        secs.append({k: s.get(k) for k in ("id", "title", "t0", "t1", "script", "choice")} | {"options": opts})
    fj = max((j for j in JOBS.values() if j["kind"] == "final"), key=lambda j: j["started"], default=None)
    running = sum(1 for j in JOBS.values() if j["kind"] == "preview" and j["status"] in ("queued", "running"))
    return {"name": plan["name"], "settings": plan["settings"], "sections": secs, "queue": running,
            "final": fj and {k: fj.get(k) for k in ("status", "progress", "msg", "out")}}


def api(path, body):
    if path == "/api/state":
        return state()
    if path == "/api/choose":
        mutate(lambda p: pl.section(p, body["sec"]).update(choice=body["opt"]))
        enqueue_preview(body["sec"], body["opt"])
        return {"ok": True}
    if path == "/api/settings":
        mutate(lambda p: p["settings"].update(body["settings"]))
        enqueue_all_stale()
        return {"ok": True}
    if path == "/api/render":
        if body.get("sec"):
            enqueue_preview(body["sec"], body["opt"])
        else:
            enqueue_all_stale()
        return {"ok": True}
    if path == "/api/fields":
        plan = read_plan()
        return {"groups": pl.text_fields(pl.option(plan, body["sec"], body["opt"])["edl"])}
    if path == "/api/edit":
        def apply(p):
            e = pl.option(p, body["sec"], body["opt"])["edl"]
            for path_, value in body["edits"]:
                pl.set_path(e, path_, value)
        mutate(apply)
        enqueue_preview(body["sec"], body["opt"])
        return {"ok": True}
    if path == "/api/still":
        plan = read_plan()
        sid, oid, t = body["sec"], body["opt"], float(body["t"])
        edl = pl.preview_edl(plan, sid, oid)
        tag = f"{sid}_{oid}_{pl.digest(edl)}_{t:.2f}"
        png = WORK / "stills" / f"{tag}.png"
        if not png.exists():
            ensure_matte(edl, t, t + 0.04, WORK / "logs" / "stills.log")
            ep = WORK / "edl" / f"still_{tag}.json"
            ep.write_text(json.dumps(edl, ensure_ascii=False), encoding="utf-8")
            run_logged(PY + [RENDER, str(ROOT), str(png), f"{t:.3f}", "--edl", str(ep)], None, WORK / "logs" / "stills.log")
        return {"url": f"/files/work/app/stills/{png.name}", "handles": pl.handles(pl.option(plan, sid, oid)["edl"], t)}
    if path == "/api/note":
        if active_job("note", sec=body["sec"], opt=body["opt"]):
            return {"ok": False, "msg": "AI đang sửa phương án này"}
        job = new_job("note", sec=body["sec"], opt=body["opt"], note=body["note"])
        threading.Thread(target=do_note, args=(job,), daemon=True).start()
        return {"ok": True}
    if path == "/api/final":
        if active_job("final"):
            return {"ok": False, "msg": "Đang ghép rồi"}
        plan = read_plan()
        missing = [s["title"] for s in plan["sections"] if not s.get("choice")]
        if missing:
            return {"ok": False, "msg": "Chưa chọn: " + ", ".join(missing)}
        job = new_job("final")
        threading.Thread(target=do_final, args=(job,), daemon=True).start()
        return {"ok": True}
    raise KeyError(path)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj, code=200):
        data = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        try:
            self._json(api(urlparse(self.path).path, body))
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            self._json({"ok": False, "msg": str(e)}, 500)

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path == "/":
            return self._file(APP / "index.html")
        if path == "/api/state":
            return self._json(state())
        if path.startswith("/files/"):
            f = (ROOT / path[len("/files/"):]).resolve()
            if ROOT in f.parents and f.is_file():
                return self._file(f)
        self.send_error(404)

    def _file(self, f):
        size = f.stat().st_size
        ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        rng = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        a, b = 0, size - 1
        if rng and (rng.group(1) or rng.group(2)):
            if rng.group(1):
                a = int(rng.group(1))
                b = int(rng.group(2)) if rng.group(2) else size - 1
            else:
                a = size - int(rng.group(2))
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype + ("; charset=utf-8" if ctype.startswith("text/") else ""))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(b - a + 1))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        with open(f, "rb") as fh:
            fh.seek(a)
            left = b - a + 1
            try:
                while left > 0:
                    chunk = fh.read(min(1 << 20, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
            except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
                pass


def main():
    enqueue_all_stale()
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://localhost:{PORT}/"
    print("Joseph Style plan app:", url, "|", ROOT)
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    srv.serve_forever()


if __name__ == "__main__":
    main()
