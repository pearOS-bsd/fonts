"""fill.py: give the compatibility set the characters that CoreText takes from the Apple font of a given name.

CoreText's fallback for a character is a font name from the Mac's static data; it does not look at what our file at that name really holds, so a code point we lack shows as a box.
apple-cover.tsv says which name (and file) the Mac answers for each code point (tools/mac-cover.py, from tests/ctfallback.c -s: public API, code points and names only).  The missing
ones are copied from the OFL fonts of upstream/ (outlines scaled to the units of the font; in a variable font they do not change with the weight).  A name whose file the set
does not have gets a small font of its own at that path, holding only those characters."""
import os, re
from fontTools.ttLib import TTFont, TTCollection
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
import bucharest as B
import fruit

# donors by short name; the first of the order that has the code point wins
DONORS = {'symbols2': ('noto-sans-symbols2', 'NotoSansSymbols2-Regular.ttf'), 'symbols': ('noto-sans-symbols', 'NotoSansSymbols-Regular.ttf'),
          'ui': ('inter', 'InterVariable.ttf'), 'sans': ('noto-sans', 'NotoSans-Regular.ttf'), 'mono': ('jetbrains-mono', 'JetBrainsMono-Regular.ttf'),
          'serif': ('source-serif-4', 'SourceSerif4-Regular.ttf'), 'math': ('stix-two-math', 'STIXTwoMath-Regular.otf'),
          'arabic': ('noto-sans-arabic', 'NotoSansArabic-Regular.ttf'), 'hebrew': ('noto-sans-hebrew', 'NotoSansHebrew-Regular.ttf'),
          'thai': ('noto-sans-thai', 'NotoSansThai-Regular.ttf'), 'devanagari': ('noto-sans-devanagari', 'NotoSansDevanagari-Regular.ttf'),
          'music': ('noto-music', 'NotoMusic-Regular.ttf'), 'armenian': ('noto-sans-armenian', 'NotoSansArmenian-Regular.ttf'),
          'coptic': ('noto-sans-coptic', 'NotoSansCoptic-Regular.ttf'), 'glagolitic': ('noto-sans-glagolitic', 'NotoSansGlagolitic-Regular.ttf'),
          'tifinagh': ('noto-sans-tifinagh', 'NotoSansTifinagh-Regular.ttf'), 'ethiopic': ('noto-sans-ethiopic', 'NotoSansEthiopic-Regular.ttf'),
          'linearb': ('noto-sans-linear-b', 'NotoSansLinearB-Regular.ttf'),
          'cjk': ('noto-sans-cjk', 'NotoSansCJK-VF.otf.ttc')}
ORDER = ['symbols2', 'symbols', 'ui', 'sans', 'mono', 'math', 'serif', 'arabic', 'hebrew', 'thai', 'devanagari', 'music',
         'armenian', 'coptic', 'glagolitic', 'tifinagh', 'ethiopic', 'linearb', 'cjk']
FIRST = [('serif', re.compile('Times|Georgia|Charter|NewYork|Songti|Mincho|MinPro|Myungjo|Baskerville|Caslon|Athelas|Rockwell')),
         ('mono', re.compile('Menlo|Monaco|Courier|Mono'))]
_donors = {}


def donor(key):
    """(cmap, glyph set, hmtx, units per em, cubic outlines)"""
    if key not in _donors:
        folder, name = DONORS[key]
        ttc = name.endswith('.ttc')
        f = TTFont(os.path.join(B.UPSTREAM, folder, name), recalcTimestamp=False, fontNumber=0 if ttc else -1)
        glyphs = f.getGlyphSet(location={'wght': 400}) if ttc else f.getGlyphSet()
        _donors[key] = (f.getBestCmap(), glyphs, f['hmtx'], f['head'].unitsPerEm, 'CFF ' in f or 'CFF2' in f)
    return _donors[key]


def donors(ps):
    first = [k for k, r in FIRST if r.search(ps)]
    return [donor(k) for k in first + [k for k in ORDER if k not in first]]


def has_donor(code):
    return any(code in donor(k)[0] for k in ORDER)


def cover():
    """apple-cover.tsv -> {PostScript name: (file, [code points])}"""
    out = {}
    for line in open(os.path.join(B.ROOT, 'apple-cover.tsv')):
        if line.startswith('#') or not line.strip():
            continue
        ps, path, ranges = line.rstrip('\n').split('\t')
        codes = []
        for r in ranges.split(','):
            a, _, b = r.partition('-')
            codes.extend(range(int(a, 16), int(b or a, 16) + 1))
        out[ps] = (path, codes)
    return out


STYLE = re.compile(r'(PS)?(-(Regular|Roman|Bold|Italic|Oblique|BoldItalic|BoldOblique|Black\w*|Light\w*|Medium\w*|Thin\w*|UltraLight\w*|Condensed\w*)?)?(PS)?(MT)?$')


def family(ps):
    """the bold and italic faces of a family are asked for the same characters as the regular one"""
    return STYLE.sub('', ps) or ps


def ps_names(font):
    nm = font['name']
    out = {nm.getDebugName(6)}
    if 'fvar' in font:
        out |= {nm.getDebugName(i.postscriptNameID) for i in font['fvar'].instances if i.postscriptNameID != 0xFFFF}
    return {n for n in out if n}


def wanted(font, table):
    keys = {family(n) for n in ps_names(font)}
    return sorted({c for ps, (_, codes) in table.items() if family(ps) in keys for c in codes})


