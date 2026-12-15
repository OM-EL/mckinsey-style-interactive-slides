#!/usr/bin/env python3
"""Structural check of a built (or source) deck. Exit 1 on errors.

usage: check.py deck.html [more.html ...]

Checks: unique ids; every internal #link resolves; every sheet has a
data-flow-name; copy buttons have their code[data-cmd]; values used in commands
are declared in hg-vars; done/skip buttons point at moves; gate inputs carry a
data-gate; hints start hidden; figures have a title; no saturated inline colour;
non-gate moves have a footer; slides have an action title; tabs point at
their panels; click-through figures have their steps; interactive figure specs
and composer rules are valid JSON; selections, picks, compare sides and kept
inputs line up; images have an alt text; a built deck has its styles and
runtime inlined and pulls in no separate file (web fonts apart).

This reads the HTML only. What needs a browser is in shoot.py: script errors,
a page that pans sideways on a phone, a slide taller than 16:9.
"""
import json, re, sys
from html.parser import HTMLParser


class Scan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.els, self.stack, self.in_vars, self.vars_txt = [], [], False, ''
        self.blob, self.blobs = None, []   # JSON scripts: (kind, name, line, text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.els.append((tag, a, self.getpos()[0]))
        if tag == 'script' and a.get('id') == 'hg-vars': self.in_vars = True
        if tag == 'script' and 'ifig-spec' in (a.get('class') or ''): self.blob = ['ifig-spec', '', self.getpos()[0], '']
        if tag == 'script' and 'data-composer-rules' in a: self.blob = ['composer', a['data-composer-rules'], self.getpos()[0], '']

    def handle_endtag(self, tag):
        if tag == 'script':
            self.in_vars = False
            if self.blob: self.blobs.append(tuple(self.blob)); self.blob = None

    def handle_data(self, d):
        if self.in_vars: self.vars_txt += d
        if self.blob: self.blob[3] += d


