# fonts: the open fonts of pearOS (the Bucharest family)

pearOS must run without any Apple file in the image (Apple's fonts, SF Pro, New York, SF Mono, come from the owner's own Mac for development only and are never in a repository or a public image).
This repository holds the fonts that replace them: open fonts under the SIL Open Font License 1.1, renamed to the **Bucharest** family.

| Role on macOS | Apple's name | Our family | Derived from (OFL 1.1) | Short name |
|---|---|---|---|---|
| system UI font (`.AppleSystemUIFont`, `.SF NS`, SF Pro Text) | San Francisco | **Bucharest UI** | Inter | **BUI** |
| titles, large sizes (SF Pro Display) | San Francisco Display | **Bucharest UI Display** | Inter Display | BUI Display |
| monospace (SF Mono, Menlo, Monaco) | SF Mono | **Bucharest Mono** | JetBrains Mono | BM |
| serif (New York) | New York | **Bucharest Serif** | Source Serif 4 | BS |
| rounded (SF Pro Rounded) | SF Pro Rounded | **Bucharest Rounded** | Nunito | BR |
| other scripts (Arabic, Hebrew, Thai, Devanagari) | SF Arabic, PingFang, Hiragino... | **Bucharest Universal** | Noto family | BU |

CJK, emoji, symbols and mathematics come from Noto Sans CJK, Noto Color Emoji, Noto Sans Symbols and STIX Two Math, only under Apple's file and PostScript names (`scripts/build_wide.py`).
They add about 45 MB to an image (CJK 33 MB, stored once; emoji 11 MB).
Every font of the set also gets the characters macOS takes from its name, and names without a file get a small one (`scripts/fill.py`, `apple-cover.tsv`; what is
still a box: `CHANGES.md`).

## Use
```sh
pip install fonttools                                  # FreeBSD: pkg install py311-fonttools
python3 scripts/install.py /path/to/image-root          # System/Library/Fonts (compatibility set), Library/Fonts (family), licences
python3 scripts/check-bucharest.py /path/to/image-root/Library/Fonts
python3 scripts/check-compat.py /path/to/image-root/System/Library/Fonts
sh tests/coretext.sh ROOT/System/Library/Fonts ROOT/Library/Fonts     # on macOS: Apple's CoreText reads every file and finds every face
```
`tests/ctprobe.c` prints what CoreText answers for Apple's font names (run it on the Mac and on pearOS and compare).  `ALIASES.md`: which name reaches which font; `METRICS.md`;
`CHANGES.md`; `PROVENANCE.md`.

## The pear and the apple
Every Bucharest font has the pearOS logo, a pear, at **U+E9EA** (Option-Shift-K on our keyboard layouts) and a plain apple (not Apple's logo) at **U+F8FF**: `CHANGES.md`.  `tests/ctpear.c` checks them
through Apple's CoreText and renders them.

## Rules
* Every font file keeps its upstream copyright notice and the OFL text (`OFL.txt` in its folder). The OFL lets us modify and rename; it forbids selling the font on its own and forbids using a *Reserved Font Name* of the upstream for a modified version. **Check every upstream's reserved names before renaming** and write the answer into `PROVENANCE.md`.
* The rename changes the `name` table (family, subfamily, full name, PostScript name, unique id, typographic family) and nothing else of the design at first. Later changes (metrics, glyph tweaks) are ours and go in `CHANGES.md`.
* Never copy a glyph outline, a metric table or a name table from an Apple font (the compatibility files carry only Apple's PostScript and face names, which programs ask for). Matching Apple's *vertical metrics* is allowed only by measuring what the Mac reports through public API (ascent, descent, leading, cap height) and writing the numbers into `METRICS.md`.
* Upstream sources go into `upstream/<name>/` with the licence and a `PROVENANCE.md` line (URL, version, SHA-256 of the file).

## How pearOS finds them
Apple's CoreText (from the dyld cache) asks for fixed file paths and PostScript names, so this repository provides files that answer them: `ALIASES.md`.

## Licence
Each font keeps its upstream licence (SIL OFL 1.1). The scripts and documents of this repository: BSD-2-Clause.

## Trademark

The pear glyph (U+E9EA) is the pearOS logo: see [TRADEMARK.md](TRADEMARK.md).
