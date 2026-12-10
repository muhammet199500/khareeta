#!/usr/bin/env python3
"""يجمع ملفات browser_measure.json (الجديد والقديم) في جدول Markdown مقارن. الاستعمال: summarize_browser.py new.json [old.json] > table.md"""
import json, sys
runs = []
for f in sys.argv[1:]:
    runs += json.load(open(f, encoding="utf-8"))["runs"]
print("| الصفحة | الوضع | اللغة | CPU× | الكاش | جاهزية (ms) | أول نتيجة (ms) | مهام طويلة (عدد/ms) | منقول بيانات (KB) | منقول الصفحة (KB) | كومة رئيسية (MB) |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for r in sorted(runs, key=lambda r: (r["target"] != "new", r["mode"], r["lang"], r["cpu_rate"], r["cache"] != "cold")):
    print(f'| {"جديدة" if r["target"]=="new" else "قديمة"} | {r["mode"]} | {r["lang"]} | {r["cpu_rate"]} | {r["cache"]} | {r["ready_ms"]:.0f} | {r["first_result_ms"]:.0f} | {r["longtasks"]:.0f}/{r["longtask_ms"]:.0f} | {r["transfer_data_KB"]:.0f} | {r["transfer_html_KB"]:.0f} | {r["main_heap_MB"]} |')
