#!/usr/bin/env python3
"""يولّد نسخة اصطناعية مكبَّرة من الموقع لقياس أدائه حين يكبر المحتوى.

    python3 tests/scale/make_site.py --factor 10 --out /tmp/x10            # نحو 100 درس
    python3 tests/scale/make_site.py --factor 1 --weeks 52 --out /tmp/y    # الموقع الحقيقي مع سنة من الواجبات
    python3 tests/scale/make_site.py --factor 10 --repo /tmp/old --out /tmp/o   # من نسخة أخرى للمستودع (قياس «قبل» و«بعد»)

ما يفعله: ينسخ src/ إلى مجلد مؤقت، ويضيف إليه دروسًا وسلاسل وأسئلة وخرائط وشرائح وواجبات **من كلمات مصنوعة لا معنى لها**
بأحجام الدروس الحقيقية نفسها، ثم يشغّل build.py الحقيقي (بلا تعديل) على هذه النسخة. الناتج:
    DIR/site   الموقع المبني      DIR/src   نسخة المصدر المكبَّرة      DIR/site.json   ما وُلِّد

لا يكتب داخل المستودع أبدًا (لا docs/ ولا src/)، ولا يكتب فوق مجلد لم يصنعه هو.
المعامل 1 هو الموقع الحقيقي نفسه بلا أي إضافة. والناتج ثابت: المدخلات نفسها تعطي الملفات نفسها.
"""
import argparse, copy, datetime, json, os, re, shutil, sys, time, zlib

REPO = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
MARK = '.synthetic-site'          # يوضع في كل مجلد يصنعه هذا البرنامج، فلا يُكتب إلا فوق مجلد يحمله
PER_SERIES = 30                   # دروس السلسلة الاصطناعية الواحدة (أبواب الكتب الحقيقية بين 20 و70)


# ------------------------------------------------------------------ أين يجوز أن نكتب
def check_out(out, *repos):
    """المسار الحقيقي للمجلد إن جازت الكتابة فيه، وإلا خرج البرنامج بسبب واضح"""
    out = os.path.realpath(out)
    inside = lambda a, b: a == b or a.startswith(b.rstrip(os.sep) + os.sep)
    for r in (REPO, *map(os.path.realpath, repos)):
        if inside(out, r) or inside(r, out):
            raise SystemExit(f'مرفوض: المجلد {out} داخل المستودع (أو يحويه). المحتوى الاصطناعي لا يدخل docs/ ولا src/ أبدًا.')
    if os.path.exists(out):
        if not os.path.isdir(out): raise SystemExit(f'مرفوض: {out} ليس مجلدًا.')
        if os.listdir(out) and not os.path.exists(os.path.join(out, MARK)):
            raise SystemExit(f'مرفوض: المجلد {out} غير فارغ ولم يصنعه هذا البرنامج.')
    return out


# ------------------------------------------------------------------ كلمات مصنوعة بأطوال الكلمات الحقيقية
AR_L = 'بتثجحخدذرزسشصضطظعغفقكلمنهويا'
TR_V, TR_C = 'aeıioöuü', 'bcçdfgğhjklmnprsştvyz'
HAR = 'ً-ْٰـ'
WORD_AR = re.compile(f'[ء-غف-يٱ][ء-غف-يٱ{HAR}]*')
WORD_TR = re.compile(r"[A-Za-zÇĞİÖŞÜçğıöşüÂÎÛâîûÊêĀāĪīŪūḤḥṢṣṬṭ]+")
SKIP = re.compile(r'(<[^>]*>|&[#A-Za-z0-9]+;)')          # وسوم HTML ورموزها تبقى كما هي
KEEP_AR = {'من', 'في', 'على', 'إلى', 'عن', 'لا', 'ما', 'أن', 'أو', 'ثم', 'هو', 'هي', 'كل', 'هذا', 'ذلك', 'التي', 'الذي', 'مع', 'بعد', 'قبل', 'بين'}
KEEP_TR = {'ve', 'bir', 'bu', 'ile', 'de', 'da', 'için', 'olan', 'gibi', 'her', 'ne', 'o', 'şu', 'ya', 'en', 'çok', 'sonra', 'önce'}


