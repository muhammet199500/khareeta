#!/usr/bin/env python3
"""يتحقق أن ملفات البيانات الناتجة تطابق ملفَّي HadeethEnc الأصليين. يفشل (رمز خروج 1) عند أي خلل.

مستقلة عمدًا عن أداة البناء: لا تستورد منها شيئًا وتعيد قراءة CSV بطريقتها (DictReader)، وتجمع كل الأخطاء لا أولها فقط.
تفحص: الترويسة محفوظة حرفيًا وفيها عبارة عدم الحذف ورابط التحديث، الإصدار والتاريخ، الأعداد، عدم التكرار، السجلات
المفقودة والزائدة، تطابق كل حقل مستورد حرفيًا، حقل link لكل حديث ومطابقته للمصدر وللنمط الرسمي، المفاتيح الزائدة،
وسلامة manifest.json (البصمات والأسماء). لا تقارن word_meanings وbenefits لأنها غير مستوردة عن قصد (القرار D3).

    python3 hadith-finder/tools/verify_source.py --ar ar.csv --tr tr.csv --data DIR [--report out.json]
"""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys

csv.field_size_limit(10 ** 8)
DONT_REMOVE = "PLEASE DON'T REMOVE THIS IMPORTANT INFORMATION!"
IMPORT = {
    "ar": ["id", "title", "hadith_text", "explanation", "grade", "takhrij", "link"],
    "tr": ["id", "title", "hadith_text", "explanation", "grade", "takhrij", "link", "hadith_text_ar"],
}
# حقول ملف التفاصيل (الفوائد ومعاني الكلمات): تُقارن حرفيًا كذلك، ولا يُقبل سجل ليس في المصدر
EXTRA = {"ar": ["word_meanings", "benefits"], "tr": ["benefits"]}
EXPECTED_GRADE = re.compile(r"صحيح|حسن|sahih|sahîh|hasen|hasan", re.I)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        text = f.read()
    rd = csv.reader(io.StringIO(text, newline=""))
    header = next(rd)[0]
    names = next(rd)
    return header, names, list(rd)


