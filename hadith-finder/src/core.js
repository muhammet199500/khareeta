// نواة البحث في أحاديث HadeethEnc: تطبيع، فهرسة، مطابقة العبارة. لا تلمس الصفحة (DOM)، فتُختبر وحدها.
(function (root) {
  "use strict";
  var TASH = /[ؐ-ًؚ-ٰٟۖ-ۭـ]/g;
  var AR_LETTER = /[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]/;

  function normAr(s) {
    s = String(s).normalize("NFKC").replace(TASH, "");
    s = s.replace(/[إأآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه").replace(/ؤ/g, "و").replace(/ئ/g, "ي");
    return s.replace(/[^\p{L}\p{N}\s]/gu, " ");
  }
  function normTr(s) {
    s = String(s).normalize("NFC").replace(/['’ʼ`´]/g, "").replace(/[\u0300-\u036F]/g, "");
    s = s.replace(/İ/g, "i").replace(/I/g, "ı").toLowerCase();
    s = s.replace(/ı/g, "i").replace(/ş/g, "s").replace(/ğ/g, "g").replace(/ç/g, "c").replace(/ö/g, "o").replace(/ü/g, "u");
    s = s.replace(/[âáà]/g, "a").replace(/î/g, "i").replace(/û/g, "u");
    return s.replace(/[^\p{L}\p{N}\s]/gu, " ");
  }
  function toks(s) { return s.split(/\s+/).filter(function (t) { return t.length > 1; }); }
  // نُبقي أسماء/أدوات تبدأ بـ«ال» أصلًا (الله، الذي…) ولا نقصّها؛ ونزيل «ال» مع حروف العطف/الجر قبلها (وال، بال، فال، كال، لل)
  // الكلمات مكتوبة بصورتها بعد التطبيع (آ←ا، ئ←ي)، والمطابقة بنهاية الكلمة لا ببدايتها:
  // لو كانت بالبداية لعُدَّت «التيمم» من الاستثناءات فلا تُقصّ «ال» منها، فلا يجدها من بحث بـ«تيمم» (العيب 5-أ).
  var KEEP = /^[وفبكل]?(?:الله|اللهم|الذي|الذين|التي|اللذان|اللذين|اللتان|اللتين|اللاتي|اللايي|الان)$/;
  function stemAr(t) {
    if (KEEP.test(t)) return t;
    var m = /^[وفبكل]?ال(.{3,})$/.exec(t) || /^[وف]?لل(.{3,})$/.exec(t);
    return m ? m[1] : t;
  }
  function tokAr(s) { return toks(normAr(s)).map(stemAr); }
  function tokTr(s) { return toks(normTr(s)); }
  function isArabicQuery(q) { return AR_LETTER.test(q); }

  var FIELDS = [[3, "title"], [2, "hadith_text"], [1, "explanation"]];
  var LABEL = { title: "title", hadith_text: "text", explanation: "explanation" };

  // docs: [{id, title, hadith_text, explanation, ...}]
  function Index(docs, tokf, opts) {
    this.tokf = tokf; this.pre = (opts && opts.pre) || []; this.docs = new Map(); this.post = new Map(); var vocab = new Set();
    for (var n = 0; n < docs.length; n++) {
      var d = docs[n], t = {};
      for (var k = 0; k < FIELDS.length; k++) {
        var f = FIELDS[k][1]; t[f] = tokf(d[f] || "");
        for (var j = 0; j < t[f].length; j++) vocab.add(t[f][j]);
      }
      this.docs.set(d.id, t);
      for (var kk = 0; kk < FIELDS.length; kk++) {
        var seen = t[FIELDS[kk][1]];
        for (var m = 0; m < seen.length; m++) {
          var w = seen[m], s = this.post.get(w);
          if (!s) { s = new Set(); this.post.set(w, s); }
          s.add(d.id);
        }
      }
    }
    this.vocab = Array.from(vocab).sort();
  }
  Index.prototype.expand = function (t) {
    var out = this.expandBase(t);
    if (out.indexOf(t) < 0) out.push(t);
    for (var i = 0; i < this.pre.length; i++) if (this.post.has(this.pre[i] + t)) out.push(this.pre[i] + t); // «ومن» لمن بحث بـ«من»
    return out;
  };
  Index.prototype.expandBase = function (t) {
    if (t.length < 3) return [t];
    var lo = 0, hi = this.vocab.length;
    while (lo < hi) { var mid = (lo + hi) >> 1; if (this.vocab[mid] < t) lo = mid + 1; else hi = mid; }
    var out = [];
    while (lo < this.vocab.length && this.vocab[lo].indexOf(t) === 0 && out.length < 300) out.push(this.vocab[lo++]);
    return out;
  };
  var MAXQ = 12;
  function union(self, e) { var u = new Set(); e.forEach(function (x) { var s = self.post.get(x); if (s) s.forEach(function (id) { u.add(id); }); }); return u; }
  // يعيد مصفوفة [{id, score, where, phrase, single, partial?, matched?, of?}] مرتبة.
  // where = title|text|explanation ؛ phrase = كلمات الاستعلام متتالية بالترتيب ؛ partial = تطابق كل الكلمات إلا واحدة.
  // خصائص على المصفوفة: truncated (قُصَّ الاستعلام إلى أول MAXQ كلمة) و partial.
  Index.prototype.search = function (q) {
    var all = this.tokf(q), qt = all.slice(0, MAXQ), res = [];
    res.truncated = all.length > MAXQ; res.partial = false;
    if (!qt.length) return res;
    var self = this, exp = qt.map(function (t) { return new Set(self.expand(t)); }), cand = null, nq = exp.length;
    exp.forEach(function (e) {
      var u = union(self, e);
      if (cand === null) cand = u; else { var nx = new Set(); u.forEach(function (id) { if (cand.has(id)) nx.add(id); }); cand = nx; }
    });
    cand.forEach(function (id) {
      var best = 0, where = "", phrase = false;
      for (var k = 0; k < FIELDS.length; k++) {
        var w = FIELDS[k][0], f = FIELDS[k][1], tk = self.docs.get(id)[f], ph = false;
        for (var p = 0; p + nq <= tk.length && !ph; p++) {
          var ok = true;
          for (var j = 0; j < nq; j++) if (!exp[j].has(tk[p + j])) { ok = false; break; }
          if (ok) ph = true;
        }
        var present = ph || exp.every(function (e) { return tk.some(function (t) { return e.has(t); }); });
        var sc = ph ? w * 10 : present ? w : 0;
        if (sc > best) { best = sc; where = LABEL[f]; phrase = ph; }
      }
      if (best > 0) res.push({ id: id, score: best, where: where, phrase: phrase, single: nq === 1 });
    });
    res.sort(function (a, b) { return b.score - a.score || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0); });
    if (res.length || nq < 3) return res;
    // لا تطابق كامل: نبحث عن حديث يطابق كل الكلمات إلا واحدة (داخل حقل واحد)، ونُعلِّمه partial
    var need = nq - 1, cnt = new Map(), wt = [], N = self.docs.size;
    exp.forEach(function (e) { var u = union(self, e); wt.push(Math.log(N / (1 + u.size)) + 0.1); u.forEach(function (id) { cnt.set(id, (cnt.get(id) || 0) + 1); }); });
    cnt.forEach(function (c, id) {
      if (c < need) return;
      var bm = 0, bs = 0, bw = 0, where = "";
      for (var k = 0; k < FIELDS.length; k++) {
        var tk = self.docs.get(id)[FIELDS[k][1]], m = 0, sw = 0;
        for (var j = 0; j < nq; j++) { var e = exp[j]; if (tk.some(function (t) { return e.has(t); })) { m++; sw += wt[j]; } }
        if (m >= need && (sw > bs || (sw === bs && FIELDS[k][0] > bw))) { bm = m; bs = sw; bw = FIELDS[k][0]; where = LABEL[FIELDS[k][1]]; }
      }
      if (bm >= need) res.push({ id: id, score: bs * 100 + bw, where: where, phrase: false, single: false, partial: true, matched: bm, of: nq });
    });
    res.sort(function (a, b) { return b.score - a.score || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0); });
    if (res.length > 60) res.length = 60;
    res.partial = res.length > 0;
    return res;
  };

  // مجموعات الكلمات الموسَّعة لكل كلمة استعلام: مصفوفات نصوص صغيرة، تُنقل من الـWorker إلى الصفحة للتظليل
  Index.prototype.matchSets = function (q) {
    var self = this;
    return this.tokf(q).slice(0, MAXQ).map(function (t) { return self.expand(t); });
  };
  // يعيد دالة تقول: هل هذه الكلمة (كما تظهر في النص) تطابق إحدى كلمات الاستعلام؟ للتظليل فقط. لا تحتاج الفهرس
  function makeMatcher(sets, tokf) {
    var ss = sets.map(function (a) { return new Set(a); });
    return function (word) {
      var tk = tokf(word); if (!tk.length) return false;
      for (var i = 0; i < tk.length; i++) for (var j = 0; j < ss.length; j++) if (ss[j].has(tk[i])) return true;
      return false;
    };
  }
  Index.prototype.matcher = function (q) { return makeMatcher(this.matchSets(q), this.tokf); };

  var api = { MAXQ: MAXQ, makeMatcher: makeMatcher, normAr: normAr, normTr: normTr, tokAr: tokAr, tokTr: tokTr, isArabicQuery: isArabicQuery, Index: Index };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.HadithCore = api;
})(typeof self !== "undefined" ? self : this);
