#!/usr/bin/env python3
"""mac-cover.py scan.tsv > apple-cover.tsv: from the output of `ctfallback -s` on a Mac, the code points per PostScript name CoreText answers, with that font's file under
/System/Library/Fonts.  Unassigned, control, format and private code points and the variation selectors are left out; so is LastResort (a box on the Mac too)."""
import sys, unicodedata

ROOT = '/System/Library/Fonts/'
got, path = {}, {}
for line in open(sys.argv[1]):
    c = line.rstrip('\n').split('\t')
    if c[0] != 'scan' or c[2] == 'LastResort' or not c[3].startswith(ROOT):
        continue
    code = int(c[1], 16)
    if unicodedata.category(chr(code)) in ('Cn', 'Cc', 'Cf', 'Cs', 'Co', 'Zl', 'Zp') or 0xFE00 <= code <= 0xFE0F:
        continue
    got.setdefault(c[2], set()).add(code)
    path[c[2]] = c[3][len(ROOT):]
print('# which font macOS takes a character from: PostScript name, file under /System/Library/Fonts, code points in hex; tools/mac-cover.py')
for ps in sorted(got):
    ranges = []
    for code in sorted(got[ps]):
        if ranges and ranges[-1][1] == code - 1:
            ranges[-1][1] = code
        else:
            ranges.append([code, code])
    print('%s\t%s\t%s' % (ps, path[ps], ','.join('%X' % a if a == b else '%X-%X' % (a, b) for a, b in ranges)))
