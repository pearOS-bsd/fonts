"""fruit.py: the pear and the apple of pearOS (SPDX-License-Identifier: BSD-2-Clause for this script).

U+E9EA  the pear: the pearOS logo, the owner's own artwork (artwork/pear-logo.svg, PROVENANCE.md).  Its outline is taken from that file as it is, only scaled and moved:
        the same silhouette in every weight and family.  It is slanted only in an italic font that slants its other symbols.
U+F8FF  an apple, the fruit, so that Mac documents that use this private code point still show an apple.  It is a plain apple with a stem and a leaf and no
        bite: it is NOT Apple's logo (their trademark), and no outline of an Apple font was looked at or copied.

The apple is the cubic curves below (1000 units per em, x = 0 in the middle), turned into quadratic TrueType curves with a fixed number of points, so that every
weight has the same points: a static font gets the outline of its weight, a variable font gets one default outline and `gvar` deltas to the ends of its `wght` axis.
An italic font gets the apple slanted by its italic angle.  The result depends only on these numbers and on the SVG file (reproducible)."""
import math, os
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib import SVGPath

PEAR = 0xE9EA
APPLE = 0xF8FF
ADVANCE, ADVANCE_MONO, MONO_SCALE = 700, 600, 0.90
LOGO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'artwork', 'pear-logo.svg')
LOGO_BOTTOM, LOGO_TOP = -10, 775          # where the logo stands, as high as the apple with its leaf (1000 units per em)

# right half of a fruit body, from the dip at the top clockwise to the middle of the bottom: cubic segments (p0, c1, c2, p3); the left half is its mirror image
APPLE_HALF = (((0, 525), (55, 590), (110, 602), (165, 602)),
              ((165, 602), (255, 602), (295, 500), (295, 370)),
              ((295, 370), (295, 185), (200, -10), (118, -10)),
              ((118, -10), (75, -10), (45, 18), (0, 18)))
def _body(half, t):
    """the whole body at weight t (0 = Thin, 1 = Black): a little wider when bolder"""
    k = 1.0 + 0.04 * t
    seg = [tuple((x * k, y) for x, y in s) for s in half]
    seg += [tuple((-x, y) for x, y in reversed(s)) for s in reversed(seg)]
    return seg


def _stem(base, t):
    """a stem that bends to the right, from inside the body (y = base) upwards; its thickness follows the weight"""
    h = (26 + 58 * t) / 2.0
    top = base + 265
    return [((-h, base), (-h, base + 120), (-h * 0.6, base + 200), (44 - h * 0.7, top + h * 0.3)),
            ((44 - h * 0.7, top + h * 0.3), (44 - h * 0.2, top + h * 0.6), (44 + h * 0.4, top + h * 0.3), (44 + h * 0.8, top - h * 0.3)),
            ((44 + h * 0.8, top - h * 0.3), (h * 1.1, base + 180), (h, base + 100), (h, base)),
            ((h, base), (h * 0.3, base), (-h * 0.3, base), (-h, base))]


def _leaf(y, t):
    """a leaf from the stem (at height y) up to the right"""
    f = 22 * t
    a, b = (12, y), (255, y + 130)
    return [(a, (40, y + 115 + f), (140, y + 160 + f), b),
            (b, (220, y + 30 - f), (110, y - 25 - f), a)]


def contours(code, weight):
    """-> list of closed contours (cubic segments), clockwise, 1000 units per em"""
    t = max(0.0, (weight - 100) / 800.0)
    if code == APPLE:
        return [_body(APPLE_HALF, t), _stem(485, t), _leaf(640, t)]
    raise ValueError(code)


def _points(code, weight, upem, mono, angle):
    """quadratic outline in font units: (coordinates, on-curve flags, contour end indices)"""
    scale = upem / 1000.0 * (MONO_SCALE if mono else 1.0)
    centre = (ADVANCE_MONO if mono else ADVANCE) * upem / 2000.0
    slant = math.tan(math.radians(-angle))
    pts, flags, ends = [], [], []

    def add(p, on):
        x, y = p
        pts.append((round(centre + (x + slant * (y - 360)) * scale), round(y * scale)))
        flags.append(1 if on else 0)

    mid = lambda a, b: ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
    for c in contours(code, weight):
        for p0, p1, p2, p3 in c:
            # split the cubic at 1/2, each half becomes one quadratic curve
            a, b, d = mid(p0, p1), mid(p1, p2), mid(p2, p3)
            e, f = mid(a, b), mid(b, d)
            m = mid(e, f)
            for q0, q1, q2, q3 in ((p0, a, e, m), (m, f, d, p3)):
                add(q0, True)
                add(((3 * (q1[0] + q2[0]) - q0[0] - q3[0]) / 4.0, (3 * (q1[1] + q2[1]) - q0[1] - q3[1]) / 4.0), False)
        ends.append(len(pts) - 1)
    return pts, flags, ends


def _slants_symbols(font):
    """True when the italic font draws its own symbols slanted (Inter does, JetBrains Mono and Source Serif do not)"""
    if not font['post'].italicAngle:
        return False
    cmap, glyf = font.getBestCmap(), font['glyf']
    for code in (0x25A0, 0x2318, 0x25CF, 0x25CA, 0x2212):  # black square, command key, black circle, lozenge, minus
        if code not in cmap:
            continue
        pts = glyf[cmap[code]].getCoordinates(glyf)[0]
        if len(pts):
            lo, hi = min(y for _, y in pts), max(y for _, y in pts)
            left = lambda level: min(x for x, y in pts if y == level)
            return abs(left(hi) - left(lo)) > font['head'].unitsPerEm * 0.01
    return True


