#!/usr/bin/env python3
"""Render a readable, on-brand SVG diagram from a small JSON spec.

usage:  diagram.py spec.json            -> prints <figure class="figbox">…</figure>
        diagram.py spec.json -o out.html
        diagram.py specs.json --dir figures/   (a list of specs with "id"s -> figures/<id>.html; the folder is created)
        diagram.py --gallery out.html   -> one example of every type (for review)

A spec that cannot be drawn (unknown type, missing field, label too long) stops the run
with one line that names the figure and what to change; exit 1.

Types (pick by the question the reader has, see references/30-figures.md):
  flow      ordered steps, optional gates between them, optional loop-back
  cycle     stages that repeat, optional gates on the arcs and an inner fast loop
  lanes     who does what, in order, across 2 to 4 actors (swimlane sequence)
  timeline  events on a real time axis (minutes, days, releases)
  matrix    2 x 2 positioning of options against two criteria
  stack     layers that depend on the one below (architecture, controls)
  tree      a decision with yes/no branches, depth <= 3
  bars      a few quantities to compare (<= 8 bars)
  hub       one thing at the centre, up to 8 related things around it
  funnel    a population narrowing through stages

Readability rules enforced here, not left to the author:
  * the viewBox is drawn 1:1 for its intended width, so 15px means 15px;
  * no text under 12px, labels wrap to 2 lines max, long labels are rejected;
  * text sits on paper or a pale tint, never on a saturated fill;
  * colour encodes the actor only (person = Brand Blue, agent = Teal, code = Slate);
  * wide figures also get a tall twin; CSS swaps them under 620px.
"""
import argparse, hashlib, json, math, os, re, html

CH = {15: 8.1, 14: 7.6, 13.5: 7.3, 13: 7.0, 12.5: 6.7, 12: 6.4}   # avg glyph width, Source Sans 600
ref = ['dg']   # the id prefix of the figure being drawn, set by render()


def esc(s):
    return html.escape(str(s), quote=True)


def wrap(text, width_px, size=15, lines=2):
    """Greedy wrap to fit width_px; raise if it cannot fit in `lines` lines."""
    per = max(4, int(width_px / CH.get(size, size * .54)))
    words, out, cur = str(text).split(), [], ''
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= per:
            cur = (cur + ' ' + w).strip()
        else:
            out.append(cur); cur = w
    out.append(cur)
    out = [l for l in out if l]
    if len(out) > lines:
        raise SystemExit(f'diagram: label too long for its box, shorten it: "{text}"')
    return out


def tspans(lines, x, y, size, lh=None, cls='t-label', anchor='middle'):
    lh = lh or size * 1.25
    y0 = y - (len(lines) - 1) * lh / 2
    return ''.join(f'<text class="{cls}" x="{x:.1f}" y="{y0 + i * lh:.1f}" text-anchor="{anchor}" dominant-baseline="central">{esc(l)}</text>'
                   for i, l in enumerate(lines))


def arrowhead(x, y, ang, cls='head'):
    a = math.radians(ang)
    p = [(x, y), (x - 9 * math.cos(a) + 5 * math.sin(a), y - 9 * math.sin(a) - 5 * math.cos(a)),
         (x - 9 * math.cos(a) - 5 * math.sin(a), y - 9 * math.sin(a) + 5 * math.cos(a))]
    return f'<path class="{cls}" d="M{p[0][0]:.1f} {p[0][1]:.1f}L{p[1][0]:.1f} {p[1][1]:.1f}L{p[2][0]:.1f} {p[2][1]:.1f}z"/>'


def gate(x, y, n, out=False):
    return f'<g class="gate{" out" if out else ""}" data-map-gate="{esc(n)}"><circle cx="{x:.1f}" cy="{y:.1f}" r="13"/><text x="{x:.1f}" y="{y:.1f}" dominant-baseline="central">{esc(n)}</text></g>'


def at(s):
    """data-at="1 3": the steps of a click-through ([data-walk]) that light this element up."""
    return f' data-at="{esc(s["at"])}"' if s.get('at') else ''


def node_cls(s):
    c = ['node']
    if s.get('actor'): c.append(s['actor'])
    if s.get('state') in ('now', 'done', 'todo', 'pass', 'fail'): c.append(s['state'])
    return ' '.join(c)


def svg(w, h, body, spec, extra=''):
    # ids come from the figure, not from a counter: figures rendered in separate runs can share a page
    i = ref[0] + ('-tall' if extra == 'dg-tall' else '')
    t, d = esc(spec.get('title', '')), esc(spec.get('desc', ''))
    return (f'<svg class="dg {extra}" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" role="img" aria-labelledby="{i}-t {i}-d" style="--dg-max:{w:.0f}px">'
            f'<title id="{i}-t">{t}</title><desc id="{i}-d">{d}</desc>{body}</svg>')


