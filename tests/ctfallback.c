/* ctfallback [-l]: which font CoreText falls back to for CJK, emoji and symbol text (PostScript names and file names only, public API).
 * Run on a Mac (reference) and on pearOS; diff the outputs.  -l also prints the default cascade lists.
 * cc -O2 -o ctfallback ctfallback.c -framework CoreText -framework CoreFoundation */
#include <CoreText/CoreText.h>
#include <stdio.h>
#include <string.h>

static const char *S(CFStringRef s)
{
    static char b[8][1024]; static int i;
    char *p = b[i = (i + 1) & 7];
    if (!s || !CFStringGetCString(s, p, 1024, kCFStringEncodingUTF8)) strcpy(p, "(null)");
    return p;
}

static CFStringRef C(const char *s) { return CFStringCreateWithCString(NULL, s, kCFStringEncodingUTF8); }

static const char *file_of(CFURLRef u)
{
    static char p[1024];
    strcpy(p, "(none)");
    if (u) CFURLGetFileSystemRepresentation(u, true, (UInt8 *)p, sizeof p);
    return p;
}

static void one(CTFontRef base, const char *lang, const char *label, const char *text)
{
    CFStringRef s = C(text), l = lang ? C(lang) : NULL;
    CTFontRef f = l ? CTFontCreateForStringWithLanguage(base, s, CFRangeMake(0, CFStringGetLength(s)), l)
                    : CTFontCreateForString(base, s, CFRangeMake(0, CFStringGetLength(s)));
    CFStringRef ps = CTFontCopyPostScriptName(f);
    CFURLRef u = CTFontCopyAttribute(f, kCTFontURLAttribute);
    CFAttributedStringRef as;
    const void *k[] = { kCTFontAttributeName }, *v[] = { base };
    CFDictionaryRef d = CFDictionaryCreate(NULL, k, v, 1, &kCFTypeDictionaryKeyCallBacks, &kCFTypeDictionaryValueCallBacks);
    as = CFAttributedStringCreate(NULL, s, d);
    CTLineRef line = CTLineCreateWithAttributedString(as);
    CFArrayRef runs = CTLineGetGlyphRuns(line);
    printf("fallback\t%s\t%s\t%s\t%s\truns:", lang ? lang : "-", label, S(ps), file_of(u));
    for (CFIndex i = 0; i < CFArrayGetCount(runs); i++) {
        CTRunRef r = CFArrayGetValueAtIndex(runs, i);
        CTFontRef rf = CFDictionaryGetValue(CTRunGetAttributes(r), kCTFontAttributeName);
        CFStringRef rps = CTFontCopyPostScriptName(rf);
        printf(" %s:%ld", S(rps), (long)CTRunGetGlyphCount(r));
        CFRelease(rps);
    }
    printf("\n");
    CFRelease(line); CFRelease(as); CFRelease(d); CFRelease(f); CFRelease(ps); CFRelease(s);
    if (u) CFRelease(u);
    if (l) CFRelease(l);
}

static const char *TEXT[][2] = {
    { "han-zhong", "\xe4\xb8\xad" }, { "han-zhi", "\xe7\x9b\xb4" }, { "han-ext-b", "\xf0\xa0\x80\x8b" }, { "hiragana", "\xe3\x81\x82" }, { "katakana", "\xe3\x82\xa2" },
    { "halfwidth-kana", "\xef\xbd\xb1" }, { "hangul", "\xed\x95\x9c" }, { "bopomofo", "\xe3\x84\x85" }, { "cjk-punct", "\xe3\x80\x82" }, { "fullwidth", "\xef\xbc\xa1" },
    { "circled", "\xe2\x91\xa0" }, { "emoji-face", "\xf0\x9f\x98\x80" }, { "emoji-flag", "\xf0\x9f\x87\xb7\xf0\x9f\x87\xb4" }, { "emoji-zwj", "\xf0\x9f\x91\xa9\xe2\x80\x8d\xf0\x9f\x92\xbb" },
    { "emoji-heart", "\xe2\x9d\xa4\xef\xb8\x8f" }, { "keycap", "1\xef\xb8\x8f\xe2\x83\xa3" }, { "watch", "\xe2\x8c\x9a" }, { "sun", "\xe2\x98\x80" }, { "check", "\xe2\x9c\x93" },
    { "star", "\xe2\x98\x85" }, { "arrow", "\xe2\x86\x92" }, { "arrow-supp", "\xe2\x9f\xb5" }, { "command", "\xe2\x8c\x98" }, { "option", "\xe2\x8c\xa5" }, { "math-sum", "\xe2\x88\x91" },
    { "math-alnum", "\xf0\x9d\x90\x80" }, { "box", "\xe2\x94\x80" }, { "block", "\xe2\x96\x88" }, { "square", "\xe2\x96\xa0" }, { "dingbat", "\xe2\x9d\xb6" }, { "braille", "\xe2\xa0\x81" },
    { "music", "\xf0\x9d\x84\x9e" }, { "chess", "\xe2\x99\x9e" }, { "apple-pua", "\xef\xa3\xbf" },
    { "armenian", "\xd4\xb1" }, { "georgian", "\xe1\x83\x90" }, { "bengali", "\xe0\xa6\x95" }, { "tamil", "\xe0\xae\x95" }, { "telugu", "\xe0\xb0\x95" }, { "kannada", "\xe0\xb2\x95" },
    { "malayalam", "\xe0\xb4\x95" }, { "gujarati", "\xe0\xaa\x95" }, { "gurmukhi", "\xe0\xa8\x95" }, { "oriya", "\xe0\xac\x95" }, { "sinhala", "\xe0\xb6\x9a" }, { "lao", "\xe0\xba\x81" },
    { "khmer", "\xe1\x9e\x80" }, { "myanmar", "\xe1\x80\x80" }, { "tibetan", "\xe0\xbd\x80" }, { "ethiopic", "\xe1\x88\x80" }, { "cherokee", "\xe1\x8e\xa0" }, { "canadian", "\xe1\x90\x81" },
};