def main(path):
    try:
        with open(path, encoding='utf-8') as f:
            src = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f'ERROR cannot read {path} ({getattr(e, "strerror", None) or e})')
        return 1
    s = Scan(); s.feed(src)
    err, warn = [], []
    ids = {}
    for t, a, ln in s.els:
        if 'id' in a:
            if a['id'] in ids: err.append(f'line {ln}: duplicate id "{a["id"]}"')
            ids[a['id']] = ln
    for t, a, ln in s.els:
        h = a.get('href') or ''
        if h.startswith('#') and len(h) > 1 and h[1:] not in ids and h[1:] != 'open':
            err.append(f'line {ln}: link to missing #{h[1:]}')
    sheets = [(a, ln) for t, a, ln in s.els if 'data-step' in a or 'data-section' in a]
    if not sheets: err.append('no sheet ([data-step] or [data-section]) found')
    for a, ln in sheets:
        if not a.get('data-flow-name'): err.append(f'line {ln}: sheet "{a.get("id")}" has no data-flow-name')
    cmds = {a['data-cmd'] for t, a, ln in s.els if 'data-cmd' in a}
    for t, a, ln in s.els:
        if 'data-copy' in a and a['data-copy'] not in cmds:
            err.append(f'line {ln}: copy button "{a["data-copy"]}" has no code[data-cmd]')
    try:
        vars_ = json.loads(s.vars_txt) if s.vars_txt.strip() else {}
    except ValueError as e:
        vars_ = {}; err.append(f'hg-vars is not valid JSON: {e}')
    for t, a, ln in s.els:
        for k in ('data-v', 'data-value-input', 'data-value-show'):
            if a.get(k) and a[k] not in vars_:
                err.append(f'line {ln}: value "{a[k]}" is not declared in hg-vars')
    for k, v in vars_.items():
        if 'rule' in v and 'why' not in v: warn.append(f'value "{k}" has a rule but no "why" message')
    moves = {a['data-move']: (a, ln) for t, a, ln in s.els if t == 'details' and 'data-move' in a}
    for t, a, ln in s.els:
        for k in ('data-flow-done', 'data-flow-skip'):
            if a.get(k) and a[k] not in moves: err.append(f'line {ln}: {k} points at unknown move "{a[k]}"')
        if t == 'input' and 'data-check' in a and a.get('data-check') in moves:
            mv = moves[a['data-check']][0]
            if mv.get('data-kind') == 'gate' and 'data-gate' not in a:
                err.append(f'line {ln}: gate checkbox without data-gate')
        if 'data-hint' in a and 'hidden' not in a and 'data-was-hidden' not in a:
            warn.append(f'line {ln}: a hint is not hidden in the source')
        if t == 'svg' and 'dg' in (a.get('class') or '').split() and 'aria-labelledby' not in a:
            warn.append(f'line {ln}: figure without title/desc')
        st = a.get('style') or ''
        if re.search(r'(background|color|fill)\s*:\s*#(?!fff)', st, re.I):
            warn.append(f'line {ln}: inline colour "{st[:60]}", use a token')
    # slides: an action title, a footer, valid tabs, click-throughs with their steps
    open_slide = None
    for t, a, ln in s.els:
        cls = (a.get('class') or '').split()
        if t == 'section' and 'slide' in cls:
            if open_slide and not open_slide[1]: warn.append(f'line {open_slide[0]}: slide "{open_slide[2]}" has no .s-title or h1')
            open_slide = [ln, False, a.get('id')]
        if open_slide and (t == 'h1' or 's-title' in cls): open_slide[1] = True
        if a.get('role') == 'tab' and a.get('aria-controls') not in ids:
            err.append(f'line {ln}: tab controls missing panel "{a.get("aria-controls")}"')
    if open_slide and not open_slide[1]: warn.append(f'line {open_slide[0]}: slide "{open_slide[2]}" has no .s-title or h1')
    walks = [ln for t, a, ln in s.els if 'data-walk' in a]
    steps = [ln for t, a, ln in s.els if 'walk-steps' in (a.get('class') or '')]
    if len(walks) != len(steps): warn.append(f'{len(walks)} click-through figures but {len(steps)} walk-steps lists')
    if any('data-walk' in a for t, a, ln in s.els) and not any('data-at' in a for t, a, ln in s.els):
        warn.append('a click-through figure has no element with data-at')
    done_targets = {a.get('data-flow-done') for t, a, ln in s.els} | {a.get('data-flow-skip') for t, a, ln in s.els}
    gate_checks = {a.get('data-check') for t, a, ln in s.els if 'data-gate' in a}
    for mid, (a, ln) in moves.items():
        if a.get('data-kind') == 'gate':
            if mid not in gate_checks: err.append(f'line {ln}: gate move "{mid}" has no stamp checkbox')
        elif mid not in done_targets:
            warn.append(f'line {ln}: move "{mid}" has no Done button')
    # interactive figures, compare, pick, composer, kept inputs
    for kind, name, ln, txt in s.blobs:
        try:
            json.loads(txt)
        except ValueError as e:
            err.append(f'line {ln}: {kind} {name} is not valid JSON: {e}')
    nids = {a['data-id'] for t, a, ln in s.els if 'data-id' in a}
    for t, a, ln in s.els:
        for k in ('data-from', 'data-to'):
            for x in (a.get(k) or '').split():
                if x not in nids: warn.append(f'line {ln}: {k}="{x}" names no [data-id]')
    if sum('data-compare' in a for t, a, ln in s.els) * 2 > sum('data-side' in a for t, a, ln in s.els):
        err.append('a [data-compare] has fewer than two [data-side] panels')
    items = {a['data-pick-item'] for t, a, ln in s.els if 'data-pick-item' in a}
    fors = {a['data-pick-for'] for t, a, ln in s.els if 'data-pick-for' in a}
    for x in sorted(items - fors): warn.append(f'pick item "{x}" has no [data-pick-for] detail')
    if items and not any('data-pick-panel' in a for t, a, ln in s.els): err.append('pick items but no [data-pick-panel]')
    comps = {a['data-composer'] for t, a, ln in s.els if 'data-composer' in a}
    outs = {a['data-composer-out'] for t, a, ln in s.els if 'data-composer-out' in a}
    rules = {name for kind, name, ln, txt in s.blobs if kind == 'composer'}
    for c in sorted(comps):
        if c not in outs: err.append(f'composer "{c}" has no [data-composer-out]')
        if c not in rules: err.append(f'composer "{c}" has no rules script')
    keys = {}
    for t, a, ln in s.els:
        if 'data-key' in a:
            if a['data-key'] in keys: err.append(f'line {ln}: data-key "{a["data-key"]}" is used twice (line {keys[a["data-key"]]})')
            keys[a['data-key']] = ln
    # one file, readable by everyone
    built = not re.search(r'<!--\s*@(css|js|include)\b', src)
    if built and sheets:
        if not any(t == 'style' for t, a, ln in s.els): err.append('no <style>: the deck was built without its <!-- @css --> marker')
        if not any(t == 'script' and 'src' not in a and (a.get('type') or 'text/javascript') in ('text/javascript', 'module') for t, a, ln in s.els):
            warn.append('no script: built without the <!-- @js --> marker, every sheet shows at once and nothing reacts')
    for t, a, ln in s.els:
        if t == 'img' and 'alt' not in a:
            warn.append(f'line {ln}: image without alt text (alt="" if it is decoration)')
        ref = a.get('src') if t in ('img', 'script', 'iframe', 'video', 'audio', 'source') else \
            a.get('href') if t == 'link' and 'stylesheet' in (a.get('rel') or '') else None
        if built and ref and not ref.startswith(('data:', '#')) and not re.match(r'https://fonts\.(googleapis|gstatic)\.com/', ref):
            warn.append(f'line {ln}: <{t}> loads "{ref[:60]}": a separate file, the deck no longer travels alone')
    for w in warn: print('warn ', w)
    for e in err: print('ERROR', e)
    print(f'{len(sheets)} sheets, {len(moves)} moves, {len(cmds)} commands, {len(vars_)} values: '
          f'{len(err)} errors, {len(warn)} warnings')
    return 1 if err else 0


if __name__ == '__main__':
    files = sys.argv[1:]
    if not files or files[0] in ('-h', '--help'): sys.exit(__doc__)
    bad = 0
    for f in files:
        if len(files) > 1: print(f'== {f}')
        bad |= main(f)
    sys.exit(bad)
