// صفحة الباحث الحديثي: البحث الداخلي في موسوعة الأحاديث المترجمة (HadeethEnc.com).
// النواة والمحرك ملفان مستقلان (hadith-core.js و hadith-engine.js) يعملان داخل Web Worker،
// والنصوص تُعرض كما وردت في المصدر بلا تعديل. الحكم على الحديث يُنقل كما هو، ولا يُخلط بنتيجة البحث.
(function () {
  "use strict";
  var app = document.getElementById('hadApp');
  if (!app) return;
  var base = app.getAttribute('data-base') || '';
  var lang = document.documentElement.lang === 'tr' ? 'tr' : 'ar';
  var C = window.HadithCore;

  var S = {
    ar: {
      loading: 'جارٍ تحميل الفهرس…',
      ready: 'اكتب كلمتين أو أكثر من الحديث (يكفي جزء من العبارة).',
      tooShort: 'اكتب كلمة أو كلمتين على الأقل.',
      loadingOther: 'جارٍ تحميل بيانات اللغة الأخرى…',
      fail: 'تعذّر تحميل بيانات الباحث. هذا لا يعني أن الحديث غير موجود. تحقّق من الاتصال وأعد المحاولة.',
      retry: 'إعادة المحاولة',
      rh: 'نتائج البحث',
      found: function (n, shown) { return n + ' نتيجة' + (n > shown ? ' (يظهر ' + shown + ')' : ''); },
      cut: function (n) { return 'استعملنا أول ' + n + ' كلمة من عبارتك فقط. اكتب جزءًا أقصر من الحديث للحصول على نتائج أدق.'; },
      w1_title: 'الكلمة في عنوان الحديث', w1_text: 'الكلمة في نص الحديث', w1_explanation: 'الكلمة وردت في الشرح فقط',
      w_title: 'العبارة في عنوان الحديث', w_text: 'العبارة في نص الحديث', w_explanation: 'وردت في شرح هذا الحديث فقط',
      w_scatter: 'الكلمات متفرقة وليست عبارة متتالية، فتحقّق قبل الاعتماد عليه',
      partial: function (m, o) { return 'تطابق ' + m + ' من ' + o + ' كلمات فقط، وليست العبارة كاملة؛ تحقّق من النص قبل الاعتماد عليه'; },
      partialHead: 'لم نجد العبارة كاملة. هذه أحاديث تطابق أغلب كلماتك:',
      explHead: 'وردت كلماتك في شرح أحاديث أخرى',
      explSub: 'هذه ليست نص الحديث نفسه، ولا نعرض درجتها هنا. لا تعتمد عليها دليلًا على وجود الحديث.',
      grade: 'الدرجة', takhrij: 'التخريج', expl: 'الشرح', benefits: 'الفوائد', wm: 'معاني الكلمات',
      more: 'عرض المزيد', openSrc: 'افتح الحديث في المصدر',
      loadingMore: 'جارٍ التحميل…', failMore: 'تعذّر تحميل هذا القسم. أعد المحاولة.',
      noneHere: 'لا يوجد هذا القسم لهذا الحديث في المصدر.',
      emptyT: 'لم نجد حديثًا بهذه الكلمات في هذه المجموعة.',
      emptyP: 'قد يكون اللفظ مختلفًا؛ جرّب كلمات أقل، أو كلمات من أول الحديث. وعدم وجوده هنا لا يعني أنه غير صحيح.',
      dorarP: 'ابحث عن عبارتك في الموسوعة الحديثية الأوسع، في تبويب جديد:',
      dorarBtn: 'ابحث في الدرر السنية',
      dorarNoAr: 'البحث الموسَّع يجري في النص العربي.',
      scopeTr: '',
      notr: 'هذا الحديث لا ترجمة تركية له بعد؛ يظهر بالعربية.',
      otherLang: 'بحثتَ بكلمات عربية، فالنتائج من النص العربي.',
      wmNote: 'معاني الكلمات في المصدر بالعربية فقط.',
    },
    tr: {
      loading: 'Dizin yükleniyor…',
      ready: 'Hadisten iki kelime veya daha fazlasını yazın (ifadenin bir kısmı yeterli).',
      tooShort: 'En az bir iki kelime yazın.',
      loadingOther: 'Diğer dilin verisi yükleniyor…',
      fail: 'Arayıcı verisi yüklenemedi. Bu, hadisin bulunmadığı anlamına gelmez. Bağlantınızı kontrol edip yeniden deneyin.',
      retry: 'Yeniden dene',
      rh: 'Arama sonuçları',
      found: function (n, shown) { return n + ' sonuç' + (n > shown ? ' (' + shown + ' gösteriliyor)' : ''); },
      cut: function (n) { return 'İfadenizin yalnızca ilk ' + n + ' kelimesi kullanıldı. Daha kısa bir bölüm yazarsanız sonuçlar daha isabetli olur.'; },
      w1_title: 'Kelime hadisin başlığında geçiyor', w1_text: 'Kelime hadis metninde geçiyor', w1_explanation: 'Kelime yalnızca şerhte geçiyor',
      w_title: 'İfade hadisin başlığında geçiyor', w_text: 'İfade hadis metninde geçiyor', w_explanation: 'Yalnızca bu hadisin şerhinde geçiyor',
      w_scatter: 'Kelimeler ardışık bir ifade değil, dağınık geçiyor; güvenmeden önce kontrol edin',
      partial: function (m, o) { return o + ' kelimenin yalnızca ' + m + ' tanesi eşleşti; ifadenin tamamı değil. Güvenmeden önce metni kontrol edin'; },
      partialHead: 'İfadenin tamamı bulunamadı. Kelimelerinizin çoğuyla eşleşen hadisler:',
      explHead: 'Kelimeleriniz başka hadislerin şerhinde geçiyor',
      explSub: 'Bunlar hadisin kendi metni değildir; dereceleri burada gösterilmez. Hadisin var olduğuna delil sayılmaz.',
      grade: 'Derece', takhrij: 'Tahric', expl: 'Açıklama', benefits: 'Çıkarımlar', wm: 'Kelime anlamları',
      more: 'Daha fazla göster', openSrc: 'Hadisi kaynağında aç',
      loadingMore: 'Yükleniyor…', failMore: 'Bu bölüm yüklenemedi. Yeniden deneyin.',
      noneHere: 'Bu hadis için bu bölüm kaynakta yok.',
      emptyT: 'Bu koleksiyonda bu kelimelerle bir hadis bulamadık.',
      emptyP: 'Lafız farklı olabilir; daha az kelime veya hadisin başından kelimeler deneyin. Burada bulunmaması sahih olmadığı anlamına gelmez.',
      dorarP: 'İfadeni daha geniş olan Hadis Ansiklopedisi\'nde, yeni bir sekmede ara:',
      dorarBtn: 'Dorar es-Seniyye\'de ara',
      dorarNoAr: 'Genişletilmiş arama Arapça metinde yapılır.',
      scopeTr: 'Türkçe arama yalnızca Türkçe çevirisi olan hadisleri kapsar (%N%). Diğerlerini bulmak için Arapça kelimelerle de deneyin.',
      notr: 'Bu hadisin Türkçe çevirisi henüz yok; Arapça gösteriliyor.',
      otherLang: 'Arapça kelimelerle aradınız; sonuçlar Arapça metinden geliyor.',
      wmNote: 'Kelime anlamları kaynakta yalnızca Arapçadır.',
    }
  };
  var s = S[lang];

  var out = document.getElementById('hadOut'), status = document.getElementById('hadStatus');
  var q = document.getElementById('hadQ'), form = document.getElementById('hadForm');
  var dq = document.getElementById('dorarQ');
  var meta = null, last = null, PAGE = 20, runSeq = 0, loaded = { ar: false, tr: false };

  // ------------------------------------------------ المحرك (Worker أو الخيط نفسه)
  var worker = null, mainEng = null, seq = 0, pending = new Map();
  function onMsg(m) { var p = pending.get(m.id); if (!p) return; pending.delete(m.id); if (m.ok) p.res(m.result); else p.rej(new Error(m.error)); }
  function startEngine(useWorker) {
    if (useWorker) {
      worker = new Worker(base + 'assets/hadith-worker.js');
      worker.onmessage = function (e) { onMsg(e.data); };
      worker.onerror = function () { pending.forEach(function (p) { p.rej(new Error('worker')); }); pending.clear(); };
    } else {
      if (worker) { worker.terminate(); worker = null; }
      mainEng = window.makeEngine(C, function (m) { Promise.resolve().then(function () { onMsg(m); }); });
    }
  }
  function call(cmd, payload) {
    return new Promise(function (res, rej) {
      var id = ++seq, m = { id: id, cmd: cmd }, k;
      for (k in payload) m[k] = payload[k];
      pending.set(id, { res: res, rej: rej });
      if (worker) worker.postMessage(m); else mainEng.handle(m);
    });
  }

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function say(t) { status.textContent = t; status.hidden = !t; }

  // صنف الدرجة يُشتقّ من نص الدرجة المنقول نفسه؛ وما لا نتعرّف عليه يبقى محايدًا بلا اجتهاد
  function gcls(g, l) {
    g = String(g || '');
    if (g.length > 60 || g.indexOf('\n') >= 0) return 'g-n';
    var a, h;
    if (l === 'tr') { a = /sah[iî]h/i.test(g); h = /hasen|hasan/i.test(g); }
    else { a = /صحيح|صحيحان|صحيحة/.test(g); h = /حسن/.test(g); }
    return a && !h ? 'g-ok' : h && !a ? 'g-warn' : 'g-n';
  }
  // تظليل الكلمات المطابقة: عقد نصية و<mark> فقط، ولا HTML من البيانات
  function hl(e, text, matcher) {
    text = String(text);
    if (!matcher) { e.textContent = text; return e; }
    var parts = text.split(/(\s+)/), buf = '', i, p, m;
    for (i = 0; i < parts.length; i++) {
      p = parts[i];
      if (p && !/^\s+$/.test(p) && matcher(p)) {
        if (buf) { e.appendChild(document.createTextNode(buf)); buf = ''; }
        m = document.createElement('mark'); m.textContent = p; e.appendChild(m);
      } else buf += p;
    }
    if (buf) e.appendChild(document.createTextNode(buf));
    return e;
  }
  function safeLink(d, l) {
    if (d.link && new RegExp('^https://hadeethenc\\.com/' + l + '/browse/hadith/[0-9]{1,7}$').test(d.link)) return d.link;
    return /^[0-9]{1,7}$/.test(d.id) ? 'https://hadeethenc.com/' + l + '/browse/hadith/' + d.id : null;
  }
  function lines(v) {
    return String(v || '').split(/\r?\n/).map(function (x) { return x.trim(); })
      .filter(function (x) { return x && /[\p{L}\p{N}]/u.test(x); });
  }

  // قسم يُفتح فيُحمَّل (الفوائد / معاني الكلمات): لا يُطلب الملف إلا عند أول فتح
  function lazySection(id, dlang, field, label, note) {
    var dt = document.createElement('details'), done = false;
    dt.appendChild(el('summary', '', label));
    var body = el('div', 'hadsec'); dt.appendChild(body);
    dt.addEventListener('toggle', function () {
      if (!dt.open || done) return;
      done = true; body.textContent = ''; body.appendChild(el('p', 'hint', s.loadingMore));
      call('more', { lang: dlang, ids: [id] }).then(function (r) {
        var row = r.rows && r.rows[0] && r.rows[0].more, ls = row ? lines(row[field]) : [];
        body.textContent = '';
        if (!ls.length) { body.appendChild(el('p', 'hint', s.noneHere)); return; }
        var ul = el('ul', 'hadlist');
        ls.forEach(function (x) { ul.appendChild(el('li', '', x)); });
        if (dlang === 'ar' && lang === 'tr') { ul.setAttribute('lang', 'ar'); ul.setAttribute('dir', 'rtl'); }
        body.appendChild(ul);
        if (note) body.appendChild(el('p', 'hint', note));
      }).catch(function () {
        body.textContent = ''; body.appendChild(el('p', 'hint', s.failMore)); done = false;
      });
    });
    return dt;
  }
  // لا يُركَّب القسم إلا إن كان في البيان ما يدل على وجود هذا الحقل في هذه اللغة
  function hasField(dlang, field) {
    var e = meta && meta[dlang], n = e && e.more_non_empty && e.more_non_empty[field];
    return !!n;
  }

  // e = {id, ar, tr}؛ weak = وردت الكلمات في الشرح فقط: لا درجة ولا متن، ويُفتح الشرح
  function card(e, hit, weak, n) {
    var ar = e.ar, tr = e.tr, useTr = lang === 'tr' && !!tr, main = useTr ? tr : (ar || tr);
    if (!main) return null;
    var dlang = useTr ? 'tr' : 'ar';
    var gc = gcls(main.grade, dlang), c = el('article', weak ? 'hadcard-r weak' : 'hadcard-r ' + gc);
    c.setAttribute('data-id', e.id);
    if (weak) c.setAttribute('data-state', 'in-explanation');
    else if (hit.partial) c.setAttribute('data-state', 'approximate');

    var h = el('h3', '');
    h.appendChild(el('span', 'no', (n + 1) + ' -'));
    hl(h, main.title, last.match && dlang === last.qlang ? last.match : null);
    if (!useTr) { h.setAttribute('lang', 'ar'); h.setAttribute('dir', 'rtl'); }
    c.appendChild(h);

    var b = el('div', 'badges');
    if (!weak) {
      var g = el('span', 'badge grade ' + gc, s.grade + ': ' + main.grade); g.setAttribute('dir', 'auto'); b.appendChild(g);
      var tk = el('span', 'badge', s.takhrij + ': ' + main.takhrij); tk.setAttribute('dir', 'auto'); b.appendChild(tk);
    }
    var wk = hit.partial ? null : hit.single ? 'w1_' + hit.where : hit.phrase ? 'w_' + hit.where : 'w_scatter';
    b.appendChild(el('span', weak ? 'badge where' : (hit.partial || (!hit.phrase && !hit.single)) ? 'badge where warn' : 'badge where',
      hit.partial ? s.partial(hit.matched, hit.of) : s[wk]));
    c.appendChild(b);

    if (!weak) {
      var t = hl(el('p', 'htext' + (useTr ? '' : ' ar')), main.hadith_text, last.match && dlang === last.qlang ? last.match : null);
      if (!useTr) { t.setAttribute('lang', 'ar'); t.setAttribute('dir', 'rtl'); }
      c.appendChild(t);
      // النص العربي المرافق للترجمة التركية: يُظلَّل إن كان البحث بالعربية (العيب 5-ب)
      if (useTr) {
        var arText = ar ? ar.hadith_text : tr.hadith_text_ar;
        if (arText) {
          var a = hl(el('p', 'hadar'), arText, last.qlang === 'ar' ? last.match : null);
          a.setAttribute('lang', 'ar'); a.setAttribute('dir', 'rtl'); c.appendChild(a);
        }
      }
      if (lang === 'tr' && !tr) { var nt = el('p', 'hint', s.notr); nt.setAttribute('data-state', 'translation-unavailable'); c.appendChild(nt); }
    }
    if (main.explanation) {
      var dt = el('details'); if (weak) dt.open = true;
      dt.appendChild(el('summary', '', s.expl));
      var exw = el('div', 'hadsec');
      var ex = hl(el('p', 'expl'), main.explanation, last.match && dlang === last.qlang ? last.match : null);
      if (!useTr) { ex.setAttribute('dir', 'rtl'); ex.setAttribute('lang', 'ar'); }
      exw.appendChild(ex); dt.appendChild(exw); c.appendChild(dt);
    }
    if (!weak) {
      if (hasField(dlang, 'benefits')) c.appendChild(lazySection(e.id, dlang, 'benefits', s.benefits, null));
      // معاني الكلمات موجودة في المصدر العربي فقط
      if (hasField('ar', 'word_meanings')) c.appendChild(lazySection(e.id, 'ar', 'word_meanings', s.wm, lang === 'tr' ? s.wmNote : null));
    }
    var href = safeLink(main, dlang);
    if (href) {
      var src = el('p', 'hadsrc');
      var a2 = document.createElement('a'); a2.href = href; a2.target = '_blank'; a2.rel = 'noopener noreferrer'; a2.textContent = s.openSrc;
      src.appendChild(a2); c.appendChild(src);
    }
    return c;
  }

  // البحث الموسَّع في الدرر السنية: العنوان والمعاملات من نموذج الصفحة نفسه (st=w وq)، فلا يتكرر تعريفها.
  var wideSec = document.querySelector('.hadwide'), wideForm = wideSec && wideSec.querySelector('form');
  var inlineWide = false;
  function showWide(on) {
    if (!wideSec) return;
    if (on) wideSec.removeAttribute('hidden'); else wideSec.setAttribute('hidden', '');
  }
  function dorarURL(text) {
    if (!wideForm) return null;
    var u = wideForm.getAttribute('action'); if (!u) return null;
    if (!text) return u;
    var st = wideForm.querySelector('input[name="st"]'), p = '';
    if (st && st.value) p = 'st=' + encodeURIComponent(st.value) + '&';
    return u + '?' + p + 'q=' + encodeURIComponent(text);
  }
  // عبارة البحث تُنقل تلقائيًا إن كانت عربية؛ والموسوعة الحديثية تبحث في النص العربي.
  function dorarBlock() {
    var text = last && last.qlang === 'ar' ? last.q : '';
    var href = dorarURL(text); if (!href) return null;
    inlineWide = true;
    var b = el('div', 'haddorar');
    b.appendChild(el('p', '', text ? s.dorarP : s.dorarNoAr));
    var a = document.createElement('a');
    a.className = 'btn ghost'; a.href = href; a.target = '_blank'; a.rel = 'noopener noreferrer';
    a.textContent = s.dorarBtn;
    b.appendChild(a);
    return b;
  }

  var moreBtn = null, shown = 0;
  function addCards(from, to) {
    var hits = last.hits, i;
    for (i = from; i < to; i++) {
      var e = last.docs.get(hits[i].id); if (!e) continue;
      if (i === 0 && last.partial) { var ph = el('p', 'hadsechd', s.partialHead); ph.setAttribute('data-state', 'approximate'); out.appendChild(ph); }
      if (i === last.nMain && last.nMain < hits.length) {
        var hd = el('p', 'hadsechd', s.explHead); hd.setAttribute('data-state', 'in-explanation');
        hd.appendChild(el('small', '', s.explSub)); out.appendChild(hd);
        if (last.nMain === 0) { var dw = dorarBlock(); if (dw) out.appendChild(dw); }
      }
      var cd = card(e, hits[i], i >= last.nMain, i); if (cd) out.appendChild(cd);
    }
  }
  function setCount() { if (last && last.cnt) last.cnt.textContent = s.found(last.hits.length, shown); }
  function placeMore() {
    if (moreBtn) { moreBtn.remove(); moreBtn = null; }
    var hits = last.hits; if (shown >= hits.length) return;
    moreBtn = el('button', 'btn ghost hadmore', s.more); moreBtn.type = 'button';
    moreBtn.onclick = function () {
      var my = last, from = shown, to = Math.min(shown + PAGE, hits.length);
      ensureDocs(from, to).then(function () {
        if (my !== last) return;
        shown = to; setCount(); addCards(from, to); placeMore();
        var cs = out.querySelectorAll('.hadcard-r');
        if (cs[from]) { var f = cs[from].querySelector('h3'); if (f) { f.tabIndex = -1; f.focus({ preventScroll: true }); } }
      }).catch(loadFailed);
    };
    out.appendChild(moreBtn);
  }

  function needFor() { return lang === 'ar' ? ['ar'] : (last.qlang === 'ar' ? ['ar', 'tr'] : ['tr']); }
  function ensureDocs(from, to) {
    var need = needFor(), ids = [], i;
    for (i = from; i < to; i++) {
      var id = last.hits[i].id, e = last.docs.get(id);
      if (!e || need.some(function (l) { return !e.got[l]; })) ids.push(id);
    }
    if (!ids.length) return Promise.resolve();
    var my = last;
    if (need.some(function (l) { return !loaded[l]; })) say(s.loadingOther);
    return call('docs', { ids: ids, need: need }).then(function (rows) {
      need.forEach(function (l) { loaded[l] = true; });
      rows.forEach(function (r) {
        var e = my.docs.get(r.id) || { id: r.id, ar: null, tr: null, got: {} };
        need.forEach(function (l) { e[l] = r[l]; e.got[l] = true; });
        my.docs.set(r.id, e);
      });
    });
  }
  function loadFailed() {
    out.textContent = ''; out.setAttribute('data-state', 'data-load-failed');
    var b = el('div', 'hadempty'); b.setAttribute('role', 'alert');
    b.appendChild(el('p', '', s.fail)); showWide(true);
    var r = el('button', 'btn ghost', s.retry); r.type = 'button';
    r.onclick = function () { out.textContent = ''; out.removeAttribute('data-state'); if (!meta) boot(); else run(); };
    b.appendChild(r); out.appendChild(b); say('');
  }

  function render() {
    out.textContent = ''; moreBtn = null; out.removeAttribute('data-state'); out.removeAttribute('data-q');
    inlineWide = false;
    if (!last) { showWide(true); return; }
    var hits = last.hits;
    if (!hits.length) {
      var e = el('div', 'hadempty'); e.setAttribute('role', 'status'); e.setAttribute('data-state', 'not-found');
      e.appendChild(el('p', 'hadempty-t', s.emptyT));
      if (last.truncated) e.appendChild(el('p', '', s.cut(C.MAXQ)));
      if (lang === 'tr' && last.qlang !== 'ar' && meta) e.appendChild(el('p', '', s.scopeTr.replace('%N%', String(meta.tr.count) + ' / ' + String(meta.ar.count))));
      e.appendChild(el('p', '', s.emptyP));
      var db = dorarBlock(); if (db) e.appendChild(db);
      out.appendChild(e); out.setAttribute('data-state', 'not-found'); out.setAttribute('data-q', last.q);
      showWide(!inlineWide); say('');
      return;
    }
    shown = Math.min(shown > 0 ? shown : PAGE, hits.length);
    var rh = el('h2', 'hadrh', s.rh); last.cnt = el('small', '', ''); rh.appendChild(last.cnt);
    out.appendChild(rh); setCount();
    if (lang === 'tr' && last.qlang === 'ar') out.appendChild(el('p', 'hint', s.otherLang));
    if (last.truncated) out.appendChild(el('p', 'hint', s.cut(C.MAXQ)));
    addCards(0, shown); placeMore(); showWide(!inlineWide);
    out.setAttribute('data-state', 'results'); out.setAttribute('data-q', last.q); say('');
  }

  function run() {
    var text = q.value.replace(/\s+/g, ' ').trim(), my = ++runSeq;
    if (dq && C.isArabicQuery(text)) dq.value = text;
    if (!meta) return;
    if (text.length < 2) {
      last = null; out.textContent = ''; out.removeAttribute('data-state'); out.removeAttribute('data-q');
      showWide(true); say(text ? s.tooShort : s.ready); return;
    }
    // الكتابة ثم الضغط على الزر لا تعيد البحث نفسه مرتين، فلا تُعاد رسم النتائج بلا سبب
    if (last && last.q === text && out.getAttribute('data-q') === text) { say(''); return; }
    var qlang = C.isArabicQuery(text) ? 'ar' : 'tr';
    if (!loaded[qlang]) say(s.loadingOther);
    call('search', { q: text, lang: qlang }).then(function (r) {
      if (my !== runSeq) return;
      loaded[qlang] = true;
      last = {
        q: text, qlang: qlang, hits: r.hits, nMain: r.nMain, partial: r.partial, truncated: r.truncated,
        match: C.makeMatcher(r.sets, qlang === 'ar' ? C.tokAr : C.tokTr), docs: new Map()
      };
      shown = 0;
      var cur = last;
      return ensureDocs(0, Math.min(PAGE, r.hits.length)).then(function () { if (my === runSeq && cur === last) render(); });
    }).catch(function () { if (my === runSeq) loadFailed(); });
  }

  function boot() {
    say(s.loading);
    try { startEngine(!!window.Worker); } catch (e) { startEngine(false); }
    call('init', { url: new URL(base + 'hadith/manifest.json', location.href).href })
      .catch(function (e) { if (worker) { startEngine(false); return call('init', { url: new URL(base + 'hadith/manifest.json', location.href).href }); } throw e; })
      .then(function (man) {
        meta = { ar: man.files.ar, tr: man.files.tr };
        return call('load', { lang: lang }).then(function () { loaded[lang] = true; });
      })
      .then(function () {
        say(s.ready);
        var u = new URLSearchParams(location.search).get('q');
        if (u) { q.value = u.slice(0, 300); run(); }
      })
      .catch(loadFailed);
  }

  form.addEventListener('submit', function (e) { e.preventDefault(); run(); q.blur(); });
  var tm;
  q.addEventListener('input', function () { clearTimeout(tm); tm = setTimeout(run, 300); });
  say(s.loading);
  boot();
})();
