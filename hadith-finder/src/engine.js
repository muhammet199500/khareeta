// محرك البيانات والبحث: يحمّل ملف كل لغة عند الحاجة، ويبني الفهرس، ويبحث. يعمل داخل Web Worker أو في الصفحة نفسها (للمقارنة)
// بالشيفرة نفسها. لا يلمس الصفحة (DOM). الرسائل: {id, cmd, ...} ← ردّ {id, ok, result|error}.
function makeEngine(C, post) {
  "use strict";
  var PRE = ["و", "ف", "ب", "ل", "ك"], manifest = null, base = "", L = { ar: null, tr: null }, loading = {};
  function now() { return (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now(); }

  function load(lang) {
    if (L[lang]) return Promise.resolve(L[lang]);
    if (loading[lang]) return loading[lang];
    var f = manifest.files[lang], t0 = now(), t = {};
    loading[lang] = fetch(base + f.file).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status + " " + f.file);
      return r.text();
    }).then(function (txt) {
      t.fetch = now() - t0; var t1 = now(), data = JSON.parse(txt); t.parse = now() - t1; t1 = now();
      var map = new Map();
      data.docs.forEach(function (d) { map.set(d.id, d); });
      var index = lang === "ar" ? new C.Index(data.docs, C.tokAr, { pre: PRE }) : new C.Index(data.docs, C.tokTr);
      t.build = now() - t1; t.chars = txt.length;
      L[lang] = { docs: map, index: index, meta: data.meta, timing: t };
      return L[lang];
    }).catch(function (e) { delete loading[lang]; throw e; });
    return loading[lang];
  }

  // يفصل ما ورد في الشرح فقط (ضعيف) عن غيره، ويحفظ ترتيب كل مجموعة
  function split(raw) {
    var main = [], weak = [];
    raw.forEach(function (h) { (h.where === "explanation" ? weak : main).push(h); });
    return { all: main.concat(weak), nMain: main.length, partial: !!raw.partial, truncated: !!raw.truncated };
  }

  var H = {
    init: function (m) {
      base = m.url.replace(/[^/]*$/, "");
      return fetch(m.url, { cache: "no-cache" }).then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status + " manifest");
        return r.json();
      }).then(function (j) { manifest = j; return j; });
    },
    load: function (m) { return load(m.lang).then(function (s) { return { lang: m.lang, timing: s.timing, count: s.docs.size, vocab: s.index.vocab.length }; }); },
    search: function (m) {
      return load(m.lang).then(function (s) {
        var raw = s.index.search(m.q), sp = split(raw);
        return { lang: m.lang, hits: sp.all, nMain: sp.nMain, partial: sp.partial, truncated: sp.truncated, sets: s.index.matchSets(m.q) };
      });
    },
    // يعيد لكل معرّف {id, ar, tr} من اللغات المطلوبة في need (يحمّل ما ينقص)
    docs: function (m) {
      return Promise.all(m.need.map(load)).then(function () {
        return m.ids.map(function (id) {
          return { id: id, ar: L.ar && L.ar.docs.get(id) || null, tr: L.tr && L.tr.docs.get(id) || null };
        });
      });
    }
  };
  return {
    handle: function (m) {
      var fn = H[m.cmd];
      if (!fn) { post({ id: m.id, ok: false, error: "أمر غير معروف" }); return; }
      Promise.resolve().then(function () { return fn(m); }).then(
        function (r) { post({ id: m.id, ok: true, result: r }); },
        function (e) { post({ id: m.id, ok: false, error: String(e && e.message || e) }); });
    }
  };
}
