#!/usr/bin/env python3
"""Screenshot a deck, a map or a figure page at desk and phone widths, to look at it.

usage: shoot.py <file.html[#hash]> [more files or hashes...] [--widths 1440,390] [--height 1000] [--out shots/]

Each target is loaded fresh (a hash-only change does not reload a page), so
`deck.html#s3` and `map.html#path/release` are separate shots. Uses Google Chrome
or Chromium in headless mode; set CHROME=/path/to/chrome if it is not found.
"""
import argparse, os, pathlib, re, shutil, subprocess, sys, tempfile

CANDIDATES = [
    os.environ.get("CHROME", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("chromium-browser") or "",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def chrome():
    for c in CANDIDATES:
        if c and os.path.exists(c):
            return c
    sys.exit("Chrome not found: set CHROME=/path/to/chrome")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("targets", nargs="+")
    ap.add_argument("--widths", default="1440,390")
    ap.add_argument("--height", type=int, default=1000)
    ap.add_argument("--out", default="shots")
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    exe, prof = chrome(), tempfile.mkdtemp(prefix="shoot-")
    for t in a.targets:
        path, _, frag = t.partition("#")
        url = pathlib.Path(path).resolve().as_uri() + (("#" + frag) if frag else "")
        for w in (int(x) for x in a.widths.split(",")):
            name = re.sub(r"[^a-z0-9]+", "-", (pathlib.Path(path).stem + "-" + frag).lower()).strip("-")
            png = out / f"{name}-{w}.png"
            subprocess.run([exe, "--headless=new", f"--user-data-dir={prof}", "--hide-scrollbars", "--disable-gpu",
                            f"--window-size={w},{a.height}", "--virtual-time-budget=3000", f"--screenshot={png.resolve()}", url],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            print(("shot " if png.exists() else "FAILED ") + str(png))


if __name__ == "__main__":
    main()
