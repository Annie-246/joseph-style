"""Joseph Style audio mix: voice + lo-fi bed + SFX -> <root>/work/mix.wav and <root>/out/sfx_list.txt.

Usage: python -X utf8 mix.py <root> [edl.json] [out.wav]
With an explicit out.wav (app previews) out/sfx_list.txt is not written.
Reads edl.json "audio":
  voice: wav path (cut A-roll audio)
  music: {file, under_db (music RMS below voice RMS), lowpass_until (s, intro "pad" feel), lowpass_hz,
          dropouts [[a,b]], fade_out, credit}
  sfx: [{t, file, align (s of peak inside file), gain_db, rule, for, clip [a,b] optional}]
Music is flat (no ducking), per the style. Final loudness normalised to target LUFS.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 48000


def load(path, a=None, b=None):
    cmd = ["ffmpeg", "-v", "error"]
    if a is not None:
        cmd += ["-ss", str(a)]
    cmd += ["-i", str(path)]
    if b is not None:
        cmd += ["-t", str(b - (a or 0))]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def rms_db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


def lowpass(x, hz):
    from scipy.signal import butter, sosfilt
    sos = butter(4, hz, "low", fs=SR, output="sos")
    return sosfilt(sos, x, axis=0).astype(np.float32)


def main():
    root = Path(sys.argv[1])
    edl_path = Path(sys.argv[2]) if len(sys.argv) > 2 else root / "work" / "edl.json"
    out_wav = Path(sys.argv[3]) if len(sys.argv) > 3 else root / "work" / "mix.wav"
    edl = json.loads(edl_path.read_text(encoding="utf-8"))
    au = edl["audio"]
    voice = load(root / au["voice"])
    n = len(voice)
    speech = voice[np.abs(voice).max(1) > 0.02]
    v_db = rms_db(speech) if len(speech) else rms_db(voice)

    m = au["music"]
    mus = load(root / m["file"])
    reps = int(np.ceil(n / len(mus)))
    mus = np.tile(mus, (reps, 1))[:n]
    mus *= 10 ** ((v_db - m.get("under_db", 15) - rms_db(mus)) / 20)
    lu = int(m.get("lowpass_until", 0) * SR)
    if lu:
        lp = lowpass(mus, m.get("lowpass_hz", 500))
        xf = int(0.25 * SR)
        k = np.clip((np.arange(n) - lu) / xf, 0, 1)[:, None]
        mus = lp * (1 - k) + mus * k
    for a, b in m.get("dropouts", []):
        ia, ib = int(a * SR), int(b * SR)
        f = int(0.04 * SR)
        mus[ia:ib] = 0
        mus[max(0, ia - f):ia] *= np.linspace(1, 0, min(f, ia))[:, None]
        mus[ib:ib + f] *= np.linspace(0, 1, len(mus[ib:ib + f]))[:, None]
    fo = int(m.get("fade_out", 1.5) * SR)
    mus[-fo:] *= np.linspace(1, 0, fo)[:, None]

    fx = np.zeros_like(voice)
    lines = []
    for s in sorted(au.get("sfx", []), key=lambda s: s["t"]):
        clip = s.get("clip")
        x = load(root / s["file"], *(clip or (None, None)))
        x *= 10 ** ((v_db + s.get("gain_db", -10) - rms_db(x[np.abs(x).max(1) > 1e-3] if (np.abs(x).max(1) > 1e-3).any() else x)) / 20)
        start = s["t"] - s.get("align", 0.0)
        i0 = int(round(start * SR))
        if i0 < 0:
            x, i0 = x[-i0:], 0
        x = x[: max(0, n - i0)]
        fx[i0:i0 + len(x)] += x
        mm, ss = divmod(s["t"], 60)
        lines.append(f"{int(mm):02d}:{ss:05.2f}  {Path(s['file']).name:38s} {s['rule']:4s} {s.get('for', '')}")

    mix = voice + mus + fx
    tmp = out_wav.with_name(out_wav.stem + "_raw.wav")
    sf.write(tmp, mix, SR, subtype="FLOAT")
    tgt = au.get("target_lufs", -14.5)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                    f"loudnorm=I={tgt}:TP=-1.0:LRA=11", "-ar", str(SR), str(out_wav)], check=True)
    tmp.unlink(missing_ok=True)
    if len(sys.argv) > 3:
        print(f"voice {v_db:.1f} dBFS, {len(lines)} sfx -> {out_wav}")
        return
    (root / "out").mkdir(exist_ok=True)
    head = [f"Music: {m.get('credit', m['file'])}", f"Music level: {m.get('under_db', 15)} dB under voice, no ducking;"
            f" intro low-passed until {m.get('lowpass_until', 0)} s; dropouts {m.get('dropouts', [])}", "",
            "time      file                                   rule event"]
    (root / "out" / "sfx_list.txt").write_text("\n".join(head + lines) + "\n", encoding="utf-8")
    print(f"voice {v_db:.1f} dBFS, {len(lines)} sfx -> work/mix.wav, out/sfx_list.txt")


if __name__ == "__main__":
    main()
