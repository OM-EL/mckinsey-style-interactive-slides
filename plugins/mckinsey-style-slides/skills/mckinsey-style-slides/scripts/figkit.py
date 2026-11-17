"""figkit: architecture and mechanism figures in the brand skin, written in Python.

Each figure is one inline <svg> with its own scoped styles and arrow markers, so it
can sit in a deck next to other figures, in a map, or on its own page. Every element
can carry the attributes of the interactive layer (assets/studio-figure.js):

    at=2 or at=[2, 3]   the click-through step(s) the element belongs to
    layer="controls"     an overlay the reader can switch on and off
    view="today"         shown only in that view (before/after, today/target, option A/B)
    detail=2             shown only from that detail level up (overview vs detail)
    id="gateway"         a box the reader can select; arrows name their ends with src=/dst=
    note="…"             said under the figure when the box is selected

Colour carries meaning, as in the deck: cyan = an agent or the AI actor, Electric Blue = a
person, a decision or the current position, slate = plain code (CI, rules, workflows),
neutral = platforms and services. Amber chips are limits; red dashed boxes must be built
(or cannot be used as is); grey dashed boxes come later.

    from figkit import Fig
    f = Fig("ticket-flow", "One ticket, end to end", "Jira starts it; the agent proposes; a person merges.", w=960, h=360)
    jira = f.node(40, 120, 160, 70, "Jira", sub="ticket", id="jira", at=1)
    agent = f.node(300, 120, 180, 70, "Coding agent", sub="headless", kind="agent", id="agent", at=2)
    f.connect(jira, agent, kind="accent", label="status change", at=1)
    f.save("figures/ticket-flow.page.html", steps=["Jira starts the run.", "The agent writes a branch."])
    f.save_embed("figures/ticket-flow.html", caption="…", steps=[…])     # for <!-- @include -->

Python 3.9+, standard library only. Run the script that draws a figure; it prints a
WARN line for every label that will not fit and every legend that runs off the edge.
"""
import html as _html
import json
import pathlib
import re

PAPER, INK, MUTED, SOFT, RULE = "#ffffff", "#051c2c", "#566470", "#59666f", "#c5cdd3"
ACCENT, LINK = "#2251ff", "#1f4ae0"
TEAL, TEAL_50, TEAL_DEEP = "#0679A8", "#eff9fe", "#045c82"
BLUE_50, BLUE_100 = "#f3f6ff", "#e6ecff"
SLATE, SLATE_50 = "#2e3e4b", "#f2f4f6"
WARN, WARN_50, WARN_LINE = "#7a5300", "#fdf5e4", "#e6c77e"
STOP, STOP_50, STOP_LINE = "#a3132b", "#fbeaed", "#ebb2bc"
GOOD, GOOD_50, GOOD_LINE = "#1d6b40", "#e8f4ed", "#a9d5ba"
LATER = "#8794a0"

# kind: (fill, stroke, tag colour, stroke width, dash)
KINDS = {
    "platform": (PAPER, INK, INK, 1, None),
    "agent": (TEAL_50, TEAL, TEAL_DEEP, 1.2, None),
    "person": (BLUE_50, ACCENT, ACCENT, 1.2, None),
    "code": (SLATE_50, SLATE, SLATE, 1, None),
    "store": (SLATE_50, SLATE, SLATE, 1, None),
    "ext": ("rgba(5,28,44,0.03)", MUTED, MUTED, 1, None),
    "candidate": (PAPER, MUTED, MUTED, 1, "5,4"),
    "gap": (STOP_50, STOP, STOP, 1.4, "6,4"),        # to build before production / not usable as is
    "later": ("#f6f8f9", LATER, LATER, 1.2, "6,4"),  # planned for later; the path works without it
    "good": (GOOD_50, GOOD, GOOD, 1.2, None),        # proven, kept, done
}
ARROWS = {"muted": (MUTED, "arrow"), "accent": (ACCENT, "arrow-accent"), "link": (LINK, "arrow-link"),
          "agent": (TEAL, "arrow-agent"), "stop": (STOP, "arrow-stop"), "later": (LATER, "arrow-later"),
          "good": (GOOD, "arrow-good")}
# the verdict on an option, as a filled pill (fill, stroke, text); one vocabulary with the map
VERDICT = {"chosen": (ACCENT, ACCENT, PAPER), "option": (TEAL_50, "#bde6f8", TEAL_DEEP),
           "later": (WARN_50, WARN_LINE, WARN), "people": (SLATE_50, RULE, SLATE),
           "not needed": (STOP_50, STOP_LINE, STOP), "to build": (STOP_50, STOP_LINE, STOP),
           "today": (GOOD_50, GOOD_LINE, GOOD), "kept": (GOOD_50, GOOD_LINE, GOOD), "dropped": (STOP_50, STOP_LINE, STOP)}
ZONE_TONES = {"neutral": (RULE, "rgba(5,28,44,0.015)"), "teal": ("#7fd0f5", "rgba(2,113,128,0.035)"),
              "blue": ("#9db1ff", "rgba(34,81,255,0.025)"), "slate": ("#9a9eb0", "rgba(46,62,75,0.03)"),
              "stop": (STOP_LINE, "rgba(163,19,43,0.03)"), "good": (GOOD_LINE, "rgba(29,107,64,0.03)")}

# average glyph widths (px) per text class, used to warn before a label overflows
CW = {"nm": 8.4, "sub": 6.95, "tag": 6.5, "lbl": 6.95, "zone": 7.9, "lim": 6.6, "call": 7.4, "leg": 7.2}

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Source+Sans+3:ital,wght@0,300..800;1,300..800'
         '&family=Source+Serif+4:ital,opsz,wght@0,8..60,300..700;1,8..60,300..700&family=Source+Code+Pro:wght@400..700'
         '&display=swap" rel="stylesheet">')


def esc(s):
    return _html.escape(str(s), quote=True)


def spread(n, start, end, size):
    """Positions of n boxes of the given size, spread evenly from start to end."""
    if n == 1:
        return [start + (end - start - size) / 2]
    gap = (end - start - n * size) / (n - 1)
    return [start + i * (size + gap) for i in range(n)]


class Box:
    """Where a node, zone or chip sits; node() and zone() return one, connect() reads it."""

    def __init__(self, x, y, w, h, id=None):
        self.x, self.y, self.w, self.h, self.id = x, y, w, h, id

    right = property(lambda s: s.x + s.w)
    bottom = property(lambda s: s.y + s.h)
    cx = property(lambda s: s.x + s.w / 2)
    cy = property(lambda s: s.y + s.h / 2)

    def at(self, side, t=0.5):
        """A point on a side ('l', 'r', 't', 'b'), t of the way along it."""
        return {"l": (self.x, self.y + self.h * t), "r": (self.right, self.y + self.h * t),
                "t": (self.x + self.w * t, self.y), "b": (self.x + self.w * t, self.bottom)}[side]


def _words(v):
    if v is None:
        return None
    if isinstance(v, (list, tuple, set)):
        return " ".join(str(x) for x in v)
    return str(v)


