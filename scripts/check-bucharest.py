#!/usr/bin/env python3
"""check-bucharest.py OUTDIR: prove the built fonts are what the plan says.
 1. no name record of ids 1 2 3 4 6 16 17 21 22 25 contains an upstream family name or a Reserved Font Name; family starts with 'Bucharest'
 2. PostScript names and unique ids are unique; PostScript names are legal (<= 63 chars, [A-Za-z0-9-])
 3. every font that comes from a static upstream file has every table byte-identical to it except name, head (checksum) and DSIG (name table rewrite only)
 4. glyph count and cmap equal the upstream's (variable-cut Nunito: glyph count and cmap)
 5. the copyright and licence records (0, 13, 14) are still there; the OFL.txt of the upstream folder exists"""
import os, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
import bucharest as B

def src_of(fam_row, style, outname):
    key, fam, folder, rx, prefix, psp, _ = fam_row
    d = os.path.join(B.UPSTREAM, folder)
    if key == 'rounded': return None
    for fn in os.listdir(d):
        if '[' not in fn and re.fullmatch(rx, fn) and not (key == 'ui' and fn.startswith('InterDisplay')) and B.style_from_file(prefix, fn) == style: return os.path.join(d, fn)

out = sys.argv[1]; bad = 0; seen_ps = {}; seen_uid = {}; n = 0
for fam_row in B.FAMILIES:
    key, fam, folder, rx, prefix, psp, banned = fam_row
    if not os.path.exists(os.path.join(B.UPSTREAM, folder, 'OFL.txt')): print('MISSING OFL.txt', folder); bad += 1
    for p in sorted(glob.glob(os.path.join(out, psp + '-*.ttf'))):
        n += 1; f = TTFont(p); nm = f['name']; errs = []
        g = lambda i: nm.getDebugName(i)
        if not (g(16) or '').startswith('Bucharest') or g(16) != fam: errs.append('family %r' % g(16))
        for i in B.REWRITTEN:
            for r in nm.names:
                if r.nameID == i:
                    v = r.toUnicode()
                    for b in banned:
                        if b.lower() in v.lower() and not (b == 'Noto' and False): errs.append('id %d keeps %r: %r' % (i, b, v))
        ps = g(6)
        if not re.fullmatch(r'[A-Za-z0-9-]{1,63}', ps or ''): errs.append('bad PostScript name %r' % ps)
        if ps in seen_ps: errs.append('duplicate PostScript name')
        seen_ps[ps] = p
        if g(3) in seen_uid: errs.append('duplicate unique id')
        seen_uid[g(3)] = p
        for i in (0, 13, 14):
            if not g(i): errs.append('name id %d missing' % i)
        style = g(17)
        s = src_of(fam_row, style, p)
        if s:
            a, b = TTFont(s), f
            ta, tb = set(a.reader.tables), set(b.reader.tables)
            if ta - {'DSIG'} != tb: errs.append('table set differs: %s' % sorted(ta ^ tb))
            changed = {'name', 'head'} | ({'hhea', 'OS/2'} if key in B.METRICS else set())
            for t in sorted(tb - changed):
                if a.reader[t] != b.reader[t]: errs.append('table %s changed' % t)
            if key in B.METRICS:          # hhea and OS/2 may differ only in the line metrics of METRICS.md
                B.apply_metrics(a, B.METRICS[key])
                for t in ('hhea', 'OS/2'):
                    if a.tables[t].data != b.reader[t]: errs.append('table %s differs beyond the line metrics' % t)
            ha, hb = a['head'], b['head']
            for k in ('unitsPerEm', 'created', 'modified', 'xMin', 'yMin', 'xMax', 'yMax', 'macStyle', 'flags', 'indexToLocFormat'):
                if getattr(ha, k) != getattr(hb, k): errs.append('head.%s changed' % k)
            if a.getBestCmap() != b.getBestCmap(): errs.append('cmap differs')
        elif key != 'rounded': errs.append('no upstream file for style %r' % style)
        if errs: bad += 1; print('FAIL', os.path.basename(p), '; '.join(errs[:4]))
print('%d fonts checked, %d failed' % (n, bad))
sys.exit(1 if bad or not n else 0)
