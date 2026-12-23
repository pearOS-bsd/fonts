"""fruit.py: the two glyphs pearOS draws itself (SPDX-License-Identifier: BSD-2-Clause).

U+E9EA  the pear of pearOS (typed with Option-Shift-K on our keyboard layouts)
U+F8FF  an apple, the fruit, so that Mac documents that use this private code point still show an apple.  It is a plain apple with a stem and a leaf and no
        bite: it is NOT Apple's logo (their trademark), and no outline of an Apple font was looked at or copied.

The drawings are the cubic curves below (1000 units per em, x = 0 in the middle), turned into quadratic TrueType curves with a fixed number of points, so that every
weight has the same points: a static font gets the outline of its weight, a variable font gets one default outline and `gvar` deltas to the ends of its `wght` axis.
An italic font gets the same outline slanted by its italic angle.  The result depends only on these numbers (reproducible)."""
import math
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.ttLib.tables import otTables

PEAR = 0xE9EA
APPLE = 0xF8FF
ADVANCE, ADVANCE_MONO, MONO_SCALE = 700, 600, 0.90

# right half of a fruit body, from the dip at the top clockwise to the middle of the bottom: cubic segments (p0, c1, c2, p3); the left half is its mirror image
APPLE_HALF = (((0, 525), (55, 590), (110, 602), (165, 602)),
              ((165, 602), (255, 602), (295, 500), (295, 370)),
              ((295, 370), (295, 185), (200, -10), (118, -10)),
              ((118, -10), (75, -10), (45, 18), (0, 18)))
PEAR_HALF = (((0, 590), (70, 590), (115, 555), (120, 480)),
             ((120, 480), (125, 415), (130, 390), (170, 340)),
             ((170, 340), (230, 265), (285, 225), (285, 145)),
             ((285, 145), (285, 45), (195, -12), (95, -12)),
             ((95, -12), (55, -12), (30, 5), (0, 5)))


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
    if code == PEAR:
        return [_body(PEAR_HALF, t), _stem(555, t), _leaf(668, t)]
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
    for code in (PEAR, APPLE):
        name = 'uni%04X.pearos' % code
        g = _glyph(code, base, upem, mono, angle)
        order.append(name)
        glyf.glyphs[name] = g
        hmtx.metrics[name] = (round((ADVANCE_MONO if mono else ADVANCE) * upem / 1000.0), g.xMin)
        added.append((code, name))
        if gvar is not None:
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
