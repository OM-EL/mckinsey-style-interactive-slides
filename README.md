<div align="center">

<img src="docs/images/logo.png" width="96" alt="mckinsey-style-slides logo: a white slash on navy">

# McKinsey-style interactive slides

### Turn an idea into a deck that makes its point on the first sheet,<br>and lets every reader dig exactly as deep as they need.

Answer first · MECE storyline · one action title per sheet · figures chosen by the reader's question · explorable maps<br>
**One self-contained HTML file. No PowerPoint, no server, no runtime dependencies.**

[![Live demo](https://img.shields.io/badge/live%20demo-open%20the%20examples-00008F)](https://om-el.github.io/mckinsey-style-interactive-slides/)
[![Plugin](https://img.shields.io/badge/plugin-Claude%20Code-00008F)](#quick-start)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-00008F?logo=python&logoColor=white)](#requirements)
[![Output](https://img.shields.io/badge/output-one%20HTML%20file-1C7A6E)](#what-you-get)
[![Works offline](https://img.shields.io/badge/works-offline-1C7A6E)](#faq)
[![Figure types](https://img.shields.io/badge/figure%20types-~50-00008F)](#gallery)
[![Deck archetypes](https://img.shields.io/badge/deck%20archetypes-9-00008F)](#nine-kinds-of-deck)

**[Live demo](https://om-el.github.io/mckinsey-style-interactive-slides/)** · [Quick start](#quick-start) · [Gallery](#gallery) · [How it works](#how-it-works) · [The method](#the-method) · [Examples](#examples) · [FAQ](#faq)

<br>

<a href="https://om-el.github.io/mckinsey-style-interactive-slides/"><img src="docs/images/guided-deck.png" alt="A guided deck: the menu of sheets on the left, the governing thought in large type on the right" width="100%"></a>

**[Open the live examples →](https://om-el.github.io/mckinsey-style-interactive-slides/)**

<a href="https://om-el.github.io/mckinsey-style-interactive-slides/examples/studio-tour.html"><img src="docs/images/studio-tour.gif" width="80%" alt="The studio tour: eight sheets of a guided deck, shown one after the other"></a><br>
<sub>The studio tour in twelve seconds. Every sheet is live in the examples.</sub>

</div>

---

## Why this exists

Most slide generators make pretty slides of an unclear story. This skill does the
thinking a strategy consultant does **before** opening a slide tool, then builds
the support each idea actually needs.

- **Answer first.** It writes the governing thought, the SCQA and a MECE storyline before any layout. You approve the brief, then it builds.
- **The figure follows the question.** About fifty figure types, each picked for the question the reader has at that moment, never for decoration.
- **The reader picks the depth.** Steps, today / target views, layers, detail levels, before / after, detail on demand, and maps you can pivot along any two dimensions.
- **Checked before it is handed over.** A checker catches broken structure, missing action titles, figures without a text description and off-brand colour; then the result is looked at, at desk and phone width.

## Quick start

In Claude Code:

```text
/plugin marketplace add OM-EL/mckinsey-style-interactive-slides
/plugin install mckinsey-style-slides@mckinsey-style-slides
```

Then ask for what you need:

```text
/mckinsey-style-slides:deck Should our support team move to a four-day week?
```

Or simply say *"make me McKinsey-style slides about …"*: the skill triggers on its own.

### What you get

| File | What it is |
|---|---|
| `storymap.md` | the subject taken apart: reader, promise, the one sentence, spine, evidence, limits |
| `story-brief.md` | governing thought, SCQA, MECE support, the action titles. **You approve this first.** |
| `outline.md` | one line per sheet: its claim, layout, figure and interaction |
| `<deck>.html` | the guided deck: one file, opens in any browser, prints to A4 |
| `figures/`, `map.html` | static and interactive figures, and an explorable map when the subject is a whole system |

## Gallery

<table>
<tr>
<td width="50%"><img src="docs/images/interactive-figure.png" alt="An interactive architecture figure with view, detail and layer switches"><br><b>One drawing, four readings.</b> Switch today / target, raise the detail, add a layer, walk the numbered steps, or select a box to see only what it touches.</td>
<td width="50%"><img src="docs/images/before-after.png" alt="A before and after comparison of a legacy and a rebuilt screen"><br><b>Before and after, both in sight.</b> The switch dims one side instead of hiding it, so the comparison stays honest.</td>
</tr>
<tr>
<td><img src="docs/images/explorable-map.png" alt="An explorable map of a system, platforms across and roles down"><br><b>A map you can pivot.</b> Any two dimensions as columns and rows, nested boxes, typed relations, filters, coverage and search.</td>
<td><img src="docs/images/map-path.png" alt="One numbered path through the map, with gaps marked in red"><br><b>Follow one path through the system.</b> Numbered steps, what runs today, what is later, what is still to build.</td>
</tr>
<tr>
<td><img src="docs/images/detail-on-demand.png" alt="A unit grid where pointing at one square shows its profile"><br><b>Point at one, see its detail.</b> The overview stays honest; the detail is one gesture away.</td>
<td><img src="docs/images/workshop.png" alt="A workshop sheet with default choices and a column for the room's answers"><br><b>Settle the choices in the room.</b> Defaults on the table, a column for the room, a decision ledger that copies as Markdown.</td>
</tr>
<tr>
<td><img src="docs/images/decision-proposal.png" alt="A decision proposal opening on its recommendation"><br><b>A decision proposal</b> that opens on the recommendation and closes on owner-dated decisions.</td>
<td><img src="docs/images/experience-report.png" alt="An experience report in French with a four-step method figure"><br><b>An experience report</b> (in French): the method, the evidence, the limits, the decision.</td>
</tr>
<tr>
<td><img src="docs/images/figure-kit-matrix.png" alt="A criteria scoring matrix and a coverage heatmap"><br><b>Scoring matrices and coverage heatmaps</b> from the Python figure kit.</td>
<td><img src="docs/images/figure-kit-waterfall.png" alt="A waterfall bridge and a two-by-two with bubbles"><br><b>Waterfall bridges, 2 × 2s</b>, rulers, milestones, lanes, unit grids and more.</td>
</tr>
</table>

<p align="center">
<img src="docs/images/phone.png" alt="The same interactive figure on a phone, redrawn vertically" width="280"><br>
<b>On a phone, figures switch to their own narrower drawing.</b>
</p>

### Every sheet of the studio tour

[![The eight sheets of the studio tour, from the idea in one minute to the decision ledger](docs/images/tour-sheets.jpg)](https://om-el.github.io/mckinsey-style-interactive-slides/examples/studio-tour.html)

### From an idea to a deck, in one run

[![One run of the four-day-week example: storymap, story brief, outline and the finished deck](docs/images/one-run.jpg)](https://om-el.github.io/mckinsey-style-interactive-slides/examples/four-day-week/four-day-week.html)

## How it works

Seven phases. You stay in charge of the story; the skill does the heavy lifting.

```mermaid
flowchart LR
  A["1 · Analyse<br/>storymap.md"] --> B["2 · Story brief<br/>governing thought, SCQA"]
  B -->|you approve| C["3 · Storyline<br/>action titles, outline.md"]
  C --> D["4 · Figures<br/>question → type → engine"]
  D --> E["5 · Copy<br/>plain English, sourced"]
  E --> F["6 · Build<br/>one HTML file"]
  F --> G["7 · Check<br/>checker + screenshots"]
  G -. fix .-> F
```

Each phase has its own command if you want to stop along the way:

| Command | Does |
|---|---|
| `/mckinsey-style-slides:deck <subject>` | all seven phases, end to end |
| `/mckinsey-style-slides:deck-analyse <subject>` | storymap and story brief |
| `/mckinsey-style-slides:deck-outline <subject or brief>` | brief, outline and figure plan |
| `/mckinsey-style-slides:deck-figure <what to show>` | one figure, static or interactive |
| `/mckinsey-style-slides:deck-map <system>` | an explorable map from YAML or JSON |
| `/mckinsey-style-slides:deck-build <outline.md>` | copy, build, check |
| `/mckinsey-style-slides:deck-check <deck.html or map.html>` | review against the checklist |

## The method

| Rule | What the skill does with it |
|---|---|
| **Answer first** | The first sheet states the recommendation; everything after supports it. |
| **SCQA** | Situation, complication, question and answer frame the brief before any sheet exists. |
| **MECE** | Three to five supporting points under the answer that neither overlap nor leave gaps. |
| **Action titles** | Every title is a full-sentence claim. Read only the titles, in order, and you have the argument. |
| **No generic sentences** | The swap test: a sentence that could sit unchanged in another deck gets its real number, name or date. |
| **So what?** | Each sheet ends on its take-away: the consequence, in one sentence. |
| **Evidence discipline** | Every number says where it comes from and how strong it is; illustrative values say so. |
| **Close on decisions** | Owner-dated decisions, never a recap. What is not proven is said once, completely. |

### Nine kinds of deck

| The reader should… | Archetype |
|---|---|
| **do** it | Hands-on workshop |
| **explain** it | Explainer |
| **decide** | Decision proposal |
| **run** it | Operating model |
| **find their way** | Onboarding / reference |
| **learn from an event** | Review / post-mortem |
| **know the result** | Results / pilot report |
| **learn from what we did, and decide** | Experience report |
| decide **together, in the room** | Group discussion |

## Examples

Everything in the gallery ships in [`examples/`](plugins/mckinsey-style-slides/skills/mckinsey-style-slides/examples). **[Open them live](https://om-el.github.io/mckinsey-style-interactive-slides/)**, or clone the repo and open any file in a browser.

| Example | Shows |
|---|---|
| `studio-tour.html` | **Start here.** Every feature in eight sheets. |
| `four-day-week/` | **A full run**, every artefact: storymap → story brief → outline → deck. |
| `decision-demo.html` | A decision proposal for a steering committee. |
| `claims-demo.html`, `identity-tour.html` | Hands-on workshops with moves, hints and commands. |
| `migration-review.html` | An experience report, in French. |
| `map-demo/map.html` | An explorable map with paths, comparisons and coverage. |
| `figures/kit-gallery.html` | Every figure type in the kit. |

```bash
git clone https://github.com/OM-EL/mckinsey-style-interactive-slides.git
cd mckinsey-style-interactive-slides/plugins/mckinsey-style-slides/skills/mckinsey-style-slides
open examples/studio-tour.html          # arrows turn the sheets; every figure has an Enlarge button
open "examples/map-demo/map.html#path/code"
```

## What's inside

| Part | Where |
|---|---|
| The method: analyse, story brief, storyline, figures, voice, build, check | `SKILL.md` and `references/` |
| The figure catalogue: about fifty types by reader question | `references/31-figure-catalogue.md` |
| The deck kit: styles, runtime, build and check | `assets/studio-deck.*`, `scripts/build.py`, `scripts/check.py`, `scripts/shoot.py` |
| Figures: the built-in engine and the Python figure kit | `scripts/diagram.py`, `scripts/figkit.py` |
| Interactive figures | `assets/studio-figure.*`, `references/33-interactive-figures.md` |
| Explorable maps | `assets/studio-map.*`, `scripts/build_map.py`, `references/34-maps.md` |
| Workshop pieces: choices, composer, ledger | `assets/studio-workshop.js`, `references/60-components.md` §10 |
| Templates | `templates/`: storymap, story brief, outline, deck source, figure, map |

Paths are relative to [`plugins/mckinsey-style-slides/skills/mckinsey-style-slides`](plugins/mckinsey-style-slides/skills/mckinsey-style-slides). The full layout is in the [plugin README](plugins/mckinsey-style-slides/README.md).

## Requirements

- Python 3.9+, standard library only. PyYAML is needed only to read YAML maps; JSON works without it.
- Google Chrome or Chromium, only for `scripts/shoot.py`: screenshots at desk and phone widths, the print PDF, and a report of script errors and pages that pan sideways.
- Fonts load from Google Fonts and fall back to Georgia and Arial offline.
- [diagram-design](https://github.com/cathrynlavery/diagram-design) is optional and adds 44 more diagram types; the built-in engine and the figure kit work without it.

## FAQ

**Does it make PowerPoint files?**<br>
No. It makes a guided deck: one HTML file you can present full screen, print to an A4 PDF, or send by email. Classic 16:9 slides are available when you ask for them.

**Can I use my own brand?**<br>
Yes. Colours and type are CSS tokens at the top of `assets/studio-deck.css`, and the rules for using them are in `references/50-identity.md`. The examples use a sample brand called Company X.

**Does it work offline?**<br>
Yes. Every deck, figure and map is a single file with its styles and scripts inlined.

**Are the examples real?**<br>
They are anonymised or fictional. No client, team or internal product is named; the tools in the illustrative architectures (Jira, GitHub, OpenShift and the like) are public products, and illustrative numbers are labelled as such.

**Why "McKinsey-style"?**<br>
Because it follows the storytelling method the style is known for: answer first, MECE groupings, one message per slide. This project is not affiliated with or endorsed by McKinsey & Company.

## Contributing

Issues and pull requests are welcome. Before opening a pull request, rebuild the examples and make sure every check passes:

```bash
cd plugins/mckinsey-style-slides/skills/mckinsey-style-slides
python3 examples/figures-src/kit_gallery.py
for j in identity-tour migration-review decision-demo claims-demo; do
  python3 scripts/diagram.py examples/$j.figures.json --dir examples/figures
done
python3 scripts/diagram.py examples/four-day-week/figures.json --dir examples/four-day-week/figures
python3 scripts/build_map.py examples/map-demo/map.yaml examples/map-demo/map.html
for d in identity-tour studio-tour migration-review decision-demo claims-demo four-day-week/four-day-week; do
  python3 scripts/build.py examples/$d.src.html examples/$d.html && python3 scripts/check.py examples/$d.html
done
# needs Chrome: every sheet at desk and phone width; exits 1 on a script error, warns when a page pans sideways
python3 scripts/shoot.py examples/*-tour.html examples/*-demo.html examples/migration-review.html \
  examples/four-day-week/four-day-week.html examples/map-demo/map.html --all --out shots
```

The plugin also carries a `.github/plugin/plugin.json` manifest, so it can be copied into a plugin catalog that uses the GitHub plugin format.

<div align="center">
<br>
<sub>Made by <a href="https://omarelhachimi.com/">Omar El Hachimi</a>, freelance software and AI engineer in Paris. If this helped you tell a clearer story, a ⭐ helps others find it.</sub><br>
<sub><a href="https://omarelhachimi.com/projects/">More of my work</a> · <a href="https://omarelhachimi.com/claude-code-consultant/">Claude Code consulting</a> · Also by me: <a href="https://github.com/OM-EL/explainer-video-skill">explainer-video</a>, a skill that turns one sentence into a narrated explainer video.</sub>
</div>
