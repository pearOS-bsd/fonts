/* ctmetrics FILE...: the line metrics CoreText reports for a font file, per 1000 units of size (public API only: numbers, no glyph or table data).
 * cc -O2 -o ctmetrics ctmetrics.c -framework CoreText -framework CoreGraphics -framework CoreFoundation */
#include <CoreText/CoreText.h>
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv)
{
    for (int i = 1; i < argc; i++) {
        CFURLRef u = CFURLCreateFromFileSystemRepresentation(NULL, (const UInt8 *)argv[i], strlen(argv[i]), false);
        CFArrayRef a = CTFontManagerCreateFontDescriptorsFromURL(u);
        if (a && CFArrayGetCount(a)) {
            CTFontRef f = CTFontCreateWithFontDescriptor(CFArrayGetValueAtIndex(a, 0), 1000, NULL);
            const char *b = strrchr(argv[i], '/');
            printf("%s ascent=%.2f descent=%.2f leading=%.2f capHeight=%.2f xHeight=%.2f\n", b ? b + 1 : argv[i], CTFontGetAscent(f), CTFontGetDescent(f), CTFontGetLeading(f),
                   CTFontGetCapHeight(f), CTFontGetXHeight(f));
            CFRelease(f);
        }
        if (a) CFRelease(a);
        CFRelease(u);
    }
    return 0;
}
