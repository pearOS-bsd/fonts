# PROVENANCE

Every file of `upstream/` is listed in `upstream/SOURCES.tsv` with the URL it came from, the SHA-256 of the archive and of the file.  `scripts/fetch-upstream.py --check` verifies the
files; without `--check` it downloads and compares again.  All are under the SIL Open Font License 1.1 (text and copyright in `upstream/<name>/OFL.txt`).

Reserved Font Names were read from the copyright lines of each `OFL.txt` and of each font's `name` table (2026-12-23).

| our family | upstream | version | Reserved Font Name | trademark record kept in the font |
|---|---|---|---|---|
| Bucharest UI, UI Display | Inter (rsms/inter) | 4.1 | none | "Inter UI and Inter is a trademark of rsms." |
| Bucharest Mono | JetBrains Mono (JetBrains/JetBrainsMono) | 2.304 | none | JetBrains s.r.o. |
| Bucharest Serif | Source Serif 4 (adobe-fonts/source-serif) | 4.005 | **Source** (Adobe): not used in any name of ours | "Source is a trademark of Adobe" |
| Bucharest Rounded | Nunito (googlefonts/nunito, commit 8c6a9bb9) | from the commit | none | none |
| Bucharest Universal (+ Arabic, Hebrew, Thai, Devanagari) | Noto Sans (notofonts) | 2.015, Arabic 2.013, Hebrew 3.001, Thai 2.002, Devanagari 2.007 | none | Noto is a trademark of Google |
| (LastResort.otf) | Last Resort High-Efficiency (unicode-org/last-resort-font) | 18.000 | none | none |
| (PingFang, Hiragino, SD Gothic names) Bucharest CJK | Noto Sans CJK, variable OTC (notofonts/noto-cjk, tag Sans2.004) | 2.004 | none in the licence file (the Source Han origin reserves **Source**: not used) | Noto is a trademark of Google |
| (Apple Color Emoji) Bucharest Emoji | Noto Color Emoji (googlefonts/noto-emoji, tag v2026-09-24-unicode18_0, `2D/fonts`) | Unicode 18.0 | none | Noto is a trademark of Google |
| (Apple Symbols, Apple Braille) Bucharest Symbols, Braille | Noto Sans Symbols and Symbols 2 (notofonts/notofonts.github.io, commit e0ddd89f) | from the commit | none | Noto is a trademark of Google |
| (characters filled in, `scripts/fill.py`) | Noto Music, Noto Sans Armenian, Coptic, Glagolitic, Tifinagh, Ethiopic, Linear B (notofonts/notofonts.github.io, commit e0ddd89f) | from the commit | none | Noto is a trademark of Google |
| (STIXTwoMath.otf, unchanged) | STIX Two Math (stipub/stixfonts, tag v2.13b171) | 2.13 | "TM Math" | "STIX Fonts" is a trademark of the IEEE |

## artwork/
| file | what | SHA-256 |
|---|---|---|
| `artwork/pear-logo.svg` | the pearOS logo, the owner's own artwork (from the pearos.xyz site, `assets/images/pear-logo.svg`, added 2026-12-24 at the owner's request); the glyph at U+E9EA is its path | 6a699b5f90a8ce2bc5530e579bc5893423d78a34a4e26866a57ad3bab0cfa3d7 |

It is not upstream code.  It is the logo of pearOS: the OFL of the font files does not make it a free logo for other products.

The apple at U+F8FF is pearOS's own drawing (`scripts/fruit.py`, BSD-2-Clause).

`apple-faces.tsv` holds identifiers only (file names, PostScript, family and style names, the `wght` value and axis ranges) as macOS 26.7.2 reports them through public CoreText API
(`tools/mac-faces.sh`).  No Apple glyph, table or file is in this repository.
