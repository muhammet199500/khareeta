#!/usr/bin/env python3
"""دراسة (M6) فقط، لا تغيّر شيئًا: كم تزن الحقول غير المستوردة حاليًا (word_meanings وbenefits) خامًا ومضغوطًا،
وكم لها من الحقول غير الفارغة. تُخرج أرقامًا بلا نصوص. الاستعمال: study_optional_fields.py --ar ar.csv --tr tr.csv [--out f.json]"""
import argparse, gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hadeeth_source as hs


def stats(rows, fields):
    out = {}
    for f in fields:
        vals = [r.get(f, "") or "" for r in rows]
        blob = "\n".join(vals).encode("utf-8")
        out[f] = {"non_empty": sum(1 for v in vals if v.strip()), "of": len(vals), "raw_KB": round(len(blob) / 1024), "gzip_KB": round(len(gzip.compress(blob, 9, mtime=0)) / 1024)}
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--ar", required=True); ap.add_argument("--tr", required=True); ap.add_argument("--out")
    a = ap.parse_args(); res = {}
    for lang, path, fields in (("ar", a.ar, ["word_meanings", "benefits"]), ("tr", a.tr, ["benefits", "benefits_ar", "explanation_ar"])):
        src = hs.read_source(path, lang); rows = src["rows"]
        imported = ["title", "hadith_text", "explanation", "grade", "takhrij"] if lang == "ar" else ["title", "hadith_text", "explanation", "grade", "takhrij"]
        res[lang] = {"not_imported": stats(rows, fields), "imported_for_comparison": stats(rows, imported)}
    print(json.dumps(res, ensure_ascii=False, indent=1))
    if a.out: json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
