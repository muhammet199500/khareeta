#!/usr/bin/env python3
"""قياس في متصفح حقيقي: زمن الجاهزية، وزمن أول نتيجة لاستعلام فعلي (بانتظار data-q المطابق للاستعلام نفسه)،
والحجم المنقول فعليًا (مضغوطًا)، والتحميل الأول (كاش فارغ) مقابل المتكرر، والخيط الرئيسي (مهام طويلة)، مع تخنيق للمعالج.
يقارن: Worker مقابل ?noworker=1، والعربية مقابل التركية، والصفحة القديمة المفردة (اختيارية).
حدود صريحة تُكتب في المخرجات: ليس هاتفًا حقيقيًا؛ الخادم محلي (gzip لا ضغط GitHub Pages الفعلي)؛ تخنيق CPU عبر CDP قد لا يشمل خيط Worker؛
ذاكرة الكومة المعروضة للخيط الرئيسي فقط.
  python3 -I browser_measure.py --url http://127.0.0.1:8765/ --state-queries R/state_queries.json --out R/browser_measure.json [--old-url http://127.0.0.1:8767/] [--reps 3]
"""
import argparse, json, statistics, sys
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("--url", required=True)
ap.add_argument("--old-url")
ap.add_argument("--state-queries", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--reps", type=int, default=3)
ap.add_argument("--targets", default="new,old")
ap.add_argument("--rates", default="1,4,6")
ap.add_argument("--chrome", default="/usr/bin/google-chrome")
A = ap.parse_args()
SQ = json.load(open(A.state_queries, encoding="utf-8"))
LT = "window.__lt={n:0,ms:0};try{new PerformanceObserver(function(l){l.getEntries().forEach(function(e){window.__lt.n++;window.__lt.ms+=e.duration})}).observe({entryTypes:['longtask']})}catch(e){}"


def run_once(b, ctx, url, lang, rate, query, expect_title=None, old=False):
    pg = ctx.new_page()
    ctx_reqs = []
    pg.on("requestfinished", lambda r: ctx_reqs.append(r))
    cdp = ctx.new_cdp_session(pg); cdp.send("Emulation.setCPUThrottlingRate", {"rate": rate})
    pg.goto(url, wait_until="commit")
    if old:
        pg.wait_for_function("(() => { const s = document.getElementById('status'); return !!s && s.textContent.length > 0 && !s.textContent.includes('جارٍ') && !s.textContent.includes('yükleniyor'); })()", timeout=180000)
    else:
        pg.wait_for_function("window.__hf && window.__hf.t.ready", timeout=180000)
    t_ready = pg.evaluate("performance.now()")
    t0 = pg.evaluate("performance.now()")
    if old:
        pg.evaluate("t => { const q=document.getElementById('q'); q.value=t; document.getElementById('form').requestSubmit(); }", query)
        pg.wait_for_function("t => { const c=document.querySelector('#out .card h3'); return c && c.textContent === t }", arg=expect_title, timeout=180000)
    else:
        pg.evaluate("t => { const q=document.getElementById('q'); q.value=t; document.getElementById('form').requestSubmit(); }", query)
        pg.wait_for_function("t => document.getElementById('out').dataset.q === t", arg=" ".join(query.split()), timeout=180000)
    t1 = pg.evaluate("performance.now()")
    first_title = pg.eval_on_selector("#out .card h3", "e => e.textContent")
    lt = pg.evaluate("window.__lt")
    try: heap = pg.evaluate("performance.memory.usedJSHeapSize/1048576")
    except Exception: heap = None
    mode = None if old else pg.evaluate("window.__hf.mode")
    res = {"ready_ms": round(t_ready), "first_result_ms": round(t1 - t0), "longtasks": lt["n"], "longtask_ms": round(lt["ms"]), "main_heap_MB": round(heap, 1) if heap else None, "mode": mode, "first_title": first_title}
    tot = {"html": 0, "data": 0, "manifest": 0}; nd = 0
    for r in ctx_reqs:
        try: s = r.sizes()["responseBodySize"]
        except Exception: s = 0
        u = r.url
        if "hadith-" in u and u.endswith(".json"): tot["data"] += s; nd += 1
        elif u.endswith("manifest.json"): tot["manifest"] += s
        elif u.rstrip("/") == url.rstrip("/") or u.endswith("index.html") or u == url: tot["html"] += s
    res.update({"transfer_html_KB": round(tot["html"] / 1024), "transfer_data_KB": round(tot["data"] / 1024), "transfer_manifest_B": tot["manifest"], "data_requests": nd})
    pg.close()
    return res


def med(rows, k):
    v = [r[k] for r in rows if r.get(k) is not None]
    return round(statistics.median(v), 1) if v else None


out = {"limits": ["ليس هاتفًا حقيقيًا (Chrome على خادم سحابي)", "الخادم محلي بضغط gzip، وليس ضغط GitHub Pages الفعلي", "تخنيق CPU عبر CDP قد لا يشمل خيط Worker", "الذاكرة المعروضة للخيط الرئيسي فقط"], "reps": A.reps, "runs": []}
rates = [int(x) for x in A.rates.split(",")]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=A.chrome, args=["--no-sandbox", "--enable-precise-memory-info", "--no-proxy-server", "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost"])   # لا طلب إلى خارج هذا الجهاز
    # عناوين النتائج الأولى المتوقعة (لانتظار الصفحة القديمة بحدث مرتبط بالنتيجة الفعلية)
    expected = {}
    for lang in ("ar", "tr"):
        ctx = b.new_context(viewport={"width": 390, "height": 844}); ctx.add_init_script(LT); ctx.add_init_script("try{localStorage.setItem('hs-lang','%s')}catch(e){}" % lang)
        q = SQ[lang]["q"]
        r = run_once(b, ctx, A.url, lang, 1, q); expected[lang] = r["first_title"]; ctx.close()
    for target, url, old in [t for t in [("new", A.url, False), ("old", A.old_url, True)] if t[0] in A.targets.split(",") and t[1]]:
        for mode in (["worker", "noworker"] if not old else ["single-file"]):
            for lang in ("ar", "tr"):
                for rate in rates:
                    for temp in ("cold", "warm"):
                        rows = []
                        for i in range(A.reps):
                            ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="ar" if lang == "ar" else "tr")
                            ctx.add_init_script(LT); ctx.add_init_script("try{localStorage.setItem('hs-lang','%s')}catch(e){}" % lang)
                            u = url + ("?noworker=1" if mode == "noworker" else "")
                            if temp == "warm":  # تحميل تمهيدي يملأ الكاش ثم القياس
                                run_once(b, ctx, u, lang, 1, SQ[lang]["q"], expected[lang], old)
                            rows.append(run_once(b, ctx, u, lang, rate, SQ[lang]["q"], expected[lang], old))
                            ctx.close()
                        summ = {k: med(rows, k) for k in ("ready_ms", "first_result_ms", "longtasks", "longtask_ms", "main_heap_MB", "transfer_html_KB", "transfer_data_KB", "transfer_manifest_B", "data_requests")}
                        cfg = {"target": target, "mode": mode, "lang": lang, "cpu_rate": rate, "cache": temp}
                        out["runs"].append({**cfg, **summ, "samples": rows})
                        print(json.dumps({**cfg, **summ}, ensure_ascii=False), flush=True)
                        json.dump(out, open(A.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)  # حفظ تدريجي
    b.close()
json.dump(out, open(A.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
