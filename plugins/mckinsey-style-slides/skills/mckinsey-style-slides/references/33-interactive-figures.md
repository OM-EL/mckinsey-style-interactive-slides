# Interactive and adaptive figures

`assets/studio-figure.js` and `assets/studio-figure.css` make any figure
interactive: an SVG from the figure kit or the built-in engine, an HTML
figure, or a diagram-design export with the attributes added. The deck build
inlines them; figkit's standalone pages carry them too. Without JavaScript,
and in print, every figure shows complete.

## 1. When interaction earns its place

Interaction is worth it when it answers a **second question without a second
figure**: today and the target, the overview and the detail, the whole and
what one box touches. Otherwise draw two figures or none.

| The reader also wants to know… | Use | Not |
|---|---|---|
| …how it unfolds, one step at a time | **steps** (`[data-walk]`), build mode to hide later steps | a step animation that plays by itself |
| …how today differs from the target, option A from B | **views** | two near-identical figures on two sheets |
| …what the controls (or limits, or costs) add | **layers** | a crowded figure with everything on |
| …the detail behind the overview | **detail levels** | a figure too dense to read in the room |
| …what this one box touches | **focus** (select a box) | a full graph of every relation |
| …what the before looked like, next to the after | **compare** (both in sight) | tabs, which hide one side |
| …the profile of one unit, the preview of one screen | **detail on demand** (`[data-pick]`) | a tooltip that hides the figure |
| …the same on a phone | **a narrow drawing** | shrinking the wide one |
| …the figure at full width | **enlarge** (on by default from 720px) | — |

Keep at most two of these on one figure in a talk (a view switch and steps is
plenty); a figure read alone can carry more.

## 2. The attributes

| On the figure | Effect |
|---|---|
| `data-walk="intro"` + `ol.walk-steps > li` | click-through; `data-walk-mode="build"` hides later steps |
| `data-ifig` + `<script type="application/json" class="ifig-spec">` | views, layers, detail and focus. Spec: `{"views":[{"id","label","hint","on"}], "layers":[{"id","label","on"}], "detail":[{"level","label","on"}], "focus":true, "note":"…"}` |
| `data-zoom` | an Enlarge button; the visible drawing opens in an overlay (Esc closes) |
| `data-compare="b"` > `[data-side][data-label][data-caption]` + `[data-compare-caption]` | before / after with both kept; the chosen side is full, the other dims (opacity .38, scale .96) |
| `data-pick` (or `data-pick="click"`) + `data-pick-default` > `[data-pick-item]`, `[data-pick-for]` (hidden), `[data-pick-panel]` | detail on hover, focus or click; print shows every detail |

| On an element inside it | Effect |
|---|---|
| `data-at="1 3"` | belongs to those steps |
| `data-view="today target"` | shown only in those views |
| `data-layer="controls"` | shown while that layer is on |
| `data-detail="2"` | shown from that detail level up |
| `data-id="gateway"` + `data-note="…"` | selectable; the note is said under the figure |
| `data-from="a"` `data-to="b c"` | a link: when a or b is selected, it and its ends stay, the rest fades |
| `data-variant="wide"` / `data-variant="narrow" data-below="640"` | the narrow drawing replaces the wide one under that width |

The figure kit writes all of these from keyword arguments
(`32-figure-kit.md` section 3). For an engine figure, add `data-at` in the spec
(`"at": "2"`); for HTML figures, write the attributes by hand.

## 3. Behaviour

- Selection: click or Enter on a box; Esc, a click on the background or
  "Show all" clears it. The note line says the box, its note and its number of
  links. Neighbours are counted only among visible elements.
- A standalone figure page keeps its state in the hash
  (`#v=target&l=controls&d=2&f=gateway&s=3`), so a link can open the figure
  exactly as you want it discussed.
- Print: every layer on, the highest detail, no selection, steps off,
  compare sides both full, every pick detail listed under the figure (three
  across from seven on), and a figure wider than the page scaled down to it.
- Reduced motion: no transitions, no flow dots, no pulses.

## 4. Motion

Motion carries meaning or it goes. A flow dot (`flow=True`) shows direction on
the main path only, never on every connector. A pulse (`pulse=True`, or the
`now` milestone) marks the one decision of the moment. Nothing loops for
attention, and everything stops under reduced motion and in print.

## 5. Checks

`scripts/check.py` validates the spec JSON, steps against their elements,
compare sides, pick items against their details, and the composer rules.
`scripts/shoot.py figure.page.html --pdf` renders it at 1440px and 390px,
prints it, and reports script errors and a page that pans sideways.
Then look at it: walk every step, switch every view, select the focal box, and
open the figure at 390px.
