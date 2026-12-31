#!/bin/sh
# coretext.sh COMPAT FAMILY: on macOS (CI), Apple's CoreText must read every built font and find in each compatibility file the faces that the Mac's file of the same name has (apple-faces.tsv).
set -e
D=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d); COMPAT=$(cd "$1" && pwd); FAMILY=$(cd "$2" && pwd)
cc -O2 -o "$T/ctfaces" "$D/tests/ctfaces.c" -framework CoreText -framework CoreFoundation
(cd "$FAMILY" && "$T/ctfaces" *.ttf) | awk -F'\t' '$1=="face"' > "$T/family.tsv"
test "$(cut -f2 "$T/family.tsv" | sort -u | wc -l)" -eq "$(ls "$FAMILY"/*.ttf | wc -l)"
PF=../PrivateFrameworks/FontServices.framework/Resources/Reserved/PingFangUI.ttc
(cd "$COMPAT" && { echo "$PF"; find . \( -type f -o -type l \) \( -name '*.ttf' -o -name '*.ttc' -o -name '*.otf' \) | sed 's,^\./,,'; } | while read -r f; do "$T/ctfaces" "$f"; done) | awk -F'\t' '$1=="face"{print $2"\t"$3}' | sort -u > "$T/have"
# the files the set covers, without the faces the set does not provide on purpose (other scripts of SFIndia, the Watch faces of ThonburiUI)
awk -F'\t' '$1=="face"{print $2"\t"$3}' "$D/apple-faces.tsv" | grep -v -E '^SFIndia\.ttc	\.SF(Bangla|Gujarati|Gurmukhi|Kannada|Malayalam|Odia|Oriya|Tamil|Telugu|Sinhala)|^ThonburiUI\.ttc	\.ThonburiUIWatch|PingFangWatch|PingFangUIWatch|CJKSymbolsFallbackWatch' | sort -u > "$T/want"
missing=$(comm -23 "$T/want" "$T/have")
# names that have a file only for the characters macOS takes from them (fill.py): CoreText reads each and finds the name
extra=$(awk -F'\t' 'NR==FNR{if($1=="face")f[$2]=1; next} !/^#/ && !($2 in f){print $2"\t"$1}' "$D/apple-faces.tsv" "$D/apple-cover.tsv" |
    while IFS='	' read -r file ps; do
        [ -f "$COMPAT/$file" ] || continue
        cut -f2 "$T/have" | grep -qxF -- "$ps" || echo "$file $ps"
    done)
if [ -n "$extra" ]; then echo "names CoreText does not find:"; echo "$extra"; missing="$missing $extra"; fi
cc -O2 -o "$T/ctpear" "$D/tests/ctpear.c" -framework CoreText -framework CoreGraphics -framework CoreFoundation
"$T/ctpear" scan                                            # the code point of the pear is free in every font of this Mac
"$T/ctpear" check "$FAMILY"/*.ttf
# the pear and the apple are in the Latin fonts, not in the CJK, emoji, symbol and math fonts (build_wide.py)
(cd "$COMPAT" && find . -type f \( -name '*.ttf' -o -name '*.ttc' \) ! -name 'Apple *' ! -name 'ZapfDingbats.ttf' -print0 | xargs -0 "$T/ctpear" check)
if [ -n "${RENDER:-}" ]; then "$T/ctpear" render "$RENDER" "$FAMILY"; fi
rm -rf "$T"
if [ -n "$missing" ]; then echo "faces CoreText does not find:"; echo "$missing"; exit 1; fi
echo "CoreText finds every face"
