/* وتواصوا بالحق · shared page behaviour */
(function () {
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const AR = document.documentElement.lang === 'ar';
  const num = n => String(n);
  const T = AR ? {
    show: 'أظهر الجواب', hide: 'أخفِ الجواب', all: 'أظهر كل الأجوبة', none: 'أخفِ كل الأجوبة',
    soon: 'فيديو هذا الدرس يُضاف قريبًا',
    qOf: (i, n) => 'السؤال ' + i + ' من ' + n
  } : {
    show: 'Cevabı göster', hide: 'Cevabı gizle', all: 'Bütün cevapları göster', none: 'Bütün cevapları gizle',
    soon: 'Bu dersin videosu yakında eklenecek',
    qOf: (i, n) => 'Soru ' + i + ' / ' + n
  };

  /* ---- progress, kept on this device only ---- */
  const PKEY = 'wt.progress.v1', TOOLS = ['text', 'slides', 'map', 'qa', 'quiz'];
  const P = {
    get() { try { return JSON.parse(localStorage.getItem(PKEY)) || {}; } catch (e) { return {}; } },
    set(o) { try { localStorage.setItem(PKEY, JSON.stringify(o)); } catch (e) {} },
    mark(n, k, extra) { const o = P.get(), l = o[n] = o[n] || {}; if (k) l[k] = 1; if (extra) Object.assign(l, extra); P.set(o); },
    unmark(n, k) { const o = P.get(); if (o[n]) { delete o[n][k]; P.set(o); } }
  };
  const TP = AR ? {
    done: (c, n) => 'أنجزت ' + num(c) + ' من ' + num(n) + ' أدوات في هذا الدرس',
    short: (c, n) => 'أنجزت ' + num(c) + ' من ' + num(n),
    complete: '✓ أتممتَ هذا الدرس',
    best: (s, t) => 'أفضل نتيجة: ' + num(s) + ' من ' + num(t),
    resetQ: 'هل تريد مسح تقدّمك المحفوظ على هذا الجهاز؟'
  } : {
    done: (c, n) => 'Bu derste ' + n + ' araçtan ' + c + ' tanesi tamamlandı',
    short: (c, n) => c + '/' + n + ' tamamlandı',
    complete: '✓ Bu dersi tamamladınız',
    best: (s, t) => 'En iyi sonuç: ' + s + '/' + t,
    resetQ: 'Bu cihazda kayıtlı ilerlemeniz silinsin mi?'
  };
  const toolOf = a => {
    const u = new URL(a.getAttribute('href'), location.href);
    let m = /\/([lf])(\d+)\/(text|slides|qa|quiz)\.html$/.exec(u.pathname); if (m) return [String((m[1] === 'f' ? 100 : 0) + +m[2]), m[3]];
    m = /map\.html$/.test(u.pathname) && /^#l(\d+)$/.exec(u.hash); return m ? [m[1], 'map'] : null;
  };
  function paint() {
    const o = P.get();
    $$('a.chip, a.tool').forEach(a => {
      const k = toolOf(a); if (!k) return;
      const l = o[k[0]] || {};
      a.classList.toggle('done', !!l[k[1]]);
      if (k[1] === 'quiz' && a.classList.contains('tool')) {
        let b = a.querySelector('.best');
        if (l.best) { if (!b) { b = document.createElement('span'); b.className = 'best'; a.querySelector('.ic + span').appendChild(b); } b.textContent = TP.best(l.best[0], l.best[1]); }
        else if (b) b.remove();
      }
    });
    $$('.lprog[data-lesson], .prog[data-lesson]').forEach(e => {
      const l = o[e.dataset.lesson] || {}, c = TOOLS.filter(k => l[k]).length;
      e.hidden = !c && !l.lesson;
      e.innerHTML = (l.lesson ? `<span class="lesson-ok">${TP.complete}</span>` : '') +
        (c ? `<span class="pbar"><i style="width:${100 * c / TOOLS.length}%"></i></span><span>${(e.classList.contains('lprog') ? TP.short : TP.done)(c, TOOLS.length)}</span>` : '');
    });
    $$('.donebtn[data-done]').forEach(b => {
      const [n, k] = b.dataset.done.split(':'), on = !!(o[n] || {})[k];
      b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); b.textContent = on ? b.dataset.on : b.dataset.off;
    });
    $$('.lrow').forEach(r => { const p = r.querySelector('.lprog'); r.classList.toggle('complete', !!(p && (o[p.dataset.lesson] || {}).lesson)); });
    journey(o); seriesPath(o);
    const r = $('#progReset'); if (r) r.hidden = !Object.keys(o).length;
  }
  /* صفحة الدرس: محطات الطريق الأربع (اقرأ، راجع، أجب، اختبر) وزرّ «تابع» يُحسبان من تقدّم الطالب المحفوظ على جهازه */
  function journey(o) {
    const J = $('.hxj'), m = $('main[data-lesson]'); if (!J || !m) return;
    const l = o[m.dataset.lesson] || {}, d = J.dataset;
    const sts = $$('.hxst'), ord = [];
    let cur = -1, fin = 0, any = false;
    sts.forEach((st, i) => {
      const as = $$('a.tool', st).filter(a => toolOf(a)), ks = as.map(a => toolOf(a)[1]);
      const c = ks.filter(k => l[k]).length, n = ks.length; if (c) any = true;
      const full = n > 0 && c === n; if (full) fin++; else if (cur < 0) cur = i;
      st.dataset.state = full ? 'done' : 'todo'; st._c = c; st._n = n;
      as.forEach(a => { if (!l[toolOf(a)[1]]) ord.push(a); });
    });
    sts.forEach((st, i) => {
      if (i === cur) st.dataset.state = 'here';
      const t = $('.stat', st), q = st.dataset.state, e = t.dataset;
      t.textContent = q === 'done' ? e.done : (st._c ? e.here.replace('{c}', num(st._c)).replace('{n}', num(st._n)) : e.none);
      const nd = $('li[data-st="' + i + '"]', J); if (nd) nd.dataset.state = q;
    });
    const h = $('.hint', J);
    if (h) h.textContent = !sts.length ? '' : fin === sts.length ? d.h2 : !any ? d.h0
      : d.h1.replace('{k}', num(fin)).replace('{m}', num(sts.length)).replace('{c}', $('li[data-st="' + cur + '"] b', J).textContent);
    const g = $('.hxgo'); if (!g) return;
    /* كلمة «ابدأ» أو «تابع» على أول أداة لم ينهها الطالب، في قائمة الهاتف */
    const nx = $('.hxst .nxt') || Object.assign(document.createElement('span'), { className: 'nxt' });
    nx.hidden = !ord[0]; nx.textContent = any ? g.dataset.g1 : g.dataset.g0;
    if (ord[0]) ord[0].appendChild(nx);
    const a = ord[0] || $('.hxst a.tool'), k = toolOf(a)[1], lab = d['l' + k[0].toUpperCase() + k.slice(1)];
    g.href = a.href;
    $('span', g).textContent = (ord[0] ? (any ? g.dataset.g1 : g.dataset.g0) : g.dataset.g2) + ': ' + lab;
  }
  /* صفحة السلسلة: شريط دروسها (أتممتَ كم؟) وزرّ «تابع» إلى أول درس لم يُنهِه الطالب */
  function seriesPath(o) {
    const J = $('.hxsj'); if (!J) return;
    const lis = $$('li[data-lesson]', J), d = J.dataset; let fin = 0, cur = null;
    lis.forEach(li => {
      const ok = !!(o[li.dataset.lesson] || {}).lesson;
      if (ok) fin++; else if (!cur) cur = li;
      li.dataset.state = ok ? 'done' : (li === cur ? 'here' : 'todo');
    });
    const h = $('.hint', J);
    if (h) h.textContent = !fin ? d.h0 : cur ? d.h1.replace('{k}', num(fin)).replace('{m}', num(lis.length)) : d.h2;
    const g = $('.hxgo'); if (!g || !lis.length) return;
    const t = cur || lis[lis.length - 1], any = fin > 0 || Object.keys(o).some(k => lis.some(li => li.dataset.lesson === k));
    g.href = $('a', t).href;
    $('span', g).textContent = (cur ? (any ? d.g1 : d.g0) : d.g2) + ': ' + t.dataset.t;
  }
  /* the student presses «I finished» themselves; pressing again undoes it */
  $$('.donebtn[data-done]').forEach(b => b.addEventListener('click', () => {
    const [n, k] = b.dataset.done.split(':');
    if ((P.get()[n] || {})[k]) P.unmark(n, k); else P.mark(n, k);
    paint();
  }));
  paint();
  addEventListener('pageshow', paint);
  const rb = $('#progReset');
  if (rb) rb.addEventListener('click', () => { if (confirm(TP.resetQ)) { try { localStorage.removeItem(PKEY); } catch (e) {} paint(); } });

  /* ---- font size for reading, remembered ---- */
  const FS = [.9, 1, 1.12, 1.25, 1.4];
  if ($('.fs-ctl')) {
    let i = 1; try { const v = localStorage.getItem('wt.fs'); if (v !== null && FS[+v]) i = +v; } catch (e) {}
    const apply = () => {
      document.documentElement.style.setProperty('--fs', FS[i]);
      $$('.fs-ctl [data-fs]').forEach(b => { b.disabled = +b.dataset.fs < 0 ? i === 0 : i === FS.length - 1; });
    };
    apply();
    $$('.fs-ctl').forEach(c => c.addEventListener('click', e => {
      const b = e.target.closest('[data-fs]'); if (!b) return;
      i = Math.max(0, Math.min(FS.length - 1, i + +b.dataset.fs));
      try { localStorage.setItem('wt.fs', i); } catch (err) {}
      apply();
    }));
  }

  /* ---- install as an app ---- */
  const cta = $('#appCta');
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  if (cta && !standalone) {
    let ev = null;
    addEventListener('beforeinstallprompt', e => { e.preventDefault(); ev = e; cta.hidden = false; $('#installBtn').hidden = false; });
    $('#installBtn').addEventListener('click', async () => { if (!ev) return; ev.prompt(); try { await ev.userChoice; } catch (e) {} ev = null; cta.hidden = true; });
    addEventListener('appinstalled', () => { cta.hidden = true; });
    /* iPadOS Safari presents itself as a Mac by default; a Mac with a touch screen is an iPad */
    const iOS = /iphone|ipad|ipod/i.test(navigator.userAgent) || (/macintosh/i.test(navigator.userAgent) && navigator.maxTouchPoints > 1);
    if (iOS && !/crios|fxios|edgios/i.test(navigator.userAgent)) {
      const b = $('#iosBtn'), d = $('#iosDlg');
      if (b && d) {
        cta.hidden = false; b.hidden = false;
        b.addEventListener('click', () => d.showModal());
        $('#iosDlgX').addEventListener('click', () => d.close());
      }
    }
  }

  /* ---- video: show a calm placeholder when the file is not uploaded yet ---- */
  $$('.player video').forEach(v => {
    const fail = () => {
      const box = v.closest('.player'); if (!box || box.querySelector('.soon')) return;
      const s = document.createElement('div'); s.className = 'soon';
      const poster = v.getAttribute('poster');
      if (poster) {
        s.classList.add('has-poster');
        s.style.backgroundImage = 'linear-gradient(rgba(15,46,42,0) 55%, rgba(15,46,42,.9)), url("' + poster + '")';
        s.innerHTML = '<span class="cap">' + (box.dataset.soon || T.soon) + '</span>';
      } else s.innerHTML = '<div>' + (box.dataset.logo ? '<img src="' + box.dataset.logo + '" alt="">' : '') + (box.dataset.soon || T.soon) + '</div>';
      box.appendChild(s); v.hidden = true;
    };
    const src = v.querySelector('source');
    const url = () => v.currentSrc || v.getAttribute('src') || (src && src.getAttribute('src'));
    // "coming soon" only when the file really is not on the site (404); a weak connection must not hide a video that exists
    const check = () => fetch(url(), { method: 'HEAD', cache: 'no-store' }).then(r => { if (r.status === 404) fail(); }).catch(() => {});
    let retry = false;
    const onErr = () => {
      check();
      if (retry) return; retry = true;           // try again when the student taps the video or the connection returns
      const again = () => { removeEventListener('online', again); v.removeEventListener('pointerdown', again); retry = false; if (v.error || v.networkState === 3) v.load(); };
      addEventListener('online', again); v.addEventListener('pointerdown', again);      // a video that failed gets no «click»
    };
    v.addEventListener('error', onErr, true);
    if (src) src.addEventListener('error', onErr);
    // no connection: it may have failed before this script ran (3 = no source). Every video is also 3 in its first instant, so look when the page has loaded
    addEventListener('load', () => { if (v.networkState === 3 && !retry) onErr(); });
    const start = () => { if (v.dataset.near !== undefined) v.preload = 'metadata'; if (v.dataset.check !== undefined) check(); };
    // data-near (the teaser, at the bottom of the home page): nothing of the video is downloaded until the reader comes near it
    if (v.dataset.near === undefined || !('IntersectionObserver' in window)) { start(); return; }
    const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); start(); } }, { rootMargin: '800px' });
    io.observe(v);
  });

  /* ---- summary image dialog ---- */
  const dlg = $('#dlg');
  if (dlg) {
    $$('[data-img]').forEach(b => b.addEventListener('click', e => {
      e.preventDefault();
      $('#dlgImg').src = b.dataset.img; $('#dlgImg').alt = b.dataset.title || ''; $('#dlgT').textContent = b.dataset.title || '';
      const dl = $('#dlgDl'); if (dl) dl.href = b.dataset.img;
      try { dlg.showModal(); } catch (err) { dlg.setAttribute('open', ''); }
    }));
    $('#dlgX').addEventListener('click', () => dlg.close ? dlg.close() : dlg.removeAttribute('open'));
    dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
  }

  /* ---- Q & A: reveal answers; a button switches the questions between Arabic and Turkish in place ---- */
  if ($$('.qcard').length) {
    const TT = {
      ar: { show: 'أظهر الجواب', hide: 'أخفِ الجواب', all: 'أظهر كل الأجوبة', none: 'أخفِ كل الأجوبة', name: 'العربية' },
      tr: { show: 'Cevabı göster', hide: 'Cevabı gizle', all: 'Bütün cevapları göster', none: 'Bütün cevapları gizle', name: 'Türkçe' }
    };
    let qlang = AR ? 'ar' : 'tr';
    const cards = () => $$('.qcard');
    const setOne = (c, open) => {
      const a = c.querySelector('.qa-a'), b = c.querySelector('.rev');
      a.hidden = !open; b.textContent = open ? TT[qlang].hide : TT[qlang].show; b.setAttribute('aria-expanded', open);
    };
    const bind = () => cards().forEach(c => c.querySelector('.rev').addEventListener('click', () => setOne(c, c.querySelector('.qa-a').hidden)));
    cards().forEach(c => setOne(c, false)); bind();
    const all = $('#qaAll');
    const allLabel = () => { if (all) all.textContent = cards().some(c => c.querySelector('.qa-a').hidden) ? TT[qlang].all : TT[qlang].none; };
    if (all) all.addEventListener('click', () => {
      const open = cards().some(c => c.querySelector('.qa-a').hidden);
      cards().forEach(c => setOne(c, open)); allLabel();
    });
    const tools = $('.qa-tools'), link = $('a.lang[hreflang]');
    if (tools && link) {
      const wrap = cards()[0].closest('.wrap') || document.body;
      const snap = () => ({ hint: ($('.hint', wrap) || {}).innerHTML, count: ($('.count', tools) || {}).innerHTML, groups: $$('.qgroup', wrap).map(g => g.innerHTML) });
      const V = { [qlang]: snap() };
      const btn = document.createElement('button');
      btn.type = 'button'; btn.className = 'btn line qalang'; btn.id = 'qaLang';
      const label = () => { const o = qlang === 'ar' ? 'tr' : 'ar'; btn.textContent = TT[o].name; btn.lang = o; };
      label(); tools.appendChild(btn);
      async function load(to) {
        if (V[to]) return true;
        try {
          const h = await fetch(link.href).then(r => { if (!r.ok) throw 0; return r.text(); });
          const d = new DOMParser().parseFromString(h, 'text/html');
          const gs = $$('.qgroup', d), mine = $$('.qgroup', wrap);
          /* only switch when both pages hold the same questions, group by group */
          if (gs.length !== mine.length || gs.some((g, i) => $$('.qcard', g).length !== $$('.qcard', mine[i]).length)) return false;
          V[to] = { hint: ($('.hint', d) || {}).innerHTML, count: ($('.qa-tools .count', d) || {}).innerHTML, groups: gs.map(g => g.innerHTML) };
          return true;
        } catch (e) { return false; }
      }
      btn.addEventListener('click', async () => {
        const to = qlang === 'ar' ? 'tr' : 'ar';
        btn.disabled = true; const ok = await load(to); btn.disabled = false;
        if (!ok) { btn.hidden = true; return; }
        /* keep the student's place: which answers are open, and the question at the top of the screen */
        const cs = cards(), open = cs.map(c => !c.querySelector('.qa-a').hidden);
        const k = Math.max(0, cs.findIndex(c => c.getBoundingClientRect().bottom > 80)), top = cs[k].getBoundingClientRect().top;
        qlang = to; const v = V[to];
        const hint = $('.hint', wrap); if (hint && v.hint != null) hint.innerHTML = v.hint;
        const cnt = $('.count', tools); if (cnt && v.count != null) cnt.innerHTML = v.count;
        $$('.qgroup', wrap).forEach((g, i) => { g.innerHTML = v.groups[i]; });
        wrap.lang = to; wrap.dir = to === 'ar' ? 'rtl' : 'ltr';
        bind(); cards().forEach((c, i) => setOne(c, !!open[i])); allLabel(); label();
        const c2 = cards()[k]; if (c2) window.scrollBy(0, c2.getBoundingClientRect().top - top);
      });
    }
  }

  /* ---- table of contents: highlight the section in view ---- */
  const toc = $$('.toc a[href^="#"]');
  if (toc.length && 'IntersectionObserver' in window) {
    const map = new Map(toc.map(a => [decodeURIComponent(a.getAttribute('href').slice(1)), a]));
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      toc.forEach(a => a.classList.remove('on'));
      const a = map.get(e.target.id); if (a) a.classList.add('on');
    }), { rootMargin: '-20% 0px -70% 0px' });
    map.forEach((a, id) => { const h = document.getElementById(id); if (h) io.observe(h); });
    $$('.toc details a').forEach(a => a.addEventListener('click', () => { const d = a.closest('details'); if (d && innerWidth < 960) d.open = false; }));
  }

  /* ---- standalone quiz ---- */
  const qz = $('#quiz');
  if (qz && window.LESSONS) {
    /* one lesson's quiz, or — on the section's whole quiz — questions drawn from every published lesson, shuffled.
       A button switches the quiz between Arabic and Turkish in place: same question, same answer, same score. */
    const ALL = qz.dataset.lesson === 'all';
    const HERE = AR ? 'ar' : 'tr', DATA = { [HERE]: window.LESSONS };
    const norm = A => A.forEach((x, i) => { if (x.n == null) x.n = i + 1; if (!x.series) x.series = 'taghut'; });
    norm(window.LESSONS);
    let lang = HERE;
    const LS = () => DATA[lang];
    const li0 = ALL ? 0 : Math.max(0, window.LESSONS.findIndex(x => x.n === +qz.dataset.lesson));
    /* questions are kept as references (lesson index, question index), so either language can show the same one */
    const pick = () => {
      const pool = [];
      window.LESSONS.forEach((x, li) => { if (x.series === (qz.dataset.series || 'taghut')) (x.quiz || []).forEach((_, k) => pool.push([li, k])); });
      for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }
      return pool.slice(0, Math.min(+qz.dataset.count || 15, pool.length));
    };
    let Q = ALL ? pick() : (window.LESSONS[li0].quiz || []).map((_, k) => [li0, k]);
    const item = r => LS()[r[0]].quiz[r[1]];
    const U = () => LS()[li0].ui;
    const isAr = () => lang === 'ar';
    const dg = n => String(n);
    let qi = 0, score = 0, wrong = [], done = false, chosen = -1;
    const card = $('#qcard'), res = $('#qres');
    function render() {
      const u = U(), it = item(Q[qi]), LET = u.letters || ['A', 'B', 'C', 'D'];
      $('#qprog').textContent = u.qOf(u.digits(qi + 1), u.digits(Q.length));
      $('#qscoreNow').textContent = (isAr() ? 'الصحيح: ' : 'Doğru: ') + dg(score);
      $('#qbar').style.width = (100 * qi / Q.length) + '%';
      $('#qtext').textContent = it.q;
      $('#qopts').innerHTML = it.o.map((t, i) => `<button class="qopt" data-i="${i}"><span class="ql">${LET[i]}</span><span>${t}</span></button>`).join('');
      $$('#qopts .qopt').forEach(b => b.onclick = () => answer(+b.dataset.i));
      $('#qfb').innerHTML = ''; $('#qnext').hidden = true; card.hidden = false; res.hidden = true;
      if (done) show();
    }
    function show() {
      const u = U(), it = item(Q[qi]), ok = chosen === it.a;
      $$('#qopts .qopt').forEach((b, k) => { b.disabled = true; if (k === it.a) b.classList.add('right'); else if (k === chosen) b.classList.add('bad'); });
      $('#qfb').innerHTML = `<p class="${ok ? 'ok' : 'no'}">${ok ? u.correct : u.wrong}</p><p>${it.x}</p>`;
      const n = $('#qnext'); n.textContent = qi + 1 < Q.length ? u.next : u.finish; n.hidden = false;
    }
    function answer(i) {
      if (done) return; done = true; chosen = i;
      if (i === item(Q[qi]).a) score++; else wrong.push(qi);
      $('#qscoreNow').textContent = (isAr() ? 'الصحيح: ' : 'Doğru: ') + dg(score);
      show(); $('#qnext').focus();
    }
    /* the new question is on the screen; and for the keyboard and screen reader (the pressed button is gone) stand on it, not at the top of the page */
    const toQ = () => { const q = $('#qtext'); q.tabIndex = -1; q.focus({ preventScroll: true }); qz.scrollIntoView({ block: 'start' }); };
    $('#qnext').onclick = () => { if (qi + 1 < Q.length) { qi++; done = false; chosen = -1; render(); toQ(); } else finish(true); };
    let finished = false;
    function finish(save) {
      finished = true;
      const u = U();
      card.hidden = true; res.hidden = false;
      $('#qbar').style.width = '100%';
      const pct = score / Q.length, r = 52, c = 2 * Math.PI * r;
      $('#qring').innerHTML = `<circle cx="60" cy="60" r="${r}" fill="none" stroke="var(--line2)" stroke-width="12"/><circle cx="60" cy="60" r="${r}" fill="none" stroke="var(--primary)" stroke-width="12" stroke-linecap="round" stroke-dasharray="${c * pct} ${c}" transform="rotate(-90 60 60)"/><text x="60" y="68" text-anchor="middle" font-size="26" font-weight="700" fill="currentColor" font-family="sans-serif">${isAr() ? dg(Math.round(pct * 100)) + '٪' : '%' + Math.round(pct * 100)}</text>`;
      $('#qscore').textContent = u.score(u.digits(score), u.digits(Q.length));
      $('#qmsg').textContent = score === Q.length ? u.great : score >= Q.length - 2 ? u.good : u.review;
      $('#qwrong').innerHTML = wrong.map(k => { const w = item(Q[k]); return `<li><b>${u.digits(k + 1)}.</b> ${w.q}<br><span class="ans">✓ ${w.o[w.a]}</span></li>`; }).join('');
      $('#qwrongT').hidden = !wrong.length;
      if (!save) return;
      const n = qz.dataset.lesson, prev = (P.get()[n] || {}).best;
      if (!prev || score / Q.length >= prev[0] / prev[1]) P.mark(n, null, { best: [score, Q.length] });
      paint();
      res.querySelector('button, a').focus();
    }
    $('#qretry').onclick = () => { if (ALL) Q = pick(); qi = 0; score = 0; wrong = []; done = false; chosen = -1; finished = false; render(); toQ(); };

    /* the language switch: the page carries its questions in the other language too (script#quizData, see lesson_data.py);
       the button is offered only if both languages hold the same questions with the same answers */
    const lb = $('#qlang'), OTH = window.LESSONS_OTHER;
    let L10N = {}; try { L10N = JSON.parse(qz.dataset.l10n || '{}'); } catch (e) {}
    const same = OTH && OTH.length === window.LESSONS.length && window.LESSONS.every((x, i) => (x.quiz || []).length === (OTH[i].quiz || []).length && (x.quiz || []).every((q, k) => q.a === OTH[i].quiz[k].a));
    if (lb && same && L10N.ar && L10N.tr) {
      norm(OTH); DATA[AR ? 'tr' : 'ar'] = OTH;
      const setChrome = () => {
        const T = L10N[lang], o = lang === 'ar' ? 'tr' : 'ar';
        qz.lang = lang; qz.dir = lang === 'ar' ? 'rtl' : 'ltr';
        lb.textContent = L10N[o].name; lb.lang = o;
        const set = (id, v) => { const e = document.getElementById(id); if (e && v) e.textContent = v; };
        set('qwrongT', T.wrongT); set('qretry', T.retry); set('qtoqa', T.toQA); set('qback', T.back); set('qbackHome', T.backHome);
      };
      lb.hidden = false;
      lb.onclick = () => {
        lang = lang === 'ar' ? 'tr' : 'ar'; setChrome();
        if (finished) finish(false); else render();
      };
    }
    render();
  }
})();

