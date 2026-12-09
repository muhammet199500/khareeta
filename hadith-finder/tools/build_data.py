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
    cols, ext = hs.IMPORT_COLUMNS[lang], hs.EXTRA_COLUMNS[lang]
    docs = [{c: r[c] for c in cols} for r in src["rows"]]
    # ملف التفاصيل: لا يُدرج فيه سجل إلا إن كان فيه نص فعلي في أحد حقوله (لا حقول فارغة ولا تخمين)
    more = []
    for r in src["rows"]:
        row = {"id": r["id"]}
        for c in ext:
            if (r.get(c) or "").strip():
                row[c] = r[c]
        if len(row) > 1:
            more.append(row)
    meta = {
        "lang": lang, "version": info["version"], "updated": info["updated"], "updated_time": info["updated_time"],
        "source": info["source"], "check_url": info["check_url"], "count": len(docs),
        "header": src["header"],  # الترويسة كما وردت حرفيًا (شرط HadeethEnc: لا تُحذف)
        "fields": cols, "not_imported": hs.NOT_IMPORTED[lang],
    }
    more_meta = {
        "lang": lang, "version": info["version"], "updated": info["updated"], "source": info["source"],
        "count": len(more), "of": len(docs), "fields": ext, "header": src["header"],
        "non_empty": {c: sum(1 for r in more if r.get(c)) for c in ext},
    }
    return {"meta": meta, "docs": docs}, {"meta": more_meta, "docs": more}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ar", required=True, help="مسار ar.csv الأصلي")
    ap.add_argument("--tr", required=True, help="مسار tr.csv الأصلي")
    ap.add_argument("--out", required=True, help="مجلد المخرجات")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    manifest = {"schema": 1, "files": {}, "generator": {"script": "hadith-finder/tools/build_data.py", "python": platform.python_version()}}
    for lang, path in (("ar", a.ar), ("tr", a.tr)):
        data, more = build_lang(lang, path)
        name = "hadith-%s.v%s.json" % (lang, data["meta"]["version"])
        mname = "hadith-%s-more.v%s.json" % (lang, data["meta"]["version"])
        for nm, obj in ((name, data), (mname, more)):
            with open(os.path.join(a.out, nm), "w", encoding="utf-8", newline="") as f:
                f.write(dumps(obj))
        out_path = os.path.join(a.out, name)
        mout_path = os.path.join(a.out, mname)
        manifest["files"][lang] = {
            "file": name, "version": data["meta"]["version"], "updated": data["meta"]["updated"], "count": data["meta"]["count"],
            "source": data["meta"]["source"], "check_url": data["meta"]["check_url"],
            "sha256": hs.sha256_file(out_path), "bytes": os.path.getsize(out_path),
            "source_sha256": hs.sha256_file(path),
            "more_file": mname, "more_count": more["meta"]["count"], "more_fields": more["meta"]["fields"],
            "more_non_empty": more["meta"]["non_empty"],
            "more_sha256": hs.sha256_file(mout_path), "more_bytes": os.path.getsize(mout_path),
        }
    # ملف التصنيفات يولّده build_cats.py؛ يبقى مسجَّلًا ما دام موجودًا (ويُعاد توليده بعد تحديث البيانات)
    try:
        old = json.load(open(os.path.join(a.out, "manifest.json"), encoding="utf-8")).get("cats")
    except (OSError, ValueError):
        old = None
    if isinstance(old, dict) and old.get("file") and os.path.isfile(os.path.join(a.out, old["file"])):
        manifest["cats"] = old
    with open(os.path.join(a.out, "manifest.json"), "w", encoding="utf-8", newline="") as f:
        f.write(dumps(manifest))
    for lang in hs.LANGS:
        m = manifest["files"][lang]
        print("%s v%s (%s): %d حديثًا → %s (%.1f ميجابايت)" % (lang, m["version"], m["updated"], m["count"], m["file"], m["bytes"] / 1048576.0))
        print("    تفاصيل: %d سجلًا، %s → %s (%.1f ميجابايت)"
              % (m["more_count"], ", ".join("%s %d" % (k, v) for k, v in m["more_non_empty"].items()), m["more_file"], m["more_bytes"] / 1048576.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
