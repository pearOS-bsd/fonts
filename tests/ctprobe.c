/* ctprobe: what CoreText answers for Apple's font names, through public API only.  Run on the Mac (reference) and on pearOS; diff the outputs.
 * cc -O2 -o ctprobe ctprobe.c -framework CoreText -framework CoreGraphics -framework CoreFoundation
 * modes: names | ui | metrics | cascade | families | all | render OUT.ppm  */
#include <CoreText/CoreText.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char *S(CFStringRef s)
{
    static char b[8][1024]; static int i;
    char *p = b[i = (i + 1) & 7];
    if (!s) return "(null)";
    if (!CFStringGetCString(s, p, 1024, kCFStringEncodingUTF8)) strcpy(p, "(?)");
    return p;
}

static CFStringRef C(const char *s) { return CFStringCreateWithCString(NULL, s, kCFStringEncodingUTF8); }

static const char *path_of(CTFontRef f)
{
    static char p[1024];
    CFURLRef u = CTFontCopyAttribute(f, kCTFontURLAttribute);
    strcpy(p, "(none)");
    if (u) { CFURLGetFileSystemRepresentation(u, true, (UInt8 *)p, sizeof p); CFRelease(u); }
    return p;
}

static void show(const char *label, CTFontRef f)
{
    if (!f) { printf("%s -> (null)\n", label); return; }
    CFStringRef fam = CTFontCopyFamilyName(f), ps = CTFontCopyPostScriptName(f), full = CTFontCopyFullName(f);
    /* what was really loaded: the glyph count and the copyright line come from the file itself, not from the registry */
    CFStringRef who = CTFontCopyName(f, kCTFontCopyrightNameKey);
    printf("%s -> ps=%s family=%s full=%s file=%s glyphs=%ld by=%.40s\n", label, S(ps), S(fam), S(full), path_of(f), (long)CTFontGetGlyphCount(f), S(who));
    if (who) CFRelease(who);
    CFRelease(fam); CFRelease(ps); CFRelease(full);
}

static const char *NAMES[] = {
    ".AppleSystemUIFont", ".AppleSystemUIFontBold", ".AppleSystemUIFontMonospaced", ".SF NS", ".SF NS Mono", ".SFNS-Regular", ".SFNS-Bold",
    ".SFNSMono-Regular", "SF Pro", "SF Pro Text", "SF Pro Display", "SF Pro Rounded", "SF Mono", "SFProText-Regular", "SFProDisplay-Bold",
    "SFMono-Regular", "San Francisco", "System Font", "Menlo", "Menlo-Regular", "Menlo-Bold", "Monaco", "New York", ".New York", ".NewYork-Regular",
    "NewYork", "Helvetica", "Helvetica-Bold", "Helvetica Neue", "HelveticaNeue", "Times", "Times New Roman", "Courier", "Courier New",
    "Lucida Grande", "LucidaGrande", "Geneva", "Arial", "Charter", "Georgia", "Apple Color Emoji", "PingFang SC", "Bucharest UI", "Bucharest Serif", "BucharestMono-Bold", "Bucharest Universal", "No Such Font At All", NULL };

static void names(void)
{
    for (int i = 0; NAMES[i]; i++) {
        CFStringRef n = C(NAMES[i]);
        CTFontRef f = CTFontCreateWithName(n, 13.0, NULL);
        char l[256]; snprintf(l, sizeof l, "name '%s'", NAMES[i]);
        show(l, f);
        if (f) CFRelease(f);
        CFRelease(n);
    }
}

static void ui(void)
{
    for (int t = 0; t <= 27; t++) {
        CTFontRef f = CTFontCreateUIFontForLanguage((CTFontUIFontType)t, 0.0, NULL);
        char l[64]; snprintf(l, sizeof l, "uiType %d size %.1f", t, f ? CTFontGetSize(f) : 0.0);
        show(l, f);
        if (f) CFRelease(f);
    }
}

static void metric_line(const char *label, CTFontRef f)
{
    CGFloat s = CTFontGetSize(f);
    printf("%s size=%g upem=%u ascent=%.4f descent=%.4f leading=%.4f capHeight=%.4f xHeight=%.4f underlinePos=%.4f underlineThick=%.4f slant=%.3f\n", label, s,
           CTFontGetUnitsPerEm(f), CTFontGetAscent(f), CTFontGetDescent(f), CTFontGetLeading(f), CTFontGetCapHeight(f), CTFontGetXHeight(f),
           CTFontGetUnderlinePosition(f), CTFontGetUnderlineThickness(f), CTFontGetSlantAngle(f));
}

static void metrics(void)
{
    const char *m[] = { ".AppleSystemUIFont", ".AppleSystemUIFontBold", ".AppleSystemUIFontMonospaced", ".NewYork-Regular", "Menlo-Regular", "Monaco", "Helvetica", NULL };
    double sizes[] = { 9, 11, 13, 17, 20, 28, 48, 1000 };
    for (int i = 0; m[i]; i++) {
        for (int k = 0; k < 8; k++) {
            CFStringRef n = C(m[i]);
            CTFontRef f = CTFontCreateWithName(n, sizes[k], NULL);
            metric_line(m[i], f);
            CFRelease(f); CFRelease(n);
        }
    }
}

