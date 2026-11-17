# The Company X visual identity of the deck

All values live as tokens in `assets/studio-deck.css`. Change tokens, not rules.

## 1. Colour: neutral page, meaningful colour

The page is paper and neutrals. Colour appears only to mean something, and
saturated colour only in small solid marks.

| Token | Value | Role |
|---|---|---|
| `--desk` | #F1F3F5 | page background behind the sheets |
| `--paper` | #FFFFFF | sheets, cards, figure grounds |
| `--well`, `--well-2` | #F5F7F8, #ECEFF2 | panels, inline code, hint heads |
| `--rule`, `--rule-2` | #E2E6E9, #C5CDD3 | hairlines, borders |
| `--ink` / `--ink-2` / `--ink-soft` / `--ink-faint` | #051C2C / #2E3E4B / #566470 / #8794A0 | text levels (navy-tinted, harmonises with Electric Blue) |
| `--blue` | **#2251FF** Electric Blue | brand, person who decides, links, current position, gates, stamps |
| `--blue-50…300` | #F3F6FF #E6ECFF #C9D5FF #9DB1FF | tints for grounds, borders, soft states |
| `--teal` | **#0679A8** Cyan (deep, for text) | the agent / AI actor |
| `--teal-50…300` | #EFF9FE #DDF2FC #BDE6F8 #7FD0F5 | its tints |
| `--slate` | #2E3E4B | plain code, rules engines, deterministic checks |
| `--good` / `--warn` / `--stop` | #1D6B40 / #7A5300 / #A3132B | status text, always on its `-50` tint |
| `--mark` | **#2251FF → #00A9F4** the accent mark | a short gradient rule before kickers and "where you are", nowhere else |
| `--term` | #051C2C | terminal blocks (navy ink, not black) |

Rules:
- **Blue and cyan are analogous**: they sit together calmly. Do not add a
  warm accent (orange, sienna) next to Electric Blue; it vibrates.
- **Saturated fills only on small marks**: buttons, dots, the stamp, the
  "now" border, the accent rule. Large areas use `-50` tints.
- **Never small text on a saturated field.** If a band must be coloured, use
  `--blue-50` and ink text.
- **The accent mark is a brand mark, not a UI colour.** Errors use `--stop`.
- **Status colours never encode actors**, actors never encode status.

## 2. Type

| Use | Family | Size / weight |
|---|---|---|
| Display: cover h1 | Publico Headline → Source Serif 4 → Georgia | clamp(46px, 6.6vw, 92px) / 400, second line italic Electric Blue |
| Sheet titles | serif | clamp(32px, 3.6vw, 48px) / 400 |
| Big step number | serif | 104px, Electric Blue, lining figures |
| Reading voice: why, lede, takeaway, motto, question at a gate | serif | 19 to 29px, takeaway and question in italic |
| Body, UI | Source Sans 3 (Source Sans Pro) → Arial | 17px / 1.6 |
| Labels (signposts) | sans 600 | 11.5px, +.12em tracking, uppercase |
| Code, commands, captured output, file names | Source Code Pro | 13 to 15px |

Publico is Company X's licensed headline face. If the deck runs where Publico is
installed it is used; otherwise Source Serif 4 from Google Fonts, then
Georgia. Never embed Publico without a licence.

## 3. Layout

- **Desk and sheets.** Sheets are white, max 1120px, 8px radius, a soft
  shadow, on the desk colour.
- **The 4-column row**: gutter 84px (numbers, letters, icons) | body |
  48px gap | margin 236px (metadata, notes). Readers skim the margin for
  orientation and read the body for meaning. Use `.row.wide` when a figure or
  table needs body + margin.
- **Reading measure**: 34 to 40em for serif paragraphs, 38em for task text.
- **Rail** 288px on the left (map), **bar** 56px on top (where you are,
  previous and next, the process chain). Under 1240px the rail becomes a
  drawer; under 900px the grid collapses to one column.
- **Spacing**: 24 to 36px between blocks, 44px around an open move, 52px
  before the takeaway.

## 4. Shapes and glyphs

One glyph per actor, everywhere (chips, lanes, figures, keys):
person = filled Electric Blue circle; agent = Cyan diamond; helper agent =
outlined cyan diamond; plain code = Slate square; things = outlined shapes
(file with folded corner, data cylinder, app window).

Decision points = numbered circles: outlined when pending, filled Electric Blue
when signed, dashed when explained but not exercised. Same number in the map,
the bar, the figures and the ledger.

## 5. Motion

Quiet and meaningful only: hints unfold (380ms ease-out, 6px), the stamp
"thumps" when a gate is signed, a tick draws itself, a refused stamp button
shakes twice. All motion is off under `prefers-reduced-motion`.

## 6. Do and don't (learned the hard way)

- Do keep part openers pale (`--blue-50`) with ink text; don't use a full Company X
  Blue band with small text.
- Do draw diagrams flat, at reading size, on paper; don't use texture
  filters, tiny labels, or white text on blue.
- Do use one accent family (cyan) for the machine; don't introduce a second
  warm accent.
- Do use tints for chips and strips; don't use large saturated bars.
- Do let the margin column breathe; don't fill it with a second story.