class Fake:
    """يبدّل كل كلمة بكلمة مصنوعة من طولها. الكلمة الشائعة لها بديل واحد في كل الدروس،
    والنادرة لها بديل مختلف في كل درس (فتبقى نسبة التكرار بين الدروس قريبة من الواقع)."""

    def __init__(self, common, keep):
        self.common, self.keep = common, keep      # keep: كلمات يبقيها القاموس التفاعلي ليظل عدد الكلمات المعلَّمة واقعيًا
        self.memo, self.salt = {}, ''

    def lesson(self, salt):
        self.memo, self.salt = {}, salt; return self

    @staticmethod
    def _rng(key):
        x = zlib.crc32(key.encode()) or 1
        while True:
            x = (x * 1103515245 + 12345) & 0x7fffffff
            yield x >> 8

    def word(self, m):
        w = m.group(0); r = self.memo.get(w)
        if r is None:
            low = re.sub(f'[{HAR}]', '', w).lower() if w[0] > '\u0600' else w.lower()
            if low in KEEP_AR or low in KEEP_TR or w in self.keep: r = w
            else:
                g = self._rng(low if low in self.common else low + self.salt)
                out = []
                for ch in w:
                    if '\u0621' <= ch <= '\u064a' and ch != '\u0640' or ch == '\u0671': out.append(AR_L[next(g) % len(AR_L)])
                    elif ch > '\u0600': out.append(ch)                                     # التشكيل يبقى فوق الحرف المصنوع
                    else:
                        c = (TR_V if ch.lower() in 'aeıioöuüâîûêāīūi̇' or ch in 'İI' else TR_C)
                        x = c[next(g) % len(c)]
                        out.append((x.upper() if x not in 'iı' else 'Ü') if ch.isupper() else x)
                r = ''.join(out)
            self.memo[w] = r
        return r

    def text(self, s):
        """نص أو HTML أو Markdown: الكلمات وحدها تتبدّل، وعلامتا المصحف تصيران قوسين عاديين (فلا يوسم كلام مصنوع بأنه آية)"""
        out = []
        for k, part in enumerate(SKIP.split(s)):
            if k % 2: out.append(part); continue
            part = part.replace('﴿', '«').replace('﴾', '»').replace('ﷺ', '')
            out.append(WORD_TR.sub(self.word, WORD_AR.sub(self.word, part)))
        return ''.join(out)

    def walk(self, x, skip=()):
        if isinstance(x, str): return self.text(x)
        if isinstance(x, (list, tuple)): return type(x)(self.walk(v, skip) for v in x)
        if isinstance(x, dict): return {k: (v if k in skip else self.walk(v, skip)) for k, v in x.items()}
        return x


def read(p):
    with open(p, encoding='utf-8') as f: return f.read()

