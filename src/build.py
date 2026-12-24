#!/usr/bin/env python3
"""Builds the whole site into ../docs (or the folder given as the first argument).

Usage (from the repository root):  python3 src/build.py
Needs: Python 3.9+, and the packages `markdown` and `segno` (pip install markdown segno).
"""
import html, json, os, re, shutil, sys
import markdown
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docqa_tr import DOCQA_TR
from summaries import SUM
from sharh import SHARH, GLOSS, GLOSS_TR_SRC, BOOK
import sozluk, gate
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import check_private
import functools, lesson_data
import io, segno
SITE = 'https://tevhidim.com/'

ROOT = os.path.dirname(os.path.abspath(__file__))           # src/
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, '..', 'docs')
DECKS = f'{ROOT}/decks'
E = html.escape

# ------------------------------------------------------------------ data
POINTS = {'ar': ['الاعتقاد', 'الترك', 'البغض', 'التكفير', 'المعاداة'],
          'tr': ['İtikad', 'Terk', 'Buğz', 'Tekfir', 'Düşmanlık']}
ORD = {'ar': ['الأولى', 'الثانية', 'الثالثة', 'الرابعة', 'الخامسة'],
       'tr': ['Birinci', 'İkinci', 'Üçüncü', 'Dördüncü', 'Beşinci']}
LESSONS = [
    dict(n=1, live=True,
         ar='اعتقاد بطلان عبادة الطاغوت', tr='Tâğuta İbadetin Bâtıl Olduğuna İtikad',
         descAr='معنى الاعتقاد، والفرق بينه وبين المعرفة والقول والظن، ثم حقيقته وأدلته من الكتاب والسنة.',
         descTr='İtikadın anlamı; bilgi, söz ve zan ile farkı; hakikati ve Kitap ile Sünnet’ten delilleri.',
         verse='﴿فَمَنْ يَكْفُرْ بِالطَّاغُوتِ وَيُؤْمِنْ بِاللَّهِ فَقَدِ اسْتَمْسَكَ بِالْعُرْوَةِ الْوُثْقَى﴾',
         ref='البقرة: 256',
         verseTr='«Kim tâğutu inkâr edip Allah’a iman ederse, kopmayan sağlam bir kulpa yapışmıştır.» (Bakara, 256)',
         video='lesson1.mp4', videoTr='lesson1-tr.mp4', poster='poster1.jpg', posterTr='poster1-tr.jpg',
         sumAr='summary1-ar.jpg', sumTr='summary1-tr.jpg', deckAr='ar1', deckTr='tr1'),
    dict(n=2, live=True,
         ar='ترك عبادة الطاغوت', tr='Tâğuta İbadeti Terk Etmek',
         descAr='معنى الترك والاجتناب، وصور الترك وعلاقته بالاعتقاد، والفرق بين العبادة وما ليس عبادة، ثم الأدلة من الكتاب والسنة.',
         descTr='Terk ve ictinabın anlamı; terkin şekilleri ve itikadla ilişkisi; ibadet ile ibadet olmayanın farkı; ardından Kitap ve Sünnet’ten deliller.',
         verse='﴿وَالَّذِينَ اجْتَنَبُوا الطَّاغُوتَ أَنْ يَعْبُدُوهَا وَأَنَابُوا إِلَى اللَّهِ لَهُمُ الْبُشْرَىٰ﴾',
         ref='الزمر: 17',
         verseTr='«Tâğuta ibadet etmekten kaçınıp Allah’a yönelenlere müjde vardır.» (Zümer, 17)',
         video='lesson2.mp4', videoTr='lesson2-tr.mp4', poster='', posterTr='',
         sumAr='', sumTr='', deckAr='ar2', deckTr='tr2'),
    dict(n=3, live=True,
         ar='بغض الطاغوت وعبادته وأهله', tr='Tâğuta, İbadetine ve Ehline Buğz',
         descAr='معنى البغض، وما يتعلق به: عبادة غير الله والطاغوت وأهلها، وصوره، وعلاقته بالاعتقاد والترك، ثم الأدلة من الكتاب والسنة.',
         descTr='Buğzun anlamı; ilgili olduğu şeyler: Allah’tan başkasına ibadet, tâğut ve ehli; şekilleri, itikad ve terk ile ilişkisi; ardından Kitap ve Sünnet’ten deliller.',
         verse='﴿وَلَكِنَّ اللَّهَ حَبَّبَ إِلَيْكُمُ الْإِيمَانَ وَزَيَّنَهُ فِي قُلُوبِكُمْ وَكَرَّهَ إِلَيْكُمُ الْكُفْرَ وَالْفُسُوقَ وَالْعِصْيَانَ﴾',
         ref='الحجرات: 7',
         verseTr='«Fakat Allah size imanı sevdirdi, onu kalplerinizde süsledi; küfrü, fıskı ve isyanı size çirkin gösterdi.» (Hucurât, 7)',
         video='lesson3.mp4', videoTr='lesson3-tr.mp4', poster='', posterTr='',
         sumAr='', sumTr='', deckAr='ar3', deckTr='tr3'),
    dict(n=4, live=False, ar='تكفير أهلها', tr='Ehlini Tekfir Etmek'),
    dict(n=5, live=False, ar='معاداتهم', tr='Onlara Düşmanlık Etmek'),
]
for _L in LESSONS: _L.update(slug=f"l{_L['n']}", num=_L['n'], doc=f"lesson{_L['n']}", sk='taghut')

# «الفقه الميسّر» · كتاب الطهارة: one lesson per chapter (باب) of the book. Pages f1/ … ; internal number 100 + chapter.
FIQH = [
    dict(n=101, num=1, slug='f1', doc='fiqh1', sk='tahara', live=True,
         ar='أحكام الطهارة والمياه', tr='Taharet ve Su Hükümleri',
         descAr='معنى الفقه، وأهمية الطهارة وقسماها وتعريفها، وبأي ماء تحصل، وحكم ما خالطته نجاسة أو طاهر، والماء المستعمل، والأسآر.',
         descTr='Fıkhın anlamı; taharetin önemi, kısımları ve tanımı; hangi suyla olduğu; necaset veya temiz madde karışan su, kullanılmış su ve artık su.',
         verse='﴿وَأَنْزَلْنَا مِنَ السَّمَاءِ مَاءً طَهُورًا﴾',
         ref='الفرقان: 48',
         verseTr='«Gökten tertemiz bir su indirdik.» (Furkân, 48)',
         video='fiqh1.mp4', videoTr='fiqh1-tr.mp4', poster='poster-f1.jpg', posterTr='poster-f1-tr.jpg',
         deckAr='far1', deckTr='ftr1'),
    dict(n=102, num=2, slug='f2', doc='fiqh2', sk='tahara', live=True,
         ar='أحكام الآنية', tr='Kapların Hükümleri',
         descAr='معنى الآنية والأصل فيها، وحكم آنية الذهب والفضة، والإناء المضبّب، وآنية الكفار، والآنية المتخذة من جلود الميتة.',
         descTr='Kapların anlamı ve asıl hükmü; altın ve gümüş kaplar, yamanmış kap, kâfirlerin kapları ve ölü hayvan derisinden yapılan kaplar.',
         verse='﴿هُوَ الَّذِي خَلَقَ لَكُمْ مَا فِي الْأَرْضِ جَمِيعًا﴾',
         ref='البقرة: 29',
         verseTr='«Yeryüzünde ne varsa hepsini sizin için yaratan O’dur.» (Bakara, 29)',
         video='fiqh2.mp4', videoTr='fiqh2-tr.mp4', poster='', posterTr='',
         deckAr='far2', deckTr='ftr2'),
    dict(n=103, num=3, slug='f3', doc='fiqh3', sk='tahara', live=True,
         ar='قضاء الحاجة وآدابها', tr='Def-i Hacet ve Âdâbı',
         descAr='الاستنجاء والاستجمار وشروط ما يُستجمر به، وحكم استقبال القبلة واستدبارها، وما يُسنّ لداخل الخلاء، وما يحرم عليه وما يُكره.',
         descTr='İstincâ ve isticmâr ile isticmâr malzemesinin şartları; kıbleye yönelmenin hükmü; tuvalete girene sünnet olanlar, haram ve mekruh olanlar.',
         verse='﴿إِنَّ اللَّهَ يُحِبُّ التَّوَّابِينَ وَيُحِبُّ الْمُتَطَهِّرِينَ﴾',
         ref='البقرة: 222',
         verseTr='«Şüphesiz Allah, çokça tövbe edenleri sever, temizlenenleri de sever.» (Bakara, 222)',
         video='fiqh3.mp4', videoTr='fiqh3-tr.mp4', poster='', posterTr='',
         deckAr='far3', deckTr='ftr3'),
    dict(n=104, num=4, slug='f4', doc='fiqh4', sk='tahara', live=True,
         ar='السواك وسنن الفطرة', tr='Misvak ve Fıtrat Sünnetleri',
         descAr='تعريف السواك وحكمه، ومواضع تأكده، وبماذا يكون، وفوائده؛ ثم خصال الفطرة الخمس والعشر، والشارب واللحية.',
         descTr='Misvakın tanımı ve hükmü, önem kazandığı yerler, neyle yapıldığı ve faydaları; beş ve on fıtrat hasleti, bıyık ve sakal.',
         verse='﴿فِطْرَتَ اللَّهِ الَّتِي فَطَرَ النَّاسَ عَلَيْهَا﴾',
         ref='الروم: 30',
         verseTr='«Allah’ın insanları üzerine yarattığı fıtrat.» (Rûm, 30)',
         video='fiqh4.mp4', videoTr='fiqh4-tr.mp4', poster='', posterTr='',
         deckAr='far4', deckTr='ftr4'),
    dict(n=105, num=5, slug='f5', doc='fiqh5', sk='tahara', live=True,
         ar='الوضوء', tr='Abdest',
         descAr='تعريف الوضوء وحكمه ودليله، وشروطه الثمانية، وفروضه الستة، وسننه، ونواقضه، وما يجب له الوضوء وما يُستحب.',
         descTr='Abdestin tanımı, hükmü ve delili; sekiz şartı, altı farzı, sünnetleri, bozanları; farz ve müstehap olduğu durumlar.',
         verse='﴿إِذَا قُمْتُمْ إِلَى الصَّلَاةِ فَاغْسِلُوا وُجُوهَكُمْ وَأَيْدِيَكُمْ إِلَى الْمَرَافِقِ﴾',
         ref='المائدة: 6',
         verseTr='«Namaza kalktığınızda yüzlerinizi ve dirseklere kadar ellerinizi yıkayın.» (Mâide, 6)',
         video='fiqh5.mp4', videoTr='fiqh5-tr.mp4', poster='', posterTr='',
         deckAr='far5', deckTr='ftr5'),
    dict(n=106, num=6, slug='f6', doc='fiqh6', sk='tahara', live=True,
         ar='المسح على الخفين والعمامة والجبيرة', tr='Mestler, Sarık ve Sargı Üzerine Mesh',
         descAr='حكم المسح على الخفين والجوارب ودليله، وشروطه الخمسة، وصفته، ومدته ومتى تبدأ، ومبطلاته؛ ثم المسح على الجبيرة والعمامة وخمار المرأة.',
         descTr='Mestler ve çoraplar üzerine meshin hükmü ve delili, beş şartı, şekli, süresi ve başlangıcı, onu bozanlar; sonra sargı, sarık ve kadın başörtüsü üzerine mesh.',
         verse='﴿مَا يُرِيدُ اللَّهُ لِيَجْعَلَ عَلَيْكُمْ مِنْ حَرَجٍ وَلَكِنْ يُرِيدُ لِيُطَهِّرَكُمْ﴾',
         ref='المائدة: 6',
         verseTr='«Allah size bir zorluk çıkarmak istemez; fakat sizi tertemiz kılmak ister.» (Mâide, 6)',
         video='fiqh6.mp4', videoTr='fiqh6-tr.mp4', poster='', posterTr='',
         deckAr='far6', deckTr='ftr6'),
    dict(n=107, num=7, slug='f7', doc='fiqh7', sk='tahara', live=True,
         ar='الغسل', tr='Gusül',
         descAr='معنى الغسل وحكمه، وموجباته الخمسة، وصفته الكاملة والمجزئة، وشعر المرأة في الغسل، والأغسال المستحبة، وما يحرم على من وجب عليه الغسل.',
         descTr='Guslün anlamı ve hükmü, onu gerektiren beş şey, kâmil ve yeterli şekli, gusülde kadının saçı, müstehap gusüller ve gusül gerekene haram olanlar.',
         verse='﴿وَإِنْ كُنْتُمْ جُنُبًا فَاطَّهَّرُوا﴾',
         ref='المائدة: 6',
         verseTr='«Eğer cünüp iseniz temizlenin.» (Mâide, 6)',
         video='fiqh7.mp4', videoTr='fiqh7-tr.mp4', poster='', posterTr='',
         deckAr='far7', deckTr='ftr7'),
]
LIVE = [l for l in LESSONS if l['live']]
FIQH_LIVE = [l for l in FIQH if l['live']]
ALL_LIVE = LIVE + FIQH_LIVE

# what a section says about itself: its points/chapters, how a lesson is placed in it, its lead and quote
SECT = {
 'taghut': {
  'ar': dict(points=POINTS['ar'], ord=ORD['ar'], point='النقطة', of='من صفة الكفر بالطاغوت', short='صفة الكفر بالطاغوت',
             lead='خمسة دروس في قول الشيخ محمد بن عبد الوهاب رحمه الله في صفة الكفر بالطاغوت. لكل درس: فيديو، ودرس مكتوب، وعرض شرائح، وخريطة تفاعلية، وأسئلة وأجوبة، واختبار لقياس الفهم.',
             quote='«أن تعتقد بطلان عبادة غير الله، وتتركها، وتبغضها، وتكفّر أهلها، وتعاديهم»',
             quoteRef='الشيخ محمد بن عبد الوهاب رحمه الله، رسالة «معنى الطاغوت ورؤوس أنواعه»',
             pointsT='النقاط الخمس', pointsS='كل نقطة درس مستقل، تُضاف تباعًا. والروابط تبقى صالحة لكل الدروس.'),
  'tr': dict(points=POINTS['tr'], ord=ORD['tr'], point='husus', of='· Tâğutu inkârın keyfiyeti', short='Tâğutu İnkârın Keyfiyeti',
             lead='Şeyh Muhammed b. Abdülvehhab’ın (rahimehullah) tâğutu inkârın keyfiyeti hakkındaki sözü üzerine beş ders. Her ders için: video, yazılı ders, sunum, etkileşimli harita, soru-cevap ve anladığını ölçen bir test.',
             quote='«Allah’tan başkasına yapılan ibadetin bâtıl olduğuna inanman, onu terk etmen, ondan buğz etmen, ehlini tekfir etmen ve onlara düşmanlık etmendir.»',
             quoteRef='Şeyh Muhammed b. Abdülvehhab, «Ma‘ne’t-Tâğût ve Ruûsu Envâih» risalesi',
             pointsT='Beş husus', pointsS='Her husus ayrı bir derstir ve sırayla eklenir. Bağlantılar bütün dersler için geçerli kalır.'),
 },
 'tahara': {
  'ar': dict(points=['الطهارة والمياه', 'الآنية', 'قضاء الحاجة وآدابها', 'السواك وسنن الفطرة', 'الوضوء', 'المسح على الخفين والعمامة والجبيرة', 'الغسل'],
             ord=['الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع'], point='الباب', of='من كتاب الطهارة', short='كتاب الطهارة',
             lead='أبواب كتاب الطهارة من «الفقه الميسّر في ضوء الكتاب والسنة»، بابًا بابًا. لكل درس: فيديو، ودرس مكتوب، وعرض شرائح، وخريطة تفاعلية، وأسئلة وأجوبة، واختبار لقياس الفهم.',
             quote='«مِفْتَاحُ الصَّلَاةِ الطُّهُورُ»', quoteRef='رواه أبو داود والترمذي وابن ماجه',
             pointsT='أبواب كتاب الطهارة', pointsS='كل باب درس مستقل، تُضاف تباعًا. والروابط تبقى صالحة لكل الدروس.'),
  'tr': dict(points=['Taharet ve sular', 'Kaplar', 'Def-i hacet ve âdâbı', 'Misvak ve fıtrat sünnetleri', 'Abdest', 'Mestler, sarık ve sargı üzerine mesh', 'Gusül'],
             ord=['Birinci', 'İkinci', 'Üçüncü', 'Dördüncü', 'Beşinci', 'Altıncı', 'Yedinci'], point='bölüm', of='· Taharet Kitabı', short='Taharet Kitabı',
             lead='«el-Fıkhu’l-Müyesser fî Dav’i’l-Kitâb ve’s-Sünne» kitabından Taharet Kitabı’nın bölümleri, bölüm bölüm. Her ders için: video, yazılı ders, sunum, etkileşimli harita, soru-cevap ve anladığını ölçen bir test.',
             quote='«Namazın anahtarı temizliktir.»', quoteRef='Ebû Dâvûd, Tirmizî ve İbn Mâce rivayet etmiştir',
             pointsT='Taharet Kitabı’nın bölümleri', pointsS='Her bölüm ayrı bir derstir ve sırayla eklenir. Bağlantılar bütün dersler için geçerli kalır.'),
 },
}

S = {
 'ar': dict(
    brand='وتواصوا بالحق', series='سلسلة صفة الكفر بالطاغوت', seriesShort='صفة الكفر بالطاغوت',
    eb='وتواصوا بالحق · دروس شرعية بإعداد جديد',
    lead='خمسة دروس في قول الشيخ محمد بن عبد الوهاب رحمه الله في صفة الكفر بالطاغوت. لكل درس: فيديو، ودرس مكتوب، وعرض شرائح، وخريطة تفاعلية، وأسئلة وأجوبة، واختبار لقياس الفهم.',
    quote='«أن تعتقد بطلان عبادة غير الله، وتتركها، وتبغضها، وتكفّر أهلها، وتعاديهم»',
    quoteRef='الشيخ محمد بن عبد الوهاب رحمه الله، رسالة «معنى الطاغوت ورؤوس أنواعه»',
    home='الرئيسية', lessons='الدروس', lesson='الدرس', point='النقطة', of='من صفة الكفر بالطاغوت',
    pointsT='النقاط الخمس', pointsS='كل نقطة درس مستقل، تُضاف تباعًا. والروابط تبقى صالحة لكل الدروس.',
    latestT='أحدث درس', latestS='ابدأ بالفيديو أو الدرس المكتوب، ثم راجع بالشرائح والخريطة، واختم بالأسئلة والاختبار.',
    listT='دروس القسم', listS='اضغط على الدرس لتفتح صفحته وكل أدواته.',
    open='افتح الدرس', soon='قريبًا', live='متاح',
    tText=('الدرس المكتوب', 'الشرح كاملًا بأدلته، للقراءة والطباعة'),
    tSlides=('عرض الشرائح', 'بطاقات الدرس شريحةً شريحة'),
    tMap=('الخريطة التفاعلية', 'سِر في الدرس فرعًا فرعًا'),
    tQA=('أسئلة وأجوبة', 'أسئلة المراجعة مع أجوبتها'),
    tQuiz=('اختبر فهمك', 'اختبار باختيارات متعددة وتصحيح فوري'),
    doneWhat=dict(text='الدرس المكتوب', slides='الشرائح', map='الخريطة', qa='الأسئلة والأجوبة', quiz='الاختبار', lesson='هذا الدرس'),
    doneOff='أنهيتُ {x}', doneOn='✓ أنهيتَ {x}', doneUndo='اضغط مرة أخرى للتراجع', doneHint='عندما تنتهي من كل أدوات الدرس، اضغط هنا لتسجّل أنك أتممته.',
    progReset='مسح تقدّمي المحفوظ على هذا الجهاز', install='ثبّت الموقع على جوالك كتطبيق',
    iosT='تثبيت الموقع على الآيفون',
    iosIntro='على iPhone وiPad يتم التثبيت من Safari بثلاث خطوات:',
    ios1='اضغط زر المشاركة في شريط Safari.',
    ios2='انزل في القائمة واختر «إضافة إلى الشاشة الرئيسية».',
    ios3='اضغط «إضافة»، وستجد الموقع بأيقونته بين تطبيقاتك: يفتح بملء الشاشة ويعمل بلا إنترنت.',
    iosSafari='إن كان الموقع مفتوحًا في متصفح آخر فافتحه في Safari أولًا.',
    themeDark='الوضع الليلي', themeLight='الوضع النهاري',
    lsT='استمع إلى الدرس', lsSub='الدرس كاملًا بصوت مقروء.', lsSpeed='السرعة',
    spT='استمع بصوت الهاتف', spSub='يقرأ هاتفك الدرس بصوته، وتتلوّن الفقرة المقروءة. تُتخطّى الآيات لتقرأها بنفسك، وتستطيع أثناء القراءة الضغط على أي فقرة لتبدأ منها.',
    spPlay='تشغيل', spPause='إيقاف', spNoVoice='لا يوجد صوت عربي على هذا الجهاز. يمكنك تنزيله من إعدادات الهاتف (تحويل النص إلى كلام).',
    spUnsup='متصفحك لا يدعم القراءة بالصوت. جرّب متصفحًا آخر.',
    fsDown='تصغير الخط', fsUp='تكبير الخط', fsLabel='حجم الخط', tShare=('صورة للمشاركة', 'صورة الدرس لواتساب وتيليجرام، فيها رمز يفتحه'),
    tSum=('ملخص الدرس للطباعة', 'صفحة واحدة برمز QR يفتح الدرس'),
    tSharh=('متن الكتاب ومعاني كلماته', 'نص الكتاب فقرةً فقرة؛ اضغط على الكلمة يظهر معناها'),
    sharhSub='نص الكتاب بحروفه فقرةً فقرة، ومعاني كلماته الغريبة',
    sharhHint='الكلمات التي تحتها نقاط: اضغط عليها ليظهر معناها ومصدره.',
    glHint='الكلمات التي تحتها نقاط: اضغط عليها ليظهر معناها.',
    sharhSrc='النص من {b}؛ والرقم فوق كل فقرة: الجزء/ الصفحة.',
    sharhFn='حواشي الكتاب (مختصرة)', sharhGl='معاني الكلمات', sharhGlSrc='المصدر', sharhLbl='الشرح', sharhTr='',
    chipSum='الملخص', sumPrint='اطبع', sumPdf='تنزيل PDF', sumImg='تنزيل صورة',
    sumHelp='مقاس A4. امسح الرمز بكاميرا الجوال لتفتح صفحة الدرس.',
    sumHifz='خريطة الحفظ (PDF)', sumHifzHelp='صفحتان: الخريطة، ثم «اختبر حفظك». والرمز فيها يفتح الخريطة التفاعلية.',
    sumFootT='صفحة الدرس: الفيديو والدرس المكتوب والشرائح والخريطة والاختبار',
    sumFoot='امسح الرمز لتفتح صفحة الدرس وأدواته كلها:',
    tVideo=('فيديو الدرس', 'شاهد الدرس كاملًا'),
    chipText='المكتوب', chipSlides='الشرائح', chipMap='الخريطة', chipQA='سؤال وجواب', chipQuiz='الاختبار',
    toolsT='أدوات الدرس', pathT='طريقة المذاكرة المقترحة',
    path=['شاهد الفيديو أو اقرأ الدرس المكتوب.', 'راجع البطاقات والخريطة التفاعلية.', 'أجب عن أسئلة المراجعة قبل أن تكشف الجواب.', 'اختبر فهمك، ثم احفظ العبارة الجامعة.'],
    prev='الدرس السابق', next='الدرس التالي',
    noVideo='فيديو هذا الدرس يُضاف قريبًا',
    wipBadge='قيد الإعداد',
    wipNote='فيديو هذا الدرس قيد الإعداد، ويُضاف قريبًا إن شاء الله. وبقية الدرس جاهزة الآن، فابدأ بها:',
    tzSoon='التشويقة تُضاف قريبًا',
    tzT='دروسٌ أوضح، وأقرب، وأيسر', tzD='نرفع جودة دروسنا بتجهيزات جديدة تيسّر التعلّم. شاهد التشويقة القصيرة وشاركها.',
    foot='وتواصوا بالحق · نسأل الله العلم النافع والعمل الصالح.',
    sumNote='صورة الملخص للطباعة والمشاركة.', download='تنزيل الصورة',
    toc='محتويات الدرس', tocShow='محتويات الدرس',
    textSub='درس تفصيلي للطالب، بأدلته من الكتاب والسنة.',
    textEnd='بعد القراءة: راجع نفسك بالأسئلة والأجوبة، ثم اختبر فهمك.',
    qaT='أسئلة وأجوبة', qaS='فكّر في الجواب أولًا، ثم اضغط «أظهر الجواب» لتقارن.',
    qaHint='طريقة المراجعة: اقرأ السؤال، وأجب في نفسك أو بصوت مسموع، ثم اكشف الجواب. ومع «صح أو خطأ» علّل جوابك ولا تكتفِ بكلمة.',
    qaAll='أظهر كل الأجوبة', qaShow='أظهر الجواب', qaCount='{n} سؤالًا',
    qaG1='أسئلة المراجعة', qaG2='أسئلة الدرس المكتوب', qaExtra='سؤال إضافي', tf='صح أو خطأ',
    quizT='اختبر فهمك', quizS='اختر الجواب الصحيح، وستظهر لك العلّة بعد كل سؤال.',
    retry='أعد الاختبار', backLesson='رجوع إلى صفحة الدرس', toQA='راجع الأسئلة والأجوبة', wrongT='أسئلة تحتاج مراجعة',
    slidesT='عرض الشرائح', grid='كل الشرائح', fs='ملء الشاشة', prevS='السابق', nextS='التالي',
    rotate='أدر الهاتف أفقيًا لعرض أوضح',
    textOnlyAr='', mapLang='', skip='تخطَّ إلى المحتوى',
 ),
 'tr': dict(
    brand='Ve Tevâsav bi’l-Hak', series='Tâğutu İnkârın Keyfiyeti Serisi', seriesShort='Tâğutu inkârın keyfiyeti',
    eb='Ve Tevâsav bi’l-Hak · Yeni bir hazırlıkla şer’î dersler',
    lead='Şeyh Muhammed b. Abdülvehhab’ın (rahimehullah) tâğutu inkârın keyfiyeti hakkındaki sözü üzerine beş ders. Her ders için: video, yazılı ders, sunum, etkileşimli harita, soru-cevap ve anladığını ölçen bir test.',
    quote='«Allah’tan başkasına yapılan ibadetin bâtıl olduğuna inanman, onu terk etmen, ondan buğz etmen, ehlini tekfir etmen ve onlara düşmanlık etmendir.»',
    quoteRef='Şeyh Muhammed b. Abdülvehhab, «Ma‘ne’t-Tâğût ve Ruûsu Envâih» risalesi',
    home='Ana sayfa', lessons='Dersler', lesson='Ders', point='husus', of='· Tâğutu inkârın keyfiyeti',
    pointsT='Beş husus', pointsS='Her husus ayrı bir derstir ve sırayla eklenir. Bağlantılar bütün dersler için geçerli kalır.',
    latestT='En son ders', latestS='Videoyla başlayın, sunum ve haritayla tekrar edin, soru-cevap ve testle bitirin.',
    listT='Bölümün dersleri', listS='Dersin sayfasını ve bütün araçlarını açmak için tıklayın.',
    open='Dersi aç', soon='Yakında', live='Yayında',
    tText=('Yazılı ders', 'Delilleriyle tam açıklama; okumak ve basmak için'),
    tSlides=('Sunum', 'Dersin slaytları tek tek'),
    tMap=('Etkileşimli harita', 'Dersi dal dal izleyin'),
    tQA=('Soru-cevap', 'Tekrar soruları ve cevapları'),
    tQuiz=('Kendini dene', 'Çoktan seçmeli test, anında düzeltme'),
    doneWhat=dict(text='Yazılı dersi', slides='Sunumu', map='Haritayı', qa='Soru-cevabı', quiz='Testi', lesson='Bu dersi'),
    doneOff='{x} bitirdim', doneOn='✓ {x} bitirdiniz', doneUndo='Geri almak için tekrar dokunun', doneHint='Dersin bütün araçlarını bitirdiğinizde, dersi tamamladığınızı kaydetmek için buraya dokunun.',
    progReset='Bu cihazda kayıtlı ilerlememi sil', install='Siteyi telefonunuza uygulama olarak yükleyin',
    iosT='iPhone’a yükleme',
    iosIntro='iPhone ve iPad’de yükleme Safari’den üç adımla yapılır:',
    ios1='Safari’nin Paylaş düğmesine dokunun.',
    ios2='Listeden «Ana Ekrana Ekle»yi seçin.',
    ios3='«Ekle»ye dokunun; site simgesiyle uygulamalarınız arasına eklenir, tam ekran açılır ve internetsiz çalışır.',
    iosSafari='Site başka bir tarayıcıda açıksa önce Safari’de açın.',
    themeDark='Gece modu', themeLight='Gündüz modu',
    lsT='Dersi dinle', lsSub='Dersin tamamı sesli.', lsSpeed='Hız',
    spT='Telefonun sesiyle dinle', spSub='Telefonunuz dersi kendi sesiyle okur ve okunan paragraf renklenir. Ayetlerin Arapçası atlanır, meali okunur. Okuma sırasında bir paragrafa dokunarak oradan başlatabilirsiniz.',
    spPlay='Başlat', spPause='Durdur', spNoVoice='Bu cihazda Türkçe ses yok. Telefon ayarlarından (metin okuma) indirebilirsiniz.',
    spUnsup='Tarayıcınız sesli okumayı desteklemiyor. Başka bir tarayıcı deneyin.',
    fsDown='Yazıyı küçült', fsUp='Yazıyı büyüt', fsLabel='Yazı boyutu', tShare=('Paylaşım görseli', 'WhatsApp ve Telegram için dersi açan QR kodlu görsel'),
    tSum=('Yazdırılabilir ders özeti', 'Dersi açan QR kodlu tek sayfa'),
    tSharh=('Kitabın metni ve kelime anlamları', 'Arapça metin paragraf paragraf, Türkçe anlamıyla; kelimeye dokununca anlamı çıkar'),
    sharhSub='Kitabın Arapça metni harfiyen, paragraf paragraf; altında Türkçe anlamı ve garip kelimelerin anlamları',
    sharhHint='Altı noktalı kelimelere dokunun: anlamı ve kaynağı görünür.',
    glHint='Altı noktalı kelimelere dokunun: anlamı görünür.',
    sharhSrc='Metin {b} adlı eserdendir; her paragrafın üstündeki numara: cilt/ sayfa.',
    sharhFn='Kitabın dipnotları (Arapça, kısaltılmış)', sharhGl='Kelimelerin anlamları', sharhGlSrc='Kaynak', sharhLbl='Şerh', sharhTr='Türkçe anlamı',
    chipSum='Özet', sumPrint='Yazdır', sumPdf='PDF indir', sumImg='Görsel indir',
    sumHelp='A4 boyutunda. Ders sayfasını açmak için kodu telefon kamerasıyla okutun.',
    sumHifz='Ezber haritası (PDF)', sumHifzHelp='İki sayfa: harita ve «Ezberini sına». Kodu okutunca etkileşimli harita açılır.',
    sumFootT='Ders sayfası: video, yazılı ders, sunum, harita ve test',
    sumFoot='Dersin sayfasını ve bütün araçlarını açmak için kodu okutun:',
    tVideo=('Ders videosu', 'Dersin tamamını izleyin'),
    chipText='Yazılı', chipSlides='Sunum', chipMap='Harita', chipQA='Soru-cevap', chipQuiz='Test',
    toolsT='Dersin araçları', pathT='Önerilen çalışma yolu',
    path=['Videoyu izleyin ya da yazılı dersi okuyun.', 'Sunumu ve etkileşimli haritayı tekrar edin.', 'Cevabı açmadan önce tekrar sorularını cevaplayın.', 'Kendinizi sınayın, ardından özet ifadeyi ezberleyin.'],
    prev='Önceki ders', next='Sonraki ders',
    noVideo='Bu dersin videosu yakında eklenecek',
    wipBadge='Hazırlanıyor',
    wipNote='Bu dersin videosu hazırlanıyor; inşallah yakında eklenecek. Dersin geri kalanı şimdiden hazır, onunla başlayabilirsiniz:',
    tzSoon='Tanıtım videosu yakında eklenecek',
    tzT='Daha net, daha yakın, daha kolay dersler', tzD='Öğrenmeyi kolaylaştıran yeni hazırlıklarla derslerimizin kalitesini yükseltiyoruz. Kısa tanıtımı izleyin ve paylaşın.',
    foot='Ve Tevâsav bi’l-Hak · Allah’tan faydalı ilim ve salih amel dileriz.',
    sumNote='Basmak ve paylaşmak için özet görseli.', download='Görseli indir',
    toc='İçindekiler', tocShow='İçindekiler',
    textSub='Öğrenci için ayrıntılı ders; Kitap ve Sünnet’ten delilleriyle.',
    textEnd='Okuduktan sonra: soru-cevapla kendinizi gözden geçirin, ardından anladığınızı sınayın.',
    qaT='Soru-cevap', qaS='Önce cevabı düşünün, sonra karşılaştırmak için «Cevabı göster»e basın.',
    qaHint='Tekrar yöntemi: Soruyu okuyun, içinizden ya da sesli cevaplayın, sonra cevabı açın. «Doğru mu, yanlış mı?» sorularında tek kelimeyle yetinmeyip gerekçe gösterin.',
    qaAll='Bütün cevapları göster', qaShow='Cevabı göster', qaCount='{n} soru',
    qaG1='Tekrar soruları', qaG2='Yazılı dersin soruları', qaExtra='Ek soru', tf='Doğru mu, yanlış mı?',
    quizT='Kendini dene', quizS='Doğru cevabı seçin; her sorudan sonra gerekçesi gösterilir.',
    retry='Testi tekrarla', backLesson='Ders sayfasına dön', toQA='Soru-cevaba bak', wrongT='Tekrar edilmesi gereken sorular',
    slidesT='Sunum', grid='Bütün slaytlar', fs='Tam ekran', prevS='Önceki', nextS='Sonraki',
    rotate='Daha net görmek için telefonu yatay çevirin',
    skip='İçeriğe geç',
 ),
}
# الأرقام في الموقع كله إنجليزية (0-9) بطلب صاحب الموقع (22-12-2026)، في العربي والتركي.
DIG = lambda lang, n: str(n)

# ------------------------------------------------------------------ the library: all series
# A series has sections; a section has lessons. Only «حقيقة لا إله إلا الله» has lessons so far:
# its section «صفة الكفر بالطاغوت» holds LESSONS (pages l1/ … l5/ stay where they are, so old links keep working).
# status: 'live' (has lessons) · 'prep' (being prepared) · 'soon' (coming later). To add a series, add a dict here.
CATS = [('aqeedah', 'العقيدة', 'Akide'), ('fiqh', 'الفقه', 'Fıkıh'), ('hadith', 'الحديث', 'Hadis'), ('kabair', 'الكبائر', 'Büyük Günahlar')]
SERIES = [
    dict(slug='la-ilaha', cat='aqeedah', status='live', page='la-ilaha.html',
         ar='حقيقة لا إله إلا الله', tr='Lâ ilâhe illallah’ın Hakikati', byAr='', byTr='', quizAll=True,
         sections=[
            dict(key='taghut', ar='صفة الكفر بالطاغوت', tr='Tâğutu İnkârın Keyfiyeti', lessons=LESSONS),
            dict(key='shurut', ar='شروط لا إله إلا الله', tr='Lâ ilâhe illallah’ın Şartları', lessons=[]),
            dict(key='arkan', ar='أركان التوحيد', tr='Tevhidin Rükünleri', lessons=[]),
            dict(key='nawaqid', ar='نواقض التوحيد', tr='Tevhidin Nâkızları', lessons=[]),
         ]),
    dict(slug='tawhid', cat='aqeedah', status='prep', ar='شرح كتاب التوحيد', tr='Kitâbu’t-Tevhîd Şerhi',
         byAr='للشيخ محمد بن عبد الوهاب رحمه الله', byTr='Şeyh Muhammed b. Abdülvehhab'),
    dict(slug='fiqh-muyassar', cat='fiqh', status='live', page='fiqh-muyassar.html',
         ar='الفقه الميسّر', tr='el-Fıkhu’l-Müyesser', byAr='إعداد نخبة من العلماء', byTr='Bir grup âlimin hazırladığı',
         leadAr='سلسلة في فقه العبادات على كتاب «الفقه الميسّر في ضوء الكتاب والسنة»: الطهارة، والصلاة، والزكاة، والصيام، بالأدلة من غير تعقيد. لكل درس: فيديو، ودرس مكتوب، وعرض شرائح، وخريطة تفاعلية، وأسئلة وأجوبة، واختبار.',
         leadTr='«el-Fıkhu’l-Müyesser fî Dav’i’l-Kitâb ve’s-Sünne» kitabı üzerine ibadet fıkhı serisi: taharet, namaz, zekât ve oruç; delilleriyle ve sade bir dille. Her derste: video, yazılı ders, sunum, etkileşimli harita, soru-cevap ve test.',
         quoteAr='«مَنْ يُرِدِ اللَّهُ بِهِ خَيْرًا يُفَقِّهْهُ فِي الدِّينِ»',
         quoteTr='<span class="ar" lang="ar" dir="rtl">«مَنْ يُرِدِ اللَّهُ بِهِ خَيْرًا يُفَقِّهْهُ فِي الدِّينِ»</span>',
         mealTr='«Allah kime hayır dilerse onu dinde fakih kılar.» (Buhârî, Müslim)',
         sections=[
            dict(key='tahara', ar='كتاب الطهارة', tr='Taharet Kitabı', lessons=FIQH),
            dict(key='salah', ar='كتاب الصلاة', tr='Namaz Kitabı', lessons=[]),
            dict(key='zakah', ar='كتاب الزكاة', tr='Zekât Kitabı', lessons=[]),
            dict(key='siyam', ar='كتاب الصيام', tr='Oruç Kitabı', lessons=[]),
         ]),
    dict(slug='usul-thalatha', cat='aqeedah', status='prep', ar='الأصول الثلاثة', tr='Üç Esas (el-Usûlu’s-Selâse)',
         byAr='للشيخ محمد بن عبد الوهاب رحمه الله', byTr='Şeyh Muhammed b. Abdülvehhab'),
    dict(slug='kabair', cat='kabair', status='prep', ar='شرح كتاب الكبائر', tr='Kitâbu’l-Kebâir Şerhi',
         byAr='للإمام الذهبي رحمه الله', byTr='İmam Zehebî'),
    dict(slug='riyad', cat='hadith', status='soon', ar='رياض الصالحين', tr='Riyâzu’s-Sâlihîn',
         byAr='للإمام النووي رحمه الله', byTr='İmam Nevevî'),
    dict(slug='wajeez', cat='aqeedah', status='soon', ar='شرح كتاب الوجيز في عقيدة السلف', tr='el-Vecîz fî Akîdeti’s-Selef Şerhi', byAr='', byTr=''),
]
MAIN = SERIES[0]                      # the series of the first lessons (la-ilaha.html)
MAIN_PAGE = MAIN['page']

