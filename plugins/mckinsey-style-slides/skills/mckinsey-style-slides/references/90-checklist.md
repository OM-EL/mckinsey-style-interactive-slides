# Phase 7: check before handing over

Run `python3 scripts/check.py deck.html` first (structure), then
`python3 scripts/shoot.py deck.html --all --pdf`: every sheet at 1440px and at
390px, the print version, and a report of what only a browser shows (script
errors, a page that pans sideways on a phone, a slide taller than 16:9). Clear
both reports. Then look at the deck, cover plus one sheet of each type, at
both widths and in print. Then read this list. Fix, rebuild, look again.

## Story
- [ ] The promise has one verb, and the cover states it.
- [ ] The one sentence opens the deck and closes it.
- [ ] Each sheet has one idea; you can say it in one sentence.
- [ ] Sheet titles are verb phrases (steps) or full-sentence claims (documents), never topic labels.
- [ ] Solid ground comes before the impressive part.
- [ ] Each term is defined in a sentence where it first matters, and is in the glossary.
- [ ] The order of sheets follows the archetype, or you can say why not.
- [ ] Each step opens with "why" and closes with a takeaway that answers it.
- [ ] The closing says what is not guaranteed and what was left out, with evidence.

## Evidence
- [ ] Every claim about time, behaviour or results states its basis.
- [ ] Captured output is verbatim; cuts are marked · · ·; varying values are marked.
- [ ] Estimates say "about" and have a "How we know".

## Figures
- [ ] Each figure answers a question the reader has at that point; no decorative figure.
- [ ] No figure repeats on every sheet for the sake of consistency.
- [ ] Labels are 13px or larger at rendered size; text sits on paper or a pale tint.
- [ ] Colours mean actors only; decision numbers match everywhere.
- [ ] Wide figures have a tall twin, and it shows on a phone.
- [ ] Each figure has a title and a description for screen readers, and a caption that says what to see.

## Identity
- [ ] No saturated colour field with small text on it.
- [ ] The thin kicker rule appears only before kickers and "where you are".
- [ ] No warm accent next to Brand Blue; the agent is teal.
- [ ] Serif for voice and headlines, sans for reading and UI, mono for machine text.

## Interaction (hands-on decks)
- [ ] Every non-gate move has a footer; optional moves have Skip.
- [ ] Every copy button has a matching `code[data-cmd]`; every value in a command is declared in `hg-vars` with a rule and a message.
- [ ] Hints are hidden in the source; the task never contains the exact text.
- [ ] Gates exist only for real decisions with a named role.
- [ ] Waits of 1 minute or more have a clock; shorter ones do not.
- [ ] Arrows, H and U work; the map drawer opens under 1240px.

## Interactive figures and maps
- [ ] Each interaction answers a second question; a figure shown in a room has at most two (for example a view switch and steps).
- [ ] Every step of a click-through has an element; the figure reads complete with no step chosen and in print.
- [ ] Views, layers and detail levels change something visible; the default view is the one the sheet's title talks about.
- [ ] The focal box is selectable and its note says something the box does not.
- [ ] Before / after keeps both sides visible; the caption changes with the side.
- [ ] Real cases are marked as real; illustrative units and values say so.
- [ ] The figure is readable at 390px (a narrow drawing, or a scroll box no smaller than its minimum width); the sheet around it does not pan sideways (`shoot.py` names the element when it does).
- [ ] Flow dots only on the main path; one pulse at most; nothing moves under reduced motion.
- [ ] Map: `build_map.py --check` passes; the default view, one path, one selection and the phone view were looked at; `meta.about` states the three marks.
- [ ] Deck and map link to each other (`meta.guide`, path `sheet`, `maplink`s).

## Workshop decks
- [ ] Every timed sheet has an agenda and a question block with our default.
- [ ] `html[data-keep]` is set; the sheet says that notes stay in the browser.
- [ ] Every room input has its own `data-key`; ledger tools sit under each table.
- [ ] The composer's rules cover the defaults and the common wrong turns; each rule says what it needs.
- [ ] The close is the ledger (Taken / Owner / By when), never a recap.

## Accessibility and output
- [ ] Headings in order per sheet; every icon-only button has an `aria-label`.
- [ ] Contrast: body text 7:1, labels 4.5:1 or more.
- [ ] Works with motion reduced; works without JavaScript (all text readable).
- [ ] Print (`shoot.py deck.html --pdf`) gives one sheet per page, all hints open, a readable footer, and no figure or table cut at the page edge.
- [ ] The built file opens offline; it is one file (`check.py` warns on an image, script or stylesheet it would have to fetch) and every image has an `alt`.

## Slides
- [ ] The titles alone, read in order, tell the whole argument.
- [ ] One idea per slide; no slide is outlined in red (overflowing 16:9) at 1440px.
- [ ] Every number on a slide has its source in that slide's footer.
- [ ] Builds (`data-build`) are used only where the order of arrival is the argument.
- [ ] Notes carry what the speaker says; the slide does not carry a script.
- [ ] Figure text is still 11px or more at the slide's rendered size (check at 1440px in reading mode).
- [ ] Present mode: P, arrows, N and Esc work; the deck reads fully with present mode off and in print.
- [ ] The close is sized to the evidence; limits are stated once, with a status.
- [ ] diagram-design figures: brand profile, brand type floor, `verify-geometry.py` and `self_check.py` pass.