int main(int argc, char **argv)
{
    static const char *LANG[] = { NULL, "ja", "zh-Hans", "zh-Hant", "zh-HK", "ko" };
    CTFontRef base = CTFontCreateUIFontForLanguage(kCTFontUIFontSystem, 13, NULL);
    setvbuf(stdout, NULL, _IOLBF, 0);
    for (size_t j = 0; (argc < 2 || strcmp(argv[1], "-s")) && j < sizeof LANG / sizeof *LANG; j++)
        for (size_t i = 0; i < sizeof TEXT / sizeof *TEXT; i++)
            if (j == 0 || i < 11)                                        /* the language only matters for the CJK rows */
                one(base, LANG[j], TEXT[i][0], TEXT[i][1]);
    if (argc > 1 && !strcmp(argv[1], "-s")) {                          /* scan: which font each symbol code point falls back to */
        static const UInt32 R[][2] = { { 0x00A0, 0x058F }, { 0x1D00, 0x2FFF }, { 0x3200, 0x33FF }, { 0x4DC0, 0x4DFF }, { 0xA700, 0xA7FF }, { 0xFB00, 0xFFFD }, { 0x10100, 0x101FF }, { 0x1D000, 0x1D7FF }, { 0x1EE00, 0x1EEFF }, { 0x1F000, 0x1FBFF } };
        static const char *BASE[] = { NULL, "Helvetica", "Menlo-Regular", "TimesNewRomanPSMT" };   /* NULL: the system font; the fallback depends on the font asked for */
        for (size_t b = 0; b < sizeof BASE / sizeof *BASE; b++) {
            CFStringRef name = BASE[b] ? C(BASE[b]) : NULL;
            CTFontRef from = name ? CTFontCreateWithName(name, 13, NULL) : base;
            for (size_t i = 0; i < sizeof R / sizeof *R; i++)
                for (UInt32 c = R[i][0]; c <= R[i][1]; c++) {
                    UniChar u[2] = { (UniChar)c };
                    CFIndex n = 1;
                    if (c > 0xFFFF) { u[0] = (UniChar)(0xD800 + ((c - 0x10000) >> 10)); u[1] = (UniChar)(0xDC00 + ((c - 0x10000) & 0x3FF)); n = 2; }
                    CFStringRef s = CFStringCreateWithCharacters(NULL, u, n);
                    CTFontRef f = CTFontCreateForString(from, s, CFRangeMake(0, n));
                    CFStringRef ps = CTFontCopyPostScriptName(f);
                    CFURLRef url = CTFontCopyAttribute(f, kCTFontURLAttribute);
                    printf("scan\t%04X\t%s\t%s\n", (unsigned)c, S(ps), file_of(url));
                    if (url) CFRelease(url);
                    CFRelease(ps); CFRelease(f); CFRelease(s);
                }
            if (name) { CFRelease(from); CFRelease(name); }
        }
        return 0;
    }
    if (argc > 1 && !strcmp(argv[1], "-l"))
        for (size_t j = 1; j < sizeof LANG / sizeof *LANG; j++) {
            CFStringRef l = C(LANG[j]);
            CFArrayRef langs = CFArrayCreate(NULL, (const void **)&l, 1, &kCFTypeArrayCallBacks);
            CFArrayRef a = CTFontCopyDefaultCascadeListForLanguages(base, langs);
            for (CFIndex k = 0; a && k < CFArrayGetCount(a); k++) {
                CTFontDescriptorRef d = CFArrayGetValueAtIndex(a, k);
                CFStringRef ps = CTFontDescriptorCopyAttribute(d, kCTFontNameAttribute);
                CFURLRef u = CTFontDescriptorCopyAttribute(d, kCTFontURLAttribute);
                printf("cascade\t%s\t%ld\t%s\t%s\n", LANG[j], (long)k, S(ps), file_of(u));
                if (ps) CFRelease(ps);
                if (u) CFRelease(u);
            }
            if (a) CFRelease(a);
            CFRelease(langs); CFRelease(l);
        }
    CFRelease(base);
    return 0;
}
