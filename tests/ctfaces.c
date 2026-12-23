/* ctfaces FILE...: the identifiers of the faces CoreText finds in a font file (file, PostScript name, family, style, weight value of the wght axis) and the variation axes (tag, min,
 * default, max) of the first face.  Public API only; names and numbers that a program needs to ask for a font, no glyph or table data.  tools/mac-faces.sh writes apple-faces.tsv from it.
 * cc -O2 -o ctfaces ctfaces.c -framework CoreText -framework CoreFoundation */
#include <CoreText/CoreText.h>
#include <stdio.h>
#include <string.h>

static void str(CFTypeRef s, char *out, int n)
{
    out[0] = 0;
    if (s && CFGetTypeID(s) == CFStringGetTypeID()) CFStringGetCString(s, out, n, kCFStringEncodingUTF8);
}

static double num(CFDictionaryRef d, const void *k)
{
    double v = -1;
    CFNumberRef x = d ? CFDictionaryGetValue(d, k) : NULL;
    if (x) CFNumberGetValue(x, kCFNumberDoubleType, &v);
    return v;
}

int main(int argc, char **argv)
{
    int wght = 0x77676874;
    for (int i = 1; i < argc; i++) {
        CFURLRef u = CFURLCreateFromFileSystemRepresentation(NULL, (const UInt8 *)argv[i], strlen(argv[i]), false);
        CFArrayRef a = CTFontManagerCreateFontDescriptorsFromURL(u);
        long n = a ? CFArrayGetCount(a) : 0;
        for (long j = 0; j < n; j++) {
            CTFontDescriptorRef d = CFArrayGetValueAtIndex(a, j);
            CTFontRef f = CTFontCreateWithFontDescriptor(d, 13, NULL);
            char ps[256], fam[256], sty[256];
            CFTypeRef p = CTFontDescriptorCopyAttribute(d, kCTFontNameAttribute), m = CTFontDescriptorCopyAttribute(d, kCTFontFamilyNameAttribute),
                      s = CTFontDescriptorCopyAttribute(d, kCTFontStyleNameAttribute);
            str(p, ps, sizeof ps); str(m, fam, sizeof fam); str(s, sty, sizeof sty);
            CFDictionaryRef var = CTFontCopyVariation(f);
            CFNumberRef key = CFNumberCreate(NULL, kCFNumberIntType, &wght);
            printf("face\t%s\t%s\t%s\t%s\t%g\n", argv[i], ps, fam, sty, num(var, key));
            if (j == 0) {
                CFArrayRef axes = CTFontCopyVariationAxes(f);
                for (long k = 0; axes && k < CFArrayGetCount(axes); k++) {
                    CFDictionaryRef x = CFArrayGetValueAtIndex(axes, k);
                    int tag = (int)num(x, kCTFontVariationAxisIdentifierKey);
                    printf("axis\t%s\t%c%c%c%c\t%g\t%g\t%g\n", argv[i], tag >> 24, tag >> 16, tag >> 8, tag, num(x, kCTFontVariationAxisMinimumValueKey),
                           num(x, kCTFontVariationAxisDefaultValueKey), num(x, kCTFontVariationAxisMaximumValueKey));
                }
            }
            CFRelease(key); CFRelease(f);
        }
    }
    return 0;
}