def where_of(L):
    """(series, section) a lesson belongs to"""
    for x in SERIES:
        for sec in x.get('sections', []):
            if any(l is L for l in sec['lessons']): return x, sec
    raise KeyError(L['ar'])

def sect_live(L):
    """the published lessons of the lesson's own section, in order"""
    return [l for l in where_of(L)[1]['lessons'] if l['live']]

def ar_count(n, one, two, few, many):
    """Arabic counted noun: 1 درس واحد، درسان، 3 دروس، 11 درسًا"""
    if n == 1: return one
    if n == 2: return two
    if 3 <= n <= 10: return f'{DIG("ar", n)} {few}'
    return f'{DIG("ar", n)} {many}'

LIB = {
 'ar': dict(title='مكتبة الدروس', hero='ما لا يسع المسلمَ جهلُهُ', nav='السلاسل',
    lead='دروس في العقيدة والفقه والحديث، مكتوبة ومرئية، مع أسئلة واختبار.',
    soonT='قريبًا إن شاء الله',
    search='ابحث في الدروس: كلمة أو عبارة…', noResult='لا نتائج. جرّب كلمة أخرى.', noSearch='تعذّر البحث داخل الدروس الآن. تأكد من الاتصال بالإنترنت وحاول مرة أخرى.',
    inT='نتائج داخل الدروس', inMore='عرض نتائج أكثر', inCount='{n} موضعًا',
    contT='تابع من حيث توقفت', contB='أكمِل',
    seriesT='السلاسل', seriesS='اختر سلسلة لتفتح صفحتها ودروسها.', all='الكل',
    st=dict(live='متاحة', prep='قيد الإعداد الآن', soon='قريبًا إن شاء الله'), stMeta=dict(prep='قيد الإعداد', soon='تبدأ قريبًا'),
    open='افتح السلسلة', latestT='أحدث الدروس', latestS='آخر ما نُشر من السلاسل.', openL='افتح الدرس',
    sectionsT='أقسام السلسلة', sectionsS='تُضاف الأقسام والدروس تباعًا.', sectionSoon='قريبًا',
    sLead='سلسلة في معنى كلمة التوحيد وما يحققها وما ينقضها: صفة الكفر بالطاغوت، وشروط لا إله إلا الله، وأركان التوحيد، ونواقض التوحيد. لكل درس: فيديو، ودرس مكتوب، وعرض شرائح، وخريطة تفاعلية، وأسئلة وأجوبة، واختبار.',
    sQuote='﴿فَاعْلَمْ أَنَّهُ لَا إِلَٰهَ إِلَّا اللَّهُ﴾', sQuoteMeal='',
    section='قسم', toSection='إلى القسم',
 ),
 'tr': dict(title='Ders Kütüphanesi', hero='Her Müslümanın Bilmesi Gerekenler', nav='Seriler',
    lead='Akide, fıkıh ve hadis dersleri: yazılı ve görüntülü, sorular ve testle.',
    soonT='Yakında inşallah',
    search='Derslerde ara: kelime veya ifade…', noResult='Sonuç yok. Başka bir kelime deneyin.', noSearch='Derslerin içinde şu an arama yapılamadı. İnternet bağlantınızı kontrol edip yeniden deneyin.',
    inT='Derslerin içinden sonuçlar', inMore='Daha fazla sonuç göster', inCount='{n} yer',
    contT='Kaldığın yerden devam et', contB='Devam et',
    seriesT='Seriler', seriesS='Sayfasını ve derslerini açmak için bir seri seçin.', all='Tümü',
    st=dict(live='Yayında', prep='Şu an hazırlanıyor', soon='İnşallah yakında'), stMeta=dict(prep='Hazırlanıyor', soon='Yakında başlıyor'),
    open='Seriyi aç', latestT='Son dersler', latestS='Serilerden en son yayınlananlar.', openL='Dersi aç',
    sectionsT='Serinin bölümleri', sectionsS='Bölümler ve dersler sırayla eklenir.', sectionSoon='Yakında',
    sLead='Tevhid kelimesinin anlamı, onu gerçekleştiren ve bozan şeyler üzerine bir seri: tâğutu inkârın keyfiyeti, lâ ilâhe illallah’ın şartları, tevhidin rükünleri ve tevhidin nâkızları. Her derste: video, yazılı ders, sunum, etkileşimli harita, soru-cevap ve test.',
    sQuote='<span class="ar" lang="ar" dir="rtl">﴿فَاعْلَمْ أَنَّهُ لَا إِلَٰهَ إِلَّا اللَّهُ﴾</span>', sQuoteMeal='«Bil ki Allah’tan başka hiçbir ilah yoktur.» (Muhammed, 19)',
    section='Bölüm', toSection='Bölüme git',
 ),
}

def lessons_count(lang, n):
    return ar_count(n, 'درس واحد', 'درسان', 'دروس', 'درسًا') if lang == 'ar' else f'{n} ders'

def published(lang, n):
    if lang == 'ar': return ar_count(n, 'درس واحد منشور', 'درسان منشوران', 'دروس منشورة', 'درسًا منشورًا')
    return f'{n} ders yayında'

def sections_count(lang, n):
    return ar_count(n, 'قسم واحد', 'قسمان', 'أقسام', 'قسمًا') if lang == 'ar' else f'{n} bölüm'

ORN = ''  # backgrounds of .hero/.phead are drawn in CSS (glow + fine dots)
# الأيقونات من مجموعة Solar (رخصة CC BY 4.0، الاسم والرخصة في assets/SOLAR-LICENSE.txt):
# أيقونات المحتوى بنمط «بلونين» (Bold Duotone)، والأزرار الصغيرة (الأسهم والإغلاق وخانة البحث) بنمط الخط (Linear).
I = {
 'text': '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M4.72718 2.73332C5.03258 2.42535 5.46135 2.22456 6.27103 2.11478C7.10452 2.00177 8.2092 2 9.7931 2H14.2069C15.7908 2 16.8955 2.00177 17.729 2.11478C18.5387 2.22456 18.9674 2.42535 19.2728 2.73332C19.5782 3.0413 19.7773 3.47368 19.8862 4.2902C19.9982 5.13073 20 6.24474 20 7.84202L20 18H7.42598C6.34236 18 5.96352 18.0057 5.67321 18.0681C5.15982 18.1785 4.71351 18.4151 4.38811 18.7347C4.27837 18.8425 4.22351 18.8964 4.09696 19.2397C4.02435 19.4367 4 19.5687 4 19.7003V7.84202C4 6.24474 4.00176 5.13073 4.11382 4.2902C4.22268 3.47368 4.42179 3.0413 4.72718 2.73332Z" opacity=".5"/><path fill="currentColor" d="M20.0003 18C19.9985 18.4741 19.9931 18.8868 19.9759 19.25H8.00027C7.58605 19.25 7.25027 19.5858 7.25027 20C7.25027 20.4142 7.58605 20.75 8.00027 20.75H19.7385C19.625 21.0517 19.4704 21.2539 19.2708 21.4141C18.9642 21.66 18.5336 21.8205 17.721 21.9082C16.8843 21.9984 15.7755 22 14.1858 22H9.75515C8.16514 22 7.05572 21.9985 6.21902 21.9082C5.40635 21.8205 4.97576 21.6601 4.66921 21.4141C4.36282 21.1681 4.16325 20.8228 4.05398 20.1709C4.04579 20.122 4.0376 20.0717 4.03054 20.0205C3.99045 19.7292 3.9704 19.5826 4.09695 19.2393C4.22339 18.8962 4.2783 18.8421 4.38796 18.7344C4.71328 18.4149 5.15989 18.1788 5.67312 18.0684C5.96341 18.0059 6.34258 18 7.42605 18H20.0003Z"/><path fill="currentColor" d="M13.0003 9.75C13.4145 9.75 13.7503 10.0858 13.7503 10.5C13.7503 10.9142 13.4145 11.25 13.0003 11.25H8.00027C7.58605 11.25 7.25027 10.9142 7.25027 10.5C7.25027 10.0858 7.58605 9.75 8.00027 9.75H13.0003Z"/><path fill="currentColor" d="M16.0003 6.25C16.4145 6.25 16.7503 6.58579 16.7503 7C16.7503 7.41421 16.4145 7.75 16.0003 7.75H8.00027C7.58605 7.75 7.25027 7.41421 7.25027 7C7.25027 6.58579 7.58605 6.25 8.00027 6.25H16.0003Z"/></svg>',
 'slides': '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M4 10.5V2.75H20V10.5C20 13.5641 20 15.0962 18.9958 16.0481C17.9916 17 16.3753 17 13.1429 17H12.75H11.25H10.8571C7.62465 17 6.00841 17 5.00421 16.0481C4 15.0962 4 13.5641 4 10.5Z" opacity=".5"/><path fill="currentColor" d="M12.75 17V20.5361L14.3359 21.3291C14.7061 21.5144 14.8558 21.9646 14.6709 22.335C14.4857 22.7054 14.0355 22.8559 13.665 22.6709L12 21.8389L10.3359 22.6709C9.96545 22.8561 9.51434 22.7054 9.3291 22.335C9.14421 21.9646 9.29471 21.5143 9.66504 21.3291L11.25 20.5361V17H12.75Z"/><path fill="currentColor" d="M14.4697 7.96973C14.7626 7.67683 15.2374 7.67683 15.5303 7.96973C15.8232 8.26262 15.8232 8.73738 15.5303 9.03027L14.2129 10.3477C14.0679 10.4927 13.9109 10.6491 13.7607 10.7637C13.5848 10.8979 13.3335 11.043 13 11.043C12.6668 11.043 12.4152 10.8988 12.2393 10.7646C12.0891 10.6501 11.9321 10.4927 11.7871 10.3477L11.1768 9.7373C11.1068 9.66733 11.0499 9.61078 11 9.5625C10.9501 9.61078 10.8932 9.66733 10.8232 9.7373L9.53027 11.0303C9.23738 11.3232 8.76262 11.3232 8.46973 11.0303C8.17683 10.7374 8.17683 10.2626 8.46973 9.96973L9.78711 8.65234C9.93205 8.50729 10.0891 8.35088 10.2393 8.23633C10.4152 8.1021 10.6665 7.95703 11 7.95703C11.3335 7.95703 11.5848 8.1021 11.7607 8.23633C11.9109 8.35088 12.0679 8.50729 12.2129 8.65234L12.8232 9.2627C12.8932 9.33267 12.9501 9.38922 13 9.4375C13.0499 9.38922 13.1068 9.33267 13.1768 9.2627L14.4697 7.96973Z"/><path fill="currentColor" d="M22 1.25C22.4142 1.25 22.75 1.58579 22.75 2C22.75 2.41421 22.4142 2.75 22 2.75H2C1.58579 2.75 1.25 2.41421 1.25 2C1.25 1.58579 1.58579 1.25 2 1.25H22Z"/></svg>',
 'map': '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M1.25 14.3887V2C1.25001 1.58593 1.58599 1.25022 2 1.25C2.41421 1.25001 2.75 1.5858 2.75 2V2.88965L2.75488 3.09961C2.79893 4.1209 3.16335 4.68952 3.53418 5.0127C3.95612 5.38027 4.46679 5.5 4.77637 5.5H8.99316C9.40724 5.50016 9.74316 5.83588 9.74316 6.25C9.74316 6.66412 9.40724 6.99984 8.99316 7H4.77637C4.2159 7 3.43913 6.81979 2.75 6.30469V14.3887C2.75 15.5432 3.13868 16.167 3.53418 16.5117C3.95612 16.8793 4.46679 16.999 4.77637 16.999H8.99316C9.40724 16.9992 9.74316 17.3349 9.74316 17.749C9.74316 18.1631 9.40724 18.4989 8.99316 18.499H4.77637C4.16063 18.499 3.28258 18.2829 2.54785 17.6426C1.7867 16.9792 1.25 15.9223 1.25 14.3887Z" opacity=".5"/><path fill="currentColor" d="M15.4629 13.5078C15.8294 13.5397 16.1775 13.6734 16.4609 13.8916C16.5265 13.9421 16.589 14.0003 16.7139 14.1162L16.9658 14.3496C17.3392 14.6963 17.5264 14.8699 17.75 14.9854C17.8727 15.0487 18.0027 15.099 18.1377 15.1348C18.3837 15.1999 18.6478 15.2002 19.1758 15.2002H19.3467C20.5515 15.2002 21.1543 15.2003 21.5459 15.5273C21.5818 15.5573 21.6162 15.5888 21.6484 15.6221C22.0006 15.9857 22.001 16.5453 22.001 17.6641V18.5996C22.001 20.2024 22.0001 21.004 21.4639 21.502C20.9276 21.9997 20.0647 22 18.3389 22H16.5078C14.782 22 13.919 21.9998 13.3828 21.502C12.8467 21.004 12.8467 20.2023 12.8467 18.5996V15.6035C12.8467 15.2285 12.8472 15.041 12.8789 14.8848C13.0187 14.1972 13.5974 13.6591 14.3379 13.5293C14.5061 13.4998 14.7084 13.5 15.1123 13.5C15.2892 13.5 15.3779 13.5004 15.4629 13.5078Z"/><path fill="currentColor" d="M15.4619 2.00781C15.8285 2.03969 16.1765 2.17343 16.46 2.3916C16.5256 2.44214 16.5881 2.50029 16.7129 2.61621L16.9648 2.84961C17.3382 3.19632 17.5255 3.36986 17.749 3.48535C17.8717 3.54871 18.0017 3.59902 18.1367 3.63477C18.3827 3.69988 18.6468 3.7002 19.1748 3.7002H19.3457C20.5505 3.7002 21.1534 3.70032 21.5449 4.02734C21.5808 4.05732 21.6152 4.08876 21.6475 4.12207C21.9996 4.48566 22 5.04534 22 6.16406V7.09961C22 8.70238 21.9991 9.50403 21.4629 10.002C20.9267 10.4997 20.0638 10.5 18.3379 10.5H16.5068C14.781 10.5 13.918 10.4998 13.3818 10.002C12.8457 9.50403 12.8457 8.70227 12.8457 7.09961V4.10352C12.8457 3.72852 12.8462 3.54096 12.8779 3.38477C13.0177 2.69718 13.5964 2.15907 14.3369 2.0293C14.5051 1.99982 14.7074 2 15.1113 2C15.2882 2 15.3769 2.00043 15.4619 2.00781Z"/></svg>',
 'qa': '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 22C17.5228 22 22 17.5228 22 12C22 6.47715 17.5228 2 12 2C6.47715 2 2 6.47715 2 12C2 13.5997 2.37562 15.1116 3.04346 16.4525C3.22094 16.8088 3.28001 17.2161 3.17712 17.6006L2.58151 19.8267C2.32295 20.793 3.20701 21.677 4.17335 21.4185L6.39939 20.8229C6.78393 20.72 7.19121 20.7791 7.54753 20.9565C8.88837 21.6244 10.4003 22 12 22Z" opacity=".5"/><path fill="currentColor" d="M12 15.75C12.4142 15.75 12.75 16.0858 12.75 16.5C12.75 16.9142 12.4142 17.25 12 17.25C11.5858 17.25 11.25 16.9142 11.25 16.5C11.25 16.0858 11.5858 15.75 12 15.75Z"/><path fill="currentColor" d="M12 6.75C13.4497 6.75 14.625 7.92525 14.625 9.375C14.625 10.3383 14.1054 11.18 13.335 11.6357C13.1384 11.7521 12.9759 11.8793 12.8701 12.0039C12.7676 12.1248 12.75 12.2036 12.75 12.25V13.5C12.75 13.9142 12.4142 14.25 12 14.25C11.5858 14.25 11.25 13.9142 11.25 13.5V12.25C11.25 11.7442 11.4715 11.3338 11.7266 11.0332C11.9785 10.7363 12.2928 10.5095 12.5713 10.3447C12.9043 10.1477 13.125 9.78655 13.125 9.375C13.125 8.75368 12.6213 8.25 12 8.25C11.3787 8.25 10.875 8.75368 10.875 9.375C10.875 9.78921 10.5392 10.125 10.125 10.125C9.71079 10.125 9.375 9.78921 9.375 9.375C9.375 7.92525 10.5503 6.75 12 6.75Z"/></svg>',
 'quiz': '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M22 12C22 17.5228 17.5228 22 12 22C6.47715 22 2 17.5228 2 12C2 6.47715 6.47715 2 12 2C17.5228 2 22 6.47715 22 12Z" opacity=".5"/><path fill="currentColor" d="M16.0303 8.96967C16.3232 9.26256 16.3232 9.73744 16.0303 10.0303L11.0303 15.0303C10.7374 15.3232 10.2626 15.3232 9.96967 15.0303L7.96967 13.0303C7.67678 12.7374 7.67678 12.2626 7.96967 11.9697C8.26256 11.6768 8.73744 11.6768 9.03033 11.9697L10.5 13.4393L12.7348 11.2045L14.9697 8.96967C15.2626 8.67678 15.7374 8.67678 16.0303 8.96967Z"/></svg>',
 'sum': '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M3 10C3 6.22876 3 4.34315 4.17157 3.17157C5.34315 2 7.22876 2 11 2H13C16.7712 2 18.6569 2 19.8284 3.17157C21 4.34315 21 6.22876 21 10V14C21 17.7712 21 19.6569 19.8284 20.8284C18.6569 22 16.7712 22 13 22H11C7.22876 22 5.34315 22 4.17157 20.8284C3 19.6569 3 17.7712 3 14V10Z" opacity=".5"/><path fill="currentColor" d="M13 15.25C13.4142 15.25 13.75 15.5858 13.75 16C13.75 16.4142 13.4142 16.75 13 16.75H8C7.58579 16.75 7.25 16.4142 7.25 16C7.25 15.5858 7.58579 15.25 8 15.25H13Z"/><path fill="currentColor" d="M16 11.25C16.4142 11.25 16.75 11.5858 16.75 12C16.75 12.4142 16.4142 12.75 16 12.75H8C7.58579 12.75 7.25 12.4142 7.25 12C7.25 11.5858 7.58579 11.25 8 11.25H16Z"/><path fill="currentColor" d="M16 7.25C16.4142 7.25 16.75 7.58579 16.75 8C16.75 8.41421 16.4142 8.75 16 8.75H8C7.58579 8.75 7.25 8.41421 7.25 8C7.25 7.58579 7.58579 7.25 8 7.25H16Z"/></svg>',
 'share': '<svg viewBox="0 0 24 24"><g fill="currentColor" opacity=".5"><path d="M8.46752 12.9538C8.69332 12.6067 9.1584 12.5084 9.5056 12.7341C11.4412 13.9922 13.3767 15.2504 15.3122 16.5085C15.6595 16.7342 15.7577 17.1993 15.532 17.5466C15.3061 17.8936 14.842 17.992 14.4949 17.7663C12.5592 16.5081 10.6229 15.2501 8.68724 13.9919C8.34017 13.7661 8.24183 13.301 8.46752 12.9538Z"/><path d="M8.46716 11.046C8.24165 10.6988 8.34059 10.2338 8.6878 10.0081C10.6234 8.75003 12.559 7.49199 14.4945 6.23388C14.8418 6.00814 15.3067 6.10723 15.5324 6.45452C15.7579 6.80178 15.6594 7.26586 15.3122 7.49152C13.3765 8.74972 11.4408 10.0085 9.50505 11.2667C9.15778 11.4922 8.69284 11.3932 8.46716 11.046Z"/></g><path fill="currentColor" d="M17 15.25C18.7949 15.25 20.25 16.7051 20.25 18.5C20.25 20.2949 18.7949 21.75 17 21.75C15.2051 21.75 13.75 20.2949 13.75 18.5C13.75 16.7051 15.2051 15.25 17 15.25Z"/><path fill="currentColor" d="M7 8.75C8.79493 8.75 10.25 10.2051 10.25 12C10.25 13.7949 8.79493 15.25 7 15.25C5.20507 15.25 3.75 13.7949 3.75 12C3.75 10.2051 5.20507 8.75 7 8.75Z"/><path fill="currentColor" d="M17 2.25C18.7949 2.25 20.25 3.70507 20.25 5.5C20.25 7.29493 18.7949 8.75 17 8.75C15.2051 8.75 13.75 7.29493 13.75 5.5C13.75 3.70507 15.2051 2.25 17 2.25Z"/></svg>',
 'video': '<svg viewBox="0 0 24 24"><path fill="currentColor" fill-rule="evenodd" d="M12 22C17.5228 22 22 17.5228 22 12C22 6.47715 17.5228 2 12 2C6.47715 2 2 6.47715 2 12C2 17.5228 6.47715 22 12 22Z" clip-rule="evenodd" opacity=".5"/><path fill="currentColor" d="M15.4137 13.059L10.6935 15.8458C9.93371 16.2944 9 15.7105 9 14.7868V9.21316C9 8.28947 9.93371 7.70561 10.6935 8.15419L15.4137 10.941C16.1954 11.4026 16.1954 12.5974 15.4137 13.059Z"/></svg>',
}

# ------------------------------------------------------------------ helpers
PRELOAD = {'ar': ['readex-pro-arabic-wght-normal.woff2', 'noto-naskh-arabic-arabic-wght-normal.woff2'],
           'tr': ['readex-pro-latin-wght-normal.woff2', 'readex-pro-latin-ext-wght-normal.woff2'],
           # الخريطة العربية: المسافة بين الكلمات من ملف الحروف اللاتينية، فإن تأخّر نزل أحد زرَّي البداية إلى سطر ثانٍ ثم عاد وقفزت الصفحة
           'map': ['readex-pro-arabic-wght-normal.woff2', 'readex-pro-latin-wght-normal.woff2', 'noto-naskh-arabic-arabic-wght-normal.woff2']}
def preload(lang, u):
    return '\n'.join(f'<link rel="preload" href="{u}assets/fonts/{f}" as="font" type="font/woff2" crossorigin>' for f in PRELOAD[lang])

def up(depth): return '../' * depth

def og_tags(lang, title, desc, image=None):
    img, w, h = (SITE + 'media/' + image, 1080, 1080) if image else (SITE + 'media/og.jpg', 1200, 630)
    return f'''<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{E(S[lang]['brand'])}">
<meta property="og:locale" content="{'ar_AR' if lang == 'ar' else 'tr_TR'}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="{w}">
<meta property="og:image:height" content="{h}">
<meta name="twitter:card" content="{'summary' if image else 'summary_large_image'}">'''

def app_tags(lang, root):
    """Installable app (manifest) and offline support (service worker) for every page.
    A few seconds after the page is ready, the rest of the library in this language is saved quietly for offline use (not on
    data-saver or a 2G connection); this is asked for again if a new version takes over while the page is open. `first` is
    the last lesson opened, then those with progress: they come first once the library is too large to save whole (sw_template.js)."""
    man = f'{root}manifest.webmanifest' if lang == 'ar' else f'{root}tr/manifest.webmanifest'
    return f'''<link rel="manifest" href="{man}">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="{E(S[lang]['brand'])}">
<script>if ('serviceWorker' in navigator) addEventListener('load', () => {{ const sw = navigator.serviceWorker; sw.register('{root}sw.js').catch(() => {{}});
  const save = () => setTimeout(() => {{ const c = navigator.connection; if (c && (c.saveData || /2g/.test(c.effectiveType || ''))) return;
    const get = k => {{ try {{ return JSON.parse(localStorage.getItem(k)) || {{}}; }} catch (e) {{ return {{}}; }} }};
    const first = [get('wt.last.{lang}').n, ...Object.keys(get('wt.progress.v1'))].map(Number).filter(Boolean);
    sw.ready.then(r => r.active && r.active.postMessage({{ type: 'warm', lang: '{lang}', first }})).catch(() => {{}}); }}, 6000);
  save(); sw.addEventListener('controllerchange', save); }});</script>'''

# applies the student's saved day/night choice before first paint, so the page never flashes the other scheme
THEME_BOOT = "<script>try{var t=localStorage.getItem('wt.theme');if(t==='dark'||t==='light')document.documentElement.dataset.theme=t}catch(e){}</script>"

THEME_I = ('<svg class="i-moon" aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" fill-rule="evenodd" d="M22 12C22 17.5228 17.5228 22 12 22C10.8358 22 9.71801 21.801 8.67887 21.4353C8.24138 20.3767 8 19.2165 8 18C8 15.7787 8.80467 13.7455 10.1384 12.1757C11.31 13.8814 13.2744 15 15.5 15C17.8615 15 19.9289 13.7406 21.0672 11.8568C21.3065 11.4608 22 11.5373 22 12Z" clip-rule="evenodd" opacity=".5"/><path fill="currentColor" d="M2 12C2 16.3586 4.78852 20.0659 8.67887 21.4353C8.24138 20.3768 8 19.2166 8 18C8 15.7788 8.80467 13.7455 10.1384 12.1758C9.42027 11.1303 9 9.86422 9 8.5C9 6.13845 10.2594 4.07105 12.1432 2.93276C12.5392 2.69347 12.4627 2 12 2C6.47715 2 2 6.47715 2 12Z"/></svg>'
           '<svg class="i-sun" aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" d="M17 12C17 14.7614 14.7614 17 12 17C9.23858 17 7 14.7614 7 12C7 9.23858 9.23858 7 12 7C14.7614 7 17 9.23858 17 12Z"/><path fill="currentColor" fill-rule="evenodd" d="M12 1.25C12.4142 1.25 12.75 1.58579 12.75 2V4C12.75 4.41421 12.4142 4.75 12 4.75C11.5858 4.75 11.25 4.41421 11.25 4V2C11.25 1.58579 11.5858 1.25 12 1.25ZM1.25 12C1.25 11.5858 1.58579 11.25 2 11.25H4C4.41421 11.25 4.75 11.5858 4.75 12C4.75 12.4142 4.41421 12.75 4 12.75H2C1.58579 12.75 1.25 12.4142 1.25 12ZM19.25 12C19.25 11.5858 19.5858 11.25 20 11.25H22C22.4142 11.25 22.75 11.5858 22.75 12C22.75 12.4142 22.4142 12.75 22 12.75H20C19.5858 12.75 19.25 12.4142 19.25 12ZM12 19.25C12.4142 19.25 12.75 19.5858 12.75 20V22C12.75 22.4142 12.4142 22.75 12 22.75C11.5858 22.75 11.25 22.4142 11.25 22V20C11.25 19.5858 11.5858 19.25 12 19.25Z" clip-rule="evenodd"/><g fill="currentColor" opacity=".5"><path d="M3.66919 3.7156C3.94869 3.4099 4.42309 3.38867 4.72879 3.66817L6.95081 5.69975C7.25651 5.97925 7.27774 6.45365 6.99824 6.75935C6.71874 7.06505 6.24434 7.08629 5.93865 6.80679L3.71663 4.7752C3.41093 4.4957 3.38969 4.0213 3.66919 3.7156Z"/><path d="M20.3319 3.7156C20.6114 4.0213 20.5902 4.4957 20.2845 4.7752L18.0624 6.80679C17.7567 7.08629 17.2823 7.06505 17.0028 6.75935C16.7233 6.45365 16.7446 5.97925 17.0503 5.69975L19.2723 3.66817C19.578 3.38867 20.0524 3.4099 20.3319 3.7156Z"/><path d="M17.0261 17.0247C17.319 16.7318 17.7938 16.7319 18.0867 17.0248L20.3087 19.2471C20.6016 19.54 20.6016 20.0148 20.3087 20.3077C20.0158 20.6006 19.5409 20.6006 19.248 20.3076L17.026 18.0854C16.7331 17.7924 16.7332 17.3176 17.0261 17.0247Z"/><path d="M6.97521 17.0249C7.2681 17.3177 7.2681 17.7926 6.97521 18.0855L4.75299 20.3077C4.46009 20.6006 3.98522 20.6006 3.69233 20.3077C3.39943 20.0148 3.39943 19.54 3.69233 19.2471L5.91455 17.0248C6.20744 16.732 6.68232 16.732 6.97521 17.0249Z"/></g></svg>')

def theme_btn(lang):
    s = S[lang]
    return f'<button class="tbtn" id="themeBtn" type="button" aria-label="{E(s["themeDark"])}" title="{E(s["themeDark"])}" data-dark="{E(s["themeDark"])}" data-light="{E(s["themeLight"])}">{THEME_I}</button>'

def bar_color(light, dark):
    """لون شريط المتصفح في الجوال: يتبع الوضع الفاتح والداكن، ويغمق مع شاشة الدخول."""
    return ('<meta name="theme-color" content="' + light + '"><script>(function(){var r=document.documentElement,q=matchMedia("(prefers-color-scheme: dark)"),'
            'm=document.querySelector("meta[name=theme-color]");function f(){m.content=r.classList.contains("gated")?"#0F1312":'
            '(r.dataset.theme||(q.matches?"dark":"light"))==="dark"?"' + dark + '":"' + light + '"}f();'
            'new MutationObserver(f).observe(r,{attributes:true,attributeFilter:["data-theme","class"]});'
            'if(q.addEventListener)q.addEventListener("change",f)})()</script>')

BAR_COLOR = bar_color('#F4F1E8', '#121310')

def head(lang, title, depth, desc='', extra='', image=None):
    d = 'rtl' if lang == 'ar' else 'ltr'
    u = up(depth)
    return f'''<!DOCTYPE html>
<html lang="{lang}" dir="{d}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{THEME_BOOT}
{gate.tags(lang, u)}
<title>{E(title)}</title>
<meta name="description" content="{E(desc or S[lang]['lead'])}">
{og_tags(lang, title, desc or S[lang]['lead'], image)}
{BAR_COLOR}
{app_tags(lang, u)}
<link rel="icon" href="{u}media/logo-160.webp" type="image/webp">
<link rel="apple-touch-icon" href="{u}media/apple-touch-icon.png">
{preload(lang, u)}
<link rel="stylesheet" href="{u}assets/fonts.css">
<link rel="stylesheet" href="{u}assets/site.css">{extra}
</head>
<body tabindex="-1">
<a class="skip" href="#main">{S[lang]['skip']}</a>
'''

CRUMBS = {'ar': 'مسار الصفحة', 'tr': 'Sayfa yolu'}   # أسماء لا تظهر: يقرؤها قارئ الشاشة بلغة الصفحة
CLOSE = {'ar': 'إغلاق', 'tr': 'Kapat'}

def bar(lang, depth, other, active=-1):
    """other: href to the same page in the other language (relative to this page).
    active: the current section, numbered as in hx_nav (0 home, 1 series, 2 tasks, 3 hadith; -1 none)."""
    cur = lambda i: ' aria-current="page"' if i == active else ''
    s, u = S[lang], up(depth)
    olang = 'tr' if lang == 'ar' else 'ar'
    olabel = 'TR' if lang == 'ar' else 'AR'   # زر مختصر؛ الاسم الكامل في aria-label
    olong = 'Türkçe sürüm' if lang == 'ar' else 'النسخة العربية'
    return f'''<header class="bar"><div class="wrap">
  <a class="brand" href="{home_of(lang, depth)}"><img src="{root_up(lang, depth)}media/logo-160.webp" alt="{E(s['brand'])}" width="160" height="148"><span>{E(s['brand'])}</span></a>
  <nav aria-label="{E(s['home'])}"><a class="hide-s" href="{home_of(lang, depth)}"{cur(0)}>{E(s['home'])}</a><a class="hide-s" href="{home_of(lang, depth)}#series"{cur(1)}>{E(LIB[lang]['nav'])}</a>{tasks_link(lang, depth, cur(2))}{hadith_link(lang, depth, cur(3))}{theme_btn(lang)}<a class="lang" lang="{olang}" hreflang="{olang}" href="{other}" aria-label="{olabel} · {olong}" title="{olong}">{olabel}</a></nav>
</div></header>
'''

TASK_I = '<svg aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" d="M21 15.9983V9.99826C21 7.16983 21 5.75562 20.1213 4.87694C19.3529 4.10856 18.175 4.01211 16 4H8C5.82497 4.01211 4.64706 4.10856 3.87868 4.87694C3 5.75562 3 7.16983 3 9.99826V15.9983C3 18.8267 3 20.2409 3.87868 21.1196C4.75736 21.9983 6.17157 21.9983 9 21.9983H15C17.8284 21.9983 19.2426 21.9983 20.1213 21.1196C21 20.2409 21 18.8267 21 15.9983Z" opacity=".5"/><path fill="currentColor" d="M14.4883 10.4521C14.791 10.1696 15.2652 10.1857 15.5479 10.4883C15.8304 10.791 15.8143 11.2652 15.5117 11.5479L11.2256 15.5479C10.9374 15.8168 10.4903 15.8168 10.2021 15.5479L8.48828 13.9482C8.18548 13.6656 8.16953 13.1915 8.45215 12.8887C8.73475 12.5859 9.2089 12.569 9.51172 12.8516L10.7139 13.9736L14.4883 10.4521Z"/><path fill="currentColor" d="M14.5 2C15.3284 2 16 2.67157 16 3.5V4.5C16 5.32843 15.3284 6 14.5 6H9.5C8.67157 6 8 5.32843 8 4.5V3.5C8 2.67157 8.67157 2 9.5 2H14.5Z"/></svg>'

def tasks_link(lang, depth, cur=''):
    if not HAS_TASKS: return ''
    lb = E(TS[lang]['nav'])
    return f'<a class="tasks-nav" href="{home_of(lang, depth)[:-len("index.html")]}tasks.html" aria-label="{lb}" title="{lb}"{cur}>{TASK_I}<span class="nvt">{lb}</span></a>'

HAD_I = '<svg aria-hidden="true" viewBox="0 0 24 24"><circle cx="11.5" cy="11.5" r="9.5" fill="currentColor" opacity=".3"/><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="1.5"><circle cx="11.5" cy="11.5" r="9.5"/><path d="M18.2168 18.2178L21.9994 22.0004"/></g></svg>'

def hadith_link(lang, depth, cur=''):
    lb = E(HAD[lang]['nav'])
    return f'<a class="tasks-nav had-nav" href="{home_of(lang, depth)[:-len("index.html")]}hadith.html" aria-label="{lb}" title="{lb}"{cur}>{HAD_I}<span class="nvt">{lb}</span></a>'

def root_up(lang, depth):
    return up(depth)

def home_of(lang, depth):
    return up(depth - (1 if lang == 'tr' else 0)) + 'index.html'

def series_of(lang, depth):
    """link to the page of the series the current lessons belong to"""
    return up(depth - (1 if lang == 'tr' else 0)) + MAIN_PAGE

def footer(lang, depth):
    s, u = S[lang], up(depth)
    return f'''<footer><div class="wrap"><div class="f1"><img src="{u}media/logo-160.webp" alt="" width="160" height="148" loading="lazy"><span>{E(s['foot'])}</span></div><span class="flinks"><a href="{home_of(lang, depth)}">{E(LIB[lang]['title'])}</a><a href="{home_of(lang, depth)[:-len('index.html')]}privacy.html">{'سياسة الخصوصية' if lang == 'ar' else 'Gizlilik Politikası'}</a><a href="{home_of(lang, depth)[:-len('index.html')]}credits.html">{E(CREDITS[lang]['foot'])}</a></span></div><div class="wrap app-cta" id="appCta" hidden><button class="btn line" id="installBtn" type="button" hidden>{E(s['install'])}</button><button class="btn line" id="iosBtn" type="button" hidden>{E(s['install'])}</button></div>{ios_dialog(lang)}</footer>
'''

IOS_I = dict(
    share='<svg aria-hidden="true" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"><path d="M3 15C3 17.8284 3 19.2426 3.87868 20.1213C4.75736 21 6.17157 21 9 21H15C17.8284 21 19.2426 21 20.1213 20.1213C21 19.2426 21 17.8284 21 15"/><path d="M12 16V3M8 7.375L12 3L16 7.375"/></g></svg>',
    add='<svg aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" d="M12 22C7.28595 22 4.92893 22 3.46447 20.5355C2 19.0711 2 16.714 2 12C2 7.28595 2 4.92893 3.46447 3.46447C4.92893 2 7.28595 2 12 2C16.714 2 19.0711 2 20.5355 3.46447C22 4.92893 22 7.28595 22 12C22 16.714 22 19.0711 20.5355 20.5355C19.0711 22 16.714 22 12 22Z" opacity=".5"/><path fill="currentColor" d="M12 8.25C12.4142 8.25 12.75 8.58579 12.75 9V11.25H15C15.4142 11.25 15.75 11.5858 15.75 12C15.75 12.4142 15.4142 12.75 15 12.75H12.75L12.75 15C12.75 15.4142 12.4142 15.75 12 15.75C11.5858 15.75 11.25 15.4142 11.25 15V12.75H9C8.58579 12.75 8.25 12.4142 8.25 12C8.25 11.5858 8.58579 11.25 9 11.25H11.25L11.25 9C11.25 8.58579 11.5858 8.25 12 8.25Z"/></svg>',
    ok='<svg aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" d="M22 12C22 17.5228 17.5228 22 12 22C6.47715 22 2 17.5228 2 12C2 6.47715 6.47715 2 12 2C17.5228 2 22 6.47715 22 12Z" opacity=".5"/><path fill="currentColor" d="M16.0303 8.96967C16.3232 9.26256 16.3232 9.73744 16.0303 10.0303L11.0303 15.0303C10.7374 15.3232 10.2626 15.3232 9.96967 15.0303L7.96967 13.0303C7.67678 12.7374 7.67678 12.2626 7.96967 11.9697C8.26256 11.6768 8.73744 11.6768 9.03033 11.9697L10.5 13.4393L12.7348 11.2045L14.9697 8.96967C15.2626 8.67678 15.7374 8.67678 16.0303 8.96967Z"/></svg>')

def ios_dialog(lang):
    """Illustrated add-to-home-screen steps for iPhone/iPad, opened from the footer install button."""
    s = S[lang]
    steps = ''.join(f'<li><span class="ic">{IOS_I[i]}</span><span>{E(s[k])}</span></li>'
                    for i, k in (('share', 'ios1'), ('add', 'ios2'), ('ok', 'ios3')))
    return f'''<dialog id="iosDlg" aria-labelledby="iosDlgT">
  <div class="dbar"><span id="iosDlgT">{E(s['iosT'])}</span><button id="iosDlgX" aria-label="{CLOSE[lang]}">×</button></div>
  <div class="ios-in"><p>{E(s['iosIntro'])}</p><ol class="ios-steps">{steps}</ol><p class="ios-note">{E(s['iosSafari'])}</p></div>
</dialog>
'''

