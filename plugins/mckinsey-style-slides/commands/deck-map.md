---
description: Build a Company X explorable map of a system - pivot any two dimensions, numbered paths, comparisons, coverage, links
argument-hint: <the system to map, or a path to its data or source material>
---
Use the mckinsey-style-slides skill (references/34-maps.md) to build an explorable map of: $ARGUMENTS

Decide the dimensions first (at least two; say which pair is the default layout and why), the box
kinds and statuses, the relation types (mark the run-time chain with chain: true), the paths the
reader must be able to follow (one per phase or use case, each step marked today, later or build),
and the comparisons that settle a choice. Write the data from templates/map.yaml, every fact with
its source. Run scripts/build_map.py --check until it has no errors, build the page, and look at
the default view, one path, one selection, a pivot and the phone view with scripts/shoot.py.
Link it to the deck if there is one (meta.guide, each path's sheet).
