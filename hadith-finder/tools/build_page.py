#!/usr/bin/env python3
"""يركّب صفحة الباحث (ملف HTML واحد فيه الخطوط والشعار ونواة البحث والمحرك) ويجهّز مجلد اختبار يحوي الصفحة وملفات البيانات.
لا مسارات مطلقة: كل شيء بوسائط، والافتراضي نسبي إلى جذر المستودع.
  python3 -I build_page.py --data-dir D --out-dir O [--repo-root R] [--no-copy-data]
مجلد المخرجات (O) للاختبار المحلي فقط؛ ملفات HadeethEnc فيه لا تُرفع إلى المستودع العام.
"""
import argparse, base64, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "src")
WANT = ["reem-kufi-arabic-wght", "reem-kufi-latin-wght", "ibm-plex-sans-arabic-arabic-400", "ibm-plex-sans-arabic-arabic-600", "ibm-plex-sans-arabic-arabic-700",
        "ibm-plex-sans-arabic-latin-400", "ibm-plex-sans-arabic-latin-600", "ibm-plex-sans-arabic-latin-700", "noto-naskh-arabic-arabic-wght", "noto-naskh-arabic-latin-wght",
        "amiri-arabic-400", "amiri-latin-400", "eb-garamond-latin-wght", "eb-garamond-latin-ext-wght", "source-sans-3-latin-wght", "source-sans-3-latin-ext-wght"]


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def fonts_css(root):
    base = os.path.join(root, "docs", "assets")
    out = ""
    for rule in re.findall(r"@font-face\s*\{[^}]*\}", read(os.path.join(base, "fonts.css"))):
        m = re.search(r"url\(fonts/([^)]+?)\.woff2\)", rule)
        if not m or not any(m.group(1).startswith(w) for w in WANT):
            continue
        with open(os.path.join(base, "fonts", m.group(1) + ".woff2"), "rb") as f:
            out += rule.replace(m.group(0), "url(data:font/woff2;base64,%s)" % base64.b64encode(f.read()).decode()) + "\n"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--repo-root", default=os.path.abspath(os.path.join(HERE, "..", "..")))
    ap.add_argument("--no-copy-data", action="store_true")
    a = ap.parse_args()

    man = json.load(open(os.path.join(a.data_dir, "manifest.json"), encoding="utf-8"))
    for k in ("ar", "tr"):
        f = man["files"][k]
        assert re.fullmatch(r"\d+(\.\d+)*", f["version"]) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", f["updated"]), "صيغة إصدار/تاريخ غير متوقعة"
        assert re.fullmatch(r"https://hadeethenc\.com/[a-z/.0-9v-]+", f["check_url"]), "رابط التحديثات غير متوقع"
    core, engine = read(os.path.join(SRC, "core.js")), read(os.path.join(SRC, "engine.js"))
    for name, t in (("core", core), ("engine", engine)):
        assert "</script" not in t.lower(), name + " يحوي </script"
    with open(os.path.join(a.repo_root, "docs", "media", "logo.webp"), "rb") as f:
        logo = "data:image/webp;base64," + base64.b64encode(f.read()).decode()
    html = read(os.path.join(SRC, "page.html.tmpl"))
    html = html.replace("{{FONTS}}", fonts_css(a.repo_root)).replace("{{LOGO}}", logo).replace("{{CORE}}", core).replace("{{ENGINE}}", engine)
    assert "{{" not in html, "بقيت علامة غير مستبدلة"
    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    if not a.no_copy_data:
        for name in ["manifest.json", man["files"]["ar"]["file"], man["files"]["tr"]["file"]]:
            shutil.copy2(os.path.join(a.data_dir, name), os.path.join(a.out_dir, name))
    print(json.dumps({"page_bytes": len(html.encode()), "out": os.path.abspath(a.out_dir)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