static void cascade(void)
{
    const char *lang[] = { "en", "ja", "zh-Hans", "ar", "he", "th", "hi", NULL };
    CTFontRef base = CTFontCreateUIFontForLanguage(kCTFontUIFontSystem, 13, NULL);
    for (int i = 0; lang[i]; i++) {
        CFStringRef l = C(lang[i]);
        CFArrayRef langs = CFArrayCreate(NULL, (const void **)&l, 1, &kCFTypeArrayCallBacks);
        CFArrayRef a = CTFontCopyDefaultCascadeListForLanguages(base, langs);
        long n = a ? CFArrayGetCount(a) : 0;
        printf("cascade %s count=%ld:", lang[i], n);
        for (long j = 0; j < n && j < 40; j++) {
            CTFontDescriptorRef d = CFArrayGetValueAtIndex(a, j);
            CFStringRef ps = CTFontDescriptorCopyAttribute(d, kCTFontNameAttribute);
            printf(" %s", S(ps));
            if (ps) CFRelease(ps);
        }
        printf("\n");
        if (a) CFRelease(a);
        CFRelease(langs); CFRelease(l);
    }
    const char *text[] = { "A", "\xd0\x96", "\xce\xa9", "\xd8\xb9", "\xd7\x90", "\xe0\xb8\x81", "\xe0\xa4\x95", "\xe2\x86\x92", "\xe2\x8c\x98", "\xe4\xb8\xad", "\xf0\x9f\x98\x80", NULL };
    for (int i = 0; text[i]; i++) {
        CFStringRef s = C(text[i]);
        CTFontRef f = CTFontCreateForString(base, s, CFRangeMake(0, CFStringGetLength(s)));
        char l[64]; snprintf(l, sizeof l, "fallback '%s'", text[i]);
        show(l, f);
        if (f) CFRelease(f);
        CFRelease(s);
    }
    CFRelease(base);
}

static void families(void)
{
    CFArrayRef a = CTFontManagerCopyAvailableFontFamilyNames();
    long n = a ? CFArrayGetCount(a) : 0;
    printf("families count=%ld\n", n);
    for (long i = 0; i < n; i++) printf("family %s\n", S(CFArrayGetValueAtIndex(a, i)));
    if (a) CFRelease(a);
}

static void render(const char *out)
{
    static const char *line[][2] = {
        { ".AppleSystemUIFont", "System: The quick brown fox jumps over the lazy dog 0123456789" },
        { ".AppleSystemUIFontBold", "System Bold: Finder File Edit View Go Window Help" },
        { "SF Pro Display", "Display: Settings and Appearance" },
        { "SF Pro Rounded", "Rounded: 12:45 Battery 87%" },
        { "SF Mono", "Mono: ls -la /System/Library/Fonts | grep ttf  0O1lI" },
        { "Menlo", "Menlo: int main(void) { return 0; }" },
        { "New York", "Serif: The quick brown fox jumps over the lazy dog" },
        { "Helvetica", "Helvetica: The quick brown fox jumps over the lazy dog" },
        { ".AppleSystemUIFont", "Fallback: \xd0\x96\xd0\xb0\xd1\x80 \xce\x93\xce\xb5\xce\xb9\xce\xac \xd8\xb9\xd8\xb1\xd8\xa8\xd9\x8a \xd7\xa2\xd7\x91\xd7\xa8\xd7\x99\xd7\xaa \xe0\xb9\x84\xe0\xb8\x97\xe0\xb8\xa2 \xe0\xa4\xb9\xe0\xa4\xbf\xe0\xa4\xa8\xe0\xa5\x8d\xe0\xa4\xa6\xe0\xa5\x80 \xe2\x86\x92 \xe2\x8c\x98" },
    };
    int w = 900, h = 9 * 36 + 20;
    CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();
    unsigned char *px = malloc((size_t)w * h * 4);
    memset(px, 255, (size_t)w * h * 4);
    CGContextRef c = CGBitmapContextCreate(px, w, h, 8, w * 4, cs, (CGBitmapInfo)kCGImageAlphaPremultipliedLast);
    for (int i = 0; i < 9; i++) {
        CFStringRef n = C(line[i][0]), t = C(line[i][1]);
        CTFontRef f = CTFontCreateWithName(n, 18, NULL);
        const void *k[] = { kCTFontAttributeName }, *v[] = { f };
        CFDictionaryRef d = CFDictionaryCreate(NULL, k, v, 1, &kCFTypeDictionaryKeyCallBacks, &kCFTypeDictionaryValueCallBacks);
        CFAttributedStringRef as = CFAttributedStringCreate(NULL, t, d);
        CTLineRef l = CTLineCreateWithAttributedString(as);
        CGContextSetTextPosition(c, 10, h - 30 - i * 36);
        CTLineDraw(l, c);
        printf("line %d width=%.2f\n", i, CTLineGetTypographicBounds(l, NULL, NULL, NULL));
        CFRelease(l); CFRelease(as); CFRelease(d); CFRelease(f); CFRelease(n); CFRelease(t);
    }
    FILE *o = fopen(out, "wb");
    fprintf(o, "P6\n%d %d\n255\n", w, h);
    for (int i = 0; i < w * h; i++) fwrite(px + i * 4, 1, 3, o);
    fclose(o);
    CGContextRelease(c); CGColorSpaceRelease(cs); free(px);
}

int main(int argc, char **argv)
{
    const char *m = argc > 1 ? argv[1] : "all";
    setvbuf(stdout, NULL, _IOLBF, 0);
    int all = !strcmp(m, "all");
    if (all || !strcmp(m, "names")) names();
    if (all || !strcmp(m, "ui")) ui();
    if (all || !strcmp(m, "metrics")) metrics();
    if (all || !strcmp(m, "cascade")) cascade();
    if (all || !strcmp(m, "families")) families();
    if (!strcmp(m, "render")) render(argc > 2 ? argv[2] : "render.ppm");
    return 0;
}
