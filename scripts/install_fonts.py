"""Download Coolvetica Rg from the official source into assets/fonts (it may not be redistributed in this repo).

Usage: python scripts/install_fonts.py
Downloading means accepting the Typodermic Desktop EULA, which is saved next to the font.
"""
import hashlib
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

URL = "https://dl.dafont.com/dl/?f=coolvetica"
FONT = "Coolvetica Rg.otf"
SHA256 = "a7a9b31bc65d442ca97aa33dd588de36a4bb1f6105492a55bfb055ed86398546"
FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"


def main():
    target = FONT_DIR / FONT
    if target.exists():
        print(f"OK: {target} already installed")
        return
    request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        archive = zipfile.ZipFile(io.BytesIO(response.read()))
    data = archive.read(FONT)
    if hashlib.sha256(data).hexdigest() != SHA256:
        sys.exit("Downloaded font differs from the version this skill was measured with. "
                 "Check the new file, then update SHA256 and re-check typography.")
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    for name in archive.namelist():
        if name.endswith(".pdf"):
            (FONT_DIR / Path(name).name).write_bytes(archive.read(name))
    print(f"Installed {target}")


if __name__ == "__main__":
    main()