# ---------------------------------------------------------------- flow
def flow(spec):
    steps, gates = spec['steps'], {int(k): v for k, v in spec.get('gates', {}).items()}
    out_g = set(int(k) for k in spec.get('gates_out', []))
    n = len(steps)
    if n > 7: raise SystemExit('flow: more than 7 steps, group them into phases first')

    def wide():
        W, gap = 720, 46
        nw = (W - (n - 1) * gap) / n
        labs = [wrap(s['label'], nw - 16, 15, 2) for s in steps]
        subs = [wrap(s['sub'], nw - 14, 13, 2) if s.get('sub') else [] for s in steps]
        nl = max(len(l) for l in labs); ns = max(len(x) for x in subs); has_sub = ns > 0
        nh = 26 + nl * 19 + ns * 17 + (4 if ns else 0)
        y0, b = 18, []
        for i, s in enumerate(steps):
            x = i * (nw + gap)
            off = ' off' if s.get('state') == 'off' else ''
            b.append(f'<g class="{off.strip()}"{at(s)}><rect class="{node_cls(s)}" x="{x:.1f}" y="{y0}" width="{nw:.1f}" height="{nh}" rx="8"/>')
            cy = y0 + 13 + nl * 19 / 2 if has_sub else y0 + nh / 2
            b.append(tspans(labs[i], x + nw / 2, cy, 15, lh=19))
            if subs[i]: b.append(tspans(subs[i], x + nw / 2, cy + nl * 9.5 + 6 + len(subs[i]) * 8.5, 13, lh=17, cls='t-sub'))
            b.append('</g>')
            if i:
                x1, x2, y = x - gap + 2, x - 4, y0 + nh / 2
                b.append(f'<path class="edge strong" d="M{x1:.1f} {y}H{x2 - 2:.1f}"/>' + arrowhead(x2, y, 0, 'head strong'))
                if i in gates: b.append(gate(x - gap / 2, y, gates[i], i in out_g))
        h = y0 + nh + 18
        bk = spec.get('back')
        if bk:
            xa = bk['from'] * (nw + gap) + nw / 2; xb = bk['to'] * (nw + gap) + nw / 2
            yb = y0 + nh + 34
            b.append(f'<path class="edge agent" d="M{xa:.1f} {y0 + nh + 4}V{yb - 10}Q{xa:.1f} {yb} {xa - 10:.1f} {yb}H{xb + 10:.1f}Q{xb:.1f} {yb} {xb:.1f} {yb - 10}V{y0 + nh + 12}"/>'
                     + arrowhead(xb, y0 + nh + 5, -90, 'head agent'))
            if bk.get('label'): b.append(f'<text class="t-sub" x="{(xa + xb) / 2:.1f}" y="{yb + 18}" text-anchor="middle" style="fill:var(--teal-deep)">{esc(bk["label"])}</text>')
            h = yb + 32
        return svg(W, h, ''.join(b), spec, 'dg-wide')

    def tall():
        W, nw, nh, gap = 360, 300, 56, 40
        x, b = 30, []
        for i, s in enumerate(steps):
            y = 10 + i * (nh + gap)
            off = ' off' if s.get('state') == 'off' else ''
            b.append(f'<g class="{off.strip()}"{at(s)}><rect class="{node_cls(s)}" x="{x}" y="{y}" width="{nw}" height="{nh}" rx="8"/>')
            if s.get('sub'):
                b.append(tspans(wrap(s['label'], nw - 20, 15, 1), x + nw / 2, y + nh / 2 - 9, 15))
                b.append(tspans(wrap(s['sub'], nw - 20, 13, 1), x + nw / 2, y + nh / 2 + 11, 13, cls='t-sub'))
            else:
                b.append(tspans(wrap(s['label'], nw - 20, 15, 2), x + nw / 2, y + nh / 2, 15))
            b.append('</g>')
            if i:
                yy1, yy2 = y - gap + 2, y - 4
                b.append(f'<path class="edge strong" d="M{x + nw / 2} {yy1}V{yy2 - 2}"/>' + arrowhead(x + nw / 2, yy2, 90, 'head strong'))
                if i in gates: b.append(gate(x + nw / 2 + 34, y - gap / 2, gates[i], i in out_g))
        return svg(W, 10 + n * (nh + gap) - gap + 12, ''.join(b), spec, 'dg-tall')

    return f'<div class="dg-pair">{wide()}{tall()}</div>'


