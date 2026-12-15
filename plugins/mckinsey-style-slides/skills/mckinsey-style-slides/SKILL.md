---
name: mckinsey-style-slides
description: Analyse a subject, write its story, then build the best support in Company X's identity - an interactive guided deck (the default; no 16:9 slides unless asked), a single figure, an interactive figure (steps, views, layers, detail levels, focus, before/after, detail on demand, a narrow drawing for phones), or a multi-dimension explorable map (pivot any two dimensions, numbered paths, comparisons, coverage, links). Covers storymap, story brief (governing thought, SCQA, MECE, action titles), nine deck archetypes including experience report, decision proposal, hands-on workshop and group discussion, about fifty figure types by reader question across a built-in engine, a Python figure kit, diagram-design and the map, plain-English copy with sourced evidence, then build and check. Use for slides, McKinsey-style or consulting-style slides, a deck, a presentation, a briefing, a workshop or discussion guide, an experience report, an architecture or stack map, a diagram, or to restyle a deck the Company X way.
tags: ['slides', 'mckinsey-style', 'consulting', 'presentation', 'deck', 'storytelling', 'diagram', 'interactive', 'map', 'workshop', 'brand']
version: '1.1.0'
compatibility: ['claude-code']
---

# McKinsey-style interactive slides

A method and a kit. The method comes from four references: an interactive
hands-on guide, the Product X experience report (deck, report and story brief),
the storyteller kit it was written with, and the architecture atlas (a
discussion guide, a figure set and an explorable map). What made them good is
not their widgets: a story approved before it is styled, one idea per sheet,
a title that states a claim, the reader always knows where they are, every
number carries its source, limits are said once and completely, and the
figure is chosen for the question the reader has at that moment.

**Adapt, never stamp.** Every component, figure and interaction has a "use
when" rule. A decision deck has no hints and no clocks; a lab has no evidence
cards; a figure gets interaction only when it answers a second question.
If nothing in the kit fits an idea, write a plain sentence or a table.

## Pick the deliverable

| The user needs… | Make | Default |
|---|---|---|
| support for a talk, a meeting, a workshop, a reading afterwards | a **guided deck**: sheets one at a time, a map, the margin column, print | yes |
| one picture for a sheet, a document or a ticket | a **figure** (static) | |
| one picture that must answer two questions (today and target, overview and detail, what one box touches) | an **interactive figure** | |
| a system readers will explore with their own questions, along several dimensions | an **explorable map**, linked from the deck | |
| a figure inside a Markdown document | **Mermaid with the Company X classes** | |

**Do not make 16:9 slides** unless the user explicitly asks; the stylesheet
keeps a `.slide` layer for that request (`60-components.md` §8). A deck and a
map often go together: the deck tells, the map lets the reader explore.

## The phases

Run them in order. Each writes one artefact that the next reads. Do not skip
phases 1 and 2 for anything longer than three sheets: most weak decks fail
there, not in the styling.

| # | Phase | Read | Produces |
|---|-------|------|----------|
| 1 | Analyse the subject | `references/10-analyse.md` | `storymap.md` (`templates/storymap.md`) |
| 2 | Write the story brief | `references/25-story-brief.md` | `story-brief.md` (`templates/story-brief.md`) |
| 3 | Shape the storyline | `references/20-storyline.md` | `outline.md` (`templates/outline.md`) |
| 4 | Choose the figures | `references/30-figures.md`, `31-figure-catalogue.md` | a figure plan: question → type → engine → interaction |
| 5 | Write the copy | `references/40-voice.md` | the text of every sheet |
| 6 | Build | `50-identity.md`, `60-components.md`, `70-runtime.md`; figures `32`–`35` | `<deck>.src.html` → `<deck>.html`; figures; `map.html` |
| 7 | Check | `references/90-checklist.md` | passing checks, screenshots at 1440px and 390px, fixes |

`references/00-reverse-engineering.md` explains what was learnt from each
reference and why each pattern exists. Read it once.

### 1. Analyse (always)
Reader, situation, promise, the one sentence, spine, actors, decisions,
stories, evidence, traps. Mine the material the user gave; ask at most three
questions, and only ones that change the structure (the goal type first:
convince, demonstrate, compare and defer, inform, enable).

### 2. Story brief (decks of 6+ sheets)
Form, goal type, audience and the decision they take, governing thought,
SCQA, MECE support, arc, named threads, the recurring concrete instance, rule
vs instance, evidence discipline, one action title per sheet, an owner-dated
close, a Green / Amber / Red self-critique, the read-through and swap tests,
what is still open. **Show the brief to the user before building.**

### 3. Storyline
Pick the archetype (A hands-on workshop, B explainer, C decision proposal,
D operating model, E onboarding, F review, G results report, H experience
report, I group discussion) and lay out the sheets. Write `outline.md`, one
line per sheet: its idea, layout, figure (or none), interaction (or none),
take-away.

