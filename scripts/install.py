#!/usr/bin/env python3
"""install.py DESTROOT: put the fonts into an image, laid out as on a Mac.  Needs fontTools.
  System/Library/Fonts/           the compatibility set: Apple's file and PostScript names, Bucharest glyphs (build-compat.py)
  Library/Fonts/                  the Bucharest family under its own names (build_bucharest.py)
  usr/share/doc/pearos/fonts/     the OFL text and copyright of every upstream, and CHANGES.md"""
import importlib, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bucharest as B
import build_bucharest
build_compat = importlib.import_module('build-compat')


def main(root):
    build_bucharest.build(os.path.join(root, 'Library', 'Fonts'), set())
    build_compat.main(os.path.join(root, 'System', 'Library', 'Fonts'))
    doc = os.path.join(root, 'usr', 'share', 'doc', 'pearos', 'fonts')
    os.makedirs(doc, exist_ok=True)
    for name in sorted(os.listdir(B.UPSTREAM)):
        lic = os.path.join(B.UPSTREAM, name, 'OFL.txt')
        if os.path.exists(lic):
            shutil.copy(lic, os.path.join(doc, 'OFL-%s.txt' % name))
    for name in ('CHANGES.md', 'PROVENANCE.md'):
        shutil.copy(os.path.join(B.ROOT, name), doc)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
