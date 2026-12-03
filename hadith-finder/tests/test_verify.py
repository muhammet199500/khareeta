"""اختبارات أداة بناء البيانات وأداة التحقق على ملفات اصطناعية (ليست من HadeethEnc).

تثبت أن أداة التحقق تنجح على الملفات السليمة وتفشل (رمز خروج 1) عند كل نوع خلل: فرق حقل، معرّف مكرر، سجل مفقود،
سجل زائد، ترويسة محذوفة، عبارة عدم الحذف مفقودة، رابط مخالف، بصمة خاطئة، مفتاح زائد، تكرار في المصدر، ونحوها.
    python3 -m unittest discover -s hadith-finder/tests -p "test_*.py"
"""
import csv
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import build_data  # noqa: E402
import verify_source  # noqa: E402

AR_COLS = ["id", "title", "hadith_text", "explanation", "word_meanings", "benefits", "grade", "takhrij", "link"]
TR_COLS = ["id", "title_ar", "title", "hadith_text_ar", "hadith_text", "explanation_ar", "explanation", "benefits_ar", "benefits",
           "grade_ar", "takhrij_ar", "grade", "takhrij", "lang", "link"]


def header(lang, ver):
    name = {"ar": "العربية", "tr": "Türkçe"}[lang]
    return ("#---------------------------\r\n# Translated Prophetic Hadiths\r\n# Language: %s\r\n# Source: https://hadeethenc.com/%s\r\n"
            "# Last update: 2026-01-02 03:04:05 (v%s)\r\n# Check for updates: https://hadeethenc.com/en/check/%s/v%s\r\n"
            "# PLEASE DON'T REMOVE THIS IMPORTANT INFORMATION!\r\n#---------------------------") % (name, lang, ver, lang, ver)


def write_csv(path, lang, rows, ver):
    cols = AR_COLS if lang == "ar" else TR_COLS
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([header(lang, ver)])
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, "") for c in cols])


def ar_row(i):
    return {"id": str(i), "title": "عنوان تجريبي %d" % i, "hadith_text": "نص تجريبي رقم %d" % i, "explanation": "شرح تجريبي %d" % i,
            "word_meanings": "معنى %d" % i, "benefits": "فائدة %d" % i, "grade": "صحيح", "takhrij": "رواه تجريبي",
            "link": "https://hadeethenc.com/ar/browse/hadith/%d" % i}


def tr_row(i):
    a = ar_row(i)
    return {"id": str(i), "title_ar": a["title"], "title": "deneme başlık %d" % i, "hadith_text_ar": a["hadith_text"],
            "hadith_text": "deneme metin %d" % i, "explanation_ar": a["explanation"], "explanation": "deneme açıklama %d" % i,
            "benefits_ar": a["benefits"], "benefits": "fayda %d" % i, "grade_ar": "صحيح", "takhrij_ar": a["takhrij"],
            "grade": "Sahih", "takhrij": "Tahric deneme", "lang": "tr", "link": "https://hadeethenc.com/tr/browse/hadith/%d" % i}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.ar, self.tr, self.out = (os.path.join(self.tmp, n) for n in ("ar.csv", "tr.csv", "out"))
        write_csv(self.ar, "ar", [ar_row(i) for i in (101, 102, 103, 104, 105)], "9.9.9")
        write_csv(self.tr, "tr", [tr_row(i) for i in (101, 103, 105)], "8.8.8")
        self.build()

    def build(self, out=None):
        old, sys.stdout = sys.stdout, io.StringIO()
        try:
            build_data.main(["--ar", self.ar, "--tr", self.tr, "--out", out or self.out])
        finally:
            sys.stdout = old

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def verify(self, report=None):
        argv = ["--ar", self.ar, "--tr", self.tr, "--data", self.out] + (["--report", report] if report else [])
        buf = io.StringIO()
        old, sys.stdout = sys.stdout, buf
        try:
            code = verify_source.main(argv)
        finally:
            sys.stdout = old
        return code, buf.getvalue()

    def edit(self, lang, fn):
        m = json.load(open(os.path.join(self.out, "manifest.json"), encoding="utf-8"))
        p = os.path.join(self.out, m["files"][lang]["file"])
        d = json.load(open(p, encoding="utf-8"))
        fn(d)
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")))
        self.refresh_manifest(lang)  # نُبقي بصمة manifest سليمة ليُختبر الخلل المقصود وحده

    def refresh_manifest(self, lang):
        mp = os.path.join(self.out, "manifest.json")
        m = json.load(open(mp, encoding="utf-8"))
        p = os.path.join(self.out, m["files"][lang]["file"])
        m["files"][lang]["sha256"] = verify_source.sha256(p)
        m["files"][lang]["bytes"] = os.path.getsize(p)
        json.dump(m, open(mp, "w", encoding="utf-8"), ensure_ascii=False)


class TestBuild(Base):
    def test_files_and_manifest(self):
        m = json.load(open(os.path.join(self.out, "manifest.json"), encoding="utf-8"))
        self.assertEqual(m["files"]["ar"]["file"], "hadith-ar.v9.9.9.json")
        self.assertEqual(m["files"]["tr"]["file"], "hadith-tr.v8.8.8.json")
        self.assertEqual((m["files"]["ar"]["count"], m["files"]["tr"]["count"]), (5, 3))

    def test_deterministic(self):
        out2 = os.path.join(self.tmp, "out2")
        self.build(out2)
        for n in os.listdir(self.out):
            self.assertEqual(open(os.path.join(self.out, n), "rb").read(), open(os.path.join(out2, n), "rb").read(), n)

    def test_header_preserved_verbatim(self):
        d = json.load(open(os.path.join(self.out, "hadith-ar.v9.9.9.json"), encoding="utf-8"))
        self.assertEqual(d["meta"]["header"], header("ar", "9.9.9"))
        self.assertIn("PLEASE DON'T REMOVE", d["meta"]["header"])
        self.assertEqual(d["meta"]["check_url"], "https://hadeethenc.com/en/check/ar/v9.9.9")
        self.assertTrue(all(x["link"].startswith("https://hadeethenc.com/ar/browse/hadith/") for x in d["docs"]))

    def test_unimported_columns_absent(self):
        d = json.load(open(os.path.join(self.out, "hadith-ar.v9.9.9.json"), encoding="utf-8"))
        for doc in d["docs"]:
            self.assertNotIn("word_meanings", doc)
            self.assertNotIn("benefits", doc)


