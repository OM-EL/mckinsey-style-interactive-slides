#!/usr/bin/env python3
"""Open a deck, a map or a figure page in a real browser at desk and phone widths:
screenshots to look at, and a report of what a picture does not show.

usage: shoot.py <file.html[#hash]> [more files or hashes...] [--all] [--widths 1440,390]
                [--height 1000] [--scale 1] [--pdf] [--wait 3000] [--out shots/]

Each target is loaded fresh (a hash-only change does not reload a page), so
`deck.html#s3` and `map.html#path/release` are separate shots.

  --all      every sheet of each deck named without a hash, not only its first
  --pdf      also write the print version of each file (A4, as a browser prints it),
             to check that every sheet reads complete on paper
  --scale 2  twice the pixels, to read small labels

Under each shot it reports, when there is something to report:
  ERROR  a script error on the page (the runtime stopped, or an inline script is broken)
  WARN   the page is wider than the window at that width, so it pans sideways: the
         element that pushes it out is named
  WARN   a 16:9 slide whose content is taller than the slide
  note   anything else the page wrote to the console
Exit 1 when a shot failed or a script error was found.

Uses Google Chrome or Chromium in headless mode; set CHROME=/path/to/chrome if it is
not found. The page is loaded in a frame of exactly the asked size: a headless Chrome
window is never narrower than about 500px, so shooting a 390px window directly gives
a 500px layout cut at 390px, where text looks clipped and phone styles never apply.
"""
import argparse, html, json, os, pathlib, re, shutil, subprocess, sys, tempfile
from html.parser import HTMLParser

