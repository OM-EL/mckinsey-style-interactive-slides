#!/usr/bin/env python3
"""Give the diagram-design skill (github.com/cathrynlavery/diagram-design) the brand skin.

usage: setup_diagram_design.py [--print] [--project DIR] [--style-guide PATH]

Reads the installed diagram-design `references/style-guide.md`, swaps its tokens
and fonts for the deck's Company X tokens, and saves the result as the named profile
`brand` in ~/.diagram-design/profiles/brand.md (the profile library diagram-design
documents in references/profiles.md; installs never touch the plugin itself).

  --project DIR   also write DIR/.diagram-design with `profile: brand`, so every
                  diagram generated in that project uses the brand skin.
  --print         print the profile instead of saving it.

Without diagram-design installed, nothing happens: the deck's own engine
(scripts/diagram.py) covers the ten common figure types on its own.
"""
import argparse, datetime, glob, os, re, sys

LIGHT = {  # role: (shipped default, Company X)
    'paper': ('#f5f5f5', '#ffffff'), 'paper-2': ('#ececec', '#f5f7f8'), 'ink': ('#2d3142', '#051c2c'),
    'ink-strong': ('#111111', '#020e17'), 'muted': ('#4f5d75', '#566470'), 'soft': ('#5a6580', '#59666f'),
    'rule': ('rgba(45,49,66,0.12)', 'rgba(5,28,44,0.12)'), 'rule-solid': ('#bfc0c0', '#c5cdd3'),
    'accent': ('#bf4520', '#2251ff'), 'accent-tint': ('rgba(191,69,32,0.08)', 'rgba(34,81,255,0.06)'),
    'link': ('#2e5aa8', '#1f4ae0'),
}
DARK = {'paper': '#051c2c', 'paper-2': '#0b2a3f', 'ink': '#f3f6ff', 'ink-strong': '#020e17', 'muted': '#c9d5ff',
        'soft': '#9db1ff', 'rule': 'rgba(243,246,255,0.12)', 'rule-solid': 'rgba(201,213,255,0.28)',
        'accent': '#c9d5ff', 'accent-tint': 'rgba(201,213,255,0.12)', 'link': '#7fd0f5'}
SERIES = {'series-1': ('#0679A8', '#7fd0f5', 'Cyan'), 'series-2': ('#2251ff', '#9db1ff', 'Electric Blue'),
          'series-3': ('#bc9d45', '#cdb674', 'Gold'), 'series-4': ('#914146', '#ad7174', 'Burgundy'),
          'series-5': ('#668980', '#8ca7a0', 'Sage')}
FONTS = [("Instrument Serif", "Publico Headline / Source Serif 4"), ("Geist Mono", "Source Code Pro"), ("Geist (sans)", "Source Sans 3")]
FONT_LINK = ('<link href="https://fonts.googleapis.com/css2?family=Source+Sans+3:ital,wght@0,300..800;1,300..800'
             '&family=Source+Serif+4:ital,opsz,wght@0,8..60,300..700;1,8..60,300..700&family=Source+Code+Pro:wght@400..700'
             '&display=swap" rel="stylesheet">')
NOTE = """> **Brand profile.** Tokens follow the Company X editorial deck (mckinsey-style-slides): `accent` is Electric Blue
> `#2251FF` (1 to 2 focal elements, as always), `link` is a darker electric blue, the series palette pairs
> electric blue and cyan with three muted secondaries. **Paper is pure white on purpose**: these diagrams are embedded
> in white deck sheets, and label masks must match the sheet. Fonts: Publico Headline where licensed,
> else Source Serif 4, for titles and callouts; Source Sans 3 for names; Source Code Pro for technical
> sublabels. Font stacks to use in SVG:
> `'Publico Headline','Source Serif 4',Georgia,serif` · `'Source Sans 3','Source Sans Pro',Arial,sans-serif`
> · `'Source Code Pro',ui-monospace,monospace`.
"""


def find_style_guide():
    pats = [os.path.expanduser('~/.claude/plugins/**/skills/diagram-design/references/style-guide.md')]
    hits = sorted({p for pat in pats for p in glob.glob(pat, recursive=True)}, key=os.path.getmtime, reverse=True)
    return hits[0] if hits else None


def build(src):
    s = open(src, encoding='utf-8').read()
    s = re.sub(r'^<!-- diagram-design-profile.*?-->\n\n?', '', s, flags=re.S)
    for role, (old, new) in LIGHT.items():
        # | `role` | purpose | light | dark |
        s = re.sub(r'(\| `%s` \|[^|\n]*\| )`[^`]*`([^|\n]*)\| `[^`]*`([^|\n]*)\|' % re.escape(role),
                   lambda m: f"{m.group(1)}`{new}` | `{DARK[role]}` |", s, count=1)
    for k, (l, d, name) in SERIES.items():
        s = re.sub(r'\| `%s` \| `[^`]*`[^|]*\| `[^`]*` \|' % k, f'| `{k}` | `{l}` ({name}) | `{d}` |', s, count=1)
    for old, new in FONTS:
        s = s.replace(f'| {old} |', f'| {new} |')
    s = re.sub(r'<link href="https://fonts.googleapis.com/css2\?family=Instrument\+Serif[^"]*" rel="stylesheet">', FONT_LINK, s, count=1)
    s = s.replace('## Tokens\n', '## Tokens\n\n' + NOTE, 1)
    s = re.sub(r'> \*\*Brand palette source:\*\*[^\n]*', '> **Brand palette source:** Company X. Electric Blue `#2251FF` is the focal accent; neutrals are navy-tinted greys from the deck; '
               '`link` is a darker electric blue that clears 6:1 on white. Every value clears the contrast contract below on `#ffffff`.', s, count=1)
    today = datetime.date.today().isoformat()
    head = (f'<!-- diagram-design-profile\nname: Company X\nslug: brand\nsource-url: none\ncreated: {today}\nupdated: {today}\n'
            f'notes: Company X editorial deck skin (mckinsey-style-slides plugin)\n-->\n')
    return head + s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--print', action='store_true')
    ap.add_argument('--project')
    ap.add_argument('--style-guide')
    a = ap.parse_args()
    src = a.style_guide or find_style_guide()
    if not src:
        sys.exit('diagram-design is not installed: install it with\n  /plugin marketplace add https://github.com/cathrynlavery/diagram-design\n'
                 'or keep using scripts/diagram.py, which needs nothing.')
    prof = build(src)
    for role, (old, new) in LIGHT.items():
        if f'`{new}`' not in prof: print(f'warn: role {role} not found in {src}; its schema may have changed', file=sys.stderr)
    if a.print:
        print(prof); return
    lib = os.path.expanduser('~/.diagram-design/profiles')
    os.makedirs(lib, exist_ok=True)
    out = os.path.join(lib, 'brand.md')
    open(out, 'w', encoding='utf-8').write(prof)
    print('saved', out)
    if a.project:
        m = os.path.join(a.project, '.diagram-design')
        open(m, 'w').write('profile: brand\n')
        print('project marker', m)


if __name__ == '__main__':
    main()
