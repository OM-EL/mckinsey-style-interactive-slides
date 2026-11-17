#!/usr/bin/env python3
"""Assemble a deck into one self-contained HTML file.

usage: build.py <source.html> <output.html>

Markers in the source:
  <!-- @css -->              inlines assets/studio-deck.css, then assets/studio-figure.css
  <!-- @js -->               inlines assets/studio-deck.js, studio-figure.js and studio-workshop.js
  <!-- @include path -->     inlines a file (path relative to the source, then to assets/)
The print footer placeholder {{FOOTER}} takes the <title> text.
"""
import re, sys, pathlib

src, out = map(pathlib.Path, sys.argv[1:3])
assets = pathlib.Path(__file__).resolve().parent.parent / 'assets'
html = src.read_text(encoding='utf-8')
title = (re.search(r'<title>(.*?)</title>', html, re.S) or [None, 'Company X guide'])[1].strip()

def include(m):
    p = m.group(1).strip()
    for base in (src.parent, assets):
        f = base / p
        if f.exists():
            return f.read_text(encoding='utf-8')
    sys.exit(f'include not found: {p}')

css = (assets / 'studio-deck.css').read_text(encoding='utf-8').replace('{{FOOTER}}', title.replace('"', "'"))
css += '\n' + (assets / 'studio-figure.css').read_text(encoding='utf-8')
js = '\n'.join((assets / f).read_text(encoding='utf-8') for f in ('studio-deck.js', 'studio-figure.js', 'studio-workshop.js'))
if '</script' in js.lower():
    sys.exit('a runtime file contains "</script", which would end the inlined script early')
html = re.sub(r'<!--\s*@include\s+(.+?)\s*-->', include, html)
html = html.replace('<!-- @css -->', '<style>\n' + css + '</style>')
html = html.replace('<!-- @js -->', '<script>\n' + js + '</script>')
out.write_text(html, encoding='utf-8')
print(f'built {out} ({len(html)//1024} KB)')
