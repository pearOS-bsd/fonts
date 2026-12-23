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

The glyphs at U+E9EA and U+F8FF are pearOS's own drawings (`scripts/fruit.py`, BSD-2-Clause).

`apple-faces.tsv` holds identifiers only (file names, PostScript, family and style names, the `wght` value and axis ranges) as macOS 26.7.2 reports them through public CoreText API
(`tools/mac-faces.sh`).  No Apple glyph, table or file is in this repository.
