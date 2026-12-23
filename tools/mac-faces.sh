#!/bin/sh
# mac-faces.sh [OUT]: run ON A MAC (or with MAC="ssh ...") to refresh apple-faces.tsv: the identifiers CoreText reports for the system font files that the compatibility set covers.
set -e
D=$(cd "$(dirname "$0")/.." && pwd); OUT=${1:-$D/apple-faces.tsv}
MAC=${MAC:-sh -c}
FILES='SFNS.ttf SFNSItalic.ttf SFNSMono.ttf SFNSMonoItalic.ttf SFNSRounded.ttf NewYork.ttf NewYorkItalic.ttf Menlo.ttc Monaco.ttf Helvetica.ttc HelveticaNeue.ttc Times.ttc Courier.ttc LucidaGrande.ttc Geneva.ttf Keyboard.ttf SFArabic.ttf SFHebrew.ttf ThonburiUI.ttc SFIndia.ttc LastResort.otf "Supplemental/Times New Roman.ttf" "Supplemental/Times New Roman Bold.ttf" "Supplemental/Times New Roman Italic.ttf" "Supplemental/Times New Roman Bold Italic.ttf" Supplemental/Arial.ttf "Supplemental/Arial Bold.ttf" "Supplemental/Arial Italic.ttf" "Supplemental/Arial Bold Italic.ttf" "Supplemental/Courier New.ttf" "Supplemental/Courier New Bold.ttf" "Supplemental/Courier New Italic.ttf" "Supplemental/Courier New Bold Italic.ttf" Supplemental/Charter.ttc Supplemental/Georgia.ttf "Supplemental/Georgia Bold.ttf" "Supplemental/Georgia Italic.ttf" "Supplemental/Georgia Bold Italic.ttf" Supplemental/Verdana.ttf "Supplemental/Verdana Bold.ttf" "Supplemental/Verdana Italic.ttf" "Supplemental/Verdana Bold Italic.ttf"'
$MAC 'cat > /tmp/ctfaces.c' < "$D/tests/ctfaces.c"
$MAC "cc -O2 -o /tmp/ctfaces /tmp/ctfaces.c -framework CoreText -framework CoreFoundation && cd /System/Library/Fonts && /tmp/ctfaces $FILES" > "$OUT"
