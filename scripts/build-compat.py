#!/usr/bin/env python3
"""build-compat.py OUTDIR: write the compatibility set, the Bucharest fonts at the paths (and under the PostScript names) of Apple's system fonts.

Why: Apple's CoreText does not look for system fonts by reading directories.  libFontRegistry carries a static registry (name -> path#PostScript name, in the dyld cache), and a font at
that path is used only if it has that PostScript name (docs: development/FONTS.md).  So the set must have: the same file names under /System/Library/Fonts, the same PostScript names, and,
for the variable system fonts, the same named instances on a wght axis.  Family, full name, copyright and licence in the files stay ours and the upstream's.
apple-faces.tsv (names CoreText reports on the Mac, tools/mac-faces.sh) says what each file must contain.  OUTDIR mirrors /System/Library/Fonts."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont, TTCollection, newTable
from fontTools.ttLib.tables._f_v_a_r import NamedInstance
from fontTools.varLib import instancer
import bucharest as B
import build_bucharest
import build_wide
import fill
import fruit

# weight word of a PostScript name -> wght value (the CSS / OpenType scale, which SF, New York and our upstreams all use)
WEIGHTS = {'Ultrathin': 1, 'Ultralight': 100, 'UltraLight': 100, 'Thin': 200, 'Light': 300, 'Regular': 400, 'Medium': 500, 'Semibold': 600, 'Demibold': 600, 'Bold': 700, 'Heavy': 800, 'Black': 900}

U = lambda *p: os.path.join(B.UPSTREAM, *p)
UI = (U('inter', 'InterVariable.ttf'), U('inter', 'InterVariable-Italic.ttf'))
MONO = (U('jetbrains-mono', 'JetBrainsMono[wght].ttf'), U('jetbrains-mono', 'JetBrainsMono-Italic[wght].ttf'))
SERIF = (U('source-serif-4', 'SourceSerif4Variable-Roman.ttf'), U('source-serif-4', 'SourceSerif4Variable-Italic.ttf'))
ROUNDED = (U('nunito', 'Nunito[wght].ttf'), U('nunito', 'Nunito-Italic[wght].ttf'))
noto = lambda s: (U('noto-sans-%s' % s.lower(), 'NotoSans%s[wdth,wght].ttf' % s),) * 2

# Apple file -> (our family, sources (upright, italic), line metrics measured on the Mac per 1000: METRICS.md, PostScript prefixes that the file must answer)
VARIABLE = {
    'SFNS.ttf':           ('Bucharest UI', UI, B.SF, ('.SFNS-',)),
    'SFNSItalic.ttf':     ('Bucharest UI', UI, B.SF, ('.SFNS-',)),
    'SFNSMono.ttf':       ('Bucharest Mono', MONO, B.SF, ('.SFNSMono-',)),
    'SFNSMonoItalic.ttf': ('Bucharest Mono', MONO, B.SF, ('.SFNSMono-',)),
    'SFNSRounded.ttf':    ('Bucharest Rounded', ROUNDED, B.SF, ('.SFNSRounded-',)),
    'NewYork.ttf':        ('Bucharest Serif', SERIF, B.NEW_YORK, ('.NewYork-',)),
    'NewYorkItalic.ttf':  ('Bucharest Serif', SERIF, B.NEW_YORK, ('.NewYork-',)),
    'SFArabic.ttf':       ('Bucharest Universal Arabic', noto('Arabic'), (1000.98, 241.21, 68.36), ('.SFArabic-',)),
    'SFHebrew.ttf':       ('Bucharest Universal Hebrew', noto('Hebrew'), (952.15, 241.21, 0.0), ('.SFHebrew-',)),
    'ThonburiUI.ttc':     ('Bucharest Universal Thai', noto('Thai'), (1081.63, 228.12, 66.80), ('.ThonburiUI-',)),
    'SFIndia.ttc':        ('Bucharest Universal Devanagari', noto('Devanagari'), (1083.0, 451.0, 0.0), ('.SFDevanagari-',)),
}

ui, mono, serif = 'BucharestUI-%s.ttf', 'BucharestMono-%s.ttf', 'BucharestSerif-%s.ttf'
def styles(pattern, **m):
    return {ps: pattern % s for ps, s in m.items()}

# Apple file -> (our family, {PostScript name: built Bucharest font}, line metrics)
STATIC = {
    'Menlo.ttc': ('Bucharest Mono', {'Menlo-Regular': mono % 'Regular', 'Menlo-Bold': mono % 'Bold', 'Menlo-Italic': mono % 'Italic', 'Menlo-BoldItalic': mono % 'BoldItalic'}, (928.22, 235.84, 0.0)),
    'Monaco.ttf': ('Bucharest Mono', {'Monaco': mono % 'Regular'}, (1000.0, 250.0, 83.5)),
    'Helvetica.ttc': ('Bucharest UI', {'Helvetica': ui % 'Regular', 'Helvetica-Bold': ui % 'Bold', 'Helvetica-Oblique': ui % 'Italic', 'Helvetica-BoldOblique': ui % 'BoldItalic',
                                       'Helvetica-Light': ui % 'Light', 'Helvetica-LightOblique': ui % 'LightItalic'}, (770.02, 229.98, 0.0)),
    'HelveticaNeue.ttc': ('Bucharest UI', {'HelveticaNeue' + k: ui % v for k, v in {
        '': 'Regular', '-Bold': 'Bold', '-Italic': 'Italic', '-BoldItalic': 'BoldItalic', '-CondensedBold': 'Bold', '-CondensedBlack': 'Black', '-UltraLight': 'Thin', '-UltraLightItalic': 'ThinItalic',
        '-Light': 'Light', '-LightItalic': 'LightItalic', '-Medium': 'Medium', '-MediumItalic': 'MediumItalic', '-Thin': 'ExtraLight', '-ThinItalic': 'ExtraLightItalic'}.items()}, (952.0, 213.0, 28.0)),
    'LucidaGrande.ttc': ('Bucharest UI', {'LucidaGrande': ui % 'Regular', 'LucidaGrande-Bold': ui % 'Bold', '.LucidaGrandeUI': ui % 'Regular', '.LucidaGrandeUI-Bold': ui % 'Bold'}, B.SF),
    'Geneva.ttf': ('Bucharest UI', {'Geneva': ui % 'Regular'}, (1000.0, 250.0, 83.5)),
    'Keyboard.ttf': ('Bucharest UI', {'.Keyboard': ui % 'Regular'}, B.SF),
    'Times.ttc': ('Bucharest Serif', {'Times-Roman': serif % 'Regular', 'Times-Bold': serif % 'Bold', 'Times-Italic': serif % 'Italic', 'Times-BoldItalic': serif % 'BoldItalic'}, (750.0, 250.0, 0.0)),
    'Courier.ttc': ('Bucharest Mono', {'Courier': mono % 'Regular', 'Courier-Bold': mono % 'Bold', 'Courier-Oblique': mono % 'Italic', 'Courier-BoldOblique': mono % 'BoldItalic'}, (753.91, 246.09, 0.0)),
}
STATIC['Supplemental/Charter.ttc'] = ('Bucharest Serif', {'Charter-' + k: serif % v for k, v in {'Roman': 'Regular', 'Italic': 'Italic', 'BoldItalic': 'BoldItalic', 'Bold': 'Bold', 'BlackItalic': 'BlackItalic', 'Black': 'Black'}.items()}, (979.98, 240.23, 0.0))
for suffix, style in (('', 'Regular'), (' Bold', 'Bold'), (' Italic', 'Italic'), (' Bold Italic', 'BoldItalic')):
    tail = '' if style == 'Regular' else '-' + style
    STATIC['Supplemental/Georgia%s.ttf' % suffix] = ('Bucharest Serif', {'Georgia' + tail: serif % style}, (916.99, 219.24, 0.0))
    STATIC['Supplemental/Verdana%s.ttf' % suffix] = ('Bucharest UI', {'Verdana' + tail: ui % style}, (1005.37, 209.96, 0.0))
for suffix, style, psw in (('', 'Regular', 'PSMT'), (' Bold', 'Bold', 'PS-BoldMT'), (' Italic', 'Italic', 'PS-ItalicMT'), (' Bold Italic', 'BoldItalic', 'PS-BoldItalicMT')):
    STATIC['Supplemental/Times New Roman%s.ttf' % suffix] = ('Bucharest Serif', {'TimesNewRoman' + psw: serif % style}, (891.11, 216.31, 42.48))
    STATIC['Supplemental/Courier New%s.ttf' % suffix] = ('Bucharest Mono', {'CourierNew' + psw: mono % style}, (832.52, 300.29, 0.0))
    STATIC['Supplemental/Arial%s.ttf' % suffix] = ('Bucharest UI', {{'': 'ArialMT', ' Bold': 'Arial-BoldMT', ' Italic': 'Arial-ItalicMT', ' Bold Italic': 'Arial-BoldItalicMT'}[suffix]: ui % style}, (905.27, 211.91, 32.71))


def faces():
    """apple-faces.tsv: file -> list of PostScript names"""
    out = {}
    for line in open(os.path.join(B.ROOT, 'apple-faces.tsv')):
        c = line.rstrip('\n').split('\t')
        if c[0] == 'face':
            out.setdefault(c[1], []).append(c[2])
    return out


def weight_of(ps, prefix):
    w = re.sub(r'(Italic)?(G[1-4])?$', '', ps[len(prefix):]) or 'Regular'
    for cut in ('UltraCompressed', 'ExtraCompressed', 'Compressed', 'ExtraCondensed', 'SemiCondensed', 'Condensed', 'SemiExpanded', 'ExtraExpanded', 'Expanded'):
        w = w.replace(cut, '')
    return WEIGHTS[w or 'Regular']


def names(f, family, ps):
    """our family and style names, Apple's PostScript name"""
    style = f['name'].getDebugName(17) or f['name'].getDebugName(2) or 'Regular'
    note = 'Bucharest font (%s) under the PostScript name %s that programs and the font registry of macOS ask for; see pearOS-bsd/fonts.' % (B.VERSION, ps)
    B.apply_names(f, {1: family, 2: style, 3: '%s;pearOS-%s' % (ps, B.VERSION), 4: family if style == 'Regular' else family + ' ' + style, 6: ps, 16: family, 17: style}, note)


