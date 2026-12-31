# How Apple's font names reach the Bucharest fonts

Apple's CoreText does not find system fonts by reading a directory.  Its font registry (`libFontRegistry.dylib`, with the data of `libXTFontStaticRegistryData.dylib`, both in the
dyld shared cache) maps a name to `path#PostScript name`.  A font at that path is used only if it has that PostScript name.  So the "alias table" of pearOS is the set of files
`scripts/build-compat.py` writes: Apple's paths and PostScript names, Bucharest glyphs.  Evidence: docs `development/FONTS.md`.

| asked for | resolves to (Apple's registry) | file we provide | design |
|---|---|---|---|
| `.AppleSystemUIFont`, "System Font", every `CTFontCreateUIFontForLanguage` UI type | `.SFNS-*` | `SFNS.ttf`, `SFNSItalic.ttf` | Bucharest UI (variable) |
| `NSFont` monospaced system font | `.SFNSMono-*` | `SFNSMono.ttf`, `SFNSMonoItalic.ttf` | Bucharest Mono |
| rounded system design | `.SFNSRounded-*` | `SFNSRounded.ttf` | Bucharest Rounded |
| serif system design | `.NewYork-*` | `NewYork.ttf`, `NewYorkItalic.ttf` | Bucharest Serif |
| `Menlo`, the fixed-pitch user font | `Menlo-*` | `Menlo.ttc` | Bucharest Mono |
| `Monaco`; `Courier`; `Courier New` | themselves | `Monaco.ttf`, `Courier.ttc`, `Supplemental/Courier New*.ttf` | Bucharest Mono |
| `Helvetica`, `Helvetica Neue` | themselves | `Helvetica.ttc`, `HelveticaNeue.ttc` | Bucharest UI |
| `SF Pro`, `SF Pro Text/Display/Rounded`, `SF Mono`, `New York`, any unknown name | `Helvetica` (the same answer a Mac without Apple's developer fonts gives) | `Helvetica.ttc` | Bucharest UI |
| a dot name asked for by name (`.SF NS`, `.SFNS-Regular`) | `TimesNewRomanPSMT` (as on the Mac, with CoreText's note) | `Supplemental/Times New Roman*.ttf` | Bucharest Serif |
| `Times`, `Georgia`, `Charter` | themselves | the files of those names | Bucharest Serif |
| `Arial`, `Verdana`, `Lucida Grande`, `Geneva`, the key glyphs (`Keyboard`) | themselves | the files of those names | Bucharest UI |
| fallback for Arabic, Hebrew, Thai, Devanagari | `.SFArabic-*`, `.SFHebrew-*`, `.ThonburiUI-*`, `.SFDevanagari-*` | `SFArabic.ttf`, `SFHebrew.ttf`, `ThonburiUI.ttc`, `SFIndia.ttc` | Noto |
| missing glyph | `LastResort` | `LastResort.otf` | Last Resort HE |
| fallback for Chinese (Simplified, Traditional, Hong Kong); `PingFang SC/TC/HK/MO` | `.PingFangUIText*`, `PingFang*-*` | `PrivateFrameworks/FontServices.framework/Resources/Reserved/PingFangUI.ttc` | Noto Sans CJK (variable) |
| fallback for Japanese, kana; `Hiragino Sans`, `Hiragino Kaku Gothic Pro/ProN` | `.HiraKakuInterface-W*`, `.CJKSymbolsFallback*`, `HiraginoSans-W*`, `HiraKaku*` | `ヒラギノ角ゴシック W0...W9.ttc`, `CJKSymbolsFallback.ttc` (links to PingFangUI.ttc) | Noto Sans CJK JP |
| `Hiragino Sans GB` | `HiraginoSansGB-W3/W6` | `Hiragino Sans GB.ttc` (link) | Noto Sans CJK SC |
| fallback for Korean; `Apple SD Gothic Neo` | `.AppleSDGothicNeoI-*` | `AppleSDGothicNeo.ttc` (link) | Noto Sans CJK KR |
| emoji | `.AppleColorEmojiUI`, `AppleColorEmoji` | `Apple Color Emoji.ttc` | Noto Color Emoji (bitmaps in `sbix`) |
| symbols | `AppleSymbols`, `AppleBraille` | `Apple Symbols.ttf`, `Apple Braille.ttf` | Noto Sans Symbols + Symbols 2 |
| mathematical alphabets | `STIXTwoMath-Regular` | `Supplemental/STIXTwoMath.otf` | STIX Two Math (unchanged upstream file, the font macOS has) |

The fallback names were read on macOS 26 with `tests/ctfallback.c` (CI job `probe`); the face names of each file with `tools/mac-faces.sh`.

Not provided (they show the Last Resort boxes without the Mac's fonts): the serif and rounded CJK families (Songti, Mincho, STHeiti, Hiragino Maru Gothic; the files made by `scripts/fill.py` at Songti and Mincho paths hold only symbols), the Apple Watch faces, the
other Indic scripts, Georgian, Armenian and the rest of the Mac's 180 families.

The Bucharest family under its own names ("Bucharest UI", ...) is installed in `/Library/Fonts`.  With the static registry and no `fontd`, Apple's CoreText does not list or find
fonts outside its registry data, so today these names are reachable only by URL (`CTFontManagerCreateFontDescriptorsFromURL`).
