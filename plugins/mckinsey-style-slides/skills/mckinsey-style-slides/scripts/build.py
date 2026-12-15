#!/usr/bin/env python3
"""Assemble a deck into one self-contained HTML file.

usage: build.py <source.html> <output.html>

Markers in the source:
  <!-- @css -->              inlines assets/studio-deck.css, then assets/studio-figure.css
  <!-- @js -->               inlines assets/studio-deck.js, studio-figure.js and studio-workshop.js
  <!-- @include path -->     inlines a file (path relative to the source, then to assets/)
The print footer placeholder {{FOOTER}} takes the <title> text.
Exit 1, with one line that says why, when the source or an include is missing.
"""
import re, sys, pathlib

if len(sys.argv) != 3 or sys.argv[1] in ('-h', '--help'):
    sys.exit(__doc__)
src, out = map(pathlib.Path, sys.argv[1:3])
assets = pathlib.Path(__file__).resolve().parent.parent / 'assets'
if not src.is_file():
    sys.exit(f'build: no source file at {src}')
if out.resolve() == src.resolve():
    sys.exit('build: the output is the source; give another name (deck.src.html -> deck.html)')
html = src.read_text(encoding='utf-8')
title = (re.search(r'<title>(.*?)</title>', html, re.S) or [None, 'Company X guide'])[1].strip()

def include(m):
    p = m.group(1).strip()
    for base in (src.parent, assets):
        f = base / p
        if f.is_file():
            return f.read_text(encoding='utf-8')
    sys.exit(f'build: include not found: {p} (looked next to {src.name}, then in assets/)')

css = (assets / 'studio-deck.css').read_text(encoding='utf-8').replace('{{FOOTER}}', title.replace('"', "'"))
css += '\n' + (assets / 'studio-figure.css').read_text(encoding='utf-8')
js = '\n'.join((assets / f).read_text(encoding='utf-8') for f in ('studio-deck.js', 'studio-figure.js', 'studio-workshop.js'))
if '</script' in js.lower():
    sys.exit('build: a runtime file contains "</script", which would end the inlined script early')
html = re.sub(r'<!--\s*@include\s+(.+?)\s*-->', include, html)
# a function as the replacement: the CSS and the JS are full of backslashes that re.sub would read as escapes
html, n_css = re.subn(r'<!--\s*@css\s*-->', lambda m: '<style>\n' + css + '</style>', html)
html, n_js = re.subn(r'<!--\s*@js\s*-->', lambda m: '<script>\n' + js + '</script>', html)
for n, mark, what in ((n_css, '@css', 'styles'), (n_js, '@js', 'runtime')):
    if n != 1:
        print(f'warn  the source has {n} <!-- {mark} --> markers, one is expected: the deck is built '
              f'{"without its" if not n else "with several copies of its"} {what}', file=sys.stderr)
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html, encoding='utf-8')
print(f'built {out} ({len(html)//1024} KB)')
