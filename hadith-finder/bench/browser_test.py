#!/usr/bin/env python3
"""اختبار وظيفي في متصفح حقيقي (Chrome عبر Playwright) على البيانات الحقيقية المحلية. رمز الخروج 1 عند أي فشل.
تُشغَّل بعد: serve.py على مجلد بناه build_page.py، وبعد find_state_queries.mjs.
  python3 -I browser_test.py --url http://127.0.0.1:8765/ --state-queries results/state_queries.json --out results/browser_test.json
لا ينتظر زمنًا ثابتًا بل ينتظر ظهور data-q المطابق للاستعلام الفعلي (فلا يخلط نتيجة قديمة بحديثة).
"""
import argparse, json, sys
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("--url", required=True)
ap.add_argument("--state-queries", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--chrome", default="/usr/bin/google-chrome")
A = ap.parse_args()
SQ = json.load(open(A.state_queries, encoding="utf-8"))
R = []


def check(name, ok, detail=""):
    R.append({"name": name, "ok": bool(ok), "detail": str(detail)})
    print(("نجح  " if ok else "فشل  ") + name + (" — " + str(detail) if detail else ""), flush=True)


def new_page(b, lang="ar", url_suffix="", block=None, init_lang=True):
    ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="ar" if lang == "ar" else "tr")
    pg = ctx.new_page(); reqs = []; errs = []
    pg.on("request", lambda r: reqs.append(r.url) if "hadith-" in r.url else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    if init_lang: ctx.add_init_script("try{localStorage.setItem('hs-lang','%s')}catch(e){}" % lang)
    if block:
        pg.route(block, lambda route: route.abort())
    pg.goto(A.url + url_suffix, wait_until="commit")
    return ctx, pg, reqs, errs


def ready(pg, t=60000):
    try: pg.wait_for_function("window.__hf && window.__hf.t.ready", timeout=t)
    except Exception: check("الصفحة جاهزة خلال المهلة", False, "انتهت المهلة")


def search(pg, text, t=60000):
    pg.fill("#q", text); pg.press("#q", "Enter")
    try: pg.wait_for_function("t => document.getElementById('out').dataset.q === t || document.getElementById('out').dataset.state === 'data-load-failed'", arg=" ".join(text.split()), timeout=t)
    except Exception: return "timeout"
    return pg.eval_on_selector("#out", "o => o.dataset.state")


def submit(pg, text):
    """يقدّم الاستعلام دون حدث input (فلا يعمل تأخير الإدخال 300ms ولا يتكرر البحث)"""
    pg.evaluate("t => { document.getElementById('q').value = t; document.getElementById('form').requestSubmit(); }", text)


def titles(pg): return pg.eval_on_selector_all("#out .card h3", "els => els.map(e => e.textContent)")


def files(reqs): return sorted({u.rsplit("/", 1)[1].split("?")[0] for u in reqs})


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=A.chrome, args=["--no-sandbox", "--no-proxy-server", "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost"])   # لا طلب إلى خارج هذا الجهاز

    # 1) الإقلاع بالعربية: ملف العربية فقط
    ctx, pg, reqs, errs = new_page(b, "ar"); ready(pg)
    check("إقلاع عربي: حُمّل ملف العربية فقط", any("hadith-ar" in u for u in reqs) and not any("hadith-tr" in u for u in reqs), files(reqs))
    check("إقلاع عربي: الوضع Worker", pg.evaluate("window.__hf.mode") == "worker", pg.evaluate("window.__hf.mode"))
    st = search(pg, SQ["ar"]["q"])
    check("بحث عربي: حالة النتائج", st == "results", st)
    n = pg.locator("#out .card").count()
    check("بحث عربي: كل البطاقات المعروضة فيها كلمة مظلَّلة", n > 0 and pg.locator("#out .card:not(:has(mark))").count() == 0, f"{n} بطاقة، بلا تظليل: {pg.locator('#out .card:not(:has(mark))').count()}")
    check("بحث عربي: لم يُحمَّل التركي بعد", not any("hadith-tr" in u for u in reqs), files(reqs))
    # 2) استعلام تركي من واجهة عربية: يحمّل التركي عند الحاجة
    st = search(pg, SQ["tr"]["q"])
    check("استعلام تركي في واجهة عربية: نتائج", st == "results", st)
    check("استعلام تركي: حُمّل ملف التركية عند الحاجة", any("hadith-tr" in u for u in reqs), files(reqs))
    # 3) تبديل لغة الواجهة يعيد العرض بالتركية
    before = titles(pg); pg.click("#langbtn"); pg.wait_for_function("document.documentElement.lang==='tr'")
    pg.wait_for_function("() => !document.getElementById('status').textContent.includes('yükleniyor')", timeout=30000)
    after = titles(pg)
    check("تبديل اللغة: عُرضت بطاقات بالتركية", len(after) > 0 and after != before, f"{len(before)}→{len(after)}")
    ok, ar_ids = pg.evaluate("[document.querySelectorAll('#out .card').length, 0]")
    check("لا أخطاء JS في الصفحة", not errs, errs[:2])
    ctx.close()

    # 4) واجهة تركية + استعلام تركي: ملف التركية فقط
    ctx, pg, reqs, errs = new_page(b, "tr"); ready(pg)
    check("إقلاع تركي: حُمّل ملف التركية فقط", any("hadith-tr" in u for u in reqs) and not any("hadith-ar" in u for u in reqs), files(reqs))
    st = search(pg, SQ["tr"]["q"])
    check("بحث تركي بواجهة تركية: نتائج", st == "results", st)
    check("بحث تركي بواجهة تركية: لم يُحمَّل ملف العربية", not any("hadith-ar" in u for u in reqs), files(reqs))
    check("بحث تركي: كل البطاقات فيها تظليل", pg.locator("#out .card").count() > 0 and pg.locator("#out .card:not(:has(mark))").count() == 0)
    check("بحث تركي: الدرجة التركية ظاهرة وصنفها معروف", pg.locator("#out .card .badge.grade").count() > 0 and pg.locator("#out .card.g-ok, #out .card.g-warn, #out .card.g-n").count() > 0)
    ctx.close()

    # 5) الحالات الخمس
    ctx, pg, reqs, errs = new_page(b, "ar"); ready(pg)
    st = search(pg, "ظظظظقق ببببثث"); check("حالة not-found", st == "not-found" and pg.locator("#out [data-state=not-found]").count() == 1, st)
    st = search(pg, SQ["partial"]["q"]); check("حالة approximate", st == "results" and pg.locator("#out [data-state=approximate]").count() >= 1, st)
    st = search(pg, SQ["weak"]["q"]); check("حالة in-explanation", pg.locator("#out [data-state=in-explanation]").count() >= 1, st)
    ctx.close()
    ctx, pg, reqs, errs = new_page(b, "tr"); ready(pg)
    st = search(pg, SQ["no_translation"]["q"])
    check("حالة translation-unavailable", pg.locator("#out [data-state=translation-unavailable]").count() >= 1, st)
    ctx.close()

    # 6) فشل تحميل البيانات: حالة مستقلة وليست «لم نجد»
    ctx, pg, reqs, errs = new_page(b, "ar", block="**/hadith-ar.*.json")
    try: pg.wait_for_function("document.getElementById('out').dataset.state==='data-load-failed'", timeout=15000)
    except Exception: pass
    check("فشل تحميل الفهرس عند الإقلاع: data-load-failed", pg.locator("#out [data-state=data-load-failed]").count() == 1 and pg.locator("#out [data-state=not-found]").count() == 0)
    ctx.close()
    ctx, pg, reqs, errs = new_page(b, "ar", block="**/hadith-tr.*.json"); ready(pg)
    st = search(pg, SQ["tr"]["q"])
    check("فشل تحميل اللغة الأخرى بعد الإقلاع: data-load-failed لا not-found", st == "data-load-failed" and pg.locator("#out [data-state=not-found]").count() == 0, st)
    ctx.close()

    # 7) وضع بلا Worker يعطي النتائج نفسها
    r = {}
    for suffix, key in (("", "worker"), ("?noworker=1", "main")):
        ctx, pg, reqs, errs = new_page(b, "ar", url_suffix=suffix); ready(pg)
        r[key] = (pg.evaluate("window.__hf.mode"), (search(pg, SQ["ar"]["q"]), titles(pg), pg.locator("#out .card[data-id]").evaluate_all("e=>e.map(x=>x.dataset.id)")))
        ctx.close()
    check("وضع ?noworker=1 يعمل بالخيط الرئيسي", r["main"][0] == "main" and r["worker"][0] == "worker", (r["worker"][0], r["main"][0]))
    check("نتائج Worker = نتائج الخيط الرئيسي (المعرّفات والترتيب والعناوين)", r["worker"][1] == r["main"][1], len(r["worker"][1][1]))

    # 8) استجابة قديمة لا تطغى على الأحدث: استعلام تركي بطيء (ملف التركية محتجز) ثم عربي سريع، ثم نُفرج عن المحتجز
    ctx, pg, reqs, errs = new_page(b, "ar"); ready(pg)
    held = []; pg.route("**/hadith-tr.*.json", lambda route: held.append(route))
    submit(pg, SQ["tr"]["q"]); pg.wait_for_timeout(800)
    check("الاستعلام التركي البطيء محتجز فعلًا", len(held) == 1 and pg.evaluate("window.__hf.inflight") == 1, (len(held), pg.evaluate("window.__hf.inflight")))
    submit(pg, SQ["ar"]["q"]); ar_q = " ".join(SQ["ar"]["q"].split())
    pg.wait_for_function("t => document.getElementById('out').dataset.q === t", arg=ar_q, timeout=30000); st = pg.eval_on_selector("#out", "o => o.dataset.state")
    for h in held: h.continue_()
    try: pg.wait_for_function("window.__hf.inflight === 0", timeout=30000)
    except Exception: check("وصلت استجابة البحث المحتجزة", False, "انتهت المهلة")
    pg.wait_for_timeout(1500)
    check("استجابة قديمة (تركي بطيء) لا تغلب الاستعلام الأحدث", pg.eval_on_selector("#out", "o => o.dataset.q") == ar_q and st == "results", pg.eval_on_selector("#out", "o => o.dataset.q"))
    # 9) إدخال خبيث لا يُنتج عناصر
    search(pg, '<img src=x onerror=window.__x=1> alert')
    check("إدخال يحوي وسومًا لا يُنفَّذ", pg.evaluate("window.__x") is None and pg.locator("#out img").count() == 0)
    ctx.close()
    b.close()

failed = [x for x in R if not x["ok"]]
json.dump({"total": len(R), "failed": len(failed), "checks": R}, open(A.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nالإجمالي %d، الفاشل %d" % (len(R), len(failed)))
sys.exit(1 if failed else 0)
