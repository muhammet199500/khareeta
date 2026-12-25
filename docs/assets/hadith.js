// صفحة الباحث الحديثي: البحث الداخلي في موسوعة الأحاديث المترجمة (HadeethEnc.com).
// النواة والمحرك ملفان مستقلان (hadith-core.js و hadith-parts.js) يعملان داخل Web Worker، ولا يُحمَّل من البيانات
// إلا ما يلزم المعروض. والنصوص تُعرض كما وردت في المصدر بلا تعديل. الحكم على الحديث يُنقل كما هو، ولا يُخلط بنتيجة البحث.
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
      more: 'عرض المزيد',
      loadingMore: 'جارٍ التحميل…', failMore: 'تعذّر تحميل هذا القسم. أعد المحاولة.',
      noneHere: 'لا يوجد هذا القسم لهذا الحديث في المصدر.',
      emptyT: 'لم نجد حديثًا بهذه الكلمات في هذه المجموعة.',
      emptyP: 'قد يكون اللفظ مختلفًا؛ جرّب كلمات أقل، أو كلمات من أول الحديث. وعدم وجوده هنا لا يعني أنه غير صحيح.',
      dorarP: 'ابحث عن عبارتك في الموسوعة الحديثية الأوسع، في تبويب جديد:',
      dorarBtn: 'ابحث في الدرر السنية',
      dorarTopP: 'لم تجد حديثك بين النتائج؟',
      dorarTopBtn: 'ابحث عنه في الدرر السنية',
      dorarNoAr: 'البحث الموسَّع يجري في النص العربي.',
      scopeTr: '',
      notr: 'هذا الحديث لا ترجمة تركية له بعد؛ يظهر بالعربية.',
      otherLang: 'بحثتَ بكلمات عربية، فالنتائج من النص العربي.',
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
      more: 'Daha fazla göster',
      loadingMore: 'Yükleniyor…', failMore: 'Bu bölüm yüklenemedi. Yeniden deneyin.',
      noneHere: 'Bu hadis için bu bölüm kaynakta yok.',
      emptyT: 'Bu koleksiyonda bu kelimelerle bir hadis bulamadık.',
      emptyP: 'Lafız farklı olabilir; daha az kelime veya hadisin başından kelimeler deneyin. Burada bulunmaması sahih olmadığı anlamına gelmez.',
      dorarP: 'İfadeni daha geniş olan Hadis Ansiklopedisi\'nde, yeni bir sekmede ara:',
      dorarBtn: 'Dorar es-Seniyye\'de ara',
      dorarTopP: 'Hadisini sonuçlarda bulamadın mı?',
      dorarTopBtn: 'Dorar es-Seniyye\'de ara',
      dorarNoAr: 'Genişletilmiş arama Arapça metinde yapılır.',
      scopeTr: 'Türkçe arama yalnızca Türkçe çevirisi olan hadisleri kapsar (%N%). Diğerlerini bulmak için Arapça kelimelerle de deneyin.',
      notr: 'Bu hadisin Türkçe çevirisi henüz yok; Arapça gösteriliyor.',
      otherLang: 'Arapça kelimelerle aradınız; sonuçlar Arapça metinden geliyor.',
    }
  };
  var s = S[lang];

  var out = document.getElementById('hadOut'), status = document.getElementById('hadStatus');
  var q = document.getElementById('hadQ'), form = document.getElementById('hadForm');
  var dq = document.getElementById('dorarQ');
  var meta = null, last = null, PAGE = 20, FIRST = 3, runSeq = 0, searching = false, loaded = { ar: false, tr: false };

  // ------------------------------------------------ المحرك (Worker أو الخيط نفسه)
  var worker = null, mainEng = null, seq = 0, pending = new Map();
  function onMsg(m) { if (m.changed) { dataChanged(m.manifest); return; } var p = pending.get(m.id); if (!p) return; pending.delete(m.id); if (m.ok) p.res(m.result); else p.rej(new Error(m.error)); }
  function startEngine(useWorker) {
    if (worker) { worker.terminate(); worker = null; }
    if (useWorker) {
      worker = new Worker(base + 'assets/hadith-parts-worker.js');
      worker.onmessage = function (e) { onMsg(e.data); };
      worker.onerror = function () { pending.forEach(function (p) { p.rej(new Error('worker')); }); pending.clear(); };
    } else {
      mainEng = window.makePartsEngine(C, function (m) { Promise.resolve().then(function () { onMsg(m); }); });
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
        keepOffline(dlang, true);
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

  function mt(dlang) { return last && last.match && dlang === last.qlang ? last.match : null; }

  // e = {id, ar, tr}؛ weak = وردت الكلمات في الشرح فقط: لا درجة ولا متن، ويُفتح الشرح
  function card(e, hit, weak, n, view) {
    var ar = e.ar, tr = e.tr, useTr = view ? view === 'tr' && !!tr : lang === 'tr' && !!tr, main = useTr ? tr : (ar || tr);
    if (!main) return null;
    var dlang = useTr ? 'tr' : 'ar';
    var gc = gcls(main.grade, dlang), c = el('article', weak ? 'hadcard-r weak' : 'hadcard-r ' + gc);
    c.setAttribute('data-id', e.id);
    // ترجمة تركية معروضة في الصفحة العربية: تُكتب من اليسار إلى اليمين
    if (useTr && lang === 'ar') { c.setAttribute('lang', 'tr'); c.setAttribute('dir', 'ltr'); }
    if (weak) c.setAttribute('data-state', 'in-explanation');
    else if (hit && hit.partial) c.setAttribute('data-state', 'approximate');

    var h = el('h3', '');
    if (hit) h.appendChild(el('span', 'no', (n + 1) + ' -'));
    hl(h, main.title, hit ? mt(dlang) : null);
    if (!useTr) { h.setAttribute('lang', 'ar'); h.setAttribute('dir', 'rtl'); }
    c.appendChild(h);

    var b = el('div', 'badges');
    if (!weak) {
      var g = el('span', 'badge grade ' + gc, s.grade + ': ' + main.grade); g.setAttribute('dir', 'auto'); b.appendChild(g);
      var tk = el('span', 'badge', s.takhrij + ': ' + main.takhrij); tk.setAttribute('dir', 'auto'); b.appendChild(tk);
    }
    if (hit) {
      var wk = hit.partial ? null : hit.single ? 'w1_' + hit.where : hit.phrase ? 'w_' + hit.where : 'w_scatter';
      b.appendChild(el('span', weak ? 'badge where' : (hit.partial || (!hit.phrase && !hit.single)) ? 'badge where warn' : 'badge where',
        hit.partial ? s.partial(hit.matched, hit.of) : s[wk]));
    }
    c.appendChild(b);

    if (!weak) {
      var t = hl(el('p', 'htext' + (useTr ? '' : ' ar')), main.hadith_text, hit ? mt(dlang) : null);
      if (!useTr) { t.setAttribute('lang', 'ar'); t.setAttribute('dir', 'rtl'); }
      c.appendChild(t);
      // النص العربي المرافق للترجمة التركية: يُظلَّل إن كان البحث بالعربية (العيب 5-ب)
      if (useTr) {
        var arText = ar ? ar.hadith_text : tr.hadith_text_ar;
        if (arText) {
          var a = hl(el('p', 'hadar'), arText, hit && last && last.qlang === 'ar' ? last.match : null);
          a.setAttribute('lang', 'ar'); a.setAttribute('dir', 'rtl'); c.appendChild(a);
        }
      }
      if (lang === 'tr' && !tr) { var nt = el('p', 'hint', s.notr); nt.setAttribute('data-state', 'translation-unavailable'); c.appendChild(nt); }
    }
    if (main.explanation) {
      var dt = el('details'); if (weak || !hit) dt.open = true;
      dt.appendChild(el('summary', '', s.expl));
      var exw = el('div', 'hadsec');
      var ex = hl(el('p', 'expl'), main.explanation, hit ? mt(dlang) : null);
      if (!useTr) { ex.setAttribute('dir', 'rtl'); ex.setAttribute('lang', 'ar'); }
      exw.appendChild(ex); dt.appendChild(exw); c.appendChild(dt);
    }
    if (!weak && hit) c.appendChild(searchActions(e.id));
    if (!weak) {
      if (hasField(dlang, 'benefits')) c.appendChild(lazySection(e.id, dlang, 'benefits', s.benefits, null));
      // معاني الكلمات موجودة في المصدر العربي فقط
      if (hasField('ar', 'word_meanings')) c.appendChild(lazySection(e.id, 'ar', 'word_meanings', s.wm, null));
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

  // رابط مختصر في أعلى النتائج: من لم يجد حديثه لا ينزل إلى آخر القائمة ليصل إلى الدرر السنية
  function dorarTop() {
    var text = last && last.qlang === 'ar' ? last.q : '';
    var href = text ? dorarURL(text) : null; if (!href) return null;
    var b = el('p', 'haddorar-top');
    b.appendChild(el('span', '', s.dorarTopP + ' '));
    var a = document.createElement('a');
    a.href = href; a.target = '_blank'; a.rel = 'noopener noreferrer'; a.textContent = s.dorarTopBtn;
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
      var my = last, from = shown, to = Math.min(shown < PAGE ? PAGE : shown + PAGE, hits.length), b = moreBtn;
      b.disabled = true;
      slowly(ensureDocs(from, to), function () { return my === last; }).then(function () {
        if (my !== last) return;
        say(''); shown = to; setCount(); addCards(from, to); placeMore();
        var cs = out.querySelectorAll('.hadcard-r');
        if (cs[from]) { var f = cs[from].querySelector('h3'); if (f) { f.tabIndex = -1; f.focus({ preventScroll: true }); } }
      }).catch(function () { if (my === last) { b.disabled = false; say(''); toast(s.failMore); } });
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
  // الجلب من الشبكة قد يطول: تظهر «جارٍ التحميل…» إن لم يصل المطلوب في ثلث ثانية
  function slowly(p, still) {
    var t = setTimeout(function () { if (still()) say(s.loadingMore); }, 300);
    return p.then(function (r) { clearTimeout(t); return r; }, function (e) { clearTimeout(t); throw e; });
  }
  function loadFailed() {
    out.textContent = ''; out.setAttribute('data-state', 'data-load-failed');
    var b = el('div', 'hadempty'); b.setAttribute('role', 'alert');
    b.appendChild(el('p', '', s.fail)); showWide(true);
    var r = el('button', 'btn ghost', s.retry); r.type = 'button';
    r.onclick = function () { out.textContent = ''; out.removeAttribute('data-state'); if (!meta) boot(); else run(); };
    b.appendChild(r); out.appendChild(b); say('');
  }

  function render(upto) {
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
      showWide(!inlineWide); say(''); syncTop();
      return;
    }
    shown = Math.min(PAGE, hits.length);
    var rh = el('h2', 'hadrh', s.rh); last.cnt = el('small', '', ''); rh.appendChild(last.cnt);
    out.appendChild(rh); setCount();
    var dt = dorarTop(); if (dt) out.appendChild(dt);
    if (lang === 'tr' && last.qlang === 'ar') out.appendChild(el('p', 'hint', s.otherLang));
    if (last.truncated) out.appendChild(el('p', 'hint', s.cut(C.MAXQ)));
    addCards(0, upto); showWide(!inlineWide); say(''); syncTop();
  }
  function finish() { placeMore(); showWide(!inlineWide); out.setAttribute('data-state', 'results'); out.setAttribute('data-q', last.q); }

  function run() {
    var text = q.value.replace(/\s+/g, ' ').trim(), my = ++runSeq;
    // عبارة البحث تُحفظ في موضع البحث من سجل الرجوع، فتعود بنتائجها إذا رجع القارئ إليه بعد إعادة تحميل الصفحة
    if (window.__nav && /^(#search)?$/.test(location.hash)) window.__nav.patch({ hq: text });
    if (dq && C.isArabicQuery(text)) dq.value = text;
    if (!meta) return;
    searching = false;
    if (text.length < 2) {
      last = null; out.textContent = ''; out.removeAttribute('data-state'); out.removeAttribute('data-q');
      showWide(true); say(text ? s.tooShort : s.ready); syncTop(); return;
    }
    // الكتابة ثم الضغط على الزر لا تعيد البحث نفسه مرتين، فلا تُعاد رسم النتائج بلا سبب
    if (last && last.q === text && out.getAttribute('data-q') === text) { say(''); return; }
    var qlang = C.isArabicQuery(text) ? 'ar' : 'tr';
    var other = !loaded[qlang]; if (other) say(s.loadingOther);
    searching = true;
    slowly(call('search', { q: text, lang: qlang }), function () { return my === runSeq && !other; }).then(function (r) {
      if (my !== runSeq) return;
      loaded[qlang] = true; if (qlang !== lang) keepOffline(qlang);
      last = {
        q: text, qlang: qlang, hits: r.hits, nMain: r.nMain, partial: r.partial, truncated: r.truncated,
        match: C.makeMatcher(r.sets, qlang === 'ar' ? C.tokAr : C.tokTr), docs: new Map()
      };
      shown = 0;
      // أول النتائج أولًا (جزء واحد من البيانات غالبًا)، ثم بقية الصفحة: فلا ينتظر القارئ ما لم يصل إليه بعد
      var cur = last, page = Math.min(PAGE, r.hits.length), first = Math.min(FIRST, page), here = function () { return my === runSeq && cur === last; };
      return slowly(ensureDocs(0, first), here).then(function () {
        if (!here()) return;
        searching = false; render(first);
        if (!r.hits.length) return;
        var wait = el('p', 'hint', s.loadingMore), t = setTimeout(function () { if (here()) out.appendChild(wait); }, 300);
        return ensureDocs(first, page).then(function () { wait.remove(); if (here()) addCards(first, page); }, function () {
          wait.remove(); if (here()) { shown = first; setCount(); toast(s.failMore); }     // دون اتصال: يبقى ما وصل، وزر «عرض المزيد» يعيد المحاولة
        }).then(function () {
          clearTimeout(t); if (!here()) return;
          finish(); if (wantY != null) { window.scrollTo(0, wantY); wantY = null; }
        });
      });
    }).catch(function () { if (my === runSeq) { searching = false; loadFailed(); } });
  }

  function boot() {
    say(s.loading);
    try { startEngine(!!window.Worker); } catch (e) { startEngine(false); }
    // اللغة في العنوان لعامل الخدمة: دون اتصال يعطي آخر بيان اكتملت أجزاء هذه اللغة منه
    var url = new URL(base + 'hadith/manifest.json?l=' + lang, location.href).href;
    call('init', { url: url })
      .catch(function (e) { if (worker) { startEngine(false); return call('init', { url: url }); } throw e; })
      .then(function (man) {
        meta = { ar: man.files.ar, tr: man.files.tr }; loaded[lang] = true;
        var u = new URLSearchParams(location.search).get('q');
        if (u) { q.value = u.slice(0, 300); run(); }
        return afterBoot();
      })
      .catch(function (e) { bootFailed(); loadFailed(e); });
  }
  // بعد أول استعمال تُحفظ بقية أجزاء اللغة بهدوء في الخلفية (عامل الخدمة)، فتعمل الموسوعة كاملة بلا إنترنت.
  // لا يحدث ذلك مع توفير البيانات ولا مع شبكة 2G: يُحفظ ما فُتح فقط
  var kept = {};
  function keepOffline(l, more) {
    var c = navigator.connection, k = l + (more ? '+' : '');
    if (kept[k] || !navigator.serviceWorker || (c && (c.saveData || /2g/.test(c.effectiveType || '')))) return;
    kept[k] = true;
    navigator.serviceWorker.ready.then(function (r) { if (r.active) r.active.postMessage({ type: 'hadith', lang: l, more: !!more }); }).catch(function () {});
  }

  // ================================================ الموسوعة: التصفح والقراءة والمفضلة وحديث اليوم
  // كل ما يلي يقرأ من البيانات نفسها عبر المحرك نفسه، ولا يغيّر نصًّا. والحفظ (المفضلة وآخر موضع) في هذا الجهاز فقط.
  var T = {
    ar: {
      today: 'حديث اليوم', cont: 'تابع القراءة', read: 'اقرأ الحديث', openRead: 'اقرأ',
      all: 'جميع الأحاديث', allSub: function (n) { return 'عدد الأحاديث: ' + n; },
      cats: 'أبواب الموسوعة',
      catsNone: 'تصنيفات المصدر لم تُضَف بعد. تصفّح جميع الأحاديث الآن.', catMissing: 'هذا الباب غير موجود.', listH: 'أحاديث هذا الباب',
      sub: 'الأبواب الفرعية', inCat: function (n) { return 'عدد الأحاديث: ' + n; }, showAll: function (n) { return 'عرض أحاديث هذا الباب كلها (' + n + ')'; },
      back: 'رجوع', browse: 'التصفح', pos: function (i, n) { return i + ' من ' + n; },
      trans: 'الترجمة التركية', transBack: 'النص العربي', noTrans: 'لا توجد ترجمة تركية لهذا الحديث في المصدر.',
      prev: 'السابق', next: 'التالي', fav: 'احفظ', faved: 'محفوظ', copy: 'انسخ', copied: 'نُسخ الحديث مع درجته وتخريجه',
      copyFail: 'تعذّر النسخ. حدِّد النص وانسخه يدويًا.',
      favH: 'المفضلة', favEmpty: 'لم تحفظ حديثًا بعد. اضغط «احفظ» في أي حديث ليظهر هنا.',
      favNote: 'المفضلة محفوظة في هذا الجهاز وهذا المتصفح فقط.', unfav: 'إزالة من المفضلة', removed: 'أُزيل من المفضلة',
      notFound: 'هذا الحديث غير موجود في هذه المجموعة.', loading: 'جارٍ التحميل…', more: 'عرض المزيد', failT: 'تعذّر تحميل البيانات. تحقّق من الاتصال وأعد فتح الصفحة.',
      gradeL: 'الدرجة', takhrijL: 'التخريج',
      srcL: 'المصدر: موسوعة الأحاديث النبوية المترجمة (HadeethEnc.com)',
      ctx: { all: 'جميع الأحاديث', fav: 'المفضلة', q: 'نتائج البحث', c: 'الباب' }
    },
    tr: {
      today: 'Günün hadisi', cont: 'Okumaya devam edin', read: 'Hadisi okuyun', openRead: 'Oku',
      all: 'Bütün hadisler', allSub: function (n) { return n + ' hadis'; },
      cats: 'Ansiklopedinin bölümleri',
      catsNone: 'Kaynağın tasnifi henüz eklenmedi. Şimdilik bütün hadislere göz atabilirsiniz.', catMissing: 'Bu bölüm bulunamadı.', listH: 'Bu bölümün hadisleri',
      sub: 'Alt bölümler', inCat: function (n) { return n + ' hadis'; }, showAll: function (n) { return 'Bu bölümün bütün hadislerini göster (' + n + ')'; },
      back: 'Geri', browse: 'Göz at', pos: function (i, n) { return i + ' / ' + n; },
      trans: 'Arapça aslı', transBack: 'Türkçe çevirisi', noTrans: 'Bu hadisin Arapça aslı yüklenemedi.',
      prev: 'Önceki', next: 'Sonraki', fav: 'Kaydet', faved: 'Kaydedildi', copy: 'Kopyala', copied: 'Hadis, derecesi ve tahriciyle kopyalandı',
      copyFail: 'Kopyalanamadı. Metni seçip elle kopyalayın.',
      favH: 'Kaydedilenler', favEmpty: 'Henüz hadis kaydetmediniz. Bir hadiste «Kaydet»e bastığınızda burada görünür.',
      favNote: 'Kaydedilenler yalnızca bu cihazda ve bu tarayıcıda saklanır.', unfav: 'Kaydedilenlerden çıkar', removed: 'Kaydedilenlerden çıkarıldı',
      notFound: 'Bu hadis bu koleksiyonda yok.', loading: 'Yükleniyor…', more: 'Daha fazla göster', failT: 'Veriler yüklenemedi. Bağlantınızı kontrol edip sayfayı yeniden açın.',
      gradeL: 'Derece', takhrijL: 'Tahric',
      srcL: 'Kaynak: Tercüme Edilmiş Hadisler Ansiklopedisi (HadeethEnc.com)',
      ctx: { all: 'Bütün hadisler', fav: 'Kaydedilenler', q: 'Arama sonuçları', c: 'Bölüm' }
    }
  }[lang];

  var V = { search: document.getElementById('hadVSearch'), browse: document.getElementById('hadVBrowse'),
            fav: document.getElementById('hadVFav'), read: document.getElementById('hadVRead') };
  var topBox = document.getElementById('hadTop'), tabs = document.getElementById('hadTabs');
  var ROW = new Map(), HAS = new Map(), DAY = null, CAT = null, catTried = false, catFailed = false, LIST_PAGE = 40;

  // ------------------------------------------------ الحفظ في الجهاز (لا يُرسل شيء إلى أي جهة)
  function store(k, v) { try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || 'null'); localStorage.setItem(k, JSON.stringify(v)); } catch (e) { return null; } }
  var FK = 'had.fav.' + lang, LK = 'had.last.' + lang;
  function favs() { var f = store(FK); return Array.isArray(f) ? f.filter(function (x, i) { return typeof x === 'string' && /^[0-9]{1,7}$/.test(x) && f.indexOf(x) === i; }) : []; }
  function isFav(id) { return favs().indexOf(id) >= 0; }
  function toggleFav(id) { var f = favs(), i = f.indexOf(id); if (i >= 0) f.splice(i, 1); else f.unshift(id); store(FK, f); return i < 0; }

  var ICON = {
    bm: '<svg width="18" height="18" aria-hidden="true" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="1.5"><path d="M21 11.0975V16.0909C21 19.1875 21 20.7358 20.2659 21.4123C19.9158 21.735 19.4739 21.9377 19.0031 21.9915C18.016 22.1045 16.8633 21.0849 14.5578 19.0458C13.5388 18.1445 13.0292 17.6938 12.4397 17.5751C12.1494 17.5166 11.8506 17.5166 11.5603 17.5751C10.9708 17.6938 10.4612 18.1445 9.44216 19.0458C7.13673 21.0849 5.98402 22.1045 4.99692 21.9915C4.52615 21.9377 4.08421 21.735 3.73411 21.4123C3 20.7358 3 19.1875 3 16.0909V11.0975C3 6.80891 3 4.6646 4.31802 3.3323C5.63604 2 7.75736 2 12 2C16.2426 2 18.364 2 19.682 3.3323C21 4.6646 21 6.80891 21 11.0975Z"/><path d="M15 6H9"/></g></svg>',
    bmOn: '<svg width="18" height="18" aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" fill-rule="evenodd" d="M21 11.0975V16.0909C21 19.1875 21 20.7358 20.2659 21.4123C19.9158 21.735 19.4739 21.9377 19.0031 21.9915C18.016 22.1045 16.8633 21.0849 14.5578 19.0458C13.5388 18.1445 13.0292 17.6938 12.4397 17.5751C12.1494 17.5166 11.8506 17.5166 11.5603 17.5751C10.9708 17.6938 10.4612 18.1445 9.44216 19.0458C7.13673 21.0849 5.98402 22.1045 4.99692 21.9915C4.52615 21.9377 4.08421 21.735 3.73411 21.4123C3 20.7358 3 19.1875 3 16.0909V11.0975C3 6.80891 3 4.6646 4.31802 3.3323C5.63604 2 7.75736 2 12 2C16.2426 2 18.364 2 19.682 3.3323C21 4.6646 21 6.80891 21 11.0975ZM8.25 6C8.25 5.58579 8.58579 5.25 9 5.25H15C15.4142 5.25 15.75 5.58579 15.75 6C15.75 6.41421 15.4142 6.75 15 6.75H9C8.58579 6.75 8.25 6.41421 8.25 6Z" clip-rule="evenodd"/></svg>',
    lang: '<svg width="18" height="18" aria-hidden="true" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="1.5"><path stroke-linejoin="round" d="M19.1414 5.00003C20.9097 6.80378 22 9.27458 22 12C22 14.7578 20.8836 17.2549 19.0782 19.064M5 19.1415C3.14864 17.3265 2 14.7974 2 12C2 9.235 3.12222 6.73208 4.93603 4.92188"/><path stroke-linejoin="round" d="M16.2849 8.04397C17.3458 9.05877 18 10.4488 18 11.9822C18 13.5338 17.3302 14.9386 16.2469 15.9564M7.8 16C6.68918 14.9789 6 13.556 6 11.9822C6 10.4266 6.67333 9.01843 7.76162 8"/><circle cx="12" cy="12" r="2"/></g></svg>',
    copy: '<svg width="18" height="18" aria-hidden="true" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="1.5"><path d="M12 22H15C17.8284 22 19.2426 22 20.1213 21.1213C21 20.2426 21 18.8284 21 16V11C21 8.17157 21 6.75736 20.1213 5.87868C19.2426 5 17.8284 5 15 5H12C9.17157 5 7.75736 5 6.87868 5.87868C6 6.75736 6 8.17157 6 11V16C6 18.8284 6 20.2426 6.87868 21.1213C7.75736 22 9.17157 22 12 22Z"/><path d="M6 19C4.34315 19 3 17.6569 3 16V10C3 6.22876 3 4.34315 4.17157 3.17157C5.34315 2 7.22876 2 11 2H15C16.6569 2 18 3.34315 18 5"/></g></svg>',
    chevS: '<svg width="18" height="18" aria-hidden="true" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 5L15 12L9 19"/></svg>',
    chevE: '<svg width="18" height="18" aria-hidden="true" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M15 5L9 12L15 19"/></svg>'
  };
  // السهم «التالي» يشير إلى جهة القراءة: يسارًا في العربية، ويمينًا في التركية
  var NEXT_I = lang === 'ar' ? ICON.chevE : ICON.chevS, PREV_I = lang === 'ar' ? ICON.chevS : ICON.chevE;
  function iconBtn(cls, svg, label) {
    var b = el('button', 'btn ghost ' + cls); b.type = 'button';
    b.insertAdjacentHTML('afterbegin', svg); b.appendChild(el('span', '', label)); return b;
  }
  var toastBox = el('p', 'hadtoast'); toastBox.id = 'hadToast'; toastBox.setAttribute('role', 'status'); document.body.appendChild(toastBox);
  function toast(t) {
    var x = toastBox;
    x.textContent = t; x.classList.add('on'); clearTimeout(x._t); x._t = setTimeout(function () { x.classList.remove('on'); }, 2600);
  }

  // ------------------------------------------------ النسخ: النص والدرجة والتخريج والمصدر، كما وردت
  function copyText(e, view) {
    var useTr = (view || lang) === 'tr' && !!e.tr, d = useTr ? e.tr : (e.ar || e.tr), dl = useTr ? 'tr' : 'ar', parts = [d.title, '', d.hadith_text];
    if (useTr) { var arT = e.ar ? e.ar.hadith_text : e.tr.hadith_text_ar; if (arT) parts.push('', arT); }
    parts.push('', T.gradeL + ': ' + d.grade, T.takhrijL + ': ' + d.takhrij, '', T.srcL);
    var href = safeLink(d, dl); if (href) parts.push(href);
    return parts.join('\n');
  }
  function doCopy(text) {
    function fallback() {
      var ta = el('textarea'); ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select(); var ok = false; try { ok = document.execCommand('copy'); } catch (x) {}
      ta.remove(); toast(ok ? T.copied : T.copyFail);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(function () { toast(T.copied); }, fallback);
    else fallback();
  }
  function favBtn(id) {
    var b = iconBtn('hadfav', isFav(id) ? ICON.bmOn : ICON.bm, isFav(id) ? T.faved : T.fav);
    if (isFav(id)) b.setAttribute('data-on', '');
    b.onclick = function () {
      var on = toggleFav(id); b.textContent = '';
      b.insertAdjacentHTML('afterbegin', on ? ICON.bmOn : ICON.bm); b.appendChild(el('span', '', on ? T.faved : T.fav));
      if (on) b.setAttribute('data-on', ''); else b.removeAttribute('data-on');
      toast(on ? T.faved : T.fav);
    };
    return b;
  }
  // سطر الأدوات في بطاقة نتيجة البحث: قراءة الحديث وحده (بالسابق والتالي بين النتائج) وحفظه
  function searchActions(id) {
    var r = el('div', 'hadacts');
    var a = el('a', 'btn ghost hadopen', T.openRead); a.href = '#h/' + id + '/q';
    r.appendChild(a); r.appendChild(favBtn(id)); return r;
  }

  // ------------------------------------------------ سطور الأحاديث (المعرّف والعنوان والدرجة) وحديث اليوم
  // يُطلب من المحرك ما سيُعرض فقط، ويُحفظ هنا ما وصل
  function getRows(ids) {
    var need = ids.filter(function (id) { return !ROW.has(id); });
    if (!need.length) return Promise.resolve();
    return call('rows', { lang: lang, ids: need }).then(function (r) { need.forEach(function (id, i) { ROW.set(id, r.rows[i]); }); });
  }
  function getHas(ids) {
    var need = ids.filter(function (id) { return !HAS.has(id); });
    if (!need.length) return Promise.resolve();
    return call('has', { lang: lang, ids: need }).then(function (r) { need.forEach(function (id, i) { HAS.set(id, r.has[i]); }); });
  }
  function dayNo() { var d = new Date(); return Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5); }
  // اختيار ثابت لليوم كله، ويختلف من يوم إلى يوم، ومتباعد في ترتيب المصدر
  function getDay() {
    var no = dayNo(); if (DAY && DAY.no === no) return Promise.resolve();
    return call('rows', { lang: lang, at: [(no * 2654435761 % 4294967296) % meta[lang].count] }).then(function (r) { DAY = { no: no, row: r.rows[0] }; });
  }
  function rowLink(x, ctx, no) {
    var a = el('a', 'hadrow ' + gcls(x.grade, lang)); a.href = '#h/' + x.id + '/' + ctx;
    if (no != null) a.appendChild(el('span', 'no', String(no)));
    var t = el('span', 't', x.title); if (lang === 'ar') t.setAttribute('dir', 'rtl'); a.appendChild(t);
    var g = el('span', 'g', x.grade); g.setAttribute('dir', 'auto'); a.appendChild(g);
    return a;
  }
  function syncTop() {
    if (!topBox) return;
    topBox.hidden = curView !== 'search' || !!out.firstChild;
    if (!topBox.hidden && !topBox.firstChild) renderTop();
  }
  var topSeq = 0;
  function renderTop() {
    if (!topBox || !ready || searching) return;
    var my = ++topSeq, lr = store(LK), ok = lr && typeof lr.id === 'string' && /^[0-9]{1,7}$/.test(lr.id);
    function end() { if (status.textContent === s.loading) say(s.ready); keepOffline(lang); }
    Promise.all([getDay(), ok ? getRows([lr.id]) : null]).then(function () {
      if (my === topSeq) paintTop(DAY.row, ok ? lr : null); end();
    }, function () {
      if (my === topSeq && !topBox.firstChild) topBox.appendChild(el('p', 'hint', T.failT)); end();
    });
  }
  function paintTop(td, lr) {
    topBox.textContent = '';
    if (!td) return;
    var a = el('a', 'hadday'); a.href = '#h/' + td.id + '/all';
    a.appendChild(el('span', 'k', T.today));
    var t = el('span', 't', td.title); if (lang === 'ar') t.setAttribute('dir', 'rtl'); a.appendChild(t);
    var g = el('span', 'g', T.gradeL + ': ' + td.grade); g.setAttribute('dir', 'auto'); a.appendChild(g);
    a.appendChild(el('span', 'go', T.read));
    topBox.appendChild(a);
    var x = lr && ROW.get(lr.id);
    if (x) {
      if (!/^(all|fav|q|c\d{1,6})$/.test(String(lr.ctx))) lr.ctx = 'all';
      var c = el('a', 'hadcont'); c.href = '#h/' + lr.id + '/' + (lr.ctx || 'all');
      c.appendChild(el('span', 'k', T.cont)); var ct = el('span', 't', x.title); if (lang === 'ar') ct.setAttribute('dir', 'rtl'); c.appendChild(ct);
      c.insertAdjacentHTML('beforeend', NEXT_I);
      topBox.appendChild(c);
    }
  }

  // ------------------------------------------------ قوائم السياق: جميع الأحاديث، الباب، المفضلة، نتائج البحث
  function favIds() { return favs().filter(function (id) { return HAS.get(id); }); }
  function pageOf(ctx, ids, from) {     // سطور صفحة واحدة من القائمة: من المفضلة، أو من المحرك
    if (!ids) return call('list', { lang: lang, ctx: ctx, from: from, to: from + LIST_PAGE }).then(function (r) { return r.rows; });
    var some = ids.slice(from, from + LIST_PAGE);
    return getRows(some).then(function () { return some.map(function (id) { return ROW.get(id); }); });
  }
  // rows: سطور الصفحة الأولى، جُلبت قبل الرسم فتظهر القائمة دفعة واحدة
  function listInto(box, n, ctx, rows, ids) {
    var ol = el('div', 'hadlistv'), shown = 0, mb = null;
    box.appendChild(ol);
    function add(rs) {
      rs.forEach(function (x, i) { if (x) ol.appendChild(ctx === 'fav' ? favRow(x, shown + i + 1) : rowLink(x, ctx, shown + i + 1)); });
      shown = Math.min(shown + LIST_PAGE, n);
      if (mb) { mb.remove(); mb = null; }
      if (shown < n) {
        mb = el('button', 'btn ghost hadmore', T.more); mb.type = 'button'; box.appendChild(mb);
        mb.onclick = function () { mb.disabled = true; pageOf(ctx, ids, shown).then(add).catch(function () { mb.disabled = false; toast(s.failMore); }); };
      }
    }
    add(rows);
  }
  // سطر في المفضلة: الحديث، وزر × لإزالته دون فتحه
  function favRow(x, no) {
    var w = el('div', 'hxfav'); w.appendChild(rowLink(x, 'fav', no));
    var b = el('button', 'hxrm'); b.type = 'button'; b.setAttribute('aria-label', T.unfav); b.title = T.unfav;
    b.insertAdjacentHTML('afterbegin', '<svg aria-hidden="true" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="1.5"><path d="M19.0068 5L5.00684 19"/><path d="M19 19L5 5"/></g></svg>');
    b.onclick = function () {
      var all = [].slice.call(V.fav.querySelectorAll('.hxrm')), at = all.indexOf(b);
      if (isFav(x.id)) toggleFav(x.id); toast(T.removed);
      renderFav().then(function () {
        // يبقى التركيز في القائمة: على زر الإزالة في الموضع نفسه أو الذي قبله، أو على العنوان إن فرغت
        var nx = V.fav.querySelectorAll('.hxrm'), t = nx[Math.min(at, nx.length - 1)] || V.fav.querySelector('h2');
        if (t) { if (!t.hasAttribute('tabindex') && t.tagName === 'H2') t.tabIndex = -1; t.focus(); }
      });
    };
    w.appendChild(b); return w;
  }
  // مسار الباب: التصفح ثم الأبواب الأعلى منه
  function crumbs(box, c) {
    var chain = [], p = c.parent, guard = 0;
    while (p && CAT && guard++ < 12) { var q = CAT.cats.filter(function (x) { return x.id === p; })[0]; if (!q) break; chain.unshift(q); p = q.parent; }
    var n = el('nav', 'hxcrumbs'); n.setAttribute('aria-label', T.browse);
    var a0 = el('a', '', T.browse); a0.href = '#browse'; n.appendChild(a0);
    chain.forEach(function (q) { n.insertAdjacentHTML('beforeend', NEXT_I); var a = el('a', '', q.title); a.href = '#browse/c' + q.id; n.appendChild(a); });
    box.appendChild(n);
  }
  function head(box, title, sub, backHref) {
    var h = el('div', 'hadvh');
    if (backHref) { var b = el('a', 'hadback', T.back); b.href = backHref; b.insertAdjacentHTML('afterbegin', PREV_I); h.appendChild(b); }
    h.appendChild(el('h2', '', title)); if (sub) h.appendChild(el('p', '', sub));
    box.appendChild(h);
  }
  function loadCats() {
    if (catTried) return Promise.resolve(CAT);
    return call('cats', { lang: lang }).then(function (r) { catTried = true; catFailed = false; CAT = r; return r; }, function () { catFailed = true; return null; });
  }
  function kids(pid) { return CAT ? CAT.cats.filter(function (c) { return (c.parent || null) === pid && c.n > 0; }) : []; }
  function catRow(c) {
    var a = el('a', 'hadcat'); a.href = '#browse/c' + c.id;
    a.appendChild(el('span', 't', c.title)); a.appendChild(el('span', 'n', T.inCat(c.n)));
    a.insertAdjacentHTML('beforeend', NEXT_I); return a;
  }
  // السطور الأولى من القائمة التي ستعرضها صفحة التصفح (إن كانت فيها قائمة)
  function browseRows(cid, full) {
    var c = cid && cid !== 'all' ? catOf(cid) : null;
    return cid === 'all' || (c && c.n && (full || !kids(cid).length)) ? pageOf(c ? 'c' + cid : 'all', null, 0) : Promise.resolve(null);
  }
  function renderBrowse(cid, full, rows) {
    var box = V.browse; box.textContent = '';
    if (!cid) {
      head(box, T.browse, null, null);
      var all = el('a', 'hadcat hadall'); all.href = '#browse/all';
      all.appendChild(el('span', 't', T.all)); all.appendChild(el('span', 'n', T.allSub(meta[lang].count)));
      all.insertAdjacentHTML('beforeend', NEXT_I); box.appendChild(all);
      var ch = el('h3', 'hadsub', T.cats); box.appendChild(ch);
      var roots = kids(null);
      if (!roots.length) { box.appendChild(el('p', 'hint', catFailed ? s.failMore : T.catsNone)); return; }
      var g = el('div', 'hadcats'); roots.forEach(function (c) { g.appendChild(catRow(c)); }); box.appendChild(g);
      return;
    }
    if (cid === 'all') { head(box, T.all, T.allSub(meta[lang].count), '#browse'); listInto(box, meta[lang].count, 'all', rows); return; }
    var c = catOf(cid);
    if (!c || !c.n) { head(box, T.browse, catFailed ? s.failMore : T.catMissing, '#browse'); return; }
    var sub = kids(cid);
    crumbs(box, c);
    head(box, c.title, T.inCat(c.n), c.parent ? '#browse/c' + c.parent : '#browse');
    if (sub.length) {
      box.appendChild(el('h3', 'hadsub', T.sub));
      var g2 = el('div', 'hadcats'); sub.forEach(function (x) { g2.appendChild(catRow(x)); }); box.appendChild(g2);
      if (!full) { var sa = el('a', 'btn ghost hadmore', T.showAll(c.n)); sa.href = '#browse/c' + cid + '/all'; box.appendChild(sa); return; }
      box.appendChild(el('h3', 'hadsub', T.listH));
    }
    listInto(box, c.n, 'c' + cid, rows);
  }
  var favSeq = 0;
  function renderFav() {
    var box = V.fav, my = ++favSeq, ids;
    return patient(box, getHas(favs()).then(function () { ids = favIds(); return pageOf('fav', ids, 0); })).then(function (rows) {
      if (my !== favSeq) return;
      box.textContent = '';
      head(box, T.favH, ids.length ? T.inCat(ids.length) : null, null);
      if (!ids.length) box.appendChild(el('p', 'hadempty', T.favEmpty));
      else listInto(box, ids.length, 'fav', rows, ids);
      box.appendChild(el('p', 'hint', T.favNote));
    }, function () { if (my === favSeq) { box.textContent = ''; box.appendChild(el('p', 'hadempty', s.fail)); } });
  }

  // ------------------------------------------------ قراءة حديث واحد، بالسابق والتالي في سياقه
  function ctxBack(ctx) {
    if (ctx === 'fav') return '#fav'; if (ctx === 'q') return '#search'; if (ctx === 'all') return '#browse/all';
    var m = /^c(\d{1,6})$/.exec(ctx); return m ? '#browse/c' + m[1] : '#browse';
  }
  function ctxTab(ctx) { return ctx === 'fav' ? 'fav' : ctx === 'q' ? 'search' : 'browse'; }
  function ctxName(ctx) {
    var m = /^c(\d{1,6})$/.exec(ctx);
    if (m && CAT) { var c = CAT.cats.filter(function (x) { return x.id === m[1]; })[0]; if (c) return c.title; }
    return T.ctx[ctx] || T.ctx.all;
  }
  // موضع الحديث في قائمته والسابق والتالي: {ctx, i, n, prev, next}
  function place(id, ctx) {
    var list = ctx === 'q' ? Promise.resolve(last ? last.hits.slice(0, last.nMain).map(function (h) { return h.id; }) : [])
      : ctx === 'fav' ? getHas(favs()).then(favIds) : null;
    return (list ? list.then(function (ids) {
      var i = ids.indexOf(id); return { i: i, n: ids.length, prev: i > 0 ? ids[i - 1] : null, next: i >= 0 && i + 1 < ids.length ? ids[i + 1] : null };
    }) : call('near', { lang: lang, ctx: ctx, near: id })).then(function (r) {
      // لم يعد في قائمته (أُزيل من المفضلة، أو لا نتائج بحث مفتوحة): موضعه بين جميع الأحاديث
      if (r.i < 0 && ctx !== 'all' && (ctx !== 'q' || !last)) return place(id, 'all');
      r.ctx = ctx; return r;
    });
  }
  var readSeq = 0;
  function renderRead(id, ctx) {
    var my = ++readSeq, box = V.read; box.textContent = ''; box.appendChild(el('p', 'hint', T.loading));
    // في الصفحة التركية: نتيجة بحث عربي قد لا تكون لها ترجمة، فيُطلب نصها العربي أيضًا
    var need = lang === 'ar' ? ['ar'] : (ctx === 'q' && last && last.qlang === 'ar' ? ['tr', 'ar'] : ['tr']);
    return Promise.all([call('docs', { ids: [id], need: need }), place(id, ctx)]).then(function (got) {
      if (my !== readSeq) return;
      var r = got[0][0] || {}, e = { id: id, ar: r.ar || null, tr: r.tr || null, got: {} }, at = got[1], i = at.i;
      box.textContent = ''; ctx = at.ctx;
      setTab(ctxTab(ctx));
      if (!e.ar && !e.tr) { head(box, T.notFound, null, ctxBack(ctx)); return; }
      var bar = el('div', 'hadrbar');
      var bk = el('a', 'hadback', ctxName(ctx)); bk.href = ctxBack(ctx); bk.insertAdjacentHTML('afterbegin', PREV_I); bar.appendChild(bk);
      if (i >= 0) bar.appendChild(el('span', 'pos', T.pos(i + 1, at.n)));
      box.appendChild(bar);
      // الحديث بلغة الصفحة، ويمكن عرضه باللغة الأخرى في مكانه دون مغادرة الصفحة (يُحمَّل ملفها عند أول طلب)
      var other = lang === 'ar' ? 'tr' : 'ar', view = lang, cd = null;
      var acts = el('div', 'hadacts'); acts.appendChild(favBtn(id));
      var cp = iconBtn('hadcopy', ICON.copy, T.copy); cp.onclick = function () { doCopy(copyText(e, view)); }; acts.appendChild(cp);
      var tb = iconBtn('hadtrans', ICON.lang, T.trans); acts.appendChild(tb);
      var tnote = el('p', 'hint hadtnote'); tnote.hidden = true;
      function paint() {
        var nc = card(e, null, false, 0, view); if (!nc) return;
        nc.classList.add('hadread');
        if (cd) cd.replaceWith(nc); else box.appendChild(nc);
        cd = nc; cd.insertBefore(tnote, cd.querySelector('details') || null); cd.insertBefore(acts, tnote);
        tb.querySelector('span').textContent = view === lang ? T.trans : T.transBack;
        if (view !== lang) tb.setAttribute('data-on', ''); else tb.removeAttribute('data-on');
      }
      tb.onclick = function () {
        tnote.hidden = true;
        if (view !== lang) { view = lang; paint(); return; }
        tb.disabled = true;
        call('docs', { ids: [id], need: [other] }).then(function (rr) {
          tb.disabled = false;
          var d = rr[0] && rr[0][other];
          if (!d) { tnote.textContent = T.noTrans; tnote.hidden = false; return; }
          e[other] = d; view = other; paint(); keepOffline(other);
        }).catch(function () { tb.disabled = false; tnote.textContent = T.noTrans; tnote.hidden = false; });
      };
      paint();
      var nav = el('nav', 'hadpn'); nav.setAttribute('aria-label', T.prev + ' / ' + T.next);
      // السابق والتالي يستبدلان موضع القراءة في السجلّ، فزرّ الرجوع يعيد إلى القائمة لا إلى كل حديث قُرئ
      function pn(to, label, icon, cls) {
        var a = el('a', 'btn ghost ' + cls);
        if (to) {
          a.href = '#h/' + to + '/' + ctx;
          a.setAttribute('data-rep', '');   // يستبدل موضع القراءة (انظر معالج الضغط في التوجيه)
        } else { a.setAttribute('aria-disabled', 'true'); a.tabIndex = -1; }
        if (cls === 'prev') { a.insertAdjacentHTML('afterbegin', icon); a.appendChild(el('span', '', label)); }
        else { a.appendChild(el('span', '', label)); a.insertAdjacentHTML('beforeend', icon); }
        return a;
      }
      nav.appendChild(pn(at.prev, T.prev, PREV_I, 'prev')); nav.appendChild(pn(at.next, T.next, NEXT_I, 'next'));
      box.appendChild(nav);
      store(LK, { id: id, ctx: ctx });
      var h3 = box.querySelector('h3'); if (h3) { h3.tabIndex = -1; h3.focus({ preventScroll: true }); }
      keepOffline(lang);
    }).catch(function () { if (my !== readSeq) return; box.textContent = ''; box.appendChild(el('p', 'hadempty', s.fail)); });
  }

  // ------------------------------------------------ التوجيه بعنوان الصفحة (#search، #browse، #fav، #h/المعرّف/السياق)
  var curView = 'search', ready = false, failed = false, curKey = '#search', scrollAt = {}, wantY = null, browseSeq = 0;
  // الباحث يحفظ مواضع التمرير لكل قسم بنفسه، فلا يعيد المتصفح التمرير عند الرجوع قبل أن تُرسم القائمة
  try { history.scrollRestoration = 'manual'; } catch (x) {}
  function savedY() { return window.__nav ? window.__nav.y() : null; }
  function setTab(tv) {
    Array.prototype.forEach.call(tabs.querySelectorAll('a'), function (a) {
      if (a.getAttribute('data-v') === tv) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
  }
  function show(v, key) {
    if (curView !== 'read') scrollAt[curKey] = window.scrollY;   // يُحفظ موضع القائمة قبل مغادرتها
    curView = v; curKey = key;
    Object.keys(V).forEach(function (k) { if (V[k]) V[k].hidden = k !== v; });
    if (v !== 'read') setTab(v);
    document.body.classList.toggle('had-reading', v === 'read');
    syncTop();
    if (v !== 'search') showWide(false); else showWide(!inlineWide);
  }
  // العودة إلى قائمة سبق عرضها: لا يُعاد رسمها، ويُرجَع إلى آخر حديث قُرئ منها أو إلى موضعها
  function restore(box, key) {
    var lr = store(LK), row = lr && typeof lr.id === 'string' && box.querySelector('a[href^="#h/' + lr.id + '/"]');
    if (row) row.scrollIntoView({ block: 'center' }); else window.scrollTo(0, scrollAt[key] || savedY() || 0);
  }
  // ما يصل فورًا يُرسم بلا وميض، وما يتأخر يسبقه «جارٍ التحميل…»
  function patient(box, p) {
    var t = setTimeout(function () { waitMsg(box); }, 150);
    return p.then(function (r) { clearTimeout(t); return r; }, function (e) { clearTimeout(t); throw e; });
  }
  function waitMsg(box) { box.textContent = ''; box.appendChild(el('p', 'hint', failed ? T.failT : T.loading)); }
  function route() {
    var h = location.hash, m;
    if ((m = /^#h\/(\d{1,7})(?:\/(all|fav|q|c\d{1,6}))?$/.exec(h))) {
      show('read', h);
      if (!ready) { waitMsg(V.read); return; }
      var ctx = m[2] || 'all';
      (/^c/.test(ctx) ? loadCats() : Promise.resolve()).then(function () { return renderRead(m[1], ctx); })
        .then(function () { window.scrollTo(0, 0); });
      return;
    }
    if ((m = /^#browse(?:\/(all|c(\d{1,6})(\/all)?))?$/.exec(h))) {
      show('browse', h);
      if (!ready) { waitMsg(V.browse); V.browse.removeAttribute('data-key'); return; }
      if (V.browse.getAttribute('data-key') === h) { restore(V.browse, h); return; }
      var cid = m[1] === 'all' ? 'all' : m[2] || null, now = ++browseSeq;
      V.browse.removeAttribute('data-key');
      patient(V.browse, loadCats().then(function () { return browseRows(cid, !!m[3]); })).then(function (rows) {
        if (now !== browseSeq) return;
        renderBrowse(cid, !!m[3], rows); if (!catFailed) V.browse.setAttribute('data-key', h);
        if (savedY() != null) restore(V.browse, h); else window.scrollTo(0, 0);
        keepOffline(lang);
      }, function () { if (now === browseSeq) { V.browse.textContent = ''; V.browse.appendChild(el('p', 'hadempty', s.fail)); } });
      return;
    }
    if (h === '#fav') {
      show('fav', h);
      if (!ready) { waitMsg(V.fav); return; }
      var y = scrollAt[h] || 0;
      renderFav().then(function () { if (curView !== 'fav') return; restore(V.fav, h); if (!store(LK)) window.scrollTo(0, y); keepOffline(lang); });
      return;
    }
    show('search', '#search');
    var hs = history.state && history.state.hq;
    if (ready && hs && q.value !== hs && !(last && last.q === hs)) { q.value = hs; wantY = savedY(); run(); return; }
    renderTop();
    window.scrollTo(0, scrollAt['#search'] || savedY() || 0);
  }
  // سجل الرجوع في الباحث هرمي كالتطبيقات: النزول (باب ← باب فرعي ← قائمة ← حديث) يضيف موضعًا، فزرّ الرجوع
  // في الجهاز يصعد خطوة خطوة حتى التصنيفات ثم يخرج من الباحث. التبديل بين الأقسام الثلاثة (البحث، التصفح، المفضلة)
  // والسابق والتالي يستبدل ولا يضيف. وزرّ «رجوع» داخل الصفحة يرجع في السجل نفسه إن كان الموضع قبله، فيتّسق مع زر الجهاز.
  var N = window.__nav;
  function catOf(id) { return CAT ? CAT.cats.filter(function (x) { return x.id === id; })[0] : null; }
  function parentOf(h) {
    var m;
    if ((m = /^#h\/\d{1,7}(?:\/(all|fav|q|c\d{1,6}))?$/.exec(h))) return ctxBack(m[1] || 'all');
    if ((m = /^#browse\/c(\d{1,6})\/all$/.exec(h))) return '#browse/c' + m[1];
    if ((m = /^#browse\/c(\d{1,6})$/.exec(h))) { var c = catOf(m[1]); return c && c.parent ? '#browse/c' + c.parent : '#browse'; }
    if (h === '#browse/all') return '#browse';
    return null;
  }
  function isUp(t, h) { for (var g = 0, p = parentOf(h); p && g < 20; g++, p = parentOf(p)) if (p === t) return true; return false; }
  function go(h, how) {
    var curH = location.hash || '#search';
    if (h === curH) return;
    if (N && how !== 'rep') {
      var j = N.find(location.pathname + location.search + h, true);
      if (j < 0 && h === '#search') j = N.find(location.pathname + location.search, true);
      if (j >= 0 && N.same(j)) { N.go(j); return; }
    }
    var lateral = how === 'rep' || /^#(search|browse|fav)$/.test(h) || isUp(h, curH);
    try {
      if (N) { if (lateral) N.rep(h); else N.push(h); }
      else history.replaceState(history.state, '', h);
    } catch (x) { location.hash = h; return; }
    route();
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target) return;
    var h = a.getAttribute('href');
    if (/^(\.\/)?hadith\.html$/.test(h)) h = '#search';    // «الباحث الحديثي» في الشريط وأنت فيه: الرجوع إلى البحث
    if (!/^#(h\/|browse|fav$|search$)/.test(h)) return;
    e.preventDefault();
    go(h, a.hasAttribute('data-rep') ? 'rep' : '');
  }, true);
  window.addEventListener('hashchange', route);
  function afterBoot() { ready = true; failed = false; route(); }
  // حُدِّثت بيانات الموسوعة على الخادم والصفحة مفتوحة: يُعاد المعروض كله من البيانات الجديدة، فلا يختلط إصداران
  function dataChanged(man) {
    meta = { ar: man.files.ar, tr: man.files.tr }; ROW.clear(); HAS.clear(); DAY = null; CAT = null; catTried = false;
    V.browse.removeAttribute('data-key'); topBox.textContent = '';
    if (last) { last = null; run(); }
    route();
  }
  function bootFailed() { failed = true; if (curView !== 'search') route(); }

  form.addEventListener('submit', function (e) { e.preventDefault(); run(); q.blur(); });
  var tm;
  q.addEventListener('input', function () { clearTimeout(tm); tm = setTimeout(run, 300); });
  say(s.loading);
  route();
  boot();
})();

// حجم الخط في الباحث الحديثي: أزرار تصغير وتكبير تُحفظ على الجهاز، وتؤثر في النتائج والتصفح والمفضلة وصفحة القراءة
(function () {
  "use strict";
  var box = document.getElementById('hadZoom'); if (!box) return;
  var STEPS = [0.8, 0.9, 1, 1.12, 1.25, 1.4], KEY = 'wt.had.z', i = 2, main = document.getElementById('main');
  try { var v = parseInt(localStorage.getItem(KEY), 10); if (v >= 0 && v < STEPS.length) i = v; } catch (e) {}
  var bs = box.querySelectorAll('button');
  function apply() {
    main.style.setProperty('--hz', String(STEPS[i]));
    bs[0].disabled = i === 0; bs[1].disabled = i === STEPS.length - 1;
    box.setAttribute('data-z', String(STEPS[i]));
  }
  box.addEventListener('click', function (e) {
    var b = e.target.closest('button[data-z]'); if (!b || b.disabled) return;
    i = Math.max(0, Math.min(STEPS.length - 1, i + parseInt(b.getAttribute('data-z'), 10)));
    try { localStorage.setItem(KEY, String(i)); } catch (e2) {}
    apply();
  });
  apply();
})();
