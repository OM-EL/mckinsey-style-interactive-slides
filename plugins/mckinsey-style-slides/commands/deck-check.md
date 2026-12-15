---
description: Review a built Company X deck, figure page or map against the story, evidence, figure, identity, interaction and workshop checklist
argument-hint: <path to the deck .html or map .html>
---
Use the mckinsey-style-slides skill, phase 7, on: $ARGUMENTS

Run scripts/check.py (decks) or scripts/build_map.py --check on the map's data. Then render it
with scripts/shoot.py at 1440px and 390px (--all for every sheet, --pdf for the print version) and
read its report first: script errors, a page that pans sideways on a phone, a slide taller than
16:9. Look at the cover, one sheet of each type, every interactive figure in the states that
matter, the print version and, for a map, the default view, one path and one selection. Then go
through references/90-checklist.md. Report findings ranked by impact on the reader, with the fix
for each. Fix them if asked.
