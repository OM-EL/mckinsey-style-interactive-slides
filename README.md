# McKinsey-style interactive slides

A skill that turns an idea into McKinsey-style interactive slides. It thinks
first (answer first, SCQA, a MECE storyline, one action title per slide), then
builds what each idea needs: an interactive guided deck, static and interactive
figures, explorable multi-dimension maps, and workshop decks that leave with a
decision ledger. Each is one self-contained HTML file, checked before it is
handed over. The plugin is in [`plugins/mckinsey-style-slides`](plugins/mckinsey-style-slides/README.md).

> Not affiliated with or endorsed by McKinsey & Company. "McKinsey-style"
> describes the storytelling method the skill follows: answer first, MECE
> groupings, one message per slide.

## Install in Claude Code

From GitHub:

```
/plugin marketplace add OM-EL/mckinsey-style-interactive-slides
/plugin install mckinsey-style-slides@mckinsey-style-slides
```

Or from a local clone: `/plugin marketplace add /path/to/mckinsey-style-interactive-slides`.
Then run `/mckinsey-style-slides:deck <your subject>`, or just ask for slides.

## Publish to a plugin catalog

The plugin folder carries both manifests:

- `.claude-plugin/plugin.json` for Claude Code (with `.claude-plugin/marketplace.json` at the root);
- `.github/plugin/plugin.json` for catalogs that use the GitHub plugin format (`plugins/<name>/.github/plugin/plugin.json`).

To publish through a catalog repository, copy `plugins/mckinsey-style-slides` into
its `plugins/` folder and run the catalog's own validation.

## What is inside

| Part | Where |
|---|---|
| The method: analyse, story brief, storyline, figures, voice, build, check | `skills/mckinsey-style-slides/SKILL.md` and `references/` |
| The figure catalogue: about fifty types by reader question | `references/31-figure-catalogue.md` |
| The deck kit: styles, runtime, build and check | `assets/studio-deck.*`, `scripts/build.py`, `scripts/check.py` |
| Figures: the built-in engine and the Python figure kit | `scripts/diagram.py`, `scripts/figkit.py` |
| Interactive figures | `assets/studio-figure.*`, `references/33-interactive-figures.md` |
| Explorable maps | `assets/studio-map.*`, `scripts/build_map.py`, `references/34-maps.md` |
| Workshop pieces: choices, composer, ledger | `assets/studio-workshop.js`, `references/60-components.md` §10 |
| Examples | `examples/` (start with `studio-tour.html`, `figures/kit-gallery.html`, `map-demo/map.html`) |

## Rebuild the examples

```bash
cd plugins/mckinsey-style-slides/skills/mckinsey-style-slides
python3 examples/figures-src/kit_gallery.py
python3 scripts/build_map.py examples/map-demo/map.yaml examples/map-demo/map.html
for d in identity-tour studio-tour migration-review decision-demo claims-demo four-day-week/four-day-week; do
  python3 scripts/build.py examples/$d.src.html examples/$d.html && python3 scripts/check.py examples/$d.html
done
```
