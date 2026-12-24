#!/usr/bin/env python3
"""اعمال برند و ظاهر خودت روی سورس v2rayNG (قبل از بیلد).

استفاده:  python3 customize.py <پوشه‌ی src> <فایل customize.json> [icon.png]
"""
import json
import os
import re
import sys

src = sys.argv[1]
cfg = json.load(open(sys.argv[2], encoding="utf-8"))
icon_path = sys.argv[3] if len(sys.argv) > 3 else None

APP = os.path.join(src, "V2rayNG", "app")
MAIN = os.path.join(APP, "src", "main")
RES = os.path.join(MAIN, "res")
JAVA = os.path.join(MAIN, "java", "com", "v2ray", "ang")


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(p, s):
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)


def sub1(pattern, repl, text, what, flags=0):
    new, n = re.subn(pattern, repl, text, count=1, flags=flags)
    if n != 1:
        raise SystemExit(f"❌ جای «{what}» تو سورس پیدا نشد؛ احتمالاً نسخه‌ی v2rayNG عوض شده.")
    return new


def hex6(c, key):
    c = (c or "").strip().lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", c):
        raise SystemExit(f"❌ رنگِ «{key}» باید مثل #F97910 باشه.")
    return c.upper()


def contrast(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (0, 2, 4))
    return "FFFFFFFF" if (0.299 * r + 0.587 * g + 0.114 * b) < 150 else "FF000000"


def lighten(hexc, amt=0.6):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (0, 2, 4))
    f = lambda v: int(v + (255 - v) * amt)
    return f"{f(r):02X}{f(g):02X}{f(b):02X}"


def mix(a, b, t):
    ra = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    rb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{int(x * (1 - t) + y * t):02X}" for x, y in zip(ra, rb))


def darken(hexc, amt=0.7):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (0, 2, 4))
    f = lambda v: int(v * (1 - amt))
    return f"{f(r):02X}{f(g):02X}{f(b):02X}"


name = cfg["app_name"].strip()
app_id = cfg["application_id"].strip()
ver = cfg["version_name"].strip()
if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)+", app_id):
    raise SystemExit("❌ application_id باید مثل com.myvpn.app باشه (انگلیسی، با نقطه).")
if not name or "<" in name or "&" in name or '"' in name:
    raise SystemExit("❌ app_name خالیه یا کاراکتر ممنوع داره.")
slug = re.sub(r"[^A-Za-z0-9]+", "", name) or "app"

# ---- 1) gradle: applicationId / versionName / versionCode / نام فایل خروجی
g = os.path.join(APP, "build.gradle.kts")
t = read(g)
t = sub1(r'applicationId = "com\.v2ray\.ang"', f'applicationId = "{app_id}"', t, "applicationId")
t = sub1(r'versionName = "[^"]*"', f'versionName = "{ver}"', t, "versionName")
vc = os.environ.get("VERSION_CODE")
if vc and vc.isdigit():
    t = sub1(r"versionCode = \d+", f"versionCode = {vc}", t, "versionCode")
t = sub1(r'"v2rayNG_\$\{versionName\}', f'"{slug}_${{versionName}}', t, "نام فایل APK")
write(g, t)

# ---- 2) هسته: چون applicationId عوض می‌شه، تشخیص Xray باید ثابت بشه
u = os.path.join(JAVA, "util", "Utils.kt")
t = read(u)
t = sub1(r'fun isXray\(\): Boolean = BuildConfig\.APPLICATION_ID\.startsWith\("com\.v2ray\.ang"\)',
         "fun isXray(): Boolean = true", t, "isXray")
write(u, t)

# ---- 3) اسم اپ تو همه‌ی زبان‌ها (آدرس‌های گیت‌هاب دست نمی‌خورن)
for d in sorted(os.listdir(RES)):
    if not d.startswith("values"):
        continue
    p = os.path.join(RES, d, "strings.xml")
    if not os.path.isfile(p):
        continue
    t = read(p)
    t = re.sub(r'(<string name="app_name"[^>]*>)[^<]*(</string>)', lambda m: m.group(1) + name + m.group(2), t)
    t = re.sub(r"(?<![/\w.-])v2rayNG(?![/\w.-])", name, t)
    write(p, t)

