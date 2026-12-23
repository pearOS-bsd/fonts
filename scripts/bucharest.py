#!/usr/bin/env python3
"""bucharest.py: the shared description of the Bucharest family and the name-table rewrite.

The Bucharest fonts are the OFL fonts of upstream/ with a new name table (family, subfamily, unique id, full name, PostScript name, typographic family/subfamily) and
nothing else changed (check-bucharest.py proves it table by table).  The only other change is that the variable Nunito is cut into static weights (fontTools instancer): CHANGES.md.
Upstream copyright, trademark, designer, licence records (name ids 0, 7, 8, 9, 10, 11, 12, 13, 14) are kept as they are.
"""
import os, re, struct
from fontTools.ttLib.tables.DefaultTable import DefaultTable

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPSTREAM = os.path.join(ROOT, 'upstream')
VERSION = '2026.12'          # version of the pearOS renaming (goes into the unique id)

RIBBI = ('Regular', 'Bold', 'Italic', 'Bold Italic')

# role, our family, upstream folder, glob of the upstream file names (re), the upstream family prefix of the file name, our PostScript prefix, reserved font names of the upstream (checked 2026-12-23: see PROVENANCE.md)
FAMILIES = [
    # key         our family                        folder           file regex                              file prefix       ps prefix              upstream family names that must not stay in our names
    ('ui',        'Bucharest UI',                  'inter',          r'Inter-.*\.ttf',                       'Inter-',         'BucharestUI',          ['Inter']),
    ('uidisplay', 'Bucharest UI Display',          'inter',          r'InterDisplay-.*\.ttf',                'InterDisplay-',  'BucharestUIDisplay',   ['Inter']),
    ('mono',      'Bucharest Mono',                'jetbrains-mono', r'JetBrainsMono-.*\.ttf',               'JetBrainsMono-', 'BucharestMono',        ['JetBrains']),
    ('serif',     'Bucharest Serif',               'source-serif-4', r'SourceSerif4-.*\.ttf',                'SourceSerif4-',  'BucharestSerif',       ['Source']),
    ('rounded',   'Bucharest Rounded',             'nunito',         r'Nunito.*\.ttf',                       'Nunito',         'BucharestRounded',     ['Nunito']),
    ('universal', 'Bucharest Universal',           'noto-sans',      r'NotoSans-.*\.ttf',                    'NotoSans-',      'BucharestUniversal',   ['Noto']),
    ('arabic',    'Bucharest Universal Arabic',    'noto-sans-arabic',     r'NotoSansArabic-.*\.ttf',        'NotoSansArabic-',     'BucharestUniversalArabic',     ['Noto']),
    ('hebrew',    'Bucharest Universal Hebrew',    'noto-sans-hebrew',     r'NotoSansHebrew-.*\.ttf',        'NotoSansHebrew-',     'BucharestUniversalHebrew',     ['Noto']),
    ('thai',      'Bucharest Universal Thai',      'noto-sans-thai',       r'NotoSansThai-.*\.ttf',          'NotoSansThai-',       'BucharestUniversalThai',       ['Noto']),
    ('devanagari', 'Bucharest Universal Devanagari', 'noto-sans-devanagari', r'NotoSansDevanagari-.*\.ttf',  'NotoSansDevanagari-', 'BucharestUniversalDevanagari', ['Noto']),
]

# Nunito is variable: weights cut out of it (name, wght)
NUNITO_WEIGHTS = [('ExtraLight', 200), ('Light', 300), ('Regular', 400), ('Medium', 500), ('SemiBold', 600), ('Bold', 700), ('ExtraBold', 800), ('Black', 900)]

# line metrics per 1000 units of size, as the Mac's CoreText reports them for Apple's counterpart (measured on macOS 26.7.2 with tests/ctmetrics.c: METRICS.md): (ascent, descent, leading)
SF = (966.80, 210.94, 0.0)
NEW_YORK = (952.15, 241.21, 0.0)
METRICS = {'ui': SF, 'uidisplay': SF, 'mono': SF, 'rounded': SF, 'serif': NEW_YORK}


def apply_metrics(font, m):
    """set hhea and the OS/2 typographic line metrics to m.  The six numbers are patched into the raw table bytes, so no other table is recompiled."""
    upem = font['head'].unitsPerEm
    asc, desc, lead = (round(v * upem / 1000.0) for v in m)
    for tag, offset in (('hhea', 4), ('OS/2', 68)):
        data = bytearray(font[tag].compile(font) if font.isLoaded(tag) else font.reader[tag])
        data[offset:offset + 6] = struct.pack('>hhh', asc, -desc, lead)
        t = DefaultTable(tag)
        t.data = bytes(data)
        font.tables[tag] = t


# name ids rewritten here; 21, 22, 25 (WWS names, variations PostScript prefix) are dropped because they would still carry the upstream's name
REWRITTEN = (1, 2, 3, 4, 6, 16, 17, 21, 22, 25)


def split_style(style):
    """'Medium Italic' -> ('Medium', True); 'Italic' -> ('Regular', True); 'Bold' -> ('Bold', False)"""
    words = style.split()
    it = 'Italic' in words
    words = [w for w in words if w != 'Italic']
    return (' '.join(words) or 'Regular'), it


def style_from_file(prefix, filename):
    """'Inter-BoldItalic.ttf' -> 'Bold Italic', 'Inter-Italic.ttf' -> 'Italic', 'SourceSerif4-It.ttf' -> 'Italic', 'SourceSerif4-SemiboldIt.ttf' -> 'Semibold Italic'"""
    s = os.path.splitext(filename)[0][len(prefix):]
    it = False
    if s.endswith('Italic'): s, it = s[:-6], True
    elif s.endswith('It'): s, it = s[:-2], True
    s = s or 'Regular'
    if it: return 'Italic' if s == 'Regular' else s + ' Italic'
    return s


def names_for(family, ps_prefix, style, upstream_version):
    """the name records (id -> string) of one font of the family"""
    weight, it = split_style(style)
    full_style = (weight if weight != 'Regular' else '') + (' ' if weight != 'Regular' and it else '') + ('Italic' if it else '')
    full_style = full_style or 'Regular'
    legacy_family, legacy_style = (family, full_style) if full_style in RIBBI else (family + ' ' + weight, 'Italic' if it else 'Regular')
    ps = ps_prefix + '-' + full_style.replace(' ', '')
    full = family + ('' if full_style == 'Regular' else ' ' + full_style)
    return {
        1: legacy_family, 2: legacy_style,
        3: '%s;%s;%s' % (ps, upstream_version, 'pearOS-' + VERSION),
        4: full, 6: ps, 16: family, 17: full_style,
    }


def apply_names(font, recs, note):
    """replace the rewritten name records on the Windows (3,1,0x409) and Mac (1,0,0) platforms; keep every other record; add the modification note to id 10"""
    nm = font['name']
    nm.names = [n for n in nm.names if n.nameID not in REWRITTEN]
    for pid, eid, lid in ((3, 1, 0x409), (1, 0, 0)):
        for nid, val in recs.items():
            nm.setName(val, nid, pid, eid, lid)
    old = [n for n in nm.names if n.nameID == 10]
    if note:
        prev = old[0].toUnicode() if old else ''
        nm.names = [n for n in nm.names if n.nameID != 10]
        for pid, eid, lid in ((3, 1, 0x409), (1, 0, 0)):
            nm.setName((prev + ' ' if prev else '') + note, 10, pid, eid, lid)
