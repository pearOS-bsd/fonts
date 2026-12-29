/* ctwide OUT.ppm: draw CJK, emoji and symbol text with the system UI font, so CoreText's fallback picks the fonts.  Run on a Mac and on pearOS and compare the pictures.
 * cc -O2 -o ctwide ctwide.c -framework CoreText -framework CoreGraphics -framework CoreFoundation */
#include <CoreText/CoreText.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char *LINE[][2] = {
    { "zh-Hans", "Chinese (Hans): 中文字体测试，你好世界。直骨角" },
    { "zh-Hant", "Chinese (Hant): 繁體中文測試，臺灣香港。直骨角" },
    { "ja", "Japanese: こんにちは世界。カタカナ ｱｲｳ 直骨角" },
    { "ko", "Korean: 안녕하세요 세계, 한글 글꼴" },
    { NULL, "Emoji: 😀 😂 🥳 ❤️ 👍 🍐 🌍 🚀 ⌚ ☕" },
    { NULL, "Sequences: 🇷🇴 🇯🇵 👩‍💻 👨‍👩‍👧 👋🏽 1️⃣ #️⃣" },
    { NULL, "Symbols: ☀ ☂ ★ ☆ ✓ ✗ ✂ ✈ ❶ ➜ ⟵ ⌘ ⌥ ⇧ ⏎ ⏻" },
    { NULL, "Math and more: ∑ ∫ √ ∞ ≠ ≤ 𝐀𝑩𝒞 ⠁⠃⠉ ♞ ♫ 𝄞 ─│┌┐ █▓▒░ ■□▲●" },
    { NULL, "Mixed: pearOS は 梨 입니다 🍐 100% ✓" },
};

int main(int argc, char **argv)
{
    int n = sizeof LINE / sizeof *LINE, w = 820, h = n * 40 + 20;
    CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();
    unsigned char *px = malloc((size_t)w * h * 4);
    memset(px, 255, (size_t)w * h * 4);
    CGContextRef c = CGBitmapContextCreate(px, w, h, 8, w * 4, cs, (CGBitmapInfo)kCGImageAlphaPremultipliedLast);
    CTFontRef base = CTFontCreateUIFontForLanguage(kCTFontUIFontSystem, 20, NULL);
    for (int i = 0; i < n; i++) {
        CFStringRef t = CFStringCreateWithCString(NULL, LINE[i][1], kCFStringEncodingUTF8);
        CFStringRef l = LINE[i][0] ? CFStringCreateWithCString(NULL, LINE[i][0], kCFStringEncodingUTF8) : NULL;
        const void *k[2] = { kCTFontAttributeName, kCTLanguageAttributeName }, *v[2] = { base, l };
        CFDictionaryRef d = CFDictionaryCreate(NULL, k, v, l ? 2 : 1, &kCFTypeDictionaryKeyCallBacks, &kCFTypeDictionaryValueCallBacks);
        CFAttributedStringRef as = CFAttributedStringCreate(NULL, t, d);
        CTLineRef line = CTLineCreateWithAttributedString(as);
        CGContextSetTextPosition(c, 12, h - 36 - i * 40);
        CTLineDraw(line, c);
        CFArrayRef runs = CTLineGetGlyphRuns(line);
        printf("line %d width=%.1f fonts:", i, CTLineGetTypographicBounds(line, NULL, NULL, NULL));
        for (CFIndex r = 0; r < CFArrayGetCount(runs); r++) {
            CTFontRef f = CFDictionaryGetValue(CTRunGetAttributes(CFArrayGetValueAtIndex(runs, r)), kCTFontAttributeName);
            CFStringRef ps = CTFontCopyPostScriptName(f);
            char b[256];
            CFStringGetCString(ps, b, sizeof b, kCFStringEncodingUTF8);
            printf(" %s", b);
            CFRelease(ps);
        }
        printf("\n");
        CFRelease(line); CFRelease(as); CFRelease(d); CFRelease(t);
        if (l) CFRelease(l);
    }
    FILE *o = fopen(argc > 1 ? argv[1] : "ctwide.ppm", "wb");
    fprintf(o, "P6\n%d %d\n255\n", w, h);
    for (int i = 0; i < w * h; i++) fwrite(px + i * 4, 1, 3, o);
    fclose(o);
    return 0;
}
