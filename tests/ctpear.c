/* ctpear: the pear (U+E9EA) and the apple (U+F8FF) through public CoreText API (SPDX-License-Identifier: BSD-2-Clause)
 *   ctpear scan                      on a Mac: every font the system lists; fails when a font of macOS maps U+E9EA (the code point must be free)
 *   ctpear check FILE...             every face of the files maps both code points to a glyph with an outline
 *   ctpear render OUT.ppm FAMILYDIR  a picture: both glyphs in the Bucharest family (files of FAMILYDIR) and under Apple's font names
 * cc -O2 -o ctpear ctpear.c -framework CoreText -framework CoreGraphics -framework CoreFoundation */
#include <CoreText/CoreText.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const UniChar PEAR = 0xE9EA, APPLE = 0xF8FF;

static CFStringRef C(const char *s) { return CFStringCreateWithCString(NULL, s, kCFStringEncodingUTF8); }

static int has(CTFontRef f, UniChar c)
{
    CGGlyph g = 0;
    return CTFontGetGlyphsForCharacters(f, &c, &g, 1) && g;
}

static int drawn(CTFontRef f, UniChar c)
{
    CGGlyph g = 0;
    if (!CTFontGetGlyphsForCharacters(f, &c, &g, 1) || !g) return 0;
    CGPathRef p = CTFontCreatePathForGlyph(f, g, NULL);
    int r = p && !CGPathIsEmpty(p);
    if (p) CGPathRelease(p);
    return r;
}

static CFArrayRef faces(const char *path)
{
    CFURLRef u = CFURLCreateFromFileSystemRepresentation(NULL, (const UInt8 *)path, strlen(path), false);
    CFArrayRef a = CTFontManagerCreateFontDescriptorsFromURL(u);
    CFRelease(u);
    return a;
}

static int scan(void)
{
    CFArrayRef urls = CTFontManagerCopyAvailableFontURLs();
    long files = 0, seen = 0, bad = 0, apple = 0;
    for (long i = 0; i < CFArrayGetCount(urls); i++) {
        char path[1024] = "";
        CFURLGetFileSystemRepresentation(CFArrayGetValueAtIndex(urls, i), true, (UInt8 *)path, sizeof path);
        CFArrayRef a = faces(path);
        if (!a) continue;
        files++;
        for (long j = 0; j < CFArrayGetCount(a); j++) {
            CTFontRef f = CTFontCreateWithFontDescriptor(CFArrayGetValueAtIndex(a, j), 13, NULL);
            seen++;
            if (has(f, APPLE)) apple++;
            if (has(f, PEAR) && !strstr(path, "LastResort")) {
                printf("U+E9EA is mapped by %s (face %ld)\n", path, j);
                if (!strncmp(path, "/System/", 8)) bad++;
            }
            CFRelease(f);
        }
        CFRelease(a);
    }
    CTFontRef sys = CTFontCreateUIFontForLanguage(kCTFontUIFontSystem, 13, NULL);
    UniChar both[2] = { APPLE, PEAR };
    for (int i = 0; i < 2; i++) {
        CFStringRef s = CFStringCreateWithCharacters(NULL, both + i, 1);
        CTFontRef f = CTFontCreateForString(sys, s, CFRangeMake(0, 1));
        CFStringRef ps = CTFontCopyPostScriptName(f);
        char name[256] = "";
        CFStringGetCString(ps, name, sizeof name, kCFStringEncodingUTF8);
        printf("system font for U+%04X: %s\n", both[i], name);
        CFRelease(ps); CFRelease(f); CFRelease(s);
    }
    printf("%ld font files, %ld faces; U+F8FF in %ld faces; faces of macOS that map U+E9EA: %ld\n", files, seen, apple, bad);
    return bad || !files || !apple;
}

static int check(int n, char **paths)
{
    long faces_seen = 0, bad = 0;
    for (int i = 0; i < n; i++) {
        CFArrayRef a = faces(paths[i]);
        for (long j = 0; a && j < CFArrayGetCount(a); j++) {
            CTFontRef f = CTFontCreateWithFontDescriptor(CFArrayGetValueAtIndex(a, j), 100, NULL);
            faces_seen++;
            if (!drawn(f, PEAR) || !drawn(f, APPLE)) { printf("no pear or apple: %s face %ld\n", paths[i], j); bad++; }
            CFRelease(f);
        }
        if (!a) { printf("unreadable: %s\n", paths[i]); bad++; } else CFRelease(a);
    }
    printf("%ld faces checked, %ld without a glyph\n", faces_seen, bad);
    return bad || !faces_seen;
}