### 4. Figures
For each sheet ask what question the reader has; find it in
`31-figure-catalogue.md`. Most sheets need none or one. Then the engine:

| Engine | For | Run |
|---|---|---|
| built-in | flow, cycle, lanes, timeline, matrix, stack, tree, bars, hub, funnel | `python3 scripts/diagram.py figures.json --dir figures/` |
| figure kit | architecture with a numbered path, zones, verdicts, limits; brackets, decisions, scoring and coverage matrices, time-down lanes, log rulers, milestones, waterfall, 2 × 2, unit grid, threshold bars | write `figures-src/fig_<slug>.py` from `templates/figure.py`, run it |
| interactive layer | steps, views, layers, detail, focus, narrow drawing, enlarge, before/after, detail on demand | keyword arguments in the kit (`33-interactive-figures.md`) |
| diagram-design | sequence, state, fishbone, sankey, gantt, journey, treemap, wardley, ER, … | `python3 scripts/setup_diagram_design.py` once, then `scripts/embed_figure.py` |
| explorable map | a whole system along several dimensions | `python3 scripts/build_map.py map.yaml map.html` from `templates/map.yaml` |

The built-in engine and the kit refuse or warn on unreadable labels: shorten
the label, do not shrink the type.

### 5. Write
Plain English (or the deck's language) for international readers: short
sentences, active voice, digits for numbers, an action title per sheet, a
take-away that adds something, a source under every number, no wording or
structure tells (`40-voice.md` §7).

### 6. Build
Start from `templates/deck.src.html`; copy only the components the outline
calls for. Working markup lives in the examples:

| Example | Shows |
|---|---|
| `examples/identity-tour.src.html` | **the default format**, the plugin presenting itself: cover, parts, steps, moves, a gate, tabs of figures |
| `examples/studio-tour.src.html` | the studio itself: the figure chooser, an interactive figure, before/after, detail on demand, a map, a group discussion (choices, composer, ledger) |
| `examples/migration-review.src.html` | H. experience report, French: threads, evidence cards, a click-through method, limits with a status |
| `examples/decision-demo.src.html` | C. decision proposal: recommendation first, numbers, compare table, the ask |
| `examples/claims-demo.src.html` | A. hands-on workshop: steps, moves, hints, copy-ready commands, gates |
| `examples/four-day-week/` | a full run with every artefact: storymap, brief, outline, figures, deck |
| `examples/figures/kit-gallery.html` | every figure-kit type (source `examples/figures-src/kit_gallery.py`) |
| `examples/map-demo/` | an explorable map: four dimensions, three paths, two comparisons |

    python3 scripts/build.py deck.src.html deck.html

One self-contained file that works offline (fonts fall back to Georgia and Arial).

### 7. Check
    python3 scripts/check.py deck.html
    python3 scripts/build_map.py map.yaml --check
    python3 scripts/shoot.py deck.html --all --pdf        # every sheet, at desk and phone width, and the print version
    python3 scripts/shoot.py deck.html#<sheet> map.html#path/<id> --widths 1440,390

`check.py` reads the HTML. `shoot.py` opens it in a browser at its true width
and reports what a still image hides: a script error (exit 1), a page that
pans sideways on a phone, with the element that causes it, and a slide taller
than 16:9. Clear what both report first.

Then look at the screenshots: the cover and one sheet of each type, every
interactive figure in each state that matters, the map's default view, one
path and one selection, the print version. Read `90-checklist.md`. Fix,
rebuild, look again. Never report a deck as done without having looked at it.

## Entry points

`/mckinsey-style-slides:deck` runs everything; `:deck-analyse` stops after
storymap and brief; `:deck-outline` after outline and figure plan;
`:deck-build` builds from an outline; `:deck-figure` makes one figure, static
or interactive; `:deck-map` builds an explorable map; `:deck-check` reviews a
built deck or map. When the user only wants a restyle, still write a light
brief: restyling a deck whose story is broken gives a pretty broken deck.

## Non-negotiables

- One idea per sheet; the title states it as a claim.
- The guide format is the output. No 16:9 slides unless explicitly asked for.
- The reader always knows where they are: rail, bar, sheet number, part.
- Colour encodes meaning only: Brand Blue = brand, decision, current position;
  Teal = the AI actor or the concrete instance; Slate = rules and plain code;
  red dashed = to build, grey dashed = later. At most two hot colours in a
  figure. A thin Brand Blue rule before each kicker is the brand mark, never a signal.
- Every number says where it comes from and how strong it is; illustrative
  values say so, and real cases are marked as real.
- Interaction answers a second question or it goes; nothing moves without a
  meaning, and everything reads complete in print and without JavaScript.
- Say what is not proven and what is left out, once and completely, and size
  the close to it. Close on owner-dated decisions, never on a recap.