def variable(path, family, metrics, prefix, wanted, symbols=()):
    """one variable face: default instance at Regular, named instances = Apple's PostScript names"""
    f = TTFont(path, recalcTimestamp=False)
    axes = {a.axisTag: a for a in f['fvar'].axes}
    limits = {}
    if 'wght' in axes and axes['wght'].defaultValue != 400:
        a = axes['wght']
        limits['wght'] = (a.minValue, 400, a.maxValue)
    if 'wdth' in axes:
        limits['wdth'] = axes['wdth'].defaultValue          # SF has one width in the faces programs ask for by weight
    if limits:
        f = instancer.instantiateVariableFont(f, limits)
    italic = 'Italic' in os.path.basename(path)
    regular = prefix + ('RegularItalic' if italic else 'Regular')
    if regular not in wanted:
        regular = wanted[0]
    for t in ('DSIG', 'STAT'):
        if t in f:
            del f[t]
    names(f, family, regular)
    fvar, nm = f['fvar'], f['name']
    lo = {a.axisTag: (a.minValue, a.maxValue, a.defaultValue) for a in fvar.axes}
    fvar.instances = []
    seen = {}
    # CoreText lists one face per distinct coordinate: names that share a weight here (the grade and width variants SF has and these fonts do not) get coordinates 0.25 apart
    for ps in sorted(wanted, key=lambda p: (p != regular, weight_of(p, prefix), len(p), p)):
        inst = NamedInstance()
        inst.coordinates = {t: v[2] for t, v in lo.items()}
        w = min(max(weight_of(ps, prefix), lo['wght'][0]), lo['wght'][1])
        k = seen[w] = seen.get(w, -1) + 1
        inst.coordinates['wght'] = w + k * 0.25 if w + k * 0.25 <= lo['wght'][1] else w - k * 0.25
        inst.subfamilyNameID = nm.addName(ps[len(prefix):], platforms=((3, 1, 0x409),), minNameID=255)
        inst.postscriptNameID = nm.addName(ps, platforms=((3, 1, 0x409),), minNameID=255)
        fvar.instances.append(inst)
    fruit.add_fruits(f)
    fill.fill(f, symbols)
    B.apply_metrics(f, metrics)
    return f


