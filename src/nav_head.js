// سجلّ التنقّل في الموقع (يُضمَّن في رأس كل صفحة قبل أي سكربت آخر).
// يحفظ لهذه النافذة قائمة بصفحات سجلّ الرجوع ومواضعها، فيستطيع أي رابط أن يعرف:
// هل الصفحة المطلوبة موجودة قبلي في السجل؟ فيرجع إليها بدل أن يضيف نسخة جديدة منها.
// القواعد:
//  - رابط إلى صفحة موجودة قبلي في السجل: رجوع إليها (لا تكرار).
//  - التنقّل بين الأقسام الرئيسية (الرئيسية، الواجبات، الباحث): من الرئيسية يضيف، وبين غيرها يستبدل.
//  - أدوات الدرس الواحد، والدرس السابق والتالي: تستبدل (أخوة في المستوى نفسه).
//  - روابط «رجوع» ومسار الصفحة إلى صفحة غير موجودة في السجل: تستبدل.
//  - غير ذلك (نزول إلى صفحة أعمق): يضيف كالمعتاد.
(function () {
  var K = 'wt.nav', P = 'wt.nav.p', H = history, d = null, cur = -1, ss;
  try { ss = window.sessionStorage; } catch (e) { ss = null; }
  if (!ss || !H.replaceState) return;
  var RS = function (s, u) { if (u === undefined) H.replaceState(s, ''); else H.replaceState(s, '', u); };
  function rd(k) { try { return JSON.parse(ss.getItem(k)); } catch (e) { return null; } }
  function wr(k, v) { try { if (v == null) ss.removeItem(k); else ss.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function here() { return location.pathname + location.search + location.hash; }
  function pg(u) { return u.split('#')[0].replace(/\/(\?|$)/, '/index.html$1'); }
  function key(u) { return pg(u).replace(/^\/tr\//, '/'); }   // الصفحة ونظيرتها باللغة الأخرى موضع واحد
  function st() { var s = H.state; return s && typeof s === 'object' ? s : null; }
  function merged(o) { var s = st() || {}, r = {}, k; for (k in s) r[k] = s[k]; for (k in o) r[k] = o[k]; return r; }
  function mark() { if (cur < 0) return; var s = st(); if (s && s.__i === cur) return; try { RS(merged({ __i: cur })); } catch (e) {} }
  function rec() { if (cur < 0 || !d) return; var o = d.s[cur], u = here(); d.s[cur] = o && o.u === u ? o : { u: u }; d.c = cur; wr(K, d); }
  function fresh() { if (!d) d = rd(K); }
  // رقم موضع جديد أُضيف للتوّ: هو آخر السجل. والمتصفح يحتفظ بخمسين موضعًا فقط، فعندها يُحسب من آخر موضع معروف
  function at() {
    var L = H.length;
    if (L < 50) return L - 1 - d.b;
    if (typeof d.c !== 'number' || d.c < 0) return -1;
    var a = d.c + 1; d.b = L - 1 - a; return a;
  }
  // موضع هذه الصفحة في السجل بعد فتحها
  function place(persisted) {
    var s = st(), i = s && typeof s.__i === 'number' ? s.__i : null, p = rd(P), L = H.length, n;
    try { n = (performance.getEntriesByType('navigation')[0] || {}).type; } catch (e) { n = ''; }
    if (!n) { try { n = ['navigate', 'reload', 'back_forward'][performance.navigation.type] || ''; } catch (e) { n = ''; } }
    if (p && (Date.now() - p.t > 60000)) p = null;
    d = rd(K);
    if (!d || !d.s) { cur = i > 0 ? i : 0; d = { b: L - 1 - cur, s: [] }; }
    else if (i !== null) cur = i;
    else if (persisted) cur = -1;
    else if (p && p.m === 'r' && p.f >= 0 && L - 1 - d.b >= p.f && n !== 'back_forward' && (!p.u || pg(p.u) === pg(location.pathname + location.search))) cur = p.f;
    else if (n === 'navigate' || n === 'prerender') {
      var a = at(), c = typeof d.c === 'number' ? d.c : a - 1;
      if (a < 0) { d = { b: L - 1, s: [] }; cur = 0; }
      else {
        for (var j = c + 1; j < a; j++) d.s[j] = null;
        d.s.length = a + 1; cur = a;
        // الموضع السابق: صفحة من الموقع جئنا منها، أو صفحة خارجه (فلا يُرجَع عبرها)
        var rf = ''; try { var ru = new URL(document.referrer); if (ru.origin === location.origin) rf = ru.pathname + ru.search; } catch (e) {}
        if (a > 0) { var pr = d.s[a - 1]; if (!rf) d.s[a - 1] = null; else if (!pr || pg(pr.u) !== pg(rf)) d.s[a - 1] = { u: rf }; }
      }
    } else cur = -1;
    if (p && p.m !== 'g') wr(P, null);
    rec(); mark();
    // وصلنا برجوع طلبه رابط: تأكّد أنها الصفحة المقصودة، ثم انتقل إلى القسم المطلوب منها إن كان له علامة (#)
    if (p && p.m === 'g') {
      wr(P, null);
      if (cur !== p.j || !(persisted || n === 'back_forward')) return;   // طلب رجوع قديم لم يتم: يُهمَل
      var to = new URL(p.to, location.href);
      if (pg(to.pathname + to.search) !== pg(location.pathname + location.search)) { wr(P, { m: 'r', f: cur, u: to.href, t: Date.now() }); location.replace(to.href); return; }
      if (to.hash && to.hash !== location.hash && pg(to.pathname + to.search) === pg(location.pathname + location.search)) {
        try { RS(st(), to.pathname + to.search + to.hash); } catch (e) {}
        rec();
        var jump = function () { var t = document.getElementById(decodeURIComponent(to.hash.slice(1))); if (t) t.scrollIntoView({ block: 'start' }); };
        if (document.readyState === 'complete') requestAnimationFrame(jump); else addEventListener('load', function () { setTimeout(jump, 0); });
      }
    }
  }
  place(false);
  addEventListener('pageshow', function (e) { if (e.persisted) place(true); });
  addEventListener('popstate', function () {
    fresh(); var s = st();
    if (s && typeof s.__i === 'number') cur = s.__i;
    else cur = -1;   // موضع لا نعرف رقمه: لا يُخمَّن، فتعمل الروابط كالمعتاد حتى أول انتقال جديد
    rec();
  });
  addEventListener('pagehide', function () {
    fresh(); if (cur < 0 || !d) return;
    var r = d.s[cur]; if (r && r.u === here()) { r.y = Math.round(window.scrollY); wr(K, d); }
  });

  var N = window.__nav = {
    // أقرب موضع قبلي في السجل لهذه الصفحة (exact: مع العلامة #)، أو -1
    find: function (u, exact) {
      fresh(); if (cur < 0 || !d) return -1;
      var k = exact ? u : key(u);
      for (var j = cur - 1; j >= 0; j--) { var r = d.s[j]; if (!r) break; if ((exact ? r.u : key(r.u)) === k) return j; }
      return -1;
    },
    // هل كل المواضع من j إلى الحالي في الصفحة نفسها؟ (للرجوع داخل الباحث دون مغادرته)
    same: function (j) { fresh(); var p = pg(here()); for (var k = j; k < cur; k++) { var r = d && d.s[k]; if (!r || pg(r.u) !== p) return false; } return true; },
    go: function (j, to) { if (to) wr(P, { m: 'g', j: j, to: to, t: Date.now() }); H.go(j - cur); },
    push: function (u) {
      fresh(); var r = d && cur >= 0 && d.s[cur]; if (r) { r.y = Math.round(window.scrollY); }
      if (d) d.c = cur;
      H.pushState({}, '', u);
      if (d) { var a = at(); if (a >= 0) { d.s.length = a + 1; cur = a; } else cur = -1; }
      mark(); rec();
    },
    rep: function (u) { try { RS(merged({ __i: cur }), u); } catch (e) { location.replace(u); return; } rec(); },
    R: function (u) { var o = { m: 'r', f: cur, t: Date.now() }; if (u) { try { var x = new URL(u, location.href); o.u = x.pathname + x.search; } catch (e) {} } wr(P, o); },   // قبل location.replace في أي سكربت
    patch: function (o) { try { RS(merged(o)); } catch (e) {} },
    y: function () { fresh(); var r = d && cur >= 0 && d.s[cur]; return r && r.u === here() && typeof r.y === 'number' ? r.y : null; }
  };

  var TOP = /\/(tr\/)?(index\.html|tasks\.html|hadith\.html)$/, HOME = /\/(tr\/)?index\.html$/;
  var TOOL = /^(.*\/[lf]\d+\/)(?!index\.html)[\w-]+\.html$/;
  function dir(p) { return p.slice(0, p.lastIndexOf('/') + 1); }
  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || a.target || a.hasAttribute('download')) return;
    if (a.matches('a.lang[hreflang]')) { N.R(a.href); return; }   // زر اللغة يستبدل الصفحة بنظيرتها
    var u; try { u = new URL(a.href, location.href); } catch (x) { return; }
    wr(P, null);
    if (u.origin !== location.origin || /\.(pdf|mp4|mp3|jpe?g|png|webp|zip)$/i.test(u.pathname)) return;
    var tp = pg(u.pathname + u.search), hp = pg(location.pathname + location.search);
    if (tp === hp) {
      if (u.hash) return;                       // قسم في الصفحة نفسها: يتولاه site.js دون إضافة إلى السجل
      e.preventDefault();                       // الصفحة نفسها: صعود إلى أعلاها بدل إعادة فتحها
      if (location.hash) { try { RS(st(), u.pathname + u.search); } catch (x) {} rec(); }
      window.scrollTo(0, 0); return;
    }
    var ngo = function () { if (window.__ngo) window.__ngo(); };
    var j = N.find(tp);
    if (j >= 0) { e.preventDefault(); ngo(); N.go(j, u.href); return; }
    var tt = TOOL.exec(tp), ht = TOOL.exec(hp);
    var up = !!(a.closest('nav.crumbs, .hxcr') || a.classList.contains('hxback') || a.classList.contains('hxbk') || a.classList.contains('brand') ||
      (ht && tp === dir(hp) + 'index.html'));
    var lateral = (TOP.test(tp) && TOP.test(hp) && !HOME.test(hp)) ||
      (tt && ht && tt[1] === ht[1]) || !!a.closest('nav.hxpg');
    if (up || lateral) { e.preventDefault(); ngo(); N.R(u.href); location.replace(u.href); }
  });
})();
