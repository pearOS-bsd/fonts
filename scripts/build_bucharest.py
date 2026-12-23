#!/usr/bin/env python3
"""build_bucharest.py OUTDIR [KEY...]: build the Bucharest fonts (renamed OFL fonts) from upstream/ into OUTDIR (one .ttf per style).
Needs fontTools.  Name table rewrite only (bucharest.py); Nunito's variable font is cut into static weights first (CHANGES.md)."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
import bucharest as B
import fruit


def upstream_version(f):
    m = re.search(r'(\d+\.\d+)', f['name'].getDebugName(5) or '')
    return m.group(1) if m else '0'


def finish(f, key, fam, psp, style, src, note, out, weight=None):
    fruit.add_fruits(f, weight)
    note += '; glyphs for U+E9EA (pear) and U+F8FF (a plain apple) added (scripts/fruit.py)'
    if key in B.METRICS:
        B.apply_metrics(f, B.METRICS[key])
        note += '; line metrics set to the measured values of the Mac counterpart (METRICS.md)'
    apply_note = 'Renamed %s by pearOS (%s): name table rewritten from %s%s; Reserved Font Names of the upstream are not used.' % (fam, B.VERSION, src, note)
    B.apply_names(f, B.names_for(fam, psp, style, upstream_version(f)), apply_note)
    if 'DSIG' in f: del f['DSIG']          # the signature no longer matches
    f.save(out)


def set_ribbi(f, style):
    """style linking bits of a font cut from a variable font"""
    w, it = B.split_style(style)
    bold = w == 'Bold'
    os2, head = f['OS/2'], f['head']
    sel = os2.fsSelection & ~((1 << 0) | (1 << 5) | (1 << 6))
    sel |= (1 << 0) if it else 0
    sel |= (1 << 5) if bold else 0
    sel |= (1 << 6) if (not it and not bold and w == 'Regular') else 0
    os2.fsSelection = sel
    head.macStyle = (1 if bold else 0) | (2 if it else 0)


def build(outdir, keys):
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for key, fam, folder, rx, prefix, psp, _ in B.FAMILIES:
        if keys and key not in keys: continue
        d = os.path.join(B.UPSTREAM, folder)
        if key == 'rounded':
            for var, it in (('Nunito[wght].ttf', False), ('Nunito-Italic[wght].ttf', True)):
                for wname, wght in B.NUNITO_WEIGHTS:
                    f = TTFont(os.path.join(d, var), recalcTimestamp=False, recalcBBoxes=False)
                    f = instancer.instantiateVariableFont(f, {'wght': wght}, inplace=False)
                    for t in ('STAT', 'fvar', 'avar', 'gvar', 'HVAR', 'MVAR'):
                        if t in f: del f[t]
                    style = (wname if wname != 'Regular' or not it else '') + (' Italic' if it and wname != 'Regular' else ('Italic' if it else ''))
                    style = style or 'Regular'
                    set_ribbi(f, style)
                    out = os.path.join(outdir, '%s-%s.ttf' % (psp, style.replace(' ', '')))
                    finish(f, key, fam, psp, style, 'Nunito (variable font cut at wght=%d)' % wght, '; weight instance cut with fontTools instancer', out, wght); n += 1
            continue
        for fn in sorted(os.listdir(d)):
            if '[' in fn or not re.fullmatch(rx, fn): continue
            if key == 'ui' and fn.startswith('InterDisplay'): continue
            f = TTFont(os.path.join(d, fn), recalcTimestamp=False)
            style = B.style_from_file(prefix, fn)
            out = os.path.join(outdir, '%s-%s.ttf' % (psp, style.replace(' ', '')))
            finish(f, key, fam, psp, style, fn, '', out); n += 1
    print('%d fonts in %s' % (n, outdir))


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    build(sys.argv[1], set(sys.argv[2:]))