def main(out):
    want = faces()
    built = os.path.join(out, '.built')
    build_bucharest.build(built, {'ui', 'mono', 'serif'})
    cover = fill.cover()
    for name, (family, sources, metrics, prefixes) in VARIABLE.items():
        src = sources[1 if 'Italic' in name else 0]
        got = [ps for ps in want[name] if ps.startswith(prefixes)]
        if not got:
            sys.exit('no face for %s in apple-faces.tsv' % name)
        f = variable(src, family, metrics, prefixes[0], got, cover.get(prefixes[0] + 'Regular', ()))
        dst = os.path.join(out, name)
        if name.endswith('.ttc'):
            c = TTCollection(); c.fonts = [f]; c.save(dst)
        else:
            f.save(dst)
    for name, (family, table, metrics) in STATIC.items():
        key = os.path.basename(name) if name not in want else name
        missing = [ps for ps in want.get(name, []) if ps not in table]
        if name not in want or missing:
            sys.exit('%s: faces not in the table: %s' % (name, missing or 'file not in apple-faces.tsv'))
        fonts = []
        for ps in want[name]:
            f = TTFont(os.path.join(built, table[ps]), recalcTimestamp=False)
            names(f, family, ps)
            # the bold and italic faces of a family are asked for the same symbols as the regular one
            fill.fill(f, cover.get('Menlo-Regular' if ps.startswith('Menlo-') else ps.split('-')[0], ()))
            B.apply_metrics(f, metrics)
            fonts.append(f)
        dst = os.path.join(out, name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if name.endswith('.ttc'):
            c = TTCollection(); c.fonts = fonts; c.save(dst)
        else:
            fonts[0].save(dst)
    # CoreText asks for LastResort by this PostScript name; the Unicode font keeps its family name
    f = TTFont(U('last-resort', 'LastResortHE-Regular.ttf'), recalcTimestamp=False)
    names(f, 'Last Resort High-Efficiency', 'LastResort')
    f.save(os.path.join(out, 'LastResort.otf'))
    import shutil
    shutil.rmtree(built)
    build_wide.build(want, out)
    build_wide.links(out)
    print('compatibility set: %d files in %s' % (len(VARIABLE) + len(STATIC) + 1 + len(build_wide.FILES), out))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
