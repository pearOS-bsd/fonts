# Line metrics

Text laid out with a Bucharest font takes the same line height and baseline as with Apple's font, so windows, menus and tables made for the Mac do not move.
The numbers below are what Apple's CoreText reports on macOS 26.7.2 (build 25G332), per 1000 units of font size, measured with `tests/ctmetrics.c` (public API: `CTFontGetAscent`,
`Descent`, `Leading`, `CapHeight`, `XHeight`).  Numbers only: no glyph, table or file of an Apple font is in this repository.

| Apple file | ascent | descent | leading | cap height | x height | used for |
|---|---|---|---|---|---|---|
| SFNS, SFNSItalic (SF Pro) | 966.80 | 210.94 | 0 | 704.59 | 507.81 | Bucharest UI, UI Display, SFNS compat |
| SFNSMono, SFNSMonoItalic (SF Mono) | 966.80 | 210.94 | 0 | 704.59 | 525.88 | Bucharest Mono, SFNSMono compat |
| SFNSRounded (SF Pro Rounded) | 966.80 | 210.94 | 0 | 704.59 | 507.81 | Bucharest Rounded, SFNSRounded compat |
| NewYork (New York) | 952.15 | 241.21 | 0 | 705.08 | 461.43 | Bucharest Serif, NewYork compat |
| Menlo | 928.22 | 235.84 | 0 | 729.00 | 546.88 | Menlo compat |
| Monaco | 1000 | 250 | 83.50 | 757.81 | 545.41 | Monaco compat |
| Geneva | 1000 | 250 | 83.50 | 757.81 | 545.41 | Geneva compat |
| Helvetica | 770.02 | 229.98 | 0 | 717.29 | 522.95 | Helvetica compat |
| HelveticaNeue | 952 | 213 | 28 | 714 | 517 | HelveticaNeue compat |
| Lucida Grande, Keyboard | 966.80 | 210.94 | 0 | 722.66 | 530.27 | their compat files |
| Times | 750 | 250 | 0 | 661.62 | 453.61 | Times compat |
| Times New Roman | 891.11 | 216.31 | 42.48 | 662.11 | 447.27 | Times New Roman compat |
| Courier | 753.91 | 246.09 | 0 | 586.91 | 456.54 | Courier compat |
| Courier New | 832.52 | 300.29 | 0 | 571.29 | 422.85 | Courier New compat |
| Arial | 905.27 | 211.91 | 32.71 | 716.31 | 518.55 | Arial compat |
| Verdana | 1005.37 | 209.96 | 0 | 727.05 | 545.41 | Verdana compat |
| Georgia | 916.99 | 219.24 | 0 | 692.87 | 481.45 | Georgia compat |
| Charter | 979.98 | 240.23 | 0 | 679.20 | 485.84 | Charter compat |
| SF Arabic | 1000.98 | 241.21 | 68.36 | 660.16 | 322.27 | SFArabic compat |
| SF Hebrew | 952.15 | 241.21 | 0 | 704.59 | 507.81 | SFHebrew compat |
| Thonburi UI | 1081.63 | 228.12 | 66.80 | 757.81 | 545.31 | ThonburiUI compat |
| SF India (Devanagari) | 1083 | 451 | 0 | 672 | 472 | SFIndia compat |

Set in each built file: `hhea` ascender / descender / lineGap and `OS/2` typographic ascender / descender / line gap (`bucharest.apply_metrics`).  Not changed: outlines, advance
widths, `usWin*`, cap height and x height (they belong to the design).  So lines are as high as on the Mac, but not as wide: a sample line set in Bucharest UI is about 4 % wider than
in SF Pro (measured: 556.97 against 535.50 points at 18 pt), and the monospace and serif faces differ too.