# ---------------------------------------------------------------- cycle
def cycle(spec):
    st = spec['stages']; n = len(st)
    if not 3 <= n <= 8: raise SystemExit('cycle: 3 to 8 stages')
    gates = {int(k): v for k, v in spec.get('gates', {}).items()}      # gate on arc leaving stage k
    out_g = set(int(k) for k in spec.get('gates_out', []))
    W, H, cx, cy, R = 640, 500, 320, 250, 178
    nw, nh, b = 132, 48, []
    pts = [(cx + R * math.sin(2 * math.pi * i / n), cy - R * math.cos(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        a1 = 2 * math.pi * i / n; a2 = 2 * math.pi * (i + 1) / n
        pad = .30 if n <= 6 else .24
        s1, s2 = a1 + pad, a2 - pad
        x1, y1 = cx + R * math.sin(s1), cy - R * math.cos(s1)
        x2, y2 = cx + R * math.sin(s2), cy - R * math.cos(s2)
        off = st[i].get('state') == 'off' and st[(i + 1) % n].get('state') == 'off'
        b.append(f'<g class="{"off" if off else ""}"><path class="edge strong" d="M{x1:.1f} {y1:.1f}A{R} {R} 0 0 1 {x2:.1f} {y2:.1f}"/>'
                 + arrowhead(x2, y2, math.degrees(s2), 'head strong') + '</g>')
        if i in gates:
            am = (a1 + a2) / 2
            b.append(gate(cx + R * math.sin(am), cy - R * math.cos(am), gates[i], i in out_g))
        if st[i].get('out'):
            am = (a1 + a2) / 2; rr = R + 38
            tx, ty = cx + rr * math.sin(am), cy - rr * math.cos(am)
            anc = 'start' if math.sin(am) > .25 else 'end' if math.sin(am) < -.25 else 'middle'
            b.append(f'<text class="t-mono" x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anc}" dominant-baseline="central">{esc(st[i]["out"])}</text>')
    inner = spec.get('inner')
    if inner:
        i = inner['between'][0]; am = 2 * math.pi * (i + .5) / n
        rr = R - 64; lx, ly = cx + rr * math.sin(am), cy - rr * math.cos(am)
        r0 = 17
        # a small circular arrow: the fast loop that turns inside the slow one
        x1, y1 = lx + r0 * math.cos(math.radians(-60)), ly + r0 * math.sin(math.radians(-60))
        x2, y2 = lx + r0 * math.cos(math.radians(220)), ly + r0 * math.sin(math.radians(220))
        b.append(f'<path class="edge agent" d="M{x1:.1f} {y1:.1f}A{r0} {r0} 0 1 1 {x2:.1f} {y2:.1f}"/>' + arrowhead(x2, y2, 220 - 90 + 180, 'head agent'))
        if inner.get('label'):
            tr = rr - 40; tx, ty = cx + tr * math.sin(am), cy - tr * math.cos(am)
            b.append(f'<text class="t-sub" x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" dominant-baseline="central" style="fill:var(--teal-deep);font-weight:600">{esc(inner["label"])}</text>')
    for i, (x, y) in enumerate(pts):
        s = st[i]
        cls = 'off' if s.get('state') == 'off' else ''
        b.append(f'<g class="{cls}"{at(s)}><rect class="{node_cls(s)}" x="{x - nw / 2:.1f}" y="{y - nh / 2:.1f}" width="{nw}" height="{nh}" rx="24"/>'
                 + tspans(wrap(s['label'], nw - 18, 15, 1), x, y, 15) + '</g>')
    if spec.get('center'):
        c = spec['center']
        if c.get('big'): b.append(tspans(wrap(c['big'], 180, 15, 2), cx, cy - 10, 18, cls='t-note'))
        if c.get('small'): b.append(tspans(wrap(c['small'], 170, 13, 2), cx, cy + 30, 13, cls='t-sub'))
    return svg(W, H, ''.join(b), spec)


# ---------------------------------------------------------------- lanes
def lanes(spec):
    actors, steps = spec['actors'], spec['steps']
    if len(actors) > 4: raise SystemExit('lanes: at most 4 actors')
    if len(steps) > 8: raise SystemExit('lanes: at most 8 steps, split the sequence')
    W, lw, lh, top = 720, 122, 78, 8
    n = len(steps); cw = (W - lw) / n
    idx = {a['id']: k for k, a in enumerate(actors)}
    b = []
    for k, a in enumerate(actors):
        y = top + k * lh
        b.append(f'<rect class="band {a.get("kind", "")}" x="0" y="{y}" width="{W}" height="{lh - 4}" rx="6"/>')
        b.append(tspans(wrap(a['label'], lw - 22, 13, 2), 14, y + (lh - 4) / 2, 13, cls='t-label', anchor='start').replace('t-label', 't-label" style="font-size:13px'))
    centers = []
    for i, s in enumerate(steps):
        k = idx[s['who']]; x = lw + i * cw + 6; y = top + k * lh + 9
        w, h = cw - 12, lh - 22
        b.append(f'<g{at(s)}><rect class="node" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="6"/>')
        b.append(tspans(wrap(s['label'], w - 12, 13, 2), x + w / 2, y + h / 2, 13, cls='t-label').replace('class="t-label"', 'class="t-label" style="font-size:13px;font-weight:500"') + '</g>')
        centers.append((x, y, w, h))
    for i in range(1, n):
        x0, y0, w0, h0 = centers[i - 1]; x1, y1, w1, h1 = centers[i]
        sx, sy = x0 + w0, y0 + h0 / 2; ex, ey = x1, y1 + h1 / 2
        if abs(sy - ey) < 1:
            b.append(f'<path class="edge strong" d="M{sx:.1f} {sy:.1f}H{ex - 3:.1f}"/>' + arrowhead(ex, ey, 0, 'head strong'))
        else:
            mx = (sx + ex) / 2
            b.append(f'<path class="edge strong" d="M{sx:.1f} {sy:.1f}H{mx - 6:.1f}Q{mx:.1f} {sy:.1f} {mx:.1f} {sy + (6 if ey > sy else -6):.1f}V{ey - (6 if ey > sy else -6):.1f}Q{mx:.1f} {ey:.1f} {mx + 6:.1f} {ey:.1f}H{ex - 3:.1f}"/>'
                     + arrowhead(ex, ey, 0, 'head strong'))
    wide = svg(W, top + len(actors) * lh, ''.join(b), spec, 'dg-wide')
    # tall twin: one row per step, actor colour as a dot
    TW, rh, t = 360, 50, []
    for i, s in enumerate(steps):
        a = actors[idx[s['who']]]; y = 6 + i * rh
        t.append(f'<circle class="dot {a.get("kind", "")}" cx="14" cy="{y + 18}" r="7"/>')
        t.append(f'<text class="t-cap" x="30" y="{y + 10}" dominant-baseline="central">{esc(a["label"]).upper()}</text>')
        t.append(tspans(wrap(s['label'], TW - 40, 14, 1), 30, y + 30, 14, cls='t-sub', anchor='start').replace('class="t-sub"', 'class="t-sub" style="fill:var(--ink);font-size:14px"'))
        if i: t.append(f'<path class="edge" d="M14 {y - 20}V{y + 6}"/>')
    tall = svg(TW, 6 + n * rh, ''.join(t), spec, 'dg-tall')
    return f'<div class="dg-pair">{wide}{tall}</div>'


# ---------------------------------------------------------------- timeline
def timeline(spec):
    ev = spec['events']; unit = spec.get('unit', '')
    if len(ev) > 9: raise SystemExit('timeline: at most 9 events')
    W, pad, ay = 720, 40, 120
    tmax = spec.get('max', max(e['at'] for e in ev)) or 1
    X = lambda t: pad + (W - 2 * pad) * t / tmax
    b = [f'<path class="axis" d="M{pad} {ay}H{W - pad}"/>']
    last_up = last_dn = -999
    for i, e in enumerate(ev):
        x = X(e['at']); up = i % 2 == 0
        if up and x - last_up < 150: up = False
        if not up and x - last_dn < 150: up = True
        if up: last_up = x
        else: last_dn = x
        ty = ay - 46 if up else ay + 40
        b.append(f'<path class="grid" d="M{x:.1f} {ay}V{ty + (16 if up else -16)}"/>')
        b.append(f'<circle class="dot {e.get("who", "")}" cx="{x:.1f}" cy="{ay}" r="6.5"/>')
        anchor = 'start' if x < 140 else 'end' if x > W - 140 else 'middle'
        b.append(f'<text class="t-mono" x="{x:.1f}" y="{ty - 12 if up else ty + 2}" text-anchor="{anchor}" style="fill:var(--teal-deep);font-weight:600">{esc(e.get("time", e["at"]))}</text>')
        b.append(tspans(wrap(e['label'], 170, 13.5, 1), x, ty + (6 if up else 22), 13.5, cls='t-sub', anchor=anchor).replace('class="t-sub"', 'class="t-sub" style="fill:var(--ink);font-size:13.5px"'))
    if unit: b.append(f'<text class="t-cap" x="{W - pad}" y="{ay + 84}" text-anchor="end">{esc(unit).upper()}</text>')
    wide = svg(W, 214, ''.join(b), spec, 'dg-wide')
    TW, rh = 360, 46
    t = [f'<path class="axis" d="M20 10V{10 + len(ev) * rh - 20}"/>']
    for i, e in enumerate(ev):
        y = 16 + i * rh
        t.append(f'<circle class="dot {e.get("who", "")}" cx="20" cy="{y}" r="6"/>')
        t.append(f'<text class="t-mono" x="38" y="{y}" dominant-baseline="central" style="fill:var(--teal-deep);font-weight:600">{esc(e.get("time", e["at"]))}</text>')
        t.append(tspans(wrap(e['label'], 220, 13.5, 1), 108, y, 13.5, cls='t-sub', anchor='start').replace('class="t-sub"', 'class="t-sub" style="fill:var(--ink);font-size:13.5px"'))
    tall = svg(TW, len(ev) * rh + 4, ''.join(t), spec, 'dg-tall')
    return f'<div class="dg-pair">{wide}{tall}</div>'


# ---------------------------------------------------------------- matrix
def matrix(spec):
    W, H, L, T, S = 620, 520, 70, 20, 440
    xa, ya, b = spec['x'], spec['y'], []
    q = spec.get('quadrants', ['', '', '', ''])            # TL, TR, BL, BR
    hi = set(spec.get('highlight', []))
    for k, (qx, qy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
        b.append(f'<rect class="quad{" hi" if k in hi else ""}" x="{L + qx * S / 2 + 2}" y="{T + qy * S / 2 + 2}" width="{S / 2 - 4}" height="{S / 2 - 4}" rx="6"/>')
        if q[k]: b.append(f'<text class="t-cap" x="{L + qx * S / 2 + 16}" y="{T + qy * S / 2 + 26}">{esc(q[k]).upper()}</text>')
    b.append(f'<path class="axis" d="M{L} {T + S}H{L + S}M{L} {T + S}V{T}"/>')
    b.append(f'<text class="t-sub" x="{L}" y="{T + S + 22}">{esc(xa.get("lo", ""))}</text><text class="t-sub" x="{L + S}" y="{T + S + 22}" text-anchor="end">{esc(xa.get("hi", ""))}</text>')
    b.append(f'<text class="t-cap" x="{L + S / 2}" y="{T + S + 48}" text-anchor="middle">{esc(xa["label"]).upper()}</text>')
    b.append(f'<text class="t-cap" transform="translate({L - 46} {T + S / 2}) rotate(-90)" text-anchor="middle">{esc(ya["label"]).upper()}</text>')
    b.append(f'<text class="t-sub" transform="translate({L - 20} {T + S}) rotate(-90)">{esc(ya.get("lo", ""))}</text><text class="t-sub" transform="translate({L - 20} {T}) rotate(-90)" text-anchor="end">{esc(ya.get("hi", ""))}</text>')
    for it in spec['items']:
        x, y = L + it['x'] * S, T + (1 - it['y']) * S
        b.append(f'<circle class="dot {it.get("actor", "person" if it.get("hi") else "")}" cx="{x:.1f}" cy="{y:.1f}" r="{8 if it.get("hi") else 6}"/>')
        anc = 'end' if it['x'] > .75 else 'start'
        b.append(f'<text class="t-label" x="{x + (-14 if anc == "end" else 14):.1f}" y="{y:.1f}" text-anchor="{anc}" dominant-baseline="central" style="font-size:14px">{esc(it["label"])}</text>')
    return svg(W, H + 30, ''.join(b), spec)


# ---------------------------------------------------------------- stack
def stack(spec):
    ly = spec['layers']; W, lh, gap, b = 620, 60, 10, []
    for i, l in enumerate(ly):
        y = 6 + i * (lh + gap); inset = i * spec.get('taper', 0)
        b.append(f'<g{at(l)}><rect class="layer node{" hi" if l.get("hi") else ""}" x="{inset}" y="{y}" width="{W - 2 * inset}" height="{lh}" rx="8"/>')
        b.append(f'<text class="t-label" x="{inset + 20}" y="{y + lh / 2 - (9 if l.get("sub") else 0)}" dominant-baseline="central">{esc(l["label"])}</text>')
        if l.get('sub'): b.append(f'<text class="t-sub" x="{inset + 20}" y="{y + lh / 2 + 12}" dominant-baseline="central">{esc(l["sub"])}</text>')
        if l.get('tag'): b.append(f'<text class="t-cap" x="{W - inset - 18}" y="{y + lh / 2}" text-anchor="end" dominant-baseline="central">{esc(l["tag"]).upper()}</text>')
        b.append('</g>')
    return svg(W, 12 + len(ly) * (lh + gap) - gap, ''.join(b), spec)


# ---------------------------------------------------------------- tree
def tree(spec):
    W, b, LH = 720, [], 118

    def leaves(nd): return 1 if 'q' not in nd else leaves(nd['yes']) + leaves(nd['no'])

    def depth(nd): return 1 if 'q' not in nd else 1 + max(depth(nd['yes']), depth(nd['no']))
    root = spec['root']; total = leaves(root); D = depth(root)
    if D > 4: raise SystemExit('tree: depth > 3 questions, split it')
    colw = W / total

    def place(nd, x0, lvl):
        w = leaves(nd) * colw; x = x0 + w / 2; y = 10 + lvl * LH
        bw = min(w - 16, 230); bh = 58
        if 'q' in nd:
            b.append(f'<rect class="node" x="{x - bw / 2:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="8"/>')
            b.append(tspans(wrap(nd['q'], bw - 18, 14, 2), x, y + bh / 2, 14).replace('class="t-label"', 'class="t-label" style="font-size:14px"'))
            xl = x0 + leaves(nd['yes']) * colw / 2; xr = x0 + leaves(nd['yes']) * colw + leaves(nd['no']) * colw / 2
            for xx, lab in ((xl, nd.get('yes_label', 'yes')), (xr, nd.get('no_label', 'no'))):
                yy = y + LH
                b.append(f'<path class="edge strong" d="M{x:.1f} {y + bh}C{x:.1f} {y + bh + 30} {xx:.1f} {yy - 34} {xx:.1f} {yy - 4}"/>' + arrowhead(xx, yy - 2, 90, 'head strong'))
                b.append(f'<text class="t-cap" x="{xx + (10 if xx >= x else -10):.1f}" y="{yy - 14}" text-anchor="{"start" if xx >= x else "end"}">{esc(lab).upper()}</text>')
            place(nd['yes'], x0, lvl + 1); place(nd['no'], x0 + leaves(nd['yes']) * colw, lvl + 1)
        else:
            b.append(f'<rect class="node {nd.get("actor", "")}" x="{x - bw / 2:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="29"/>')
            b.append(tspans(wrap(nd['outcome'], bw - 22, 14, 2), x, y + bh / 2, 14).replace('class="t-label"', 'class="t-label" style="font-size:14px"'))
    place(root, 0, 0)
    return svg(W, 10 + (D - 1) * LH + 70, ''.join(b), spec)


# ---------------------------------------------------------------- bars
def bars(spec):
    it = spec['items']
    if len(it) > 8: raise SystemExit('bars: at most 8 bars')
    W, lw, bh, gap, b = 680, 190, 26, 16, []
    vmax = spec.get('max') or max(i['value'] for i in it) or 1   # all at 0: every bar keeps its 2px stub
    for k, i in enumerate(it):
        y = 8 + k * (bh + gap); w = (W - lw - 90) * i['value'] / vmax
        b.append(tspans(wrap(i['label'], lw - 16, 14, 1), lw - 14, y + bh / 2, 14, anchor='end').replace('class="t-label"', 'class="t-label" style="font-size:14px;font-weight:500"'))
        b.append(f'<rect class="bar{" hi" if i.get("hi") else ""}{" agent" if i.get("actor") == "agent" else ""}" x="{lw}" y="{y}" width="{max(w, 2):.1f}" height="{bh}" rx="3"/>')
        b.append(f'<text class="t-label" x="{lw + w + 10:.1f}" y="{y + bh / 2}" dominant-baseline="central" style="font-size:14px">{esc(i.get("display", i["value"]))}</text>')
    if spec.get('unit'): b.append(f'<text class="t-cap" x="{lw}" y="{8 + len(it) * (bh + gap) + 8}">{esc(spec["unit"]).upper()}</text>')
    return svg(W, 8 + len(it) * (bh + gap) + 18, ''.join(b), spec)


# ---------------------------------------------------------------- hub
def hub(spec):
    sp = spec['spokes']
    if len(sp) > 8: raise SystemExit('hub: at most 8 spokes')
    W, H, cx, cy, R, b = 640, 460, 320, 230, 172, []
    n = len(sp)
    for i, s in enumerate(sp):
        a = 2 * math.pi * i / n
        x, y = cx + R * math.sin(a) * 1.25, cy - R * math.cos(a)
        b.append(f'<path class="edge" d="M{cx + 70 * math.sin(a):.1f} {cy - 70 * math.cos(a):.1f}L{x - 60 * math.sin(a):.1f} {y + 26 * math.cos(a):.1f}"/>')
        bw = 150
        b.append(f'<rect class="{node_cls(s)}" x="{x - bw / 2:.1f}" y="{y - 26:.1f}" width="{bw}" height="52" rx="8"/>')
        b.append(tspans(wrap(s['label'], bw - 16, 14, 2), x, y, 14).replace('class="t-label"', 'class="t-label" style="font-size:14px"'))
    b.append(f'<circle class="hub" cx="{cx}" cy="{cy}" r="66"/>' + tspans(wrap(spec['center'], 110, 16, 3), cx, cy, 16, cls='hub-t'))
    return svg(W, H, ''.join(b), spec)


# ---------------------------------------------------------------- funnel
def funnel(spec):
    st = spec['stages']; W, h, gap, b = 640, 54, 8, []
    vmax = max(s['value'] for s in st) or 1   # the widest stage fills the width, wherever it sits
    for k, s in enumerate(st):
        w = 260 + 360 * s['value'] / vmax; y = 6 + k * (h + gap); x = (W - w) / 2
        b.append(f'<rect class="layer{" hi" if s.get("hi") else ""}" x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="8"/>')
        b.append(f'<text class="t-label" x="{x + 18:.1f}" y="{y + h / 2}" dominant-baseline="central">{esc(s["label"])}</text>')
        b.append(f'<text class="t-label" x="{x + w - 18:.1f}" y="{y + h / 2}" text-anchor="end" dominant-baseline="central" style="fill:var(--blue)">{esc(s.get("display", s["value"]))}</text>')
    return svg(W, 12 + len(st) * (h + gap) - gap, ''.join(b), spec)


TYPES = dict(flow=flow, cycle=cycle, lanes=lanes, timeline=timeline, matrix=matrix, stack=stack, tree=tree, bars=bars, hub=hub, funnel=funnel)


def render(spec):
    if not isinstance(spec, dict):
        raise SystemExit(f'diagram: a spec is a JSON object with a "type", got {spec!r:.60}')
    name, kind = spec.get('id') or spec.get('title') or '(no id)', spec.get('type')
    if kind not in TYPES:
        raise SystemExit(f'diagram {name}: unknown type {kind!r}; pick one of {", ".join(TYPES)}')
    slug = re.sub(r'[^A-Za-z0-9_-]+', '-', str(spec.get('id') or '')).strip('-')
    ref[0] = 'dg-' + (slug or hashlib.sha1(json.dumps(spec, sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()[:7])
    try:
        body = TYPES[kind](spec)
    except KeyError as e:
        raise SystemExit(f'diagram {name}: a {kind} needs {e.args[0]!r} (the fields of each type: references/30-figures.md, section 3)')
    except (ValueError, TypeError, IndexError, ZeroDivisionError, AttributeError) as e:
        raise SystemExit(f'diagram {name}: this {kind} spec cannot be drawn ({e}); compare it with references/30-figures.md, section 3')
    key = ''
    if spec.get('key'):
        key = '<p class="dg-key">' + ''.join(f'<span><i class="gl {esc(k)}"></i>{esc(v)}</span>' for k, v in spec['key'].items()) + '</p>'
    cap = f'<figcaption class="figcap">{spec["caption"]}</figcaption>' if spec.get('caption') else ''
    return f'<figure class="figbox fig-{kind}">{body}{key}{cap}</figure>'


GALLERY = [
    {"type": "flow", "title": "A claim, from notice to payout", "steps": [{"label": "Notice", "sub": "customer", "state": "done"}, {"label": "Evidence", "sub": "assistant", "actor": "agent", "state": "now"}, {"label": "Estimate", "sub": "assistant"}, {"label": "Payout", "sub": "finance"}], "gates": {"2": 1, "3": 2}, "back": {"from": 2, "to": 1, "label": "missing document: back to evidence"}, "caption": "<b>flow</b>: ordered steps, a gate where a person decides."},
    {"type": "cycle", "title": "The claim loop", "stages": [{"label": "Notify", "out": "notice"}, {"label": "Collect", "out": "file"}, {"label": "Assess", "out": "estimate"}, {"label": "Check", "out": "rules"}, {"label": "Pay", "out": "payment"}, {"label": "Learn", "out": "lesson"}], "gates": {"1": 1, "2": 2, "4": 3}, "gates_out": [4], "inner": {"between": [2], "label": "assist loop"}, "center": {"big": "each hand-over leaves a trace", "small": "in the claim history"}, "caption": "<b>cycle</b>: stages that repeat; gates on the arcs."},
    {"type": "lanes", "title": "Who does what when a claim arrives", "actors": [{"id": "h", "label": "Handler", "kind": "person"}, {"id": "a", "label": "Assistant", "kind": "agent"}, {"id": "r", "label": "Rules engine", "kind": "code"}], "steps": [{"who": "h", "label": "opens the claim"}, {"who": "a", "label": "reads notice and photos"}, {"who": "r", "label": "checks coverage"}, {"who": "a", "label": "drafts the file"}, {"who": "h", "label": "accepts or closes"}], "caption": "<b>lanes</b>: who acts, in order."},
    {"type": "timeline", "title": "The first 2 minutes", "unit": "seconds after the command", "events": [{"at": 6, "time": "+0:06", "label": "opens the notice", "who": "agent"}, {"at": 48, "time": "+0:48", "label": "coverage answered", "who": "code"}, {"at": 70, "time": "+1:10", "label": "asks for a document", "who": "agent"}, {"at": 92, "time": "+1:32", "label": "back to you", "who": "person"}], "caption": "<b>timeline</b>: real time, not just order."},
    {"type": "matrix", "title": "Where automation pays", "x": {"label": "claim complexity", "lo": "simple", "hi": "complex"}, "y": {"label": "volume", "lo": "rare", "hi": "frequent"}, "quadrants": ["automate end to end", "assist the handler", "leave as is", "expert desk"], "highlight": [1], "items": [{"label": "glass breakage", "x": .15, "y": .85}, {"label": "motor collision", "x": .6, "y": .7, "hi": True}, {"label": "storm damage", "x": .45, "y": .35}, {"label": "liability", "x": .85, "y": .2}], "caption": "<b>matrix</b>: options against two criteria."},
    {"type": "stack", "title": "Controls around the assistant", "layers": [{"label": "A handler signs", "sub": "every payout above CHF 0", "tag": "person", "hi": True}, {"label": "Rules engine", "sub": "coverage, limits, duplicates", "tag": "plain code"}, {"label": "The assistant", "sub": "reads, asks, drafts", "tag": "AI"}, {"label": "Claims platform", "sub": "history, audit trail", "tag": "system"}], "caption": "<b>stack</b>: each layer relies on the one below."},
    {"type": "tree", "title": "Fast track or not", "root": {"q": "Is the policy active on the day?", "yes": {"q": "Damage under CHF 2,000?", "yes": {"outcome": "Fast track", "actor": "agent"}, "no": {"outcome": "Handler estimate", "actor": "person"}}, "no": {"outcome": "Close with a reason", "actor": "person"}}, "caption": "<b>tree</b>: a decision with branches."},
    {"type": "bars", "title": "Time to first contact", "unit": "hours, median", "items": [{"label": "Before the assistant", "value": 26, "display": "26 h"}, {"label": "Pilot, month 1", "value": 9, "display": "9 h"}, {"label": "Pilot, month 3", "value": 4, "display": "4 h", "hi": True}], "caption": "<b>bars</b>: a few quantities."},
    {"type": "hub", "title": "What the claim file holds", "center": "Claim file", "spokes": [{"label": "Notice"}, {"label": "Policy"}, {"label": "Photos"}, {"label": "Police report", "state": "todo"}, {"label": "Estimate", "actor": "agent"}, {"label": "Decision", "actor": "person"}], "caption": "<b>hub</b>: one thing and what belongs to it."},
    {"type": "funnel", "title": "Claims through the pilot", "stages": [{"label": "Notified", "value": 1200, "display": "1,200"}, {"label": "Complete file", "value": 940, "display": "940"}, {"label": "Fast-tracked", "value": 510, "display": "510", "hi": True}, {"label": "Reopened", "value": 18, "display": "18"}], "caption": "<b>funnel</b>: a population narrowing."},
]

def read_specs(path):
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
    except OSError as e:
        raise SystemExit(f'diagram: cannot read {path} ({e.strerror or e})')
    except json.JSONDecodeError as e:
        raise SystemExit(f'diagram: {path} is not valid JSON at line {e.lineno}, column {e.colno}: {e.msg}')
    return data if isinstance(data, list) else [data]


def write(path, text):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec', nargs='?', help='a JSON spec, or a list of specs')
    ap.add_argument('-o', dest='out', metavar='OUT.html', help='write the figure(s) to one file instead of printing them')
    ap.add_argument('--dir', metavar='FOLDER', help='write one <id>.html per spec into this folder')
    ap.add_argument('--gallery', metavar='OUT.html', help='write one example of every type')
    a = ap.parse_args()
    if a.gallery:
        write(a.gallery, '\n'.join(render(s) for s in GALLERY)); print('gallery ->', a.gallery)
        return
    if not a.spec:
        ap.print_help(); return
    specs = read_specs(a.spec)
    if a.dir:
        seen = set()
        for k, sp in enumerate(specs):
            name = str(sp.get('id') or '') if isinstance(sp, dict) else ''
            if not re.match(r'^[A-Za-z0-9][A-Za-z0-9._-]*$', name):
                raise SystemExit(f'diagram: spec {k + 1} needs an "id" of letters, digits, dot, dash or underscore: it names the file')
            if name in seen:
                raise SystemExit(f'diagram: the id {name!r} is used twice; the second figure would overwrite the first')
            seen.add(name)
            write(os.path.join(a.dir, name + '.html'), render(sp))
            print('figure', name)
        return
    res = '\n'.join(render(s) for s in specs)
    if a.out:
        write(a.out, res); print('figure ->', a.out)
    else:
        print(res)


if __name__ == '__main__':
    main()
