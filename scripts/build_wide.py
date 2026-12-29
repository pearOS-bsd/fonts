"""build_wide.py: CJK, emoji and symbol fonts under Apple's file and PostScript names (part of the compatibility set; build-compat.py calls it).

CoreText's fallback asks for these (tests/ctfallback.c, run on macOS 26): .PingFangUIText*, .CJKSymbolsFallback*, .HiraKakuInterface-*, .AppleSDGothicNeoI-*, .AppleColorEmojiUI,
AppleSymbols, AppleBraille, STIXTwoMath-Regular.  Glyph outlines are the upstream's, unchanged: no pear and apple glyphs here (the CJK fonts already hold 65535 glyphs, the limit).

CJK: one variable TrueType collection made from Noto Sans CJK (all five regional glyph sets share one glyph table).  It is stored once, at PingFang's path, and Apple's other CJK
file names are symbolic links to it (links()).  Each face carries the Apple names as named instances on the wght axis.
Emoji: Noto Color Emoji with its bitmaps moved from CBDT to sbix, the table CoreText draws (the PNG data is byte for byte the same)."""
import os, re, shutil, unicodedata
from fontTools.ttLib import TTFont, TTCollection, newTable
from fontTools.ttLib.tables._f_v_a_r import NamedInstance
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.ttLib.tables.sbixGlyph import Glyph as SbixGlyph
from fontTools.ttLib.tables.sbixStrike import Strike
from fontTools import subset
from fontTools.merge import Merger
import bucharest as B
import fill

U = lambda *p: os.path.join(B.UPSTREAM, *p)

# relative to System/Library/Fonts
PINGFANG = '../PrivateFrameworks/FontServices.framework/Resources/Reserved/PingFangUI.ttc'
# the registry asks for the names as the Mac's disk has them, decomposed (NFD), and our file system compares bytes
CJK_LINKS = [unicodedata.normalize('NFD', 'ヒラギノ角ゴシック W%d.ttc' % i) for i in range(10)] + ['Hiragino Sans GB.ttc', 'CJKSymbolsFallback.ttc', 'AppleSDGothicNeo.ttc']
EMOJI, SYMBOLS, BRAILLE, MATH = 'Apple Color Emoji.ttc', 'Apple Symbols.ttf', 'Apple Braille.ttf', 'Supplemental/STIXTwoMath.otf'
DINGBATS = 'ZapfDingbats.ttf'
FILES = [PINGFANG] + CJK_LINKS + [EMOJI, SYMBOLS, BRAILLE, MATH, DINGBATS]          # every file this module answers for

# face numbers of NotoSansCJK-VF.otf.ttc
JP, KR, SC, TC, HK = range(5)
REGION = {JP: 'JP', KR: 'KR', SC: 'SC', TC: 'TC', HK: 'HK'}
WEIGHTS = {'Ultralight': 100, 'UltraLight': 100, 'Thin': 200, 'Light': 300, 'Regular': 400, 'Default': 400, 'Medium': 500, 'Semibold': 600, 'SemiBold': 600, 'Bold': 700,
           'ExtraBold': 800, 'Heavy': 900}
WEIGHTS.update({'W%d' % i: max(100, i * 100) for i in range(10)})        # Hiragino's W0..W9
STYLE = re.compile(r'^(.*-W?)(\d|[A-Za-z]+)$')


def names(f, family, ps, note):
    """our family, Apple's (or our) PostScript name; Windows records only: the upstreams' descriptions do not fit the old Mac encoding"""
    f['name'].names = [n for n in f['name'].names if n.platformID == 3]
    B.apply_names(f, {1: family, 2: 'Regular', 3: '%s;pearOS-%s' % (ps, B.VERSION), 4: family, 6: ps, 16: family, 17: 'Regular'}, note)
    f['name'].names = [n for n in f['name'].names if n.platformID == 3]


def split(ps):
    """'HiraKakuProN-W3' -> ('HiraKakuProN-', 'W3')"""
    head, _, tail = ps.rpartition('-')
    return head + '-', tail


def region(prefix):
    if 'SDGothic' in prefix:
        return KR
    if 'SansGB' in prefix:
        return SC
    if 'Hira' in prefix:
        return JP
    m = re.search(r'(SC|TC|HK|MO|JA)-$', prefix)
    return {'SC': SC, 'TC': TC, 'HK': HK, 'MO': HK, 'JA': JP}[m.group(1)]


def cjk_faces(want):
    """apple-faces.tsv rows of the CJK files -> {PostScript prefix: [(PostScript name, weight)]}; the Watch faces are left out"""
    groups = {}
    for name in [PINGFANG] + CJK_LINKS:
        for ps in want.get(name, []):
            prefix, style = split(ps)
            if 'Watch' not in prefix and style in WEIGHTS:
                groups.setdefault(prefix, {})[ps] = WEIGHTS[style]
    return {p: sorted(g.items(), key=lambda x: (x[1], x[0])) for p, g in sorted(groups.items())}


