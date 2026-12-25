#!/usr/bin/env python3
"""آماده‌سازی سورس OpenVPN for Android برای ساخت به‌شکل کتابخونه‌ی AAR (بدون UI).

استفاده:  python3 ovpn_prepare.py <پوشه‌ی ics-openvpn>
متغیر محیطی NDK_VERSION: نسخه‌ی NDK نصب‌شده روی ران‌نر.
"""
import os
import re
import sys

root = sys.argv[1]
ndk = os.environ.get("NDK_VERSION", "").strip()
path = os.path.join(root, "main", "build.gradle.kts")
s = open(path, encoding="utf-8").read()


def cut_block(text, header_regex, what):
    """بلوکی که با header_regex شروع می‌شه (تا آکولاد بسته‌ی متناظرش) رو حذف می‌کنه."""
    m = re.search(header_regex, text)
    if not m:
        raise SystemExit(f"❌ بلوک «{what}» تو build.gradle.kts پیدا نشد؛ نسخه‌ی OpenVPN for Android عوض شده.")
    i = text.index("{", m.start())
    depth = 0
    for j in range(i, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                end = j + 1
                while end < len(text) and text[end] in " \t":
                    end += 1
                if end < len(text) and text[end] == "\n":
                    end += 1
                return text[:m.start()] + text[end:]
    raise SystemExit(f"❌ آکولاد بلوک «{what}» بسته نشد.")


def sub1(pattern, repl, text, what):
    new, n = re.subn(pattern, repl, text, count=1)
    if n != 1:
        raise SystemExit(f"❌ «{what}» تو build.gradle.kts پیدا نشد؛ نسخه‌ی OpenVPN for Android عوض شده.")
    return new


# 1) اپلیکیشن -> کتابخونه
s = sub1(r"alias\(libs\.plugins\.android\.application\)", 'id("com.android.library")', s, "plugin")
# 2) چیزهایی که فقط به درد اپ می‌خورن
s = sub1(r"\n\s*versionCode = \d+", "", s, "versionCode")
s = sub1(r'\n\s*versionName = "[^"]*"', "", s, "versionName")
s = sub1(r'\n\s*versionNameSuffix = "[^"]*"', "", s, "versionNameSuffix")
s = cut_block(s, r"\n\s*androidResources\s*\{", "androidResources")
s = cut_block(s, r"\n\s*signingConfigs\s*\{", "signingConfigs")
s = cut_block(s, r"\n\s*splits\s*\{", "splits")
s = cut_block(s, r"\n\s*bundle\s*\{", "bundle")
# 3) buildTypes: بدون امضا
s = cut_block(s, r"\n\s*buildTypes\s*\{", "buildTypes")
s = sub1(r"\n(\s*)testBuildType = obtainTestBuildType\(\)", r'\n\1buildTypes {\n\1    getByName("release") {}\n\1    getByName("debug") {}\n\1}\n\n\1testBuildType = obtainTestBuildType()', s, "testBuildType")
# 4) نسخه‌ی NDK = همونی که رو ران‌نر نصب شده
if ndk:
    s = sub1(r'ndkVersion = "[^"]*"', f'ndkVersion = "{ndk}"', s, "ndkVersion")

if s.count("{") != s.count("}"):
    raise SystemExit("❌ بعد از ویرایش، آکولادهای build.gradle.kts متوازن نیستن.")
open(path, "w", encoding="utf-8").write(s)
print("✅ ics-openvpn آماده‌ی ساخت AAR شد" + (f" (NDK {ndk})" if ndk else ""))