# ---- 4) رنگ‌های تم
th = os.path.join(JAVA, "ui", "mobile", "compose", "Theme.kt")
t = read(th)
accent = hex6(cfg.get("accent_color", "#F97910"), "accent_color")
prim = hex6(cfg.get("primary_color", "#111827"), "primary_color")
prim_dark = hex6(cfg["primary_dark_color"], "primary_dark_color") if cfg.get("primary_dark_color") else lighten(prim)
n_accent = len(re.findall(r"Color\(0xFFf97910\)", t))
t = re.sub(r"Color\(0xFFf97910\)", f"Color(0xFF{accent})", t)
a_on = contrast(accent)
t = sub1(r"(onSecondary = Color\(0x)FFFFFFFF(\))", rf"\g<1>{a_on}\2", t, "onSecondary (light)")
L, D = t.index("private val LightColor"), t.index("private val DarkColor")
light, dark = t[L:D], t[D:]
light = sub1(r"secondaryContainer = Color\(0xFFFFE8D6\)", f"secondaryContainer = Color(0xFF{lighten(accent, 0.8)})", light, "secondaryContainer (light)")
light = sub1(r"onSecondaryContainer = Color\(0xFF2B1700\)", f"onSecondaryContainer = Color(0xFF{darken(accent, 0.75)})", light, "onSecondaryContainer (light)")
dark = sub1(r"onSecondary = Color\(0xFF4E2600\)", f"onSecondary = Color(0x{contrast(accent)})", dark, "onSecondary (dark)")
dark = sub1(r"secondaryContainer = Color\(0xFF6F3800\)", f"secondaryContainer = Color(0xFF{darken(accent, 0.55)})", dark, "secondaryContainer (dark)")
dark = sub1(r"onSecondaryContainer = Color\(0xFFFFE8D6\)", f"onSecondaryContainer = Color(0xFF{lighten(accent, 0.8)})", dark, "onSecondaryContainer (dark)")
light = sub1(r"primary = Color\(0xFF000000\)", f"primary = Color(0xFF{prim})", light, "primary (light)")
light = sub1(r"onPrimary = Color\(0xFFFFFFFF\)", f"onPrimary = Color(0x{contrast(prim)})", light, "onPrimary (light)")
light = sub1(r"surfaceTint = Color\(0xFF000000\)", f"surfaceTint = Color(0xFF{prim})", light, "surfaceTint (light)")
dark = sub1(r"primary = Color\(0xFFC0C0C0\)", f"primary = Color(0xFF{prim_dark})", dark, "primary (dark)")
dark = sub1(r"onPrimary = Color\(0xFF303030\)", f"onPrimary = Color(0x{contrast(prim_dark)})", dark, "onPrimary (dark)")
dark = sub1(r"surfaceTint = Color\(0xFFC0C0C0\)", f"surfaceTint = Color(0xFF{prim_dark})", dark, "surfaceTint (dark)")
light = sub1(r"primaryContainer = Color\(0xFFE0E0E0\)", f"primaryContainer = Color(0xFF{lighten(prim, 0.85)})", light, "primaryContainer (light)")
light = sub1(r"onPrimaryContainer = Color\(0xFF000000\)", f"onPrimaryContainer = Color(0xFF{darken(prim, 0.8)})", light, "onPrimaryContainer (light)")
dark = sub1(r"primaryContainer = Color\(0xFF474747\)", f"primaryContainer = Color(0xFF{darken(prim_dark, 0.65)})", dark, "primaryContainer (dark)")
dark = sub1(r"onPrimaryContainer = Color\(0xFFE0E0E0\)", f"onPrimaryContainer = Color(0xFF{lighten(prim_dark, 0.7)})", dark, "onPrimaryContainer (dark)")
dark_bg = hex6(cfg["dark_background"], "dark_background") if cfg.get("dark_background") else None
if dark_bg:
    W, K = "FFFFFF", "000000"
    for key, old_hex, new_hex in (
        ("background", "1C1B1F", dark_bg),
        ("surface", "1C1B1F", dark_bg),
        ("surfaceContainerLowest", "0F0F12", mix(dark_bg, K, 0.35)),
        ("surfaceContainerLow", "1A191D", mix(dark_bg, W, 0.03)),
        ("surfaceContainer", "1E1D21", mix(dark_bg, W, 0.06)),
        ("surfaceContainerHigh", "282729", mix(dark_bg, W, 0.10)),
        ("surfaceContainerHighest", "333234", mix(dark_bg, W, 0.14)),
        ("surfaceVariant", "49454F", mix(dark_bg, W, 0.20)),
        ("outlineVariant", "49454F", mix(dark_bg, W, 0.22)),
    ):
        dark = sub1(rf"(?<![A-Za-z]){key} = Color\(0xFF{old_hex}\)", f"{key} = Color(0xFF{new_hex})", dark, f"{key} (dark)")
    wp = os.path.join(RES, "values", "themes.xml")
    write(wp, sub1(r"#FF1C1B1F", f"#FF{dark_bg}", read(wp), "window_background_dark"))
write(th, t[:L] + light + dark)

# ---- 4b) پیش‌فرض تم (روشن/تیره/سیستم) و رنگ داینامیک (رنگ‌های اندروید ۱۲ که رنگ خودت رو می‌پوشونه)
mode = {"system": "0", "light": "1", "dark": "2"}.get(str(cfg.get("default_theme", "system")).lower())
if mode is None:
    raise SystemExit("❌ default_theme باید یکی از system / light / dark باشه.")
