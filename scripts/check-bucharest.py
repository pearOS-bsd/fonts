#!/usr/bin/env python3
"""check-bucharest.py OUTDIR: prove the built fonts are what the plan says.
 1. no name record of ids 1 2 3 4 6 16 17 21 22 25 contains an upstream family name or a Reserved Font Name; family starts with 'Bucharest'
 2. PostScript names and unique ids are unique; PostScript names are legal (<= 63 chars, [A-Za-z0-9-])
 3. every font that comes from a static upstream file has every table byte-identical to it except name, head (checksum), DSIG (name table rewrite only), the line
    metrics, and what the two glyphs of fruit.py need (glyf, loca, hmtx, hhea, maxp, post, cmap); every upstream glyph keeps its outline and metrics
 4. the glyphs and the cmap are the upstream's plus U+E9EA (pear) and U+F8FF (apple) (variable-cut Nunito: only the two new glyphs are checked)
 5. the copyright and licence records (0, 13, 14) are still there; the OFL.txt of the upstream folder exists"""
import os, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
import bucharest as B
import fruit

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
        cmap = f.getBestCmap()
        for code in (fruit.PEAR, fruit.APPLE):
            gn = cmap.get(code)
            contours = 2 if code == fruit.PEAR else 3          # the logo: leaf and pear; the apple: body, stem, leaf
            if gn != 'uni%04X.pearos' % code or f['glyf'][gn].numberOfContours != contours: errs.append('U+%04X is not our glyph: %r' % (code, gn))
        for i in (0, 13, 14):
            if not g(i): errs.append('name id %d missing' % i)
        style = g(17)
        s = src_of(fam_row, style, p)
        if s:
            a, b = TTFont(s), f
            ta, tb = set(a.reader.tables), set(b.reader.tables)
            if ta - {'DSIG'} != tb: errs.append('table set differs: %s' % sorted(ta ^ tb))
            changed = {'name', 'head', 'glyf', 'loca', 'hmtx', 'hhea', 'maxp', 'post', 'cmap'} | ({'OS/2'} if key in B.METRICS else set())
            for t in sorted(tb - changed):
                va, vb = a.reader[t], b.reader[t]
                if t == 'OS/2':          # usFirstCharIndex / usLastCharIndex follow the cmap (U+F8FF may be the new last one)
                    va, vb = va[:64] + va[68:], vb[:64] + vb[68:]
                if va != vb: errs.append('table %s changed' % t)
            if key in B.METRICS:          # OS/2 may differ only in the line metrics of METRICS.md
                B.apply_metrics(a, B.METRICS[key])
                if a.tables['OS/2'].data[:64] + a.tables['OS/2'].data[68:] != b.reader['OS/2'][:64] + b.reader['OS/2'][68:]:
                    errs.append('table OS/2 differs beyond the line metrics')
                a = TTFont(s)
            x, y = TTFont(s), TTFont(p)
            old = x.getGlyphOrder()
            if len(y.getGlyphOrder()) != len(old) + 2: errs.append('glyph count %d, upstream %d' % (len(y.getGlyphOrder()), len(old)))
            ga, gb, na = x['glyf'], y['glyf'], y.getGlyphOrder()
            diff = [i for i, n in enumerate(old) if ga[n].compile(ga) != gb[na[i]].compile(gb) or x['hmtx'][n] != y['hmtx'][na[i]]]
            if diff: errs.append('%d upstream glyphs changed' % len(diff))
            for k in ('ascent', 'descent', 'lineGap', 'advanceWidthMax', 'minLeftSideBearing', 'xMaxExtent'):
                if key not in B.METRICS or k not in ('ascent', 'descent', 'lineGap'):
                    if getattr(x['hhea'], k) != getattr(y['hhea'], k): errs.append('hhea.%s changed' % k)
            ha, hb = a['head'], b['head']
            for k in ('unitsPerEm', 'created', 'modified', 'macStyle', 'flags'):
                if getattr(ha, k) != getattr(hb, k): errs.append('head.%s changed' % k)
            want = {c: old.index(n) for c, n in x.getBestCmap().items() if c not in (fruit.PEAR, fruit.APPLE)}
            have = {c: na.index(n) for c, n in cmap.items() if c not in (fruit.PEAR, fruit.APPLE)}
            if want != have: errs.append('cmap differs')
        elif key != 'rounded': errs.append('no upstream file for style %r' % style)
        if errs: bad += 1; print('FAIL', os.path.basename(p), '; '.join(errs[:4]))
print('%d fonts checked, %d failed' % (n, bad))
sys.exit(1 if bad or not n else 0)