def verify_lang(lang, csv_path, data_dir, manifest, errors, warnings, stats):
    def err(msg):
        errors.append("[%s] %s" % (lang, msg))

    try:
        header, names, recs = read_csv(csv_path)
    except Exception as e:  # noqa: BLE001
        err("تعذّرت قراءة المصدر: %s" % e)
        return None
    # --- المصدر نفسه
    for col in IMPORT[lang]:
        if col not in names:
            err("عمود مطلوب غير موجود في المصدر: " + col)
    if any(c not in names for c in IMPORT[lang]):
        return None
    bad = [i + 3 for i, r in enumerate(recs) if len(r) != len(names)]
    if bad:
        err("سجلات بعدد أعمدة خاطئ في المصدر: %s" % bad[:10])
    src_rows = [dict(zip(names, r)) for r in recs if len(r) == len(names)]
    ids = [r["id"] for r in src_rows]
    if any(not re.fullmatch(r"\d+", i) for i in ids):
        err("معرّف غير رقمي في المصدر")
    dup_src = sorted({i for i in ids if ids.count(i) > 1}) if len(ids) < 20000 else []
    if dup_src:
        err("معرّف مكرر في المصدر: %s" % dup_src[:10])
    m_ver = re.search(r"Last update:\s*(\d{4}-\d{2}-\d{2})(?: \d{2}:\d{2}:\d{2})?\s*\(v(\d+(?:\.\d+)*)\)", header)
    m_chk = re.search(r"Check for updates:\s*(\S+)", header)
    if not m_ver or not m_chk:
        err("ترويسة المصدر لا تُظهر الإصدار أو رابط التحديث")
    if DONT_REMOVE not in header:
        err("ترويسة المصدر الأصلية لا تحوي عبارة عدم الحذف (تحقق من الملف الأصلي)")

    # --- ملف البيانات الناتج
    entry = manifest.get("files", {}).get(lang) if manifest else None
    if not entry:
        err("manifest.json لا يذكر هذه اللغة")
        return None
    path = os.path.join(data_dir, entry["file"])
    if not os.path.exists(path):
        err("ملف البيانات غير موجود: " + entry["file"])
        return None
    with open(path, encoding="utf-8") as f:
        out = json.load(f)
    meta, docs = out.get("meta", {}), out.get("docs", [])
    # الترويسة والإصدار
    if meta.get("header") != header:
        err("الترويسة في ملف البيانات لا تطابق ترويسة المصدر حرفيًا (محذوفة أو معدَّلة)")
    elif DONT_REMOVE not in meta.get("header", ""):
        err("عبارة عدم الحذف مفقودة من الترويسة المحفوظة")
    if m_ver:
        if meta.get("version") != m_ver.group(2) or meta.get("updated") != m_ver.group(1):
            err("الإصدار أو التاريخ في البيانات لا يطابق الترويسة")
        if entry.get("file") != "hadith-%s.v%s.json" % (lang, m_ver.group(2)):
            err("اسم الملف لا يحمل رقم إصدار المصدر")
    if m_chk and meta.get("check_url") != m_chk.group(1):
        err("رابط التحديث المحفوظ لا يطابق المصدر")
    if m_ver and m_chk and m_chk.group(1) != "https://hadeethenc.com/en/check/%s/v%s" % (lang, m_ver.group(2)):
        warnings.append("[%s] رابط التحديث في المصدر بنمط غير المعتاد" % lang)
    # الأعداد والمعرّفات
    out_ids = [d.get("id") for d in docs]
    if meta.get("count") != len(docs):
        err("العدد المعلن %s لا يساوي عدد السجلات %d" % (meta.get("count"), len(docs)))
    if len(docs) != len(src_rows):
        err("عدد السجلات %d لا يطابق المصدر %d" % (len(docs), len(src_rows)))
    dups = sorted({i for i in out_ids if out_ids.count(i) > 1}) if len(out_ids) < 20000 else []
    if dups:
        err("معرّف مكرر في الناتج: %s" % dups[:10])
    missing, extra = set(ids) - set(out_ids), set(out_ids) - set(ids)
    if missing:
        err("سجلات مفقودة من الناتج (%d): %s" % (len(missing), sorted(missing)[:10]))
    if extra:
        err("سجلات زائدة ليست في المصدر (%d): %s" % (len(extra), sorted(extra)[:10]))
    if out_ids != ids and not (missing or extra or dups):
        err("ترتيب السجلات يختلف عن المصدر")
    # الحقول
    by = {d.get("id"): d for d in docs}
    n_cmp = diffs = 0
    for r in src_rows:
        d = by.get(r["id"])
        if d is None:
            continue
        if set(d.keys()) != set(IMPORT[lang]):
            err("مفاتيح غير متوقعة أو ناقصة في الحديث %s: %s" % (r["id"], sorted(set(d.keys()) ^ set(IMPORT[lang]))))
        for c in IMPORT[lang]:
            n_cmp += 1
            if not isinstance(d.get(c), str) or d.get(c) != r[c]:
                diffs += 1
                if diffs <= 20:
                    err("فرق في الحقل %s للحديث %s" % (c, r["id"]))
        want = "https://hadeethenc.com/%s/browse/hadith/%s" % (lang, r["id"])
        if r["link"] != want:
            warnings.append("[%s] رابط المصدر نفسه بنمط غير الرسمي للحديث %s" % (lang, r["id"]))
        if not EXPECTED_GRADE.search(r["grade"]):
            warnings.append("[%s] درجة غير متوقعة للحديث %s" % (lang, r["id"]))
    if diffs > 20:
        err("... و%d فرقًا إضافيًا في الحقول" % (diffs - 20))
    stats[lang] = {"records": len(docs), "fields_compared": n_cmp, "field_diffs": diffs, "version": meta.get("version")}
    # manifest
    if entry.get("sha256") != sha256(path) or entry.get("bytes") != os.path.getsize(path):
        err("بصمة ملف البيانات في manifest.json لا تطابق الملف")
    if entry.get("source_sha256") != sha256(csv_path):
        err("بصمة ملف المصدر في manifest.json لا تطابق ملف CSV المعطى")
    if entry.get("count") != len(docs):
        err("العدد في manifest.json لا يطابق")
    # ---- ملف التفاصيل: الفوائد ومعاني الكلمات (يُحمَّل عند الحاجة)
    mname = entry.get("more_file")
    if not mname:
        err("manifest.json لا يذكر ملف التفاصيل")
    else:
        mpath = os.path.join(data_dir, mname)
        if mname != "hadith-%s-more.v%s.json" % (lang, meta.get("version")):
            err("اسم ملف التفاصيل لا يحمل رقم إصدار المصدر")
        if not os.path.exists(mpath):
            err("ملف التفاصيل غير موجود: " + mname)
        else:
            with open(mpath, encoding="utf-8") as f:
                mo = json.load(f)
            mmeta, mdocs = mo.get("meta", {}), mo.get("docs", [])
            if mmeta.get("header") != header:
                err("ترويسة المصدر مفقودة أو معدَّلة في ملف التفاصيل")
            if mmeta.get("version") != meta.get("version"):
                err("إصدار ملف التفاصيل لا يطابق الملف الأساسي")
            if mmeta.get("fields") != EXTRA[lang]:
                err("حقول ملف التفاصيل غير متوقعة: %s" % mmeta.get("fields"))
            if mmeta.get("count") != len(mdocs):
                err("العدد المعلن في ملف التفاصيل لا يساوي عدد سجلاته")
            msrc = {r["id"]: r for r in src_rows}
            mseen, mdiff = set(), 0
            for d in mdocs:
                i = d.get("id")
                if i in mseen:
                    err("معرّف مكرر في ملف التفاصيل: %s" % i)
                mseen.add(i)
                r = msrc.get(i)
                if r is None:
                    err("سجل في ملف التفاصيل ليس في المصدر: %s" % i)
                    continue
                if set(d.keys()) - {"id"} - set(EXTRA[lang]):
                    err("مفاتيح غير متوقعة في تفاصيل الحديث %s" % i)
                for c in EXTRA[lang]:
                    if c in d:
                        n_cmp += 1
                        if d[c] != r[c]:
                            mdiff += 1
                            if mdiff <= 10:
                                err("فرق في الحقل %s (تفاصيل) للحديث %s" % (c, i))
                    elif (r.get(c) or "").strip():
                        err("حقل %s موجود في المصدر ومفقود من تفاصيل الحديث %s" % (c, i))
            # كل سجل له نص فعلي في المصدر يجب أن يكون في ملف التفاصيل
            for c in EXTRA[lang]:
                src_n = sum(1 for r in src_rows if (r.get(c) or "").strip())
                out_n = sum(1 for d in mdocs if d.get(c))
                if src_n != out_n:
                    err("عدد سجلات %s في التفاصيل %d لا يساوي ما في المصدر %d" % (c, out_n, src_n))
                if (mmeta.get("non_empty") or {}).get(c) != out_n:
                    err("العدد المعلن لحقل %s في ملف التفاصيل لا يطابق" % c)
            if entry.get("more_sha256") != sha256(mpath) or entry.get("more_bytes") != os.path.getsize(mpath):
                err("بصمة ملف التفاصيل في manifest.json لا تطابق الملف")
            if entry.get("more_count") != len(mdocs):
                err("عدد سجلات التفاصيل في manifest.json لا يطابق")
            stats.setdefault(lang, {})["more_records"] = len(mdocs)
    stats.setdefault(lang, {})["fields_compared"] = n_cmp
    return {"ids": set(ids), "hadith_text": {r["id"]: r["hadith_text"] for r in src_rows}, "by": by}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ar", required=True)
    ap.add_argument("--tr", required=True)
    ap.add_argument("--data", required=True, help="مجلد المخرجات (فيه manifest.json)")
    ap.add_argument("--report", help="مسار تقرير JSON اختياري")
    ap.add_argument("--strict-grades", action="store_true", help="اعتبر الدرجة غير المتوقعة خطأً لا تحذيرًا")
    a = ap.parse_args(argv)
    errors, warnings, stats = [], [], {}
    try:
        with open(os.path.join(a.data, "manifest.json"), encoding="utf-8") as f:
            manifest = json.load(f)
    except Exception as e:  # noqa: BLE001
        manifest = None
        errors.append("تعذّرت قراءة manifest.json: %s" % e)
    ar = verify_lang("ar", a.ar, a.data, manifest, errors, warnings, stats) if manifest else None
    tr = verify_lang("tr", a.tr, a.data, manifest, errors, warnings, stats) if manifest else None
    if ar and tr:
        if not tr["ids"] <= ar["ids"]:
            errors.append("[tr] أحاديث تركية ليست في العربية: %s" % sorted(tr["ids"] - ar["ids"])[:10])
        for i, d in tr["by"].items():  # النص العربي المرافق في التركي يطابق العربي الرسمي
            if i in ar["hadith_text"] and d.get("hadith_text_ar") != ar["hadith_text"][i]:
                errors.append("[tr] النص العربي المرافق للحديث %s لا يطابق الملف العربي" % i)
                break
    if a.strict_grades:
        g = [w for w in warnings if "درجة غير متوقعة" in w]
        errors.extend(g)
    rep = {"ok": not errors, "errors": errors, "warnings": warnings[:50], "warnings_total": len(warnings), "stats": stats}
    if a.report:
        with open(a.report, "w", encoding="utf-8") as f:
            json.dump(rep, f, ensure_ascii=False, indent=1)
    for e in errors:
        print("فشل:", e)
    for w in warnings[:5]:
        print("تحذير:", w)
    if warnings[5:]:
        print("تحذيرات أخرى: %d" % (len(warnings) - 5))
    for lang, s in stats.items():
        print("%s: %d سجلًا، %d حقلًا قورن، %d فرقًا" % (lang, s["records"], s["fields_compared"], s["field_diffs"]))
    print("النتيجة:", "نجح" if rep["ok"] else "فشل (%d خطأ)" % len(errors))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
