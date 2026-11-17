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
    'paper': ('#f5f5f5', '#ffffff'), 'paper-2': ('#ececec', '#f6f7f9'), 'ink': ('#2d3142', '#161a33'),
    'ink-strong': ('#111111', '#0b0d1f'), 'muted': ('#4f5d75', '#5a5f75'), 'soft': ('#5a6580', '#5d6378'),
    'rule': ('rgba(45,49,66,0.12)', 'rgba(22,26,51,0.12)'), 'rule-solid': ('#bfc0c0', '#c9cdd6'),
    'accent': ('#bf4520', '#00008f'), 'accent-tint': ('rgba(191,69,32,0.08)', 'rgba(0,0,143,0.06)'),
    'link': ('#2e5aa8', '#345c98'),
}
DARK = {'paper': '#0e1030', 'paper-2': '#181b45', 'ink': '#f1f2fb', 'ink-strong': '#0b0d1f', 'muted': '#c6c9ec',
        'soft': '#9ea2da', 'rule': 'rgba(241,242,251,0.12)', 'rule-solid': 'rgba(198,201,236,0.28)',
        'accent': '#c6c9ec', 'accent-tint': 'rgba(198,201,236,0.12)', 'link': '#8cc3ca'}
SERIES = {'series-1': ('#027180', '#8cc3ca', 'Brand Teal'), 'series-2': ('#4976ba', '#7798cb', 'Company X Ocean Blue'),
          'series-3': ('#bc9d45', '#cdb674', 'Company X Apache'), 'series-4': ('#914146', '#ad7174', 'Company X Tosca'),
          'series-5': ('#668980', '#8ca7a0', 'Company X Viridian')}
FONTS = [("Instrument Serif", "Publico Headline / Source Serif 4"), ("Geist Mono", "Source Code Pro"), ("Geist (sans)", "Source Sans 3")]
FONT_LINK = ('<link href="https://fonts.googleapis.com/css2?family=Source+Sans+3:ital,wght@0,300..800;1,300..800'
             '&family=Source+Serif+4:ital,opsz,wght@0,8..60,300..700;1,8..60,300..700&family=Source+Code+Pro:wght@400..700'
             '&display=swap" rel="stylesheet">')
NOTE = """> **Brand profile.** Tokens follow the Company X editorial deck (mckinsey-style-slides): `accent` is Brand Blue
> `#00008F` (1 to 2 focal elements, as always), `link` is Company X Ocean Blue dark, the series palette is
> drawn from Company X's secondary colours. **Paper is pure white on purpose**: these diagrams are embedded
> in white deck sheets, and label masks must match the sheet. Fonts: Publico Headline where licensed,
> else Source Serif 4, for titles and callouts; Source Sans 3 for names; Source Code Pro for technical
> sublabels. Never the slash's Electric Blue as `accent`: it is a brand mark, not a signal. Font stacks to use in SVG:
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
    s = re.sub(r'> \*\*Brand palette source:\*\*[^\n]*', '> **Brand palette source:** Company X. Blue `#00008F` is the focal accent; neutrals are navy-tinted greys from the deck; '
               '`link` is Company X Ocean Blue darkened to clear 6:1 on white. Every value clears the contrast contract below on `#ffffff`.', s, count=1)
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
