#!/usr/bin/env python3
"""check-compat.py OUTDIR: the compatibility set answers every name of apple-faces.tsv and is still a Bucharest font inside.
 1. every file of the table exists (apple-faces.tsv rows of files the set does not cover are listed in build-compat.py)
 2. each face's PostScript name is there: name id 6 of a face of the file, or a named instance of its variable face
 3. variable files have a wght axis and default to Regular (400)
 4. family name is ours (Bucharest..., LastResort keeps its own) and the upstream copyright and licence records are kept"""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont, TTCollection
build_compat = importlib.import_module('build-compat')


def load(path):
    return TTCollection(path).fonts if path.endswith('.ttc') else [TTFont(path)]


def coverage(out):
    """every character of apple-cover.tsv that a donor has is in the font the name stands for, where that font can take glyphs"""
    fill = build_compat.fill
    table, faces, bad, lacking = fill.cover(), {}, 0, 0
    for top, _, files in os.walk(out):
        for file in files:
            if file.endswith(('.ttf', '.ttc', '.otf')) and not file.startswith('LastResort'):
                for f in load(os.path.join(top, file)):
                    for ps in fill.ps_names(f):
                        faces[ps] = f
    for ps, (file, codes) in sorted(table.items()):
        f = faces.get(ps)
        if f is None or 'glyf' not in f or 'sbix' in f or f['maxp'].numGlyphs >= 0xF000:
            continue
        cmap = f.getBestCmap()
        miss = [c for c in codes if c not in cmap and fill.has_donor(c)]
        if miss:
            print('FAIL', ps, 'lacks', ' '.join('%04X' % c for c in miss[:8]))
            bad += 1
        lacking += sum(1 for c in codes if c not in cmap)
    print('coverage: %d names, %d characters no upstream font has' % (len(table), lacking))
    return bad


def main(out):
    want, bad, n = build_compat.faces(), 0, 0
    wide = build_compat.build_wide
    covered = list(build_compat.VARIABLE) + list(build_compat.STATIC) + ['LastResort.otf'] + wide.FILES
    for name in covered:
        path = os.path.join(out, name)
        if not os.path.exists(path):
            print('FAIL missing', name); bad += 1; continue
        fonts = load(path)
        have = set()
        errs = []
        for f in fonts:
            nm = f['name']
            have.add(nm.getDebugName(6))
            if 'fvar' in f:
                have.update(nm.getDebugName(i.postscriptNameID) for i in f['fvar'].instances)
            if 'fvar' in f and name not in wide.FILES:
                axes = {a.axisTag: a for a in f['fvar'].axes}
                if 'wght' not in axes or axes['wght'].defaultValue != 400:
                    errs.append('default weight is not 400')
            if name not in ('LastResort.otf', wide.MATH):
                if not (nm.getDebugName(16) or '').startswith('Bucharest'):
                    errs.append('family %r' % nm.getDebugName(16))
                if not nm.getDebugName(0) or not nm.getDebugName(13):
                    errs.append('copyright or licence record missing')
        expected = want.get(name, [])
        if name in build_compat.VARIABLE:
            expected = [p for p in expected if p.startswith(build_compat.VARIABLE[name][3])]
        if name in [wide.PINGFANG] + wide.CJK_LINKS:
            expected = [p for p in expected if 'Watch' not in p and wide.split(p)[1] in wide.WEIGHTS]
        missing = [p for p in expected if p not in have]
        if missing:
            errs.append('no face for %s' % missing[:5])
        n += len(expected)
        if errs:
            print('FAIL', name, '; '.join(errs[:4])); bad += 1
    bad += coverage(out)
    print('%d files, %d names, %d failed' % (len(covered), n, bad))
    sys.exit(1 if bad or not n else 0)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
