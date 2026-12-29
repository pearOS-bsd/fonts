"""fill.py: give a compatibility font the symbols that CoreText takes from the Apple font of that name.

CoreText's fallback for a symbol is a font name from the Mac's static data; it does not look at what our file at that name really holds, so a code point we lack shows as a box.
apple-cover.tsv says which name the Mac answers for each symbol code point (tools/mac-cover.py, from tests/ctfallback.c -s: public API, code points and names only).  The missing
ones are copied from OFL fonts of upstream/ (outlines scaled to the units of the font; in a variable font they do not change with the weight)."""
import os
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
import bucharest as B
import fruit

# first that has the code point wins
DONORS = [('noto-sans-symbols2', 'NotoSansSymbols2-Regular.ttf'), ('noto-sans-symbols', 'NotoSansSymbols-Regular.ttf'),
          ('jetbrains-mono', 'JetBrainsMono-Regular.ttf'), ('stix-two-math', 'STIXTwoMath-Regular.otf')]
_donors = []


def donors():
    if not _donors:
        for folder, name in DONORS:
            f = TTFont(os.path.join(B.UPSTREAM, folder, name), recalcTimestamp=False)
            _donors.append((f.getBestCmap(), f.getGlyphSet(), f['hmtx'], f['head'].unitsPerEm, 'CFF ' in f))
    return _donors


def cover():
    """apple-cover.tsv -> {PostScript name: [code points]}"""
    out = {}
    for line in open(os.path.join(B.ROOT, 'apple-cover.tsv')):
        if line.startswith('#') or not line.strip():
            continue
        ps, ranges = line.rstrip('\n').split('\t')
        for r in ranges.split(','):
            a, _, b = r.partition('-')
            out.setdefault(ps, []).extend(range(int(a, 16), int(b or a, 16) + 1))
    return out


def fill(font, codes):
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
        for cmap, glyphs, metrics, unit, cubic in donors():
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