def dialog(lang):
    s = S[lang]
    return f'''<dialog id="dlg" aria-labelledby="dlgT">
  <div class="dbar"><span id="dlgT"></span><button id="dlgX" aria-label="{CLOSE[lang]}">×</button></div>
  <img id="dlgImg" alt="">
  <p class="dnote"><span>{E(s['sumNote'])}</span><a class="btn line" id="dlgDl" href="#" download>{E(s['download'])}</a></p>
</dialog>
'''

def done_btn(lang, n, k, cls='donebtn'):
    """A button the student presses to record that they finished a tool (or the whole lesson)."""
    s = S[lang]; x = s['doneWhat'][k]
    off, on = s['doneOff'].format(x=x), s['doneOn'].format(x=x)
    return f'<button class="{cls}" type="button" data-done="{n}:{k}" data-off="{E(off)}" data-on="{E(on)}" title="{E(s["doneUndo"])}" aria-pressed="false">{E(off)}</button>'

LISTEN_CSS = """<style>
.listen{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:14px 16px;margin:0 0 18px}
.listen h2{font-family:var(--uf);font-size:17px;margin:0 0 2px;color:var(--ink)}
.listen p{font-family:var(--uf);font-size:14px;color:var(--muted);margin:0 0 10px}
.listen audio{width:100%;display:block}
.listen .sp{display:flex;align-items:center;gap:6px;margin-top:10px;font-family:var(--uf);font-size:14px;color:var(--muted);flex-wrap:wrap}
.listen .sp button{min-height:36px;min-width:52px;border-radius:3px;border:1px solid var(--line2);background:transparent;color:var(--ink);font:inherit;cursor:pointer}
.listen .sp button[aria-pressed=true]{background:var(--primary);color:var(--on-primary);border-color:var(--primary)}
</style>"""
# إذا ضُغط «تشغيل» والاتصال مقطوع يعطّل المتصفح المشغّل نهائيًا؛ إعادة src ترجعه إلى حاله الأول بلا تحميل، فتعمل الضغطة التالية
LISTEN_JS = """<script>(function(){var b=document.querySelector('.listen');if(!b)return;var a=b.querySelector('audio'),asked=0;
a.addEventListener('play',function(){asked=1});
a.addEventListener('error',function(){if(!asked)return;asked=0;var r=a.playbackRate,t=a.currentTime;a.src=a.src;a.playbackRate=a.defaultPlaybackRate=r;if(t)a.currentTime=t});
b.querySelectorAll('.sp button').forEach(function(x){x.addEventListener('click',function(){a.playbackRate=+x.dataset.r;
b.querySelectorAll('.sp button').forEach(function(y){y.setAttribute('aria-pressed',y===x)})})})})();</script>"""

def listen_box(lang, L, P):
    """شريط «استمع إلى الدرس» أعلى صفحة النص، إن وُجد التسجيل الصوتي للدرس بهذه اللغة."""
    f = f'listen/{L["slug"]}-{lang}.mp3'
    if not os.path.exists(os.path.join(ROOT, 'media', f)):
        return speak_box(lang) if L['slug'] in SPEAK_LESSONS else ''
    s = S[lang]
    sp = ''.join(f'<button type="button" data-r="{r}" aria-pressed="{str(r == 1).lower()}">{DIG(lang, str(r)).replace('.', '٫') if lang == 'ar' else r}×</button>' for r in (0.75, 1, 1.25, 1.5))
    return (LISTEN_CSS + f'<div class="listen"><h2>{E(s["lsT"])}</h2><p>{E(s["lsSub"])}</p>'
            f'<audio controls preload="none" src="{P["media"]}{f}"></audio>'
            f'<div class="sp" role="group" aria-label="{E(s["lsSpeed"])}"><span>{E(s["lsSpeed"])}:</span>{sp}</div></div>' + LISTEN_JS)

# ---- قراءة الهاتف: صوت الهاتف نفسه يقرأ الدرس (مجاني، بلا تسجيل). الدروس المفعّلة:
SPEAK_LESSONS = {'l2'}
SPEAK_CSS = """<style>
.spk .row{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.spk .pp{display:inline-flex;align-items:center;gap:8px;min-height:46px;padding:0 20px;border-radius:3px;border:0;background:var(--primary);color:var(--on-primary);font:600 16px var(--uf);cursor:pointer}
.spk .pp svg{width:18px;height:18px}.spk .pp .i2{display:none}.spk .pp[aria-pressed=true] .i1{display:none}.spk .pp[aria-pressed=true] .i2{display:inline}
.spk .pp:disabled{opacity:.5;cursor:default}
.spk .msg{margin:10px 0 0;color:var(--rubric);font-weight:600}
.spk-fab{position:fixed;bottom:18px;inset-inline-start:50%;transform:translateX(-50%);z-index:50;display:none;align-items:center;gap:8px;min-height:50px;padding:0 22px;border-radius:3px;border:0;background:var(--primary);color:var(--on-primary);font:600 16px var(--uf);box-shadow:0 8px 24px rgba(20,24,26,.25);cursor:pointer}
html[dir=rtl] .spk-fab{transform:translateX(50%)}.spk-fab svg{width:18px;height:18px}.spk-fab.on{display:inline-flex}
.spk-on{background:var(--primary-soft);border-radius:3px;box-shadow:0 0 0 6px var(--primary-soft);transition:background .2s}
</style>"""
SPEAK_JS = r"""<script>(function(){var B=document.querySelector('.spk');if(!B)return;
var S=window.speechSynthesis,LG=B.dataset.lang,TAG=LG==='ar'?'ar-SA':'tr-TR',msg=B.querySelector('.msg'),pb=B.querySelector('.pp'),lb=pb.querySelector('.lb');
function say(t){msg.textContent=t;msg.hidden=false}
if(!S||!window.SpeechSynthesisUtterance){say(B.dataset.unsup);pb.disabled=true;return}
var art=document.querySelector('article.prose'),SEL='h2,h3,h4,p,li,dt,dd',SKIP='.spk,.listen,.hint,.fs-ctl,.endcta',
U=[],qi=0,tok=0,on=false,rate=1,cur=null,voice=null;
function txt(e){var c=e.cloneNode(true);c.querySelectorAll('.ayah').forEach(function(a){a.replaceWith('\u0001')});
var t=c.textContent.replace(/\[[^\]\n]{1,40}\]/g,' ').replace(/\(\s*\)/g,' ');
t=LG==='ar'?t.replace(/ﷺ/g,' صلى الله عليه وسلم '):t.replace(/ﷺ/g,' sallallahu aleyhi ve sellem ').replace(/\bb\.\s/g,'bin ');
return t.replace(/\s+/g,' ').trim()}
function units(){U=[].filter.call(art.querySelectorAll(SEL),function(e){return !e.closest(SKIP)&&!e.querySelector(SEL)&&/[^\s\u0001]/.test(txt(e))})}
function cut(s){var o=[];while(s.length>260){var j=Math.max(s.lastIndexOf('،',240),s.lastIndexOf(',',240));if(j<80)j=s.lastIndexOf(' ',240);if(j<80)j=240;o.push(s.slice(0,j+1));s=s.slice(j+1).trim()}if(s)o.push(s);return o}
function chunks(t){var o=[];t.split('\u0001').forEach(function(p,k){if(k)o.push(null);(p.match(/[^.!?؟؛]+[.!?؟؛]*|[.!?؟؛]+/g)||[]).forEach(function(x){x=x.trim();if(/[A-Za-zÀ-ɏء-ي0-90-9]/.test(x))o=o.concat(cut(x))})});return o}
function pick(){var v=S.getVoices(),m=v.filter(function(x){return (x.lang||'').toLowerCase().indexOf(LG)===0});
voice=m.filter(function(x){return x.localService})[0]||m[0]||null;return v.length>0&&m.length===0}
function mark(i){if(cur)cur.classList.remove('spk-on');cur=U[i]||null;if(cur){cur.classList.add('spk-on');cur.scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})}}
var fab=B.querySelector('.spk-fab');document.body.appendChild(fab);fab.addEventListener('click',function(){stop(false)});
function ui(){pb.setAttribute('aria-pressed',on);lb.textContent=on?B.dataset.pause:B.dataset.play;fab.classList.toggle('on',on)}
function stop(end){tok++;on=false;try{S.cancel()}catch(e){}if(end){qi=0;mark(-1)}ui()}
function play(i){var my=++tok;try{S.cancel()}catch(e){}on=true;ui();
(function unit(i){if(my!==tok)return;if(i>=U.length){stop(true);return}qi=i;mark(i);var C=chunks(txt(U[i])),k=0;
(function next(){if(my!==tok)return;if(k>=C.length){setTimeout(function(){unit(i+1)},250);return}var c=C[k++];
if(c===null){setTimeout(next,900);return}
var u=new SpeechSynthesisUtterance(c);u.lang=TAG;if(voice)u.voice=voice;u.rate=rate;
u.onend=function(){if(my===tok)next()};
u.onerror=function(e){if(my!==tok||e.error==='interrupted'||e.error==='canceled')return;
if(/not-allowed|unavailable/.test(e.error||'')){stop(false);say(B.dataset.novoice);return}next()};
S.speak(u)})()})(i)}
pb.addEventListener('click',function(){if(on){stop(false);return}msg.hidden=true;
if(pick()){say(B.dataset.novoice);return}
try{var w=new SpeechSynthesisUtterance(' ');w.volume=0;S.speak(w)}catch(e){}
units();play(qi<U.length?qi:0)});
if(S.addEventListener)S.addEventListener('voiceschanged',pick);
art.addEventListener('click',function(e){if(!on||e.target.closest('button,a,input,.spk'))return;var el=e.target.closest(SEL),i=U.indexOf(el);if(i>=0)play(i)});
B.querySelectorAll('.sp button').forEach(function(x){x.addEventListener('click',function(){rate=+x.dataset.r;
B.querySelectorAll('.sp button').forEach(function(y){y.setAttribute('aria-pressed',y===x)});if(on)play(qi)})});
window.addEventListener('pagehide',function(){try{S.cancel()}catch(e){}});
})();</script>"""

def speak_box(lang):
    s = S[lang]
    sp = ''.join(f'<button type="button" data-r="{r}" aria-pressed="{str(r == 1).lower()}">{DIG(lang, str(r)).replace('.', '٫') if lang == 'ar' else r}×</button>' for r in (0.75, 1, 1.25, 1.5))
    i1 = '<svg class="i1" aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" d="M20.4086 9.35258C22.5305 10.5065 22.5305 13.4935 20.4086 14.6474L7.59662 21.6145C5.53435 22.736 3 21.2763 3 18.9671L3 5.0329C3 2.72368 5.53435 1.26402 7.59661 2.38548L20.4086 9.35258Z"/></svg>'
    i2 = '<svg class="i2" aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" d="M2 6C2 4.11438 2 3.17157 2.58579 2.58579C3.17157 2 4.11438 2 6 2C7.88562 2 8.82843 2 9.41421 2.58579C10 3.17157 10 4.11438 10 6V18C10 19.8856 10 20.8284 9.41421 21.4142C8.82843 22 7.88562 22 6 22C4.11438 22 3.17157 22 2.58579 21.4142C2 20.8284 2 19.8856 2 18V6Z"/><path fill="currentColor" d="M14 6C14 4.11438 14 3.17157 14.5858 2.58579C15.1716 2 16.1144 2 18 2C19.8856 2 20.8284 2 21.4142 2.58579C22 3.17157 22 4.11438 22 6V18C22 19.8856 22 20.8284 21.4142 21.4142C20.8284 22 19.8856 22 18 22C16.1144 22 15.1716 22 14.5858 21.4142C14 20.8284 14 19.8856 14 18V6Z"/></svg>'
    return (LISTEN_CSS + SPEAK_CSS + f'<div class="listen spk" data-lang="{lang}" data-play="{E(s["spPlay"])}" data-pause="{E(s["spPause"])}" '
            f'data-novoice="{E(s["spNoVoice"])}" data-unsup="{E(s["spUnsup"])}"><h2>{E(s["spT"])}</h2><p>{E(s["spSub"])}</p>'
            f'<div class="row"><button type="button" class="pp" aria-pressed="false">{i1}{i2}<span class="lb">{E(s["spPlay"])}</span></button></div>'
            f'<div class="sp" role="group" aria-label="{E(s["lsSpeed"])}"><span>{E(s["lsSpeed"])}:</span>{sp}</div>'
            f'<p class="msg" role="status" hidden></p><button type="button" class="spk-fab">{i2.replace(' class="i2"', '')}{E(s["spPause"])}</button></div>' + SPEAK_JS)

def fs_ctl(lang):
    s = S[lang]; a = 'أ' if lang == 'ar' else 'A'
    return f'<div class="fs-ctl" role="group" aria-label="{E(s["fsLabel"])}"><button type="button" data-fs="-1" aria-label="{E(s["fsDown"])}" title="{E(s["fsDown"])}">{a}<small>−</small></button><button type="button" data-fs="1" aria-label="{E(s["fsUp"])}" title="{E(s["fsUp"])}">{a}<small>+</small></button></div>'

def tool(icon, label, href, primary=False, data_img=None, title=None):
    b, sm = label
    cls = 'tool' + (' primary' if primary else '')
    if data_img:
        return f'<button class="{cls}" data-img="{data_img}" data-title="{E(title or b)}"><span class="ic">{I[icon]}</span><span><b>{E(b)}</b><small>{E(sm)}</small></span></button>'
    return f'<a class="{cls}" href="{href}"><span class="ic">{I[icon]}</span><span><b>{E(b)}</b><small>{E(sm)}</small></span></a>'

def ayahify(h):
    return re.sub(r'(﴿[^﴾]*﴾)', r'<span class="ayah" lang="ar">\1</span>', h)

def arabify(h):
    """In Turkish pages: mark quoted Arabic (hadith, sayings) so it gets an Arabic font and direction."""
    return re.sub(r'«([^«»<]*[\u0600-\u06FF][^«»<]*)»', r'<span class="ar" lang="ar" dir="rtl">«\1»</span>', h)

def lesson_base(lang, depth):
    """path from a page at `depth` to the lesson folders of this language"""
    return up(depth)

def player(lang, L, prefix):
    s = S[lang]
    v = L.get('videoTr' if lang == 'tr' else 'video')
    p = L.get('posterTr' if lang == 'tr' else 'poster') or ''
    poster = f' poster="{prefix}media/{p}"' if p else ''
    if v and not os.path.exists(os.path.join(OUT, 'media', v)):
        # video not uploaded yet: say so plainly from the first moment, and point to what is ready
        bg = f' style="background-image:url(\'{prefix}media/{p}\')"' if p else ''
        return (f'<div class="wip"><div class="wipart"{bg} role="img" aria-label="{E(s["noVideo"])}"><span class="wipbadge">{E(s["wipBadge"])}</span></div>'
                f'<p class="wipnote">{E(s["wipNote"])}</p><div class="wipgo"><a class="btn" href="text.html">{E(s["tText"][0])}</a>'
                f'<a class="btn ghost" href="slides.html">{E(s["tSlides"][0])}</a></div></div>')
    return f'''<div class="player" data-logo="{prefix}media/logo.webp" data-soon="{E(s['noVideo'])}"><video controls preload="none" playsinline{poster} data-check><source src="{prefix}media/{v}" type="video/mp4"></video></div>'''

# ------------------------------------------------------------------ Q&A data
def deck_qa(deck):
    order = json.load(open(f'{DECKS}/{deck}/deck.json'))['order']
    out = []
    for sid in order:
        if not sid.startswith('review'): continue
        t = open(f'{DECKS}/{deck}/slides/{sid}.html', encoding='utf-8').read()
        tf = 'صح أو خطأ' in t or 'Doğru mu' in t
        for q, a in re.findall(r'<p class="q">(.*?)</p><p class="a fragment">(.*?)</p>', t, re.S):
            out.append(dict(q=q.strip(), a=a.strip(), tf=tf))
    return out

EXTRA = {
 'ar2': [dict(q='ما الدرس العملي الذي نأخذه من قصة أصحاب الكهف في هذا الباب؟', a='الثبات على الترك ولو كان المسلم في قلة، وعدم الاغترار بكثرة المخالفين.', tf=False, extra=True),
         dict(q='الخوف الطبيعي من حيوان مفترس عبادة.', a='خطأ؛ لأنه خوف طبيعي لا تعبدي.', tf=True, extra=True)],
 'tr2': [dict(q='Ashâb-ı Kehf kıssasından bu konuda hangi amelî dersi çıkarırız?', a='Müslüman azınlıkta olsa da Allah’tan başkasına ibadeti terkte sebat etmek ve muhaliflerin çokluğuna aldanmamak.', tf=False, extra=True),
         dict(q='Yırtıcı bir hayvandan duyulan tabii korku ibadettir.', a='Yanlış; çünkü tabii bir korkudur, ibadet korkusu değildir.', tf=True, extra=True)],
}

# questions of the written lesson, with answers drawn from the lesson text
DOCQA = {
 1: [
  ('عرّف الطاغوت لغة، واذكر تعريف ابن القيم له.', 'الطاغوت في اللغة مشتق من الطغيان، وهو مجاوزة الحد. وعرّفه ابن القيم رحمه الله بقوله: «الطاغوت ما تجاوز به العبد حدّه من معبود أو متبوع أو مطاع».', False),
  ('ما معنى الاعتقاد؟ ولماذا لا تكفي المعرفة الذهنية؟', 'الاعتقاد: الجزم والتصديق القلبي بشيء، بحيث يستقر في القلب ويطمئن إليه. ولا تكفي المعرفة الذهنية وحدها لأنها قد تجتمع مع الجحود؛ فقد عرف فرعون وقومه الحق ولم يؤمنوا به: ﴿وَجَحَدُوا بِهَا وَاسْتَيْقَنَتْهَا أَنْفُسُهُمْ ظُلْمًا وَعُلُوًّا﴾ [النمل: 14].', False),
  ('اذكر المعاني الثلاثة التي يتضمنها اعتقاد بطلان عبادة الطاغوت.', '1) اعتقاد استحقاق الله وحده للعبادة. 2) اعتقاد بطلان كل عبادة صُرفت لغير الله. 3) اعتقاد أن غير الله لا يستحق شيئًا من العبادة، مهما بلغت منزلته أو صلاحه.', False),
  ('استدل بآيتين على هذه النقطة مع بيان وجه الدلالة.', 'من ذلك: ﴿ذَٰلِكَ بِأَنَّ اللَّهَ هُوَ الْحَقُّ وَأَنَّ مَا يَدْعُونَ مِنْ دُونِهِ هُوَ الْبَاطِلُ﴾ [الحج: 62]، ووجه الدلالة أن الله قابل بين الحق والباطل: فهو الحق، وما يُدعى من دونه هو الباطل. و﴿وَلَقَدْ بَعَثْنَا فِي كُلِّ أُمَّةٍ رَسُولًا أَنِ اعْبُدُوا اللَّهَ وَاجْتَنِبُوا الطَّاغُوتَ﴾ [النحل: 36]، ووجه الدلالة أن الله جمع بين الأمر بعبادته والأمر باجتناب الطاغوت، وجعل ذلك دعوة جميع الرسل.', False),
  ('ما ركنا «لا إله إلا الله»؟ وما صلة كل منهما بآية البقرة؟', 'النفي «لا إله»: نفي استحقاق العبادة عن كل ما سوى الله، ويقابل الكفر بالطاغوت. والإثبات «إلا الله»: إثبات استحقاق العبادة لله وحده، ويقابل الإيمان بالله. وهما ما في قوله تعالى: ﴿فَمَنْ يَكْفُرْ بِالطَّاغُوتِ وَيُؤْمِنْ بِاللَّهِ﴾ [البقرة: 256].', False),
  ('لماذا قُدِّم الكفر بالطاغوت على الإيمان بالله في آية البقرة؟', 'لأن القلب لا يصفو للتوحيد حتى يتخلّى عن الباطل، وهذا ما يسميه العلماء: التخلية قبل التحلية.', False),
  ('رجل ترك عبادة القبور لأن أهل بلده لا يفعلونها، لا لأنه يعتقد بطلانها. ما الخلل في حاله؟', 'تركه قائم على العادة والبيئة لا على اعتقاد في القلب؛ فإذا تغيرت الظروف رجع إليها. والمطلوب أن يعتقد بطلانها؛ لأن القلب أصل والجوارح تبع.', False),
  ('كيف تجمع بين اعتقاد بطلان عبادة عيسى عليه السلام وبين محبته وتعظيمه نبيًّا كريمًا؟', 'بالتفريق بين بطلان العبادة والحكم على المعبود: فعبادته من دون الله باطلة، وهو نبي كريم بريء ممن عبده: ﴿مَا قُلْتُ لَهُمْ إِلَّا مَا أَمَرْتَنِي بِهِ أَنِ اعْبُدُوا اللَّهَ رَبِّي وَرَبَّكُمْ﴾ [المائدة: 117]. فنحبه ونعظمه نبيًّا، ولا نصرف له شيئًا من العبادة.', False),
  ('يكفي في الكفر بالطاغوت أن يترك الإنسان عبادته بجوارحه.', 'خطأ؛ فلا بد أن يكون في القلب اعتقاد ببطلانها، لأن الترك بلا اعتقاد قد يكون لعادة أو بيئة أو خوف من الناس.', True),
  ('كل من عُبد من دون الله فهو طاغوت راضٍ بعبادته.', 'خطأ؛ فقد يُعبد نبي أو ملك أو عبد صالح وهو بريء من ذلك، كعيسى عليه السلام، والملائكة الذين يتبرؤون ممن عبدهم: ﴿قَالُوا سُبْحَانَكَ أَنْتَ وَلِيُّنَا مِنْ دُونِهِمْ﴾ [سبأ: 41].', True),
  ('انتشار عبادةٍ ما بين الناس دليل على صحتها.', 'خطأ؛ فالمعيار هو الحق الذي جاء به الوحي، لا كثرة الفاعلين ولا شيوع العادة. وقد ذمّ الله من احتج بذلك: ﴿إِنَّا وَجَدْنَا آبَاءَنَا عَلَى أُمَّةٍ وَإِنَّا عَلَى آثَارِهِمْ مُقْتَدُونَ﴾ [الزخرف: 23].', True),
 ],
 2: [
  ('ما معنى الترك لغة؟ وما الفرق بينه وبين الاجتناب؟', 'الترك: مفارقة الشيء والتخلّي عنه. والاجتناب من «الجانب»: أن تكون في جانب والشيء في جانب آخر؛ فهو أبلغ من مجرد الترك، إذ يتضمن ترك الفعل والابتعاد عن وسائله ومواضعه.', False),
  ('اذكر الصور الأربع لترك عبادة الطاغوت.', '1) ترك صرف العبادة لغير الله. 2) ترك المشاركة فيها مع أهلها. 3) اجتناب الوسائل والذرائع المفضية إليها. 4) الثبات على الترك.', False),
  ('استدل بآية الزمر على هذه النقطة، وبيّن وجه الدلالة.', '﴿وَالَّذِينَ اجْتَنَبُوا الطَّاغُوتَ أَنْ يَعْبُدُوهَا وَأَنَابُوا إِلَى اللَّهِ لَهُمُ الْبُشْرَىٰ﴾ [الزمر: 17]. وجه الدلالة: بيّنت أن المراد باجتناب الطاغوت ترك عبادتها، وقرنت الترك بالإنابة إلى الله فاجتمع النفي والإثبات، ووعدت أهل ذلك بالبشرى.', False),
  ('ما وجه الدلالة من حديث النذر ببُوَانة؟', 'لم يأذن النبي ﷺ بالذبح لله في ذلك المكان حتى تأكد أنه لم يكن موضعًا لعبادة وثن ولا لعيد من أعيادهم؛ فهو أصل في اجتناب مواضع عبادة غير الله ووسائلها. فإذا كان هذا في ذبح يُراد به الله، فكيف بمن يذبح لغير الله؟', False),
  ('ما مقتضى النفي في «لا إله إلا الله» في العمل؟', 'ترك عبادة غير الله. أما مقتضاه في القلب فاعتقاد بطلانها.', False),
  ('لماذا جاء الترك بعد الاعتقاد في ترتيب النقاط؟', 'لأن الاعتقاد أصل والترك ثمرته وبرهانه؛ فمن اعتقد بطلان شيء لزمه أن يتركه، ومن زعم أنه يعتقد بطلان عبادة غير الله ثم هو يفعلها ففعله يكذّب قوله.', False),
  ('رجل يقول إنه يعتقد بطلان الذبح لغير الله، لكنه يشارك فيه مجاملةً لأهله. ما الخلل في حاله؟', 'هذا اعتقاد بلا ترك، وفعله ينقض قوله؛ لأن الاعتقاد الجازم يوجب العمل بمقتضاه، ولا يستقيم أن يجزم القلب ببطلان شيء ثم تباشره الجوارح مختارة.', False),
  ('ما الدرس العملي الذي نأخذه من قصة أصحاب الكهف في هذا الباب؟', 'الثبات على الترك ولو كان المسلم في قلة، وعدم الاغترار بكثرة المخالفين؛ فقد تركوا ما يعبده قومهم من دون الله واستثنوا الله وحده.', False),
  ('من لم يعبد غير الله قط فقد حقق الكفر بالطاغوت ولو لم يعتقد بطلانها.', 'خطأ؛ فهذا ترك بلا اعتقاد، ترك عادة لا ترك عبادة، وهو معرّض للزوال متى تغيرت البيئة.', True),
  ('الاجتناب أبلغ من مجرد الترك.', 'صح؛ لأنه يتضمن ترك الفعل والابتعاد عن وسائله ومواضعه.', True),
 ],
 3: [
  ('ما معنى البغض لغة؟ وما معنى البغضاء؟', 'البغض ضد الحب، والبغضاء شدة البغض. قال الجوهري: «البُغْضُ: ضدُّ الحبِّ... والبَغْضاءُ: شدّة البُغْضِ» [الصحاح]. ومنه: ﴿وَبَدَا بَيْنَنَا وَبَيْنَكُمُ الْعَدَاوَةُ وَالْبَغْضَاءُ أَبَدًا﴾ [الممتحنة: 4].', False),
  ('ما الأمور الثلاثة التي يتعلق بها البغض في هذه النقطة؟', '1) عبادة غير الله: الشرك وكل عبادة تُصرف لغير الله. 2) الطاغوت: كل ما عُبد من دون الله وهو راضٍ، وكل من دعا إلى عبادة نفسه أو جاوز حدّه بما هو من حق الله. 3) أهلها: أهل عبادة غير الله، من أجل شركهم وكفرهم، ولو كانوا أقرب قريب.', False),
  ('اذكر رؤوس الطواغيت الخمسة كما ذكرها الشيخ محمد بن عبد الوهاب.', 'قال رحمه الله في «ثلاثة الأصول»: «والطواغيت كثيرون، ورؤوسهم خمسة: إبليس لعنه الله، ومن عُبد وهو راضٍ، ومن دعا الناس إلى عبادة نفسه، ومن ادعى شيئًا من علم الغيب، ومن حكم بغير ما أنزل الله».', False),
  ('استدل بآية الممتحنة على بغض أهل الشرك، وبيّن وجه الدلالة.', '﴿قَدْ كَانَتْ لَكُمْ أُسْوَةٌ حَسَنَةٌ فِي إِبْرَاهِيمَ وَالَّذِينَ مَعَهُ إِذْ قَالُوا لِقَوْمِهِمْ إِنَّا بُرَآءُ مِنْكُمْ وَمِمَّا تَعْبُدُونَ مِنْ دُونِ اللَّهِ كَفَرْنَا بِكُمْ وَبَدَا بَيْنَنَا وَبَيْنَكُمُ الْعَدَاوَةُ وَالْبَغْضَاءُ أَبَدًا حَتَّى تُؤْمِنُوا بِاللَّهِ وَحْدَهُ﴾ [الممتحنة: 4]. وجه الدلالة: تبرأ إبراهيم عليه السلام والذين معه من قومهم ومما يعبدون من دون الله، وأعلنوا البغضاء بينهم وبين قومهم المشركين، وجعل الله ذلك أسوة حسنة للمؤمنين، وغاية هذا البغض ﴿حَتَّى تُؤْمِنُوا بِاللَّهِ وَحْدَهُ﴾.', False),
  ('ما وجه الدلالة من آية المجادلة على هذه النقطة؟', '﴿لَا تَجِدُ قَوْمًا يُؤْمِنُونَ بِاللَّهِ وَالْيَوْمِ الْآخِرِ يُوَادُّونَ مَنْ حَادَّ اللَّهَ وَرَسُولَهُ وَلَوْ كَانُوا آبَاءَهُمْ أَوْ أَبْنَاءَهُمْ أَوْ إِخْوَانَهُمْ أَوْ عَشِيرَتَهُمْ﴾ [المجادلة: 22]. نفى الله الإيمان عمّن يوادّ من حادّ الله ورسوله ولو كان من أقرب الناس إليه. والمودة محبة القلب، فدلّ على أن المؤمن لا يحب أهل الشرك، بل يبغضهم في الله.', False),
  ('لماذا لا يكفي الاعتقاد والترك دون البغض؟', 'لأن القلب لا يكفي فيه أن يعلم ويصدّق، بل لا بد أن يحب ما يحبه الله ويبغض ما يبغضه الله. فمن ترك بلا بغض فقلبه يميل إلى عبادة غير الله أو يحب أهلها، وهذا خلل في الكفر بالطاغوت. ومن اعتقد بلا بغض لم يحقق هذه النقطة؛ والمسلم لا يكون محايدًا بين التوحيد والشرك، ولا بين أهل التوحيد وأهل الشرك.', False),
  ('هل يُبغض عيسى عليه السلام لأن النصارى عبدوه؟ ولماذا؟', 'لا؛ لأن من عُبد من دون الله وهو غير راضٍ بذلك، كعيسى عليه السلام والملائكة والصالحين، فليس طاغوتًا ولا يُبغض، بل يُحب ويُتولّى؛ والمبغوض عبادتهم من دون الله. قال عيسى عليه السلام: ﴿مَا قُلْتُ لَهُمْ إِلَّا مَا أَمَرْتَنِي بِهِ أَنِ اعْبُدُوا اللَّهَ رَبِّي وَرَبَّكُمْ﴾ [المائدة: 117].', False),
  ('رجل يحب قريبه المشرك ويوادّه على ما هو عليه. ما الخلل في حاله؟', 'لم يبغض أهل الشرك في الله، والله نفى الإيمان عمّن يوادّ من حادّ الله ورسوله ولو كانوا آباءهم أو أبناءهم أو إخوانهم أو عشيرتهم [المجادلة: 22]. والمطلوب أن يبغض ما عليه قريبه من الشرك، ولا يوادّه عليه، ولا تحمله القرابة على الرضا بشركه.', False),
  ('يكفي المسلمَ أن يعلم بطلان عبادة غير الله، ولو لم يبغضها ولم يبغض أهلها.', 'خطأ؛ فهذا اعتقاد بلا بغض، ومن كان كذلك لم يحقق هذه النقطة. والمطلوب أن يبغضها ويبغض الطاغوت وأهله في الله.', True),
  ('كل من عُبد من دون الله يُبغض، ولو كان غير راضٍ بعبادته.', 'خطأ؛ فمن عُبد وهو غير راضٍ، كعيسى عليه السلام والملائكة والصالحين، لا يُبغض؛ والمبغوض عبادتهم من دون الله، لا هم [المائدة: 117].', True),
  ('البغض في الله من استكمال الإيمان.', 'صح؛ قال رسول الله ﷺ: «مَنْ أَحَبَّ لِلَّهِ، وَأَبْغَضَ لِلَّهِ، وَأَعْطَى لِلَّهِ، وَمَنَعَ لِلَّهِ، فَقَدِ اسْتَكْمَلَ الْإِيمَانَ» رواه أبو داود.', True),
 ],
 101: [
  ('ما معنى الفقه لغة واصطلاحًا؟', 'الفقه لغةً: الفهم، ومنه: ﴿مَا نَفْقَهُ كَثِيرًا مِمَّا تَقُولُ﴾ [هود: 91]. واصطلاحًا: العلم بالأحكام الشرعية العملية المكتسبة من أدلتها التفصيلية.', False),
  ('ما قسما الطهارة؟ وأيهما أهم؟', 'طهارة معنوية: طهارة القلب من الشرك والمعاصي وكل ما ران عليه، وطهارة حسية: طهارة البدن والثوب والمكان. والمعنوية أهم، ولا تتحقق طهارة البدن مع وجود نجس الشرك: ﴿إِنَّمَا الْمُشْرِكُونَ نَجَسٌ﴾ [التوبة: 28].', False),
  ('عرّف الطهارة اصطلاحًا، وفرّق بين الحدث والخبث.', 'الطهارة: ارتفاع الحدث وزوال الخبث. والحدث وصف قائم بالبدن يمنع من الصلاة ونحوها، ويرتفع بالوضوء أو الغسل. والخبث هو النجاسة، وتكون في البدن والثوب والمكان، وتزول بإزالتها.', False),
  ('ما الماء الطهور؟ اذكر أربعة أمثلة له.', 'الطاهر في نفسه، المطهِّر لغيره، الباقي على خلقته. ومن أمثلته: المطر، وذوب الثلج، وماء الأنهار، وماء البحار.', False),
  ('ما حدّ الماء الكثير؟ وما دليله؟', 'ما بلغ قلّتين فأكثر، والقلّتان نحو 160.5 لترًا. ودليله حديث ابن عمر رضي الله عنهما: «إِذَا بَلَغَ الْمَاءُ قُلَّتَيْنِ لَمْ يَحْمِلِ الْخَبَثَ».', False),
  ('لماذا لا تحصل الطهارة بالعصير وإن كان طاهرًا؟ استدل بآية.', 'لأن الله قال: ﴿فَلَمْ تَجِدُوا مَاءً فَتَيَمَّمُوا صَعِيدًا طَيِّبًا﴾ [المائدة: 6]؛ فلو كانت الطهارة تحصل بمائع غير الماء لأُرشد إليه من عدم الماء، ولم يُنقل إلى التراب.', False),
  ('كيف يدل حديث غسل ابنة النبي ﷺ على حكم الماء الذي خالطه طاهر؟', 'أمر ﷺ بغسلها «بِمَاءٍ وَسِدْرٍ»، والسدر طاهر يخالط الماء، فدلّ على أن الماء الذي خالطه طاهر ولم يغلب عليه باقٍ على طهوريته.', False),
  ('ما الحكمة من طهارة سؤر الهرة كما جاء في الحديث؟', 'رفع الحرج والمشقة؛ لأنها من الطوّافين على الناس في بيوتهم ويشق التحرز منها: «إِنَّهَا لَيْسَتْ بِنَجَسٍ، إِنَّمَا هِيَ مِنَ الطَّوَّافِينَ عَلَيْكُمْ وَالطَّوَّافَاتِ».', False),
  ('الماء المستعمل في الوضوء لا يجوز التطهر به مرة أخرى.', 'خطأ؛ هو طاهر مطهِّر على الصحيح ما لم يتغيّر، فقد كادوا يقتتلون على وَضوئه ﷺ، وصبّ وَضوءه على جابر، و«إِنَّ الْمُؤْمِنَ لَا يَنْجُسُ».', True),
  ('سؤر الحائض طاهر.', 'صح؛ لأن سؤر الآدمي طاهر، ومنه الجنب والحائض، و«إِنَّ الْمُؤْمِنَ لَا يَنْجُسُ» رواه مسلم.', True),
  ('الماء الكثير إذا غيّرت النجاسة لونه يبقى طهورًا لكثرته.', 'خطأ؛ ما تغيّر أحد أوصافه بالنجاسة نجس بالإجماع، قليلًا كان أو كثيرًا.', True),
 ],
 102: [
  ('ما الآنية؟ وما الأصل فيها؟ ومن أين أخذنا هذا الأصل؟', 'الآنية: الأوعية التي يُحفظ فيها الماء وغيره، من الحديد أو غيره. والأصل فيها الإباحة؛ لقوله تعالى: ﴿هُوَ الَّذِي خَلَقَ لَكُمْ مَا فِي الْأَرْضِ جَمِيعًا﴾ [البقرة: 29]، فقد امتنّ الله علينا بما في الأرض، ولا يمتنّ بمحرّم.', False),
  ('ما الذي يحرم في آنية الذهب والفضة؟ وما الذي يجوز؟', 'يحرم الأكل والشرب فيها خاصة؛ لقوله ﷺ: «لَا تَشْرَبُوا فِي آنِيَةِ الذَّهَبِ وَالْفِضَّةِ، وَلَا تَأْكُلُوا فِي صِحَافِهَا». ويجوز ما سوى ذلك، ومنه الطهارة.', False),
  ('ما التضبيب؟ وما حكم الإناء المُضبَّب بالذهب، والمُضبَّب بفضة يسيرة؟', 'التضبيب: وصل الإناء المكسور بالحديد ونحوه. فإن كانت الضبّة من ذهب حرم استعمال الإناء مطلقًا، وإن كانت من فضة يسيرة جاز؛ لأن قدح النبي ﷺ انكسر فاتخذ مكان الشَّعب سلسلة من فضة. رواه البخاري.', False),
  ('متى يجب غسل إناء الكافر قبل استعماله؟', 'إذا عُلمت نجاسته، بأن كان أهله يباشرون النجاسة فيه، كمن يطبخ فيه الخنزير أو يشرب فيه الخمر؛ لقوله ﷺ لأبي ثعلبة: «وَإِنْ لَمْ تَجِدُوا فَاغْسِلُوهَا ثُمَّ كُلُوا فِيهَا». فإن لم تُعلم نجاسته جاز استعماله دون غسل.', False),
  ('ما الضابط في الجلد الذي يطهر بالدباغ؟', 'أن يكون من حيوان تحلّه الذكاة، أي يُؤكل لحمه إذا ذُبح. فكل حيوان مات وهو مأكول اللحم يطهر جلده بالدباغ، وما ليس مأكول اللحم لا يطهر جلده بالدباغ.', False),
  ('كيف دلّ حديث «لَا تَشْرَبُوا فِي آنِيَةِ الذَّهَبِ وَالْفِضَّةِ…» على جواز الوضوء منها؟', 'لأنه نهى عن الأكل والشرب بعينهما ولم ينهَ عن كل استعمال، فبقي ما سواهما على الأصل وهو الإباحة؛ والوضوء ليس أكلًا ولا شربًا.', False),
  ('الهرّة طاهرة في حياتها، فلماذا لا يطهر جلدها بالدباغ؟', 'لأن العبرة في طهارة الجلد بالدباغ بحلّ الأكل بالذكاة، لا بطهارة الحيوان وهو حيّ؛ والهرّة لا تُؤكل إذا ذُبحت.', False),
  ('كيف نجمع بين أمر النبي ﷺ بغسل آنية أهل الكتاب، ووضوئه من مزادة امرأة مشركة؟', 'أمر بالغسل حين عُلمت النجاسة، إذ كانوا يطبخون في قدورهم الخنزير ويشربون في آنيتهم الخمر؛ وتوضأ من المزادة لأن نجاستها لم تُعلم، فبقيت على الأصل وهو الطهارة.', False),
  ('يجوز الوضوء من إبريق من الفضة.', 'صح؛ لأن النص خصّ التحريم بالأكل والشرب، والوضوء ليس منهما.', True),
  ('كل جلد يطهر إذا دُبغ.', 'خطأ؛ لا يطهر بالدباغ إلا جلد ما يُؤكل لحمه إذا ذُبح، فجلد الهرّة لا يطهر بالدباغ ولو كانت طاهرة في حياتها.', True),
  ('يجب غسل كل إناء يملكه كافر قبل استعماله.', 'خطأ؛ الأصل في آنية الكفار الحِلّ، ولا يجب الغسل إلا إذا عُلمت النجاسة؛ وقد توضأ النبي ﷺ من مزادة امرأة مشركة.', True),
 ],
 103: [
  ('عرّف الاستنجاء والاستجمار، وأيهما أفضل؟', 'الاستنجاء: إزالة الخارج من السبيلين بالماء. والاستجمار: مسحه بطاهر مباح منقٍ كالحجر. وكلٌّ منهما يجزئ عن الآخر، والجمع بينهما أفضل، ثم الماء وحده لأنه يزيل العين والأثر.', False),
  ('ما شروط ما يُستجمر به؟ وكم أقل عدد المسحات؟', 'أن يكون طاهرًا، منقيًا، مباحًا لا حرمة له. وأقل ما يجزئ ثلاث مسحات؛ لحديث سلمان: «نَهَانَا… أَنْ نَسْتَنْجِيَ بِأَقَلَّ مِنْ ثَلَاثَةِ أَحْجَارٍ» رواه مسلم.', False),
  ('متى يحرم استقبال القبلة واستدبارها حال قضاء الحاجة؟', 'في الصحراء بلا حائل؛ لحديث أبي أيوب: «فَلَا تَسْتَقْبِلُوا الْقِبْلَةَ وَلَا تَسْتَدْبِرُوهَا». أما في البنيان أو خلف حائل فلا بأس، والأفضل تركه.', False),
  ('ماذا يقول من دخل الخلاء؟ وماذا يقول إذا خرج؟', 'يقول عند الدخول: «بِسْمِ اللَّهِ، اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْخُبُثِ وَالْخَبَائِثِ»، وعند الخروج: «غُفْرَانَكَ».', False),
  ('اذكر ثلاثة أماكن يحرم قضاء الحاجة فيها.', 'طريق الناس، وظلّهم، وموارد المياه؛ ومثلها الحدائق العامة، وتحت الشجرة المثمرة، وبين قبور المسلمين، والماء الراكد للبول.', False),
  ('كيف جمعنا بين حديث أبي أيوب وحديث ابن عمر في استقبال القبلة؟', 'حديث أبي أيوب في الفضاء بلا حائل فيحرم، وحديث ابن عمر في البنيان فلا بأس؛ وقد قال ابن عمر: «إِنَّمَا نُهِيَ عَنْ هَذَا فِي الْفَضَاءِ».', False),
  ('لماذا سمّى النبي ﷺ قضاء الحاجة في طريق الناس وظلّهم «اللاعنين»؟', 'لأن من رأى الأذى في طريقه أو ظلّه لعن فاعله غالبًا، فهما سببان لِلَّعن؛ وفيه حفظ حقوق الناس ومرافقهم.', False),
  ('لماذا لا يجوز الاستجمار بورق الجرائد ولو كان طاهرًا منقيًا؟', 'لأن من شروط ما يُستجمر به ألا يكون له حرمة، وورق الجرائد قد يكون فيه آيات أو أحاديث أو أسماء محترمة.', False),
  ('لا يجوز الاستجمار بالمناديل إلا إذا لم يجد الماء.', 'خطأ؛ كلٌّ من الاستنجاء والاستجمار يجزئ عن الآخر ولو مع وجود الماء، والجمع أفضل.', True),
  ('يجوز دخول الخلاء بالأوراق النقدية التي فيها اسم الله إذا خاف عليها.', 'صح؛ يُكره الدخول بما فيه ذكر الله إلا لحاجة، وهذه حاجة. أما المصحف فيحرم الدخول به.', True),
  ('يكفي في الاستجمار مسحة واحدة إذا نظف الموضع.', 'خطأ؛ لا يجزئ أقل من ثلاث مسحات؛ لحديث سلمان رضي الله عنه.', True),
 ],
 104: [
  ('ما السواك؟ وما حكمه؟', 'السواك: استعمال عود أو نحوه في الأسنان أو اللثة لإزالة ما يعلق بهما من الأطعمة والروائح. وهو سنة في كل وقت، حتى للصائم؛ لقوله ﷺ: «السِّوَاكُ مَطْهَرَةٌ لِلْفَمِ، مَرْضَاةٌ لِلرَّبِّ».', False),
  ('اذكر أربعة مواضع يتأكد فيها السواك.', 'عند الوضوء، وعند الصلاة، وعند القيام من النوم، وعند دخول البيت؛ وكذا عند قراءة القرآن، ودخول المسجد، وتغيّر رائحة الفم، وطول السكوت، وصفرة الأسنان.', False),
  ('بماذا يُسنّ أن يكون السواك؟ وماذا يُجزئ عند فقد العود؟', 'بعود رطب لا يتفتت ولا يجرح الفم، كعود الأراك. وعند فقد العود يُجزئ التسوك بالإصبع، كما روى علي رضي الله عنه في صفة وضوء النبي ﷺ.', False),
  ('ما سنن الفطرة؟ ولماذا سُمّيت بذلك؟', 'هي: الاستحداد، والختان، وقصّ الشارب، ونتف الإبط، وتقليم الأظفار. وسُمّيت خصال الفطرة لأن فاعلها يتّصف بالفطرة التي فطر الله الناس عليها، فيكون على أحسن هيئة وأكمل صورة.', False),
  ('ما الاستحداد؟ وما البراجم؟', 'الاستحداد: حلق العانة، سُمّي بذلك لاستعمال الحديدة وهي الموسى. والبراجم: العُقَد التي في ظهور الأصابع يجتمع فيها الوسخ.', False),
  ('كيف دلّ حديث «لَوْلَا أَنْ أَشُقَّ عَلَى أُمَّتِي» على أن السواك سنة لا واجب؟', 'لأن الأمر يقتضي الوجوب، والنبي ﷺ ترك الأمر به عند كل صلاة خوف المشقة على أمته؛ فلو أمر به لصار واجبًا. فبقي سنة مؤكدة.', False),
  ('لماذا كان السواك مستحبًّا للصائم في أول النهار وآخره؟', 'لأن النبي ﷺ رغّب فيه ترغيبًا مطلقًا، ولم يقيّده بوقت دون آخر، ولا بحال دون حال.', False),
  ('ما الحكمة من مخالفة المجوس والمشركين في الشارب واللحية؟', 'أن يتميّز المسلم في هيئته، ويعتزّ بهدي نبيه ﷺ، ولا يقلّد غير المسلمين؛ مع ما في ذلك من الجمال ومظهر الرجولة والتميّز عن التشبه بالنساء.', False),
  ('يُكره السواك للصائم بعد الظهر.', 'خطأ؛ السواك سنة في كل وقت، حتى للصائم، في أول النهار وآخره؛ لأن الترغيب فيه مطلق.', True),
  ('يجوز أن يستاك بيده اليسرى.', 'صح؛ له أن يستاك باليمنى أو اليسرى، فالأمر في هذا واسع.', True),
  ('الختان سنة في حق الرجال.', 'خطأ؛ الصحيح أنه واجب في حق الرجال، سنة في حق النساء.', True),
 ],
 105: [
  ('ما الوضوء؟ وما حكمه؟', 'الوضوء: استعمال الماء في الأعضاء الأربعة -الوجه واليدين والرأس والرجلين- على صفة مخصوصة في الشرع، تعبّدًا لله. وحكمه: واجب على المحدث إذا أراد الصلاة وما في حكمها كالطواف ومسّ المصحف.', False),
  ('ما الدليل على وجوب الوضوء؟', 'الكتاب: ﴿إِذَا قُمْتُمْ إِلَى الصَّلَاةِ فَاغْسِلُوا وُجُوهَكُمْ...﴾ [المائدة: 6]، والسنة: «لَا يَقْبَلُ اللَّهُ صَلَاةً بِغَيْرِ طُهُورٍ»، والإجماع؛ إذ لم يُنقل فيه خلاف.', False),
  ('اذكر شروط الوضوء.', 'الإسلام والعقل والتمييز، والنية، والماء الطهور، وإزالة ما يمنع وصول الماء إلى البشرة، والاستنجاء أو الاستجمار عند وجود سببهما، والموالاة، والترتيب، وغسل جميع الأعضاء الواجب غسلها.', False),
  ('ما فروض الوضوء الستة؟', 'غسل الوجه ومنه المضمضة والاستنشاق، وغسل اليدين إلى المرفقين، ومسح الرأس كله مع الأذنين، وغسل الرجلين إلى الكعبين، والترتيب، والموالاة.', False),
  ('اذكر خمسًا من سنن الوضوء.', 'التسمية في أوله، والسواك، وغسل الكفين ثلاثًا، والمبالغة في المضمضة والاستنشاق لغير الصائم، والدلك وتخليل اللحية الكثيفة، والتيامن، والتثليث، والذكر بعده.', False),
  ('ما نواقض الوضوء؟', 'الخارج من السبيلين، وخروج النجاسة من بقية البدن، وزوال العقل أو تغطيته، ومسّ الفرج بلا حائل، وأكل لحم الإبل، والردة عن الإسلام.', False),
  ('كيف دلّ حديث اللمعة على وجوب الموالاة؟', 'لأن النبي ﷺ أمر الرجل الذي في قدمه لمعة لم يصبها الماء أن يعيد الوضوء كله، وقد طال الفصل بصلاته؛ ولو لم تكن الموالاة شرطًا لأمره بغسل اللمعة وحدها.', False),
  ('ما ضابط النوم الناقض للوضوء؟ ولماذا ينقض؟', 'الناقض هو المستغرق الذي لا يبقى معه إدراك، على أي هيئة كان؛ لأن النوم مظنّة الحدث، والنائم لا يشعر بما يخرج منه: «الْعَيْنُ وِكَاءُ السَّهِ». أما النعاس اليسير فلا ينقض.', False),
  ('يُشرع أن يقول المتوضئ: «نويت أن أتوضأ».', 'خطأ؛ النية محلّها القلب، ولا يُشرع التلفظ بها لعدم ثبوته عن النبي ﷺ.', True),
  ('من شكّ هل خرج منه ريح أو لا، وجب عليه الوضوء.', 'خطأ؛ هو على طهارته حتى يتيقّن، فلا ينصرف «حَتَّى يَسْمَعَ صَوْتًا، أَوْ يَجِدَ رِيحًا».', True),
  ('يجب الوضوء لمسّ المصحف بالبشرة بلا حائل.', 'صح؛ لقوله ﷺ: «لَا يَمَسُّ الْقُرْآنَ إِلَّا طَاهِرٌ».', True),
 ],
 106: [
  ('ما الخف؟ وما حكم المسح عليه؟', 'الخف: ما يُلبس على الرجل من جلد ونحوه، ويلحق به ما يُلبس على الرجلين من صوف ونحوه. والمسح عليه جائز باتفاق أهل السنة والجماعة، وهو رخصة من الله تخفيفًا على عباده، في السفر والحضر.', False),
  ('ما الدليل على جواز المسح على الخفين؟', 'السنة المتواترة من فعله ﷺ وأمره وترخيصه، ومنها حديث جرير: «رَأَيْتُ رَسُولَ اللَّهِ ﷺ بَالَ، ثُمَّ تَوَضَّأَ وَمَسَحَ عَلَى خُفَّيْهِ»؛ والإجماع.', False),
  ('اذكر شروط المسح على الخفين.', 'لبسهما على طهارة، وسترهما لمحل الفرض، وإباحتهما، وطهارة عينهما، وأن يكون المسح في المدة المحددة شرعًا.', False),
  ('ما صفة المسح على الخفين؟', 'يمسح أكثر أعلى الخف (ظاهره)؛ ولا يجزئ مسح أسفله وعقبه ولا يُسنّ؛ ولو جمع بين الأعلى والأسفل صحّ مع الكراهة.', False),
  ('كم مدة المسح؟ ومتى تبدأ؟', 'يوم وليلة للمقيم، وثلاثة أيام بلياليها للمسافر سفرًا يبيح القصر. وتبدأ من الحدث بعد اللبس، لا من وقت اللبس.', False),
  ('ما مبطلات المسح؟', 'ما يوجب الغسل كالجنابة، وظهور بعض محل الفرض، ونزع الخفين أو أحدهما، وانقضاء المدة.', False),
  ('ما الجبيرة؟ وما أحكام المسح عليها؟', 'أعواد ونحوها كالجبس تُربط على الكسر ليلتئم، ومثلها اللصوق واللفائف على الجروح. يُمسح عليها بقدر الحاجة، في الحدث الأصغر والأكبر، بلا وقت محدد، إلى نزعها أو شفاء ما تحتها؛ لأنها ضرورة، والضرورة تُقدّر بقدرها.', False),
  ('لماذا كان حديث جرير رضي الله عنه يعجب العلماء؟', 'لأن جريرًا أسلم بعد نزول آية الوضوء في المائدة، فرؤيته النبي ﷺ يمسح بعدها دليل على أن المسح غير منسوخ.', False),
  ('ما وجه الدلالة من قول علي رضي الله عنه: «لو كان الدين بالرأي…»؟', 'أن الرأي قد يرى أسفل الخف أولى بالمسح لأنه يلاقي الأرض، لكن الدين يُتلقّى من النبي ﷺ، وقد مسح على ظاهر الخف؛ فالنص مقدَّم على الرأي.', False),
  ('تبدأ مدة المسح من وقت لبس الخفين.', 'خطأ؛ تبدأ من الحدث بعد اللبس.', True),
  ('لا يجوز المسح على الجوارب (الشُّرّاب) لأنها ليست من جلد.', 'خطأ؛ يجوز المسح عليها إذا كانت ساترة، لأنها كالخف في الحاجة إليها، والعلة واحدة.', True),
  ('يمسح المسافر على خفّيه إذا أصابته جنابة في المدة.', 'خطأ؛ الجنابة تبطل المسح: «إِلَّا مِنْ جَنَابَةٍ»، فيخلع ويغتسل.', True),
 ],
 107: [
  ('ما الغسل شرعًا؟ وما حكمه؟', 'تعميم البدن بالماء؛ أو استعمال ماء طهور في جميع البدن على صفة مخصوصة، تعبّدًا لله. وهو واجب إذا وُجد سبب من أسباب وجوبه؛ لقوله تعالى: ﴿وَإِنْ كُنْتُمْ جُنُبًا فَاطَّهَّرُوا﴾.', False),
  ('ما موجبات الغسل؟', 'خروج المني دفقًا بلذة، والجماع ولو بلا إنزال، وإسلام الكافر ولو مرتدًّا، وانقطاع دم الحيض والنفاس، والموت.', False),
  ('ما صفة الغسل المجزئة؟', 'أن يعمّ بدنه بالماء مع النية.', False),
  ('ما صفة الغسل الكاملة؟', 'يغسل يديه، ثم فرجه وما أصابه من الأذى، ثم يتوضأ وضوءه للصلاة، ثم يخلّل شعر رأسه حتى يروي بشرته، ثم يحثو على رأسه ثلاث حثيات، ثم يفيض الماء على سائر بدنه؛ لحديث عائشة المتفق عليه.', False),
  ('هل يجب على المرأة نقض شعرها في الغسل؟', 'لا يجب في غسل الجنابة، ويلزمها في غسل الحيض؛ لحديث أم سلمة: «لَا، إِنَّمَا يَكْفِيكِ أَنْ تَحْثِي عَلَى رَأْسِكِ ثَلَاثَ حَثَيَاتٍ».', False),
  ('اذكر الأغسال المستحبة.', 'عند كل جماع، والغسل للجمعة وهو آكدها، وللعيدين، وعند الإحرام بالعمرة والحج، ومن غسّل ميتًا.', False),
  ('ما الذي يحرم على من وجب عليه الغسل؟', 'المكث في المسجد إلا عابر سبيل أو متوضئًا، ومسّ المصحف، وقراءة القرآن، والصلاة، والطواف بالبيت.', False),
  ('لماذا كان غسل الميت تعبّدًا لا عن حدث؟', 'لأنه لو كان عن حدث لم يرتفع مع بقاء سببه، وهو الموت.', False),
  ('ما الحكمة من منع الجنب من قراءة القرآن؟', 'أن في منعه منها حثًّا له على المبادرة إلى الاغتسال، وإزالة المانع له من القراءة.', False),
  ('لا يجب الغسل من الجماع إلا إذا حصل إنزال.', 'خطأ؛ «إِذَا جَلَسَ بَيْنَ شُعَبِهَا الْأَرْبَعِ، وَمَسَّ الْخِتَانُ الْخِتَانَ، فَقَدْ وَجَبَ الْغُسْلُ»، وإن لم يُنزل.', True),
  ('يجوز للجنب أن يمكث في المسجد إذا توضأ.', 'صح؛ لثبوته عن جماعة من الصحابة، ولأن الوضوء يخفّف الحدث.', True),
  ('من وجد المني بعد نومه ولم يشعر بلذة فلا غسل عليه.', 'خطأ؛ النائم لا تُشترط له اللذة: «نَعَمْ، إِذَا رَأَتِ الْمَاءَ».', True),
 ],
}

