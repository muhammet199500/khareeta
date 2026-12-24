# -*- coding: utf-8 -*-
"""الباحث الحديثي: فحص سريع للطريق الذي يسلكه الطالب (بحث، تصفح، قراءة، مفضلة، لغة، انقطاع). الفحص التفصيلي للبحث في hadith-finder/."""
import re
from lib import case, eq, main, ok, until

NIYYAH = '4560'   # «إنما الأعمال بالنيات» في الموسوعة


def find(pg, words):
    pg.evaluate("document.querySelector('#hadOut').textContent = ''")
    pg.fill('#hadQ', words); pg.keyboard.press('Enter')
    pg.wait_for_selector('#hadOut .hadcard-r, #hadOut .hadempty', timeout=15000)
    return pg.eval_on_selector_all('#hadOut .hadcard-r', 'l => l.map(e => e.dataset.id)')


@case('البحث: الحديث المطلوب أول النتائج بالتشكيل وبدونه، ومع كل نتيجة درجته وتخريجه')
def search(t):
    pg = t.open('hadith.html')
    pg.wait_for_selector('#hadTop .hadday')
    for words in t.ar(('إنما الأعمال بالنيات', 'انما الاعمال بالنيات', 'إِنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ'), ('ameller niyetlere göre', 'AMELLER NİYETLERE GÖRE')):
        found = find(pg, words)
        ok(found and found[0] == NIYYAH, f'«{words}»: {found[:5]}')
    # ما وردت الكلمات في شرحه فقط (weak) لا تُكتب له درجة: حتى لا يُظن أنها درجة العبارة المبحوث عنها
    eq(pg.evaluate("[...document.querySelectorAll('#hadOut .hadcard-r:not(.weak)')].filter(c => !c.querySelector('.grade') || c.querySelector('.grade').textContent.trim().length < 5).length"), 0, 'نتيجة بلا درجة')
    ok(pg.locator('#hadOut mark').count() > 2, 'الكلمات مميَّزة')
    eq(find(pg, 'zzqx wwvv'), [], 'كلمات لا وجود لها'); ok(len(pg.inner_text('#hadOut .hadempty')) > 40, 'رسالة «لم نجد»')


@case('التصفح ثم القراءة: الحديث التالي والسابق، وزر الرجوع في الهاتف يعود إلى القائمة')
def browse(t):
    pg = t.open('hadith.html'); pg.click('#hadTabs a[data-v=browse]'); pg.wait_for_selector('#hadVBrowse .hadcat')
    head = lambda: pg.inner_text('#hadVBrowse h2')
    for i in (3, 0, 0, 0):   # الباب قد يكون فيه أبواب، ثم قائمة الأحاديث
        if pg.locator('#hadVBrowse .hadrow').count(): break
        was = head(); pg.locator('#hadVBrowse .hadcat').nth(i).click(); until(lambda: head() != was, 'فتح الباب', timeout=15)
    rows = pg.eval_on_selector_all('#hadVBrowse .hadrow', 'l => l.map(a => a.getAttribute("href"))')
    where = pg.url; pg.locator('#hadVBrowse .hadrow').first.click()
    title = lambda: pg.inner_text('#hadVRead h3')
    pg.wait_for_selector('#hadVRead h3'); first = title()
    pg.click('#hadVRead a.next'); until(lambda: title() != first, 'الحديث التالي'); ok(rows[1] in pg.url, 'التالي في القائمة نفسها')
    pg.click('#hadVRead a.prev'); until(lambda: title() == first, 'الحديث السابق')
    pg.click('#hadVRead a.hadback'); pg.wait_for_url(where); ok(pg.is_visible('#hadVBrowse .hadrow'), 'القائمة')


@case('الرجوع من الحديث إلى قائمته على الهاتف: الحديث الذي قُرئ في وسط الشاشة، لا في أول القائمة')
def back_to_place(t):
    pg = t.open('hadith.html#browse/c1/all'); pg.wait_for_selector('#hadVBrowse .hadrow')
    row = pg.locator('#hadVBrowse .hadrow').nth(9); href = row.get_attribute('href'); row.click(); pg.wait_for_selector('#hadVRead h3'); pg.go_back()
    off = lambda: pg.evaluate('''h => { const r = document.querySelector('#hadVBrowse a[href="' + h + '"]').getBoundingClientRect(); return Math.round((r.top + r.bottom - innerHeight) / 2); }''', href)
    until(lambda: abs(off()) <= 2, 'وسط الشاشة', timeout=5)


@case('المفضلة: تُحفظ في الجهاز وتبقى بعد إعادة الفتح، وتُحذف')
def favourite(t):
    pg = t.open(f'hadith.html#h/{NIYYAH}/all')
    pg.wait_for_selector('#hadVRead h3'); title = pg.inner_text('#hadVRead h3'); label = pg.inner_text('#hadVRead .hadfav')
    pg.click('#hadVRead .hadfav'); until(lambda: pg.inner_text('#hadVRead .hadfav') != label, 'تغيّر الزر')
    pg.goto('about:blank'); pg.goto(t.url('hadith.html#fav'))
    pg.wait_for_selector('#hadVFav .hadrow'); ok(title[:20] in pg.inner_text('#hadVFav'), 'في المفضلة')
    pg.locator('#hadVFav .hadrow').first.click(); pg.wait_for_selector('#hadVRead .hadfav')
    pg.click('#hadVRead .hadfav'); until(lambda: pg.inner_text('#hadVRead .hadfav') == label, 'الحذف')
    pg.goto('about:blank'); pg.goto(t.url('hadith.html#fav')); pg.wait_for_function("document.querySelector('#hadVFav').textContent.trim().length > 5")
    eq(pg.locator('#hadVFav .hadrow').count(), 0, 'المفضلة بعد الحذف')


@case('زر الترجمة يعرض الحديث باللغة الأخرى تحت الأصل')
def translation(t):
    pg = t.open(f'hadith.html#h/{NIYYAH}/all')
    letters = lambda: len(re.findall(t.ar('[a-zçğıöşü]', '[ء-ي]'), pg.inner_text('#hadVRead article')))   # حروف اللغة الأخرى
    pg.wait_for_selector('#hadVRead .hadtrans'); n = letters()
    pg.click('#hadVRead .hadtrans'); until(lambda: letters() > n + 100, 'النص باللغة الأخرى', timeout=15)


@case('انقطاع الاتصال قبل أن تصل الأحاديث: رسالة للطالب لا انتظار بلا نهاية')
def failure(t):
    t.allow('.*')
    t.srv.rule(r'/hadith/', cut=1)
    pg = t.open('hadith.html'); pg.fill('#hadQ', t.ar('إنما الأعمال بالنيات', 'ameller niyetlere göre')); pg.keyboard.press('Enter')
    hint = pg.get_attribute('#hadQ', 'placeholder')
    said = until(lambda: (lambda s: s if len(s) > 15 and pg.evaluate("!document.querySelector('#hadStatus').className.includes('load')") else '')((pg.inner_text('#hadStatus') + ' ' + pg.inner_text('#hadOut')).strip()), 'رسالة', timeout=20)
    ok(re.search(t.ar('اتصال|إنترنت|الإنترنت|تعذّر|تعذر', 'internet|bağlantı|yüklen'), said, re.I), f'النص الظاهر: {said[:200]}')


if __name__ == '__main__': main(__file__)