static void text(CGContextRef c, CTFontRef f, CFStringRef t, double x, double y)
{
    const void *k[] = { kCTFontAttributeName }, *v[] = { f };
    CFDictionaryRef d = CFDictionaryCreate(NULL, k, v, 1, &kCFTypeDictionaryKeyCallBacks, &kCFTypeDictionaryValueCallBacks);
    CFAttributedStringRef as = CFAttributedStringCreate(NULL, t, d);
    CTLineRef l = CTLineCreateWithAttributedString(as);
    CGContextSetTextPosition(c, x, y);
    CTLineDraw(l, c);
    CFRelease(l); CFRelease(as); CFRelease(d);
}

static int render(const char *out, const char *dir)
{
    static const char *fam[] = { "BucharestUI", "BucharestUIDisplay", "BucharestMono", "BucharestSerif", "BucharestRounded" };
    static const char *style[][2] = { { "Thin", "ExtraLight" }, { "Light", "Light" }, { "Regular", "Regular" }, { "SemiBold", "Semibold" },
                                      { "Bold", "Bold" }, { "Black", "Black" }, { "Italic", "It" } };
    static const char *names[] = { "system", "emphasized", "Menlo-Regular", "Helvetica", "Times-Roman" };
    int w = 1180, rows = 11, rh = 76, h = rows * rh + 30, missing = 0, others = 0;
    CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();
    unsigned char *px = malloc((size_t)w * h * 4);
    memset(px, 255, (size_t)w * h * 4);
    CGContextRef c = CGBitmapContextCreate(px, w, h, 8, w * 4, cs, (CGBitmapInfo)kCGImageAlphaPremultipliedLast);
    CTFontRef label = CTFontCreateUIFontForLanguage(kCTFontUIFontSystem, 15, NULL);
    UniChar both[3] = { 0xF8FF, ' ', 0xE9EA };
    CFStringRef pair = CFStringCreateWithCharacters(NULL, both, 3);
    text(c, label, CFSTR("U+F8FF apple and U+E9EA pear.  Columns: Thin (or ExtraLight), Light, Regular, Semibold, Bold, Black, Italic"), 10, h - 20);
    for (int r = 0; r < 5; r++) {
        double y = h - 30 - (r + 1) * rh + 20;
        CFStringRef s = C(fam[r]);
        text(c, label, s, 10, y + 8);
        CFRelease(s);
        for (int k = 0; k < 7; k++) {
            char path[1024];
            CFArrayRef a = NULL;
            for (int alt = 0; alt < 2 && !a; alt++) {
                snprintf(path, sizeof path, "%s/%s-%s.ttf", dir, fam[r], style[k][alt]);
                a = faces(path);
            }
            if (!a) continue;
            CTFontRef f = CTFontCreateWithFontDescriptor(CFArrayGetValueAtIndex(a, 0), 48, NULL);
            if (!drawn(f, PEAR) || !drawn(f, APPLE)) missing++;
            text(c, f, pair, 190 + k * 140, y);
            CFRelease(f); CFRelease(a);
        }
    }
    for (int r = 0; r < 5; r++) {
        double y = h - 30 - (r + 6) * rh + 20;
        CTFontRef f;
        CFStringRef s = C(names[r]);
        if (r < 2) f = CTFontCreateUIFontForLanguage(r ? kCTFontUIFontEmphasizedSystem : kCTFontUIFontSystem, 48, NULL);
        else f = CTFontCreateWithName(s, 48, NULL);
        text(c, label, s, 10, y + 8);
        text(c, f, pair, 190, y);
        UniChar line[] = { 'M', 'a', 'd', 'e', ' ', 'o', 'n', ' ', 'a', ' ', 0xF8FF, ' ', 'M', 'a', 'c', ',', ' ', 't', 'y', 'p', 'e', 'd', ' ', 'o', 'n', ' ', 'a', ' ', 0xE9EA };
        CFStringRef t = CFStringCreateWithCharacters(NULL, line, sizeof line / sizeof *line);
        CTFontRef small = CTFontCreateCopyWithAttributes(f, 26, NULL, NULL);
        text(c, small, t, 340, y + 6);
        if (!drawn(f, PEAR) || !drawn(f, APPLE)) others++;          /* expected on a Mac: these names are Apple's fonts there */
        CFRelease(small); CFRelease(t); CFRelease(f); CFRelease(s);
    }
    FILE *o = fopen(out, "wb");
    if (!o) { perror(out); return 1; }
    fprintf(o, "P6\n%d %d\n255\n", w, h);
    for (int i = 0; i < w * h; i++) fwrite(px + i * 4, 1, 3, o);
    fclose(o);
    printf("%s written; without the glyphs: %d faces of the family, %d of the 5 fonts asked for by name\n", out, missing, others);
    return missing != 0;
}

int main(int argc, char **argv)
{
    if (argc == 2 && !strcmp(argv[1], "scan")) return scan();
    if (argc > 2 && !strcmp(argv[1], "check")) return check(argc - 2, argv + 2);
    if (argc == 4 && !strcmp(argv[1], "render")) return render(argv[2], argv[3]);
    fprintf(stderr, "usage: ctpear scan | check FILE... | render OUT.ppm FAMILYDIR\n");
    return 2;
}