def _logo(upem, mono, slant_angle):
    """the pearOS logo as a TrueType glyph: the path of the SVG, scaled so that it is LOGO_TOP - LOGO_BOTTOM high, centred in the advance"""
    path = SVGPath(LOGO)
    box = BoundsPen(None)
    path.draw(box)
    x0, y0, x1, y1 = box.bounds                            # SVG units, y down
    unit = upem / 1000.0 * (MONO_SCALE if mono else 1.0)
    k = (LOGO_TOP - LOGO_BOTTOM) * unit / (y1 - y0)
    slant = math.tan(math.radians(-slant_angle))
    centre = (ADVANCE_MONO if mono else ADVANCE) * upem / 2000.0
    bottom = LOGO_BOTTOM * unit
    dx = centre - k * (x0 + x1) / 2.0 - slant * (360 * unit - bottom - k * y1)
    matrix = (k, 0, -slant * k, -k, dx, bottom + k * y1)   # flips y; the shear turns around y = 360, like the apple
    area = AreaPen()
    path.draw(TransformPen(area, matrix))
    pen = TTGlyphPen(None)
    quad = Cu2QuPen(pen, max_err=upem / 2000.0, reverse_direction=False)
    # TrueType contours run clockwise (negative area)
    target = ReverseContourPen(quad) if area.value > 0 else quad
    path.draw(TransformPen(target, matrix))
    g = pen.glyph()
    g.recalcBounds(None)
    return g


def _glyph(code, weight, upem, mono, angle):
    pts, flags, ends = _points(code, weight, upem, mono, angle)
    g = Glyph()
    g.numberOfContours = len(ends)
    g.coordinates = GlyphCoordinates(pts)
    g.flags = bytearray(flags)
    g.flags[0] |= 0x40          # OVERLAP_SIMPLE: stem, leaf and body overlap
    g.endPtsOfContours = ends
    from fontTools.ttLib.tables import ttProgram
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    g.recalcBounds(None)
    return g


def _zero_row(store):
    """an item without variation in the first VarData of an HVAR item store; -> its index"""
    data = store.VarData[0]
    data.Item.append([0] * data.VarRegionCount)
    data.ItemCount = len(data.Item)
    return data.ItemCount - 1


def add_fruits(font, weight=None):
    """add (or take over the code point of) the pear and the apple in a TrueType font, static or variable.  Call before the line metrics are patched."""
    if 'glyf' not in font:
        raise ValueError('fruit.py draws TrueType outlines only')
    upem = font['head'].unitsPerEm
    mono = bool(font['post'].isFixedPitch)
    angle = font['post'].italicAngle
    axes = {a.axisTag: a for a in font['fvar'].axes} if 'fvar' in font else {}
    wght = axes.get('wght')
    base = wght.defaultValue if wght else (weight or font['OS/2'].usWeightClass)
    glyf, hmtx = font['glyf'], font['hmtx']
    order = list(font.getGlyphOrder())
    gvar = font['gvar'] if 'gvar' in font else None
    if gvar is not None:
        gvar.variations          # decompile before the glyph order changes
    hvar = font['HVAR'].table if 'HVAR' in font else None
    glyf.glyphs, hmtx.metrics    # the same for these two
    added = []
    slanted = _slants_symbols(font)
    for code in (PEAR, APPLE):
        name = 'uni%04X.pearos' % code
        g = _logo(upem, mono, angle if slanted else 0) if code == PEAR else _glyph(code, base, upem, mono, angle)
        order.append(name)
        glyf.glyphs[name] = g
        hmtx.metrics[name] = (round((ADVANCE_MONO if mono else ADVANCE) * upem / 1000.0), g.xMin)
        added.append((code, name))
        if gvar is not None and code == PEAR:
            gvar.variations[name] = []          # the logo is the same at every weight
        elif gvar is not None:
            tuples = []
            d0 = _points(code, base, upem, mono, angle)[0]
            if wght:
                for end, peak in ((wght.minValue, (-1.0, -1.0, 0.0)), (wght.maxValue, (0.0, 1.0, 1.0))):
                    if end != wght.defaultValue:
                        d1 = _points(code, end, upem, mono, angle)[0]
                        deltas = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(d0, d1)] + [(0, 0)] * 4
                        tuples.append(TupleVariation({'wght': peak}, deltas))
            gvar.variations[name] = tuples
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    for code, name in added:
        for sub in font['cmap'].tables:
            if sub.isUnicode() and (code <= 0xFFFF or sub.format >= 12):
                sub.cmap[code] = name
    if hvar is not None:                       # the advance of the two glyphs does not vary
        if hvar.AdvWidthMap is None:
            for _ in added:
                _zero_row(hvar.VarStore)
        else:
            idx = _zero_row(hvar.VarStore)
            for _, name in added:
                hvar.AdvWidthMap.mapping[name] = idx
        for side in (hvar.LsbMap, hvar.RsbMap):
            if side is not None:
                zero = _zero_row(hvar.VarStore)
                for _, name in added:
                    side.mapping[name] = zero
    font['maxp'].numGlyphs = len(order)
    if not font.recalcBBoxes:                  # nothing else recomputes the limits then
        for _, name in added:
            g = glyf.glyphs[name]
            font['maxp'].maxPoints = max(font['maxp'].maxPoints, len(g.coordinates))
            font['maxp'].maxContours = max(font['maxp'].maxContours, g.numberOfContours)
    hmtx.compile(font)                          # sets hhea.numberOfHMetrics now: apply_metrics takes the raw bytes of hhea