/* ---- library: remember the last lesson page opened, search, categories ---- */
(function () {
  const $ = s => document.querySelector(s), $$ = s => Array.from(document.querySelectorAll(s));
  const AR = document.documentElement.lang === 'ar', LKEY = 'wt.last.' + (AR ? 'ar' : 'tr');
  const num = n => String(n);
  const get = k => { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } };
  /* on a lesson page (l1/…, tr/l1/…) note where the student is */
  /* fiqh lessons (f1/ …) are numbered 101, 102 … in the stored progress */
  const m = /\/([lf])(\d+)\/([\w-]+\.html)?$/.exec(location.pathname);
  if (m) { try { localStorage.setItem(LKEY, JSON.stringify({ n: String((m[1] === 'f' ? 100 : 0) + +m[2]), p: m[1] + m[2] + '/' + (m[3] || 'index.html') })); } catch (e) {} }
  const dataEl = $('#libData'); if (!dataEl) return;
  const D = JSON.parse(dataEl.textContent), prog = get('wt.progress.v1') || {};
  const TOOLS = ['text', 'slides', 'map', 'qa', 'quiz'];
  /* continue where you stopped */
  const last = get(LKEY);
  if (last && D[last.n]) {
    $('#contT').textContent = D[last.n].t; $('#contW').textContent = D[last.n].w;
    $('#contA').href = last.p; $('#contBand').hidden = false;
  }
  /* each series card: how many of its published lessons the student completed */
  $$('.sprog[data-lessons]').forEach(e => {
    const ls = e.dataset.lessons.split(','), c = ls.filter(n => (prog[n] || {}).lesson).length;
    if (!c) return;
    e.hidden = false;
    e.innerHTML = `<span class="pbar"><i style="width:${100 * c / ls.length}%"></i></span><span>${AR ? 'أتممتَ ' + num(c) + ' من ' + num(ls.length) : c + '/' + ls.length + ' tamamlandı'}</span>`;
  });
  /* search + categories */
  const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ًͯ-ٰٟـ’'ʿ‘]/g, '')
    .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه').replace(/ı/g, 'i').replace(/\s+/g, ' ').trim();

  /* ---- searching inside the lessons themselves ----
     The same normalising as above, but one character at a time, keeping for each normalised character
     the place it came from. So a word is found however it is written (with the marks above the letters
     or without them), while the snippet is still shown as the lesson writes it.
     Each passage is normalised once (row[4], see loadIndex) and a search only looks its words up there; the places
     and the snippet are worked out for the hits shown, not for every passage at every key pressed. */
  /*<search>*/                                           /* this part alone is tested in tests/unit/search.test.mjs */
  const plainChar = c => c.toLowerCase().normalize('NFD').replace(/[̀-ًͯ-ٰٟـ’'ʿ‘]/g, '')
    .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه').replace(/ı/g, 'i');
  const seenChars = new Map();                           /* the same few hundred characters come back all the time */
  function normChar(c) { let v = seenChars.get(c); if (v === undefined) seenChars.set(c, v = plainChar(c)); return v; }
  /* the whole passage normalised: the letters that stay as they are (most of any text) are skipped, the others go through normChar */
  const flat = s => s.replace(/[^ -&(-@[-~\u0621\u0627\u0628\u062a-\u063a\u0641-\u0648\u064a\u060c\u061b\u061f\u00ab\u00bb]/g, c => normChar(c));
  function normMap(s) {
    let out = '', map = [];
    for (let i = 0; i < s.length; i++) { const c = normChar(s[i]); for (const ch of c) { out += ch; map.push(i); } }
    return [out, map];
  }
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  /* A passage is a hit when every word of the query is in it, in any order.
     Each of those words is then highlighted in the piece of the passage shown. */
  const wordsOf = t => t.split(' ').filter(w => w.length >= 2);
  const find = (rows, words) => words.length ? rows.filter(r => words.every(w => r[4].includes(w))) : [];
  function spansOf(nt, map, words) {
    const spans = [];
    for (const w of words) {
      let at = nt.indexOf(w), n = 0;
      if (at < 0) return null;
      while (at >= 0 && n < 12) {
        const last = map[at + w.length - 1];
        spans.push([map[at], (last == null ? map[at] : last) + 1, w.length]);
        n++; at = nt.indexOf(w, at + w.length);
      }
    }
    return spans.sort((a, b) => a[0] - b[0]);
  }
  function snippet(text, spans) {
    const main = spans.reduce((a, b) => (b[2] > a[2] ? b : a), spans[0]);   /* show around the longest word */
    const from = Math.max(0, main[0] - 70), to = Math.min(text.length, main[0] + 190);
    let out = '', at = from;
    for (const sp of spans) {
      if (sp[1] <= from || sp[0] >= to || sp[0] < at || sp[1] > to) continue;   /* never highlight half a word at the edge */
      out += esc(text.slice(at, sp[0])) + '<mark>' + esc(text.slice(sp[0], Math.min(sp[1], to))) + '</mark>';
      at = Math.min(sp[1], to);
    }
    return (from ? '…' : '') + out + esc(text.slice(at, to)) + (to < text.length ? '…' : '');
  }
  const hitHTML = (row, title, words) => {
    const nm = normMap(row[3]);
    return `<li class="hit"><a href="${row[2]}"><span class="hw">${esc((title || '') + (row[1] ? ' · ' + row[1] : ''))}</span><span class="hs">${snippet(row[3], spansOf(nm[0], nm[1], words))}</span></a></li>`;
  };
  /*</search>*/
  const SHOW = 8;                                        /* hits shown before «show more» */
  let IDX = null, idxP = null, hits = [], hwords = [], hshown = SHOW;
  const inBand = $('#inBand'), hitsEl = $('#inHits'), moreB = $('#inMore'), countEl = $('#inCount');
  /* loaded once, at the first search; then every passage is normalised, a few milliseconds at a time so typing never waits.
     true when it is here; if it did not arrive it is asked for again at the next word typed, or when the connection returns */
  async function readIndex() {
    try {
      const rows = await (await fetch('search.json')).json();
      let t = performance.now();
      for (const r of rows) {
        r[4] = flat(r[3]);
        if (performance.now() - t > 8) { await new Promise(f => setTimeout(f)); t = performance.now(); }
      }
      IDX = rows;
    } catch (e) { idxP = null; }
    return !!IDX;
  }
  const loadIndex = () => idxP || (idxP = readIndex());
  function paintHits() {
    hitsEl.innerHTML = hits.slice(0, hshown).map(r => hitHTML(r, D[r[0]] && D[r[0]].t, hwords)).join('');
    moreB.hidden = hits.length <= hshown;
  }
  function searchIn(t) {
    hshown = SHOW; hwords = wordsOf(t); hits = IDX ? find(IDX, hwords) : [];
    if (inBand) {
      inBand.hidden = !hits.length;
      if (hits.length) { countEl.textContent = AR ? num(hits.length) + ' موضعًا' : hits.length + ' yer'; paintHits(); }
    }
    return hits.length;
  }
  if (moreB) moreB.addEventListener('click', () => { hshown += SHOW * 2; paintHits(); });
  let cat = '';
  const q = $('#libQ'), noRes = $('#noResult'), noText = noRes.textContent;
  const titles = new Map(), titleOf = e => { if (!titles.has(e)) titles.set(e, norm(e.dataset.q)); return titles.get(e); };
  /* «latest lessons» starts open; if the reader folds it, it stays folded (and opens by itself while searching) */
  const dd = $('#latestDD');
  if (dd) dd.addEventListener('toggle', () => { if (!norm(q.value || '')) dd.dataset.u = dd.open ? '1' : ''; });
  /* the search words and category are kept in this place of the Back history, so returning here
     (even after the browser reloaded the page) shows the same results at the same scroll position */
  const NV = window.__nav;
  let keepT = 0;
  function keep() { clearTimeout(keepT); keepT = setTimeout(() => { if (NV) NV.patch({ libq: q.value || '', libc: cat }); }, 250); }
  function apply() {
    keep();
    const t = norm(q.value || '');
    if (dd) dd.open = t ? true : dd.dataset.u === '1';
    /* while searching, the results come right under the search box: the other cards step aside */
    const lib = document.querySelector('main.lib'); if (lib) lib.classList.toggle('searching', !!t);
    let shown = 0;
    $$('.scard').forEach(c => { const ok = (!cat || c.dataset.cat === cat) && (!t || titleOf(c).includes(t)); c.hidden = !ok; if (ok) shown++; });
    let rowsShown = 0;
    $$('#latest .lrow').forEach(r => { const ok = !t || titleOf(r).includes(t); r.hidden = !ok; if (ok) rowsShown++; });
    $('#latest').hidden = !rowsShown;
    const inside = searchIn(t);
    /* while the lessons' text is still on its way, «no results» would not be true yet; the search is done again when it arrives */
    const wait = t.length >= 2 && !IDX;
    noRes.hidden = !!(shown || rowsShown || inside || wait); noRes.textContent = noText;
    if (wait) loadIndex().then(here => {
      if (norm(q.value || '') !== t) return;
      if (here) apply(); else { noRes.textContent = noRes.dataset.off; noRes.hidden = false; }
    });
  }
  $$('.cats button').forEach(b => b.addEventListener('click', () => {
    cat = b.dataset.cat; $$('.cats button').forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); }); apply();
  }));
  q.addEventListener('input', apply);
  addEventListener('online', () => { if (!IDX && norm(q.value || '').length >= 2) apply(); });
  const sv = history.state || {};
  if (sv.libq || sv.libc) {
    if (sv.libc) { const b = $$('.cats button').find(x => x.dataset.cat === sv.libc); if (b) b.click(); }
    q.value = sv.libq || ''; apply();
    const y = NV && NV.y(), back = () => { if (y != null) window.scrollTo(0, y); };
    back();
    if (norm(q.value).length >= 2) loadIndex().then(() => { apply(); back(); });
  }
})();

