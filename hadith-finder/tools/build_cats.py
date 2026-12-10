"""يحوّل تصنيفات HadeethEnc الأصلية إلى ملف التصفح في hadith-finder/data، ويسجّله في manifest.json.

المدخل: ملف JSON جُلب من واجهة المصدر الرسمية (https://hadeethenc.com/api/v1):
  {"source", "fetched_at", "ar": {"cats": [...], "lists": {cat_id: [hadith_id, ...]}, "errs": []}, "tr": {...}}
  - cats كما أعادتها categories/list (id, title, hadeeths_count, parent_id).
  - lists كما أعادتها hadeeths/list لكل تصنيف (المعرّفات بترتيب المصدر، وتشمل أحاديث الأبواب الفرعية).

لا يُعدَّل عنوان تصنيف ولا ترتيب. يُحذف من كل قائمة ما ليس في بياناتنا (إصدار CSV المستورد)،
ويُحذف التصنيف الذي لا يبقى فيه حديث. ويتوقف إن كان في المدخل خطأ جلب أو بنية غير متوقعة.

الاستعمال:
  python3 hadith-finder/tools/build_cats.py --src hadeethenc-categories.json --data hadith-finder/data
"""
import argparse
import hashlib
import json
import os
import re
import sys

LANGS = ("ar", "tr")
ID = re.compile(r"^[0-9]{1,7}$")
CID = re.compile(r"^[0-9]{1,6}$")


def fail(msg):
    sys.exit("build_cats: " + msg)


def dumps(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def build_lang(src, our_ids, lang):
    part = src.get(lang)
    if not isinstance(part, dict):
        fail(f"لا توجد بيانات للغة {lang}")
    if part.get("errs"):
        fail(f"في الجلب أخطاء لتصنيفات {lang}: {part['errs']}")
    cats, lists = part.get("cats"), part.get("lists")
    if not isinstance(cats, list) or not isinstance(lists, dict):
        fail(f"بنية غير متوقعة في {lang}")
    ids = set()
    for c in cats:
        cid, pid, title = str(c.get("id", "")), c.get("parent_id"), c.get("title")
        if not CID.match(cid) or not isinstance(title, str) or not title.strip():
            fail(f"تصنيف غير صالح في {lang}: {c!r}")
        if pid is not None and not CID.match(str(pid)):
            fail(f"أصل غير صالح للتصنيف {cid} في {lang}")
        if cid in ids:
            fail(f"تصنيف مكرر {cid} في {lang}")
        ids.add(cid)
        if cid not in lists:
            fail(f"لا قائمة أحاديث للتصنيف {cid} في {lang}")
    for c in cats:
        if c.get("parent_id") is not None and str(c["parent_id"]) not in ids:
            fail(f"أصل التصنيف {c['id']} غير موجود في {lang}")

    out_lists, kept, dropped_ids = {}, [], 0
    for c in cats:
        cid = str(c["id"])
        raw = lists[cid]
        if not isinstance(raw, list) or not all(isinstance(x, str) and ID.match(x) for x in raw):
            fail(f"قائمة غير صالحة للتصنيف {cid} في {lang}")
        seen, li = set(), []
        for x in raw:
            if x in seen:
                continue
            seen.add(x)
            if x in our_ids:
                li.append(x)
            else:
                dropped_ids += 1
        if li:
            out_lists[cid] = li
            kept.append({"id": cid, "parent": str(c["parent_id"]) if c.get("parent_id") is not None else None,
                         "title": c["title"], "n": len(li)})
    # تصنيف بقي وأصله حُذف: يُربط بأقرب أصل باقٍ (لا يحدث عادة؛ لأن الأصل يشمل أحاديث فروعه)
    keep_ids = {c["id"] for c in kept}
    parent_of = {str(c["id"]): (str(c["parent_id"]) if c.get("parent_id") is not None else None) for c in cats}
    for c in kept:
        p, seen = c["parent"], {c["id"]}
        while p is not None and p not in keep_ids:
            if p in seen:
                fail(f"تسلسل أصول دائري عند التصنيف {c['id']} في {lang}")
            seen.add(p)
            p = parent_of.get(p)
        c["parent"] = p
    covered = set()
    for li in out_lists.values():
        covered.update(li)
    stats = {"cats_source": len(cats), "cats_kept": len(kept), "hadiths_covered": len(covered),
             "hadiths_in_data": len(our_ids), "ids_not_in_data": dropped_ids}
    return {"cats": kept, "lists": out_lists}, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="ملف التصنيفات المجلوب من واجهة المصدر")
    ap.add_argument("--data", required=True, help="مجلد بيانات الباحث (فيه manifest.json)")
    a = ap.parse_args()

    raw = open(a.src, "rb").read()
    try:
        src = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        fail(f"ملف المدخل ليس JSON صالحًا: {e}")
    if not isinstance(src, dict):
        fail("ملف المدخل ليس كائن JSON")
    if not str(src.get("source", "")).startswith("https://hadeethenc.com/api/"):
        fail("مصدر الملف ليس واجهة HadeethEnc")
    fetched = str(src.get("fetched_at", ""))
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})", fetched)
    if not m:
        fail("تاريخ الجلب غير صالح")
    man_path = os.path.join(a.data, "manifest.json")
    man = json.load(open(man_path, encoding="utf-8"))

    out = {"meta": {"source": src["source"], "fetched_at": fetched, "source_sha256": hashlib.sha256(raw).hexdigest(),
                    "note": "تصنيفات موسوعة الأحاديث النبوية المترجمة كما هي، مقصورة على أحاديث ملفات البيانات المرافقة."},
           "langs": {}}
    report = {}
    for lang in LANGS:
        data = json.load(open(os.path.join(a.data, man["files"][lang]["file"]), encoding="utf-8"))
        our = {d["id"] for d in data["docs"]}
        out["langs"][lang], report[lang] = build_lang(src, our, lang)

    name = "hadith-cats.v%s%s%s.%s%s.json" % m.groups()   # التاريخ والساعة: جلب جديد في اليوم نفسه لا يُخدَم من نسخة قديمة
    body = dumps(out).encode("utf-8")
    old = man.get("cats") if isinstance(man.get("cats"), dict) else {}
    old = old.get("file")
    with open(os.path.join(a.data, name), "wb") as f:
        f.write(body)
    if old and old != name and os.path.exists(os.path.join(a.data, old)):
        os.remove(os.path.join(a.data, old))
    man["cats"] = {"file": name, "fetched_at": fetched, "source": src["source"],
                   "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body),
                   "source_sha256": out["meta"]["source_sha256"]}
    with open(man_path, "w", encoding="utf-8", newline="") as f:
        f.write(dumps(man))
    print(json.dumps({"file": name, "bytes": len(body), "report": report}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