def fill(font, codes, ps=''):
    """add the glyphs of the code points in `codes` that the TrueType font lacks and a donor has; -> how many"""
    have = font.getBestCmap()
    upem = font['head'].unitsPerEm
    glyf, hmtx = font['glyf'], font['hmtx']
    gvar = font['gvar'] if 'gvar' in font else None
    if gvar is not None:
        gvar.variations                        # decompile before the glyph order changes
    hvar = font['HVAR'].table if 'HVAR' in font else None
    glyf.glyphs, hmtx.metrics
    vmtx = font['vmtx'] if 'vmtx' in font else None
    if vmtx is not None:
        vmtx.metrics
    order = list(font.getGlyphOrder())
    added = []
    for code in sorted(set(codes)):
        if code in have:
            continue
        for cmap, glyphs, metrics, unit, cubic in donors(ps):
            if code not in cmap:
                continue
            rec = DecomposingRecordingPen(glyphs)
            glyphs[cmap[code]].draw(rec)
            k = upem / float(unit)
            pen = TTGlyphPen(None)
            rec.replay(TransformPen(Cu2QuPen(pen, max_err=upem / 2000.0, reverse_direction=cubic), (k, 0, 0, k, 0, 0)))
            g = pen.glyph()
            g.recalcBounds(None)
            name = 'uni%04X.fill' % code
            order.append(name)
            glyf.glyphs[name] = g
            hmtx.metrics[name] = (round(metrics[cmap[code]][0] * k), getattr(g, 'xMin', 0))
            if vmtx is not None:
                vmtx.metrics[name] = (upem, 0)
            if gvar is not None:
                gvar.variations[name] = []
            added.append((code, name))
            break
    if len(order) > 0xFFFF:
        return 0
    if not added:
        return 0
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    if any(c > 0xFFFF for c, _ in added) and not any(t.format == 12 for t in font['cmap'].tables):
        from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
        t = CmapSubtable.newSubtable(12)
        t.platformID, t.platEncID, t.language, t.cmap = 3, 10, 0, dict(font.getBestCmap())
        font['cmap'].tables.append(t)
    for code, name in added:
        for sub in font['cmap'].tables:
            if sub.isUnicode() and (code <= 0xFFFF or sub.format >= 12):
                sub.cmap[code] = name
    if hvar is not None:                       # these advances do not vary
        zero = fruit._zero_row(hvar.VarStore)
        for side in (hvar.AdvWidthMap, hvar.LsbMap, hvar.RsbMap):
            if side is not None:
                for _, name in added:
                    side.mapping[name] = zero
        if hvar.AdvWidthMap is None:
            for _ in added[1:]:
                fruit._zero_row(hvar.VarStore)
    font['maxp'].numGlyphs = len(order)
    hmtx.compile(font)
    return len(added)


def stub(ps):
    """an empty TrueType font under the PostScript name `ps` (the pear and the apple as every font of the set has them)"""
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(['.notdef', 'space'])
    fb.setupCharacterMap({0x20: 'space'})
    empty = TTGlyphPen(None).glyph()
    fb.setupGlyf({'.notdef': empty, 'space': empty})
    fb.setupHorizontalMetrics({'.notdef': (500, 0), 'space': (250, 0)})
    fb.setupHorizontalHeader(ascent=967, descent=-211)
    fb.setupNameTable({})
    fb.setupOS2(sTypoAscender=967, sTypoDescender=-211, usWinAscent=967, usWinDescent=211)
    fb.setupPost()
    B.apply_names(fb.font, {0: 'Copyright of the fonts the glyphs come from: see usr/share/doc/pearos/fonts', 1: 'Bucharest Fallback', 2: 'Regular',
                            3: '%s;pearOS-%s' % (ps, B.VERSION), 4: 'Bucharest Fallback', 6: ps, 13: 'SIL Open Font License, Version 1.1', 16: 'Bucharest Fallback',
                            17: 'Regular'}, 'Characters CoreText takes from %s; see pearOS-bsd/fonts.' % ps)
    fb.font.recalcTimestamp = False
    fb.font['head'].created = fb.font['head'].modified = 0
    fruit.add_fruits(fb.font, 400)
    return fb.font


def complete(out):
    """every font of the set in `out` gets what it lacks of apple-cover.tsv; names without a file get one.  -> number of files added"""
    table = cover()
    have = set()
    for top, _, files in os.walk(out):
        for file in sorted(files):
            path = os.path.join(top, file)
            if os.path.islink(path) or file.startswith('LastResort') or not file.endswith(('.ttf', '.ttc')):
                continue
            fonts = TTCollection(path, recalcTimestamp=False).fonts if file.endswith('.ttc') else [TTFont(path, recalcTimestamp=False)]
            changed = 0
            for f in fonts:
                have |= ps_names(f)
                if 'glyf' in f and 'sbix' not in f and f['maxp'].numGlyphs < 0xF000:
                    changed += fill(f, wanted(f, table), f['name'].getDebugName(6))
            if changed:
                if file.endswith('.ttc'):
                    c = TTCollection()
                    c.fonts = fonts
                    c.save(path)
                else:
                    fonts[0].save(path)
    missing = {}
    for ps, (file, codes) in sorted(table.items()):
        codes = [c for c in codes if has_donor(c)]
        # a file of the set that lacks the name stays as it is
        if ps not in have and codes and not os.path.lexists(os.path.join(out, file)):
            missing.setdefault(file, []).append((ps, codes))
    for file, names in missing.items():
        if not file.endswith('.ttc'):
            names = names[:1]
        fonts = []
        for ps, codes in names:
            f = stub(ps)
            fill(f, codes, ps)
            fonts.append(f)
        path = os.path.join(out, file)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if file.endswith('.ttc'):
            c = TTCollection()
            c.fonts = fonts
            c.save(path)
        else:
            fonts[0].save(path)
    return len(missing)
