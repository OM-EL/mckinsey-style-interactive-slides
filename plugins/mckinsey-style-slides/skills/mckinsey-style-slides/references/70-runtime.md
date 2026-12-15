# The runtime: behaviour, data attributes, build and print

`assets/studio-deck.js` (the deck), `assets/studio-figure.js` (interactive figures,
`33-interactive-figures.md`) and `assets/studio-workshop.js` (kept inputs, the
ledger and the composer, `60-components.md` §10) are plain JavaScript with no
dependencies. They read the markup's `data-*` attributes; class names are only
for styling. If an attribute is absent, the feature is simply off.

## 1. State and storage

| Key (localStorage) | Holds |
|---|---|
| `hg.values` | the reader's values (`hg-vars` keys) |
| `hg.ticks` | checked checkpoints and gates (`data-check` ids) |
| `hg.flow` | moves marked done without a checkbox, wait clocks, the short-path switch |
| `keep.<deck>.<key>` | the room's inputs (`[data-key]`) and composer choices, per deck (`html[data-keep]`) |

All writes are wrapped in try/catch (private mode works, nothing persists).
Changes sync across tabs. "Clear my ticks and values" (`[data-reset]`)
empties all three after a confirm. Two decks on the same origin share keys:
give each deck its own file location.

## 2. The flow (one sheet at a time)

- Sheets are every `[data-step]` and `[data-section]`, in document order. The
  current one comes from the URL hash; others get `data-flow-off` (hidden on
  screen, shown in print).
- `html[data-flow-doc]`, `[data-flow-part]` reflect the current sheet;
  `[data-map=<id>]` elements get `data-flow-current`; the matching
  `[data-flow-chain]` gets `data-on`.
- Bar: `[data-flow-goto=prev|next]` links, `[data-flow-prev-title]`,
  `[data-flow-next-title]`, `[data-flow-title]` (filled with label + name).
  The next link gets `data-flow-ready` once the current step is done.
- Inside a step, opening a move closes the others unless the step is unfolded
  (`[data-flow-unfold=<step id>]`) or all hints are open.
- `[data-flow-done=<move id>]` marks the move done (ticks its checkbox if it
  has one) and opens the next move, skipping optional moves on the short path;
  at the end it scrolls to the takeaway and focuses the next link.
- `[data-flow-skip]`, `[data-flow-undo]` do what they say.
- Gates: clicking `input[data-check][data-gate]` is refused (shake + message)
  while a `button[data-copy].needs` exists in the move.

## 3. Values and copy

- `input[data-value-input=<key>]` stores the value (cleaned with `strip`,
  validated with `rule`; `aria-invalid` and the `why` message follow).
- `.v[data-v=<key>]` shows the value inside commands (`.filled`), else its
  placeholder. `.rv[data-v][data-run]` shows the reader's value in captured
  output, else the value from the reference run (`.mine` when it is theirs).
- `[data-value-show=<key>]` prints the value as text (stamps, ledger).
- `button[data-copy=<id>]` copies the text of `code[data-cmd=<id>]` with the
  values filled in. If a value is missing it says "First fill in …" and
  focuses the field (opening the rail if needed). If the clipboard is blocked
  it selects the text instead.

## 4. Hints, folds, open all

- `[data-hints]` boxes reveal their `[data-hint]` children one at a time via
  `[data-hint-next]`; the pill reads the next hint's `data-hint-ask`.
- `input[data-open-all]` (and `#open` in the URL) reveals every hint, opens
  every `details`, sets `data-all-open` (facilitator notes appear). Turning it
  off restores the previous state.

## 5. Progress

`input[data-check]` ticks → `.move.done`; each step gets `data-state`
todo/partial/done, mirrored on every `[data-map=<step id>]`;
`[data-map-gate=<n>]` elements get `data-signed`; `[data-progress-text]`
reads "3 of 21".

## 6. Waits

`[data-flow-wait=<key>][data-ref=<seconds of our run>]`: the start button
`[data-flow-wait-start]` toggles a clock; `[data-flow-clock]` counts,
`[data-flow-ring]` fills against `data-ref`, `[data-flow-timeline] > li[data-at]`
rows become past/now/next.

## 7. Keys

← / → previous / next sheet · H next hint of the open move · U unfold the
step · Esc close the map drawer. Ignored while typing in a field.

## 8. Build

    python3 scripts/build.py deck.src.html deck.html

