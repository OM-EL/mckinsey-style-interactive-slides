# The figure kit: `scripts/figkit.py`

Python, standard library only. You place boxes; the kit draws them in the Company X
skin, routes arrows, warns when a label will not fit, and writes the figure as
a deck fragment, a standalone page, or a sheet of several figures. Every
element can carry the attributes of the interactive layer
(`33-interactive-figures.md`), so one drawing can be static or interactive.
Generalised from the architecture atlas figure scripts; the Product X and
storyteller kit types are added as primitives.

Start from `templates/figure.py`; every type is drawn in
`examples/figures-src/kit_gallery.py` (output: `examples/figures/kit-gallery.html`).

## 1. The figure

    from figkit import Fig, sheet, spread
    f = Fig("slug", "Title, a claim", "What the figure shows, for screen readers.", w=960, h=400)

- `slug`: lower-case with dashes; it scopes the styles and the arrow markers,
  so several figures can share a page.
- Width 960 is the deck default. A slide band is 960 × 280 to 340; a document
  figure 960 × 400 to 560. Shapes for phones: give a `narrow` drawing (section 4).
- The type floor is built in (names 15px, subs 11.5px, tags 9.5 to 10.5px).
  Do not shrink type to make something fit: shorten the label or grow the box.

## 2. Primitives (all return a `Box` with x, y, w, h, cx, cy, right, bottom, `at(side, t)`)

| Call | Draws | Notes |
|---|---|---|
| `zone(x, y, w, h, label, style="dash"\|"solid", tone=neutral\|teal\|blue\|slate\|stop\|good)` | a container: platform, trust boundary, phase, the run | the label sits on the top edge |
| `node(x, y, w, h, name, sub=, sub2=, tag=, kind=, limit=, verdict=, step=, focal=, pulse=)` | a box | `kind`: platform, agent (teal), person (blue), code / store (slate), ext, candidate, gap (red dashed: to build), later (grey dashed), good. `limit` = an amber chip, red when it starts with ✕. `verdict` = chosen, option, later, people, not needed, to build, today, kept, dropped. `step=n` draws a blue number and joins step n. `focal` = the one box the figure is about. `pulse` = the one decision of the moment |
| `chip(x, y, text, kind=limit\|stop\|good\|info\|accent\|agent, anchor=)` | a free chip | the teal `agent` chip is the concrete case line ("Case: …") |
| `connect(a, b, kind=, dashed=, label=, via="h"\|"v", flow=)` | an arrow between two boxes, routed for you | straight when they face each other, else one elbow. `kind`: muted, accent (runs today), link, agent, stop (to build, output only), later, good. Labels in UPPERCASE verbs (STARTS, CALLS, OUTPUT ONLY). `flow=True`: a travelling dot, for the main path only |
| `arrow(pts, …)` | an orthogonal polyline through points | for loop-backs and bends `connect` cannot guess |
| `label(x, y, text, kind)` · `text(x, y, text, cls)` | free labels | `cls`: nm, sub, tag, lbl, lim, zone, leg, call (serif italic take-away), big |
| `legend(y, [(kind, text)])` | the KEY row | kinds, `limit`, `step`, `v:<verdict>`, arrow kinds, `dashed` |
| `bracket(x1, x2, y, text, kind=good\|stop\|info\|accent\|agent, up=)` | a bracket under (or over) a span | "measured by the tooling" / "measured by nobody"; "one trace" |
| `diamond(cx, cy, w, h, text, kind=person)` | a decision | draw YES green and NO dashed `later` back with `arrow` |
| `matrix(x, y, rows, cols, cells, row_w=, cw=, rh=, best=, groups=)` | a scoring or coverage grid | cells `y p n -` (✓ ~ ✕ –) or tiles `G A R N B T`, with a word after a colon (`"R:build"`); `best` frames one row in blue; `groups` heads groups of columns |
| `lanes(x, y, lanes, steps, lane_w=, row_h=)` | a time-down sequence | `steps`: `{lane, text, status: today\|build\|later\|option, wait, loop, gate, at, id}`; today steps are numbered |
| `ruler(x, y, w, groups, lo=, hi=, ticks=)` | limits on a log axis | `(name, seconds, text, dashed)`; `None` seconds = "no limit →"; compare within a group only |
| `milestones(x, y, w, items, lessons=)` | order without a time axis | `state`: done, now (pulses), open, abandoned, later; `lesson` lines under each stop |
| `waterfall(x, y, w, h, start, steps, end, better="up"\|"down")` | a bridge | `better="down"` when a fall is good (lead time, cost) |
| `bubbles(x, y, w, h, items, xlabel, ylabel, quadrants=, hot=)` | a 2 × 2 with bubble size | at most ~6 bubbles; warns above |
| `unit_grid(x, y, cols, items, size=, gap=)` | one square per unit | `tone` G B A R T N; `ring` = the real case; `pick` = detail on demand |
| `bars(x, y, w, items, thresholds=(50, 80), target=)` | scores coloured by threshold | a navy target row |
| `raw(svg, layer=, **meta)` | your own SVG | the escape hatch; keep the tokens |
| `spread(n, start, end, size)` | n positions spread evenly | for rows and columns of equal boxes |

Every primitive accepts the interactive keywords: `id=`, `at=`, `layer=`,
`view=`, `detail=`, `note=`, `pick=`; arrows also take `src=` / `dst=`
(`connect` fills them from the boxes' ids).

## 3. Output

| Call | Writes | Use |
|---|---|---|
| `f.save_embed("figures/slug.html", caption=…, **interactive)` | `<figure class="figbox dd">` fragment | `<!-- @include figures/slug.html -->` in a deck source |
| `f.save("slug.page.html", lede=…, **interactive)` | a standalone page with the runtime, works offline | a figure sent on its own; its state lives in the URL hash |
| `sheet(path, title, lede, [(fig, kwargs, heading)])` | several figures on one page | a figure sheet for a review or a document |
| `f.figure(**kw)` | the fragment as a string | when you assemble pages yourself |

Interactive keyword arguments (all optional): `steps=[…]` one sentence per
step · `build=True` hide later steps while walking · `views=[(id, label, hint)]`
· `layers=[(id, label, on)]` · `detail=[(1, "Overview"), (2, "Detail")]` ·
`focus=False` to turn off selection · `narrow=Fig(…)` + `below=640` · `details={pick
id: html}` + `pick_default=` + `pick_hover=False` · `zoom=False` to drop the
Enlarge button (on by default from 720px wide) · `note=` the line shown before
anything is selected.

The kit prints a `WARN` line for every label that will not fit, every node too
short for its lines, a legend wider than the figure, and every step no
element joins. Fix every warning before embedding.

## 4. Drawing for phones

A wide figure scrolls inside its own box under its minimum width (75% of the
viewBox by default). When the figure matters on a phone, draw a second, tall
`Fig` with the same ids (a vertical path, fewer boxes) and pass it as
`narrow=`; the runtime shows it under `below` pixels and keeps the selection
working on both.

## 5. Conventions

- One figure, one claim: the title is the take-away, the caption says how to
  read it or what to keep.
- Teal is the agent, blue the person or decision, slate plain code; never use
  colour for decoration.
- Number only what runs today, in order. To build is red dashed with a TO BUILD
  pill; later is grey dashed with a LATER pill.
- Keep the source script next to the deck (`figures-src/fig_<slug>.py`) so a
  figure can be fixed, not redrawn.