class Fig:
    def __init__(self, slug, title, desc, w=960, h=400, eyebrow="Figure · Company X"):
        assert re.match(r"^[a-z][a-z0-9-]*$", slug), f"slug must be lower-case-with-dashes: {slug}"
        self.slug, self.title, self.desc, self.w, self.h, self.eyebrow = slug, title, desc, w, h, eyebrow
        self.zones, self.arrows, self.labels, self.nodes, self.extra = [], [], [], [], []
        self.warnings, self.ids = [], set()

    # ---- helpers ------------------------------------------------------------------
    def _fit(self, text, cls, room, where):
        need = len(str(text)) * CW[cls]
        if need > room:
            self.warnings.append(f"{self.slug}: '{text}' ({cls}) needs ~{need:.0f}px, has {room:.0f}px [{where}]")

    def _attrs(self, meta):
        """data-* attributes of the interactive layer, from the keyword arguments."""
        out = []
        known = {"id": "data-id", "at": "data-at", "layer": "data-layer", "view": "data-view",
                 "detail": "data-detail", "note": "data-note", "src": "data-from", "dst": "data-to",
                 "pick": "data-pick-item"}
        for k in meta:
            if k not in known:
                raise TypeError(f"{self.slug}: unknown argument {k}= (use one of {', '.join(known)})")
        for k, attr in known.items():
            v = _words(meta.get(k))
            if v not in (None, ""):
                out.append(f' {attr}="{esc(v)}"')
        if meta.get("id"):
            self.ids.add(str(meta["id"]))
        return "".join(out)

    def _wrap(self, cls, inner, meta):
        return f'<g class="{cls}"{self._attrs(meta)}>{inner}</g>'

    # ---- primitives -----------------------------------------------------------------
    def zone(self, x, y, w, h, label, style="dash", tone="neutral", label_x=None, **meta):
        """A container: a platform, a trust boundary, a phase. Returns its Box."""
        stroke, fill = ZONE_TONES[tone]
        dash = ' stroke-dasharray="4,4"' if style == "dash" else ""
        lw = len(label) * CW["zone"] + 12
        lx = label_x if label_x is not None else x + 12
        inner = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1"{dash}/>'
                 f'<rect x="{lx}" y="{y - 8}" width="{lw:.0f}" height="16" fill="{PAPER}"/>'
                 f'<text class="zone" x="{lx + 6}" y="{y + 4}">{esc(label.upper())}</text>')
        self.zones.append(self._wrap("fk-zone", inner, meta))
        self._fit(label.upper(), "zone", w - 24, "zone")
        return Box(x, y, w, h, meta.get("id"))

    def node(self, x, y, w, h, name, sub=None, tag=None, kind="platform", limit=None, focal=False, sub2=None,
             verdict=None, step=None, pulse=False, **meta):
        """A box. name may be a list of lines. step= draws a numbered blue badge (and joins click-through step n).
        limit= adds an amber chip (red when it starts with ✕). verdict= replaces the tag with a verdict pill."""
        fill, stroke, tagc, sw, dash = KINDS[kind]
        if focal:
            stroke, sw = ACCENT, 2.5
        if step is not None and "at" not in meta:
            meta["at"] = step
        out = []
        d = f' stroke-dasharray="{dash}"' if dash else ""
        if pulse:   # the decision that is now, or the one open item: use once per figure
            out.append(f'<rect class="fk-pulse" x="{x - 6}" y="{y - 6}" width="{w + 12}" height="{h + 12}" rx="10" fill="none" stroke="{ACCENT}" stroke-width="5"/>')
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>'
                   f'<rect class="fk-box" x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        cx = x + w / 2
        lines = [name] if isinstance(name, str) else list(name)
        top = y + (22 if tag else 10)
        block = 18 * len(lines) + (16 if sub else 0) + (15 if sub2 else 0) + (22 if limit else 0)
        free = h - (top - y) - 8
        if block + 4 > free:
            self.warnings.append(f"{self.slug}: node '{lines[0]}' needs height {top - y + block + 12:.0f}, has {h}")
        ty = top + max(0, (free - block) / 2) + 13
        if tag:
            tw = len(tag) * CW["tag"] + 10
            out.append(f'<rect x="{x + 8}" y="{y + 6}" width="{tw:.0f}" height="14" rx="2" fill="none" stroke="{tagc}" stroke-opacity="0.5" stroke-width="0.8"/>'
                       f'<text class="tag" x="{x + 8 + tw / 2:.1f}" y="{y + 16.5}" text-anchor="middle" fill="{tagc}">{esc(tag)}</text>')
        for ln in lines:
            out.append(f'<text class="nm" x="{cx:.1f}" y="{ty:.1f}" text-anchor="middle">{esc(ln)}</text>')
            self._fit(ln, "nm", w - 12, f"node {lines[0]}")
            ty += 18
        if sub:
            out.append(f'<text class="sub" x="{cx:.1f}" y="{ty - 1:.1f}" text-anchor="middle">{esc(sub)}</text>')
            self._fit(sub, "sub", w - 12, f"sub {lines[0]}")
            ty += 16
        if sub2:
            out.append(f'<text class="sub" x="{cx:.1f}" y="{ty - 2:.1f}" text-anchor="middle">{esc(sub2)}</text>')
            self._fit(sub2, "sub", w - 12, f"sub2 {lines[0]}")
            ty += 15
        if limit:
            lw = len(limit) * CW["lim"] + 14
            lx = cx - lw / 2
            col, bg, ln = (STOP, STOP_50, STOP_LINE) if limit.startswith("✕") else (WARN, WARN_50, WARN_LINE)
            out.append(f'<rect x="{lx:.1f}" y="{ty - 6:.1f}" width="{lw:.0f}" height="17" rx="3" fill="{bg}" stroke="{ln}" stroke-width="0.8"/>'
                       f'<text class="lim" x="{cx:.1f}" y="{ty + 6:.1f}" text-anchor="middle" fill="{col}">{esc(limit)}</text>')
            self._fit(limit, "lim", w - 10, f"limit {lines[0]}")
        if verdict:
            vf, vs, vt = VERDICT[verdict]
            tw = len(verdict) * CW["tag"] + 12
            out.append(f'<rect x="{x + 8}" y="{y - 8}" width="{tw:.0f}" height="16" rx="3" fill="{vf}" stroke="{vs}" stroke-width="0.8"/>'
                       f'<text class="tag" x="{x + 8 + tw / 2:.1f}" y="{y + 3.5}" text-anchor="middle" fill="{vt}" font-weight="600">{esc(verdict.upper())}</text>')
        if step is not None:
            out.append(f'<circle cx="{x - 2}" cy="{y - 2}" r="11" fill="{ACCENT}" stroke="{PAPER}" stroke-width="1.5"/>'
                       f'<text class="stepn" x="{x - 2}" y="{y + 2}" text-anchor="middle">{esc(step)}</text>')
        aria = f' aria-label="{esc(", ".join(lines + ([sub] if sub else [])))}"' if meta.get("id") else ""
        self.nodes.append(self._wrap("fk-node", "".join(out), meta).replace("<g ", f"<g{aria} ", 1))
        return Box(x, y, w, h, meta.get("id"))

    def chip(self, x, y, text, kind="limit", anchor="start", **meta):
        """A free-standing chip: limit (amber), stop (red), good (green), info (grey). Returns its Box."""
        col, bg, ln = {"limit": (WARN, WARN_50, WARN_LINE), "stop": (STOP, STOP_50, STOP_LINE),
                       "good": (GOOD, GOOD_50, GOOD_LINE), "info": (SOFT, "#f5f7f8", RULE),
                       "accent": (PAPER, ACCENT, ACCENT), "agent": (TEAL_DEEP, TEAL_50, "#bde6f8")}[kind]
        w = len(text) * CW["lim"] + 14
        x0 = x if anchor == "start" else x - w if anchor == "end" else x - w / 2
        inner = (f'<rect x="{x0:.1f}" y="{y}" width="{w:.0f}" height="18" rx="3" fill="{bg}" stroke="{ln}" stroke-width="0.8"/>'
                 f'<text class="lim" x="{x0 + w / 2:.1f}" y="{y + 12.5}" text-anchor="middle" fill="{col}">{esc(text)}</text>')
        self.nodes.append(self._wrap("fk-chip", inner, meta))
        return Box(x0, y, w, 18, meta.get("id"))

    def arrow(self, pts, kind="muted", dashed=False, label=None, lx=None, ly=None, width=None,
              end_marker=True, start_marker=False, flow=False, **meta):
        """Orthogonal polyline through pts, with rounded corners. src=/dst= name the boxes it links."""
        col, mk = ARROWS[kind]
        pts = _clean(pts)
        d = f"M{pts[0][0]:g},{pts[0][1]:g}"
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
            if not (x0 == x1 or y0 == y1):
                raise ValueError(f"{self.slug}: diagonal segment {pts[i - 1]}→{pts[i]}")
            r = min(8, abs(x1 - x0 + y1 - y0) / 2, abs(x2 - x1 + y2 - y1) / 2)
            ux = (x1 > x0) - (x1 < x0); uy = (y1 > y0) - (y1 < y0)
            vx = (x2 > x1) - (x2 < x1); vy = (y2 > y1) - (y2 < y1)
            d += f" L{x1 - ux * r:g},{y1 - uy * r:g} Q{x1:g},{y1:g} {x1 + vx * r:g},{y1 + vy * r:g}"
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        if not (xa == xb or ya == yb):
            raise ValueError(f"{self.slug}: diagonal segment {pts[-2]}→{pts[-1]}")
        d += f" L{xb:g},{yb:g}"
        sw = width or (2 if kind == "accent" else 1.5)
        dash = ' stroke-dasharray="5,4"' if dashed or kind == "later" else ""
        me = f' marker-end="url(#{self.slug}-{mk})"' if end_marker else ""
        ms = f' marker-start="url(#{self.slug}-{mk}-start)"' if start_marker else ""
        inner = f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"{dash}{me}{ms}/>'
        if flow:   # a dot travelling the line: direction that matters, on the main path only
            dur = max(1.6, (abs(pts[-1][0] - pts[0][0]) + abs(pts[-1][1] - pts[0][1])) / 140)
            inner += (f'<circle class="fk-dot" r="3.4" fill="{col}" opacity="0"><animateMotion dur="{dur:.1f}s" repeatCount="indefinite" path="{d}"/>'
                      f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.88;1" dur="{dur:.1f}s" repeatCount="indefinite"/></circle>')
        if label:
            if lx is None or ly is None:
                lx, ly = _middle(pts)
                ly += 4
            inner += self._label_svg(lx, ly, label, kind)
        self.arrows.append(self._wrap("fk-link", inner, meta))

    def connect(self, a, b, kind="muted", dashed=False, label=None, via=None, flow=False, **meta):
        """An arrow from box a to box b, routed for you: straight when they face each other,
        otherwise one elbow (via='h' leaves sideways, via='v' leaves from top or bottom)."""
        meta.setdefault("src", a.id)
        meta.setdefault("dst", b.id)
        oy = (max(a.y, b.y), min(a.bottom, b.bottom))
        ox = (max(a.x, b.x), min(a.right, b.right))
        if via != "v" and oy[1] - oy[0] >= 12 and (b.x >= a.right or b.right <= a.x):
            y = (oy[0] + oy[1]) / 2
            pts = [(a.right, y), (b.x, y)] if b.x >= a.right else [(a.x, y), (b.right, y)]
        elif via != "h" and ox[1] - ox[0] >= 12 and (b.y >= a.bottom or b.bottom <= a.y):
            x = (ox[0] + ox[1]) / 2
            pts = [(x, a.bottom), (x, b.y)] if b.y >= a.bottom else [(x, a.y), (x, b.bottom)]
        elif via == "v" or (via is None and (b.y >= a.bottom or b.bottom <= a.y) and not (b.x >= a.right or b.right <= a.x)):
            down = b.cy > a.cy
            y0, y1 = (a.bottom, b.y) if down else (a.y, b.bottom)
            my = (y0 + y1) / 2
            pts = [(a.cx, y0), (a.cx, my), (b.cx, my), (b.cx, y1)]
        else:
            right = b.cx > a.cx
            x0, x1 = (a.right, b.x) if right else (a.x, b.right)
            mx = (x0 + x1) / 2
            pts = [(x0, a.cy), (mx, a.cy), (mx, b.cy), (x1, b.cy)]
        self.arrow(pts, kind=kind, dashed=dashed, label=label, flow=flow, **meta)

    def _label_svg(self, x, y, text, kind="muted", anchor="middle"):
        col = SOFT if kind == "muted" else ARROWS[kind][0] if kind in ARROWS else kind
        w = len(text) * CW["lbl"] + 10
        x0 = x - w / 2 if anchor == "middle" else x if anchor == "start" else x - w
        weight = ' font-weight="600"' if kind in ("accent", "agent") else ""
        return (f'<rect x="{x0:.1f}" y="{y - 11}" width="{w:.0f}" height="15" rx="2" fill="{PAPER}"/>'
                f'<text class="lbl" x="{x0 + w / 2:.1f}" y="{y}" text-anchor="middle" fill="{col}"{weight}>{esc(text)}</text>')

    def label(self, x, y, text, kind="muted", anchor="middle", **meta):
        self.labels.append(self._wrap("fk-label", self._label_svg(x, y, text, kind, anchor), meta))

    def text(self, x, y, text, cls="sub", anchor="start", fill=None, weight=None, **meta):
        f = f' fill="{fill}"' if fill else ""
        wgt = f' font-weight="{weight}"' if weight else ""
        self.nodes.append(self._wrap("fk-text", f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}"{f}{wgt}>{esc(text)}</text>', meta))

    def raw(self, svg, layer="nodes", **meta):
        """Any SVG you draw yourself; layer is the paint order: zones, arrows, labels, nodes, extra."""
        getattr(self, layer).append(self._wrap("fk-raw", svg, meta) if meta else svg)

    def legend(self, y, items):
        """items: (kind, text) pairs. kinds: any node kind, 'limit', 'step', 'v:<verdict>', an arrow kind, 'dashed'."""
        out = [f'<line x1="24" y1="{y - 14}" x2="{self.w - 24}" y2="{y - 14}" stroke="rgba(5,28,44,0.10)" stroke-width="0.8"/>',
               f'<text class="zone" x="24" y="{y + 4}">KEY</text>']
        x = 72
        for kind, text in items:
            if kind in KINDS:
                fill, stroke, _, sw, dash = KINDS[kind]
                dd = f' stroke-dasharray="{dash}"' if dash else ""
                out.append(f'<rect x="{x}" y="{y - 6}" width="18" height="14" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dd}/>')
            elif kind == "limit":
                out.append(f'<rect x="{x}" y="{y - 6}" width="18" height="14" rx="3" fill="{WARN_50}" stroke="{WARN_LINE}"/>')
            elif kind == "step":
                out.append(f'<circle cx="{x + 9}" cy="{y + 1}" r="8" fill="{ACCENT}"/><text class="stepn" x="{x + 9}" y="{y + 4.5}" text-anchor="middle" style="font-size:9.5px">1</text>')
            elif kind.startswith("v:"):
                vf, vs, vt = VERDICT[kind[2:]]
                vw = len(kind[2:]) * CW["tag"] + 12
                out.append(f'<rect x="{x}" y="{y - 7}" width="{vw:.0f}" height="15" rx="3" fill="{vf}" stroke="{vs}" stroke-width="0.8"/>'
                           f'<text class="tag" x="{x + vw / 2:.1f}" y="{y + 3.5}" text-anchor="middle" fill="{vt}" font-weight="600">{esc(kind[2:].upper())}</text>')
                x += vw - 18
            elif kind in ARROWS:
                col = ARROWS[kind][0]
                dd = ' stroke-dasharray="5,4"' if kind == "later" else ""
                out.append(f'<line x1="{x}" y1="{y + 1}" x2="{x + 18}" y2="{y + 1}" stroke="{col}" stroke-width="2"{dd}/>')
            elif kind == "dashed":
                out.append(f'<line x1="{x}" y1="{y + 1}" x2="{x + 18}" y2="{y + 1}" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="5,4"/>')
            else:
                raise ValueError(f"{self.slug}: unknown legend kind {kind}")
            out.append(f'<text class="leg" x="{x + 26}" y="{y + 5}">{esc(text)}</text>')
            x += 26 + len(text) * CW["leg"] + 22
        if x > self.w - 10:
            self.warnings.append(f"{self.slug}: legend too wide ({x:.0f} > {self.w})")
        self.extra.append("".join(out))

    # ---- higher-level primitives ----------------------------------------------------------
    TILE = {"G": (GOOD_50, GOOD), "A": (WARN_50, WARN), "R": (STOP_50, STOP), "N": ("#f5f7f8", MUTED),
            "B": (BLUE_50, ACCENT), "T": (TEAL_50, TEAL_DEEP),
            "y": (GOOD_50, GOOD), "p": (WARN_50, WARN), "n": (STOP_50, STOP), "-": ("#f5f7f8", MUTED)}
    GLYPH = {"y": "✓", "p": "~", "n": "✕", "-": "–"}

    def bracket(self, x1, x2, y, text, kind="info", up=False, **meta):
        """A bracket over a span (under it by default) with its label: 'measured', 'not measured', 'one trace'."""
        col = {"good": GOOD, "stop": STOP, "info": SOFT, "accent": ACCENT, "agent": TEAL}[kind]
        t = -1 if up else 1
        d = f"M{x1},{y - 6 * t} L{x1},{y} L{x2},{y} L{x2},{y - 6 * t}"
        lw = len(text) * CW["lbl"] + 12
        inner = (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.4"/>'
                 f'<text class="lbl" x="{(x1 + x2) / 2:.1f}" y="{y + 16 * t + (4 if not up else 0):.1f}" text-anchor="middle" fill="{col}" font-weight="600">{esc(text)}</text>')
        self._fit(text, "lbl", x2 - x1 + 40, "bracket")
        self.extra.append(self._wrap("fk-bracket", inner, meta))

    def diamond(self, cx, cy, w, h, text, kind="person", **meta):
        """A decision: a question with labelled exits (draw them with connect() or arrow())."""
        fill, stroke, _, sw, dash = KINDS[kind]
        d = f' stroke-dasharray="{dash}"' if dash else ""
        pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
        lines = [text] if isinstance(text, str) else list(text)
        y0 = cy - (len(lines) - 1) * 8 + 5
        inner = (f'<polygon points="{pts}" fill="{PAPER}"/><polygon class="fk-box" points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
                 + "".join(f'<text class="nm" x="{cx}" y="{y0 + i * 16:.1f}" text-anchor="middle" style="font-size:13px">{esc(l)}</text>' for i, l in enumerate(lines)))
        for l in lines:
            self._fit(l, "nm", w * .62, "diamond")
        self.nodes.append(self._wrap("fk-node", inner, meta))
        return Box(cx - w / 2, cy - h / 2, w, h, meta.get("id"))

    def matrix(self, x, y, rows, cols, cells, row_w=220, cw=72, rh=34, head_h=44, best=None, groups=None, **meta):
        """A scoring or coverage grid. rows: [label or (label, note)]; cols: [label];
        cells: {(row, col): value} or a list of lists. Values: y / p / n / - (✓ ~ ✕ –), or a tile
        tone G A R N B T, optionally 'G:runs' to add a short text. best: the row index to frame in blue.
        groups: [(label, first col, last col)] to head groups of columns. Returns the Box."""
        get = (lambda r, c: cells.get((r, c))) if isinstance(cells, dict) else (lambda r, c: cells[r][c] if c < len(cells[r]) else None)
        out = []
        top = y + (18 if groups else 0)
        for g, a, b in groups or []:
            gx1, gx2 = x + row_w + a * cw, x + row_w + (b + 1) * cw
            out.append(f'<text class="zone" x="{(gx1 + gx2) / 2:.1f}" y="{y + 8}" text-anchor="middle">{esc(g.upper())}</text>'
                       f'<line x1="{gx1 + 6}" y1="{y + 14}" x2="{gx2 - 6}" y2="{y + 14}" stroke="{RULE}"/>')
        for j, c in enumerate(cols):
            cx = x + row_w + j * cw + cw / 2
            lines = [c] if isinstance(c, str) else list(c)
            for k, l in enumerate(lines):
                out.append(f'<text class="tag" x="{cx:.1f}" y="{top + head_h - 10 - (len(lines) - 1 - k) * 12}" text-anchor="middle" fill="{SLATE}" style="font-size:10.5px">{esc(l)}</text>')
                self._fit(l, "tag", cw + 4, "matrix head")
        for i, r in enumerate(rows):
            label, note = (r, None) if isinstance(r, str) else (r[0], r[1])
            ry = top + head_h + i * rh
            if best == i:
                out.append(f'<rect x="{x - 6}" y="{ry + 1}" width="{row_w + len(cols) * cw + 12}" height="{rh - 2}" rx="6" fill="{BLUE_50}" stroke="{ACCENT}" stroke-width="1.6"/>')
            out.append(f'<text class="nm" x="{x}" y="{ry + (rh / 2 + 5 if not note else rh / 2 - 1):.1f}" style="font-size:14px">{esc(label)}</text>')
            if note:
                out.append(f'<text class="sub" x="{x}" y="{ry + rh / 2 + 12:.1f}">{esc(note)}</text>')
            self._fit(label, "nm", row_w - 10, "matrix row")
            for j in range(len(cols)):
                v = get(i, j)
                if v is None:
                    continue
                tone, _, txt = str(v).partition(":")
                bg, fg = self.TILE.get(tone, ("#f5f7f8", MUTED))
                tx = x + row_w + j * cw
                out.append(f'<rect x="{tx + 4}" y="{ry + 4}" width="{cw - 8}" height="{rh - 8}" rx="4" fill="{bg}"/>')
                glyph = txt or self.GLYPH.get(tone, "")
                if glyph:
                    out.append(f'<text class="lim" x="{tx + cw / 2:.1f}" y="{ry + rh / 2 + 4:.1f}" text-anchor="middle" fill="{fg}" style="font-size:{13 if len(glyph) < 3 else 10.5}px">{esc(glyph)}</text>')
                    self._fit(glyph, "lim", cw - 8, "matrix cell")
        self.nodes.append(self._wrap("fk-matrix", "".join(out), meta))
        return Box(x, y, row_w + len(cols) * cw, top - y + head_h + len(rows) * rh, meta.get("id"))

    def lanes(self, x, y, lanes, steps, lane_w=180, row_h=58, head_h=40, box_h=40):
        """Who does what, over time, time running down. lanes: [(id, label, kind)].
        steps: [{lane, text, status: today|build|later|option, wait, loop, gate, id, at, note}].
        Today steps are numbered in order; an arrow joins each step to the next, coloured by the next step's status."""
        col = {l[0]: i for i, l in enumerate(lanes)}
        for i, (lid, label, kind) in enumerate(lanes):
            lx = x + i * lane_w
            fill = KINDS[kind][0] if kind in KINDS else PAPER
            self.raw(f'<rect x="{lx}" y="{y}" width="{lane_w}" height="{head_h + len(steps) * row_h + 10}" fill="{"#f9fafb" if i % 2 else PAPER}"/>'
                     f'<rect x="{lx + 6}" y="{y + 4}" width="{lane_w - 12}" height="{head_h - 10}" rx="5" fill="{fill}" stroke="{KINDS.get(kind, KINDS["platform"])[1]}" stroke-width="1"/>'
                     f'<text class="nm" x="{lx + lane_w / 2}" y="{y + head_h / 2 + 3}" text-anchor="middle" style="font-size:13.5px">{esc(label)}</text>'
                     f'<line x1="{lx + lane_w / 2}" y1="{y + head_h}" x2="{lx + lane_w / 2}" y2="{y + head_h + len(steps) * row_h}" stroke="{RULE}" stroke-dasharray="2,4"/>', layer="zones")
            self._fit(label, "nm", lane_w - 20, "lane head")
        prev, n = None, 0
        boxes = []
        for k, st in enumerate(steps):
            status = st.get("status", "today")
            kind = {"build": "gap", "later": "later", "option": "candidate"}.get(status, dict((l[0], l[2]) for l in lanes)[st["lane"]])
            bx = x + col[st["lane"]] * lane_w + 10
            by = y + head_h + k * row_h + (row_h - box_h) / 2
            num = None
            if status == "today":
                n += 1
                num = n
            meta = {m: st[m] for m in ("id", "at", "note", "layer", "view", "detail", "pick") if m in st}
            if num is not None and "at" not in meta:
                meta["at"] = num
            b = self.node(bx, by, lane_w - 20, box_h, st["text"], kind=kind, step=num, focal=bool(st.get("gate")),
                          verdict="to build" if status == "build" else "later" if status == "later" else "option" if status == "option" else None, **meta)
            if st.get("wait"):
                self.chip(bx + lane_w - 16, by + box_h / 2 - 9, st["wait"], kind="info")
            if st.get("loop"):
                self.arrow([(b.right, b.y + 10), (b.right + 14, b.y + 10), (b.right + 14, b.bottom - 10), (b.right, b.bottom - 10)], kind="agent", label=None)
                self.label(b.right + 14, b.y - 2, st["loop"], "agent", anchor="start")
            if prev is not None:
                ak = {"build": "stop", "later": "later", "option": "muted"}.get(status, "accent")
                if prev.cx == b.cx:
                    self.arrow([(prev.cx, prev.bottom), (b.cx, b.y)], kind=ak, dashed=status != "today")
                else:
                    self.arrow([(prev.cx, prev.bottom), (prev.cx, b.cy), (b.x if b.cx > prev.cx else b.right, b.cy)], kind=ak, dashed=status != "today")
            prev = b
            boxes.append(b)
        return boxes

    def ruler(self, x, y, w, groups, lo=10, hi=60 * 86400, label_w=190, bar_h=16, gap=8, ticks=None, fmt=None):
        """Limits on a log axis, compared only within a kind. groups: [(group label, [(name, seconds, text, dashed)])].
        seconds=None draws 'no limit →'. ticks: [(seconds, label)]."""
        import math
        fmt = fmt or (lambda v: f"{v:g}")
        ax0, ax1 = x + label_w, x + w
        pos = lambda v: ax0 + (math.log10(max(v, lo)) - math.log10(lo)) / (math.log10(hi) - math.log10(lo)) * (ax1 - ax0)
        ticks = ticks or [(10, "10 s"), (60, "1 min"), (600, "10 min"), (3600, "1 h"), (6 * 3600, "6 h"), (86400, "1 day"), (7 * 86400, "1 wk"), (30 * 86400, "30 d")]
        rows = sum(len(g[1]) for g in groups) * (bar_h + gap) + len(groups) * 26
        out = []
        for v, t in ticks:
            px = pos(v)
            out.append(f'<line x1="{px:.1f}" y1="{y}" x2="{px:.1f}" y2="{y + rows + 8}" stroke="{RULE}" stroke-dasharray="2,3"/>'
                       f'<text class="tag" x="{px:.1f}" y="{y + rows + 22}" text-anchor="middle" fill="{SOFT}" style="font-size:10.5px">{esc(t)}</text>')
        cy = y
        for g, items in groups:
            out.append(f'<text class="zone" x="{x}" y="{cy + 14}">{esc(g.upper())}</text>')
            cy += 22
            for name, v, text, dashed in [tuple(i) + (None,) * (4 - len(i)) for i in items]:
                out.append(f'<text class="sub" x="{x + 10}" y="{cy + bar_h - 3}" fill="{INK}">{esc(name)}</text>')
                self._fit(name, "sub", label_w - 16, "ruler label")
                if v is None:
                    out.append(f'<rect x="{ax0}" y="{cy}" width="{ax1 - ax0}" height="{bar_h}" rx="3" fill="{TEAL_50}" stroke="{TEAL}" stroke-dasharray="5,4"/>'
                               f'<text class="lim" x="{ax1 - 8}" y="{cy + bar_h - 4}" text-anchor="end" fill="{TEAL_DEEP}">{esc(text or "no limit →")}</text>')
                else:
                    px = pos(v)
                    dd = ' stroke-dasharray="4,3"' if dashed else ""
                    inside = px > ax1 - 70   # near the end of the axis, the value goes inside the bar
                    out.append(f'<rect x="{ax0}" y="{cy}" width="{max(4, px - ax0):.1f}" height="{bar_h}" rx="3" fill="{WARN_50}" stroke="{WARN_LINE}"{dd}/>'
                               f'<text class="lim" x="{px - 6 if inside else px + 6:.1f}" y="{cy + bar_h - 4}" fill="{WARN}" '
                               f'text-anchor="{"end" if inside else "start"}">{esc(text or fmt(v))}</text>')
                cy += bar_h + gap
            cy += 4
        self.nodes.append("".join(out))
        return Box(x, y, w, rows + 26)

    def milestones(self, x, y, w, items, lessons=False):
        """Order only, no time scale. items: [{label, sub, state: done|now|open|abandoned, lesson}].
        done = navy dot on the done segment; now = the decision of the moment (pulses); open = amber; abandoned = red dashed start."""
        n = len(items)
        xs = [x + 20 + i * (w - 40) / max(1, n - 1) for i in range(n)]
        out = [f'<line x1="{xs[0]}" y1="{y}" x2="{xs[-1]}" y2="{y}" stroke="{RULE}" stroke-width="4" stroke-linecap="round"/>']
        last_done = max([i for i, it in enumerate(items) if it.get("state") in ("done", "now")] or [0])
        out.append(f'<line x1="{xs[0]}" y1="{y}" x2="{xs[last_done]}" y2="{y}" stroke="{ACCENT}" stroke-width="4" stroke-linecap="round"/>')
        for i, it in enumerate(items):
            stt, px = it.get("state", "done"), xs[i]
            if stt == "abandoned" and i + 1 < n:
                out.append(f'<line x1="{px}" y1="{y}" x2="{xs[i + 1]}" y2="{y}" stroke="{STOP}" stroke-width="4" stroke-dasharray="6,5"/>')
            fill, stroke = {"done": (ACCENT, ACCENT), "now": (PAPER, ACCENT), "open": (WARN_50, WARN), "abandoned": (STOP_50, STOP), "later": (PAPER, LATER)}[stt]
            if stt == "now":
                out.append(f'<circle class="fk-pulse" cx="{px}" cy="{y}" r="15" fill="none" stroke="{ACCENT}" stroke-width="5"/>')
            out.append(f'<circle cx="{px}" cy="{y}" r="8" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')
            out.append(f'<text class="nm" x="{px}" y="{y - 22}" text-anchor="middle" style="font-size:13.5px">{esc(it["label"])}</text>')
            room = (w - 40) / max(1, n - 1) - 8
            self._fit(it["label"], "nm", room, "milestone")
            if it.get("sub"):
                out.append(f'<text class="sub" x="{px}" y="{y + 26}" text-anchor="middle">{esc(it["sub"])}</text>')
            if lessons and it.get("lesson"):
                out.append(f'<text class="tag" x="{px}" y="{y + 46}" text-anchor="middle" fill="{TEAL_DEEP}" font-weight="600">LESSON</text>')
                for k, line in enumerate(it["lesson"] if isinstance(it["lesson"], list) else [it["lesson"]]):
                    out.append(f'<text class="sub" x="{px}" y="{y + 62 + k * 14}" text-anchor="middle" fill="{INK}">{esc(line)}</text>')
                    self._fit(line, "sub", room, "lesson")
        self.nodes.append("".join(out))

    def waterfall(self, x, y, w, h, start, steps, end, fmt=None, base=0, better="up"):
        """A bridge from start to end: start and end bars navy and full; drivers float on the running total,
        green when good, red when bad, in causal order. start/end: (label, value); steps: [(label, delta, good?)].
        better="down" when a fall is good (lead time, cost, defects)."""
        fmt = fmt or (lambda v: f"{v:+g}")
        vals, run = [start[1]], start[1]
        for _, dv, *_ in steps:
            run += dv; vals.append(run)
        top = max(vals + [end[1]]); low = min([base] + vals + [end[1]])
        sy = lambda v: y + h - 30 - (v - low) / (top - low or 1) * (h - 60)
        n = len(steps) + 2
        bw = (w - (n - 1) * 14) / n
        out = []
        def bar(i, v0, v1, fill, text, label):
            bx = x + i * (bw + 14)
            y0, y1 = sorted((sy(v0), sy(v1)))
            out.append(f'<rect x="{bx:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{max(2, y1 - y0):.1f}" rx="2" fill="{fill}"/>'
                       f'<text class="lim" x="{bx + bw / 2:.1f}" y="{y0 - 6:.1f}" text-anchor="middle" fill="{INK}">{esc(text)}</text>'
                       f'<text class="sub" x="{bx + bw / 2:.1f}" y="{y + h - 10}" text-anchor="middle" fill="{INK}">{esc(label)}</text>')
            self._fit(label, "sub", bw + 12, "waterfall label")
            return bx
        bar(0, base, start[1], ACCENT, f"{start[1]:g}", start[0])
        run = start[1]
        for i, st in enumerate(steps, 1):
            label, dv = st[0], st[1]
            good = st[2] if len(st) > 2 else (dv >= 0) == (better == "up")
            bx = bar(i, run, run + dv, GOOD if good else STOP, fmt(dv), label)
            nxt = x + (i + 1) * (bw + 14)
            out.append(f'<line x1="{bx - 14 + 0:.1f}" y1="{sy(run):.1f}" x2="{bx:.1f}" y2="{sy(run):.1f}" stroke="{MUTED}" stroke-dasharray="3,3"/>')
            run += dv
        bx = bar(n - 1, base, end[1], ACCENT, f"{end[1]:g}", end[0])
        out.append(f'<line x1="{bx - 14:.1f}" y1="{sy(run):.1f}" x2="{bx:.1f}" y2="{sy(run):.1f}" stroke="{MUTED}" stroke-dasharray="3,3"/>')
        out.append(f'<line x1="{x}" y1="{sy(base):.1f}" x2="{x + w}" y2="{sy(base):.1f}" stroke="{RULE}"/>')
        self.nodes.append("".join(out))

    def bubbles(self, x, y, w, h, items, xlabel, ylabel, quadrants=None, hot=("tr",)):
        """A 2 × 2: x and y in 0..1, r = a third metric (px), at most ~6 bubbles, labelled directly.
        items: [(label, x, y, r, tone, value text)]; quadrants: {"tl": "…", "tr": "…", "bl": "…", "br": "…"}."""
        out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PAPER}" stroke="{RULE}"/>']
        for q in hot:
            qx = x + (w / 2 if q[1] == "r" else 0); qy = y + (0 if q[0] == "t" else h / 2)
            out.append(f'<rect x="{qx}" y="{qy}" width="{w / 2}" height="{h / 2}" fill="{BLUE_50}"/>')
        out.append(f'<line x1="{x + w / 2}" y1="{y}" x2="{x + w / 2}" y2="{y + h}" stroke="{RULE}" stroke-width="1.2"/>'
                   f'<line x1="{x}" y1="{y + h / 2}" x2="{x + w}" y2="{y + h / 2}" stroke="{RULE}" stroke-width="1.2"/>')
        for q, t in (quadrants or {}).items():
            tx = x + (w - 12 if q[1] == "r" else 12); ty = y + (20 if q[0] == "t" else h - 12)
            out.append(f'<text class="zone" x="{tx}" y="{ty}" text-anchor="{"end" if q[1] == "r" else "start"}">{esc(t.upper())}</text>')
        out.append(f'<text class="lbl" x="{x + w / 2}" y="{y + h + 24}" text-anchor="middle" fill="{SOFT}">{esc(xlabel)} →</text>'
                   f'<text class="lbl" x="{x - 14}" y="{y + h / 2}" text-anchor="middle" fill="{SOFT}" transform="rotate(-90 {x - 14} {y + h / 2})">{esc(ylabel)} →</text>')
        if len(items) > 6:
            self.warnings.append(f"{self.slug}: {len(items)} bubbles; above ~6, use a table")
        for label, bx, by, r, tone, val in items:
            bg, fg = self.TILE.get(tone, (BLUE_50, ACCENT))
            cx, cy = x + bx * w, y + (1 - by) * h
            out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{bg}" stroke="{fg}" stroke-width="1.5"/>'
                       f'<text class="lim" x="{cx:.1f}" y="{cy + 4:.1f}" text-anchor="middle" fill="{fg}">{esc(val)}</text>'
                       f'<text class="nm" x="{cx:.1f}" y="{cy + r + 16:.1f}" text-anchor="middle" style="font-size:13px">{esc(label)}</text>')
        self.nodes.append("".join(out))

    def unit_grid(self, x, y, cols, items, size=22, gap=5, legend=None):
        """One square per unit (an app, a team, a case). items: [{tone, id, label, ring, pick}]: tone G A R N B T.
        Real cases ring in ink; say in the caption which units are illustrative."""
        out = []
        for i, it in enumerate(items):
            r, c = divmod(i, cols)
            ux, uy = x + c * (size + gap), y + r * (size + gap)
            bg = {"G": GOOD_LINE, "B": "#c9d5ff", "A": WARN_LINE, "R": STOP_LINE, "T": "#bde6f8", "N": "#e2e6e9"}.get(it.get("tone", "N"), "#e2e6e9")
            fg = self.TILE.get(it.get("tone", "N"), ("", MUTED))[1]
            meta = {k: it[k] for k in ("id", "pick", "note", "layer", "view") if k in it}
            inner = f'<rect class="fk-box" x="{ux}" y="{uy}" width="{size}" height="{size}" rx="3" fill="{bg}" stroke="{fg}" stroke-width="{2.4 if it.get("ring") else 0.8}"/>'
            if it.get("ring"):
                inner += f'<rect x="{ux - 4}" y="{uy - 4}" width="{size + 8}" height="{size + 8}" rx="5" fill="none" stroke="{INK}" stroke-width="1.6"/>'
            if it.get("label"):
                inner += f'<text class="tag" x="{ux + size / 2}" y="{uy + size / 2 + 3.5}" text-anchor="middle" fill="{fg}" font-weight="700">{esc(it["label"])}</text>'
            self.nodes.append(self._wrap("fk-unit", inner, meta) if meta else inner)
        rows = (len(items) + cols - 1) // cols
        return Box(x, y, cols * (size + gap) - gap, rows * (size + gap) - gap)

    def bars(self, x, y, w, items, thresholds=(50, 80), target=None, label_w=170, bar_h=16, gap=12, unit="%"):
        """Scores as bars coloured by threshold (red under the first, amber under the second, green above),
        with an optional target row in navy. items: [(label, value 0..100)]."""
        out, cy = [], y
        rows = list(items) + ([("Target", target, True)] if target is not None else [])
        for row in rows:
            label, v = row[0], row[1]
            is_target = len(row) > 2
            col = ACCENT if is_target else STOP if v < thresholds[0] else WARN if v < thresholds[1] else GOOD
            bw = (w - label_w - 50) * v / 100
            weight = ' font-weight="600"' if is_target else ""
            out.append(f'<text class="sub" x="{x}" y="{cy + bar_h - 3}" fill="{INK}"{weight}>{esc(label)}</text>'
                       f'<rect x="{x + label_w}" y="{cy}" width="{w - label_w - 50}" height="{bar_h}" rx="3" fill="#f2f4f6"/>'
                       f'<rect x="{x + label_w}" y="{cy}" width="{bw:.1f}" height="{bar_h}" rx="3" fill="{col}"/>'
                       f'<text class="lim" x="{x + label_w + bw + 6:.1f}" y="{cy + bar_h - 3}" fill="{col}">{v:g}{unit}</text>')
            self._fit(label, "sub", label_w - 8, "bar label")
            cy += bar_h + gap
        self.nodes.append("".join(out))
        return Box(x, y, w, cy - y)

    # ---- output -----------------------------------------------------------------------
    def svg(self):
        s = self.slug
        markers = "".join(
            f'<marker id="{s}-{mk}" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{col}"/></marker>'
            f'<marker id="{s}-{mk}-start" markerWidth="8" markerHeight="6" refX="1" refY="3" orient="auto"><polygon points="8 0, 0 3, 8 6" fill="{col}"/></marker>'
            for col, mk in ARROWS.values())
        style = "".join(f"#{s} {rule}" for rule in (
            ".nm{font-family:var(--sans,'Source Sans 3',Arial,sans-serif);font-weight:600;font-size:15px;fill:#051c2c}",
            ".sub{font-family:var(--mono,'Source Code Pro',ui-monospace,monospace);font-size:11.5px;fill:#566470}",
            ".tag{font-family:var(--mono,'Source Code Pro',ui-monospace,monospace);font-size:9.5px;letter-spacing:.08em}",
            ".lbl{font-family:var(--mono,'Source Code Pro',ui-monospace,monospace);font-size:10.5px;letter-spacing:.06em}",
            ".lim{font-family:var(--mono,'Source Code Pro',ui-monospace,monospace);font-size:10.5px;font-weight:600}",
            ".zone{font-family:var(--mono,'Source Code Pro',ui-monospace,monospace);font-size:10.5px;letter-spacing:.14em;fill:#59666f}",
            ".leg{font-family:var(--sans,'Source Sans 3',Arial,sans-serif);font-size:12.5px;fill:#2e3e4b}",
            ".call{font-family:var(--serif,'Source Serif 4',Georgia,serif);font-style:italic;font-size:16px;fill:#051c2c}",
            ".big{font-family:var(--serif,'Source Serif 4',Georgia,serif);font-size:22px;fill:#051c2c}",
            ".stepn{font-family:var(--sans,'Source Sans 3',Arial,sans-serif);font-weight:700;font-size:11.5px;fill:#fff}"))
        return (f'<svg id="{s}" class="fk" viewBox="0 0 {self.w} {self.h}" xmlns="http://www.w3.org/2000/svg" role="img" '
                f'aria-labelledby="{s}-title {s}-desc"><title id="{s}-title">{esc(self.title)}</title>'
                f'<desc id="{s}-desc">{esc(self.desc)}</desc><style>{style}</style><defs>{markers}</defs>'
                f'<rect width="100%" height="100%" fill="{PAPER}"/>'
                + "".join(self.zones) + "".join(self.arrows) + "".join(self.labels) + "".join(self.nodes) + "".join(self.extra)
                + "</svg>")

    def figure(self, caption="", steps=None, walk=None, build=False, views=None, layers=None, detail=None,
               focus=None, note=None, narrow=None, below=None, min_px=None, details=None, pick_default=None,
               pick_hover=True, panel="Hover or select an item to see its detail.", zoom=None):
        """The figure as a deck fragment: <figure class="figbox dd">, interactive when asked.
        steps: one sentence per click-through step (elements join a step with at=).
        build: hide what belongs to later steps while walking (a path told step by step).
        views: [("today", "Today"), ("target", "Target", "hint")]; the first is shown first.
        layers: [("controls", "Controls", True)]; detail: [(1, "Overview"), (2, "Detail")].
        narrow: a second Fig drawn for phones, shown while the figure is narrower than below px."""
        spec = {}
        if views:
            spec["views"] = [dict(zip(("id", "label", "hint"), v)) for v in views]
        if layers:
            spec["layers"] = [{"id": l[0], "label": l[1], "on": l[2] if len(l) > 2 else True} for l in layers]
        if detail:
            spec["detail"] = [{"level": d[0], "label": d[1], "on": i == 0} for i, d in enumerate(detail)]
        ids = self.ids | (narrow.ids if narrow else set())
        if focus is False:
            spec["focus"] = False
        if note:
            spec["note"] = note
        interactive = bool(spec.get("views") or spec.get("layers") or spec.get("detail") or (ids and focus is not False))
        attrs = f' id="fig-{self.slug}"'
        if interactive:
            attrs += " data-ifig"
        if zoom or (zoom is None and self.w >= 720):
            attrs += " data-zoom"
        if details:   # {item id: html}; items join with pick="id"
            attrs += ' data-pick' + ('' if pick_hover else '="click"') + (f' data-pick-default="{esc(pick_default)}"' if pick_default else "")
        if steps:
            attrs += f' data-walk="{esc(walk or "Use the arrows to walk through the figure.")}"'
            if build:
                attrs += ' data-walk-mode="build"'
        mn = min_px or int(self.w * .75)
        body = []
        if interactive:
            body.append(f'<script type="application/json" class="ifig-spec">{json.dumps(spec, ensure_ascii=False)}</script>')
        if narrow:
            nmn = int(narrow.w * .75)
            body.append(f'<div class="dd-scroll" data-variant="wide" style="--dd-min:{mn}px;--dd-max:{self.w}px">{self.svg()}</div>')
            body.append(f'<div class="dd-scroll" data-variant="narrow" data-below="{below or mn}" hidden '
                        f'style="--dd-min:{min(nmn, 300)}px;--dd-max:{narrow.w}px">{narrow.svg()}</div>')
        else:
            body.append(f'<div class="dd-scroll" style="--dd-min:{mn}px;--dd-max:{self.w}px">{self.svg()}</div>')
        if details:
            body.append(f'<div class="pick-panel" data-pick-panel aria-live="polite"><p>{panel}</p></div>')
            body.extend(f'<div data-pick-for="{esc(k)}">{v}</div>' for k, v in details.items())
        if steps:
            body.append('<ol class="walk-steps">' + "".join(f"<li>{s}</li>" for s in steps) + "</ol>")
            used = set()
            for part in self.nodes + self.arrows + self.labels + self.zones + (narrow.nodes + narrow.arrows if narrow else []):
                for m in re.finditer(r'data-at="([^"]+)"', part):
                    used.update(int(x) for x in m.group(1).split())
            missing = [i for i in range(1, len(steps) + 1) if i not in used]
            extra = sorted(u for u in used if u > len(steps))
            for w in ([f"{self.slug}: no element joins step(s) {missing} (use at=)"] if missing else []) + \
                     ([f"{self.slug}: elements join step(s) {extra} but only {len(steps)} steps are written"] if extra else []):
                if w not in self.warnings:
                    self.warnings.append(w)
        if caption:
            body.append(f'<figcaption class="figcap">{caption}</figcaption>')
        return f'<figure class="figbox dd"{attrs}>' + "".join(body) + "</figure>\n"

    def save_embed(self, path, **kw):
        """Write the deck fragment, for <!-- @include figures/<slug>.html -->."""
        frag = self.figure(**kw)
        pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(path).write_text(frag, encoding="utf-8")
        self._report(path)
        return path

    def save(self, path, lede=None, **kw):
        """Write a standalone page: the figure, its controls, the Company X tokens, works offline."""
        body = (f'<p class="eyebrow">{esc(self.eyebrow)}</p><h1>{esc(self.title)}</h1>'
                f'<p class="lede">{esc(lede or self.desc)}</p>\n{self.figure(**kw)}')
        _write_page(path, self.title, body, single=True)
        self._report(path)
        return path

    def _report(self, path):
        for w in self.warnings:
            print("WARN", w)
        print(f"figure -> {path} ({self.w}x{self.h}, {len(self.ids)} selectable boxes, {len(self.warnings)} warnings)")