/* ---- weekly tasks: today's task, daily check-in, «I finished», and reminders that repeat until the student presses it ---- */
(function () {
  const box = document.querySelector('[data-remind]'); if (!box) return;
  /*<homecard> the build copies this part into the home page too, right after the card, with the homework of the last two
     weeks (today_band in build.py): the card is complete at the first paint, and nothing moves when tasks.json arrives */
  const $ = s => document.querySelector(s);
  const AR = document.documentElement.lang === 'ar', LANG = AR ? 'ar' : 'tr';
  const TS = JSON.parse(box.dataset.ts || '{}'), T = k => TS[k] || '';
  const ROOT = new URL(box.dataset.tasks, location.href).href.replace(/tasks\.json$/, ''), DKEY = 'wt.tasks.v1';
  const pad = n => String(n).padStart(2, '0');
  const iso = d => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  const TODAY = iso(new Date());
  const num = n => String(n);
  const L = o => o == null ? '' : typeof o === 'string' ? o : (o[LANG] || o.ar || '');
  /* a damaged value (null, or text where a list of days is expected) counts as nothing saved; f says what kind is expected */
  const ls = { get(k, f) { try { const v = JSON.parse(localStorage.getItem(k)); return v == null || (f !== null && typeof v !== typeof f) ? f : v; } catch (e) { return f; } },
               set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const fmt = new Intl.DateTimeFormat(AR ? 'ar-u-nu-latn' : 'tr-TR', { weekday: 'long', day: 'numeric', month: 'long' });
  const dayName = s => { const [y, m, d] = s.split('-').map(Number); return fmt.format(new Date(y, m - 1, d)); };
  const link = (href, label) => { const a = el('a', 'go', label + (AR ? ' ←' : ' →')); a.href = ROOT + (AR ? '' : 'tr/') + href; return a; };
  /* a day may carry two homeworks: amal (practical, from al-Kaba'ir) and ilm (knowledge, from the taghut lesson) */
  /* a week may name its own labels (week.labels[key] = {ar, tr}); otherwise the site's default labels are used */
  const WL = (w, k) => (w && w.labels && w.labels[k]) ? L(w.labels[k]) : T(k);
  const dayParts = (d, w) => [['ilmT', d.ilm], ['amalT', d.amal], ['tatbiqT', d.tatbiq]].filter(x => x[1]).map(x => [WL(w, x[0]), L(x[1])]);
  /* home: today's card; with no task today it points to this week's (or the coming week's) task. Can be drawn again at any time */
  function homeCard(weeks) {
    const band = $('#todayBand'), has = f => weeks.find(w => w.days.some(f));
    const week = has(d => d.date === TODAY) || has(d => d.date >= TODAY), day = week && week.days.find(d => d.date === TODAY);
    band.hidden = !week; if (!week) return;
    const parts = day ? dayParts(day, week) : [], text = $('#todayText'), seg = $('#todaySeg'), go = $('#todayBand .tgo'), btn = $('#todayDone');
    $('#todayWhere').textContent = T(day ? 'today' : 'week');
    seg.textContent = L(day ? day.segment : week.title); seg.hidden = !seg.textContent;
    text.textContent = !day ? L(week.sub) : parts.length ? parts.map(x => x[0] + ' ' + x[1]).join('\n') : L(day);
    band.querySelectorAll('.today .go').forEach(a => a.remove());
    if (day && day.href) text.after(link(day.href, T('open')));
    go.textContent = day ? T('all') : T('openWeek') + (AR ? ' ←' : ' →');
    const done = ls.get(DKEY, {}), on = !!done[TODAY];
    btn.hidden = !day; btn.classList.toggle('on', on); btn.setAttribute('aria-pressed', on); btn.textContent = T(on ? 'doneOn' : 'doneOff');
    /* the week's progress under the text: one dot per day (done / today / missed / to come) */
    let prog = band.querySelector('.wkprog');
    if (!prog) { prog = el('div', 'wkprog'); prog.setAttribute('aria-live', 'polite'); prog.append(el('span', 'dots'), el('span', 'plab')); go.before(prog); }
    const [dots, lab] = prog.children, days = week.days.slice().sort((a, b) => a.date < b.date ? -1 : 1);
    dots.textContent = '';
    days.forEach(d => { const e = el('span', 'dot ' + (done[d.date] ? 'done' : d.date === TODAY ? 'now' : d.date < TODAY ? 'miss' : 'later')); e.title = dayName(d.date); dots.append(e); });
    const n = days.filter(d => done[d.date]).length;
    const said = days[0].date > TODAY ? T('progStart').replace('{d}', dayName(days[0].date))
      : n === days.length ? T('progAll') : T('progDone').replace('{a}', num(n)).replace('{b}', num(days.length));
    if (lab.textContent !== said) lab.textContent = said;
    band.querySelector('.today').classList.toggle('isdone', on);
  }
  /*</homecard>*/
  const API = box.dataset.remind, TASKS = new URL(box.dataset.tasks, location.href).href;
  const SETTINGS = ROOT + '__wt_settings.json';
  const LKEY = 'wt.tasklog.v1', IDKEY = 'wt.remind.id';
  const post = (path, body) => fetch(API + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(r => r.json());

  /* settings shared with the service worker (it cannot read localStorage) */
  async function readSW() { try { const c = await caches.open('wt-settings'); const r = await c.match(SETTINGS); return r ? await r.json() : {}; } catch (e) { return {}; } }
  async function writeSW(extra) {
    try {
      const v = Object.assign(await readSW(), { lang: LANG, api: API, page: ROOT + (AR ? '' : 'tr/') + 'tasks.html', title: T('nTitle'), doneLabel: T('nDone'), id: ls.get(IDKEY, null), done: ls.get(DKEY, {}) }, extra || {});
      const c = await caches.open('wt-settings'); await c.put(SETTINGS, new Response(JSON.stringify(v), { headers: { 'Content-Type': 'application/json' } }));
    } catch (e) {}
  }
  /* reminders left in the notification shade: close those chosen by `which` (finished today, left over from another day, or reminders turned off) */
  async function shade(which) { try { const r = await navigator.serviceWorker.ready; (await r.getNotifications({ tag: 'wt-task' })).forEach(n => { if (which(n)) n.close(); }); } catch (e) {} }
  async function mergeFromSW() { const v = await readSW(); if (v.done) ls.set(DKEY, Object.assign(ls.get(DKEY, {}), v.done)); }

  function setDone(date, on) {
    const d = ls.get(DKEY, {}); if (on) d[date] = 1; else delete d[date]; ls.set(DKEY, d);
    const id = ls.get(IDKEY, null);
    if (id && date === TODAY) post(on ? '/done' : '/undone', { id, date }).catch(() => {});
    writeSW();
    if (on && date === TODAY) shade(() => true);
  }
  const log = { get: k => (ls.get(LKEY, {})[k] || {}), set(k, patch) { const all = ls.get(LKEY, {}); all[k] = Object.assign(all[k] || {}, patch); ls.set(LKEY, all); } };
  function doneBtn(btn, date) {
    const paint = () => { const on = !!ls.get(DKEY, {})[date]; btn.classList.toggle('on', on); btn.setAttribute('aria-pressed', on); btn.textContent = on ? T('doneOn') : T('doneOff'); };
    btn.addEventListener('click', () => { setDone(date, !ls.get(DKEY, {})[date]); paint(); });
    paint();
  }

  /* yes / no pair stored in the day's log */
  function yesNo(key, field, label, onChange) {
    const row = el('div', 'yn'), lab = el('span', 'ynl', label), g = el('div', 'yng'); g.setAttribute('role', 'group'); g.setAttribute('aria-label', label);
    const mk = (v, t) => { const b = el('button', 'ynb', t); b.type = 'button'; b.dataset.v = v; return b; };
    const by = mk(1, T('yes')), bn = mk(0, T('no'));
    const paint = () => { const v = log.get(key)[field]; [by, bn].forEach(b => { const on = v === +b.dataset.v; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); };
    [by, bn].forEach(b => b.addEventListener('click', () => { const cur = log.get(key)[field]; log.set(key, { [field]: cur === +b.dataset.v ? null : +b.dataset.v }); paint(); onChange && onChange(); }));
    g.append(by, bn); row.append(lab, g); paint(); return row;
  }
  function note(key, field, label, ph) {
    const w = el('label', 'tnote'); w.append(el('span', 'ynl', label));
    const ta = el('textarea'); ta.rows = 2; ta.placeholder = ph; ta.value = log.get(key)[field] || '';
    ta.addEventListener('input', () => log.set(key, { [field]: ta.value }));
    w.append(ta); return w;
  }

  function renderIntro(week) {
    const host = $('#wkIntro'); if (!host) return;
    const h = el('div', 'wkhead'); h.append(el('h2', null, L(week.title))); if (week.sub) h.append(el('p', 'wksub', L(week.sub)));
    (week.intro && week.intro[LANG] || []).forEach(t => h.append(el('p', 'wkp', t)));
    if (week.remember) h.append(el('p', 'wkrem', L(week.remember)));
    host.append(h);
    [['goal', 'goalT', 'ul'], ['steps', 'stepsT', 'ol']].forEach(([k, t, tag]) => {
      const items = week[k] && (week[k][LANG] || week[k].ar); if (!items) return;
      const d = el('details', 'wkdet'); d.append(el('summary', null, T(t)));
      const list = el(tag); items.forEach(x => list.append(el('li', null, x))); d.append(list); host.append(d);
    });
  }

  function renderDay(week, d, first, last) {
    const li = el('li', 'tday' + (d.date === TODAY ? ' now' : d.date > TODAY ? ' later' : ''));
    const top = el('p', 'tdate', dayName(d.date)); if (d.date === TODAY) top.append(el('span', 'ttag', T('todayTag'))); li.append(top);
    if (d.segment) li.append(el('p', 'tseg', L(d.segment)));
    if (d.amal || d.ilm || d.tatbiq) dayParts(d, week).forEach(([lab, v]) => {
      const q = el('p', 'tpart'); q.append(el('b', 'tplab', lab)); q.append(document.createTextNode(v)); li.append(q);
      /* the day's lesson text, folded under the knowledge task (d.read.ar / d.read.tr = trusted HTML written in tasks.json) */
      if (d.read && d.ilm && L(d.ilm) === v) {
        const r = el('details', 'tread'), sm = el('summary', '', WL(week, 'readT'));
        const tr = !AR && d.read.tr, box = el('div', 'treadx');
        box.lang = tr ? 'tr' : 'ar'; box.dir = tr ? 'ltr' : 'rtl'; box.innerHTML = tr ? d.read.tr : d.read.ar;
        r.append(sm, box); li.append(r);
      }
    });
    else li.append(el('p', 'ttext', L(d)));
    if (d.href) li.append(link(d.href, T('open')));
    if (week.track) {
      const k = d.date, f = el('div', 'track'); f.append(el('p', 'trackT', T('trackT')));
      const why = note(k, 'why', T('why'), T('whyPh'));
      const hz = !!(week.labels && week.labels.tHifz);
      const showWhy = () => { const v = log.get(k); why.hidden = !(v.seg === 0 || v.kept === 0 || (hz && v.hifz === 0) || (v.why || '').trim()); };
      f.append(yesNo(k, 'seg', WL(week, 'tSeg'), showWhy), yesNo(k, 'kept', WL(week, 'tKept'), showWhy));
      if (hz) f.append(yesNo(k, 'hifz', WL(week, 'tHifz'), showWhy));
      f.append(why);
      if (week.counter) {
        const row = el('div', 'yn cnt'), g = el('div', 'cntg'), n = el('output', 'cntn');
        const minus = el('button', 'ynb', '−'), plus = el('button', 'ynb', '+'); minus.type = plus.type = 'button';
        minus.setAttribute('aria-label', '−1'); plus.setAttribute('aria-label', '+1');
        const cmp = el('p', 'cmp');
        const paint = () => {
          const c = log.get(k).n || 0; n.textContent = num(c);
          if (last && first && first.date !== d.date) { const a = log.get(first.date).n; cmp.textContent = a == null ? '' : T('cmp').replace('{a}', num(a)).replace('{b}', num(c)); cmp.hidden = a == null; }
          else cmp.hidden = true;
        };
        minus.addEventListener('click', () => { log.set(k, { n: Math.max(0, (log.get(k).n || 0) - 1) }); paint(); });
        plus.addEventListener('click', () => { log.set(k, { n: (log.get(k).n || 0) + 1 }); paint(); });
        g.append(minus, n, plus); row.append(el('span', 'ynl', T('counterT')), g); f.append(row, cmp); paint();
      }
      showWhy(); li.append(f);
    }
    const b = el('button', 'donebtn'); b.type = 'button'; li.append(b); doneBtn(b, d.date);
    return li;
  }

  function renderFinal(week) {
    const F = week.final, host = $('#wkFinal'); if (!F || !host) return;
    const k = 'final:' + F.date, c = el('section', 'final'); c.append(el('h2', null, L(F.title)));
    if (F.q1) {
      const q = el('div', 'fq'); q.append(el('p', 'ynl', L(F.q1)));
      const g = el('div', 'yng'), opts = F.q1opts && (F.q1opts[LANG] || F.q1opts.ar) || [];
      const paint = () => [...g.children].forEach((b, i) => { const on = log.get(k).q1 === i; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
      opts.forEach((t, i) => { const b = el('button', 'ynb', t); b.type = 'button'; b.addEventListener('click', () => { log.set(k, { q1: log.get(k).q1 === i ? null : i }); paint(); }); g.append(b); });
      q.append(g); c.append(q); paint();
    }
    /* a question listed in final.private stays on the device: it is never drawn into the sheet sent to the teacher */
    const priv = F.private || [];
    const addQ = (f, q) => { if (!q) return; c.append(note(k, f, L(q), T('notePh'))); if (priv.includes(f)) c.append(el('p', 'phint', T('privQ'))); };
    addQ('q2', F.q2); addQ('q3', F.q3);
    if (F.pledge) {
      const p = el('div', 'pledge'); p.append(el('p', 'ynl', T('pledgeT')), el('p', 'ptext', L(F.pledge)));
      const b = el('button', 'donebtn'); b.type = 'button';
      const paint = () => { const on = !!log.get(k).pledge; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); b.textContent = on ? T('pledgeOn') : T('pledgeOff'); };
      b.addEventListener('click', () => { log.set(k, { pledge: !log.get(k).pledge }); paint(); }); paint();
      p.append(b); c.append(p);
    }
    host.append(c);
  }

  /* «send my task»: the whole week becomes one picture the student shares with the teacher */
  function sendBox(week) {
    const w = el('div', 'sendbox');
    w.append(el('h3', null, T('sendT')), el('p', 'sendhelp', T('sendHelp')));
    const lab = el('label', 'tnote'); lab.append(el('span', 'ynl', T('nameL')));
    const inp = el('input'); inp.type = 'text'; inp.placeholder = T('namePh'); inp.autocomplete = 'name'; inp.value = ls.get('wt.name', '');
    inp.addEventListener('input', () => ls.set('wt.name', inp.value));
    lab.append(inp); w.append(lab);
    const row = el('div', 'sendrow'), btn = el('button', 'btn', T('sendBtn')), msg = el('p', 'sendmsg'); btn.type = 'button';
    const save = el('a', 'btn line', T('saveBtn')); save.hidden = true;
    const again = el('button', 'btn', T('shareAgain')); again.type = 'button'; again.hidden = true;
    const pic = el('img', 'sendpic'); pic.hidden = true; pic.alt = T('sendT');
    row.append(btn, again, save); w.append(row, msg, pic);
    /* iPhone: a PDF opened from a blob: link becomes a page whose share button sends that link, not the file
       (WhatsApp then fails). So on iPhone the fallback is the picture (long-press → save), and in the
       home-screen app, where downloads open that page, there is no «save file» link at all. */
    const IOS = /iP(hone|od|ad)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    const APP = navigator.standalone === true || (window.matchMedia && matchMedia('(display-mode: standalone)').matches);
    let ready = null, url = null;
    const say = (t, info) => { msg.textContent = t; msg.classList.toggle('info', !!info); };
    const fallback = async (img) => {
      if (IOS) {
        pic.src = await new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result); r.onerror = rej; r.readAsDataURL(img.blob); });
        pic.hidden = false; save.hidden = APP; say(T('picHelp'), true);
      } else { save.click(); say(T('dlDone'), true); }
    };
    const share = async () => {
      again.hidden = true;
      try { await navigator.share({ files: [ready.file] }); say(''); }
      catch (e) {
        if (e && e.name === 'AbortError') say('');                      // the student closed the list: not an error
        else if (e && e.name === 'NotAllowedError') { again.hidden = false; say(''); }   // the tap "expired" while the file was made
        else { say(T('shareErr')); if (IOS) await fallback(ready.img).catch(() => {}); }
      }
    };
    again.addEventListener('click', () => { if (ready) share(); });
    btn.addEventListener('click', async () => {
      const name = inp.value.trim(); if (!name) { say(T('noName')); inp.focus(); return; }
      say(''); btn.disabled = true; again.hidden = true; pic.hidden = true;
      try {
        const img = await sheetImage(week, name), blob = await sheetPdf(img);
        const file = new File([blob], T('imgFile') + '-' + name.replace(/\s+/g, '-') + '.pdf', { type: 'application/pdf' });
        if (url) URL.revokeObjectURL(url);
        url = URL.createObjectURL(blob); save.href = url; save.download = file.name; save.hidden = IOS && APP;
        ready = { file, img };
      } catch (e) { say(T('pdfErr')); btn.disabled = false; return; }
      try {
        if (navigator.share && navigator.canShare && navigator.canShare({ files: [ready.file] })) await share();
        else await fallback(ready.img);
      } catch (e) { say(T('shareErr')); }
      btn.disabled = false;
    });
    return w;
  }

  async function sheetImage(week, name) {
    await document.fonts.ready;
    const W = 1080, M = 64, inner = W - 2 * M, R = AR;
    const HF = AR ? '"Noto Naskh Arabic", "Amiri", serif' : '"EB Garamond", Georgia, serif';
    const BF = AR ? '"Amiri", "Noto Naskh Arabic", serif' : '"Readex Pro", Arial, sans-serif';
    const UF = AR ? '"Readex Pro", Tahoma, sans-serif' : '"Readex Pro", Arial, sans-serif';
    const logo = await new Promise(res => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.src = ROOT + 'media/logo.webp'; });
    const days = week.days.slice().sort((a, b) => a.date < b.date ? -1 : 1), dn = ls.get(DKEY, {});
    const fin = week.final, fk = fin ? log.get('final:' + fin.date) : {};
    /* two passes: measure, then draw */
    const run = (ctx, draw) => {
      let y = 0; ctx.direction = R ? 'rtl' : 'ltr'; ctx.textBaseline = 'top';
      const X = R ? W - M : M, align = R ? 'right' : 'left';
      const wrap = (text, font, size, lh, color, x = X, maxw = inner) => {
        ctx.font = `${font.w || 400} ${size}px ${font.f}`; ctx.textAlign = align; ctx.fillStyle = color;
        const words = String(text).split(/\s+/); let line = '';
        const out = [];
        for (const wd of words) { const t = line ? line + ' ' + wd : wd; if (ctx.measureText(t).width > maxw && line) { out.push(line); line = wd; } else line = t; }
        if (line) out.push(line);
        out.forEach(l => { if (draw) ctx.fillText(l, x, y); y += lh; });
      };
      const gap = h => { y += h; };
      const rule = (c = '#E2E0D8') => { if (draw) { ctx.fillStyle = c; ctx.fillRect(M, y, inner, 2); } y += 2; };
      /* header */
      if (draw) { ctx.fillStyle = '#174538'; ctx.fillRect(0, 0, W, 300); }
      y = 40;
      if (logo) { if (draw) ctx.drawImage(logo, W / 2 - 70, y, 140, 140 * logo.height / logo.width); y += 140 * logo.height / logo.width + 18; }
      ctx.textAlign = 'center';
      const center = (t, f, size, color) => { ctx.font = `${f.w || 400} ${size}px ${f.f}`; ctx.fillStyle = color; ctx.textAlign = 'center'; if (draw) ctx.fillText(t, W / 2, y); y += size * 1.45; };
      center(L(week.title), { f: HF, w: 700 }, 46, '#FFFFFF');
      if (week.sub) center(L(week.sub), { f: UF, w: 600 }, 24, '#9FD0B8');
      y = Math.max(y, 300) + 34;
      const range = T('imgWeek').replace('{a}', dayName(days[0].date)).replace('{b}', dayName(days[days.length - 1].date));
      wrap(T('imgName') + ': ' + name, { f: UF, w: 700 }, 32, 46, '#14181A');
      wrap(range, { f: UF }, 24, 36, '#646C71'); gap(18); rule('#CFCCC2'); gap(26);
      /* days */
      days.forEach(d => {
        const g = log.get(d.date), done = !!dn[d.date];
        wrap(dayName(d.date), { f: HF, w: 700 }, 34, 48, '#14181A');
        if (d.segment) wrap(L(d.segment), { f: UF, w: 600 }, 24, 36, '#174538');
        gap(6);
        const yn = (label, v) => {
          const mark = v === 1 ? '✓ ' + T('yes') : v === 0 ? '✗ ' + T('no') : T('imgNA');
          const col = v === 1 ? '#174538' : v === 0 ? '#A8402A' : '#646C71';
          ctx.font = `600 26px ${UF}`; const lw = ctx.measureText(label + '  ').width;
          if (draw) { ctx.fillStyle = '#4A5257'; ctx.textAlign = align; ctx.fillText(label, R ? W - M : M, y);
            ctx.fillStyle = col; ctx.font = `700 26px ${UF}`; ctx.fillText(mark, R ? W - M - lw - 20 : M + lw + 20, y); }
          y += 40;
        };
        if (week.track) { yn(WL(week, 'tSeg'), g.seg); yn(WL(week, 'tKept'), g.kept); if (week.labels && week.labels.tHifz) yn(WL(week, 'tHifz'), g.hifz); if ((g.why || '').trim()) wrap(T('why') + ': ' + g.why.trim(), { f: BF }, 24, 38, '#4A5257'); }
        wrap(done ? '✓ ' + T('imgDone') : '○ ' + T('imgNot'), { f: UF, w: 700 }, 24, 38, done ? '#174538' : '#646C71');
        gap(16); rule(); gap(24);
      });
      /* final review */
      if (fin) {
        wrap(L(fin.title), { f: HF, w: 700 }, 36, 52, '#174538'); gap(6);
        const opts = fin.q1opts && (fin.q1opts[LANG] || fin.q1opts.ar) || [];
        if (fin.q1) { wrap(L(fin.q1), { f: UF, w: 600 }, 25, 38, '#4A5257'); wrap(fk.q1 != null ? '◉ ' + opts[fk.q1] : T('imgNA'), { f: UF, w: 700 }, 26, 42, '#14181A'); gap(8); }
        [['q2', fin.q2], ['q3', fin.q3]].forEach(([k, q]) => { if (!q || (fin.private || []).includes(k)) return; wrap(L(q), { f: UF, w: 600 }, 25, 38, '#4A5257'); wrap((fk[k] || '').trim() || T('imgNA'), { f: BF }, 26, 42, '#14181A'); gap(8); });
        if (fin.pledge) { gap(6); wrap(T('pledgeT') + ': ' + L(fin.pledge), { f: BF, w: 600 }, 25, 42, '#14181A'); wrap(fk.pledge ? T('pledgeOn') : T('imgNA'), { f: UF, w: 700 }, 25, 40, fk.pledge ? '#174538' : '#646C71'); }
      }
      gap(30);
      if (draw) { ctx.fillStyle = '#174538'; ctx.fillRect(0, y, W, 90); ctx.fillStyle = '#FFFFFF'; ctx.font = `600 24px ${UF}`; ctx.textAlign = 'center'; ctx.fillText(AR ? 'وتواصوا بالحق' : 'Ve Tevâsav bi’l-Hak', W / 2, y + 32); }
      return y + 90;
    };
    const m = document.createElement('canvas').getContext('2d');
    const H = Math.ceil(run(m, false));
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    const ctx = cv.getContext('2d'); ctx.fillStyle = '#FFFFFF'; ctx.fillRect(0, 0, W, H);
    run(ctx, true);
    return new Promise(res => cv.toBlob(b => res({ blob: b, w: W, h: H }), 'image/jpeg', 0.9));
  }

  /* wrap the picture in a one-page PDF (A4 width, page as long as the sheet) */
  async function sheetPdf(img) {
    const jpg = new Uint8Array(await img.blob.arrayBuffer());
    const pw = 595.28, ph = +(pw * img.h / img.w).toFixed(2);
    const enc = new TextEncoder(), parts = [], offs = [];
    let len = 0; const push = x => { const b = typeof x === 'string' ? enc.encode(x) : x; parts.push(b); len += b.length; };
    const obj = (n, body) => { offs[n] = len; push(n + ' 0 obj\n'); body(); push('\nendobj\n'); };
    push('%PDF-1.4\n%\xE2\xE3\xCF\xD3\n');
    obj(1, () => push('<< /Type /Catalog /Pages 2 0 R >>'));
    obj(2, () => push('<< /Type /Pages /Kids [3 0 R] /Count 1 >>'));
    obj(3, () => push(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${pw} ${ph}] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>`));
    obj(4, () => { push(`<< /Type /XObject /Subtype /Image /Width ${img.w} /Height ${img.h} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpg.length} >>\nstream\n`); push(jpg); push('\nendstream'); });
    const cs = `q ${pw} 0 0 ${ph} 0 0 cm /Im0 Do Q`;
    obj(5, () => push(`<< /Length ${cs.length} >>\nstream\n${cs}\nendstream`));
    const xref = len;
    push('xref\n0 6\n0000000000 65535 f \n' + [1, 2, 3, 4, 5].map(n => String(offs[n]).padStart(10, '0') + ' 00000 n \n').join(''));
    push(`trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF\n`);
    return new Blob(parts, { type: 'application/pdf' });
  }

  /* home: the «I finished» button, and tapping anywhere on the card opens the task page (its own links and the button keep their job) */
  let homeWeeks = window.__wk || [];                     /* the weeks written in the page itself */
  if ($('#todayBand')) {
    const card = $('#todayBand .today'); card.classList.add('tap');
    $('#todayDone').addEventListener('click', () => { setDone(TODAY, !ls.get(DKEY, {})[TODAY]); homeCard(homeWeeks); });
    card.addEventListener('click', e => {
      if (e.target.closest('a, button') || String(getSelection && getSelection())) return;
      if (window.__ngo) window.__ngo();
      location.href = $('#todayBand .tgo').href;
    });
  }

  async function load() {
    await mergeFromSW();
    if (homeWeeks.length && $('#todayBand')) homeCard(homeWeeks);   /* «finished» may have been pressed on the reminder itself */
    shade(n => ls.get(DKEY, {})[TODAY] || !n.data || n.data.date !== TODAY);
    let data = null; try { const r = await fetch(TASKS, { cache: 'no-cache' }); if (r.ok) data = await r.json(); } catch (e) {}
    const came = !!data; data = data || {};
    const weeks = (data.weeks || []).filter(w => (w.days || []).length);
    /* the file holds the last two weeks. If both are still to come (several weeks published at once), the week that has
       begun and the one after it are read from their own files (data.older: the first day of each earlier week) */
    const older = data.older || [];
    if (older.length && weeks.every(w => w.days.every(d => d.date > TODAY))) {
      const i = Math.max(0, older.filter(d => d <= TODAY).length - 1);
      const got = await Promise.all(older.slice(i, i + 2).map(d => fetch(ROOT + 'tasks/' + d + '.json', { cache: 'no-cache' }).then(r => r.json()).catch(() => null)));
      weeks.unshift(...got.filter(Boolean));
    }
    /* home: the card is already there, from the weeks written in the page; the file may be newer */
    if ($('#todayBand') && weeks.length) homeCard(homeWeeks = weeks);
    /* tasks page: the current week (holding today, else the latest started, else the next one) */
    const list = $('#taskList'); if (!list) return;
    const started = weeks.filter(w => w.days.some(d => d.date <= TODAY));
    const week = weeks.find(w => w.days.some(d => d.date === TODAY)) || started[started.length - 1] || weeks[0];
    const sk = $('#wkSk'); if (sk) sk.remove();
    if (!week) {
      const m = $('#taskEmpty'); m.textContent = T(came ? 'empty' : 'off'); m.hidden = false;
      if (!came) addEventListener('online', () => { m.hidden = true; load(); }, { once: true });     /* the homework comes by itself when the connection returns */
      return;
    }
    renderIntro(week);
    const days = week.days.slice().sort((a, b) => a.date < b.date ? -1 : 1);
    days.forEach((d, i) => list.append(renderDay(week, d, days[0], i === days.length - 1)));
    renderFinal(week);
    dayTabs(days, week);
    /* a week may carry a notice shown as a popup once a day on the tasks page (week.notice = {ar, tr}) */
    const nk = 'tvh_wknote', nv = days[0].date + '|' + TODAY;
    let seen = false; try { seen = localStorage.getItem(nk) === nv; } catch (e) {}
    if (week.notice && !seen) {
      const dlg = el('dialog', 'wknote'); dlg.setAttribute('aria-label', L(week.notice.title || week.title));
      if (week.notice.title) dlg.append(el('p', 'wkntitle', L(week.notice.title)));
      dlg.append(el('p', 'wkntext', L(week.notice)));
      const ok = el('button', 'btn', L(week.notice.ok || { ar: 'فهمت', tr: 'Anladım' })); ok.type = 'button';
      ok.addEventListener('click', () => dlg.close()); dlg.append(ok); document.body.append(dlg);
      const show = () => { try { localStorage.setItem(nk, nv); } catch (e) {} try { dlg.showModal(); } catch (e) { dlg.setAttribute('open', ''); } };
      const root = document.documentElement;   /* not above the entry screen: wait until the student has entered */
      if (!root.classList.contains('gated')) show();
      else { const mo = new MutationObserver(() => { if (!root.classList.contains('gated')) { mo.disconnect(); show(); } }); mo.observe(root, { attributes: true, attributeFilter: ['class'] }); }
    }

  }

  /* one day at a time: a row of day buttons above the list; opens on today.
     Past days stay open; a day not marked «I finished» gets an orange «!», and today's page lists them.
     The last button (light green) holds «send my task». */
  function dayTabs(days, week) {
    const items = [...document.querySelectorAll('#taskList > .tday')], fin = document.querySelector('#wkFinal .final');
    const send = el('section', 'sendpanel'); send.append(sendBox(week)); document.querySelector('#wkFinal').append(send);
    const panels = items.concat(fin ? [fin] : [], [send]);
    const wd = new Intl.DateTimeFormat(AR ? 'ar-u-nu-latn' : 'tr-TR', { weekday: 'long' });
    const dm = new Intl.DateTimeFormat(AR ? 'ar-u-nu-latn' : 'tr-TR', { day: 'numeric', month: 'long' });
    const dt = s => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
    const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
    const bar = el('div', 'daytabs'); bar.setAttribute('role', 'tablist');
    const tabs = panels.map((p, i) => {
      const b = el('button'); b.type = 'button'; b.setAttribute('role', 'tab');
      if (i < days.length) {
        b.append(el('b', null, wd.format(dt(days[i].date))), el('span', null, dm.format(dt(days[i].date))));
        if (days[i].date === TODAY) b.classList.add('today');
        b.dataset.date = days[i].date;
      } else if (p === fin) { b.append(el('b', null, L(week.final.title)), el('span', null, '✦')); b.classList.add('fin'); }
      else { const ic = el('span'); ic.innerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" fill-rule="evenodd" d="m16.245 7.76l5.172-5.171l-.003-.003c-1.187-1.187-3.436-.438-7.935 1.062L8.33 5.364C4.7 6.574 2.885 7.18 2.37 8.067a2.72 2.72 0 0 0 0 2.73c.515.888 2.33 1.493 5.96 2.704c.45.15.957.042 1.294-.291l5.506-5.455a.79.79 0 0 1 1.116.005" clip-rule="evenodd"/><path fill="currentColor" d="m18.635 15.67l1.717-5.15c1.498-4.495 2.248-6.744 1.064-7.932l-5.172 5.171a.79.79 0 0 1-.005 1.117l-5.416 5.367a1.4 1.4 0 0 0-.324 1.426c1.21 3.631 1.815 5.446 2.703 5.962a2.71 2.71 0 0 0 2.73 0c.888-.516 1.493-2.33 2.703-5.962" opacity=".5"/></svg>'; b.append(el('b', null, T('sendTab')), ic); b.classList.add('send'); }
      b.addEventListener('click', () => show(i, true)); bar.append(b); return b;
    });
    /* «not recorded yet» notes: on today's page and on the send page */
    const notes = [];
    const ti = days.findIndex(d => d.date === TODAY);
    const addNote = panel => { const n = el('div', 'missed'); n.hidden = true; panel.prepend(n); notes.push(n); };
    if (ti >= 0) addNote(items[ti]);
    addNote(send);
    const mark = () => {
      const dn = ls.get(DKEY, {}), missed = [];
      tabs.forEach((b, i) => {
        if (!b.dataset.date) return;
        const done = !!dn[b.dataset.date], past = b.dataset.date < TODAY;
        b.classList.toggle('done', done); b.classList.toggle('missed', past && !done);
        if (past && !done) missed.push(i);
      });
      notes.forEach(n => {
        n.innerHTML = ''; n.hidden = !missed.length;
        missed.forEach(i => {
          const row = el('p'); row.append(el('span', null, T('missed').replace('{d}', wd.format(dt(days[i].date)))));
          const go = el('button', 'linkbtn', T('missedBtn')); go.type = 'button';
          go.addEventListener('click', () => { show(i, true); tabs[i].parentNode.scrollIntoView({ block: 'start', behavior: still() ? 'auto' : 'smooth' }); });
          row.append(go); n.append(row);
        });
      });
    };
    function show(i, focus) {
      panels.forEach((p, j) => { p.hidden = j !== i; });
      tabs.forEach((b, j) => { b.classList.toggle('on', j === i); b.setAttribute('aria-selected', j === i); });
      if (focus) centerTab(tabs[i], true);
    }
    /* move only the row of day buttons sideways; never scroll the page up or down (that made the page jump) */
    function centerTab(b, smooth) {
      const r = b.getBoundingClientRect(), q = bar.getBoundingClientRect();
      const dx = (r.left + r.width / 2) - (q.left + q.width / 2);
      try { bar.scrollBy({ left: dx, behavior: smooth && !still() ? 'smooth' : 'auto' }); } catch (err) { bar.scrollLeft += dx; }
    }
    const start = ti >= 0 ? ti : (TODAY < days[0].date ? 0 : (fin ? panels.indexOf(fin) : days.length - 1));
    document.querySelector('#taskList').before(bar);
    document.querySelector('#taskList').addEventListener('click', e => { if (e.target.closest('.donebtn')) setTimeout(mark, 0); });
    mark(); show(start, false);
    setTimeout(() => centerTab(tabs[start], false), 50);
  }

  /* reminders: ask permission, subscribe, tell the reminder service.
     Browsers never allow notifications without the student's own tap, so we make that tap easy:
     a card with one big button (home + task page) until it is on, and one offer after the first «I finished». */
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (/macintosh/i.test(navigator.userAgent) && navigator.maxTouchPoints > 1), standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  const can = 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
  const b64 = s => { const p = '='.repeat((4 - s.length % 4) % 4), r = atob((s + p).replace(/-/g, '+').replace(/_/g, '/')); return Uint8Array.from(r, c => c.charCodeAt(0)); };
  async function current() { if (!can) return null; const reg = await navigator.serviceWorker.ready; return reg.pushManager.getSubscription(); }
  async function isOn() { return !!((await current()) && ls.get(IDKEY, null)); }
  async function register(sub) {
    const id = ls.get(IDKEY, null), tz = Intl.DateTimeFormat().resolvedOptions().timeZone;
    const r = await post('/subscribe', { subscription: sub.toJSON(), id, tz, lang: LANG });
    if (!r.id) throw new Error('no id');
    if (id && !ls.get(IDKEY, null)) { post('/unsubscribe', { id }).catch(() => {}); return; }   // turned off while this was on its way: it stays off
    ls.set(IDKEY, r.id); ls.set('wt.remind.sent', { what: sub.endpoint + ' ' + tz, at: Date.now() });
  }
  /* the reminder service keeps this device's push address and time zone. Tell it when either changes, and once a week
     otherwise, so reminders come back by themselves if it lost them (every call is one write of its free daily limit).
     If the browser dropped the address although notifications are allowed (they were blocked for a while, or the
     Android app was installed and then allowed), take a new one */
  async function refresh() {
    if (!can || !ls.get(IDKEY, null)) return;                            // reminders are off
    const sub = await current();
    if (!sub) { if (Notification.permission === 'granted' && await enable()) paintCards(); return; }
    const last = ls.get('wt.remind.sent', {}), what = sub.endpoint + ' ' + Intl.DateTimeFormat().resolvedOptions().timeZone;
    if (last.what !== what || Date.now() - last.at > 7 * 864e5) await register(sub);
  }
  async function enable() {
    if ((await Notification.requestPermission()) !== 'granted') return false;
    const reg = await navigator.serviceWorker.ready;
    const key = (await (await fetch(API + '/key')).json()).key;
    let sub = await reg.pushManager.getSubscription();
    if (!sub) sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: b64(key) });
    await register(sub);
    if (ls.get(DKEY, {})[TODAY]) post('/done', { id: ls.get(IDKEY, null), date: TODAY }).catch(() => {});
    await writeSW(); return true;
  }
  async function disable() {
    const sub = await current(); if (sub) await sub.unsubscribe().catch(() => {});
    const id = ls.get(IDKEY, null); if (id) post('/unsubscribe', { id }).catch(() => {});
    try { localStorage.removeItem(IDKEY); } catch (e) {}
    shade(() => true);
    await writeSW({ id: null });
  }
  const BELL = '<svg aria-hidden="true" viewBox="0 0 24 24"><path fill="currentColor" d="M18.7491 9V9.7041C18.7491 10.5491 18.9903 11.3752 19.4422 12.0782L20.5496 13.8012C21.5612 15.3749 20.789 17.5139 19.0296 18.0116C14.4273 19.3134 9.57274 19.3134 4.97036 18.0116C3.21105 17.5139 2.43882 15.3749 3.45036 13.8012L4.5578 12.0782C5.00972 11.3752 5.25087 10.5491 5.25087 9.7041V9C5.25087 5.13401 8.27256 2 12 2C15.7274 2 18.7491 5.13401 18.7491 9Z" opacity=".5"/><path fill="currentColor" d="M7.24316 18.5452C7.8941 20.5504 9.77767 22 11.9998 22C14.222 22 16.1055 20.5504 16.7565 18.5452C13.611 19.1355 10.3886 19.1355 7.24316 18.5452Z"/></svg>';
  async function paintCards() {
    const on = await isOn().catch(() => false);
    document.querySelectorAll('[data-rcard]').forEach(card => {
      const home = card.dataset.rcard === 'home'; card.innerHTML = ''; card.className = 'rcard';
      if (on) {
        if (home) { card.hidden = true; return; }
        card.classList.add('on'); card.hidden = false;
        const p = el('p', 'ron', T('rIsOn')); const off = el('button', 'linkbtn', T('rOff')); off.type = 'button';
        off.addEventListener('click', async () => { off.disabled = true; await disable().catch(() => {}); paintCards(); });
        card.append(p, off); return;
      }
      if (!can) {
        if (!(ios && !standalone)) { card.hidden = home; if (!home) card.append(el('p', 'rmsg', T('rNo'))); return; }
        card.hidden = false; card.classList.add('hint');
        const ic = el('span', 'ric'); ic.innerHTML = BELL; card.append(ic, el('div', null)); card.lastChild.append(el('h3', null, T('rT')), el('p', 'rmsg', T('rIos'))); return;
      }
      if (Notification.permission === 'denied') { card.hidden = home; if (!home) card.append(el('p', 'rmsg', T('rDenied'))); return; }
      card.hidden = false;
      const ic = el('span', 'ric'); ic.innerHTML = BELL;
      const txt = el('div'); txt.append(el('h3', null, T('rT')), el('p', 'rmsg', T('rHelp')));
      const btn = el('button', 'btn rbig', T('rOn')); btn.type = 'button';
      btn.addEventListener('click', async () => {
        btn.disabled = true;
        try { await enable(); } catch (e) { txt.lastChild.textContent = T('rErr'); btn.disabled = false; return; }
        paintCards();
      });
      card.append(ic, txt, btn);
    });
  }
  /* one gentle offer after the first «I finished» */
  async function offerOnce() {
    if (!can || Notification.permission !== 'default' || ls.get('wt.remind.asked', false) || await isOn().catch(() => true)) return;
    ls.set('wt.remind.asked', true);
    const t = el('div', 'rtoast'); t.setAttribute('role', 'dialog'); t.setAttribute('aria-label', T('askQ'));
    const ic = el('span', 'ric'); ic.innerHTML = BELL;
    const yes = el('button', 'btn', T('rOn')), no = el('button', 'linkbtn', T('askNo')); yes.type = no.type = 'button';
    const row = el('div', 'rtrow'); row.append(yes, no);
    const body = el('div'); body.append(el('p', 'rtq', T('askQ')), row);
    t.append(ic, body); document.body.append(t);
    requestAnimationFrame(() => t.classList.add('show'));
    const close = () => { t.classList.remove('show'); setTimeout(() => t.remove(), 300); };
    no.addEventListener('click', close);
    yes.addEventListener('click', async () => { yes.disabled = true; try { await enable(); } catch (e) {} close(); paintCards(); });
  }
  document.addEventListener('click', e => {
    const b = e.target.closest('#todayDone, .tday .donebtn');
    if (b) setTimeout(() => { if (b.classList.contains('on')) offerOnce(); }, 0);
  });
  load(); paintCards(); writeSW(); refresh().catch(() => {});
})();

/* ---- links inside the same page (contents, sections, «skip to content») move without adding to the history,
        so the Back button leaves the page instead of stepping through every place visited in it ---- */
document.addEventListener('click', e => {
  const a = e.target.closest && e.target.closest('a[href]');
  if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target) return;
  const u = new URL(a.getAttribute('href'), location.href);
  if (u.origin !== location.origin || u.pathname !== location.pathname || u.search !== location.search || !u.hash) return;
  const t = document.getElementById(decodeURIComponent(u.hash.slice(1)));
  if (!t) return;
  e.preventDefault();
  try { if (window.__nav) window.__nav.rep(u.hash); else history.replaceState(history.state, '', u.href); } catch (err) {}
  t.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  if (!/^(A|BUTTON|INPUT|TEXTAREA|SELECT|SUMMARY)$/.test(t.tagName) && !t.hasAttribute('tabindex')) t.setAttribute('tabindex', '-1');
  try { t.focus({ preventScroll: true }); } catch (err) {}
});

/* ---- day / night choice (saved on the student's device, like the font size) ---- */
(function () {
  const b = document.getElementById('themeBtn'); if (!b) return;
  const mq = matchMedia('(prefers-color-scheme: dark)');
  const cur = () => document.documentElement.dataset.theme || (mq.matches ? 'dark' : 'light');
  const label = () => { const t = cur() === 'dark' ? b.dataset.light : b.dataset.dark; b.setAttribute('aria-label', t); b.title = t; };
  b.addEventListener('click', () => {
    const next = cur() === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem('wt.theme', next); } catch (e) {}
    label();
  });
  if (mq.addEventListener) mq.addEventListener('change', label);
  label();
})();

/* ---- memory cards: every card comes back at its own time ----
   Leitner boxes: a card the student remembers moves up a box and comes back later;
   one they forget drops to the first box and comes back today; a new one they forget has not
   reached that box yet (0), so once remembered it comes back tomorrow, like any new card.
   Everything is kept on the student's own device, like the rest of their progress: no account, nothing sent. */
(function () {
  const el = document.getElementById('cardData'); if (!el) return;
  const $ = s => document.querySelector(s);
  const AR = document.documentElement.lang === 'ar';
  const num = n => String(n);
  let D = JSON.parse(el.textContent), T = D.t, cl = AR ? 'ar' : 'tr';
  const KEY = 'wt.cards.v1';
  const dg = n => String(n);
  const DAYS = [0, 1, 3, 7, 16, 35];                   /* how long each box waits, in days */
  const pad = n => String(n).padStart(2, '0');
  const iso = d => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  const TODAY = iso(new Date());
  const plus = n => { const d = new Date(); d.setDate(d.getDate() + n); return iso(d); };
  const ls = { get() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } },
               set(o) { try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {} } };

  const all = D.cards.slice();

  const box = id => (ls.get()[id] || [0, TODAY])[0];
  const due = c => { const r = ls.get()[c.id]; return !r || r[1] <= TODAY; };
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

  const bStat = $('#cStat'), bBox = $('#cBox'), bDone = $('#cDone');
  let queue = [], total = 0, seen = 0;

  function stats() {
    const rec = ls.get();
    let nw = 0, learn = 0, known = 0;
    all.forEach(c => { const r = rec[c.id]; if (!r) nw++; else if (r[0] < 3) learn++; else known++; });
    bStat.hidden = false;
    bStat.textContent = `${T.statKnown}: ${dg(known)} · ${T.statLearn}: ${dg(learn)} · ${T.statNew}: ${dg(nw)}`;
  }
  function start(ahead) {
    queue = shuffle(all.filter(c => ahead || due(c)));
    total = queue.length; seen = 0;
    if (!queue.length) return finish(true);
    bDone.hidden = true; bBox.hidden = false;
    render();
  }
  /* a card's words in the language shown now (the cards are the same in both languages, matched by id) */
  const TX = { [cl]: null }, txt = c => (TX[cl] && TX[cl][c.id]) || c;
  function render(keep) {
    const c = queue[0], w = txt(c);
    $('#cProg').textContent = `${dg(Math.min(seen + 1, total))} / ${dg(total)}`;
    $('#cLeft').textContent = T.left.replace('{n}', dg(queue.length));
    $('#cBar').style.width = (100 * seen / total) + '%';
    $('#cTag').textContent = (D.lessons[c.n] || '') + ' · ' + (c.j ? T.jamiaTag : T.qaTag);
    $('#cQ').innerHTML = w.q;
    $('#cA').innerHTML = w.a;
    if (keep) return;
    $('#cA').hidden = true;
    $('#cShow').hidden = false; $('#cOk').hidden = true; $('#cAgain').hidden = true;
    $('#cShow').focus();
  }
  function reveal() {
    $('#cA').hidden = false;
    $('#cShow').hidden = true; $('#cOk').hidden = false; $('#cAgain').hidden = false;
    $('#cOk').focus();
  }
  function answer(ok) {
    const c = queue.shift(), rec = ls.get(), b = (rec[c.id] || [0])[0];
    if (ok) { const nb = Math.min(b + 1, 5); rec[c.id] = [nb, plus(DAYS[nb])]; seen++; }
    else { rec[c.id] = [b ? 1 : 0, TODAY]; queue.push(c); }      /* forgotten: comes back at the end of this round */
    ls.set(rec); stats();
    if (!queue.length) { finish(false); $('#cDoneT').tabIndex = -1; $('#cDoneT').focus({ preventScroll: true }); } else render();
  }
  let lastNone = false;
  function finish(nothingDue) {
    lastNone = nothingDue;
    bBox.hidden = true; bDone.hidden = false;
    $('#cDoneT').textContent = nothingDue ? T.noneT : T.doneT;
    $('#cDoneS').textContent = nothingDue ? T.noneS : T.doneS;
    const a = $('#cAhead');
    a.hidden = !nothingDue && !all.some(c => !due(c));
    a.textContent = nothingDue ? T.ahead : T.ahead;
    stats();
  }
  /* the language switch: same card, same place in the round, same answer shown or hidden */
  const host = document.getElementById('cards'), link = document.querySelector('a.lang[hreflang]');
  if (host && link) {
    const wrapB = document.createElement('div'); wrapB.className = 'qlang';
    const lb = document.createElement('button'); lb.type = 'button'; wrapB.appendChild(lb); host.prepend(wrapB);
    const NAME = { ar: 'العربية', tr: 'Türkçe' };
    const label = () => { const o = cl === 'ar' ? 'tr' : 'ar'; lb.textContent = NAME[o]; lb.lang = o; };
    const PAGES = { [cl]: { D: D } };
    const own = {}; all.forEach(c => { own[c.id] = { q: c.q, a: c.a }; }); TX[cl] = own;
    async function load(to) {
      if (TX[to]) return true;
      try {
        const h = await fetch(link.href).then(r => { if (!r.ok) throw 0; return r.text(); });
        const doc = new DOMParser().parseFromString(h, 'text/html'), od = JSON.parse(doc.getElementById('cardData').textContent);
        const m = {}; od.cards.forEach(c => { m[c.id] = { q: c.q, a: c.a }; });
        /* only switch when every card has its twin */
        if (!all.every(c => m[c.id])) return false;
        TX[to] = m; PAGES[to] = { D: od }; return true;
      } catch (e) { return false; }
    }
    label();
    lb.addEventListener('click', async () => {
      const to = cl === 'ar' ? 'tr' : 'ar';
      lb.disabled = true; const ok = await load(to); lb.disabled = false;
      if (!ok) { wrapB.hidden = true; return; }
      cl = to; D = PAGES[to].D; T = D.t;
      host.lang = to; host.dir = to === 'ar' ? 'rtl' : 'ltr';
      $('#cShow').textContent = T.show; $('#cOk').textContent = '✓ ' + T.ok; $('#cAgain').textContent = '↻ ' + T.again; $('#cAhead').textContent = T.ahead;
      label(); stats();
      if (!bBox.hidden && queue.length) render(true);
      else if (!bDone.hidden) { $('#cDoneT').textContent = lastNone ? T.noneT : T.doneT; $('#cDoneS').textContent = lastNone ? T.noneS : T.doneS; }
    });
  }
  $('#cShow').addEventListener('click', reveal);
  $('#cOk').addEventListener('click', () => answer(true));
  $('#cAgain').addEventListener('click', () => answer(false));
  $('#cAhead').addEventListener('click', () => start(true));
  /* a link or button reached with the Tab key keeps its own Enter and Space */
  let tabbed = false; addEventListener('pointerdown', () => { tabbed = false; }, true);
  addEventListener('keydown', e => {
    if (e.key === 'Tab') tabbed = true;
    if (bBox.hidden || (tabbed && (e.key === 'Enter' || e.key === ' ') && e.target.closest('a, button'))) return;
    if (e.key === ' ' || e.key === 'Enter') { if (!$('#cShow').hidden) { e.preventDefault(); reveal(); } }
    else if (e.key === '1' && !$('#cAgain').hidden) answer(false);
    else if (e.key === '2' && !$('#cOk').hidden) answer(true);
  });
  stats(); start(false);
})();

/* ---- home page: how many cards are due today ---- */
(function () {
  const band = document.getElementById('cardBand'); if (!band) return;
  const AR = document.documentElement.lang === 'ar';
  const num = n => String(n);
  const pad = n => String(n).padStart(2, '0');
  const d = new Date(), TODAY = d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  let rec = {}; try { rec = JSON.parse(localStorage.getItem('wt.cards.v1')) || {}; } catch (e) {}
  const started = Object.keys(rec).length;
  if (!started) return;                                  /* the band appears once the student has begun */
  const n = Object.values(rec).filter(r => r && r[1] <= TODAY).length;
  const t = band.dataset;
  document.getElementById('cardMsg').textContent = n ? (t.due || '').replace('{n}', num(n)) : (t.none || '');
  band.hidden = false;
})();

/* ---- quiz and memory cards: a double tap counts once ----
   after the first tap the page moves under the finger, so the second one would answer the next question,
   judge a card before its answer is read, or open a link in the footer (and the quiz is lost). */
(function () {
  const box = document.querySelector('#qcard, #cBox'); if (!box) return;
  let last = null;
  document.addEventListener('click', e => {
    if (last && e.detail && e.timeStamp - last.timeStamp < 500 && Math.hypot(e.clientX - last.clientX, e.clientY - last.clientY) < 24) { e.preventDefault(); e.stopPropagation(); return; }
    last = box.contains(e.target) && e.target.closest('button') ? e : null;
  }, true);
})();

/* press feedback: a control you really can press dips a little, so the tap is seen to land.
   Nothing happens on things that do nothing (a tile with no link, the page you are already on, a chosen tab). */
(function () {
  const SEL = '.btn, .pill, .chip, .cats button, .daytabs button, .donebtn, .tasksl, .tbtn, a.lang, .qopt, .scard, .points li.live, .pager a, .fs-ctl button, details > summary';
  const flat = p => p.replace(/index\.html$/, '').replace(/\/$/, '');
  let cur = null, timer = 0;
  const stop = () => { if (cur) cur.classList.remove('tapfx'); cur = null; clearTimeout(timer); };
  document.addEventListener('pointerdown', e => {
    if (e.button > 0 || !e.target.closest) return;
    const t = e.target.closest(SEL);
    if (!t || t.disabled || t.getAttribute('aria-disabled') === 'true') return;
    const hit = e.target.closest('a, button, summary, label, [role=tab]');
    if (!hit || !(hit === t || t.contains(hit))) return;                       /* the touch is not on something pressable */
    if (t.matches('.on, [aria-selected=true], [aria-current]') || t.closest('[aria-current]')) return;   /* already chosen */
    if (hit.tagName === 'A' && hit.href && !hit.hash && flat(hit.pathname) === flat(location.pathname)) return; /* the page you are on */
    stop(); void t.offsetWidth; t.classList.add('tapfx'); cur = t;
    timer = setTimeout(stop, 400);
  }, { passive: true });
  ['pointercancel', 'scroll'].forEach(ev => document.addEventListener(ev, stop, { passive: true, capture: true }));
})();

/* ---- حركة هادئة من Blender (ظل الغصن، ضوء الإنجاز، لمعة الشعار، رسم خط المراحل) ----
   كلها طبقات فوق الصور الحالية؛ تتوقف مع «تقليل الحركة» وتوفير البيانات. المقاطع في assets/motion/ */
(()=>{
const R=matchMedia('(prefers-reduced-motion: reduce)').matches,S=navigator.connection&&navigator.connection.saveData;
const css=document.querySelector('link[href$="site.css"]');if(!css)return;const B=css.href.replace(/site\.css.*$/,'motion/');
function vid(n,loop,pre){const v=document.createElement('video');v.muted=true;v.defaultMuted=true;v.playsInline=true;v.loop=loop;v.preload=pre||'auto';
 v.setAttribute('muted','');v.setAttribute('playsinline','');v.setAttribute('aria-hidden','true');v.setAttribute('tabindex','-1');
 v.disablePictureInPicture=true;v.disableRemotePlayback=true;
 const a=document.createElement('source');a.src=B+n+'.webm';a.type='video/webm; codecs="vp9"';
 const m=document.createElement('source');m.src=B+n+'.mp4';m.type='video/mp4';v.append(a,m);
 m.addEventListener('error',()=>v.remove());return v}
function play(v){const p=v.play();if(p&&p.catch)p.catch(()=>v.remove())}  // e.g. iOS low-power mode: no video, no play icon
// 4. «النقطة والسطر»: the stage line draws itself up to where the student is, only if it is on screen when the page opens
const j=document.querySelector('.hxj');
if(j&&!R){const r=j.getBoundingClientRect();if(r.top<innerHeight&&r.bottom>0){const done=j.querySelectorAll('li[data-state=done]').length;
 j.style.setProperty('--mo-d',(.2+done*.35)+'s');j.classList.add('mo-in')}}
if(R||S)return;
const gated=()=>document.documentElement.classList.contains('gated');
// 1. moving branch shadow over today's hero photo: starts after the page has loaded and the entry screen is gone
const h=document.querySelector('.hxhero');
if(h){let v=null,seen=false;
 const sync=()=>{if(!v||!v.isConnected)return;seen&&!document.hidden&&!gated()?play(v):v.pause()};
 const start=()=>{if(v||gated())return;v=vid('hero-shadow',true,'none');v.className='mo-shadow';h.prepend(v);v.preload='auto';sync()};
 new IntersectionObserver(es=>{seen=es[0].isIntersecting;sync()}).observe(h);
 document.addEventListener('visibilitychange',sync);
 const go=()=>{start();if(!v)new MutationObserver((_,o)=>{if(!gated()){o.disconnect();start()}}).observe(document.documentElement,{attributes:true,attributeFilter:['class']})};
 document.readyState==='complete'?go():addEventListener('load',go)}
// 2. completion light: once, on the cover, when the student marks the lesson done
function sweep(c){if(!c||c.querySelector('.mo-sweep'))return;const v=vid('done-light',false);v.className='mo-sweep';c.appendChild(v);
 v.addEventListener('ended',()=>v.remove());play(v)}
function when(el,fn){new IntersectionObserver((es,o)=>{if(es[0].isIntersecting){o.disconnect();setTimeout(fn,300)}},{threshold:.7}).observe(el)}
const key=(location.pathname.match(/\/([lf]\d+)\/(index\.html)?$/)||[])[1];
document.addEventListener('click',e=>{const b=e.target.closest('.donebtn[data-done$=":lesson"]');if(!b||!key)return;
 setTimeout(()=>{if(b.getAttribute('aria-pressed')!=='true')return;const c=document.querySelector('.lcov');if(!c)return;
  const r=c.getBoundingClientRect();if(r.bottom>0&&r.top<innerHeight)return sweep(c);
  try{localStorage.setItem('wt.mo.done',key)}catch(_){}
  when(c,()=>{sweep(c);try{localStorage.removeItem('wt.mo.done')}catch(_){}})},80)});
let p=null;try{p=localStorage.getItem('wt.mo.done')}catch(_){}
if(p&&/^[lf]\d+$/.test(p)){const c=document.querySelector('a.lth[href="'+p+'/index.html"] .lcov, a.lth[href$="/'+p+'/index.html"] .lcov');
 if(c)when(c,()=>{sweep(c);try{localStorage.removeItem('wt.mo.done')}catch(_){}})}
// 3. entry screen: a narrow gold light passes once over the original logo after it appears
let tries=0;const g=()=>{const gl=document.querySelector('#gate .glogo');if(!gl){if(++tries<40)setTimeout(g,100);return}
 if(document.querySelector('.mo-glint'))return;const v=vid('logo-glint',false);v.className='mo-glint';
 setTimeout(()=>{v.style.top=gl.offsetTop+'px';gl.after(v);play(v)},2300);v.addEventListener('ended',()=>v.remove())};
if(document.documentElement.classList.contains('gated'))g();
})()