class TestVerifyPasses(Base):
    def test_ok(self):
        rep = os.path.join(self.tmp, "r.json")
        code, out = self.verify(rep)
        self.assertEqual(code, 0, out)
        self.assertTrue(json.load(open(rep, encoding="utf-8"))["ok"])


class TestVerifyFails(Base):
    def fails(self, needle):
        code, out = self.verify()
        self.assertEqual(code, 1, "كان يجب أن يفشل: " + needle + "\n" + out)
        self.assertIn(needle, out)

    def test_field_diff(self):
        self.edit("ar", lambda d: d["docs"][1].__setitem__("hadith_text", d["docs"][1]["hadith_text"] + " "))
        self.fails("فرق في الحقل hadith_text")

    def test_duplicate_id(self):
        self.edit("ar", lambda d: d["docs"].append(dict(d["docs"][0])))
        self.fails("معرّف مكرر في الناتج")

    def test_missing_record(self):
        def f(d):
            d["docs"].pop(2); d["meta"]["count"] = len(d["docs"])
        self.edit("ar", f)
        self.fails("سجلات مفقودة")

    def test_extra_record(self):
        def f(d):
            x = dict(d["docs"][0]); x["id"] = "999"; d["docs"].append(x); d["meta"]["count"] = len(d["docs"])
        self.edit("ar", f)
        self.fails("سجلات زائدة")

    def test_header_removed(self):
        self.edit("ar", lambda d: d["meta"].__setitem__("header", ""))
        self.fails("الترويسة في ملف البيانات لا تطابق")

    def test_dont_remove_phrase_stripped(self):
        self.edit("tr", lambda d: d["meta"].__setitem__("header", d["meta"]["header"].replace("PLEASE DON'T REMOVE THIS IMPORTANT INFORMATION!", "")))
        self.fails("الترويسة في ملف البيانات لا تطابق")

    def test_link_changed(self):
        self.edit("tr", lambda d: d["docs"][0].__setitem__("link", "https://example.com/x"))
        self.fails("فرق في الحقل link")

    def test_link_removed(self):
        self.edit("ar", lambda d: d["docs"][0].pop("link"))
        self.fails("مفاتيح غير متوقعة أو ناقصة")

    def test_extra_key(self):
        self.edit("ar", lambda d: d["docs"][0].__setitem__("benefits", "x"))
        self.fails("مفاتيح غير متوقعة أو ناقصة")

    def test_check_url_changed(self):
        self.edit("ar", lambda d: d["meta"].__setitem__("check_url", "https://hadeethenc.com/en/check/ar/v0.0.0"))
        self.fails("رابط التحديث المحفوظ لا يطابق")

    def test_version_changed(self):
        self.edit("ar", lambda d: d["meta"].__setitem__("version", "1.0.0"))
        self.fails("الإصدار أو التاريخ")

    def test_manifest_hash_wrong(self):
        mp = os.path.join(self.out, "manifest.json")
        m = json.load(open(mp, encoding="utf-8")); m["files"]["ar"]["sha256"] = "0" * 64
        json.dump(m, open(mp, "w", encoding="utf-8"))
        self.fails("بصمة ملف البيانات")

    def test_source_changed_after_build(self):
        write_csv(self.ar, "ar", [ar_row(i) for i in (101, 102, 103, 104, 105)] + [ar_row(106)], "9.9.9")
        self.fails("بصمة ملف المصدر")

    def test_source_has_duplicate_id(self):
        write_csv(self.ar, "ar", [ar_row(i) for i in (101, 102, 103, 104, 105, 105)], "9.9.9")
        self.fails("معرّف مكرر في المصدر")

    def test_tr_id_not_in_ar(self):
        write_csv(self.tr, "tr", [tr_row(i) for i in (101, 103, 777)], "8.8.8")
        self.build()
        self.fails("أحاديث تركية ليست في العربية")

    def test_tr_arabic_companion_mismatch(self):
        def f(d):
            d["docs"][0]["hadith_text_ar"] = "نص مختلف"
        self.edit("tr", f)
        code, out = self.verify()
        self.assertEqual(code, 1)

    def test_all_errors_reported_not_only_first(self):
        def f(d):
            d["docs"][0]["title"] += "x"; d["docs"][1]["grade"] += "y"; d["meta"]["header"] = ""
        self.edit("ar", f)
        code, out = self.verify()
        self.assertEqual(code, 1)
        self.assertIn("الترويسة", out); self.assertIn("الحقل title", out); self.assertIn("الحقل grade", out)


class TestSourceHeaderGuard(unittest.TestCase):
    def test_build_refuses_source_without_header_phrase(self):
        tmp = tempfile.mkdtemp()
        try:
            p = os.path.join(tmp, "ar.csv")
            with open(p, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow([header("ar", "1.0.0").replace("PLEASE DON'T REMOVE THIS IMPORTANT INFORMATION!", "")])
                w.writerow(AR_COLS); w.writerow([ar_row(1).get(c, "") for c in AR_COLS])
            with self.assertRaises(ValueError):
                build_data.build_lang("ar", p)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