CANDIDATES = [
    os.environ.get("CHROME", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome") or "", shutil.which("google-chrome-stable") or "",
    shutil.which("chromium") or "", shutil.which("chromium-browser") or "",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]
MARK = "SHOOT-PROBE "
# The frame page: the target at the asked size, then a look inside it once it has settled.
# The page is "too wide" only when it scrolls sideways as a whole; a figure or a table that
# scrolls inside its own box is fine, and so is decoration clipped by its parent.
FRAME = """<!DOCTYPE html><html><head><meta charset="UTF-8"><title>shot</title></head>
<body style="margin:0;background:#fff;overflow:hidden">
<iframe id="f" src="__SRC__" style="display:block;border:0;width:__W__px;height:__H__px"></iframe>
<script>
(function () {
  var f = document.getElementById("f");
  function name(el) {
    var c = typeof el.className === "string" ? el.className.trim().split(/\\s+/).filter(Boolean).slice(0, 3) : [];
    return el.tagName.toLowerCase() + (el.id ? "#" + el.id : "") + (c.length ? "." + c.join(".") : "");
  }
  function probe() {
    var out = {};
    try {
      var d = f.contentDocument, w = f.contentWindow, vw = w.innerWidth, wide = [], seen = [];
      out.vw = vw;
      out.sw = Math.max(d.documentElement.scrollWidth, d.body ? d.body.scrollWidth : 0);
      if (out.sw > vw + 1) {
        var all = d.body.querySelectorAll("*");
        for (var i = 0; i < all.length && wide.length < 3; i++) {
          var el = all[i], r = el.getBoundingClientRect();
          if (!r.width || !r.height || r.right <= vw + 1) continue;
          if (seen.indexOf(el.parentElement) > -1) { seen.push(el); continue; }   // name the outermost one only
          var held = false;
          for (var p = el; p && p !== d.body && !held; p = p.parentElement) {
            var cs = w.getComputedStyle(p);
            held = cs.position === "fixed" || (p !== el && /auto|scroll|hidden|clip/.test(cs.overflowX));
          }
          if (held) continue;
          seen.push(el); wide.push(name(el) + " (" + Math.round(r.right) + "px)");
        }
      }
      out.wide = wide;
      out.slides = [].map.call(d.querySelectorAll(".slide[data-overflow]"), function (s) { return s.id || "?"; });
    } catch (e) { out.err = String(e); }
    console.log("__MARK__" + JSON.stringify(out));
  }
  f.addEventListener("load", function () { setTimeout(probe, __SETTLE__); });
})();
</script></body></html>
"""
# a console line in Chrome's log: [pid:tid:date:LEVEL:CONSOLE:12] "message", source: url (12)
CONSOLE = re.compile(r'\[[^\]\n]*CONSOLE[^\]\n]*\]\s"(.*?)", source: (\S*) \((\d+)\)', re.S)


class Sheets(HTMLParser):
    """The ids of a deck's sheets, in order."""

    def __init__(self):
        super().__init__()
        self.ids = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if ("data-step" in a or "data-section" in a) and a.get("id"):
            self.ids.append(a["id"])


def chrome():
    for c in CANDIDATES:
        if c and os.path.exists(c):
            return c
    sys.exit("Chrome not found: set CHROME=/path/to/chrome")


def run(exe, prof, args, made):
    """Run headless Chrome once. Returns (it wrote the file it was asked for, its log)."""
    if made.exists():
        made.unlink()   # a stale file must not pass for a new one
    try:
        p = subprocess.run([exe, "--headless=new", f"--user-data-dir={prof}", "--hide-scrollbars", "--disable-gpu",
                            "--no-first-run", "--no-default-browser-check", "--enable-logging=stderr", "--v=0"] + args,
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=False, timeout=180)
    except subprocess.TimeoutExpired:
        return False, ""
    return made.exists() and made.stat().st_size > 0, p.stderr.decode("utf-8", "replace")


def findings(log, width, frame_uri):
    """What the page said and how it fits: a list of (level, text)."""
    out, probe = [], None
    for msg, source, line in CONSOLE.findall(log):
        msg = msg.replace('\\"', '"')
        if source == frame_uri:
            if msg.startswith(MARK):
                try:
                    probe = json.loads(msg[len(MARK):])
                except ValueError:
                    pass
            continue
        where = f" ({source.rsplit('/', 1)[-1].split('#')[0]}:{line})" if source else ""
        if msg.startswith("Uncaught"):
            out.append(("ERROR", f"script: {msg}{where}"))
        elif msg.startswith("slide overflows"):
            continue   # reported below, once
        else:
            out.append(("note ", f"console: {msg}{where}"))
    if probe:
        if probe.get("sw", 0) > probe.get("vw", width) + 1:
            who = ": " + ", ".join(probe["wide"]) if probe.get("wide") else ""
            out.append(("WARN ", f"at {width}px the page is {probe['sw']}px wide and pans sideways{who}"))
        for s in probe.get("slides") or []:
            out.append(("WARN ", f"slide #{s} is taller than 16:9 at {width}px: cut text or move a part to the next slide"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="+", help="file.html or file.html#hash")
    ap.add_argument("--all", action="store_true", help="every sheet of each deck named without a hash")
    ap.add_argument("--widths", default="1440,390", help="viewport widths in px (default: 1440,390)")
    ap.add_argument("--height", type=int, default=1000, help="viewport height in px (default: 1000)")
    ap.add_argument("--scale", type=float, default=1, help="device pixel ratio: 2 for sharper shots")
    ap.add_argument("--pdf", action="store_true", help="also write the print version of each file")
    ap.add_argument("--wait", type=int, default=3000, help="time given to the page to settle, in ms (default: 3000)")
    ap.add_argument("--out", default="shots", help="where the shots go (default: shots/)")
    a = ap.parse_args()
    try:
        widths = [int(x) for x in a.widths.split(",") if x.strip()]
    except ValueError:
        sys.exit(f"--widths takes numbers separated by commas, got {a.widths!r}")
    targets = []
    for t in a.targets:
        path, _, frag = t.partition("#")
        src = pathlib.Path(path)
        if a.all and not frag and src.is_file():
            s = Sheets(); s.feed(src.read_text(encoding="utf-8", errors="replace"))
            targets += [(src, i) for i in s.ids] or [(src, "")]
        else:
            targets.append((src, frag))
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    exe, printed, n = chrome(), set(), {"shot": 0, "FAILED": 0, "ERROR": 0, "WARN ": 0, "note ": 0}
    with tempfile.TemporaryDirectory(prefix="shoot-") as tmp:
        prof, frame = pathlib.Path(tmp) / "profile", pathlib.Path(tmp) / "frame.html"
        for src, frag in targets:
            if not src.is_file():
                print(f"FAILED {src}: no such file"); n["FAILED"] += 1
                continue
            url = src.resolve().as_uri() + (("#" + frag) if frag else "")
            name = re.sub(r"[^a-z0-9]+", "-", (src.stem + "-" + frag).lower()).strip("-")
            for w in widths:
                png = (out / f"{name}-{w}.png").resolve()
                page = (FRAME.replace("__SRC__", html.escape(url, quote=True)).replace("__W__", str(w))
                        .replace("__H__", str(a.height)).replace("__MARK__", MARK)
                        .replace("__SETTLE__", str(max(100, min(800, a.wait // 3)))))
                frame.write_text(page, encoding="utf-8")
                ok, log = run(exe, prof, ["--allow-file-access-from-files", f"--window-size={w},{a.height}",
                                          f"--force-device-scale-factor={a.scale:g}", f"--virtual-time-budget={a.wait}",
                                          f"--screenshot={png}", frame.as_uri()], png)
                print(("shot " if ok else "FAILED ") + str(png))
                n["shot" if ok else "FAILED"] += 1
                for level, text in findings(log, w, frame.as_uri()):
                    print(f"  {level} {text}"); n[level] += 1
            if a.pdf and src.resolve() not in printed:
                printed.add(src.resolve())
                pdf = (out / f"{src.stem}.pdf").resolve()
                ok, _ = run(exe, prof, [f"--virtual-time-budget={a.wait}", "--no-pdf-header-footer",
                                        f"--print-to-pdf={pdf}", src.resolve().as_uri()], pdf)
                print(("print " if ok else "FAILED ") + str(pdf))
                n["FAILED"] += not ok
    print(f"{n['shot']} shots: {n['FAILED']} failed, {n['ERROR']} script errors, {n['WARN ']} warnings"
          + (f", {n['note ']} console notes" if n["note "] else ""))
    return 1 if n["FAILED"] or n["ERROR"] else 0


if __name__ == "__main__":
    sys.exit(main())