def build_cjk(want, dst):
    src = U('noto-sans-cjk', 'NotoSansCJK-VF.otf.ttc')
    groups = cjk_faces(want)
    if not groups:
        raise SystemExit('no CJK faces in apple-faces.tsv')
    coll = TTCollection()
    coll.fonts = []
    for prefix, members in groups.items():
        r = region(prefix)
        f = TTFont(src, fontNumber=r, recalcTimestamp=False)
        for t in ('DSIG', 'STAT'):
            if t in f:
                del f[t]
        # name id 6 is ours: it stands for the default coordinates (Thin); Apple's names are all named instances, each at its own weight
        ps = 'BucharestCJK%s-%s' % (REGION[r], re.sub(r'[^A-Za-z0-9]', '', prefix.replace('.', 'Dot')))
        family = 'Bucharest CJK ' + REGION[r]
        names(f, family, ps, 'Noto Sans CJK under PostScript names that the font registry of macOS asks for; see pearOS-bsd/fonts.')
        fvar, nm = f['fvar'], f['name']
        fvar.instances = []
        seen = {100: 0}                                    # 100 is the default instance (name id 6): CoreText would not list another name there
        for name, w in members:
            k = seen[w] = seen.get(w, -1) + 1             # CoreText lists one face per distinct coordinate
            inst = NamedInstance()
            inst.coordinates = {'wght': w + k * 0.25 if w < 900 else w - k * 0.25}
            inst.subfamilyNameID = nm.addName(split(name)[1], platforms=((3, 1, 0x409),), minNameID=255)
            inst.postscriptNameID = nm.addName(name, platforms=((3, 1, 0x409),), minNameID=255)
            fvar.instances.append(inst)
        coll.fonts.append(f)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    coll.save(dst)                                         # identical tables (the glyphs) are written once per region


def build_emoji(dst):
    """CBDT/CBLC -> sbix: one strike of the same PNG images, empty glyf outlines"""
    f = TTFont(U('noto-emoji', 'NotoColorEmoji.ttf'), recalcTimestamp=False)
    order = f.getGlyphOrder()
    size = f['CBLC'].strikes[0].bitmapSizeTable
    strike = Strike(ppem=size.ppemY, resolution=72)
    for name, bitmap in f['CBDT'].strikeData[0].items():
        bitmap.decompile()
        m = bitmap.metrics
        strike.glyphs[name] = SbixGlyph(glyphName=name, graphicType='png ', imageData=bitmap.imageData, originOffsetX=m.BearingX, originOffsetY=m.BearingY - m.height)
    sbix = newTable('sbix')
    sbix.strikes[size.ppemY] = strike
    del f['CBDT'], f['CBLC']
    f['sbix'] = sbix
    glyf = newTable('glyf')
    glyf.glyphOrder = order
    glyf.glyphs = {n: Glyph() for n in order}
    f['glyf'] = glyf
    f['loca'] = newTable('loca')
    maxp = f['maxp']
    maxp.tableVersion = 0x00010000
    for field in ('maxPoints', 'maxContours', 'maxCompositePoints', 'maxCompositeContours', 'maxTwilightPoints', 'maxStorage', 'maxFunctionDefs', 'maxInstructionDefs',
                  'maxStackElements', 'maxSizeOfInstructions', 'maxComponentElements', 'maxComponentDepth'):
        setattr(maxp, field, 0)
    maxp.maxZones = 1
    tmp = dst + '.tmp'
    f.save(tmp)
    coll = TTCollection()
    coll.fonts = []
    for ps, family in (('AppleColorEmoji', 'Bucharest Emoji'), ('.AppleColorEmojiUI', 'Bucharest Emoji UI')):
        g = TTFont(tmp, recalcTimestamp=False)
        names(g, family, ps, 'Noto Color Emoji with its images in an sbix table, under a PostScript name of macOS; see pearOS-bsd/fonts.')
        coll.fonts.append(g)
    coll.save(dst)
    os.remove(tmp)


NOTE = 'Noto Sans Symbols under a PostScript name of macOS; see pearOS-bsd/fonts.'


def build_symbols(out):
    a, b = U('noto-sans-symbols', 'NotoSansSymbols-Regular.ttf'), U('noto-sans-symbols2', 'NotoSansSymbols2-Regular.ttf')
    f = Merger().merge([a, b])
    f.recalcTimestamp = False
    f['head'].created = f['head'].modified = TTFont(a)['head'].modified
    names(f, 'Bucharest Symbols', 'AppleSymbols', NOTE)
    fill.fill(f, fill.cover().get('AppleSymbols', ()))
    f.save(os.path.join(out, SYMBOLS))
    f = TTFont(b, recalcTimestamp=False)
    opts = subset.Options(notdef_outline=True, recalc_timestamp=False)
    s = subset.Subsetter(opts)
    s.populate(unicodes=range(0x2800, 0x2900))
    s.subset(f)
    names(f, 'Bucharest Braille', 'AppleBraille', NOTE)
    f.save(os.path.join(out, BRAILLE))
    f = TTFont(b, recalcTimestamp=False)
    s = subset.Subsetter(subset.Options(notdef_outline=True, recalc_timestamp=False))
    s.populate(unicodes=range(0x2700, 0x27C0))              # the Dingbats block
    s.subset(f)
    names(f, 'Bucharest Dingbats', 'ZapfDingbatsITC', NOTE)
    fill.fill(f, fill.cover().get('ZapfDingbatsITC', ()))
    f.save(os.path.join(out, DINGBATS))


def links(out):
    """Apple's other CJK file names -> the one collection"""
    for name in CJK_LINKS:
        p = os.path.join(out, name)
        if os.path.lexists(p):
            os.remove(p)
        os.symlink(PINGFANG, p)


def build(want, out):
    build_cjk(want, os.path.join(out, PINGFANG))
    build_emoji(os.path.join(out, EMOJI))
    build_symbols(out)
    # STIX Two Math is the font macOS itself has: the upstream file, unchanged
    os.makedirs(os.path.join(out, 'Supplemental'), exist_ok=True)
    shutil.copy(U('stix-two-math', 'STIXTwoMath-Regular.otf'), os.path.join(out, MATH))
