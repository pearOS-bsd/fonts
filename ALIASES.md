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

Not provided (they show the Last Resort boxes without the Mac's fonts): Chinese, Japanese and Korean (PingFang, Hiragino, Apple SD Gothic Neo), Apple Color Emoji, Apple Symbols,
the other Indic scripts, Georgian, Armenian and the rest of the Mac's 180 families.

The Bucharest family under its own names ("Bucharest UI", ...) is installed in `/Library/Fonts`.  With the static registry and no `fontd`, Apple's CoreText does not list or find
fonts outside its registry data, so today these names are reachable only by URL (`CTFontManagerCreateFontDescriptorsFromURL`).
