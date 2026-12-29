#!/usr/bin/env python3
"""mac-cover.py scan.tsv > apple-cover.tsv: from the output of `ctfallback -s` on a Mac, the symbol code points per font name, for the names whose files build-compat.py fills."""
import sys

FILLED = ('.SFNS-Regular', 'Helvetica', 'HelveticaNeue', 'LucidaGrande', 'Menlo-Regular', 'AppleSymbols', 'ZapfDingbatsITC')

got = {}
for line in open(sys.argv[1]):
    c = line.rstrip('\n').split('\t')
    if c[0] == 'scan' and c[2] in FILLED:
        got.setdefault(c[2], []).append(int(c[1], 16))
print('# which font macOS takes a symbol from (PostScript name, code points in hex); tools/mac-cover.py')
for ps in FILLED:
    ranges = []
    for code in sorted(got.get(ps, [])):
        if ranges and ranges[-1][1] == code - 1:
            ranges[-1][1] = code
        else:
            ranges.append([code, code])
    if ranges:
        print('%s\t%s' % (ps, ','.join('%X' % a if a == b else '%X-%X' % (a, b) for a, b in ranges)))
