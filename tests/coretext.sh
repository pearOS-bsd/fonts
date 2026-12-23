#!/bin/sh
# coretext.sh COMPAT FAMILY: on macOS (CI), Apple's CoreText must read every built font and find in each compatibility file the faces that the Mac's file of the same name has (apple-faces.tsv).
set -e
D=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d); COMPAT=$(cd "$1" && pwd); FAMILY=$(cd "$2" && pwd)
cc -O2 -o "$T/ctfaces" "$D/tests/ctfaces.c" -framework CoreText -framework CoreFoundation
(cd "$FAMILY" && "$T/ctfaces" *.ttf) | awk -F'\t' '$1=="face"' > "$T/family.tsv"
test "$(cut -f2 "$T/family.tsv" | sort -u | wc -l)" -eq "$(ls "$FAMILY"/*.ttf | wc -l)"
(cd "$COMPAT" && find . -type f \( -name '*.ttf' -o -name '*.ttc' -o -name '*.otf' \) | sed 's,^\./,,' | while read -r f; do "$T/ctfaces" "$f"; done) | awk -F'\t' '$1=="face"{print $2"\t"$3}' | sort -u > "$T/have"
# the files the set covers, without the faces the set does not provide on purpose (other scripts of SFIndia, the Watch faces of ThonburiUI)
awk -F'\t' '$1=="face"{print $2"\t"$3}' "$D/apple-faces.tsv" | grep -v -E '^SFIndia\.ttc	\.SF(Bangla|Gujarati|Gurmukhi|Kannada|Malayalam|Odia|Oriya|Tamil|Telugu|Sinhala)|^ThonburiUI\.ttc	\.ThonburiUIWatch' | sort -u > "$T/want"
missing=$(comm -23 "$T/want" "$T/have")
rm -rf "$T"
if [ -n "$missing" ]; then echo "faces CoreText does not find:"; echo "$missing"; exit 1; fi
echo "CoreText finds every face"
