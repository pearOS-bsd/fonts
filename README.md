# fonts: the open fonts of pearOS (the Bucharest family)

pearOS must run without any Apple file in the image (Apple's fonts, SF Pro, New York, SF Mono, come from the owner's own Mac for development only and are never in a repository or a public image).
This repository holds the fonts that replace them: open fonts under the SIL Open Font License 1.1, renamed to the **Bucharest** family.

| Role on macOS | Apple's name | Our family | Derived from (OFL 1.1) | Short name |
|---|---|---|---|---|
| system UI font (`.AppleSystemUIFont`, `.SF NS`, SF Pro Text) | San Francisco | **Bucharest UI** | Inter | **BUI** |
| titles, large sizes (SF Pro Display) | San Francisco Display | **Bucharest UI Display** | Inter Display | BUI Display |
| monospace (SF Mono, Menlo, Monaco) | SF Mono | **Bucharest Mono** | JetBrains Mono (or DejaVu Sans Mono) | BM |
| serif (New York) | New York | **Bucharest Serif** | Source Serif 4 or Literata | BS |
| rounded (SF Pro Rounded) | SF Pro Rounded | **Bucharest Rounded** | to choose (OFL) | BR |
| other scripts (Arabic, Hebrew, Thai, CJK, ...) | SF Arabic, PingFang, Hiragino... | **Bucharest Universal** | Noto family | BU |

Status 2026-12-20: plan only. No font file is in this repository yet.

## Rules
* Every font file keeps its upstream copyright notice and the OFL text (`OFL.txt` in its folder). The OFL lets us modify and rename; it forbids selling the font on its own and forbids using a *Reserved Font Name* of the upstream for a modified version. **Check every upstream's reserved names before renaming** and write the answer into `PROVENANCE.md`.
* The rename changes the `name` table (family, subfamily, full name, PostScript name, unique id, typographic family) and nothing else of the design at first. Later changes (metrics, glyph tweaks) are ours and go in `CHANGES.md`.
* Never copy a glyph outline, a metric table or a name table from an Apple font. Matching Apple's *vertical metrics* is allowed only by measuring what the Mac reports through public API (ascent, descent, leading, cap height) and writing the numbers into `METRICS.md`.
* Upstream sources go into `upstream/<name>/` with the licence and a `PROVENANCE.md` line (URL, version, SHA-256 of the file).

## How pearOS finds them
Apple programs ask for `.AppleSystemUIFont`, `.SF NS`, `SF Pro Text`, `SF Pro Display`, `SF Mono`, `Menlo`, `New York`. CoreText must answer these with the Bucharest fonts when no Apple font is on the machine: an alias table (the same mechanism the Mac uses for system font names) maps each Apple name to its Bucharest family. That table lives in CoreText (`pearOS-bsd/CoreText`), not here.

## Licence
Each font keeps its upstream licence (SIL OFL 1.1). The scripts and documents of this repository: BSD-2-Clause.

## Status 2026-12-23 (paused)
Upstream OFL fonts fetched (upstream/, SOURCES.tsv), scripts/fetch-upstream.py, build-bucharest.py, check-bucharest.py written; the renamed Bucharest fonts, METRICS.md, the alias table and the image install are NOT done yet (task paused by the owner to free an agent slot).