def put(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: f.write(s)

def jpg_copy(src, dst, note):
    """نسخة من صورة حقيقية بتعليق مختلف: الحجم نفسه، والبصمة مختلفة كأنها صورة جديدة"""
    b = open(src, 'rb').read(); c = note.encode()
    assert b[:2] == b'\xff\xd8', src
    with open(dst, 'wb') as f: f.write(b[:2] + b'\xff\xfe' + (len(c) + 2).to_bytes(2, 'big') + c + b[2:])


# ------------------------------------------------------------------ الدروس الاصطناعية
def common_words(src):
    """الكلمات التي ترد في أربعة دروس حقيقية فأكثر"""
    seen = {}
    for f in sorted(os.listdir(f'{src}/content')):
        if not f.endswith('.md'): continue
        t = SKIP.sub(' ', read(f'{src}/content/{f}'))
        ws = {re.sub(f'[{HAR}]', '', w).lower() for w in WORD_AR.findall(t)} | {w.lower() for w in WORD_TR.findall(t)}
        for w in ws: seen[w] = seen.get(w, 0) + 1
    return {w for w, n in seen.items() if n >= 4}

def gloss_words(B, src):
    """كلمات معاني المفردات (sozluk.py) كما ترد في النصوص: تبقى كما هي وحدها، ليبقى عدد الكلمات القابلة للضغط واقعيًا"""
    keep, words = set(), set()
    for f in sorted(os.listdir(f'{src}/content')):
        if f.endswith('.md'):
            t = SKIP.sub(' ', read(f'{src}/content/{f}')); words |= set(WORD_AR.findall(t)) | set(WORD_TR.findall(t))
    for w in words:
        if w[0] > '\u0600':
            if any(rx.search(w) for rx, _k, only in B._GL_AR if not only): keep.add(w)
        elif B._GL_TR.search(w): keep.add(w)
    return keep

def map_parts(text):
    """من data.js: كائن كل درس من دروس الفقه وأسئلته (مكتوبان بصيغة JSON)"""
    out = {}
    for m in re.finditer(r'^window\.(FIQH\d+)(\.quiz)? = ([\[{].*?^[\]}]);$', text, re.S | re.M):
        out.setdefault(m.group(1), {})['quiz' if m.group(2) else 'map'] = json.loads(m.group(3))
    return out

def add_lessons(B, src, extra, fake):
    """يضيف extra درسًا منشورًا موزّعة على سلاسل جديدة، بكل أدواتها، بالعربية والتركية"""
    from docqa_tr import DOCQA_TR
    from summaries import SUM
    T = [L for L in B.FIQH if L['live']]                       # قوالب الأحجام: دروس الفقه السبعة
    maps = {lang: read(f'{src}/maps/{f}') for lang, f in (('ar', 'data.js'), ('tr', 'data_tr.js'))}
    parts = {lang: map_parts(t) for lang, t in maps.items()}
    defs, names = {'ar': [], 'tr': []}, []
    n0 = max(L['n'] for L in B.ALL_LIVE)
    prep = [x for x in B.SERIES if x['status'] == 'live']
    LCOV, COVERS = B.LCOV, B.COVERS
    made = 0; si = 0
    while made < extra:
        si += 1; cnt = min(PER_SERIES, extra - made); sk = f'syn{si}'; ck = f'syn{si}'
        LS = []
        fake.lesson(f's{si}')
        for k in range(1, cnt + 1):
            made += 1; n = n0 + made; t = T[(made - 1) % len(T)]; tn = t['n']; slug = f'f{n - 100}'
            fake.lesson(f'n{n}')
            L = dict(n=n, num=k, slug=slug, doc=f'syn{n}', sk=sk, live=True,
                     ar=f'درس اصطناعي {n}: ' + fake.text(t['ar']), tr=f'Yapay ders {n}: ' + fake.text(t['tr']),
                     descAr=fake.text(t['descAr']), descTr=fake.text(t['descTr']), verse=fake.text(t['verse']), ref=fake.text(t['ref']),
                     verseTr=fake.text(t['verseTr']), video='', videoTr='', poster='', posterTr='', deckAr=f'syn{n}ar', deckTr=f'syn{n}tr')
            LS.append(L)
            var = f'SYN{n}'; names.append(var); B._MAP_DOCS[var] = L['doc']
            for lang, dk in (('ar', 'deckAr'), ('tr', 'deckTr')):
                put(f'{src}/content/{L["doc"]}-{lang}.md', fake.text(read(f'{src}/content/{t["doc"]}-{lang}.md')))
                d0, d1 = f'{src}/decks/{t[dk]}', f'{src}/decks/{L[dk]}'
                put(f'{d1}/deck.json', read(f'{d0}/deck.json'))
                for f in os.listdir(f'{d0}/slides'): put(f'{d1}/slides/{f}', fake.text(read(f'{d0}/slides/{f}')))
                p = parts[lang][f'FIQH{t["num"]}']
                o = fake.walk(p['map'], skip=('id', 'home', 'series', 'n'))
                o.update(n=n, series=sk, home=f'syn-{si}.html')
                defs[lang].append(f'\nwindow.{var} = {json.dumps(o, ensure_ascii=False, indent=2)};\nwindow.{var}.ui = window.LESSON.ui;\n'
                                  f'window.{var}.quiz = {json.dumps(fake.walk(p["quiz"]), ensure_ascii=False, indent=2)};\n')
                SUM[(n, lang)] = fake.walk(copy.deepcopy(SUM[(tn, lang)]))
                g = copy.deepcopy(LCOV[lang][str(tn)]); g['img'] = f'c-{n}'
                g['lines'] = [dict(l, t=fake.text(l['t'])) for l in g['lines']]; LCOV[lang][str(n)] = g
            B.DOCQA[n] = [(fake.text(q), fake.text(a), tf) for q, a, tf in B.DOCQA[tn]]
            DOCQA_TR[n] = [(fake.text(q), fake.text(a), tf) for q, a, tf in DOCQA_TR[tn]]
            jpg_copy(f'{src}/assets/lessons/c-{tn}.jpg', f'{src}/assets/lessons/c-{n}.jpg', f'synthetic {n}')
        name = dict(ar=f'سلسلة اصطناعية {si}', tr=f'Yapay seri {si}')
        B.SECT[sk] = {lang: dict(B.SECT['tahara'][lang], points=[L[lang] for L in LS], ord=[str(k + 1) for k in range(cnt)], short=name[lang]) for lang in ('ar', 'tr')}
        x0 = prep[si % len(prep)]
        B.SERIES.append(dict(slug=f'syn-{si}', cat=B.CATS[si % len(B.CATS)][0], status='live', page=f'syn-{si}.html', ar=name['ar'], tr=name['tr'],
                             byAr='محتوى مصنوع للقياس', byTr='Ölçüm için yapay içerik',
                             sections=[dict(key=sk, ar=f'قسم اصطناعي {si}', tr=f'Yapay bölüm {si}', lessons=LS)]))
        k0 = B.COVKEY[x0['slug']]; B.COVKEY[f'syn-{si}'] = ck
        for lang in ('ar', 'tr'): COVERS[lang][ck] = COVERS[lang][k0]
        jpg_copy(f'{src}/assets/home/cov-{k0}.jpg', f'{src}/assets/home/cov-{ck}.jpg', f'synthetic series {si}')
        B.FIQH_LIVE.extend(LS); B.ALL_LIVE.extend(LS)
    for lang, f in (('ar', 'data.js'), ('tr', 'data_tr.js')):
        head, last = maps[lang].rsplit('window.LESSONS = [', 1)
        put(f'{src}/maps/{f}', head + ''.join(defs[lang]) + 'window.LESSONS = [' + last.replace('];', ''.join(f', window.{v}' for v in names) + '];'))
    return si


# ------------------------------------------------------------------ أسابيع الواجبات
def add_weeks(src, weeks, fake):
    """يجعل ملف الواجبات weeks أسبوعًا: الأسابيع الحقيقية آخرها كما هي، وقبلها أسابيع مصنوعة بحجم أكبر أسبوع حقيقي"""
    p = f'{src}/tasks.json'; T = json.loads(read(p)); real = [w for w in T['weeks'] if w.get('days')]
    big = max(real, key=lambda w: len(json.dumps(w, ensure_ascii=False)))
    first = min(d['date'] for w in real for d in w['days'])
    add = []
    for k in range(1, weeks - len(real) + 1):
        fake.lesson(f'w{k}')
        w = fake.walk(copy.deepcopy(big), skip=('date', 'href', 'track'))
        start = datetime.date.fromisoformat(first) - datetime.timedelta(days=7 * k)
        for i, d in enumerate(w['days']): d['date'] = (start + datetime.timedelta(days=i)).isoformat()
        w['title'] = dict(ar=f'أسبوع اصطناعي {k}', tr=f'Yapay hafta {k}')
        add.append(w)
    T['weeks'] = add[::-1] + T['weeks']
    put(p, json.dumps(T, ensure_ascii=False, indent=1))
    return len(T['weeks'])


def make(out, factor=1, weeks=0, media=True, quiet=False, repo=REPO):
    """يبني الموقع في out/site ويرجع ملخص ما وُلِّد"""
    out = check_out(out, repo); t0 = time.time()
    os.makedirs(out, exist_ok=True); open(os.path.join(out, MARK), 'w').close()
    src, site = f'{out}/src', f'{out}/site'
    for p in (src, site, f'{out}/hadith-finder'): shutil.rmtree(p, ignore_errors=True)
    shutil.copytree(f'{repo}/src', src, ignore=shutil.ignore_patterns('__pycache__', 'w', 'voice-exam', 'worker', 'server'))
    shutil.copytree(f'{repo}/hadith-finder/data', f'{out}/hadith-finder/data')
    if media and os.path.isdir(f'{repo}/docs/media'):        # الفيديوهات تُرفع إلى docs/media مباشرة وليست في src/
        shutil.copytree(f'{repo}/docs/media', f'{site}/media', ignore=shutil.ignore_patterns('w'))
    # نستورد build.py من النسخة لا من المستودع، فلا يُكتب شيء خارج out
    sys.argv = ['build.py', site]; sys.path.insert(0, src); sys.dont_write_bytecode = True
    if factor > 1 or weeks:
        weeks0 = len(json.loads(read(f'{src}/tasks.json'))['weeks'])
        if weeks > weeks0:
            add_weeks(src, weeks, Fake(common_words(src), set()))
    import build as B
    assert os.path.realpath(B.ROOT) == os.path.realpath(src) and os.path.realpath(B.OUT) == os.path.realpath(site)
    real = len(B.ALL_LIVE); series = 0
    if factor > 1:
        series = add_lessons(B, src, real * (factor - 1), Fake(common_words(src), gloss_words(B, src)))
    B.build()
    info = dict(factor=factor, lessons=len(B.ALL_LIVE), realLessons=real, syntheticSeries=series,
                weeks=len(json.loads(read(f'{src}/tasks.json'))['weeks']), seconds=round(time.time() - t0, 1))
    put(f'{out}/site.json', json.dumps(info, ensure_ascii=False, indent=1) + '\n')
    if not quiet: print(json.dumps(info, ensure_ascii=False))
    return info


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--factor', type=int, default=1, help='1 = الموقع الحقيقي، 10 = نحو 100 درس، 100 = نحو 1000 درس')
    ap.add_argument('--weeks', type=int, default=0, help='عدد أسابيع الواجبات في الملف (52 = سنة، 104 = سنتان)')
    ap.add_argument('--out', required=True, help='مجلد خارج المستودع')
    ap.add_argument('--repo', default=REPO, help='نسخة أخرى من المستودع يؤخذ منها src/ (للقراءة فقط)')
    ap.add_argument('--no-media', action='store_true', help='بلا نسخ الفيديوهات من docs/media')
    a = ap.parse_args()
    if a.factor < 1: raise SystemExit('المعامل 1 فأكثر.')
    make(a.out, a.factor, a.weeks, media=not a.no_media, repo=a.repo)