def qa_cards(lang, items, start=1):
    s = S[lang]
    out = []
    fx = (lambda h: arabify(ayahify(h))) if lang == 'tr' else ayahify
    for k, it in enumerate(items):
        n = DIG(lang, start + k)
        tag = ''
        if it.get('extra'): tag += f'<span class="tf">{E(s["qaExtra"])}</span> '
        if it.get('tf'): tag += f'<span class="tf">{E(s["tf"])}</span>'
        out.append(f'''<li class="qcard"><span class="qn">{n}</span><div>{tag}<p class="qq">{fx(it["q"])}</p></div><button class="rev" type="button" aria-expanded="false">{E(s["qaShow"])}</button><p class="qa-a">{fx(it["a"])}</p></li>''')
    return '\n'.join(out)

# ------------------------------------------------------------------ pages
SER_C = {  # لون كل سلسلة (من لوحة ألوان السلاسل): (فاتح، داكن، لون الزر، تظليل خفيف)
 'la-ilaha': ('#2F4A35', '#9CC7A8', '#1F3D2F', '#E6EFE8'), 'tawhid': ('#244A52', '#8EC0C8', '#1D3C43', '#E3EEF0'),
 'usul-thalatha': ('#7A3E26', '#E0A486', '#5E2F1C', '#F6E7DF'), 'fiqh-muyassar': ('#6B4A1A', '#D8BE86', '#43331F', '#F6EFE0'),
 'riyad': ('#5A3B26', '#D3AE8C', '#4A3020', '#F3E9E0'), 'kabair': ('#5A1A26', '#E09AA6', '#4A1520', '#F5E3E6'), 'wajeez': ('#24305A', '#A7B5E3', '#1D2749', '#E5E8F3'),
}
LSER = {
 'ar': dict(go0='ابدأ', go1='تابع', go2='راجع', hint0='ابدأ من الدرس الأول', hint1='أتممتَ {k} من {m} دروس', hint2='أتممتَ كل الدروس المنشورة',
            meta='{a} · {b}', secs='أقسام السلسلة', pts='نقاط القسم', lessons='دروس القسم', lessonsS='افتح الدرس، أو ادخل مباشرة إلى إحدى أدواته.', back='رجوع',
            path='دروسك في هذه السلسلة'),
 'tr': dict(go0='Başla', go1='Devam', go2='Gözden geçir', hint0='İlk dersten başlayın', hint1='{m} dersten {k} tanesini bitirdiniz', hint2='Yayımlanan bütün dersleri bitirdiniz',
            meta='{a} · {b}', secs='Serinin bölümleri', pts='Bölümün hususları', lessons='Bölümün dersleri', lessonsS='Dersi açın ya da araçlarından birine doğrudan geçin.', back='Geri',
            path='Bu seridekş dersleriniz'),
}
LSER['tr']['path'] = 'Bu serideki dersleriniz'

def page_series(lang, X=None):
    """صفحة سلسلة منشورة بالهوية الجديدة: غلاف السلسلة بلونها، شريط دروسها، الأقسام، ثم دروس القسم بأغلفتها"""
    X = X or MAIN; PAGE = X['page']; SEC = next(sec for sec in X['sections'] if sec['lessons']); LS = SEC['lessons']
    s = S[lang]; y = LSER[lang]; depth = 0 if lang == 'ar' else 1; u = up(depth); sx = SECT[SEC['key']][lang]
    other = f'tr/{PAGE}' if lang == 'ar' else f'../{PAGE}'
    lb = LIB[lang]
    acc, accD, btn, tint = SER_C.get(X['slug'], SER_C['la-ilaha'])
    live = [L for L in LS if L['live']]
    desc = lambda L: L['descAr'] if lang == 'ar' else L['descTr']
    pts = []
    for i, p in enumerate(sx['points']):
        L = LS[i]
        inner = f'<span class="k">{E(sx["point"]) + " " + E(sx["ord"][i]) if lang == "ar" else E(sx["ord"][i]) + " " + E(sx["point"])}</span><span class="t">{E(p)}</span>'
        if L['live']:
            pts.append(f'<li class="live"><a href="{L["slug"]}/index.html">{inner}</a></li>')
        else:
            pts.append(f'<li>{inner}<span class="m">{E(s["soon"])}</span></li>')
    rows = []
    for L in LS:
        n = DIG(lang, L['num'])
        if L['live']:
            b = f'{L["slug"]}/'
            chips = [(I['text'], s['chipText'], f'{b}text.html'), (I['slides'], s['chipSlides'], f'{b}slides.html'), (I['map'], s['chipMap'], f'map.html#l{L["n"]}'),
                     (I['qa'], s['chipQA'], f'{b}qa.html'), (I['quiz'], s['chipQuiz'], f'{b}quiz.html')]
            if (L['n'], lang) in SUM: chips.append((I['sum'], s['chipSum'], f'{b}summary.html'))
            ch = ''.join(f'<a class="chip" href="{h}">{ic}{E(t)}</a>' for ic, t, h in chips)
            rows.append(f'<li class="lrow live"><a class="lth" href="{b}index.html" tabindex="-1" aria-hidden="true">{hx_lcover(L, lang, u, lazy=True)}</a><div class="lb"><p class="no">{E(s["lesson"])} {n}</p>'
                        f'<h3><a href="{b}index.html">{E(L[lang])}</a></h3><p class="ds">{E(desc(L))}</p><div class="chips">{ch}</div><p class="lprog" data-lesson="{L["n"]}" hidden></p></div>'
                        f'<a class="pill" href="{b}index.html">{E(s["open"])}</a></li>')
        else:
            rows.append(f'<li class="lrow"><span class="lth soonth"><b>{n}</b></span><div class="lb"><p class="no">{E(s["lesson"])} {n}</p><h3>{E(L[lang])}</h3></div><span class="pill">{E(s["soon"])}</span></li>')
    secs = []
    for sec in X['sections']:
        ls = sec['lessons']; lv = [L for L in ls if L['live']]
        meta = f'{lessons_count(lang, len(ls))} · {published(lang, len(lv))}' if ls else lb['sectionSoon']
        inner = f'<span class="k">{E(lb["section"])}</span><span class="t">{E(sec[lang])}</span><span class="m">{E(meta)}</span>'
        secs.append(f'<li class="live"><a href="#{sec["key"]}">{inner}</a></li>' if lv else f'<li>{inner}</li>')
    cat = dict((c, ar if lang == 'ar' else tr) for c, ar, tr in CATS)[X['cat']]
    slead = X.get('leadAr' if lang == 'ar' else 'leadTr') or lb['sLead']
    tools2 = (tool('quiz', (QALL[lang]['btn'], QALL[lang]['btnS']), 'quiz-all.html') if X.get('quizAll') else '') + tool('qa', (CARDS[lang]['title'], CARDS[lang]['sub']), 'cards.html')
    nodes = ''.join((f'<li data-lesson="{L["n"]}" data-t="{E(L[lang])}"><a href="{L["slug"]}/index.html" aria-label="{E(L[lang])}"><i></i><b>{DIG(lang, L["num"])}</b></a></li>' if L['live']
                     else f'<li class="soon"><span><i></i><b>{DIG(lang, L["num"])}</b></span></li>') for L in LS)
    first = live[0]
    cov = hx_cover(X['slug'], lang, u)
    sq_ar = X.get('quoteAr') or lb['sQuote']
    sq_tr = X.get('quoteTr') or lb['sQuote']
    sq_m = X.get('mealTr') or lb['sQuoteMeal']
    sq = hx_verse(sq_tr if lang == 'tr' else sq_ar, sq_m if lang == 'tr' else '')
    head_ = head(lang, f'{X[lang]} · {s["brand"]}', depth, slead)
    assert head_.count('<body tabindex="-1">') == 1, 'وسم body تغيّر: أنماط الهوية الجديدة (hx) لن تُطبَّق'
    head_ = head_.replace('<body tabindex="-1">', f'<body tabindex="-1" class="hx hxser" style="--ser:{acc};--serD:{accD};--serB:{btn};--serT:{tint}">', 1)
    chev = CHEV
    return head_ + bar(lang, depth, other, 1) + f'''<main id="main">
<nav class="crumbs hxcr" aria-label="{CRUMBS[lang]}"><a href="index.html">{E(s['home'])}</a><span class="sep">›</span><a href="index.html#series">{E(cat)}</a><span class="sep">›</span><span>{E(X[lang])}</span></nav>
<section class="hxsh1"><div class="wrap">
  <div class="hxscv"><a class="hxback" href="index.html#series" aria-label="{E(y['back'])}">{chev}</a>{cov}</div>
  <div class="hxstx">
    <p class="eb">{E(cat)}</p><h1>{E(X[lang])}</h1><p class="lead">{E(slead)}</p>
    {sq}
    <p class="meta">{E(published(lang, len(live)) if len(live) == len(LS) else y['meta'].format(a=lessons_count(lang, len(LS)), b=published(lang, len(live))))}</p>
    <div class="hxsj" data-h0="{E(y['hint0'])}" data-h1="{E(y['hint1'])}" data-h2="{E(y['hint2'])}" data-g0="{E(y['go0'])}" data-g1="{E(y['go1'])}" data-g2="{E(y['go2'])}"><div class="top"><h2>{E(y['path'])}</h2><p class="hint" aria-live="polite"></p></div><ol>{nodes}</ol></div>
    <div class="acts"><a class="hxgo" href="{first['slug']}/index.html"><span>{E(y['go0'])}: {E(first[lang])}</span>{chev}</a></div>
  </div>
</div></section>

<section class="hxsc"><div class="wrap">
  <h2>{E(lb['sectionsT'])}</h2><p class="sub">{E(lb['sectionsS'])}</p>
  <ol class="hxsecs">{''.join(secs)}</ol>
</div></section>

<section class="hxsl" id="{SEC['key']}"><div class="wrap">
  <div class="secthead"><p class="eb">{E(lb['section'])}</p><h2>{E(sx['short'])}</h2><p class="sub">{E(sx['lead'])}</p>
  <p class="squote">{E(sx['quote'])}<small>{E(sx['quoteRef'])}</small></p></div>
  <h3 class="h3s" id="lessons">{E(s['listT'])}</h3><p class="sub">{E(s['listS'])}</p>
  <ol class="hxlist">{''.join(rows)}</ol>
  <div class="hxtl2">{tools2}</div>
  <p class="reset-wrap"><button class="linkbtn" id="progReset" type="button" hidden>{E(s['progReset'])}</button></p>
</div></section>
</main>
''' + hx_nav(lang, depth, 1) + footer(lang, depth) + f'<script src="{u}assets/site.js"></script>\n</body>\n</html>\n'

# ------------------------------------------------------------------ weekly tasks (daily task + reminders)
# src/tasks.json holds the weeks; each day: date (YYYY-MM-DD), ar, tr, and an optional href to a page of the site.
# The reminder service lives in remind/worker.js (Cloudflare); it reads docs/tasks.json from the live site.
REMIND_URL = 'https://khareeta.wtawasaw.workers.dev'
TASKS = json.load(open(f'{ROOT}/tasks.json', encoding='utf-8'))
HAS_TASKS = any(w.get('days') for w in TASKS.get('weeks', []))
# ملف الواجبات المنشور لا يكبر مع الشهور: فيه آخر أسبوعين (بترتيب تواريخهما لا بيوم البناء، فالمصدر نفسه يعطي الملف نفسه دائمًا)،
# ولكل أسبوع قبلهما ملفه tasks/<أول أيامه>.json، تطلبه الصفحة فقط إن كان الأسبوعان كلاهما لم يبدآ بعد. وsrc/tasks.json يبقى فيه كل شيء.
week_start = lambda k: min(d['date'] for d in k['days'])
WEEKS = sorted((k for k in TASKS.get('weeks', []) if k.get('days')), key=week_start)
def write_weeks():
    older = WEEKS[:-2]
    if not older: return                                      # أسبوعان فأقل: الملف كما هو
    if len(set(map(week_start, WEEKS))) < len(WEEKS): raise SystemExit('أسبوعان في tasks.json يبدآن في يوم واحد')
    w('tasks.json', json.dumps({**TASKS, 'weeks': WEEKS[-2:], 'older': [week_start(k) for k in older]}, ensure_ascii=False))
    for k in older: w(f'tasks/{week_start(k)}.json', json.dumps(k, ensure_ascii=False))
TS = {
 'ar': dict(nav='الواجبات', title='واجبات الأسبوع',
    sub='واجب صغير كل يوم. اضغط «أنهيتُ» حين تنتهي منه، ويصلك تذكير كل ساعتين نهارًا حتى تضغطه.',
    backHome='الرجوع إلى الصفحة الرئيسية', today='واجب اليوم', week='واجب الأسبوع', openWeek='افتح الواجب', all='كل واجبات الأسبوع', none='لا واجب اليوم.',
    empty='لم تُنشر واجبات هذا الأسبوع بعد.', off='تعذّر تحميل الواجبات الآن. تأكد من الاتصال بالإنترنت وحاول مرة أخرى.', open='افتح', doneOff='أنهيتُ الواجب', doneOn='✓ أنهيتَ الواجب',
    rT='التذكير بالواجب', rOn='فعّل التذكير', askQ='هل تريد أن نذكّرك بواجب الغد؟', askNo='لا، شكرًا', rOff='أوقف التذكير', rIsOn='✓ التذكير مفعّل على هذا الجهاز.',
    rHelp='يصلك إشعار كل ساعتين من 10 صباحًا إلى 10 ليلًا، ويتوقف في اليوم الذي تضغط فيه «أنهيتُ».',
    rIos='على iPhone: ثبّت الموقع أولًا (زر المشاركة ← «إضافة إلى الشاشة الرئيسية»)، ثم افتحه من الشاشة الرئيسية واضغط «فعّل التذكير».',
    rNo='متصفحك لا يدعم الإشعارات. جرّب Chrome على Android، أو ثبّت الموقع على iPhone.',
    rDenied='الإشعارات ممنوعة لهذا الموقع في إعدادات المتصفح. اسمح بها ثم أعد المحاولة.',
    rErr='تعذّر تفعيل التذكير الآن. تأكد من الاتصال بالإنترنت وحاول مرة أخرى.',
    nTitle='واجب اليوم · وتواصوا بالحق', nDone='أنهيتُ',
    goalT='هدف الواجب', stepsT='طريقة التنفيذ', trackT='متابعة اليوم', tSeg='أتممتُ واجب كتاب الكبائر', tKept='أتممتُ واجب درس الإنسانية',
    privQ='جوابك عن هذا السؤال يبقى على جهازك، ولا يدخل في الملف الذي ترسله للمعلّم.', amalT='واجب العمل', ilmT='واجب العلم', tatbiqT='واجب درس الإنسانية · عمل',
    yes='نعم', no='لا', why='سبب الإخفاق إن وقع', whyPh='اكتب السبب باختصار…', counterT='عدد الألفاظ اليوم',
    cmp='يوم الاثنين: {a} · اليوم: {b}', todayTag='اليوم', pledgeT='تعهّد', pledgeOn='✓ تعهّدتُ', pledgeOff='أتعهّد',
    notePh='اكتب هنا…', private='ما تكتبه هنا يُحفظ على جهازك فقط، ولا يراه أحد إلا إذا أرسلته أنت.',
    sendT='أرسِل واجبك للمعلّم', sendTab='أرسِل الواجب', missed='واجب {d} لم يُسجَّل بعد', missedBtn='سجّله الآن', sendHelp='يتحوّل واجب الأسبوع كاملًا إلى ملف PDF باسمك، ترسله للمعلّم بواتساب أو تيليجرام.',
    nameL='اسمك', namePh='اكتب اسمك', sendBtn='أرسِل واجبي', saveBtn='حفظ الملف', noName='اكتب اسمك أولًا.',
    imgDone='أنهى الواجب', imgNot='لم يُنهِ', imgNA='—', imgName='الاسم', imgWeek='من {a} إلى {b}', imgFile='واجبي',
    shareAgain='الملف جاهز، اضغط هنا للمشاركة', picHelp='هاتفك لا يسمح بمشاركة الملف من هنا. اضغط على الصورة مطوّلًا واحفظها في الصور، ثم أرسلها للمعلّم في واتساب.',
    dlDone='بدأ تنزيل ملف PDF، وتجده عادةً في مجلد التنزيلات. افتح واتساب وأرفقه من هناك. وإن لم يظهر الملف فاضغط «حفظ الملف».', shareErr='تعذّرت مشاركة الملف. احفظه بزر «حفظ الملف» ثم أرفقه في واتساب.', pdfErr='تعذّر تجهيز ملف الواجب. أعد تحميل الصفحة وحاول مرة أخرى.',
    progDone='أنجزتَ {a} من {b}', progStart='يبدأ {d}', progAll='✓ أنجزتَ واجب الأسبوع كله'),
 'tr': dict(nav='Ödevler', title='Haftanın ödevleri',
    sub='Her gün küçük bir ödev. Bitirdiğinizde «Bitirdim»e dokunun; dokunana kadar gündüz iki saatte bir hatırlatma gelir.',
    backHome='Ana sayfaya dön', today='Bugünün ödevi', week='Haftanın ödevi', openWeek='Ödevi aç', all='Haftanın bütün ödevleri', none='Bugün ödev yok.',
    empty='Bu haftanın ödevleri henüz yayımlanmadı.', off='Ödevler şu an yüklenemedi. İnternet bağlantınızı kontrol edip yeniden deneyin.', open='Aç', doneOff='Ödevi bitirdim', doneOn='✓ Ödevi bitirdiniz',
    rT='Ödev hatırlatması', rOn='Hatırlatmayı aç', askQ='Yarının ödevini sana hatırlatalım mı?', askNo='Hayır, teşekkürler', rOff='Hatırlatmayı kapat', rIsOn='✓ Bu cihazda hatırlatma açık.',
    rHelp='Sabah 10’dan gece 10’a kadar iki saatte bir bildirim gelir; «Bitirdim»e dokunduğunuz gün durur.',
    rIos='iPhone’da: Önce siteyi yükleyin (Paylaş ← «Ana Ekrana Ekle»), sonra ana ekrandan açıp «Hatırlatmayı aç»a dokunun.',
    rNo='Tarayıcınız bildirimleri desteklemiyor. Android’de Chrome’u deneyin ya da iPhone’da siteyi yükleyin.',
    rDenied='Bu site için bildirimler tarayıcı ayarlarında engellenmiş. İzin verip yeniden deneyin.',
    rErr='Hatırlatma şu an açılamadı. İnternet bağlantınızı kontrol edip yeniden deneyin.',
    nTitle='Bugünün ödevi · Ve Tevâsav bi’l-Hak', nDone='Bitirdim',
    goalT='Ödevin amacı', stepsT='Nasıl uygulanır', trackT='Günün takibi', tSeg='Kebâir kitabı ödevini bitirdim', tKept='Hümanizm dersi ödevini bitirdim',
    privQ='Bu soruya verdiğin cevap cihazında kalır; hocana gönderdiğin dosyaya girmez.', amalT='Amel ödevi', ilmT='İlim ödevi', tatbiqT='Hümanizm dersi ödevi · amel',
    yes='Evet', no='Hayır', why='Aksama olduysa sebebi', whyPh='Sebebi kısaca yaz…', counterT='Bugünkü söz sayısı',
    cmp='Pazartesi: {a} · Bugün: {b}', todayTag='Bugün', pledgeT='Söz', pledgeOn='✓ Söz verdim', pledgeOff='Söz veriyorum',
    notePh='Buraya yaz…', private='Buraya yazdıkların yalnızca cihazında saklanır; sen göndermedikçe kimse görmez.',
    sendT='Ödevini hocana gönder', sendTab='Ödevi gönder', missed='{d} ödevi henüz kaydedilmedi', missedBtn='Şimdi kaydet', sendHelp='Haftanın ödevinin tamamı adınla bir PDF dosyasına dönüşür; onu WhatsApp ya da Telegram ile hocana gönderirsin.',
    nameL='Adın', namePh='Adını yaz', sendBtn='Ödevimi gönder', saveBtn='Dosyayı kaydet', noName='Önce adını yaz.',
    imgDone='Ödevi bitirdi', imgNot='Bitirmedi', imgNA='—', imgName='Ad', imgWeek='{a} – {b}', imgFile='odevim',
    shareAgain='Dosya hazır, paylaşmak için dokun', picHelp='Telefonun dosyayı buradan paylaşmana izin vermiyor. Resme basılı tutup fotoğraflarına kaydet, sonra WhatsApp ile hocana gönder.',
    dlDone='PDF dosyası indiriliyor; genelde İndirilenler klasöründe olur. WhatsApp\'ı açıp oradan ekle. Dosya görünmezse «Dosyayı kaydet»e dokun.', shareErr='Dosya paylaşılamadı. «Dosyayı kaydet» ile kaydedip WhatsApp\'ta ekle.', pdfErr='Ödev dosyası hazırlanamadı. Sayfayı yenileyip tekrar dene.',
    progDone='{b} günden {a} tamamlandı', progStart='Başlangıç: {d}', progAll='✓ Haftanın bütün ödevlerini bitirdiniz'),
}
TS_KEYS = ['doneOff', 'doneOn', 'none', 'empty', 'open', 'rOn', 'rOff', 'rIsOn', 'rHelp', 'rIos', 'rNo', 'rDenied', 'rErr', 'nTitle', 'nDone']

