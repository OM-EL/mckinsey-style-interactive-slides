#!/usr/bin/env python3
"""Turn a diagram made with the diagram-design skill into a deck figure.

usage: embed_figure.py <diagram.html | diagram.svg> <out.html> [--caption "…"] [--min 720]

1. If given an HTML file, extracts an inline-safe <svg> with diagram-design's own
   scripts/export_svg.py (scoped styles, prefixed <defs> ids), found in the installed
   plugin. If given an .svg, uses it as is.
2. Wraps it as <figure class="figbox dd"><div class="dd-scroll">svg</div><figcaption>…,
   so it scrolls inside its own box on a phone instead of shrinking below reading
   size, and fills the slide in a 16:9 sheet.
3. Checks the accessible-SVG contract (role="img", <title>, <desc>).

Include the result in a deck source with <!-- @include figures/<name>.html -->.
"""
import argparse, glob, os, re, subprocess, sys, tempfile


def export_svg(src):
    hits = sorted(glob.glob(os.path.expanduser('~/.claude/plugins/**/skills/diagram-design/scripts/export_svg.py'), recursive=True),
                  key=os.path.getmtime, reverse=True)
    if not hits:
        sys.exit('diagram-design is not installed. Export its SVG by hand, or pass an .svg file.')
    out = tempfile.NamedTemporaryFile(suffix='.svg', delete=False).name
    try:
        r = subprocess.run([sys.executable, hits[0], src, out], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        if r.returncode:
            sys.exit(f'diagram-design could not export {src}: {(r.stderr or "").strip().splitlines()[-1:] or r.returncode}')
        with open(out, encoding='utf-8') as f:
            return f.read()
    finally:
        if os.path.exists(out):
            os.remove(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--caption', default='')
    ap.add_argument('--min', type=int, default=0, help='min rendered width in px before scrolling (default: viewBox width x 0.75)')
    a = ap.parse_args()
    if not os.path.isfile(a.src):
        sys.exit(f'embed_figure: no diagram at {a.src}')
    if a.src.endswith('.svg'):
        with open(a.src, encoding='utf-8') as f:
            svg = f.read()
    else:
        svg = export_svg(a.src)
    svg = re.sub(r'^<\?xml[^>]*>\s*', '', svg.strip())
    if '<svg' not in svg:
        sys.exit(f'embed_figure: no <svg> found in {a.src}')
    m = re.search(r'viewBox="([\d.\s-]+)"', svg)
    vw = float(m.group(1).split()[2]) if m else 960
    problems = []
    if 'role="img"' not in svg: problems.append('no role="img"')
    if '<title' not in svg or '<desc' not in svg: problems.append('no <title>/<desc>')
    if re.search(r'font-size="?([0-9.]+)', svg):
        small = [float(x) for x in re.findall(r'font-size[:=]"?\s*([0-9.]+)px', svg) if float(x) < 7.5]
        if small: problems.append(f'{len(small)} labels under 7.5px in a {vw:.0f}px viewBox: they will read under 10px')
    for p in problems: print('warn:', p, file=sys.stderr)
    mn = a.min or int(vw * .75)
    cap = f'<figcaption class="figcap">{a.caption}</figcaption>' if a.caption else ''
    fig = (f'<figure class="figbox dd"><div class="dd-scroll" style="--dd-min:{mn}px;--dd-max:{vw:.0f}px">'
           f'{svg}</div>{cap}</figure>\n')
    if os.path.dirname(a.out):
        os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(fig)
    print(f'figure -> {a.out} (viewBox {vw:.0f}px, scrolls under {mn}px)')


if __name__ == '__main__':
    main()
