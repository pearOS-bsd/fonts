#!/usr/bin/env python3
"""install.py DESTROOT: put the fonts into an image, laid out as on a Mac.  Needs fontTools.
  --no-links / --links            leave out / only make the symbolic links of the CJK file names (for an image build that replaces links by copies)
  System/Library/Fonts/           the compatibility set: Apple's file and PostScript names, Bucharest glyphs (build-compat.py)
  Library/Fonts/                  the Bucharest family under its own names (build_bucharest.py)
  usr/share/doc/pearos/fonts/     the OFL text and copyright of every upstream, and CHANGES.md"""
import importlib, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bucharest as B
import build_bucharest
build_compat = importlib.import_module('build-compat')


def main(root, links=True):
    build_bucharest.build(os.path.join(root, 'Library', 'Fonts'), set())
    build_compat.main(os.path.join(root, 'System', 'Library', 'Fonts'), links)
    doc = os.path.join(root, 'usr', 'share', 'doc', 'pearos', 'fonts')
    os.makedirs(doc, exist_ok=True)
    for name in sorted(os.listdir(B.UPSTREAM)):
        lic = os.path.join(B.UPSTREAM, name, 'OFL.txt')
        if os.path.exists(lic):
            shutil.copy(lic, os.path.join(doc, 'OFL-%s.txt' % name))
    for name in ('CHANGES.md', 'PROVENANCE.md'):
        shutil.copy(os.path.join(B.ROOT, name), doc)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opts = set(sys.argv[1:]) - set(args)
    if len(args) != 1 or not opts <= {'--no-links', '--links'}:
        sys.exit(__doc__)
    if '--links' in opts:
        build_compat.build_wide.links(os.path.join(args[0], 'System', 'Library', 'Fonts'))
    else:
        main(args[0], '--no-links' not in opts)