def tasks_attrs(lang):
    t = TS[lang]
    return f'data-remind="{REMIND_URL}" data-tasks="{up(0 if lang == "ar" else 1)}tasks.json" data-ts="{E(json.dumps(t, ensure_ascii=False))}"'

def page_test():
    """Owner-only page: sends one test notification to this device. Hidden (not linked, not in the sitemap,
    not saved offline, noindex); the secret word lives in Cloudflare as TEST_SECRET. Arabic only on purpose."""
    return f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>تجربة الإشعار</title>
<style>body{{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#F5F4EF;color:#4A5257;font-family:'Readex Pro',Tahoma,sans-serif}}
main{{width:100%;max-width:420px;padding:28px 22px;box-sizing:border-box}}h1{{color:#14181A;font-size:24px;margin:0 0 6px}}p{{line-height:1.8;margin:0 0 14px}}
input{{width:100%;box-sizing:border-box;font:inherit;font-size:17px;padding:12px 14px;border-radius:3px;border:1px solid #CFCCC2;background:#FFFFFF;color:#14181A;margin-bottom:14px}}
button{{font:inherit;font-size:17px;font-weight:600;background:#174538;color:#FFFFFF;border:0;border-radius:3px;padding:12px 28px;cursor:pointer;width:100%}}button:disabled{{opacity:.5}}
#msg{{min-height:3em;margin-top:16px;color:#174538}}#st{{font-size:15px;opacity:.85}}</style></head>
<body><main><h1>تجربة الإشعار</h1><p id="st"></p>
<input id="sec" type="password" autocomplete="off" placeholder="كلمة السر" aria-label="كلمة السر">
<button id="go" type="button">أرسل لي إشعارًا تجريبيًا</button><p id="msg" role="status"></p></main>
<script>
(function () {{
  var API = '{REMIND_URL}', IDKEY = 'wt.remind.id', SETTINGS = new URL('__wt_settings.json', location.href).href;
  var $ = function (i) {{ return document.getElementById(i); }};
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(function () {{}});
  function myId() {{ try {{ return JSON.parse(localStorage.getItem(IDKEY)); }} catch (e) {{ return null; }} }}
  function state() {{
    var ok = 'Notification' in window && Notification.permission === 'granted' && myId();
    $('st').textContent = ok ? 'هذا الجهاز مشترك في التذكير، ويمكن تجربته.' : 'هذا الجهاز غير مشترك بعد. افتح صفحة الواجبات وفعّل التذكير ووافق على الإذن، ثم ارجع هنا.';
    return !!ok;
  }}
  async function mark(on) {{
    var c = await caches.open('wt-settings'), r = await c.match(SETTINGS), v = r ? await r.json() : {{}};
    if (on) v.test = Date.now(); else delete v.test;
    await c.put(SETTINGS, new Response(JSON.stringify(v), {{ headers: {{ 'Content-Type': 'application/json' }} }}));
  }}
  state();
  $('go').addEventListener('click', async function () {{
    var msg = $('msg'), btn = $('go'); msg.textContent = '';
    if (!state()) {{ msg.textContent = 'فعّل التذكير أولًا من صفحة الواجبات.'; return; }}
    if (!$('sec').value) {{ msg.textContent = 'اكتب كلمة السر.'; return; }}
    btn.disabled = true; msg.textContent = 'جارٍ الإرسال…'; var sent = false;
    try {{
      await navigator.serviceWorker.ready; await mark(true);
      var r = await fetch(API + '/test', {{ method: 'POST', headers: {{ 'Content-Type': 'application/json' }}, body: JSON.stringify({{ id: myId(), secret: $('sec').value }}) }});
      var d = await r.json().catch(function () {{ return {{}}; }});
      if (r.ok) {{ sent = true; msg.textContent = 'أُرسل. انتظر بضع ثوانٍ ثم انظر إلى الشاشة المنسدلة.'; }}
      else {{
        msg.textContent = r.status === 403 ? 'كلمة السر غير صحيحة.' : r.status === 503 ? 'لم تُضبط كلمة السر في Cloudflare بعد.' : r.status === 410 || r.status === 404 ? 'اشتراك هذا الجهاز انتهى. أوقف التذكير ثم فعّله من جديد في صفحة الواجبات.' : 'تعذّر الإرسال (' + r.status + ').';
      }}
    }} catch (e) {{ msg.textContent = 'تعذّر الاتصال. تحقق من الإنترنت.'; }}
    if (!sent) {{ try {{ await mark(false); }} catch (x) {{}} }}
    btn.disabled = false;
  }});
}})();
</script></body></html>'''

def page_tasks(lang):
    s, t = S[lang], TS[lang]; depth = 0 if lang == 'ar' else 1; u = up(depth)
    other = 'tr/tasks.html' if lang == 'ar' else '../tasks.html'
    crumbs = f'<a href="index.html">{E(s["home"])}</a><span class="sep">›</span><span>{E(t["title"])}</span>'
    head_ = head(lang, f'{t["title"]} · {s["brand"]}', depth, t['sub'])
    head_ = head_.replace('<body tabindex="-1">', '<body tabindex="-1" class="hx hxtsk">', 1)
    return head_ + bar(lang, depth, other, 2) + f'''<main id="main" class="tasks-page" {tasks_attrs(lang)}>
<nav class="crumbs hxcr" aria-label="{CRUMBS[lang]}">{crumbs}</nav>
<section class="hxth"><div class="wrap">
  <h1>{E(t['title'])}</h1><p>{E(t['sub'])}</p>
</div></section>
<section class="hxtb"><div class="wrap">
  <div class="wksk" id="wkSk" aria-hidden="true"></div>
  <div id="wkIntro"></div>
  <div class="rcard" data-rcard="page" hidden></div>
  <div id="wkHead"></div>
  <ol class="tlist" id="taskList"></ol>
  <div id="wkFinal"></div>
  <p class="tprivate">{E(t['private'])}</p>
  <p class="noresult" id="taskEmpty" hidden>{E(t['empty'])}</p>
</div></section>
</main>
''' + hx_nav(lang, depth, 2) + footer(lang, depth) + f'<script src="{u}assets/site.js"></script>\n</body>\n</html>\n'

def today_band(lang):
    """card on the home page with today's task; only when tasks are published. The page carries the last two weeks' light data
       (titles and task texts, not the lessons' texts) and the function that draws the card (from site.js), so the card is
       there at the first paint and nothing below it moves. site.js draws it again if tasks.json is newer."""
    if not HAS_TASKS: return ''
    t = TS[lang]
    pick = lambda o: o if isinstance(o, str) else (o.get(lang) or o.get('ar') or '')
    light = lambda o, keys: {k: pick(o[k]) for k in keys if o.get(k)}
    weeks = [{**light(k, ('title', 'sub')), **({'labels': {x: pick(v) for x, v in k['labels'].items()}} if k.get('labels') else {}),
              'days': [{'date': d['date'], **light(d, ('segment', 'ilm', 'amal', 'tatbiq', 'href')), **({} if d.get('ilm') or d.get('amal') or d.get('tatbiq') else {lang: pick(d)})}
                       for d in k['days']]} for k in WEEKS[-2:]]
    js = open(f'{ROOT}/assets/site.js', encoding='utf-8').read()
    draw = re.sub(r' */\*.*?\*/', '', js[js.index('/*<homecard>'):js.index('/*</homecard>*/')], flags=re.S)
    data = json.dumps(weeks, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return f'''<section class="band" id="todayBand" hidden {tasks_attrs(lang)}><div class="wrap">
  <div class="today"><span class="ic">{I['quiz']}</span><div><p class="where" id="todayWhere">{E(t['today'])}</p><p class="tseg" id="todaySeg"></p><p class="ttext" id="todayText"></p><a class="btn tgo" href="tasks.html">{E(t['all'])}</a></div><button class="donebtn" type="button" id="todayDone"></button></div>
  <div class="rcard" data-rcard="home" hidden></div>
</div></section>
<script>(function () {{ const box = document.getElementById('todayBand');{draw}homeCard(window.__wk = {data}); }})()</script>
'''

SEARCH_I = '<svg aria-hidden="true" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="1.5"><circle cx="11.5" cy="11.5" r="9.5"/><path d="M18.2168 18.2178L21.9994 22.0004"/></g></svg>'

COVERS = json.load(open(f'{os.path.dirname(os.path.abspath(__file__))}/home_covers.json', encoding='utf-8'))
COVKEY = {'la-ilaha': 'haqiqa', 'tawhid': 'kitab', 'fiqh-muyassar': 'fiqh', 'usul-thalatha': 'usul', 'kabair': 'kabair', 'riyad': 'riyad', 'wajeez': 'wajiz'}

# صور الأفنية خلف القوس في الأغلفة من ويكيميديا كومنز، ورخصها (CC BY / CC BY-SA) توجب ذكر المصوّر
COV_PHOTOS = [('Radosław Botev', 'Sultan_Hasan_Mosque-Madrasa_central_courtyard_2019_(3).jpg', 'cairo'),
              ('R Prazeres', 'Ben_Youssef_Madrasa_DSCF5986.jpg', 'yusuf'),
              ('Ariel Gera', 'Attarine_-_courtyard_arch.jpg', 'attarin'),
              ('Bjørn Christian Tørrissen', 'Bou_Inania_Madrasa_2011.jpg', 'inania'),
              ('Dosseman', 'Edirne_Selimiye_Mosque_Courtyard_Ablutions_fountain_in_2006_2410.jpg', 'selimiye'),
              ('Dosseman', 'Edirne_Selimiye_Mosque_Courtyard_View_to_SE_055.jpg', 'selimiye'),
              ('Lundeux', 'Medersa-Ben-Youssef-01.jpg', 'yusuf')]
COV_PLACES = {
  'ar': {'cairo': 'مدرسة السلطان حسن، القاهرة', 'yusuf': 'مدرسة ابن يوسف، مراكش', 'attarin': 'مدرسة العطارين، فاس',
         'inania': 'المدرسة البوعنانية، فاس', 'selimiye': 'جامع السليمية، أدرنة'},
  'tr': {'cairo': 'Sultan Hasan Medresesi, Kahire', 'yusuf': 'İbn Yusuf Medresesi, Marakeş', 'attarin': 'Attârîn Medresesi, Fas',
         'inania': 'Bû İnâniyye Medresesi, Fas', 'selimiye': 'Selimiye Camii, Edirne'}}

CREDITS = {
  'ar': dict(title='حقوق الصور', sub='مصادر الصور المستعملة في المنصة',
             h='صور الأفنية في أغلفة السلاسل',
             p='الأفنية التي تُرى من خلف القوس في أغلفة السلاسل صور فوتوغرافية من ويكيميديا كومنز، منشورة برخص المشاع الإبداعي (CC BY / CC BY-SA)، وهذه أسماء مصوّريها:',
             by='تصوير', see='الصورة ورخصتها', foot='حقوق الصور'),
  'tr': dict(title='Görsel Hakları', sub='Platformda kullanılan görsellerin kaynakları',
             h='Seri kapaklarındaki avlu fotoğrafları',
             p="Seri kapaklarında kemerin ardından görünen avlular, Wikimedia Commons'tan alınmış ve Creative Commons (CC BY / CC BY-SA) lisanslarıyla yayımlanmış fotoğraflardır. Fotoğrafçıları:",
             by='Fotoğraf', see='Fotoğraf ve lisansı', foot='Görsel hakları')}

def page_credits(lang):
    """صفحة حقوق الصور: أسماء مصوّري صور الأفنية في الأغلفة، كما تشترط رخصها (رابطها في آخر كل صفحة)"""
    s, C = S[lang], CREDITS[lang]; depth = 0 if lang == 'ar' else 1; u = up(depth)
    other = 'tr/credits.html' if lang == 'ar' else '../credits.html'
    items = ''.join(f'<li>{E(COV_PLACES[lang][pl])} · {E(C["by"])}: <bdi>{E(who)}</bdi> · '
                    f'<a href="https://commons.wikimedia.org/wiki/File:{E(f)}" rel="noopener" target="_blank">{E(C["see"])}</a></li>'
                    for who, f, pl in COV_PHOTOS)
    crumbs = f'<a href="index.html">{E(s["home"])}</a><span class="sep">›</span><span>{E(C["title"])}</span>'
    return hx_body(head(lang, f'{C["title"]} · {s["brand"]}', depth, C['sub']), ' hxtxt hxpg') + bar(lang, depth, other) + f'''<main id="main">
<nav class="crumbs hxcr" aria-label="{CRUMBS[lang]}">{crumbs}</nav>
<section class="hxth"><div class="wrap">
  <h1>{E(C['title'])}</h1><p>{E(C['sub'])}</p>
</div></section>
<section class="hxtb"><div class="wrap"><article class="prose policy">
  <h2>{E(C['h'])}</h2><p>{E(C['p'])}</p>
  <ul>{items}</ul>
</article></div></section>
</main>
''' + hx_nav(lang, depth, -1) + footer(lang, depth) + f'<script src="{u}assets/site.js"></script>\n</body>\n</html>\n'

def hx_cover(slug, lang, u, lazy=False):
    """غلاف السلسلة بالتصميم الجديد: الصورة، وفوقها نصّها في مواضعه المعتمدة (الصورة بلا كتابة).
       lazy (الرئيسية): لا تُنزَّل الصورة إلا حين يقترب القارئ منها، فلا يثقل فتح الرئيسية بكثرة السلاسل"""
    k = COVKEY.get(slug)
    if not k: return ''
    g = COVERS[lang][k]
    # العنوان وسطره داخل الإطار الذهبي للرقّ، بحجم واحد لكل السلاسل؛ السطر الطويل ينقسم سطرين متوازنين ولا يخرج من الإطار
    t = ''.join(f'<span>{E(l["t"])}</span>' for l in g['lines'])
    return ((f'<span class="hxcov" aria-hidden="true"><img src="{u}assets/home/cov-{k}.jpg" alt="" loading="lazy" decoding="async">' if lazy else
             f'<span class="hxcov" aria-hidden="true" style="--img:url(home/cov-{k}.jpg)">')
            + f'<span class="c" style="top:22.8%;--fs:{g["catSize"]}">{E(g["cat"])}</span>'
            f'<span class="fr"><span class="t">{t}</span><span class="s">{E(g["sub"])}</span></span></span>')

def hx_nav(lang, depth, active):
    """شريط التنقل السفلي في الهاتف (الهوية الجديدة): الرئيسية، السلاسل، الواجبات، الباحث الحديثي"""
    s = S[lang]; home = home_of(lang, depth); root = home[:-len('index.html')]
    nav = [(home, s['home']), (home + '#series', LIB[lang]['nav']), (root + 'tasks.html', TS[lang]['nav']), (root + 'hadith.html', HAD[lang]['nav'])]
    links = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if i == active else ""}>{E(t)}</a>' for i, (h, t) in enumerate(nav))
    label = 'التنقل في الموقع' if lang == 'ar' else 'Site içinde gezinme'
    return f'<nav class="hxnav" aria-label="{E(label)}">{links}</nav>'

TOOLS_HX = {
  'ar': dict(h='أدوات المنصة', items=[('map', 'الخرائط', 'خريطة ذهنية لكل درس', 'map.html'), ('matn', 'الباحث الحديثي', 'تحقّق من حديث سمعته', 'hadith.html'),
        ('quiz', 'الواجبات', 'واجب يومي وأسبوعي', 'tasks.html'), ('qa', 'الاختبارات', 'اختبر نفسك في كل درس', 'quiz-all.html')]),
  'tr': dict(h='Platformun araçları', items=[('map', 'Haritalar', 'Her ders için zihin haritası', 'map.html'), ('matn', 'Hadis Arayıcı', 'Duyduğun bir hadisi doğrula', 'hadith.html'),
        ('quiz', 'Ödevler', 'Günlük ve haftalık ödev', 'tasks.html'), ('qa', 'Testler', 'Her derste kendini dene', 'quiz-all.html')]),
}

def page_library(lang):
    """home page: every series, with search, category filter, «continue where you stopped» and the latest lessons"""
    s, lb = S[lang], LIB[lang]; depth = 0 if lang == 'ar' else 1; u = up(depth)
    other = 'tr/index.html' if lang == 'ar' else '../index.html'
    catname = dict((c, ar if lang == 'ar' else tr) for c, ar, tr in CATS)
    counts = {c: sum(1 for x in SERIES if x['cat'] == c) for c, _, _ in CATS}
    cats = f'<li><button type="button" class="on" aria-pressed="true" data-cat="">{E(lb["all"])}<span>{DIG(lang, len(SERIES))}</span></button></li>'
    cats += ''.join(f'<li><button type="button" aria-pressed="false" data-cat="{c}">{E(catname[c])}<span>{DIG(lang, counts[c])}</span></button></li>' for c, _, _ in CATS if counts[c])
    cards, soon = [], []
    # ready series first, then the ones in preparation, then «soon»; the order inside each group stays as in SERIES
    for x in sorted(SERIES, key=lambda x: ('live', 'prep', 'soon').index(x['status'])):
        by = x['byAr'] if lang == 'ar' else x['byTr']
        q = ' '.join([x['ar'], x['tr'], by, catname[x['cat']]] + [sec['ar'] + ' ' + sec['tr'] for sec in x.get('sections', [])])
        if x['status'] == 'live':
            secs = x['sections']; allL = [L for sec in secs for L in sec['lessons']]; live = [L for L in allL if L['live']]
            names = ' · '.join(sec[lang] for sec in secs)
            q += ' ' + ' '.join(L['ar'] + ' ' + L['tr'] for L in live)
            body = f'''<p class="sec">{I['text']}<span>{E(names)}</span></p><p class="meta">{E(sections_count(lang, len(secs)))} · {E(published(lang, len(live)))}</p>
<p class="sprog" data-lessons="{','.join(str(L['n']) for L in live)}" hidden></p>
<div class="ft"><a class="go" href="{x['page']}">{E(lb['open'])} <span aria-hidden="true">{'←' if lang == 'ar' else '→'}</span></a></div>'''
            title = f'<a href="{x["page"]}">{E(x[lang])}</a>'
        else:
            # not available yet: one short card (title + state), so the student reaches the lessons sooner
            cards.append(f'''<li class="scard mini {x['cat']} {x['status']}" data-cat="{x['cat']}" data-q="{E(q)}">{hx_cover(x['slug'], lang, u, lazy=True)}<div class="cover"><div class="top"><p class="tag">{E(catname[x['cat']])}</p><span class="spill {x["status"]}">{E(lb["st"][x["status"]])}</span></div><h3>{E(x[lang])}</h3>{f'<p class="by">{E(by)}</p>' if by else ''}</div></li>''')
            continue
        cards.append(f'''<li class="scard {x['cat']} {x['status']}" data-cat="{x['cat']}" data-q="{E(q)}">{hx_cover(x['slug'], lang, u, lazy=True)}<div class="cover"><p class="tag">{E(catname[x['cat']])}</p><h3>{title}</h3>{f'<p class="by">{E(by)}</p>' if by else ''}</div>
<div class="bd">{body}</div></li>''')
    # latest lessons, newest first, from every live series
    rows, cont = [], {}
    for x in SERIES:
        for sec in x.get('sections', []):
            for L in sec['lessons']:
                if not L['live']: continue
                where = f'{x[lang]} · {sec[lang]}'
                cont[L['n']] = dict(t=f'{s["lesson"]} {DIG(lang, L["num"])}: {L[lang]}', w=where)
                rows.append(f'''<li class="lrow live" data-q="{E(L['ar'] + ' ' + L['tr'] + ' ' + x['ar'] + ' ' + x['tr'] + ' ' + sec['ar'] + ' ' + sec['tr'])}"><div><p class="where">{E(where)} · {E(s['lesson'])} {DIG(lang, L['num'])}</p><h3><a href="{L['slug']}/index.html">{E(L[lang])}</a></h3><p class="lprog" data-lesson="{L['n']}" hidden></p></div><a class="pill" href="{L['slug']}/index.html">{E(lb['openL'])}</a></li>''')
    rows.reverse(); rows = rows[:5]
    redirect = f'''<script>{{ const h = location.hash, m = /^#l(\\d+)$/.exec(h); if (m) {{ window.__nav && __nav.R('map.html'); location.replace('map.html' + h); }} else if (h === '#lessons') {{ window.__nav && __nav.R('{MAIN_PAGE}'); location.replace('{MAIN_PAGE}#lessons'); }} }}</script>'''
    data = json.dumps(cont, ensure_ascii=False).replace('</', '<\\/')
    T = TOOLS_HX[lang]
    tools = ''.join(f'<li><a href="{h}"><span class="ti" aria-hidden="true">{HAD_I if k == "matn" else I[k]}</span><span><b>{E(t)}</b><small>{E(d)}</small></span></a></li>' for k, t, d, h in T['items'])
    # صورة الواجهة هي أكبر عنصر في أول شاشة، لكنها خلفية لا يكتشفها المتصفح إلا بعد ملف الأنماط؛ فتُطلب من البداية
    page = head(lang, f'{s["brand"]} · {lb["title"]}', depth, lb['lead'],
                extra=f'<link rel="preload" as="image" href="{"../" * depth}assets/home/hero.jpg" fetchpriority="high">')
    assert page.count('<body tabindex="-1">') == 1, 'وسم body تغيّر: أنماط الهوية الجديدة (hx) لن تُطبَّق'
    page = page.replace('<body tabindex="-1">', '<body tabindex="-1" class="hx hxhome">', 1)
    return page + redirect + bar(lang, depth, other, 0) + f'''<main id="main" class="lib">
<section class="hero hxhero" style="--hero:url(home/hero.jpg)"><div class="wrap"><div class="in">
  <div><p class="eb">{E(s['eb'])}</p><h1>{E(lb['hero'])}</h1><p class="lead">{E(lb['lead'])}</p>
  <label class="srch">{SEARCH_I}<input id="libQ" type="search" placeholder="{E(lb['search'])}" aria-label="{E(lb['search'])}" autocomplete="off"></label></div>
</div></div></section>

<div class="hxpair">{today_band(lang)}<section class="band" id="contBand" hidden><div class="wrap">
  <h2>{E(lb['contT'])}</h2>
  <div class="cont"><span class="ic">{I['text']}</span><div><p class="where" id="contW"></p><h3 id="contT"></h3><p class="lprog" id="contP" hidden></p></div><a class="btn" id="contA" href="#">{E(lb['contB'])}</a></div>
</div></section></div>
<section class="band tight" id="cardBand" data-due="{E(CARDS[lang]['homeDue'])}" data-none="{E(CARDS[lang]['homeNone'])}" hidden><div class="wrap">
  <div class="cont cardcont"><span class="ic">{I['quiz']}</span><div><p class="where">{E(CARDS[lang]['homeT'])}</p><h3 id="cardMsg"></h3></div><a class="btn" href="cards.html">{E(CARDS[lang]['homeB'])}</a></div>
</div></section>


<section class="band tight" id="latest"><div class="wrap"><details class="ldd" id="latestDD" open data-u="1">
  <summary><h2>{E(lb['latestT'])}</h2><span class="cnt">{DIG(lang, len(rows))}</span><span class="chev" aria-hidden="true"></span></summary>
  <ol class="list">{''.join(rows)}</ol>
</details></div></section>

<section class="band tight" id="inBand" hidden><div class="wrap">
  <h2>{E(lb['inT'])}</h2><p class="sub" id="inCount"></p>
  <ol class="hits" id="inHits"></ol>
  <p><button class="btn line" id="inMore" type="button" hidden>{E(lb['inMore'])}</button></p>
</div></section>

<section class="band" id="series"><div class="wrap">
  <h2>{E(lb['seriesT'])}</h2>
  <ul class="cats" aria-label="{E(lb['seriesT'])}">{cats}</ul>
  <ul class="sgrid">{''.join(cards)}</ul>
  <p class="noresult" id="noResult" data-off="{E(lb['noSearch'])}" hidden>{E(lb['noResult'])}</p>
</div></section>

<section class="band tight" id="toolsBand"><div class="wrap">
  <h2>{E(T['h'])}</h2>
  <ul class="hxtools">{tools}</ul>
</div></section>

<section class="band tight" id="teaserBand"><div class="wrap">
  <div class="teaser">
    <div class="vbox player" data-soon="{E(s['tzSoon'])}" data-logo="{u}media/logo.webp"><video controls preload="none" playsinline poster="{u}media/poster-teaser.jpg" data-check data-near><source src="{u}media/teaser.mp4" type="video/mp4"></video></div>
    <div><h2>{E(s['tzT'])}</h2><p>{E(s['tzD'])}</p></div>
  </div>
</div></section>
</main>
<script type="application/json" id="libData">{data}</script>
''' + footer(lang, depth) + hx_nav(lang, depth, 0) + f'<script src="{u}assets/site.js"></script>\n</body>\n</html>\n'

def lesson_paths(lang, L):
    """relative links from a lesson folder page (l1/x.html or tr/l1/x.html)"""
    n, sl = L['n'], L['slug']
    return dict(
        home='../index.html',
        text='text.html',
        slides='slides.html', qa='qa.html', quiz='quiz.html', hub='index.html',
        map=f'../map.html#l{n}',
        media='../media/' if lang == 'ar' else '../../media/',
        assets='../assets/' if lang == 'ar' else '../../assets/',
        other=lambda page: (f'../tr/{sl}/{page}' if lang == 'ar' else f'../../{sl}/{page}'),
    )

def phead(lang, L, title, sub, crumbs_extra=None):
    s = S[lang]; X, SEC = where_of(L); sx = SECT[L['sk']][lang]; k = L['num']
    eb = f'{s["lesson"]} {DIG(lang, k)} · ' + (f'{sx["point"]} {sx["ord"][k-1]} {sx["of"]}' if lang == 'ar' else f'{sx["ord"][k-1]} {sx["point"]} {sx["of"]}')
    cr = f'<a href="../index.html">{E(s["home"])}</a><span class="sep">›</span><a href="../{X["page"]}#{SEC["key"]}">{E(X[lang])}</a><span class="sep">›</span>'
    if crumbs_extra:
        cr += f'<a href="index.html">{E(s["lesson"])} {DIG(lang, k)}</a><span class="sep">›</span><span>{E(crumbs_extra)}</span>'
    else:
        cr += f'<span>{E(s["lesson"])} {DIG(lang, k)}</span>'
    return f'''<section class="phead">{ORN}<div class="wrap">
  <nav class="crumbs" aria-label="{CRUMBS[lang]}">{cr}</nav>
  <p class="eb">{E(eb)}</p><h1>{E(title)}</h1>{f'<p>{E(sub)}</p>' if sub else ''}
</div></section>
'''

def hx_ihead(lang, L, title, sub, crumb):
    """رأس صفحات الدرس الداخلية بالهوية الجديدة: فتات خبز (للشاشات الواسعة) + زر رجوع إلى الدرس + العنوان"""
    s = S[lang]; X, SEC = where_of(L); k = L['num']
    cr = (f'<a href="../index.html">{E(s["home"])}</a><span class="sep">›</span><a href="../{X["page"]}#{SEC["key"]}">{E(X[lang])}</a><span class="sep">›</span>'
          f'<a href="index.html">{E(s["lesson"])} {DIG(lang, k)}</a><span class="sep">›</span><span>{E(crumb)}</span>')
    bk = f'<a class="hxbk" href="index.html">{CHEV}<span>{E(s["lesson"])} {DIG(lang, k)} · {E(L[lang])}</span></a>'
    return (f'<nav class="crumbs hxcr" aria-label="{CRUMBS[lang]}">{cr}</nav>\n'
            f'<section class="hxth"><div class="wrap">{bk}<h1>{E(title)}</h1>' + (f'<p>{E(sub)}</p>' if sub else '') + '</div></section>\n')

def hx_body(page, extra=''):
    assert page.count('<body tabindex="-1">') == 1, 'وسم body تغيّر: أنماط الهوية الجديدة (hx) لن تُطبَّق'
    return page.replace('<body tabindex="-1">', f'<body tabindex="-1" class="hx hxqz hxin{extra}">', 1)

LCOV = json.load(open(f'{os.path.dirname(os.path.abspath(__file__))}/lesson_covers.json', encoding='utf-8'))

LSS = {
 'ar': dict(st=['اقرأ', 'راجع', 'أجب', 'اختبر'], none='لم تبدأ بعد', done='مكتملة', here='أنت هنا · {c} من {n}', part='{c} من {n}',
            ofn='الدرس {k} من {m}', path='طريق الدرس', pathAria='محطات الدرس', go0='ابدأ', go1='تابع', go2='راجع', written='الدرس المكتوب',
            tools='أدوات الدرس', toolsSub='مرتَّبة على محطات الطريق الأربع: اقرأ، ثم راجع، ثم أجب، ثم اختبر.',
            soon='قريبًا إن شاء الله', vT='فيديو الدرس', vS='يُضاف في النسخ القادمة، وبقية الدرس جاهزة الآن', share='للطباعة والمشاركة',
            doneNote='اضغطه بعد أن تمرّ على محطات الطريق الأربع.', back='رجوع', nextL='الدرس التالي', prevL='الدرس السابق'),
 'tr': dict(st=['Oku', 'Tekrar et', 'Cevapla', 'Sına'], none='Henüz başlanmadı', done='Tamamlandı', here='Buradasın · {c}/{n}', part='{c}/{n}',
            ofn='Ders {k} / {m}', path='Dersin yolu', pathAria='Dersin durakları', go0='Başla', go1='Devam', go2='Gözden geçir', written='Yazılı ders',
            tools='Dersin araçları', toolsSub='Dört durağa göre sıralı: önce oku, sonra tekrar et, cevapla, sına.',
            soon='Yakında, inşallah', vT='Ders videosu', vS='Sonraki sürümlerde eklenecek; dersin geri kalanı şimdiden hazır', share='Yazdırma ve paylaşma',
            doneNote='Dört durağı da gezdikten sonra dokunun.', back='Geri', nextL='Sonraki ders', prevL='Önceki ders'),
}
CHEV = '<svg aria-hidden="true" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 5L15 12L9 19"/></svg>'
PLAY = '<svg aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" d="M20.4086 9.35258C22.5305 10.5065 22.5305 13.4935 20.4086 14.6474L7.59662 21.6145C5.53435 22.736 3 21.2763 3 18.9671L3 5.0329C3 2.72368 5.53435 1.26402 7.59661 2.38548L20.4086 9.35258Z"/></svg>'

def video_ready(L, lang):
    v = L.get('videoTr' if lang == 'tr' else 'video')
    return bool(v) and os.path.exists(os.path.join(OUT, 'media', v))

def hx_verse(ar, tr=''):
    """الآية أو الحديث بشكل هادئ تحت مقدّمة الصفحة: النص العربي، وتحته المعنى بالتركية إن وُجد"""
    if not ar: return ''
    ar = ar if ar.startswith('<') else f'<span lang="ar" dir="rtl">{E(ar)}</span>'
    return f'<div class="hxq"><p class="a">{ar}</p>' + (f'<p class="m">{E(tr)}</p>' if tr else '') + '</div>'

def hx_lcover(L, lang, base, lazy=False):
    """غلاف الدرس بالتصميم الجديد: الصورة بلا كتابة، وفوقها النص في مواضعه المعتمدة. lazy (صفحة السلسلة): كما في hx_cover"""
    g = LCOV[lang].get(str(L['n']))
    if not g: return ''
    cx = g['cx']
    def at(top, cls, txt, size):
        return f'<span class="{cls}" style="top:{top};left:{cx};--fs:{size}">{E(txt)}</span>'
    def div(top):
        return f'<span class="dv" style="top:{top};left:{cx};width:{g["divW"]}"><i></i></span>'
    t = ''.join(at(l['top'], 't', l['t'], g['tSize']) for l in g['lines'])
    return ((f'<div class="lcov" aria-hidden="true"><img src="{base}assets/lessons/{g["img"]}.jpg" alt="" loading="lazy" decoding="async">' if lazy else
             f'<div class="lcov" aria-hidden="true" style="--img:url(lessons/{g["img"]}.jpg)">')
            + at(g['catTop'], 'c', g['cat'], g['catSize']) + div(g['d1']) + t + div(g['d2']) + at(g['subTop'], 's', g['sub'], g['subSize']) + '</div>')

def page_hub(lang, L):
    s = S[lang]; x = LSS[lang]; P = lesson_paths(lang, L); depth = 1 if lang == 'ar' else 2
    n = L['n']; base = up(depth)
    SL = sect_live(L); idx = SL.index(L); X, SEC = where_of(L)
    desc = L['descAr'] if lang == 'ar' else L['descTr']
    st_tools = [
        [tool('text', s['tText'], P['text'])] + ([tool('text', s['tSharh'], 'sharh.html')] if L['n'] in SHARH else []),
        [tool('slides', s['tSlides'], P['slides']), tool('map', s['tMap'], P['map'])],
        [tool('qa', s['tQA'], P['qa'])],
        [tool('quiz', s['tQuiz'], P['quiz'])],
    ]
    stations = ''
    for i, ts in enumerate(st_tools):
        cnt = len(ts)
        if i == 0 and not video_ready(L, lang):
            ts = ts + [f'<span class="tool soonv" aria-disabled="true"><span class="ic">{PLAY}</span><span><b>{E(x["vT"])}</b><small>{E(x["soon"])}</small></span><em>{E(x["soon"])}</em></span>']
        stations += (f'<section class="hxst" data-st="{i}"><header><span class="no">{DIG(lang, i+1)}</span>'
                     f'<h3>{E(x["st"][i])}</h3><span class="stat" data-none="{E(x["none"])}" data-done="{E(x["done"])}" data-here="{E(x["here"])}" data-part="{E(x["part"])}">{E(x["none"])}</span></header>'
                     f'<div class="tg">{"".join(ts)}</div></section>')
    nodes = ''.join(f'<li data-st="{i}"><i></i><b>{E(t)}</b></li>' for i, t in enumerate(x['st']))
    labs = ' '.join(f'data-l-{k}="{E(v)}"' for k, v in {'text': s['tText'][0], 'slides': s['tSlides'][0], 'map': s['tMap'][0], 'qa': s['tQA'][0], 'quiz': s['tQuiz'][0]}.items())
    hint = f'data-h0="{E(LSH[lang][0])}" data-h1="{E(LSH[lang][1])}" data-h2="{E(LSH[lang][2])}"'
    sh = share_img(lang, L)
    rows = ''
    if (L['n'], lang) in SUM:
        rows += f'<a class="row" href="summary.html"><span class="ic">{I["sum"]}</span><span><b>{E(s["tSum"][0])}</b><small>{E(s["tSum"][1])}</small></span>{CHEV}</a>'
    if sh:
        rows += f'<a class="row" download href="{P["media"]}{sh}"><span class="ic">{I["share"]}</span><span><b>{E(s["tShare"][0])}</b><small>{E(s["tShare"][1])}</small></span>{CHEV}</a>'
    sharebox = f'<section class="hxsh"><h2>{E(x["share"])}</h2><div class="rows">{rows}</div></section>' if rows else ''
    vid = player(lang, L, P['media'][:-6])
    g0 = LCOV[lang].get(str(n))
    soonbg = f' style="--img:url(lessons/{g0["img"]}.jpg)"' if g0 else ''
    soon = (f'<div class="vsoon"{soonbg}><span class="bdg">{E(x["soon"])}</span><span class="pl">{PLAY}</span>'
            f'<b>{E(x["vT"])}</b><small>{E(x["vS"])}</small></div>')
    video = f'<section class="hxvid"><h2>{E(x["vT"])}</h2>{soon if 'class="wip"' in vid else vid}</section>'
    pager = ''
    if idx < len(SL) - 1:
        nx = SL[idx+1]; pager += f'<a class="nx" href="../{nx["slug"]}/index.html"><span><small>{E(x["nextL"])} · {E(s["lesson"])} {DIG(lang, nx["num"])}</small><b>{E(nx[lang])}</b></span>{CHEV}</a>'
    if idx > 0:
        pv = SL[idx-1]; pager += f'<a class="pv" href="../{pv["slug"]}/index.html"><span><small>{E(x["prevL"])} · {E(s["lesson"])} {DIG(lang, pv["num"])}</small><b>{E(pv[lang])}</b></span>{CHEV}</a>'
    total = len(where_of(L)[1]['lessons'])
    ofn = x['ofn'].format(k=DIG(lang, L['num']), m=DIG(lang, total))
    cov = hx_lcover(L, lang, base)
    cr = (f'<a href="../index.html">{E(s["home"])}</a><span class="sep">›</span><a href="../{X["page"]}">{E(X[lang])}</a><span class="sep">›</span>'
          f'<a href="../{X["page"]}#{SEC["key"]}">{E(SEC[lang])}</a><span class="sep">›</span><span>{E(s["lesson"])} {DIG(lang, L["num"])}: {E(L[lang])}</span>')
    eb = (LCOV[lang].get(str(n)) or {}).get('sub') or f'{X[lang]} · {SEC[lang]}'
    back = f'<a class="hxback" href="../{X["page"]}#{SEC["key"]}" aria-label="{E(x["back"])}">{CHEV}</a>'
    page = head(lang, f'{L[lang]} · {SEC[lang]} · {X[lang]}', depth, desc, image=share_img(lang, L))
    assert page.count('<body tabindex="-1">') == 1, 'وسم body تغيّر: أنماط الهوية الجديدة (hx) لن تُطبَّق'
    page = page.replace('<body tabindex="-1">', '<body tabindex="-1" class="hx hxless">', 1)
    return page + bar(lang, depth, P['other']('index.html'), 1) + f'''<main id="main" data-lesson="{n}">
<nav class="crumbs hxcr" aria-label="{CRUMBS[lang]}">{cr}</nav>
<section class="hxlh"><div class="wrap">
  <div class="hxcvw">{back}{cov}</div>
  <div class="hxtx">
    <p class="eb">{E(eb)}</p><h1>{E(L[lang])}</h1><p class="lead">{E(desc)}</p>
    {hx_verse(L.get('verse'), L.get('verseTr') if lang == 'tr' else '')}
    <p class="meta">{E(ofn)}</p>
    <div class="hxj" {labs} {hint} data-all="{E(x['done'])}"><div class="top"><h2>{E(x['path'])}</h2><p class="hint" aria-live="polite"></p></div><ol aria-label="{E(x['pathAria'])}">{nodes}</ol></div>
    <div class="acts"><a class="hxgo" href="{P['text']}" data-g0="{E(x['go0'])}" data-g1="{E(x['go1'])}" data-g2="{E(x['go2'])}"><span>{E(x['go0'])}: {E(s['tText'][0])}</span>{CHEV}</a></div>
  </div>
</div></section>

<section class="hxtl"><div class="wrap">
  <div class="hd"><h2>{E(x['tools'])}</h2><p>{E(x['toolsSub'])}</p></div>
  <div class="hxsts">{stations}</div>
</div></section>

<section class="hxbt"><div class="wrap">
  <div class="c1">{video}</div>
  <div class="c2">{sharebox}<div class="dn">{done_btn(lang, n, 'lesson', 'donebtn big')}<p>{E(x['doneNote'])}</p></div><nav class="hxpg">{pager}</nav></div>
</div></section>
</main>
''' + hx_nav(lang, depth, 1) + footer(lang, depth) + dialog(lang) + f'<script src="{P["assets"]}site.js"></script>\n</body>\n</html>\n'

LSH = {'ar': ('ابدأ من محطة «اقرأ»', 'أنهيتَ {k} من {m} محطات · أنت الآن في: {c}', 'أنهيتَ المحطات الأربع'),
       'tr': ('«Oku» durağından başlayın', '{m} duraktan {k} tanesini bitirdiniz · şimdi: {c}', 'Dört durağı da bitirdiniz')}


_YES, _NO = {'نعم', 'Evet'}, {'لا', 'Hayır'}

def tables_to_cards(body):
    """Tables read badly on a phone, so every lesson table becomes cards (decided with the author):
       - a comparison table (empty top-left cell, 2+ things compared) → one card per compared thing;
       - a table whose last column is only yes/no → a short list with ✓ / ✗;
       - any other table → one card per row, titled by its first cell.
       Decision tables are written by hand in the lesson as <ol class="flow"> question steps."""
    def conv(m):
        t = m.group(1)
        head = [c.strip() for c in re.findall(r'<th[^>]*>(.*?)</th>', t, re.S)]
        rows = [[c.strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)] for r in re.findall(r'<tr>(.*?)</tr>', t, re.S)]
        rows = [r for r in rows if r]
        n = len(head)
        if not rows or n < 2: return m.group(0)
        last = {re.sub('<[^>]+>', '', r[-1]).strip() for r in rows}
        if n >= 3 and last <= (_YES | _NO):
            li = ''.join(f'<li><span class="ic {"yes" if re.sub("<[^>]+>", "", r[-1]).strip() in _YES else "no"}" aria-hidden="true">'
                         f'{"✓" if re.sub("<[^>]+>", "", r[-1]).strip() in _YES else "✗"}</span><span><strong>{re.sub("</?strong>", "", r[0])}</strong>: '
                         + '، '.join(r[1:-1]) + f' <span class="vlh">({head[-1]} {r[-1]})</span></span></li>' for r in rows)
            return f'<ul class="vl">{li}</ul>'
        if not re.sub('<[^>]+>', '', head[0]).strip() and n >= 3:
            cards = ''.join(f'<div class="cc"><h4>{head[j]}</h4><dl>' + ''.join(f'<dt>{re.sub("</?strong>", "", r[0])}</dt><dd>{r[j]}</dd>' for r in rows) + '</dl></div>' for j in range(1, n))
            return f'<div class="cmp">{cards}</div>'
        out = []
        for r in rows:
            title = re.sub('</?strong>', '', r[0])
            if n == 2: inner = f'<p>{r[1]}</p>'
            else: inner = '<dl>' + ''.join(f'<dt>{head[j]}</dt><dd>{r[j]}</dd>' for j in range(1, n)) + '</dl>'
            out.append(f'<div class="rc"><h4>{title}</h4>{inner}</div>')
        return f'<div class="rcs">{"".join(out)}</div>'
    return re.sub(r'<div class="tbl"><table>(.*?)</table></div>', conv, body, flags=re.S)

def lesson_doc(lang, L):
    """The written lesson: markdown → (html body, its table of contents).
       Used by the lesson page and by the search index, so both always see the same headings and ids."""
    md = open(f'{ROOT}/content/{L["doc"]}-{lang}.md', encoding='utf-8').read()
    body = markdown.markdown(md, extensions=['tables', 'sane_lists'])
    body = re.sub(r'<table>', '<div class="tbl"><table>', body); body = body.replace('</table>', '</table></div>')
    body = tables_to_cards(body)
    toc = []; c = [0]
    def hid(m):
        c[0] += 1; tag, txt = m.group(1), m.group(2)
        i = f's{c[0]}'
        if tag == 'h2': toc.append((i, re.sub('<[^>]+>', '', txt)))
        return f'<{tag} id="{i}">{txt}</{tag}>'
    body = re.sub(r'<(h[23])>(.*?)</\1>', hid, body)
    body = ayahify(body)
    if lang == 'tr': body = arabify(body)
    return body, toc

def plain(h):
    """html → the words in it, one space between them (for the search index)"""
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()

def search_index(lang):
    """What the search on the home page looks in: every section of every written lesson, and every question.
       Each entry: [lesson number, where it is, link, text]. The file is saved for offline use with the rest."""
    out = []
    for L in ALL_LIVE:
        n, sl = L['n'], L['slug']
        body, _ = lesson_doc(lang, L)
        # split the lesson at its main headings: one entry per section, linking to that heading
        parts = re.split(r'<h2 id="(s\d+)">(.*?)</h2>', body)
        for k in range(1, len(parts), 3):
            sid, hd, txt = parts[k], plain(parts[k + 1]), plain(parts[k + 2])
            if txt: out.append([n, hd, f'{sl}/text.html#{sid}', txt])
        DQ = DOCQA if lang == 'ar' else DOCQA_TR
        for q, a, _tf in DQ.get(n, []):
            out.append([n, S[lang]['qaT'], f'{sl}/qa.html', plain(q) + ' — ' + plain(a)])
    return out


_HAR = '[ً-ْٰـ]*'
def _ar_re(word):
    L = [('[اأإآ]' if ch in 'اأإآ' else re.escape(ch)) for ch in word]   # alif/hamza forms match each other
    return '(?<![ء-ي])(?:[وفبلك]' + _HAR + ')?' + _HAR.join(L) + _HAR + '(?![ء-ي])'
_GL_TR = re.compile('|'.join(f'(?P<{t["k"]}>(?<!\\w){t["re"]})' for t in sozluk.TR))
_GL_AR = [(re.compile(_ar_re(t[0])), t[1], t[2] if len(t) > 2 else None) for t in sozluk.AR] + [(re.compile(_ar_re(f)), t['k'], t.get('docs')) for t in sozluk.AR_TERMS for f in t['forms']]
_AR_T = {t['k']: t for t in sozluk.AR_TERMS}

def gloss_mark(body, lang, doc=''):
    """Mark the first occurrence, in each h2 section, of every glossary word (sozluk.py).
       Returns (html, {key: popup data}). Headings, links, buttons and Qur'an text are left alone."""
    used_all = {}; parts = re.split(r'(<[^>]+>)', body); skip = 0; seen = set(); out = []
    for part in parts:
        if part.startswith('<'):
            m = re.match(r'<(/?)(h[1-4]|a|button|summary)\b', part)
            if m: skip += -1 if m.group(1) else 1
            if re.match(r'<h2\b', part): seen = set()
            out.append(part); continue
        if skip or not part.strip(): out.append(part); continue
        segs = re.split(r'(﴿[^﴾]*﴾)', part); res = []
        for seg in segs:
            if seg.startswith('﴿'): res.append(seg); continue
            if lang == 'tr':
                def rep(m):
                    k = m.lastgroup
                    if k in seen: return m.group(0)
                    seen.add(k); used_all[k] = 1
                    return f'<button type="button" class="gl" data-k="{k}" aria-expanded="false">{m.group(0)}</button>'
                res.append(_GL_TR.sub(rep, seg))
            else:
                for rx, k, only in _GL_AR:
                    if k in seen or (only and doc not in only): continue
                    m = rx.search(seg)
                    if m and not re.search(r'<button[^>]*>[^<]*$', seg[:m.start()]):
                        seen.add(k); used_all[k] = 1
                        seg = seg[:m.start()] + f'<button type="button" class="gl" data-k="{k}" aria-expanded="false">{m.group(0)}</button>' + seg[m.end():]
                res.append(seg)
        out.append(''.join(res))
    html = ''.join(out)
    data = {}
    if lang == 'tr':
        T = {t['k']: t for t in sozluk.TR}
        for k in used_all: data[k] = dict(w=T[k]['w'], m=T[k]['m'], **({'src': T[k]['src']} if T[k].get('src') else {}))
    else:
        for k in used_all:
            if k in _AR_T: t = _AR_T[k]; data[k] = dict(w=t['w'], m=t['m'], **({'src': t['src']} if t.get('src') else {}))
            else: g = GLOSS[k]; data[k] = dict(w=g['w'], m=g['ar'], src=g['src'])
    return html, data

RD_BACK = {'ar': 'رجوع إلى صفحة الدرس', 'tr': 'Ders sayfasına dön'}

def rd_back(lang):
    """صفحة نص الدرس في الجوال: قراءة صافية بلا شريط ولا أزرار عائمة، وسهم رجوع وحده.
    يرجع خطوة للخلف إن جاء القارئ من الموقع نفسه، وإلا يفتح صفحة الدرس."""
    t = E(RD_BACK[lang])
    return (f'<a class="rd-back" href="index.html" aria-label="{t}" title="{t}" '
            f'onclick="if(document.referrer.indexOf(location.origin)===0&&history.length>1){{history.back();return false}}">'
            '<svg width="22" height="22" aria-hidden="true" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M4 12H20M14 18L20 12L14 6"/></svg></a>\n')

def page_text(lang, L):
    s = S[lang]; P = lesson_paths(lang, L); n = L['n']; depth = 1 if lang == 'ar' else 2
    body, toc = lesson_doc(lang, L)
    body, gdata = gloss_mark(body, lang, L['doc'])
    gl = (f'<p class="hint">{E(s["glHint"])}</p>' if gdata else '')
    gjs = (f'<script type="application/json" id="glData">' + json.dumps(gdata, ensure_ascii=False).replace('</', '<\\/') + '</script>' + SHARH_JS) if gdata else ''
    tocl = ''.join(f'<li><a href="#{i}">{E(t)}</a></li>' for i, t in toc)
    return hx_body(head(lang, f'{L[lang]} · {s["tText"][0]}', depth, L['descAr'] if lang == 'ar' else L['descTr'], extra=('\n' + GL_CSS) if gdata else '', image=share_img(lang, L)), ' hxtxt hxread') + bar(lang, depth, P['other']('text.html'), 1) + rd_back(lang) + f'<main id="main" data-lesson="{n}" data-page="text">\n' + hx_ihead(lang, L, L[lang], s['textSub'], s['tText'][0]) + f'''
<section class="hxtb"><div class="wrap"><div class="doc">
  <article class="prose">{listen_box(lang, L, P)}{fs_ctl(lang)}{gl}{body}
    <div class="endcta"><p>{E(s['textEnd'])}</p><div class="eacts">{done_btn(lang, n, 'text')}<a class="btn" href="qa.html">{E(s['tQA'][0])}</a><a class="btn ghost" href="quiz.html">{E(s['tQuiz'][0])}</a></div></div>
  </article>
  <aside class="toc"><details open><summary>{E(s['toc'])} <span aria-hidden="true">▾</span></summary><ol>{tocl}</ol></details></aside>
</div></div></section>
{gjs}
</main>
''' + hx_nav(lang, depth, 1) + footer(lang, depth) + '''<script>if (innerWidth < 960) document.querySelector('.toc details').open = false;</script>''' + f'<script src="{P["assets"]}site.js"></script>\n</body>\n</html>\n'

SHARH_CSS = """<style>
.sh-src{font-size:.88em;color:var(--muted);margin:0 0 6px}
.sh-p{margin:18px 0 26px}
.matn{background:var(--parch2);border:1px solid var(--line);border-radius:14px;padding:16px 20px;font-family:var(--af);font-size:1.14em;line-height:1.95;color:var(--ink);direction:rtl;text-align:right}
.matn .pg{display:block;font-family:var(--uf);font-size:.68em;color:var(--muted);margin-bottom:4px}
.matn .ayah{font-size:1.04em}
.sh-tr{margin:10px 4px 0;line-height:1.8}
.sh-tr small{display:block;font-family:var(--uf);font-weight:700;color:var(--muted);font-size:.78em;margin-bottom:2px}
.gl{all:unset;cursor:pointer;color:inherit;border-bottom:1.5px dotted var(--primary);padding:0 1px 1px}
.gl:hover,.gl.on,.gl:focus-visible{background:var(--primary-soft)}
.glpop{position:absolute;z-index:30;max-width:320px;background:var(--surface);color:var(--ink);font:500 15px/1.75 var(--uf);padding:10px 14px;border-radius:3px;box-shadow:0 6px 18px rgba(20,24,26,.18);border:1px solid var(--line2)}
.glpop b{color:var(--primary);display:block;font-family:var(--af);font-size:1.2em;margin-bottom:2px}
.glpop .ar2{display:block;font-family:var(--af);direction:rtl;text-align:right;opacity:.85;margin-top:4px}
.glpop small{display:block;color:var(--onband3);font-size:.8em;margin-top:6px}
.sh-fn{margin:8px 4px 0;font-size:.9em}
.sh-fn summary{cursor:pointer;color:var(--primary);font-family:var(--uf);font-weight:600}
.sh-fn ol{list-style:none;margin:6px 0 0;padding:0;font-family:var(--af);direction:rtl;text-align:right;line-height:1.9;color:var(--body)}
html[lang=tr] .sh-fn ol[lang]{font-size:1em;line-height:1.9}
.sh-note{margin:8px 4px 0;padding:8px 12px;border-inline-start:3px solid var(--primary);background:var(--primary-soft);border-radius:3px;font-size:.92em}
.sh-sharh{margin:12px 4px 0}
.sh-sharh .lbl{font-family:var(--uf);font-weight:700;color:var(--primary)}
.sh-audio{width:100%;margin-top:10px}
.sh-gl dt{font-family:var(--af);font-size:1.15em;color:var(--ink);margin-top:12px;font-weight:700}
.sh-gl dd{margin:2px 0 0}
.sh-gl dd small{color:var(--muted)}
</style>"""

SHARH_JS = r"""<script>(function(){var G=JSON.parse(document.getElementById('glData').textContent),pop=null,cur=null;
function close(){if(pop)pop.remove();pop=null;if(cur){cur.classList.remove('on');cur.setAttribute('aria-expanded','false')}cur=null}
document.addEventListener('click',function(e){var b=e.target.closest('.gl');if(!b){if(!e.target.closest('.glpop'))close();return}
if(cur===b){close();return}close();var g=G[b.dataset.k];if(!g)return;cur=b;b.classList.add('on');b.setAttribute('aria-expanded','true');
pop=document.createElement('div');pop.className='glpop';pop.setAttribute('role','status');
var t=document.createElement('b');t.textContent=g.w;pop.appendChild(t);pop.appendChild(document.createTextNode(g.m));
if(g.ar){var a=document.createElement('span');a.className='ar2';a.lang='ar';a.textContent=g.ar;pop.appendChild(a)}
if(g.src){var sm=document.createElement('small');sm.textContent=g.src;pop.appendChild(sm)}document.body.appendChild(pop);
var r=b.getBoundingClientRect(),w=Math.min(320,innerWidth-24);pop.style.maxWidth=w+'px';
var x=r.left+r.width/2-pop.offsetWidth/2+scrollX;x=Math.max(12+scrollX,Math.min(x,innerWidth-pop.offsetWidth-12+scrollX));
pop.style.left=x+'px';var h=pop.offsetHeight,y=r.bottom+8;if(y+h>innerHeight-8&&r.top-h-8>8)y=r.top-h-8;pop.style.top=(y+scrollY)+'px'});
addEventListener('keydown',function(e){if(e.key==='Escape')close()});addEventListener('resize',close)})();</script>"""

GL_CSS = '<style>' + '\n'.join(l for l in SHARH_CSS.splitlines() if l.startswith(('.gl', '.glpop'))) + '</style>'

def sharh_inline(t):
    return re.sub(r'\[\[([^|\]]+)\|(\w+)\]\]', lambda m: f'<button type="button" class="gl" data-k="{m.group(2)}" aria-expanded="false">{m.group(1)}</button>', t)

def page_sharh(lang, L):
    """The book's text paragraph by paragraph (sharh.py), with tap-a-word meanings."""
    s = S[lang]; P = lesson_paths(lang, L); depth = 1 if lang == 'ar' else 2; n = L['n']
    out = []; used = []
    for sec in SHARH[n]:
        if lang == 'ar': out.append(f'<h2>{E(sec["ar"])}</h2>')
        else: out.append(f'<h2>{E(sec["tr"])}</h2><p class="ar" lang="ar" dir="rtl" style="margin:-6px 0 8px;color:var(--muted)">{E(sec["ar"])}</p>')
        for p in sec['paras']:
            used += re.findall(r'\|(\w+)\]\]', p['ar'])
            h = f'<div class="sh-p"><div class="matn" lang="ar" dir="rtl"><span class="pg">({E(p["pg"])})</span>{ayahify(sharh_inline(p["ar"]))}</div>'
            if lang == 'tr': h += f'<p class="sh-tr"><small>{E(s["sharhTr"])}</small>{E(p["tr"])}</p>'
            if p.get('note'): h += f'<p class="sh-note">{E(p["note"][lang])}</p>'
            if p.get('sharh') and p['sharh'].get(lang):
                h += f'<div class="sh-sharh"><span class="lbl">{E(s["sharhLbl"])}:</span>{ayahify(markdown.markdown(p["sharh"][lang]))}</div>'
            if p.get('audio') and p['audio'].get(lang):
                h += f'<audio class="sh-audio" controls preload="none" src="{P["media"]}{p["audio"][lang]}"></audio>'
            if p['fn']:
                h += f'<details class="sh-fn"><summary>{E(s["sharhFn"])}</summary><ol lang="ar">' + ''.join(f'<li>{E(x)}</li>' for x in p['fn']) + '</ol></details>'
            out.append(h + '</div>')
    gdata = {}
    for k in dict.fromkeys(used):
        g = GLOSS[k]
        gdata[k] = dict(w=g['w'], m=g['ar'], src=g['src']) if lang == 'ar' else dict(w=g['w'], m=g['tr'], ar=g['ar'], src=GLOSS_TR_SRC.get(g['src'], g['src']))
    gl = ''.join(f'<dt lang="ar">{E(d["w"])}</dt><dd>{E(d["m"])}' + (f'<br><span class="ar" lang="ar" dir="rtl">{E(d["ar"])}</span>' if lang == 'tr' else '') + f' <small>({E(s["sharhGlSrc"])}: {E(d["src"])})</small></dd>' for d in gdata.values())
    data = json.dumps(gdata, ensure_ascii=False).replace('</', '<\\/')
    top = hx_body(head(lang, f'{L[lang]} · {s["tSharh"][0]}', depth, L['descAr'] if lang == 'ar' else L['descTr'], extra='\n' + SHARH_CSS, image=share_img(lang, L)), ' hxtxt hxshr') + bar(lang, depth, P['other']('sharh.html'), 1)
    top += f'<main id="main" data-lesson="{n}" data-page="sharh">\n' + hx_ihead(lang, L, L[lang], s['sharhSub'], s['tSharh'][0])
    body = f'''
<section class="hxtb"><div class="wrap">
  <article class="prose">{fs_ctl(lang)}
    <p class="sh-src">{E(s['sharhSrc'].format(b=BOOK[lang]))}</p>
    <p class="hint">{E(s['sharhHint'])}</p>
    {''.join(out)}
    <h2>{E(s['sharhGl'])}</h2>
    <dl class="sh-gl">{gl}</dl>
    <div class="endcta"><p>{E(L[lang])}</p><div class="eacts"><a class="btn" href="text.html">{E(s['tText'][0])}</a><a class="btn ghost" href="index.html">{E(s['backLesson'])}</a></div></div>
  </article>
</div></section>
<script type="application/json" id="glData">{data}</script>
{SHARH_JS}
</main>
'''
    return top + body + hx_nav(lang, depth, 1) + footer(lang, depth) + f'<script src="{P["assets"]}site.js"></script>\n</body>\n</html>\n'

def page_qa(lang, L):
    s = S[lang]; P = lesson_paths(lang, L); depth = 1 if lang == 'ar' else 2
    deck = L['deckAr'] if lang == 'ar' else L['deckTr']
    g1 = deck_qa(deck) + EXTRA.get(deck, [])
    total = len(g1)
    groups = f'<section class="qgroup"><h2>{E(s["qaG1"])}</h2><ol class="qlist">{qa_cards(lang, g1)}</ol></section>'
    DQ = DOCQA if lang == 'ar' else DOCQA_TR
    if L['n'] in DQ:
        g2 = [dict(q=q, a=a, tf=tf) for q, a, tf in DQ[L['n']]]
        total += len(g2)
        groups += f'<section class="qgroup"><h2>{E(s["qaG2"])}</h2><ol class="qlist">{qa_cards(lang, g2, len(g1) + 1)}</ol></section>'
    return hx_body(head(lang, f'{s["qaT"]} · {L[lang]}', depth, image=share_img(lang, L))) + bar(lang, depth, P['other']('qa.html'), 1) + f'''<main id="main" data-lesson="{L["n"]}" data-page="qa">
''' + hx_ihead(lang, L, s['qaT'], f'{L[lang]} · ' + s['qaS'], s['qaT']) + f'''<section class="hxtb"><div class="wrap">
  <p class="hint">{E(s['qaHint'])}</p>
  <div class="qa-tools">{fs_ctl(lang)}<span class="count">{E(s['qaCount'].format(n=DIG(lang, total)))}</span><button class="btn line" id="qaAll" type="button">{E(s['qaAll'])}</button></div>
  {groups}
  <div class="endcta"><p>{E(L[lang])}</p><div class="eacts">{done_btn(lang, L['n'], 'qa')}<a class="btn" href="quiz.html">{E(s['tQuiz'][0])}</a><a class="btn ghost" href="index.html">{E(s['backLesson'])}</a></div></div>
</div></section>
</main>
''' + hx_nav(lang, depth, 1) + footer(lang, depth) + f'<script src="{P["assets"]}site.js"></script>\n</body>\n</html>\n'

def page_quiz(lang, L):
    s = S[lang]; P = lesson_paths(lang, L); depth = 1 if lang == 'ar' else 2
    return hx_body(head(lang, f'{s["quizT"]} · {L[lang]}', depth, image=share_img(lang, L))) + bar(lang, depth, P['other']('quiz.html'), 1) + f'<main id="main" data-lesson="{L["n"]}" data-page="quiz">\n' + hx_ihead(lang, L, s['quizT'], f'{L[lang]} · ' + s['quizS'], s['quizT']) + f'''<section class="hxtb"><div class="wrap">
  <div class="quiz" id="quiz" data-lesson="{L['n']}"{quiz_lang(lang)[0]} aria-live="polite">
    {quiz_lang(lang)[1]}<div id="qcard">
      <p class="qprog"><span id="qprog"></span><span id="qscoreNow"></span></p>
      <div class="bar2"><i id="qbar"></i></div>
      <p class="qtext" id="qtext"></p>
      <div class="qopts" id="qopts"></div>
      <div class="qfb" id="qfb"></div>
      <div class="acts"><button class="btn" id="qnext" hidden></button></div>
    </div>
    <div id="qres" hidden>
      <svg class="ring" id="qring" viewBox="0 0 120 120" aria-hidden="true"></svg>
      <p class="score" id="qscore"></p>
      <p id="qmsg" style="color:var(--mint);margin:0"></p>
      <p id="qwrongT" style="margin:18px 0 0;font-family:var(--hf);color:var(--rubric)">{E(s['wrongT'])}</p>
      <ul class="review" id="qwrong"></ul>
      <div class="acts">{done_btn(lang, L['n'], 'quiz')}<button class="btn" id="qretry">{E(s['retry'])}</button><a class="btn ghost" id="qtoqa" href="qa.html">{E(s['toQA'])}</a><a class="btn ghost" id="qback" href="index.html">{E(s['backLesson'])}</a></div>
    </div>
  </div>
</div></section>
</main>
''' + hx_nav(lang, depth, 1) + footer(lang, depth) + lesson_data.quiz_script(lang, [L['n']]) + f'\n<script src="{P["assets"]}site.js"></script>\n</body>\n</html>\n'

def page_slides(lang, L):
    s = S[lang]; P = lesson_paths(lang, L); depth = 1 if lang == 'ar' else 2
    deck = L['deckAr'] if lang == 'ar' else L['deckTr']
    dj = json.load(open(f'{DECKS}/{deck}/deck.json'))
    secs = []
    for sid in dj['order']:
        t = open(f'{DECKS}/{deck}/slides/{sid}.html', encoding='utf-8').read().strip()
        t = re.sub(r'src="/_blob/[0-9a-f]+"', f'src="{P["media"]}logo.webp"', t)
        t = re.sub(r'<aside>.*?</aside>', '', t, flags=re.S)
        t = t.replace('>تنبيه للمعلم<', '>تنبيه<').replace('>Öğretmene not<', '>Not<')
        if lang == 'tr': t = re.sub(r'<(p|span)( class="[^"]*")?>(?=[^<A-Za-z]*[ء-ي])', r'<\1\2 lang="ar">', t)   # ليقرأ قارئ الشاشة الآية بصوت عربي
        secs.append(t)
    # خطوط الشرائح هي خطوط الموقع نفسها: Readex Pro للنص، وNoto Naskh Arabic / EB Garamond للعناوين
    hf = "'Noto Naskh Arabic', 'Amiri', serif" if lang == 'ar' else "'EB Garamond', Georgia, serif"
    bf = "'Readex Pro', Tahoma, sans-serif" if lang == 'ar' else "'Readex Pro', Arial, sans-serif"
    d = 'rtl' if lang == 'ar' else 'ltr'
    return f'''<!DOCTYPE html>
<html lang="{lang}" dir="{d}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(s['slidesT'])} · {E(L[lang])}</title>
{og_tags(lang, s['slidesT'] + ' · ' + L[lang], L['descAr'] if lang == 'ar' else L['descTr'], share_img(lang, L))}
{bar_color('#22201C', '#22201C')}
{app_tags(lang, P['assets'][:-7])}
<link rel="icon" href="{P['media']}logo.webp" type="image/webp">
{preload(lang, P['assets'][:-7])}
<link rel="stylesheet" href="{P['assets']}fonts.css">
<link rel="stylesheet" href="{P['assets']}deck-{lang}.css">
<style>:root {{ --sv-hf: {hf}; --sv-bf: {bf}; }}</style>
<link rel="stylesheet" href="{P['assets']}slides.css">
</head>
<body tabindex="-1">
<div class="sv" data-lesson="{L['n']}">
  <div class="sv-top">
    <div class="g"><a href="index.html" aria-label="{E(s['backLesson'])} · {E(s['lesson'])} {DIG(lang, L['num'])}"><span aria-hidden="true">{'→' if lang == 'ar' else '←'}</span> <span class="lbl">{E(s['lesson'])} {DIG(lang, L['num'])}</span></a><img src="{P['media']}logo.webp" alt=""></div>
    <div class="t">{E(L[lang])}</div>
    <div class="g"><button id="svGridBtn" aria-pressed="false" aria-label="{E(s['grid'])}"><svg aria-hidden="true" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="1.5"><path d="M6.5 10.5C4.61438 10.5 3.67157 10.5 3.08579 9.91421C2.5 9.32843 2.5 8.38562 2.5 6.5C2.5 4.61438 2.5 3.67157 3.08579 3.08579C3.67157 2.5 4.61438 2.5 6.5 2.5C8.38562 2.5 9.32843 2.5 9.91421 3.08579C10.5 3.67157 10.5 4.61438 10.5 6.5C10.5 8.38562 10.5 9.32843 9.91421 9.91421C9.32843 10.5 8.38562 10.5 6.5 10.5Z"/><path d="M17.5 21.5C15.6144 21.5 14.6716 21.5 14.0858 20.9142C13.5 20.3284 13.5 19.3856 13.5 17.5C13.5 15.6144 13.5 14.6716 14.0858 14.0858C14.6716 13.5 15.6144 13.5 17.5 13.5C19.3856 13.5 20.3284 13.5 20.9142 14.0858C21.5 14.6716 21.5 15.6144 21.5 17.5C21.5 19.3856 21.5 20.3284 20.9142 20.9142C20.3284 21.5 19.3856 21.5 17.5 21.5Z"/><path d="M6.5 21.5C4.61438 21.5 3.67157 21.5 3.08579 20.9142C2.5 20.3284 2.5 19.3856 2.5 17.5C2.5 15.6144 2.5 14.6716 3.08579 14.0858C3.67157 13.5 4.61438 13.5 6.5 13.5C8.38562 13.5 9.32843 13.5 9.91421 14.0858C10.5 14.6716 10.5 15.6144 10.5 17.5C10.5 19.3856 10.5 20.3284 9.91421 20.9142C9.32843 21.5 8.38562 21.5 6.5 21.5Z"/><path d="M17.5 10.5C15.6144 10.5 14.6716 10.5 14.0858 9.91421C13.5 9.32843 13.5 8.38562 13.5 6.5C13.5 4.61438 13.5 3.67157 14.0858 3.08579C14.6716 2.5 15.6144 2.5 17.5 2.5C19.3856 2.5 20.3284 2.5 20.9142 3.08579C21.5 3.67157 21.5 4.61438 21.5 6.5C21.5 8.38562 21.5 9.32843 20.9142 9.91421C20.3284 10.5 19.3856 10.5 17.5 10.5Z"/></g></svg> <span class="lbl">{E(s['grid'])}</span></button><button id="svFs" aria-label="{E(s['fs'])}"><svg aria-hidden="true" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="1.5"><path d="M22 14C22 17.7712 22 19.6569 20.8284 20.8284C19.6569 22 17.7712 22 14 22"/><path d="M10 22C6.22876 22 4.34315 22 3.17157 20.8284C2 19.6569 2 17.7712 2 14"/><path d="M10 2C6.22876 2 4.34315 2 3.17157 3.17157C2 4.34315 2 6.22876 2 10"/><path d="M14 2C17.7712 2 19.6569 2 20.8284 3.17157C22 4.34315 22 6.22876 22 10"/></g></svg> <span class="lbl">{E(s['fs'])}</span></button><a lang="{'tr' if lang == 'ar' else 'ar'}" href="{P['other']('slides.html')}">{'TR' if lang == 'ar' else 'AR'}</a></div>
  </div>
  <div class="sv-stage" id="svStage" role="main">
    <div class="sv-canvas" id="svCanvas">
{chr(10).join(secs)}
    </div>
    <div class="sv-frag" id="svFrag" hidden></div>
    <div class="sv-hint" id="svHint">{E(s['rotate'])}</div>
    <div class="sv-grid" id="svGrid" hidden></div>
    <div class="sv-prog"><i id="svBar"></i></div>
  </div>
  <div class="sv-bot">
    <button id="svPrev">{E(s['prevS'])}</button>
    <span class="cnt" id="svCnt"></span>
    <button id="svNext" class="nx">{E(s['nextS'])}</button>
    {done_btn(lang, L['n'], 'slides', 'sv-done')}
  </div>
</div>
<script src="{P['assets']}slides.js"></script>
</body>
</html>
'''

# ------------------------------------------------------------------ printable summary
def share_img(lang, L):
    return f'share-{L["slug"]}-{lang}.jpg' if os.path.exists(f'{ROOT}/media/share-{L["slug"]}-{lang}.jpg') else None

def lesson_url(lang, L):
    return SITE + ('' if lang == 'ar' else 'tr/') + f'{L["slug"]}/'

def sheet(lang, L, media):
    s = S[lang]; d = SUM[(L['n'], lang)]
    fx = (lambda h: arabify(ayahify(h))) if lang == 'tr' else ayahify
    cards = []
    for k, b in enumerate(d['blocks']):
        h = f'<h3><span class="n">{DIG(lang, k + 1)}</span>{E(b["t"])}</h3>'
        for x in b.get('p', []): h += f'<p>{fx(x)}</p>'
        if 'bullets' in b: h += '<ul>' + ''.join(f'<li>{fx(x)}</li>' for x in b['bullets']) + '</ul>'
        if 'table' in b: h += '<table>' + ''.join(f'<tr><td>{fx(a)}</td><td>{fx(c)}</td></tr>' for a, c in b['table']) + '</table>'
        if 'chips' in b:
            h += '<div class="chips">' + (f'<span class="lbl">{E(b["chipsLabel"])}</span>' if b.get('chipsLabel') else '') + ''.join(
                f'<span class="chip2{" on" if b.get("on") == i else ""}">{E(c)}</span>' for i, c in enumerate(b['chips'])) + '</div>'
        if 'note' in b: h += f'<p class="sh-note">{fx(b["note"])}</p>'
        cards.append(f'<section class="card{" wide" if b.get("wide") else ""}">{h}</section>')
    url = lesson_url(lang, L)
    qr = segno.make(url, error='m').svg_inline(dark='#14181A', border=0, omitsize=True)
    return f'''<article class="sheet" id="sheet" lang="{lang}" dir="{'rtl' if lang == 'ar' else 'ltr'}">
  <header class="sh-head"><img src="{media}logo.webp" alt="{E(s['brand'])}"><div><p class="sh-eb">{E(d['eb'])}</p><h2 class="sh-title">{E(L[lang])}</h2><p class="sh-sub">{E(d['sub'])}</p></div></header>
  <div class="sh-body">
    <div class="sh-grid">{''.join(cards)}</div>
    <section class="jam"><h4>{E(d['jamiaT'])}</h4><p>{E(d['jamia'])}</p></section>
    <footer class="sh-foot"><div class="qr" role="img" aria-label="QR: {E(url)}">{qr}</div><div><h4>{E(s['sumFootT'])}</h4><p>{E(s['sumFoot'])} <span class="url">{E(url.replace('https://', ''))}</span></p><p class="src">{E(d['src'])}</p></div></footer>
  </div>
</article>'''

def hifz_btn(lang, L, P, s):
    # ورقة الحفظ تظهر فقط إذا وُلّد ملفها (src/media/hifz-<slug>-<lang>.pdf)؛ انظر guide/hifz-maps.md
    f = f'hifz-{L["slug"]}-{lang}.pdf'
    if not os.path.exists(os.path.join(ROOT, 'media', f)): return ''
    return f'<a class="btn" href="{P["media"]}{f}" download title="{E(s["sumHifzHelp"])}">{E(s["sumHifz"])}</a>'

def page_summary(lang, L):
    s = S[lang]; P = lesson_paths(lang, L); depth = 1 if lang == 'ar' else 2; n = L['n']
    base = f'summary-{L["slug"]}-{lang}'
    return hx_body(head(lang, f'{s["tSum"][0]} · {L[lang]}', depth, L['descAr'] if lang == 'ar' else L['descTr'], extra=f'\n<link rel="stylesheet" href="{P["assets"]}summary.css">', image=share_img(lang, L)), ' hxsum') + bar(lang, depth, P['other']('summary.html'), 1) + '<main id="main">\n' + hx_ihead(lang, L, s['tSum'][0], L[lang], s['tSum'][0]) + f'''<section class="hxtb sum-band"><div class="wrap">
  <div class="sum-tools"><button class="btn" type="button" onclick="print()">{E(s['sumPrint'])}</button><a class="btn line" href="{P['media']}{base}.pdf" download>{E(s['sumPdf'])}</a><a class="btn line" href="{P['media']}{base}.jpg" download>{E(s['sumImg'])}</a>{hifz_btn(lang, L, P, s)}<p class="note">{E(s['sumHelp'])}{(' ' + E(s['sumHifzHelp'])) if hifz_btn(lang, L, P, s) else ''}</p></div>
  <div class="sheet-wrap" id="sheetWrap">{sheet(lang, L, P['media'])}</div>
</div></section>
</main>
''' + hx_nav(lang, depth, 1) + footer(lang, depth) + f'<script src="{P["assets"]}site.js"></script>\n' + """<script>
(() => { const w = document.getElementById('sheetWrap'), sh = document.getElementById('sheet');
  const bd = sh.querySelector('.sh-body'), tight = () => { if (sh.clientWidth && bd.scrollHeight > bd.clientHeight + 1) sh.classList.add('tight'); };
  const fit = () => { const cs = getComputedStyle(w), z = Math.min(1, (w.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)) / 794); if (z > 0) sh.style.zoom = z; tight(); };   /* 0 = still hidden behind the entry page */
  fit(); addEventListener('resize', fit); if (window.ResizeObserver) new ResizeObserver(fit).observe(w); if (document.fonts) document.fonts.ready.then(tight); })();
</script>
</body>
</html>
"""

# ------------------------------------------------------------------ map pages
# tap-a-word meanings inside the map's cards: the same glossary (sozluk.py) as the written lessons.
# Each lesson's map has its own small file (l1/map.js …, cut from maps/data.js by lesson_data.py) with those words
# already marked, so opening one map does not load the others.
_MAP_DOCS = {'LESSON': 'lesson1', 'LESSON2': 'lesson2', 'LESSON3': 'lesson3', **{f'FIQH{i}': f'fiqh{i}' for i in range(1, 8)}}
@functools.lru_cache(None)
def map_files(lang):
    """({lesson number: text of its map.js}, what the map page needs for the meanings)"""
    gdata, out = {}, {}
    for n, x in lesson_data.lessons(lang)[0].items():
        doc = _MAP_DOCS.get(x['var'])
        def mark(txt):
            m, gd = gloss_mark(txt, lang, doc)
            if m != txt: gdata.update(gd)
            return m
        out[n] = lesson_data.map_js(lang, n, mark if doc else lambda t: t)
    if not gdata: return out, ''
    j = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')
    font = "'Amiri',serif" if lang == 'ar' else "system-ui,-apple-system,'Segoe UI',sans-serif"
    css = (GL_CSS[:-len('</style>')] + f'\n.glpop{{position:absolute;z-index:60;font:500 16px/1.8 {font};--onband3:#646C71}}'
           f".glpop b{{font-family:'Amiri',serif}}.glpop .ar2{{font-family:'Amiri',serif}}</style>")
    # close the meaning when the card scrolls or another node is tapped (map nodes stop their clicks from reaching the page)
    close = ('<script>(function(){function c(){if(document.querySelector(".glpop"))document.body.click()}addEventListener("scroll",c,true);'
             'addEventListener("click",function(e){var t=e.target;if(t===document.body||(t.closest&&(t.closest(".gl")||t.closest(".glpop"))))return;c()},true)})()</script>')
    return out, css + '<script type="application/json" id="glData">' + j(gdata) + '</script>' + SHARH_JS + close

def page_map(lang):
    src = f'{ROOT}/maps/map-{lang}.html'
    t = open(src, encoding='utf-8').read()
    logo = 'media/logo.webp' if lang == 'ar' else '../media/logo.webp'
    t = t.replace('src="" data-logo=""', f'src="{logo}"')
    t = t.replace('src="" data-wm=""', f'src="{logo}"')
    fu = '' if lang == 'ar' else '../'
    t = re.sub(r'<link rel="preconnect" href="https://fonts.googleapis.com">\n?', '', t)
    t = re.sub(r'<link rel="preconnect" href="https://fonts.gstatic.com"[^>]*>\n?', '', t)
    t = re.sub(r'<link rel="stylesheet" href="https://fonts.googleapis.com/[^"]*">', f'{preload("map" if lang == "ar" else lang, fu)}\n<link rel="stylesheet" href="{fu}assets/fonts.css">', t)
    assert 'googleapis' not in t
    t = t.replace('<script src="logo.js"></script>\n', '').replace('<script src="../logo.js"></script>\n', '')
    # زرّ «خريطة الحفظ» في الخريطة التفاعلية: في شاشة البداية وفي الشريط العلوي، للدروس التي وُلّد لها ملف (انظر guide/hifz-maps.md)
    mdir = 'media/' if lang == 'ar' else '../media/'
    hz = {L['n']: f'{mdir}hifz-{L["slug"]}-{lang}.pdf' for L in ALL_LIVE if os.path.exists(os.path.join(ROOT, 'media', f'hifz-{L["slug"]}-{lang}.pdf'))}
    hzI, hzT = ('تنزيل خريطة الحفظ (PDF)', 'خريطة الحفظ PDF') if lang == 'ar' else ('Ezber haritasını indir (PDF)', 'Ezber haritası PDF')
    t = re.sub(r'(<button id="explore" class="ghost">[^<]*</button>)', lambda m: m.group(1) + f'<a id="hifzI" class="hifz" hidden download>{hzI}</a>', t, count=1)
    t = re.sub(r'(<div id="top"><div class="tl">.*?<a class="lang"[^>]*>[^<]*</a>)', lambda m: m.group(1) + f'<a id="hifzT" class="hifz" hidden download>{hzT}</a>', t, count=1, flags=re.S)
    assert 'id="hifzI"' in t and 'id="hifzT"' in t
    t = t.replace('</head>', '<style>.ov .acts a.hifz{display:inline-flex;align-items:center;min-height:48px;border-radius:3px;padding:0 24px;border:1px solid var(--goldl);color:var(--onband);font-family:inherit;font-weight:700;font-size:17px;text-decoration:none}#top a.hifz{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:3px;background:var(--surface);color:var(--primary);border:1px solid var(--primary);font-family:system-ui,sans-serif;font-size:15px;font-weight:700;text-decoration:none;pointer-events:auto;white-space:nowrap}.ov .acts a.hifz[hidden],#top a.hifz[hidden],#moreMenu a[hidden]{display:none}@media (max-width: 760px) and (not ((pointer: fine) and (min-width: 761px))){#top a.hifz{display:none}}</style>\n</head>', 1)
    t = t.replace('a.hifz{display:inline-flex;align-items:center;min-height:48px;border-radius:3px;padding:0 24px;border:1px solid var(--goldl);color:var(--onband);font-family:inherit', 'a.hifz{display:inline-flex;align-items:center;min-height:48px;border-radius:3px;padding:0 24px;border:1px solid var(--goldl);color:var(--onband);font-family:' + ("'Noto Naskh Arabic',serif" if lang == 'ar' else "'EB Garamond',Georgia,serif"), 1)
    t = t.replace('</body>', '<script>(()=>{const H=' + json.dumps(hz) + ';const A=window.LESSONS||[window.LESSON];const m=/^#l(\\d+)/.exec(location.hash);const n=m?+m[1]:(A[0]&&A[0].n)||1;const f=H[n];if(!f)return;["hifzI","hifzT","hifzM"].forEach(i=>{const a=document.getElementById(i);if(a){a.href=f;a.hidden=false;}});})();</script>\n</body>', 1)
    s_ = S[lang]
    mb = f'<button class="mapdone" type="button" data-off="{E(s_["doneOff"])}" data-on="{E(s_["doneOn"])}" data-x="{E(s_["doneWhat"]["map"])}" title="{E(s_["doneUndo"])}"></button>'
    t = re.sub(r'(<div id="close" class="ov">.*?<div class="acts">)', lambda m: m.group(1) + mb, t, count=1, flags=re.S)
    assert 'class="mapdone"' in t
    if lang == 'ar':
        t = t.replace('data-base="tr/" href="tr/"', 'data-base="tr/map.html" href="tr/map.html"')
        home, more, quizL, allL, resetL, homeL, pinch = MAIN_PAGE, 'المزيد', 'اختبر فهمك', 'الخريطة كاملة', 'من البداية', 'صفحة السلسلة', 'كبّر بإصبعين لقراءة الفروع'
        t = t.replace('<title>خريطة دروس صفة الكفر بالطاغوت</title>', '<title>الخريطة التفاعلية · صفة الكفر بالطاغوت · حقيقة لا إله إلا الله</title>\n' + og_tags('ar', 'الخريطة التفاعلية · صفة الكفر بالطاغوت · حقيقة لا إله إلا الله', S['ar']['lead']) + '\n<link rel="icon" href="media/logo.webp" type="image/webp">\n' + BAR_COLOR + '\n' + app_tags('ar', ''))
    else:
        t = t.replace('data-base="../" href="../"', 'data-base="../map.html" href="../map.html"')
        home, more, quizL, allL, resetL, homeL, pinch = MAIN_PAGE, 'Diğer', 'Kendini dene', 'Haritanın tamamı', 'Baştan', 'Seri sayfası', 'Dalları okumak için iki parmakla yakınlaştırın'
        t = t.replace('<title>Tâğutu İnkârın Keyfiyeti · Ders Haritası</title>', '<title>Ders Haritası · Tâğutu İnkârın Keyfiyeti · Lâ ilâhe illallah’ın Hakikati</title>\n' + og_tags('tr', 'Ders Haritası · Tâğutu İnkârın Keyfiyeti · Lâ ilâhe illallah’ın Hakikati', S['tr']['lead']) + '\n<link rel="icon" href="../media/logo.webp" type="image/webp">\n' + BAR_COLOR + '\n' + app_tags('tr', '../'))
    # brand → link home
    t = re.sub(r'<div id="brand">(.*?)</div></div>', lambda m: f'<a id="brand" href="{home}" title="{homeL}">{m.group(1)}</a></div>', t, count=1, flags=re.S)
    css = f'''
/* site integration + phone fixes */
html[lang=ar] body {{ word-spacing: .14em; }}
.ov .acts button.mapdone {{ background: transparent; color: #9FD0B8; border-color: #9FD0B8; }}
.ov .acts button.mapdone.on {{ background: #9FD0B8; color: #0F1312; }}
#brand {{ pointer-events: auto; text-decoration: none; }}
.tasksl {{ pointer-events: auto; display: inline-flex; align-items: center; gap: 6px; min-height: 38px; padding: 0 14px; border-radius: 3px; background: var(--band); color: var(--onband); font-weight: 700; font-size: 14.5px; text-decoration: none; white-space: nowrap; }}
.tasksl svg {{ width: 17px; height: 17px; }}
.tasksl:hover {{ opacity: .9; }}
@media (max-width: 760px) and (not ((pointer: fine) and (min-width: 761px))) {{ .tasksl {{ padding: 0 10px; min-height: 36px; }} .tasksl span {{ display: none; }} .tasksl svg {{ width: 20px; height: 20px; }} }}
#brand:hover span {{ color: var(--ink); }}
#bar .m-only {{ display: none; }}
#moreMenu {{ position: fixed; bottom: 76px; left: 50%; transform: translateX(-50%); z-index: 6; background: var(--card); border: 1px solid var(--cline); border-radius: 3px; padding: 8px; display: grid; gap: 4px; min-width: 220px; box-shadow: 0 10px 30px rgba(20,24,26,.22); }}
#moreMenu button, #moreMenu a {{ min-height: 46px; border: 0; border-radius: 3px; background: transparent; color: var(--ink); padding: 0 16px; text-align: start; font-family: var(--qxf); font-size: 16px; text-decoration: none; display: flex; align-items: center; }}
#moreMenu button:hover, #moreMenu a:hover {{ background: var(--parch2); }}
#toast {{ position: fixed; top: 70px; left: 50%; transform: translateX(-50%); z-index: 6; background: var(--surface); color: var(--ink); border: 1px solid var(--line2); border-radius: 3px; padding: 8px 18px; font-size: 14px; white-space: nowrap; pointer-events: none; transition: opacity .4s; }}
.ov .acts a.home {{ min-height: 48px; border-radius: 3px; padding: 0 22px; border: 1px solid rgba(236,234,228,.45); color: #ECEAE4; display: inline-flex; align-items: center; text-decoration: none; font-family: var(--qxf); font-size: 17px; }}
@media (max-width: 760px) and (not ((pointer: fine) and (min-width: 761px))) {{
  #tools {{ display: none; }}
  #bar .m-only {{ display: inline-flex; align-items: center; justify-content: center; font-size: 22px; padding: 0 14px; }}
  #top {{ background: var(--parch); border-bottom: 1px solid var(--cline); height: calc(66px + env(safe-area-inset-top)); }}
  #brand img {{ width: 40px; height: 40px; }}
}}
</style>'''
    t = t.replace('</style>', css, 1)
    t = t.replace('<button id="reset" class="opt">', f'<button id="more" class="m-only" aria-haspopup="true" aria-expanded="false" aria-label="{more}">⋯</button>\n  <button id="reset" class="opt">', 1)
    t = t.replace('<div id="prog"></div>', f'''<div id="prog"></div>
<div id="moreMenu" hidden><button data-m="quizb">{quizL}</button><button data-m="all">{allL}</button><button data-m="reset">{resetL}</button><a href="{home}">{homeL}</a><a id="hifzM" hidden download>{'خريطة الحفظ PDF' if lang == 'ar' else 'Ezber haritası PDF'}</a></div>
<div id="toast" hidden>{pinch}</div>''', 1)
    # home link on the intro overlay
    t = re.sub(r'(<div class="acts"><button id="start">.*?</button><button id="explore" class="ghost">.*?</button>)', lambda m: m.group(1) + f'<a class="home" href="{home}">{homeL}</a>', t, count=1)
    js = '''
  /* ---------- phone: more menu + pinch hint ---------- */
  const mm = $('moreMenu'), mb = $('more');
  mb.onclick = e => { e.stopPropagation(); mm.hidden = !mm.hidden; mb.setAttribute('aria-expanded', !mm.hidden); };
  mm.querySelectorAll('[data-m]').forEach(b => b.onclick = () => { mm.hidden = true; mb.setAttribute('aria-expanded', false); $(b.dataset.m).click(); });
  /* capture: a tap on a branch closes the menu too, although the branch keeps the click to itself */
  addEventListener('click', e => { if (!mm.hidden && !e.target.closest('#moreMenu, #more')) { mm.hidden = true; mb.setAttribute('aria-expanded', false); } }, true);
  /* the quiz: a double tap counts once, so it does not answer the next question before it is read (as in site.js) */
  let lastTap = null;
  addEventListener('click', e => {
    if (lastTap && e.detail && e.timeStamp - lastTap.timeStamp < 500 && Math.hypot(e.clientX - lastTap.clientX, e.clientY - lastTap.clientY) < 24) { e.preventDefault(); e.stopPropagation(); return; }
    lastTap = e.target.closest('#qcard button') ? e : null;
  }, true);
  let tt; const toast = () => { if (!narrow()) return; const t = $('toast'); t.hidden = false; t.style.opacity = 1; clearTimeout(tt); tt = setTimeout(() => { t.style.opacity = 0; setTimeout(() => { t.hidden = true; }, 400); }, 3200); };
  $('all').addEventListener('click', toast); $('explore').addEventListener('click', toast);
  if (L.home) document.querySelectorAll('#brand, #moreMenu a, .ov .acts a.home').forEach(a => { a.href = L.home; });
  /* progress: the lesson's map counts as seen once the student starts it (kept on this device only) */
  const db = document.querySelector('#close .mapdone');
  if (db) {
    const K = 'wt.progress.v1', rd = () => { try { return JSON.parse(localStorage.getItem(K)) || {}; } catch (e) { return {}; } };
    const paintDone = () => { const on = !!(rd()[L.n] || {}).map; db.textContent = on ? db.dataset.on.replace('{x}', db.dataset.x) : db.dataset.off.replace('{x}', db.dataset.x); db.classList.toggle('on', on); db.setAttribute('aria-pressed', on); };
    db.onclick = () => { const o = rd(), l = o[L.n] = o[L.n] || {}; if (l.map) delete l.map; else l.map = 1; try { localStorage.setItem(K, JSON.stringify(o)); } catch (e) {} paintDone(); };
    paintDone();
  }
'''
    t = t.replace("  $('jamiaText').textContent = L.jamia;", js + "\n  $('jamiaText').textContent = L.jamia;", 1)
    if HAS_TASKS:   # the gold «tasks» button, as on every other page
        tl = f'<a class="tasksl" href="tasks.html" aria-label="{E(TS[lang]["nav"])}" title="{E(TS[lang]["nav"])}">{TASK_I}<span>{E(TS[lang]["nav"])}</span></a>'
        t = t.replace('<div id="crumb"></div></div><a id="brand"', tl + '<div id="crumb"></div></div><a id="brand"', 1)
        assert 'class="tasksl"' in t, 'map tasks button failed'
    assert 'id="more"' in t and 'moreMenu' in t and 'class="home"' in t and 'id="brand" href' in t, 'map patch failed'
    t = t.replace('</head>', '<style>' + open(f'{ROOT}/maps/map-hx.css', encoding='utf-8').read() + '</style>\n</head>', 1)   # الهوية الجديدة
    # زرّ الوضع الفاتح/الداكن في الخريطة (الاختيار نفسه الذي تحفظه بقية الصفحات: wt.theme)
    thL = (S[lang]['themeDark'], S[lang]['themeLight'])
    thb = lambda cls: f'<button class="mthm {cls}" type="button" aria-label="{E(thL[0])}" title="{E(thL[0])}" data-dark="{E(thL[0])}" data-light="{E(thL[1])}">{THEME_I}</button>'
    t = re.sub(r'(<div class="lrow"><a class="lang"[^>]*>[^<]*</a>)', lambda m: m.group(1) + thb('mthm-i'), t, count=1)
    t = re.sub(r'(<div id="top"><div class="tl"><a class="lang"[^>]*>[^<]*</a>)', lambda m: m.group(1) + thb('mthm-t'), t, count=1)
    assert t.count('class="mthm ') == 2, 'map theme button failed'
    t = t.replace('</body>', """<script>(()=>{const mq=matchMedia('(prefers-color-scheme: dark)');const cur=()=>document.documentElement.dataset.theme||(mq.matches?'dark':'light');
const bs=[...document.querySelectorAll('.mthm')];const label=()=>bs.forEach(b=>{const x=cur()==='dark'?b.dataset.light:b.dataset.dark;b.setAttribute('aria-label',x);b.title=x});
bs.forEach(b=>b.addEventListener('click',e=>{e.stopPropagation();const n=cur()==='dark'?'light':'dark';document.documentElement.dataset.theme=n;try{localStorage.setItem('wt.theme',n)}catch(x){}label()}));
if(mq.addEventListener)mq.addEventListener('change',label);label()})();</script>\n</body>""", 1)
    # only the data of the lesson named in the address (#l101); an unknown number opens the first lesson, as before
    files, meanings = map_files(lang)
    assert all(L['slug'] == lesson_data.slug(L['n']) for L in ALL_LIVE)
    dsrc = '<script src="data.js"></script>' if lang == 'ar' else '<script src="data_tr.js"></script>'
    assert t.count(dsrc) == 1
    # and if it cannot be fetched (no connection, and this map was never saved): off_note
    t = t.replace(dsrc, off_note(lang, 'index.html') + f'''
<script>(function(){{var A={json.dumps(list(files), separators=(',', ':'))},m=/^#l(\\d+)/.exec(location.hash),n=m&&A.indexOf(+m[1])>-1?+m[1]:A[0];document.write('<script src="'+(n>100?'f'+(n-100):'l'+n)+'/map.js" onerror="mapOff()"><\\/script>')}})()</script>''', 1)
    return t.replace('</body>', meanings + '\n</body>', 1) if meanings else t

def off_note(lang, home):
    """ملف لا تعمل الصفحة بدونه لم يصل (اتصال ضعيف، ولم تُحفظ من قبل): كلام صفحة «لا اتصال» نفسه (sw_template.js) بدل صفحة فارغة. تستدعيها onerror للملف."""
    oh, op, ob, ol = (('لا يوجد اتصال بالإنترنت', 'تعذّر فتح هذه الصفحة الآن. تأكّد من اتصالك ثم حاول مرة أخرى.', 'حاول مرة أخرى', 'مكتبة الدروس') if lang == 'ar' else
                      ('İnternet bağlantısı yok', 'Bu sayfa şu anda açılamadı. Bağlantınızı kontrol edip tekrar deneyin.', 'Tekrar dene', 'Ders Kütüphanesi'))
    btn = 'background:var(--primary,var(--gold));color:var(--on-primary,var(--ongold,#fff))'   # ألوان الموقع، أو ألوان الخريطة
    return f'''<template id="mapOff"><style>#mapoff{{position:fixed;inset:0;z-index:99;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;padding:32px 24px;text-align:center;background:var(--parch);color:var(--ink)}}#mapoff h1{{font-size:24px;margin:0;color:inherit}}#mapoff p{{font-size:17px;line-height:1.7;margin:0;max-width:420px;color:inherit;text-align:center}}#mapoff button{{font:inherit;font-weight:700;border:0;border-radius:3px;padding:12px 30px;{btn};cursor:pointer}}#mapoff a{{color:inherit}}</style><div id="mapoff" role="alert"><h1>{oh}</h1><p>{op}</p><button type="button" onclick="location.reload()">{ob}</button><a href="{home}">{ol}</a></div></template>
<script>function mapOff(){{document.getElementById('mapoff')||document.body.append(document.getElementById('mapOff').content.cloneNode(true))}}</script>'''

# صفحات لا تعمل بلا ملفها البرمجي: علامة الصفحة، وملفها
NEEDS = (('id="quiz"', 'site'), ('id="cards"', 'site'), ('id="taskList"', 'site'), ('id="svStage"', 'slides'), ('id="hadQ"', r'hadith[\w-]*'))

def write_app_files():
    """manifest for each language, and the service worker with the list of files saved for offline use."""
    import hashlib
    for lang, pre in (('ar', ''), ('tr', 'tr/')):
        s = S[lang]
        icons = '../media/' if lang == 'tr' else 'media/'
        man = {
            'id': './', 'name': f"{s['brand']} · {LIB[lang]['title']}", 'short_name': s['brand'],
            'description': LIB[lang]['lead'], 'lang': lang, 'dir': 'rtl' if lang == 'ar' else 'ltr',
            'start_url': './', 'scope': '../' if lang == 'tr' else './', 'display': 'standalone',
            'background_color': '#F5F4EF', 'theme_color': '#F5F4EF',
            'icons': [
                {'src': icons + 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                {'src': icons + 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
                {'src': icons + 'icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
            ],
        }
        w(pre + 'manifest.webmanifest', json.dumps(man, ensure_ascii=False, indent=1))
    keep_media = {'logo.webp', 'logo-160.webp', 'icon-192.png', 'apple-touch-icon.png', 'poster1.jpg', 'poster1-tr.jpg', 'poster-f1.jpg', 'poster-f1-tr.jpg', 'poster-teaser.jpg'}
    files = []
    for dp, dn, fn in os.walk(OUT):
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), OUT).replace(os.sep, '/')
            if rel.startswith('media/') and rel[6:] not in keep_media: continue
            if rel.startswith('hadith/'): continue   # بيانات الموسوعة الحديثية: كبيرة، تُحمَّل عند الحاجة لا مسبقًا
            if rel.startswith('assets/motion/'): continue   # مقاطع الحركة الزخرفية: تُجلب عند الحاجة، ولا تُحفظ للعمل بلا إنترنت
            if rel in ('sw.js', '404.html', '.nojekyll', 'task-dates.json') or rel.startswith('.'): continue
            if os.path.basename(rel).startswith('_'): continue   # private pages (e.g. _test.html) are never listed or saved offline
            if rel in ('data.js', 'tr/data_tr.js'): continue   # لا تطلبهما صفحة من هذا النشر (انظر build)
            files.append(rel)
    files.sort()
    # كل ملف ببصمة محتواه: النشر الجديد لا يُنزِّل على أجهزة الطلاب إلا ما تغيّر فعلًا
    rev = {rel: hashlib.sha256(open(os.path.join(OUT, rel), 'rb').read()).hexdigest()[:10] for rel in files}
    bad = [f for f in rev if re.search(r'[#?%\s]', f)]
    if bad: raise SystemExit('أسماء ملفات لا تصلح للحفظ دون إنترنت: ' + ', '.join(bad[:5]))
    h = hashlib.sha1(json.dumps(rev, sort_keys=True).encode())
    # الهيكل الصغير الذي يُحفظ عند التثبيت؛ وبقية المكتبة تُحفظ عند فتحها، ثم بهدوء في الخلفية بلغة الطالب
    core = [f for f in ('index.html', 'tr/index.html', 'tasks.json', 'assets/site.css', 'assets/site.js', 'assets/fonts.css',
                        'media/logo-160.webp', 'media/icon-192.png', 'manifest.webmanifest', 'tr/manifest.webmanifest') if f in rev]
    data = sorted('hadith/' + f for f in os.listdir(os.path.join(OUT, 'hadith')) if f.endswith('.json') and f != 'manifest.json')
    sw = open(f'{ROOT}/sw_template.js', encoding='utf-8').read()
    w('sw.js', sw.replace('__VERSION__', h.hexdigest()[:12]).replace('__REV__', json.dumps(rev, ensure_ascii=False, indent=0))
                 .replace('__CORE__', json.dumps(core)).replace('__DATA__', json.dumps(data)))

from privacy import PRIVACY, UPDATED as PRIV_UPDATED

# ------------------------------------------------------------------ الباحث الحديثي
# صفحة مستقلة يتحقق الطالب فيها من صحة الحديث قبل نشره، عبر بحث الموسوعة الحديثية
# في موقع الدرر السنية (dorar.net). البحث يفتح في الموقع نفسه، فلا تُخزَّن عندنا نتائج.
HAD = {
 'ar': dict(nav='الباحث الحديثي', title='الباحث الحديثي',
   sub='تحقَّق من صحة الحديث قبل أن تنشره أو تستدلَّ به.',
   lead='اكتب طرفًا من الحديث أو كلمةً منه.',
   ph='اكتب طرفًا من الحديث…', btn='ابحث',
   tabs=('البحث', 'التصفح', 'المفضلة'), tabsl='أقسام الباحث الحديثي',
   zl='حجم الخط', zout='تصغير الخط', zin='تكبير الخط',
   wideh='البحث الموسَّع في الدرر السنية',
   widep='إن لم تجد الحديث هنا فابحث عنه في الموسوعة الحديثية الأوسع. يفتح البحث في تبويب جديد.',
   wideph='اكتب طرفًا من الحديث…', widebtn='ابحث في الدرر السنية',
   adab='آدابٌ قبل النشر', adabs=[
     'لا تنسب إلى النبي صلى الله عليه وسلم شيئًا لم تتحقق منه؛ فالكذب عليه ليس كالكذب على غيره.',
     'إن لم تجد الحديث فلا تحكم بوضعه، بل اسأل أهل العلم؛ فعدم الوجود في موضع ليس عدمًا في كل موضع.',
     'انقل درجة الحديث كما قالها العالم، ولا تختر منها ما يوافق هواك.',
   ],
   credit='المصدر: \u2066HadeethEnc.com\u2069 · إصدار البيانات \u2066v{v}\u2069 (\u2066{d}\u2069)'),
 'tr': dict(nav='Hadis Arayıcı', title='Hadis Arayıcı',
   sub='Bir hadisi paylaşmadan veya delil getirmeden önce sıhhatini doğrula.',
   lead='Hadisin bir bölümünü veya içinden bir kelimeyi yaz.',
   ph='Hadisin bir bölümünü yaz…', btn='Ara',
   tabs=('Arama', 'Göz at', 'Kaydedilenler'), tabsl='Hadis Arayıcı bölümleri',
   zl='Yazı boyutu', zout='Yazıyı küçült', zin='Yazıyı büyüt',
   wideh='Dorar es-Seniyye\'de genişletilmiş arama',
   widep='Hadisi burada bulamazsan, daha geniş olan Hadis Ansiklopedisi\'nde ara. '
         'Arama yeni bir sekmede açılır.',
   wideph='Hadisin bir bölümünü yaz…', widebtn='Dorar es-Seniyye\'de ara',
   adab='Paylaşmadan önceki edepler', adabs=[
     'Doğrulamadığın bir sözü Peygamber sallallahu aleyhi ve selleme nispet etme; ona yalan söylemek başkasına yalan söylemek gibi değildir.',
     'Hadisi bulamazsan uydurma olduğuna hükmetme, ilim ehline sor; bir yerde bulunmaması her yerde yok olması değildir.',
     'Hadisin derecesini âlimin söylediği gibi naklet, içinden hevâna uyanı seçme.',
   ],
   credit='Kaynak: HadeethEnc.com · veri sürümü v{v} ({d})'),
}

DORAR_SEARCH = 'https://dorar.net/hadith/search'   # النافذة الرسمية: q نص البحث، وst=w كما في كود الدرر

import hadith_parts   # src/tools/hadith_parts.py
# الملفات الكاملة والمحرك السابق تبقى منشورة إصدارًا واحدًا بعد تقسيم الموسوعة إلى أجزاء، لمن ما زالت الصفحة السابقة في متصفحه.
# في النشر الذي يليه تُجعل False فلا تُنشر (وتبقى الملفات الكاملة في hadith-finder/data، فمنها تُولَّد الأجزاء)
HADITH_OLD = True

def hadith_version(lang):
    """رقم إصدار بيانات الموسوعة الحديثية وتاريخ تحديثه، كما سجّلهما مولّد البيانات.

    شروط المصدر توجب ذكر المصدر ورقم الإصدار، فالبناء يتوقف إن لم يجد بيان البيانات
    بدل أن ينشر الصفحة بلا نسبة كاملة. تولَّد البيانات بـ hadith-finder/tools/build_data.py.
    """
    # مكان البيانات في المستودع: hadith-finder/data (خارج docs فلا تُنشر وحدها)، ويَنسخها البناء إلى مجلد المخرجات.
    tried = [os.path.join(ROOT, '..', 'hadith-finder', 'data', 'manifest.json')]
    for f in tried:
        try:
            m = json.load(open(f, encoding='utf-8'))['files'][lang]
            return m['version'], m['updated']
        except FileNotFoundError:
            continue
        except Exception as e:
            sys.exit(f'بيان بيانات الباحث الحديثي معطوب ({f}): {e}')
    sys.exit('لم أجد بيانات الباحث الحديثي في: ' + '، '.join(os.path.abspath(f) for f in tried) + '\n'
             'ولّدها أولًا بالأمر المذكور في README (قسم «بيانات الباحث الحديثي»).')

def page_hadith(lang):
    s, H = S[lang], HAD[lang]; depth = 0 if lang == 'ar' else 1; u = up(depth)
    other = 'tr/hadith.html' if lang == 'ar' else '../hadith.html'
    adabs = ''.join(f'<li>{E(x)}</li>' for x in H['adabs'])
    hv, hd = hadith_version(lang)
    credit = H['credit'].format(v=hv, d=hd)
    # الهوية الجديدة للمنصة، مطبَّقة على هذه الصفحة أولًا: الأنماط كلها تحت body.hx فلا تمسّ غيرها
    home = home_of(lang, depth); root = home[:-len('index.html')]
    nav = [(home, s['home']), (home + '#series', LIB[lang]['nav']), (root + 'tasks.html', TS[lang]['nav']), (root + 'hadith.html', H['nav'])]
    hxnav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if i == 3 else ""}>{E(t)}</a>' for i, (h, t) in enumerate(nav))
    page = head(lang, f'{H["title"]} · {s["brand"]}', depth, H['sub'])
    assert page.count('<body tabindex="-1">') == 1, 'وسم body تغيّر: أنماط الهوية الجديدة (hx) لن تُطبَّق'
    navl = 'التنقل في الموقع' if lang == 'ar' else 'Site içinde gezinme'
    return page.replace('<body tabindex="-1">', '<body tabindex="-1" class="hx hxhad">', 1) + bar(lang, depth, other, 3) + f"""<main id="main">
<section class="band"><div class="wrap">
  <div class="hxhead"><h1>{E(H['title'])}</h1><p>{E(H['sub'])}</p></div>
  <nav class="hadtabs" id="hadTabs" aria-label="{E(H['tabsl'])}">
    <a href="#search" data-v="search" aria-current="page">{E(H['tabs'][0])}</a><a href="#browse" data-v="browse">{E(H['tabs'][1])}</a><a href="#fav" data-v="fav">{E(H['tabs'][2])}</a>
  </nav>
  <div class="hadzoom" id="hadZoom" role="group" aria-label="{E(H['zl'])}"><button type="button" data-z="-1" aria-label="{E(H['zout'])}" title="{E(H['zout'])}"><span dir="ltr" aria-hidden="true">أ<small>−</small></span></button><button type="button" data-z="1" aria-label="{E(H['zin'])}" title="{E(H['zin'])}"><span dir="ltr" aria-hidden="true">أ<small>+</small></span></button></div>
  <div id="hadVSearch" class="hadview">
  <div class="hadcard" id="hadApp" data-base="{u}">
    <p class="hadlead">{E(H['lead'])}</p>
    <form class="hadform" id="hadForm">
      <label class="vh" for="hadQ">{E(H['ph'])}</label>
      <input id="hadQ" type="search" autocomplete="off" maxlength="300" placeholder="{E(H['ph'])}">
      <button class="btn" type="submit">{E(H['btn'])}</button>
    </form>
    <p class="hadmsg" id="hadStatus" role="status" hidden></p>
  </div>
  <div class="hadtop" id="hadTop"></div>
  <div id="hadOut" class="hadout"></div>
  </div>
  <div id="hadVBrowse" class="hadview" hidden></div>
  <div id="hadVFav" class="hadview" hidden></div>
  <div id="hadVRead" class="hadview" hidden></div>
  <section class="hadwide">
    <h2>{E(H['wideh'])}</h2>
    <p>{E(H['widep'])}</p>
    <form class="hadform" action="{DORAR_SEARCH}" method="get" target="_blank" rel="noopener">
      <input type="hidden" name="st" value="w">
      <label class="vh" for="dorarQ">{E(H['wideph'])}</label>
      <input id="dorarQ" name="q" type="search" dir="auto" autocomplete="off" required placeholder="{E(H['wideph'])}">
      <button class="btn ghost" type="submit">{E(H['widebtn'])}</button>
    </form>
  </section>
  <article class="prose hadadab">
    <h2>{E(H['adab'])}</h2>
    <ol>{adabs}</ol>
  </article>
  <p class="hadcredit" dir="auto">{E(credit)}</p>
</div></section>
</main>
<nav class="hxnav" aria-label="{E(navl)}">{hxnav}</nav>
""" + footer(lang, depth) + f"""<script src="{u}assets/hadith-core.js"></script>
<script src="{u}assets/hadith-parts.js"></script>
<script src="{u}assets/hadith.js"></script>
<script src="{u}assets/site.js"></script>
</body>
</html>
"""

def page_privacy(lang):
    s, P = S[lang], PRIVACY[lang]; depth = 0 if lang == 'ar' else 1; u = up(depth)
    other = 'tr/privacy.html' if lang == 'ar' else '../privacy.html'
    body = ''.join(f'<h2>{E(h)}</h2>' + ''.join(f'<p>{E(x)}</p>' for x in paras) for h, paras in P['body'])
    crumbs = f'<a href="index.html">{E(s["home"])}</a><span class="sep">›</span><span>{E(P["title"])}</span>'
    return hx_body(head(lang, f'{P["title"]} · {s["brand"]}', depth, P['sub']), ' hxtxt hxpg') + bar(lang, depth, other) + f'''<main id="main">
<nav class="crumbs hxcr" aria-label="{CRUMBS[lang]}">{crumbs}</nav>
<section class="hxth"><div class="wrap">
  <h1>{E(P['title'])}</h1><p>{E(P['sub'])}</p>
</div></section>
<section class="hxtb"><div class="wrap"><article class="prose policy">
  <p class="upd">{E(P['updated'])}: {E(PRIV_UPDATED[lang])}</p>
  {body}
</article></div></section>
</main>
''' + hx_nav(lang, depth, -1) + footer(lang, depth) + f'<script src="{u}assets/site.js"></script>\n</body>\n</html>\n'

def page_404():
    h = head('ar', 'الصفحة غير موجودة · Sayfa bulunamadı', 0).replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="/">')
    return hx_body(h, ' hxpg') + bar('ar', 0, 'tr/index.html') + f'''<main id="main">
<section class="hxth"><div class="wrap">
  <p class="eb404">404</p><h1>الصفحة غير موجودة</h1><p>ربما تغيّر الرابط. ابدأ من الصفحة الرئيسية لتجد الدرس الذي تبحث عنه.</p>
  <p class="tr404" lang="tr" dir="ltr">Sayfa bulunamadı. Aradığınız dersi bulmak için ana sayfadan başlayın.</p>
</div></section>
<section class="hxtb"><div class="wrap"><div class="acts404"><a class="btn" href="index.html">الصفحة الرئيسية</a><a class="btn line" lang="tr" href="tr/index.html">Ana sayfa</a></div></div></section>
</main>
''' + hx_nav('ar', 0, 0) + footer('ar', 0) + '<script src="assets/site.js"></script>\n</body>\n</html>\n'

# ------------------------------------------------------------------ memory cards, and the section's whole-quiz
# بطاقات الحفظ: كل بطاقة سؤال ووجهه الآخر جوابه. ما يذكره الطالب يبتعد موعده، وما ينساه يعود قريبًا.
# المواعيد تُحفظ على جهاز الطالب وحده (كبقية تقدّمه)، والبطاقات تُبنى من أسئلة المراجعة ومن العبارة الجامعة لكل درس.
CARDS = {
 'ar': dict(nav='بطاقات الحفظ', title='بطاقات الحفظ',
    sub='بطاقات تعود إليك على فترات متباعدة حتى يرسخ المحفوظ: ما أتقنتَه يبتعد موعده، وما نسيتَه يعود قريبًا.',
    show='أظهر الجواب', ok='أذكرها', again='لم أذكرها', left='بقي {n}',
    doneT='انتهت بطاقات اليوم', doneS='أحسنت. البطاقات تعود في مواعيدها، فعُد غدًا.',
    noneT='لا بطاقات مستحقة اليوم', noneS='كل بطاقاتك في مواعيد لاحقة. ويمكنك أن تراجع قبل الموعد إن شئت.',
    ahead='راجع قبل الموعد', restart='ابدأ من جديد',
    statNew='جديدة', statLearn='قيد الحفظ', statKnown='راسخة',
    jamiaTag='العبارة الجامعة', jamiaQ='ما العبارة الجامعة لهذا الدرس؟', qaTag='سؤال مراجعة',
    homeT='بطاقات المراجعة', homeDue='عندك {n} مستحقة اليوم', homeNone='لا بطاقات مستحقة اليوم',
    homeB='ابدأ المراجعة', backHome='الرجوع إلى الصفحة الرئيسية',
    priv='مواعيد بطاقاتك تُحفظ على هذا الجهاز وحده: لا حساب، ولا إرسال لأي بيانات.'),
 'tr': dict(nav='Ezber kartları', title='Ezber kartları',
    sub='Kartlar giderek artan aralıklarla geri döner: iyi bildiğin uzaklaşır, unuttuğun yakında tekrar gelir.',
    show='Cevabı göster', ok='Biliyorum', again='Bilmiyorum', left='{n} kaldı',
    doneT='Bugünün kartları bitti', doneS='Tebrikler. Kartlar vakti gelince döner; yarın tekrar uğrayın.',
    noneT='Bugün vakti gelen kart yok', noneS='Bütün kartlarınız ileri bir tarihte. İsterseniz vaktinden önce de çalışabilirsiniz.',
    ahead='Vaktinden önce çalış', restart='Yeniden başla',
    statNew='yeni', statLearn='öğreniliyor', statKnown='pekişti',
    jamiaTag='Toparlayıcı ifade', jamiaQ='Bu dersin toparlayıcı ifadesi nedir?', qaTag='Tekrar sorusu',
    homeT='Tekrar kartları', homeDue='Bugün {n} kart sizi bekliyor', homeNone='Bugün vakti gelen kart yok',
    homeB='Tekrara başla', backHome='Ana sayfaya dön',
    priv='Kart tarihleriniz yalnızca bu cihazda saklanır: hesap yok, hiçbir veri gönderilmez.'),
}
QALL = {
 'ar': dict(nav='اختبار القسم', title='اختبار القسم الجامع',
    sub='أسئلة مخلوطة من كل دروس القسم المنشورة، تكشف ما رسخ منها وما يحتاج إعادة.',
    btn='اختبار القسم الجامع', btnS='أسئلة من كل الدروس مخلوطة', backHome='الرجوع إلى الصفحة الرئيسية'),
 'tr': dict(nav='Bölüm testi', title='Bölümün genel testi',
    sub='Bölümün yayımlanmış bütün derslerinden karışık sorular: neyin pekiştiğini, neyin tekrara muhtaç olduğunu gösterir.',
    btn='Bölümün genel testi', btnS='Bütün derslerden karışık sorular', backHome='Ana sayfaya dön'),
}

def card_data(lang):
    """The cards, built at build time: the review questions of every published lesson, then each lesson's gathering sentence."""
    DQ = DOCQA if lang == 'ar' else DOCQA_TR
    fx = (lambda h: arabify(ayahify(h))) if lang == 'tr' else ayahify
    out = []
    for L in ALL_LIVE:
        n = L['n']
        for k, (q, a, _tf) in enumerate(DQ.get(n, [])):
            out.append(dict(id=f'q{n}-{k}', n=n, q=fx(q), a=fx(a)))
    live = {L['n'] for L in ALL_LIVE}
    out += [dict(id=f'j{n}', n=n, q=CARDS[lang]['jamiaQ'], a=x['jamia'], j=1) for n, x in lesson_data.lessons(lang)[0].items() if n in live]
    return out

def page_cards(lang):
    s, c = S[lang], CARDS[lang]; depth = 0 if lang == 'ar' else 1
    other = 'tr/cards.html' if lang == 'ar' else '../cards.html'
    data = json.dumps(dict(cards=card_data(lang),
                           lessons={L['n']: f'{s["lesson"]} {DIG(lang, L["num"])}: {L[lang]}' for L in ALL_LIVE},
                           t=c), ensure_ascii=False).replace('</', '<\\/')
    crumbs = f'<a href="index.html">{E(s["home"])}</a><span class="sep">›</span><span>{E(c["title"])}</span>'
    head_ = head(lang, f'{c["title"]} · {s["brand"]}', depth, c['sub']).replace('<body tabindex="-1">', '<body tabindex="-1" class="hx hxqz">', 1)
    return head_ + bar(lang, depth, other) + f'''<main id="main">
<nav class="crumbs hxcr" aria-label="{CRUMBS[lang]}">{crumbs}</nav>
<section class="hxth"><div class="wrap">
  <h1>{E(c['title'])}</h1><p>{E(c['sub'])}</p>
</div></section>
<section class="hxtb"><div class="wrap">
  <p class="cstat" id="cStat" hidden></p>
  <div class="quiz" id="cards" aria-live="polite">
    <div id="cBox" hidden>
      <p class="qprog"><span id="cProg"></span><span id="cLeft"></span></p>
      <div class="bar2"><i id="cBar"></i></div>
      <p class="ctag" id="cTag"></p>
      <p class="qtext" id="cQ"></p>
      <div class="ca" id="cA" hidden></div>
      <div class="acts">
        <button class="btn" id="cShow" type="button">{E(c['show'])}</button>
        <button class="btn" id="cOk" type="button" hidden>✓ {E(c['ok'])}</button>
        <button class="btn ghost" id="cAgain" type="button" hidden>↻ {E(c['again'])}</button>
      </div>
    </div>
    <div id="cDone" hidden>
      <p class="score" id="cDoneT"></p>
      <p id="cDoneS" style="color:var(--mint);margin:0 0 4px"></p>
      <div class="acts"><button class="btn" id="cAhead" type="button" hidden>{E(c['ahead'])}</button><a class="btn ghost" href="index.html">{E(c['backHome'])}</a></div>
    </div>
  </div>
  <p class="note" style="margin-top:14px">{E(c['priv'])}</p>
</div></section>
</main>
<script type="application/json" id="cardData">{data}</script>
''' + hx_nav(lang, depth, -1) + footer(lang, depth) + f'<script src="{up(depth)}assets/site.js"></script>\n</body>\n</html>\n'

def quiz_lang(lang):
    """the in-quiz language switch: a button for the other language, and both languages' result-screen labels"""
    o = 'tr' if lang == 'ar' else 'ar'
    l10n = {k: dict(wrongT=S[k]['wrongT'], retry=S[k]['retry'], toQA=S[k]['toQA'], back=S[k]['backLesson'], backHome=QALL[k]['backHome'], name='العربية' if k == 'ar' else 'Türkçe') for k in ('ar', 'tr')}
    return f' data-l10n="{E(json.dumps(l10n, ensure_ascii=False))}"', f'<div class="qlang"><button type="button" id="qlang" lang="{o}" hidden>{"Türkçe" if o == "tr" else "العربية"}</button></div>\n    '

def page_quiz_all(lang):
    s, qa = S[lang], QALL[lang]; depth = 0 if lang == 'ar' else 1
    other = 'tr/quiz-all.html' if lang == 'ar' else '../quiz-all.html'
    crumbs = f'<a href="index.html">{E(s["home"])}</a><span class="sep">›</span><a href="{MAIN_PAGE}#taghut">{E(MAIN[lang])}</a><span class="sep">›</span><span>{E(qa["title"])}</span>'
    head_ = head(lang, f'{qa["title"]} · {s["brand"]}', depth, qa['sub']).replace('<body tabindex="-1">', '<body tabindex="-1" class="hx hxqz">', 1)
    return head_ + bar(lang, depth, other) + f'''<main id="main">
<nav class="crumbs hxcr" aria-label="{CRUMBS[lang]}">{crumbs}</nav>
<section class="hxth"><div class="wrap">
  <h1>{E(qa['title'])}</h1><p>{E(qa['sub'])}</p>
</div></section>
<section class="hxtb"><div class="wrap">
  <div class="quiz" id="quiz" data-lesson="all" data-count="15"{quiz_lang(lang)[0]} aria-live="polite">
    {quiz_lang(lang)[1]}<div id="qcard">
      <p class="qprog"><span id="qprog"></span><span id="qscoreNow"></span></p>
      <div class="bar2"><i id="qbar"></i></div>
      <p class="qtext" id="qtext"></p>
      <div class="qopts" id="qopts"></div>
      <div class="qfb" id="qfb"></div>
      <div class="acts"><button class="btn" id="qnext" hidden></button></div>
    </div>
    <div id="qres" hidden>
      <svg class="ring" id="qring" viewBox="0 0 120 120" aria-hidden="true"></svg>
      <p class="score" id="qscore"></p>
      <p id="qmsg" style="color:var(--mint);margin:0"></p>
      <p id="qwrongT" style="margin:18px 0 0;font-family:var(--hf);color:var(--rubric)">{E(s['wrongT'])}</p>
      <ul class="review" id="qwrong"></ul>
      <div class="acts"><button class="btn" id="qretry">{E(s['retry'])}</button><a class="btn ghost" id="qbackHome" href="{MAIN_PAGE}#lessons">{E(qa['backHome'])}</a></div>
    </div>
  </div>
</div></section>
</main>
''' + hx_nav(lang, depth, -1) + footer(lang, depth) + lesson_data.quiz_script(lang, [n for n, x in lesson_data.lessons(lang)[0].items() if x['series'] == 'taghut']) + f'\n<script src="{up(depth)}assets/site.js"></script>\n</body>\n</html>\n'

# بصمتا SHA-256 لتطبيق Google Play، مثل ('14:6D:E9:...', 'A0:3F:...'): مفتاح الرفع الذي عندنا، ومفتاح التوقيع الذي عند Google.
# نسخة المتجر يوقّعها Google بمفتاحه هو، فمفتاح الرفع وحده يُظهر شريط المتصفح لكل من نزّل التطبيق من المتجر. الطريقة في guide/android-play.md
PLAY_SHA256 = ()

# ------------------------------------------------------------------ write
# Cloudflare Web Analytics: visit counts for the teacher only; no cookies, no tracking of individual students
ANALYTICS = '<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token": "dda53286faab4be6aca43215f29dc4b7"}\'></script>'

# switching language replaces the page instead of adding one, so «back» leaves the page
# instead of bouncing between its Arabic and Turkish versions
# زر اللغة: يبدّل الصفحة نفسها، ويحفظ اختيار اللغة لهذه النافذة (sessionStorage)،
# فإذا رجع القارئ بزر «الرجوع» إلى صفحة بلغة أخرى انتقلت فورًا إلى نظيرتها باللغة المختارة.
# لا يمسّ الصفحات المفتوحة برابط مباشر؛ يعمل عند الرجوع والتقدّم فقط.
LANG_SWAP = """<script id="langSwap">(function(){var K='wt.lang',d=document.documentElement;
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a.lang[hreflang]');if(!a||e.defaultPrevented||e.button||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault();try{sessionStorage.setItem(K,a.getAttribute('hreflang'))}catch(x){}location.replace(a.href)});
function back(e){if(window.__langGo)return;var n=performance.getEntriesByType&&performance.getEntriesByType('navigation')[0];if(!(e&&e.persisted)&&!(n&&n.type==='back_forward'))return;var w;try{w=sessionStorage.getItem(K)}catch(x){return}if(!w||w===d.lang)return;var a=document.querySelector('a.lang[hreflang="'+w+'"]');if(a&&a.href){d.classList.add('lgo');setTimeout(function(){d.classList.remove('lgo')},5000);window.__nav&&__nav.R(a.href);location.replace(a.href)}}
back();addEventListener('pageshow',function(e){if(e.persisted){d.classList.remove('lgo');back(e)}})})();</script>"""

# تنبيه الميزة الجديدة: نافذة صغيرة تظهر لكل جهاز مرة واحدة بعد شاشة الترحيب، وزرّها يفتح الدرس الأول المسموع.
# لإعلان ميزة أخرى لاحقًا: غيّر NEWS_KEY والنصوص والرابط.
# فيديو «جديد الموقع»: نافذة تظهر مرة واحدة بعد شاشة الترحيب، يختار فيها الزائر لغة الفيديو قبل فتحه،
# ولا أيقونة عائمة بعدها (طلب صاحب الموقع حذفها)؛ تتوقف النافذة وحدها بعد NEWS_UNTIL. الفيديوهان في docs/media/news/.
# النافذتان (فيديو «شاهد جديد الموقع» وإعلان «غيّر لغة الأسئلة») محذوفتان بطلب صاحب الموقع (22-12-2026):
# كانتا تطلعان فوق «تنبيه مهم» في صفحة الواجبات. لإرجاعهما: NEWS_ON = True.
NEWS_ON = False
NEWS_KEY = 'wt.news.video2'
NEWS_PAGE = None
NEWS_UNTIL = '2027-01-31T23:59:59+03:00'
NEWS_TXT = {
    'ar': dict(t='شاهد جديد الموقع', s='اختر لغة الفيديو', later='لاحقًا', close='إغلاق', fab='فيديو جديد الموقع', hide='إخفاء الزر'),
    'tr': dict(t='Sitedeki yenilikleri izle', s='Videonun dilini seç', later='Sonra', close='Kapat', fab='Yenilikler videosu', hide='Düğmeyi gizle'),
}
NEWS_LINE = 'أبو عائشة لديكم، لا خوف عليكم 😊'   # تبقى بالعربية في النسختين
NEWS_CSS = ('#news{position:fixed;inset:0;z-index:9000;display:flex;align-items:center;justify-content:center;padding:16px;'
            'background:rgba(20,24,26,.55);opacity:0;transition:opacity .25s}#news.on{opacity:1}'
            '#news .nb{position:relative;width:100%;max-width:420px;max-height:96vh;overflow:auto;background:var(--card,#FFFFFF);color:var(--ink,#14181A);border:1px solid var(--line,#E2E0D8);'
            'border-radius:6px;padding:26px 20px 18px;box-shadow:0 14px 40px rgba(20,24,26,.20);font-family:var(--uf,sans-serif);text-align:center;'
            'transform:scale(.94);transition:transform .25s}#news.on .nb{transform:none}'
            '#news .pi{width:76px;height:76px;margin:0 auto 14px;border-radius:50%;display:grid;place-items:center;background:var(--primary-soft,#CFE3D5);color:var(--primary,#174538)}'
            '#news .pi svg{width:34px;height:34px;margin-inline-start:4px}'
            '#news .nt{margin:0 0 4px;font-size:22px;font-weight:700;line-height:1.5}#news .ns{margin:0 0 16px;color:var(--muted,#646C71);font-size:16px}'
            '#news .ab{margin:16px 0 0;padding:12px;border-radius:3px;background:var(--parch2,#EFEDE6);border:1px solid var(--primary,#174538);'
            'font-family:\'Readex Pro\',sans-serif;direction:rtl;color:var(--primary,#174538);font-weight:600;font-size:17px;line-height:1.6}'
            '#news .lg{display:flex;gap:10px}#news .lg button{flex:1;min-height:56px;border-radius:3px;font:700 18px var(--uf,sans-serif);cursor:pointer;'
            'border:1px solid var(--line2,#CFCCC2);background:transparent;color:var(--ink,#14181A)}#news .lg button.me{background:var(--primary,#174538);color:var(--on-primary,#FFFFFF);border-color:var(--primary,#174538)}'
            '#news .lg button[lang=ar]{font-family:\'Readex Pro\',sans-serif}#news .lg button[lang=tr]{font-family:\'Readex Pro\',sans-serif}'
            '#news .lt{display:block;margin:14px auto 0;background:none;border:0;color:var(--muted,#646C71);font:600 15px var(--uf,sans-serif);text-decoration:underline;cursor:pointer;min-height:40px}'
            '#news .nv{padding:10px}#news video{display:block;width:100%;max-height:calc(96vh - 90px);aspect-ratio:9/16;object-fit:contain;background:#0F1312;border-radius:4px}'
            '#news .x{position:absolute;top:8px;inset-inline-end:8px;width:44px;height:44px;border-radius:50%;border:0;background:rgba(20,24,26,.06);color:var(--ink,#14181A);font:700 22px/1 sans-serif;cursor:pointer;z-index:2}'
            '#news .nb.nv{overflow:visible}#news .nv .x{top:18px;inset-inline-end:18px;background:rgba(20,24,26,.70);color:#ECEAE4;border:1px solid rgba(236,234,228,.40);box-shadow:0 4px 12px rgba(0,0,0,.3)}'
            '#newsFab{position:fixed;z-index:8000;left:0;top:0;width:56px;height:56px;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}'
            '#newsFab.snap{transition:left .22s ease,top .22s ease}#newsFab.drag .pl{transform:scale(1.08);cursor:grabbing}'
            '#newsFab .pl{width:100%;height:100%;border-radius:50%;border:0;padding:0;background:var(--primary,#174538);color:var(--on-primary,#FFFFFF);display:grid;place-items:center;cursor:pointer;'
            'box-shadow:0 8px 22px rgba(20,24,26,.25);animation:nfab 2.4s ease-in-out infinite;transition:transform .15s}'
            '#newsFab .pl svg{width:24px;height:24px;margin-inline-start:3px}'
            '#newsFab .fx{position:absolute;top:-7px;inset-inline-end:-7px;width:26px;height:26px;border-radius:50%;padding:0;border:2px solid var(--card,#FFFFFF);'
            'background:#3B4245;color:#FFFFFF;font:700 15px/1 sans-serif;display:grid;place-items:center;cursor:pointer;box-shadow:0 2px 6px rgba(0,0,0,.25)}'
            '#newsFab .fx::before{content:"";position:absolute;inset:-9px}'
            '@keyframes nfab{0%,100%{box-shadow:0 8px 22px rgba(20,24,26,.25),0 0 0 0 rgba(23,69,56,.40)}50%{box-shadow:0 8px 22px rgba(20,24,26,.25),0 0 0 10px rgba(23,69,56,0)}}'
            '@media (prefers-reduced-motion:reduce){#newsFab .pl{animation:none}#newsFab.snap{transition:none}}@media print{#newsFab{display:none}}')
NEWS_PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>'

def news_tag(lang, root):
    T = NEWS_TXT[lang]; rtl = ' dir="rtl"' if lang == 'ar' else ''
    langs = [('ar', 'العربية'), ('tr', 'Türkçe')]
    btns = ''.join(f'<button type="button" lang="{l}" data-l="{l}"{" class=me" if l == lang else ""}>{n}</button>' for l, n in langs)
    pick = (f'<div class="nb" role="dialog" aria-modal="true" aria-label="{E(T["t"])}"{rtl}><button type="button" class="x" aria-label="{E(T["close"])}">×</button>'
            f'<div class="pi">{NEWS_PLAY}</div><p class="nt">{E(T["t"])}</p><p class="ns">{E(T["s"])}</p><div class="lg">{btns}</div>'
            f'<button type="button" class="lt">{E(T["later"])}</button></div>')
    med = root + 'media/news/news2-'
    return ('<script id="newsPop">(function(){var K=' + repr(NEWS_KEY) + ',U=Date.parse(' + repr(NEWS_UNTIL) + '),M=' + repr(med) + ',d=document.documentElement;'
            'if(!(Date.now()<U))return;var seen=0;try{seen=localStorage.getItem(K)}catch(e){}'
            'function css(){if(document.getElementById("newsCss"))return;var st=document.createElement("style");st.id="newsCss";st.textContent=' + repr(NEWS_CSS) + ';document.head.appendChild(st)}'
            'function fab(){css();if(document.getElementById("newsFab"))return;try{if(localStorage.getItem(K+".x"))return}catch(e){}'
            'var f=document.createElement("div");f.id="newsFab";var pl=document.createElement("button");pl.type="button";pl.className="pl";'
            'pl.setAttribute("aria-label",' + repr(T['fab']) + ');pl.title=' + repr(T['fab']) + ';pl.innerHTML=' + repr(NEWS_PLAY) + ';'
            'var fx=document.createElement("button");fx.type="button";fx.className="fx";fx.setAttribute("aria-label",' + repr(T['hide']) + ');fx.title=' + repr(T['hide']) + ';fx.textContent="×";'
            'f.appendChild(pl);f.appendChild(fx);document.body.appendChild(f);var P=K+".pos",W=56,M=10,moved=0,sx,sy,ox,oy,on=0;'
            'function put(x,y){x=Math.max(M,Math.min(innerWidth-W-M,x));y=Math.max(M,Math.min(innerHeight-W-M,y));f.style.left=x+"px";f.style.top=y+"px"}'
            'function navTop(){var n=document.querySelector(".hxnav");var r=n&&n.getBoundingClientRect();return r&&r.height?r.top:innerHeight}'
            'function home(){var p=null;try{p=JSON.parse(localStorage.getItem(P))}catch(e){}'
            'if(p&&p.length===2){put(p[0]?innerWidth-W-M:M,p[1]*innerHeight-W/2);return}'
            'var rtl=getComputedStyle(d).direction==="rtl";put(rtl?innerWidth-W-M:M,navTop()-W-16)}'
            'home();addEventListener("resize",home);'
            'f.addEventListener("pointerdown",function(e){if(e.target.closest(".fx")||e.button>0)return;on=1;moved=0;sx=e.clientX;sy=e.clientY;ox=f.offsetLeft;oy=f.offsetTop;f.classList.remove("snap")});'
            'f.addEventListener("pointermove",function(e){if(!on)return;var dx=e.clientX-sx,dy=e.clientY-sy;'
            'if(!moved&&Math.abs(dx)+Math.abs(dy)<8)return;if(!moved){moved=1;f.classList.add("drag");try{f.setPointerCapture(e.pointerId)}catch(x){}}e.preventDefault();put(ox+dx,oy+dy)});'
            'function up(){if(!on)return;on=0;f.classList.remove("drag");if(!moved)return;'
            'var right=f.offsetLeft+W/2>innerWidth/2,y=f.offsetTop;f.classList.add("snap");put(right?innerWidth-W-M:M,Math.min(y,navTop()-W-12));'
            'try{localStorage.setItem(P,JSON.stringify([right?1:0,(f.offsetTop+W/2)/innerHeight]))}catch(x){}}'
            'f.addEventListener("pointerup",up);f.addEventListener("pointercancel",up);'
            'pl.onclick=function(){if(moved){moved=0;return}removeEventListener("resize",home);f.remove();show()};'
            'fx.onclick=function(e){e.stopPropagation();try{localStorage.setItem(K+".x","1")}catch(x){}removeEventListener("resize",home);f.remove()}}'
            'function show(){css();try{localStorage.setItem(K,"1")}catch(e){}var n=document.createElement("div");n.id="news";n.innerHTML=' + repr(pick) + ';document.body.appendChild(n);'
            'requestAnimationFrame(function(){n.classList.add("on")});'
            'function off(){var v=n.querySelector("video");if(v)v.pause();n.classList.remove("on");document.removeEventListener("keydown",esc);setTimeout(function(){n.remove()},280)}'
            'function esc(e){if(e.key==="Escape")off()}document.addEventListener("keydown",esc);'
            'n.onclick=function(e){if(e.target===n)off()};n.querySelector(".x").onclick=off;n.querySelector(".lt").onclick=off;'
            'n.querySelectorAll(".lg button").forEach(function(b){b.onclick=function(){var l=b.getAttribute("data-l"),bx=n.querySelector(".nb");bx.classList.add("nv");bx.setAttribute("dir",l==="ar"?"rtl":"ltr");'
            'bx.innerHTML="<button type=\\"button\\" class=\\"x\\" aria-label=\\""+' + repr(T['close']) + '+"\\">×</button><video controls playsinline autoplay preload=\\"metadata\\" poster=\\""+M+l+".jpg\\" src=\\""+M+l+".mp4\\"></video>";'
            'bx.querySelector(".x").onclick=off;var v=bx.querySelector("video");var p=v.play&&v.play();if(p&&p.catch)p.catch(function(){})}})}'
            'function start(){if(!seen)setTimeout(show,700)}'
            'function wait(){if(d.classList.contains("gated")){new MutationObserver(function(m,o){if(!d.classList.contains("gated")){o.disconnect();setTimeout(start,900)}})'
            '.observe(d,{attributes:true,attributeFilter:["class"]})}else start()}'
            'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",wait);else wait()})();</script>')

NEWS_SEEN = ''

# إعلان ميزة (بدل نافذة فيديو «جديد الموقع»): نافذة تظهر مرة واحدة لكل جهاز بعد شاشة الترحيب، فيها زرّ «جرّبها الآن»
# يفتح اختبار الدرس الأول بلغة الصفحة، و«لاحقًا». لإعلان ميزة أخرى: غيّر FEAT_KEY والنصوص والرابط، ويبقى news_tag للفيديو.
FEAT_KEY = 'wt.news.qlang1'
FEAT_UNTIL = '2026-12-31T23:59:59+03:00'
FEAT_TXT = {
    'ar': dict(t='جديد: غيّر لغة الأسئلة وأنت تجيب',
               s='في الاختبار، والأسئلة والأجوبة، وبطاقات المراجعة زرٌّ جديد يبدّل السؤال بين العربية والتركية، ويبقى سؤالك وجوابك ودرجتك كما هي.',
               go='جرّبها الآن', later='لاحقًا', close='إغلاق', href='l1/quiz.html'),
    'tr': dict(t='Yeni: Cevaplarken soruların dilini değiştir',
               s='Testte, soru-cevapta ve tekrar kartlarında yeni bir düğme var: soruyu Arapça ile Türkçe arasında değiştirir; sorun, cevabın ve puanın olduğu gibi kalır.',
               go='Hemen dene', later='Sonra', close='Kapat', href='tr/l1/quiz.html'),
}
FEAT_ICON = ('<svg viewBox="0 0 48 48" aria-hidden="true"><text x="13" y="27" text-anchor="middle" font-size="19" font-family="Amiri,serif" fill="currentColor">ع</text>'
             '<text x="35" y="33" text-anchor="middle" font-size="16" font-weight="700" font-family="\'Readex Pro\',sans-serif" fill="currentColor">Tr</text>'
             '<path d="M20 15h10l-3-3M28 37H18l3 3" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
FEAT_CSS = NEWS_CSS + '#news .pi.fe svg{width:46px;height:46px;margin:0}#news .go{display:flex;align-items:center;justify-content:center;min-height:56px;border-radius:3px;background:var(--primary,#174538);color:var(--on-primary,#FFFFFF);font:700 18px var(--uf,sans-serif);text-decoration:none}#news .ns.fs{line-height:1.7;margin-bottom:18px}'

def feat_tag(lang, root):
    T = FEAT_TXT[lang]; rtl = ' dir="rtl"' if lang == 'ar' else ''
    box = (f'<div class="nb" role="dialog" aria-modal="true" aria-label="{E(T["t"])}"{rtl}><button type="button" class="x" aria-label="{E(T["close"])}">×</button>'
           f'<div class="pi fe">{FEAT_ICON}</div><p class="nt">{E(T["t"])}</p><p class="ns fs">{E(T["s"])}</p>'
           f'<a class="go" href="{root}{T["href"]}">{E(T["go"])}</a><button type="button" class="lt">{E(T["later"])}</button></div>')
    return ('<script id="newsPop">(function(){var K=' + repr(FEAT_KEY) + ',U=Date.parse(' + repr(FEAT_UNTIL) + '),d=document.documentElement;'
            'if(!(Date.now()<U))return;try{if(localStorage.getItem(K)||!localStorage.getItem(' + repr(NEWS_KEY) + '))return}catch(e){}'
            'function show(){if(!document.getElementById("newsCss")){var st=document.createElement("style");st.id="newsCss";st.textContent=' + repr(FEAT_CSS) + ';document.head.appendChild(st)}'
            'try{localStorage.setItem(K,"1")}catch(e){}var n=document.createElement("div");n.id="news";n.innerHTML=' + repr(box) + ';document.body.appendChild(n);'
            'requestAnimationFrame(function(){n.classList.add("on")});'
            'function off(){n.classList.remove("on");document.removeEventListener("keydown",esc);setTimeout(function(){n.remove()},280)}'
            'function esc(e){if(e.key==="Escape")off()}document.addEventListener("keydown",esc);'
            'n.onclick=function(e){if(e.target===n)off()};n.querySelector(".x").onclick=off;n.querySelector(".lt").onclick=off;'
            'var g=n.querySelector(".go");if(location.pathname.slice(-' + str(len("l1/quiz.html")) + ')===' + repr("l1/quiz.html") + ')g.onclick=function(e){e.preventDefault();off()}}'
            'function start(){setTimeout(show,700)}'
            'function wait(){if(d.classList.contains("gated")){new MutationObserver(function(m,o){if(!d.classList.contains("gated")){o.disconnect();setTimeout(start,900)}})'
            '.observe(d,{attributes:true,attributeFilter:["class"]})}else start()}'
            'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",wait);else wait()})();</script>')

# shared at the very top of every page:
# - no browser translation offer (the site is already in both languages, and machine translation spoils the terms)
# - the other-language version as <link rel="alternate">, so the back-button language check below runs before the page is drawn
# - a soft fade between pages instead of a white flash (browsers that do not know it ignore it)
# - on Chrome: fetch a page as the finger touches its link, so it opens almost at once (others ignore it)
EARLY_LANG = ("<script>try{(function(){var n=performance.getEntriesByType('navigation')[0];if(!n||n.type!=='back_forward')return;"
              "var w=sessionStorage.getItem('wt.lang'),d=document.documentElement;if(!w||w===d.lang)return;"
              "var l=document.querySelector('link[rel=alternate][hreflang=\"'+w+'\"]');if(l){window.__langGo=1;d.classList.add('lgo');setTimeout(function(){d.classList.remove('lgo')},5000);window.__nav&&__nav.R(l.href);location.replace(l.href+location.hash)}})()}catch(e){}</script>")
# while a page hands over to its other-language twin: the site's own loading screen (logo and a moving gold line), never a blank page
LOADER = ('<style>html.lgo{background:#F5F4EF url(/media/logo.webp) 50% 44%/120px no-repeat fixed!important}html.lgo body{visibility:hidden}'
          '@media (prefers-color-scheme:dark){html.lgo{background:#0F1312 url(/media/logo.webp) 50% 44%/120px no-repeat fixed!important}}'
          'html.lgo::after{content:"";position:fixed;top:0;left:0;height:3px;width:35%;background:#174538;animation:lgoB 1.1s ease-in-out infinite}'
          '@media (prefers-color-scheme:dark){html.lgo::after{background:#7FAF94}}'
          '@keyframes lgoB{from{transform:translateX(-100%)}to{transform:translateX(300%)}}</style>')
# بعد الضغط على رابط لصفحة أخرى: خط ذهبي متحرك أعلى الشاشة فورًا، فيرى القارئ أن ضغطته وصلت حتى تظهر الصفحة.
# (أُلغي المزج بين الصفحتين: كان يُبقي الصفحة القديمة ثابتة حتى تجهز الجديدة ثم يمزج، فيبدو تأخيرًا بعد الضغط)
FADE = ('<style>html.ngo::before{content:"";position:fixed;z-index:2147483646;top:0;left:0;height:3px;width:40%;background:#C9A44F;'
        'box-shadow:0 0 8px rgba(201,164,79,.7);pointer-events:none;animation:ngoB 1s ease-in-out infinite}'
        '@keyframes ngoB{from{transform:translateX(-100%)}to{transform:translateX(260%)}}'
        '@media (prefers-reduced-motion:reduce){html::before,html::after{animation:none!important}}</style>'   # الخطّان (هذا وخط تبديل اللغة) يظهران ثابتين
        '<script>(function(){var d=document.documentElement;function go(){d.classList.add("ngo");setTimeout(function(){d.classList.remove("ngo")},8000)}window.__ngo=go;'
        'document.addEventListener("click",function(e){if(e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;'
        'var a=e.target.closest&&e.target.closest("a[href]");if(!a||a.target||a.hasAttribute("download"))return;var u;try{u=new URL(a.href,location.href)}catch(x){return}'
        'if(u.origin!==location.origin||(u.pathname===location.pathname&&u.search===location.search)||/\\.(pdf|mp4|mp3|jpe?g|png|webp|zip)$/i.test(u.pathname))return;'
        'setTimeout(function(){if(!e.defaultPrevented)go()},0)});addEventListener("pageshow",function(){d.classList.remove("ngo")})})()</script>')
# سجلّ التنقّل (src/nav_head.js): يُضمَّن في رأس كل صفحة قبل غيره، فلا تتراكم الأقسام الرئيسية في سجل الرجوع،
# وتعود روابط «رجوع» والمسار إلى الصفحة السابقة نفسها بدل إضافة نسخة جديدة منها
def _nav_js():
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nav_head.js'), encoding='utf-8').read()
    out = []
    for line in src.split('\n'):
        t = re.sub(r'\s{2,}// .*$', '', line).strip()
        if t and not t.startswith('//'): out.append(t)
    js = '\n'.join(out)
    assert '</' not in js
    return '<script>' + js + '</script>'
NAV = _nav_js()
SPEC = '<script type="speculationrules">{"prefetch":[{"where":{"href_matches":["/*.html","/*/","/"]},"eagerness":"moderate"}]}</script>'
_LANG_A = re.compile(r'<a class="lang"[^>]*>')
def early_tags(text):
    out = '<meta name="google" content="notranslate">' + NAV
    m = _LANG_A.search(text)
    if m:
        h, hl = re.search(r'\bhref="([^"]+)"', m.group(0)), re.search(r'\bhreflang="([^"]+)"', m.group(0))
        if h and hl: out += f'<link rel="alternate" hreflang="{hl.group(1)}" href="{h.group(1)}">' + LOADER + EARLY_LANG
    return out + FADE + SPEC

def w(path, text):
    if os.path.basename(path).startswith('_'):      # private page: written as is (no entry gate, analytics, popups or language switch)
        p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(text); return
    if path.endswith('.html') and '<head>' in text and 'name="google" content="notranslate"' not in text:
        tags = early_tags(text) if path != '404.html' else '<meta name="google" content="notranslate">' + FADE
        cs = re.search(r'<meta charset="[^"]+">', text)   # the charset must stay first in the head
        text = text.replace(cs.group(0), cs.group(0) + '\n' + tags, 1) if cs else text.replace('<head>', '<head>\n' + tags, 1)
        text = re.sub(r'<html(?![^>]*translate=)', '<html translate="no"', text, count=1)
    if path.endswith('.html'):
        if gate.START not in text and '</head>' in text:   # pages with their own template (slides, map)
            text = text.replace('</head>', gate.tags('tr' if path.startswith('tr/') else 'ar', '../' * path.count('/')) + '\n</head>', 1)
        text = gate.strip_if_free(path, text)
        if '</body>' in text and 'id="langSwap"' not in text:
            text = text.replace('</body>', LANG_SWAP + '\n</body>', 1)
        if NEWS_ON and '</body>' in text and 'site.css' in text and 'id="newsPop"' not in text and path != '404.html':
            lang = 'tr' if path.startswith('tr/') else 'ar'
            seen = bool(NEWS_PAGE) and path in (NEWS_PAGE, 'tr/' + NEWS_PAGE)
            text = text.replace('</body>', (NEWS_SEEN if seen else news_tag(lang, '../' * path.count('/')) + '\n' + feat_tag(lang, '../' * path.count('/')).replace('id="newsPop"', 'id="featPop"', 1)) + '\n</body>', 1)
        need = next((f for mark, f in NEEDS if mark in text), None)
        tag = rf'(<script src="[^"]*assets/{need}\.js")'; at = need and re.search(tag, text)
        if at:
            lang = 'tr' if path.startswith('tr/') else 'ar'
            text = text[:at.start()] + off_note(lang, home_of(lang, path.count('/'))) + '\n' + re.sub(tag, r'\1 onerror="mapOff()"', text[at.start():])
    if path.endswith('.html') and '</head>' in text and 'cloudflareinsights' not in text:
        text = text.replace('</head>', ANALYTICS + '\n</head>', 1)
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(text)

def build():
    # لا يُنشر فهرس بحث قديم: يتوقف البناء هنا، قبل مسح شيء، إن لم تطابق الأجزاء بياناتها ونواة البحث
    hadith_parts.require(os.path.join(ROOT, '..', 'hadith-finder', 'data'), f'{ROOT}/assets/hadith-core.js')
    # Clean the output, but keep docs/media: videos uploaded there directly are not in src/.
    os.makedirs(OUT, exist_ok=True)
    for name in os.listdir(OUT):
        # media: الفيديوهات تُرفع إلى docs/media مباشرة، فلا يحذفها البناء.
        # بيانات الموسوعة الحديثية مصدرها hadith-finder/data (تُولَّد بـ hadith-finder/tools/build_data.py)،
        # وتُنسخ إلى المخرجات أدناه من جديد في كل بناء.
        if name == 'media': continue
        p = os.path.join(OUT, name)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    shutil.copytree(f'{ROOT}/assets', f'{OUT}/assets')
    shutil.copytree(os.path.join(ROOT, '..', 'hadith-finder', 'data'), f'{OUT}/hadith',   # بيانات الباحث الحديثي
                    ignore=None if HADITH_OLD else shutil.ignore_patterns('hadith-*.json'))
    if not HADITH_OLD:
        for f in ('hadith-engine.js', 'hadith-worker.js'): os.remove(f'{OUT}/assets/{f}')
    shutil.copy(f'{DECKS}/ar1/deck.css', f'{OUT}/assets/deck-ar.css')
    shutil.copy(f'{DECKS}/tr1/deck.css', f'{OUT}/assets/deck-tr.css')
    # Personal welcome files (media/w) are never published: skip them, remove any left in docs/media,
    # and stop the build if any personal file is still there.
    shutil.copytree(f'{ROOT}/media', f'{OUT}/media', dirs_exist_ok=True,
                    ignore=lambda d, names: ['w'] if os.path.abspath(d) == os.path.abspath(f'{ROOT}/media') else [])
    shutil.rmtree(f'{OUT}/media/w', ignore_errors=True)
    leaked = [os.path.join(dp, f) for dp, _, fs in os.walk(f'{OUT}/media') for f in fs if f.endswith('.bin')]
    if leaked: raise SystemExit('Personal welcome files must not be published: ' + ', '.join(leaked[:5]))
    # الفحص الشامل يجري في آخر البناء، بعد كتابة كل الملفات (tools/check_private.py)
    # الصفحات لا تطلب هذين الملفين الآن (لكل درس ملفه map.js)؛ يبقيان لصفحة قديمة محفوظة في هاتف طالب تطلبهما، ويجوز حذفهما بعد ثلاثة أشهر من نشر هذا التغيير
    w('data.js', lesson_data.source('ar')); w('tr/data_tr.js', lesson_data.source('tr'))
    for lang, pre in (('ar', ''), ('tr', 'tr/')):
        w(pre + 'map.html', page_map(lang))
        for n, js in map_files(lang)[0].items(): w(f'{pre}{lesson_data.slug(n)}/map.js', js)
    w('index.html', page_library('ar')); w('tr/index.html', page_library('tr'))
    for X in SERIES:
        if X['status'] == 'live': w(X['page'], page_series('ar', X)); w('tr/' + X['page'], page_series('tr', X))
    w('tasks.html', page_tasks('ar')); w('tr/tasks.html', page_tasks('tr'))
    w('hadith.html', page_hadith('ar')); w('tr/hadith.html', page_hadith('tr'))
    w('_test.html', page_test())
    w('privacy.html', page_privacy('ar')); w('tr/privacy.html', page_privacy('tr'))
    w('credits.html', page_credits('ar')); w('tr/credits.html', page_credits('tr'))
    w('cards.html', page_cards('ar')); w('tr/cards.html', page_cards('tr'))
    w('quiz-all.html', page_quiz_all('ar')); w('tr/quiz-all.html', page_quiz_all('tr'))
    shutil.copy(f'{ROOT}/tasks.json', f'{OUT}/tasks.json')
    # تواريخ أيام الواجب وحدها، لخدمة التذكير (remind/worker.js): تبقى عامة حين تصير الدروس خلف حسابات الطلاب
    w('task-dates.json', json.dumps(sorted({d['date'] for k in TASKS.get('weeks', []) for d in k.get('days', [])})))
    for L in ALL_LIVE:
        n, sl = L['n'], L['slug']
        for lang, pre in (('ar', ''), ('tr', 'tr/')):
            w(f'{pre}{sl}/index.html', page_hub(lang, L))
            w(f'{pre}{sl}/slides.html', page_slides(lang, L))
            w(f'{pre}{sl}/qa.html', page_qa(lang, L))
            w(f'{pre}{sl}/quiz.html', page_quiz(lang, L))
            if (n, lang) in SUM: w(f'{pre}{sl}/summary.html', page_summary(lang, L))
            w(f'{pre}{sl}/text.html', page_text(lang, L))
            if n in SHARH: w(f'{pre}{sl}/sharh.html', page_sharh(lang, L))
    w('404.html', page_404())
    write_weeks()
    # what the home-page search looks in; saved for offline use like the rest of the site
    w('search.json', json.dumps(search_index('ar'), ensure_ascii=False))
    w('tr/search.json', json.dumps(search_index('tr'), ensure_ascii=False))
    write_app_files()
    w('.nojekyll', '')
    # custom domain for GitHub Pages, and files for search engines
    w('CNAME', 'tevhidim.com\n')
    # تطبيق Google Play: بعد إنشاء مفتاح التوقيع (الدليل في guide/android-play.md) توضع البصمتان في PLAY_SHA256
    # فيُنشر الملف الذي يثبت أن التطبيق لهذا الموقع، ويفتح التطبيق بلا شريط متصفح
    if PLAY_SHA256:
        if any(not re.fullmatch('[0-9A-F]{2}(:[0-9A-F]{2}){31}', f) for f in PLAY_SHA256): raise SystemExit('PLAY_SHA256: كل بصمة ٣٢ زوجًا من الأرقام والحروف الكبيرة بينها نقطتان، والبصمات بين قوسين () تفصلها فاصلة.')
        w('.well-known/assetlinks.json', json.dumps([{'relation': ['delegate_permission/common.handle_all_urls'], 'target': {
          'namespace': 'android_app', 'package_name': 'com.tevhidim.app', 'sha256_cert_fingerprints': list(PLAY_SHA256)}}]) + '\n')
    pages = sorted(os.path.relpath(os.path.join(dp, f), OUT).replace(os.sep, '/') for dp, dn, fn in os.walk(OUT) for f in fn if f.endswith('.html') and f not in ('404.html',) and not f.startswith('_'))
    urls = ''.join(f'  <url><loc>{SITE}{p[:-10] if p.endswith("index.html") else p}</loc></url>\n' for p in pages)
    w('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    w('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
    # حاجز أمني: لا بيان شخصي ولا سرّ في المخرجات المنشورة ولا في المتتبَّع
    if check_private.run() != 0:
        raise SystemExit('البناء أُوقف: راجع ما طبعه الحاجز الأمني أعلاه.')
    print('built', OUT)

if __name__ == '__main__':
    build()
