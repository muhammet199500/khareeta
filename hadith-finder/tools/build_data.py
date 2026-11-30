#!/usr/bin/env python3
"""يحوّل ملفَّي HadeethEnc الرسميين (CSV) إلى ملفات بيانات منفصلة لكل لغة + manifest.json.

لا يعدّل أي نص: ينقله كما ورد، ويحفظ ترويسة المصدر كاملة ورقم الإصدار ورابط التحديث وحقل link لكل حديث.
المخرجات حتمية (لا تواريخ ولا ترتيب عشوائي): إعادة التشغيل على الملفات نفسها تعطي البصمة نفسها.

    python3 hadith-finder/tools/build_data.py --ar PATH/ar.csv --tr PATH/tr.csv --out DIR
"""
import argparse
import json
import os
import platform
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hadeeth_source as hs  # noqa: E402


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def build_lang(lang, path):
    src = hs.read_source(path, lang)
    info = src["info"]
    cols = hs.IMPORT_COLUMNS[lang]
    docs = [{c: r[c] for c in cols} for r in src["rows"]]
    meta = {
        "lang": lang, "version": info["version"], "updated": info["updated"], "updated_time": info["updated_time"],
        "source": info["source"], "check_url": info["check_url"], "count": len(docs),
        "header": src["header"],  # الترويسة كما وردت حرفيًا (شرط HadeethEnc: لا تُحذف)
        "fields": cols, "not_imported": hs.NOT_IMPORTED[lang],
    }
    return {"meta": meta, "docs": docs}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ar", required=True, help="مسار ar.csv الأصلي")
    ap.add_argument("--tr", required=True, help="مسار tr.csv الأصلي")
    ap.add_argument("--out", required=True, help="مجلد المخرجات")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    manifest = {"schema": 1, "files": {}, "generator": {"script": "hadith-finder/tools/build_data.py", "python": platform.python_version()}}
    for lang, path in (("ar", a.ar), ("tr", a.tr)):
        data = build_lang(lang, path)
        name = "hadith-%s.v%s.json" % (lang, data["meta"]["version"])
        text = dumps(data)
        with open(os.path.join(a.out, name), "w", encoding="utf-8", newline="") as f:
            f.write(text)
        out_path = os.path.join(a.out, name)
        manifest["files"][lang] = {
            "file": name, "version": data["meta"]["version"], "updated": data["meta"]["updated"], "count": data["meta"]["count"],
            "source": data["meta"]["source"], "check_url": data["meta"]["check_url"],
            "sha256": hs.sha256_file(out_path), "bytes": os.path.getsize(out_path),
            "source_sha256": hs.sha256_file(path),
        }
    with open(os.path.join(a.out, "manifest.json"), "w", encoding="utf-8", newline="") as f:
        f.write(dumps(manifest))
    for lang in hs.LANGS:
        m = manifest["files"][lang]
        print("%s v%s (%s): %d حديثًا → %s" % (lang, m["version"], m["updated"], m["count"], m["file"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
