# Changes made to the upstream fonts

Each font is a modified version in the sense of the SIL Open Font License 1.1.  The upstream files are unchanged in `upstream/`.

## Bucharest family (`scripts/build_bucharest.py`)
* `name` table: family, subfamily, full name, PostScript name, unique id and typographic family are ours; the description records the source file.  Copyright, trademark, designer and
  licence records are kept.  WWS names and the variations PostScript prefix (ids 21, 22, 25) are dropped: they would still carry the upstream's name.
* Line metrics of UI, UI Display, Mono, Serif and Rounded set to the Mac's values (`METRICS.md`).
* Bucharest Rounded only: static weights cut from the variable Nunito with the fontTools instancer (Nunito has no static release we import).
* `DSIG` removed (the signature cannot survive a change).

## The pear and the apple (`scripts/fruit.py`, family and compatibility set)
Two glyphs added by pearOS (no upstream and no Apple outline used) to every Bucharest font, static and variable, upright and italic:
* **U+E9EA, the pear**: the **pearOS logo** (leaf, and the pear with its cut), the owner's own artwork, typed with Option-Shift-K on our keyboard layouts
  (`HIToolbox/keylayout`).  The outline is the path of `artwork/pear-logo.svg`, only scaled (as high as the apple) and centred: **the same silhouette in every weight and
  family**, no emboldening, no optical adjustment.  It is slanted only where the italic font slants its other symbols (Bucharest UI, UI Display, Universal and Rounded; not Mono, not Serif).
* **U+F8FF, an apple**: documents made on a Mac use this private code point for Apple's logo, so it must not be empty.  Ours is the fruit, a plain apple with a stem, a leaf
  and no bite.  It is **not** Apple's logo, which is Apple's trademark.  (Nunito, the source of Bucharest Rounded, had a glyph of its own at U+F8FF: the code point now shows
  our apple.)

The apple's stem, leaf and body get heavier with the weight (`gvar` deltas in the variable files), its italics are slanted by the italic angle.  The advance of both is 0.7 em
(0.6 em in the monospace fonts).  `LastResort.otf` is not changed.

U+E9EA was chosen because nothing we know of uses it: it is outside Apple's corporate private range (U+F860-U+F8FF, Unicode's `CORPCHAR.TXT`), outside plane 16 (SF Symbols), mapped by
none of the upstream fonts, by no font of macOS (checked on every CI run, `tests/ctpear.c scan`) and by none of Apple's keyboard layouts.

## CJK, emoji and symbol fonts (`scripts/build_wide.py`)
* CJK: the five faces of Noto Sans CJK are used as they are (same CFF2 glyph table); `DSIG` and `STAT` removed, `name` and `fvar` named instances rewritten.  The default instance stays
  the upstream's (Thin, under a name of ours); every Apple name is a named instance at its weight (W0...W9 and Ultralight...Heavy mapped to 100...900).  Line metrics are upstream's.
* Emoji: the PNG images of the `CBDT` table moved unchanged into an `sbix` table (what CoreText draws), empty `glyf` outlines added.
* Symbols: Noto Sans Symbols and Symbols 2 merged (fontTools merger); Braille is the subset U+2800-U+28FF of Symbols 2.
* No pear and apple glyphs in these fonts (the CJK fonts already have 65535 glyphs).

## Characters macOS takes from a name (`scripts/fill.py`)
CoreText chooses the fallback font by name, from the Mac's static data.  `apple-cover.tsv` records, for the punctuation, symbol, letter and emoji blocks scanned
(`tests/ctfallback.c -s`), which name and file the Mac answers for each code point.  After the set is built, every TrueType face of it gets the code points its name is
asked for and it lacks, copied from the upstream fonts (serif names from Source Serif first, monospace names from JetBrains Mono first).  Outlines are scaled to the
units of the font; they do not change with the weight; no kerning, mark positioning or shaping tables come with them.  A name whose file the set does not have (Songti,
Hiragino Mincho, Geeza Pro, ...) gets a small font at that path, family "Bucharest Fallback", with only those characters.
Donors added for this: Noto Music and Noto Sans Armenian, Coptic, Glagolitic, Tifinagh, Ethiopic, Linear B.
Still a box:
* about 1,060 symbols asked of the Japanese, Chinese and Korean names (box drawing, circled and squared characters, arrows): those names share the CJK collection,
  which already holds 65,535 glyphs, the limit of the format;
* U+27CA and U+2B0E-U+2B11: no upstream font has them.

## Compatibility set (`scripts/build-compat.py`)
The same fonts again, at the file names and under the PostScript names of Apple's system fonts, because Apple's font registry asks for exactly those.
* PostScript name (id 6) is Apple's identifier; family, full name, copyright and licence stay ours and the upstream's.
* Variable files (the SF, New York and script fonts): the upstream variable font, default instance moved to Regular where it was not, the width axis pinned, `STAT` removed, and the
  named instances replaced by Apple's face names on the `wght` axis (the SF weight words mapped to 1 / 100 / 200 ... 900, clamped to what the upstream design covers).  Width and
  grade variants SF has and the upstream does not (`Condensed`, `Expanded`, `G1`...`G4`) point at the same design, 0.25 apart on `wght` so CoreText keeps them as separate faces.
* Static files (`Menlo.ttc`, `Helvetica.ttc`, ...): static Bucharest faces with the Mac's line metrics of that file.  Condensed faces use the normal width.
* `LastResort.otf`: Unicode's Last Resort High-Efficiency font under the PostScript name CoreText asks for.
