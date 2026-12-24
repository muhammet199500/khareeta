"""Makes a square share picture (1080 x 1080) for each lesson and language in src/media/share-lN-LANG.jpg:
logo, lesson title, its verse and a QR code that opens the lesson page.

Usage (the built site must be served, for the fonts and pictures):
  python3 -m http.server 8765 --directory docs &
  python3 src/tools/gen_share.py http://localhost:8765/
  python3 src/build.py
Needs: playwright (with Chrome), opencv-python, segno.
"""
import asyncio, html, os, sys
import cv2, segno
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import build as B  # noqa: E402

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/'
MEDIA = os.path.join(HERE, '..', 'media') + '/'
DOCS = os.path.join(HERE, '..', '..', 'docs')
E = html.escape

CSS = """
html, body { margin: 0; }
.card { width: 1080px; height: 1080px; position: relative; overflow: hidden; color: #FFFFFF; display: flex; flex-direction: column; align-items: center; text-align: center;
  background: #174538; }
.logo { position: relative; width: 210px; margin-top: 168px; }
.eb { position: relative; margin: 30px 0 0; font: 600 28px/1.3 var(--uf); color: #9FD0B8; }
h1 { position: relative; margin: 10px 60px 0; font: 700 80px/1.2 var(--hf); }
.vs { position: relative; margin: 30px 80px 0; font: 44px/1.9 'Amiri Quran', 'Amiri', serif; color: #DCE8E2; direction: rtl; }
.meal { position: relative; margin: 10px 100px 0; font: 500 30px/1.5 'Source Serif 4', Georgia, serif; color: #DCE8E2; }
.foot { position: absolute; left: 70px; right: 70px; bottom: 118px; display: flex; align-items: center; gap: 26px; text-align: start; }
.qr { flex: none; width: 150px; height: 150px; background: #FFFFFF; border-radius: 4px; padding: 10px; box-sizing: border-box; }
.qr svg { width: 100%; height: 100%; display: block; }
.foot b { display: block; font: 700 32px/1.3 var(--hf); color: #FFFFFF; }
.foot span { display: block; margin-top: 6px; font: 500 26px/1.4 var(--uf); color: #9FD0B8; }
.foot .url { direction: ltr; unicode-bidi: isolate; font: 600 24px/1.3 'IBM Plex Sans', sans-serif; color: #FFFFFF; }
html[lang=tr] .logo { margin-top: 112px; }
html[lang=tr] h1 { font-size: 72px; line-height: 1.2; }
html[lang=tr] h1.long { font-size: 60px; }
"""

TXT = {
    'ar': dict(eb=lambda L: f"{B.SECT[L['sk']]['ar']['short']} · الدرس {B.DIG('ar', L['num'])}", scan='امسح الرمز لتفتح الدرس',
               tools='فيديو · درس مكتوب · خريطة · أسئلة · اختبار'),
    'tr': dict(eb=lambda L: f"{B.SECT[L['sk']]['tr']['short']} · {L['num']}. ders", scan='Dersi açmak için kodu okutun',
               tools='Video · Yazılı ders · Harita · Soru-cevap · Test'),
}


def page(lang, L):
    t = TXT[lang]
    url = B.lesson_url(lang, L)
    qr = segno.make(url, error='m').svg_inline(dark='#14181A', border=0, omitsize=True)
    meal = f'<p class="meal">{E(L["verseTr"])}</p>' if lang == 'tr' else ''
    return f'''<!DOCTYPE html><html lang="{lang}" dir="{'rtl' if lang == 'ar' else 'ltr'}"><head><meta charset="utf-8">
<link rel="stylesheet" href="assets/fonts.css"><link rel="stylesheet" href="assets/site.css"><style>{CSS}</style></head><body>
<div class="card" id="card">
  <img class="logo" src="media/logo.webp" alt="">
  <p class="eb">{E(t['eb'](L))}</p>
  <h1{' class="long"' if lang == 'tr' and len(L[lang]) > 26 else ''}>{E(L[lang])}</h1>
  <p class="vs">{E(L["verse"])}</p>{meal}
  <div class="foot"><div class="qr">{qr}</div><div><b>{E(t['scan'])}</b><span>{E(t['tools'])}</span><span class="url">{E(url.replace('https://', ''))}</span></div></div>
</div></body></html>'''


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost'], **({'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {'channel': 'msedge'} if os.name == 'nt' else {}))   # لا طلب إلى خارج هذا الجهاز: زيارات التوليد لا تصل إلى عدّاد الزوار
        pg = await b.new_page(viewport={'width': 1080, 'height': 1080})
        for L in B.ALL_LIVE:
            for lang in ('ar', 'tr'):
                tmp = os.path.join(DOCS, '_share_tmp.html')
                open(tmp, 'w', encoding='utf-8').write(page(lang, L))
                await pg.goto(BASE + f'_share_tmp.html?{L["slug"]}-{lang}', wait_until='networkidle')   # عنوان مختلف لكل صورة، وإلا أعاد المتصفح الصفحة السابقة
                os.remove(tmp)
                await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
                png = f'{MEDIA}share-{L["slug"]}-{lang}.png'
                await (await pg.query_selector('#card')).screenshot(path=png)
                im = cv2.imread(png); os.remove(png)
                out = f'{MEDIA}share-{L["slug"]}-{lang}.jpg'
                cv2.imwrite(out, im, [cv2.IMWRITE_JPEG_QUALITY, 88])
                print(os.path.basename(out), 'QR =', cv2.QRCodeDetector().detectAndDecode(im)[0])
        await b.close()

asyncio.run(main())