dyn = "true" if cfg.get("dynamic_color", False) else "false"
n_mode = n_dyn = 0
for rel in ("ui/mobile/compose/Theme.kt", "ui/mobile/SettingsActivity.kt", "ui/tv/settings/TvSettingsForm.kt"):
    fp = os.path.join(JAVA, *rel.split("/"))
    lines = read(fp).split("\n")
    for i, ln in enumerate(lines):
        if "PREF_UI_MODE_NIGHT" in ln and '"0"' in ln and "encodeSettings" not in ln:
            lines[i] = ln.replace('"0"', f'"{mode}"')
            n_mode += 1
        if "PREF_DYNAMIC_COLOR, true" in ln:
            lines[i] = ln.replace("PREF_DYNAMIC_COLOR, true", f"PREF_DYNAMIC_COLOR, {dyn}")
            n_dyn += 1
    write(fp, "\n".join(lines))
if n_mode < 4 or n_dyn < 4:
    raise SystemExit(f"❌ پیش‌فرض تم/رنگ داینامیک کامل جایگزین نشد ({n_mode}/{n_dyn})؛ نسخه‌ی v2rayNG عوض شده.")

# ---- 4c) چک آپدیت و لینک «سورس» به ریپوی خودت اشاره کنه (آپدیت = ساخت Release جدید تو همون ریپو)
repo = (cfg.get("github_repo") or "").strip()
if repo:
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise SystemExit("❌ github_repo باید مثل username/myvpn باشه.")
    ac = os.path.join(JAVA, "AppConfig.kt")
    t = read(ac)
    t = sub1(r'(const val APP_URL = "\$GITHUB_URL/)2dust/v2rayNG(")', rf"\g<1>{repo}\2", t, "APP_URL")
    t = sub1(r'(const val APP_API_URL = "https://api\.github\.com/repos/)2dust/v2rayNG(/releases")', rf"\g<1>{repo}\2", t, "APP_API_URL")
    t = sub1(r'const val APP_WIKI_MODE = "\$APP_URL/wiki/Mode"', 'const val APP_WIKI_MODE = "https://github.com/2dust/v2rayNG/wiki/Mode"', t, "APP_WIKI_MODE")
    write(ac, t)

# ---- 5) رنگ پس‌زمینه‌ی آیکن
bg = hex6(cfg.get("launcher_background", "#FFFFFF"), "launcher_background")
p = os.path.join(RES, "values", "ic_launcher_background.xml")
write(p, re.sub(r"#[0-9A-Fa-f]{6,8}", f"#{bg}", read(p)))

# ---- 6) آیکن (اختیاری): icon.png مربعی، ترجیحاً ۱۰۲۴×۱۰۲۴
icons = 0
if icon_path and os.path.isfile(icon_path):
    from PIL import Image, ImageDraw

    im = Image.open(icon_path).convert("RGBA")
    side = min(im.size)
    im = im.crop(((im.width - side) // 2, (im.height - side) // 2, (im.width + side) // 2, (im.height + side) // 2))
    bg_rgb = tuple(int(bg[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    for d in sorted(os.listdir(RES)):
        if not d.startswith("mipmap-") or d.endswith("v26"):
            continue
        for fname in ("ic_launcher.png", "ic_launcher_round.png", "ic_launcher_foreground.png"):
            fp = os.path.join(RES, d, fname)
            if not os.path.isfile(fp):
                continue
            size = Image.open(fp).size[0]
            if fname == "ic_launcher_foreground.png":
                # فورگراند آداپتیو: آیکن تو ۶۶٪ وسط (ناحیه‌ی امن)
                out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
                inner = im.resize((int(size * 0.66),) * 2, Image.LANCZOS)
                out.paste(inner, ((size - inner.width) // 2,) * 2, inner)
            else:
                out = Image.new("RGBA", (size, size), bg_rgb)
                inner = im.resize((int(size * 0.8),) * 2, Image.LANCZOS)
                out.paste(inner, ((size - inner.width) // 2,) * 2, inner)
                if fname == "ic_launcher_round.png":
                    mask = Image.new("L", (size, size), 0)
                    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
                    out.putalpha(mask)
            out.save(fp)
            icons += 1

print(f"✅ اسم: {name} | شناسه: {app_id} | نسخه: {ver}")
print(f"✅ رنگ‌ها: اصلی #{prim} (تیره #{prim_dark})، تاکید #{accent} ({n_accent} جا)")
print(f"✅ تم پیش‌فرض: {cfg.get('default_theme', 'system')} | پس‌زمینه‌ی تیره: {'#' + dark_bg if dark_bg else 'پیش‌فرض'} | رنگ داینامیک: {dyn}")
print(f"✅ آپدیت از: {repo or 'v2rayNG اصلی (github_repo خالیه)'}")
print(f"✅ آیکن: {icons} فایل ساخته شد" if icons else "ℹ️ icon.png نبود؛ آیکن پیش‌فرض می‌مونه")