def sheet(path, title, lede, figs, eyebrow="Figures · Company X"):
    """Several figures on one page: figs is a list of (Fig, figure keyword arguments, heading)."""
    parts = [f'<p class="eyebrow">{esc(eyebrow)}</p><h1>{esc(title)}</h1><p class="lede">{esc(lede)}</p>']
    for f, kw, head in figs:
        parts.append(f'<h2 class="figsheet-h">{esc(head or f.title)}</h2><p class="figsheet-d">{esc(f.desc)}</p>{f.figure(**kw)}')
        for w in f.warnings:
            print("WARN", w)
    _write_page(path, title, "\n".join(parts), single=False)
    print(f"sheet -> {path} ({len(figs)} figures)")
    return path


def _write_page(path, title, body, single):
    deck_css = (ASSETS / "studio-deck.css").read_text(encoding="utf-8")
    tokens = re.search(r":root\s*\{.*?\n\}", deck_css, re.S)
    css = (tokens.group(0) if tokens else "") + "\n" + (ASSETS / "studio-figure.css").read_text(encoding="utf-8")
    js = (ASSETS / "studio-figure.js").read_text(encoding="utf-8")
    page = (f'<!DOCTYPE html>\n<html lang="en"{" data-ifig-page" if single else ""}>\n<head>\n<meta charset="UTF-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1.0">\n<title>{esc(title)}</title>\n'
            f'<!-- figkit · brand profile -->\n{FONTS}\n<style>\n{css}\n</style>\n</head>\n<body>\n'
            f'<main class="figpage">{body}</main>\n<script>\n{js}</script>\n</body>\n</html>\n')
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(page, encoding="utf-8")

def _clean(pts):
    """Drop repeated points and points in the middle of a straight run."""
    out = []
    for p in pts:
        p = (float(p[0]), float(p[1]))
        if out and p == out[-1]:
            continue
        if len(out) >= 2:
            (x0, y0), (x1, y1) = out[-2], out[-1]
            if (x0 == x1 == p[0]) or (y0 == y1 == p[1]):
                out[-1] = p
                continue
        out.append(p)
    if len(out) < 2:
        raise ValueError(f"an arrow needs two distinct points: {pts}")
    return out


def _middle(pts):
    """The middle of the longest segment: where an arrow's label reads best."""
    best, at = -1, pts[0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = abs(x1 - x0) + abs(y1 - y0)
        if n > best:
            best, at = n, ((x0 + x1) / 2, (y0 + y1) / 2)
    return at