Inlines the CSS (`studio-deck.css` then `studio-figure.css`, replacing `{{FOOTER}}`
in the print footer with the `<title>`), the JS (`studio-deck.js`,
`studio-figure.js`, `studio-workshop.js`) and every `<!-- @include path -->`
(relative to the source, then to `assets/`). It refuses a runtime file that
contains `</script`, which would end the inlined script early, stops with one
line when the source or an include is missing, and warns when the source does
not have exactly one `<!-- @css -->` and one `<!-- @js -->`. The output is one
file; images should be `data:` URIs or files next to it (`check.py` warns on
the second: such a deck no longer travels alone).

## 9. Print

Print (button `[data-print]` or the browser) gives an A4 workbook: every
sheet on its own page, rail and bar hidden, all hints and folds open,
facilitator notes shown, fields as lines to write on, footer with title and
page numbers. A figure wider than the page scales down to it instead of
scrolling, a wide table goes back to its full width, and the details of a
`[data-pick]` figure are all listed (three across from seven on). Check it
once before handing a deck over: `python3 scripts/shoot.py deck.html --pdf`
writes the print version next to the screenshots.

## 10. Without JavaScript

Every sheet shows in sequence, every hint is visible, copy buttons and clocks
do nothing. Keep a `noscript` note saying so.

## 11. Slides and present mode (only if 16:9 slides were explicitly requested)

**Two views of the same slide.** Reading (the default, on screen and in print)
shows a slide as an editorial sheet, like the hands-on guide: the slide
number in the gutter, kick + action title + lede in the body, a margin card
with the slide's **source** (from `.s-foot .src`) and its **speaker notes**
(from `aside.notes`), then the body wide across body and margin. The runtime
builds this once at load: it wraps what comes before `.s-body` in `.s-lead`
and creates `aside.s-side`. Present mode (P) shows the same slide as a 16:9
frame with its footer, builds and notes panel. Authors write one markup; the
two views come from it.


- A **Present** button appears in the bar when the deck has slides; **P**
  toggles present mode (fullscreen when the browser allows, `?present` in the
  URL starts in it). Bar and rail hide; each sheet fills the screen at the
  largest 16:9 that fits; a thin progress bar runs on top; a small HUD (prev,
  n / total, next, notes, exit) sits bottom right.
- **→ / Space / PageDown / Enter**: reveal the next `data-build` group of the
  current slide, else go to the next sheet. **← / PageUp / Backspace**: hide
  the last revealed group, else go back (a slide you return to shows
  complete). **N**: speaker notes panel (`aside.notes` of the slide).
  **Esc**: leave present mode (all builds become visible again).
- Outside present mode every build is visible: reading and printing never
  hide content.
- `.s-foot .n` fills itself with "n / total".
- `[data-tabs]`: tabs switch panels, arrow keys move between tabs; print
  shows every panel.
- `[data-walk]` (in `studio-figure.js`): adds ‹ › buttons and a live caption;
  step k adds `.on` to elements whose `data-at` contains k and dims the others;
  `data-walk-mode="build"` also hides later steps.
- `[data-count]`: counts up once when 60% visible (skipped under reduced
  motion), then restores the written text exactly; print shows the final value.
- **Fit check**: each time a slide is shown, the runtime lays it out as a
  16:9 frame for one invisible pass (`html[data-fit]`). A slide taller than
  16:9 gets `data-overflow`, a console warning, and a red dashed outline in
  present mode. Fix the content.
- Print: slides print in the reading view (one per page, source and notes in the margin).

## 12. Look at it: `scripts/shoot.py`

    python3 scripts/shoot.py deck.html --all --pdf --out shots
    python3 scripts/shoot.py deck.html#<sheet> map.html#path/<id> figure.page.html --widths 1440,390

Headless Chrome renders each target at each width and writes
`shots/<file>-<sheet>-<width>.png`. A name without a `#` is the first sheet;
`--all` expands a deck to every sheet; `--pdf` adds the print version of each
file; `--scale 2` doubles the pixels for a document; `--wait` gives slow pages
more time. Each page is loaded in a frame of exactly the width asked for,
because a headless window cannot be narrower than about 500px: without the
frame a "390px" shot is a 500px layout cut on the right.

While it renders, it reads what a still image does not show and prints it
under the shot:

| Line | Means | Do |
|---|---|---|
| `ERROR script: …` | the page threw: part of the runtime did not start | fix it; the run exits 1 |
| `WARN  at 390px the page is 472px wide and pans sideways: table.choices (472px)` | an element is wider than the screen and has no scroll box of its own | give it one (`.dd-scroll`, `overflow-x:auto`) or a narrow twin |
| `WARN  slide #s4 is taller than 16:9 at 1440px: …` | the fit check of section 11 | cut content, never shrink type |
| `note  console: …` | anything else the page logged | read it |

The last line counts shots, failures, script errors and warnings.
