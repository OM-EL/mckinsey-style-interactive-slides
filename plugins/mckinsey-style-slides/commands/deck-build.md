---
description: Phases 5 to 7. Write, build and check a Company X deck from an outline
argument-hint: <path to outline.md>
---
Use the mckinsey-style-slides skill, phases 5 to 7, from the outline at: $ARGUMENTS

Write the copy (references/40-voice.md). Render built-in figures with scripts/diagram.py, kit
figures with a figures-src/fig_<slug>.py per figure (templates/figure.py), and the map with
scripts/build_map.py if the outline has one. Build from templates/deck.src.html with
scripts/build.py, run scripts/check.py, then look at the result with scripts/shoot.py before
reporting.
