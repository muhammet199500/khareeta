// محرك الموسوعة بالأجزاء: لا يحمّل إلا ما يلزم الطلب (كتلة من الأحاديث، أو جزءًا من فهرس الكلمات، أو قوائم أبواب)،
// فلا يزيد زمن الفتح ولا ذاكرة الهاتف بزيادة الأحاديث. ونتائج البحث هي نتائج Index في hadith-core.js نفسها:
// العدد والترتيب والدرجات والتظليل (يفحص ذلك hadith-finder/tools/check_same.mjs على البيانات كلها).
// الأجزاء يولّدها hadith-finder/tools/build_index.mjs، واسم كل جزء من بصمة محتواه، فلا يختلط إصداران.
// يعمل داخل Web Worker، أو في الصفحة نفسها إن تعذّر. لا يلمس الصفحة (DOM).
// الرسائل: {id, cmd, ...} ← ردّ {id, ok, result|error}. ورسالة {changed, manifest} بلا id: حُدِّثت البيانات والصفحة مفتوحة.
function makePartsEngine(C, post) {
  "use strict";
  var NAME = /^(ar|tr)-(docs|words|lists|tree|more)-([0-9a-f]{10})\.json$/;   // لا يُجلب ملف باسم غير متوقع من البيان
  var PRE = ["و", "ف", "ب", "ل", "ك"], WHERE = ["title", "text", "explanation"], MAXW = 300;
  var CH = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_", VAL = [];
  for (var c = 0; c < 64; c++) VAL[CH.charCodeAt(c)] = c;
  var man = null, url = "", base = "", refreshing = null;

  // ------------------------------------------------ جلب الأجزاء، بذاكرة محدودة: الأقدم استعمالًا يخرج أولًا
  // 12 م.ب من الملفات: تكفي بحثًا متتابعًا في موسوعة اليوم بلا إعادة فتح للأجزاء (مع 6 كان أبطأ ثلاث مرات)، ولا تزيد بزيادة الأحاديث
  var MEM = 12e6, mem = new Map(), used = 0, loading = new Map();
  function fingerprint(buf) {
    var s = typeof crypto !== "undefined" && crypto.subtle; if (!s) return Promise.resolve("");
    return s.digest("SHA-256", buf).then(function (h) {
      return Array.prototype.map.call(new Uint8Array(h, 0, 5), function (b) { return (b < 16 ? "0" : "") + b.toString(16); }).join("");
    });
  }
  // جزء تالف (بصمته لا تطابق اسمه) يُطلب مرة أخرى من الخادم مباشرة، ولا يُعرض منه شيء أبدًا
  function download(name, again) {
    return fetch(base + "parts/" + name, again ? { cache: "reload" } : {}).then(function (r) {
      if (!r.ok) { var e = new Error("HTTP " + r.status + " " + name); e.gone = r.status === 404 || r.status === 410; throw e; }
      return r.arrayBuffer();
    }).then(function (buf) {
      return fingerprint(buf).then(function (h) {
        var data = null;
        if (!h || h === NAME.exec(name)[3]) try { data = JSON.parse(new TextDecoder().decode(buf)); } catch (e) {}
        if (data) return { data: data, size: buf.byteLength };
        if (again) throw new Error("ملف تالف " + name);
        return download(name, true);
      });
    });
  }
  function part(name) {
    if (!NAME.test(String(name || ""))) return Promise.reject(new Error("اسم ملف بيانات غير متوقع"));
    var hit = mem.get(name);
    if (hit) { mem.delete(name); mem.set(name, hit); return Promise.resolve(hit.data); }
    var job = loading.get(name), now = Date.now();
    if (job && now - job.since < 20000) return job.done;    // طلب واحد يكفي الجميع. والمعلَّق لا يُنتظر: إعادة البحث تطلبه من جديد
    job = { since: now }; loading.set(name, job);
    function end() { if (loading.get(name) === job) loading.delete(name); }
    job.done = download(name).then(function (x) {
      var d = open(NAME.exec(name)[2], x.data);
      end(); if (mem.has(name)) return d;
      mem.set(name, { data: d, size: x.size }); used += x.size;
      mem.forEach(function (v, k) { if (used > MEM && k !== name) { mem.delete(k); used -= v.size; } });
      return d;
    }, function (e) { end(); throw e; });
    return job.done;
  }
  function sums(a) { var q = 0; return a.map(function (g) { return q += g; }); }
  function open(kind, d) {
    var m = new Map();
    if (kind === "words") return { w: d.w.split(" "), p: d.p.split(" ") };
    if (kind === "docs" || kind === "more") { d.docs.forEach(function (x, i) { m.set(x.id, i); }); return { docs: d.docs, at: m }; }
    if (kind === "tree") { (d.cats || []).forEach(function (x) { m.set(x[0], x); }); return { cats: d.cats, cat: m, ids: Int32Array.from(sums(d.ids)) }; }
    return d;
  }

  // ------------------------------------------------ البيان: كل طلب يعمل على نسخة واحدة منه من أوله إلى آخره
  function manifest() {
    return fetch(url, { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status + " manifest");
      return r.json();
    }).then(function (j) {
      if (!j || !j.parts || j.parts.v !== 1) throw new Error("البيان لا يذكر أجزاء الموسوعة");
      var key = JSON.stringify(j.parts), l;
      if (man && man.key === key) return man;
      for (l in j.parts.langs) { var L = j.parts.langs[l], n = 0; L.from = L.docs.map(function (b) { n += b[3]; return n - b[3]; }); }
      man = { key: key, json: j, langs: j.parts.langs }; return man;
    });
  }
  function lang(P, l) { var L = P && P.langs[l]; if (!L) throw new Error("لغة غير معروفة"); return L; }

  // ------------------------------------------------ الأحاديث: الأجزاء متتالية بترتيب المصدر، ولكل جزء أول معرّف فيه وآخره
  function holding(list, id) {
    if (!/^(0|[1-9]\d{0,6})$/.test(id)) return -1;
    var lo = 0, hi = list.length, v = +id;
    while (lo < hi) { var mid = (lo + hi) >> 1; if (list[mid][2] < v) lo = mid + 1; else hi = mid; }
    return lo < list.length && list[lo][1] <= v ? lo : -1;
  }
  // يعيد خريطة: المعرّف ← [السجل، موضعه في جزئه، رقم الجزء]
  function pick(list, ids) {
    var need = new Map(), got = new Map();
    ids.forEach(function (id) { var b = holding(list, id); if (b >= 0) { if (!need.has(b)) need.set(b, []); need.get(b).push(id); } });
    return Promise.all(Array.from(need.keys()).map(function (b) {
      return part(list[b][0]).then(function (x) { need.get(b).forEach(function (id) { var i = x.at.get(id); if (i != null) got.set(id, [x.docs[i], i, b]); }); });
    })).then(function () { return got; });
  }
  function row(d) { return { id: d.id, title: d.title, grade: d.grade }; }
  function span(L, from, to) {
    var out = [], jobs = [];
    to = Math.min(to, L.n);
    L.docs.forEach(function (b, k) {
      var a = Math.max(from, L.from[k]), z = Math.min(to, L.from[k] + b[3]);
      if (a < z) jobs.push(part(b[0]).then(function (x) { for (var i = a; i < z; i++) out[i - from] = row(x.docs[i - L.from[k]]); }));
    });
    return Promise.all(jobs).then(function () { return out; });
  }
  // أحاديث باب بترتيب المصدر: {rows: سطور الملف، at: مواضع أحاديث الباب فيها}
  function category(L, ctx) {
    var m = /^c(\d{1,6})$/.exec(ctx), none = { rows: [], at: [] };
    if (!m) return Promise.resolve(none);
    return part(L.tree).then(function (t) {
      var c = t.cat.get(m[1]); if (!c || c[4] < 0) return none;
      return part(L.lists[c[4]]).then(function (f) { return { rows: f.rows, at: sums(f.cats[m[1]]) }; });
    });
  }

  // ------------------------------------------------ فهرس الكلمات: مرتّب بمفتاح الكلمة (الكلمة بلا الحرف المتصل بأولها)
  function keyOf(l, w) { return l === "ar" && w.length > 2 && PRE.indexOf(w.charAt(0)) >= 0 ? w.slice(1) : w; }
  // يمرّ على كلمات المفتاح k (أو ما يبدأ به) بالترتيب، ويحمّل الجزء التالي عند الحاجة فقط. each يعيد false ليتوقف
  function walk(P, l, k, prefix, each) {
    var list = lang(P, l).words, lo = 0, hi = list.length;
    while (hi - lo > 1) { var mid = (lo + hi) >> 1; if (list[mid][1] <= k) lo = mid; else hi = mid; }
    function step(f) {
      return part(list[f][0]).then(function (x) {
        var a = 0, z = x.w.length, y;
        while (a < z) { var h = (a + z) >> 1; if (keyOf(l, x.w[h]) < k) a = h + 1; else z = h; }
        for (; a < x.w.length; a++) {
          y = keyOf(l, x.w[a]);
          if (prefix ? y.indexOf(k) !== 0 : y !== k) return;
          if (each(x.w[a], x.p[a]) === false) return;
        }
        if (prefix && f + 1 < list.length && list[f + 1][1].indexOf(k) === 0) return step(f + 1);
      });
    }
    return list.length ? step(lo) : Promise.resolve();
  }
  // توسيع كلمة الاستعلام كما في Index.expand: أول 300 كلمة تبدأ بها (للثلاثية فأكثر)، ثم هي نفسها، ثم هي بحرف متصل
  function expand(P, l, t) {
    var start = [], post = new Map(), long = t.length > 2;
    return Promise.all([
      walk(P, l, keyOf(l, t), long, function (w, p) {
        if (w.indexOf(t) !== 0) return true;
        start.push(w); post.set(w, p); return start.length < MAXW;
      }),
      l === "ar" ? walk(P, l, t, false, function (w, p) { if (w.length > t.length) post.set(w, p); }) : null
    ]).then(function () {
      var out = long ? start : [t];
      if (out.indexOf(t) < 0) out.push(t);
      if (l === "ar") PRE.forEach(function (x) { if (post.has(x + t)) out.push(x + t); });
      return { words: out, docs: merge(Array.from(new Set(out)).map(function (w) { return post.get(w); })) };
    });
  }
  // سجلّ الكلمة: لكل حديث رمز الحقول، ثم الفرق عن المعرّف السابق، ثم مواضعها في كل حقل (بعددها إن زادت على واحد)
  function reader(p, i) {
    return { i: i, code: function () { return VAL[p.charCodeAt(this.i++)]; },
      num: function () { var v = 0, s = 0, c; do { c = VAL[p.charCodeAt(this.i++)]; v |= (c & 31) << s; s += 5; } while (c & 32); return v; } };
  }
  // المعرّف ← [رمز الحقول التي وردت فيها، ثم لكل كلمة موسَّعة: سجلّها وموضع هذا الحديث فيه]
  function merge(posts) {
    var m = new Map();
    posts.forEach(function (p) {
      if (!p) return;
      var r = reader(p, 0), id = 0, at, h, k, n, e;
      while (r.i < p.length) {
        at = r.i; h = r.code(); id += r.num();
        for (k = 0; k < 3; k++) if (h & 1 << k) for (n = h & 8 << k ? 1 : r.num(); n > 0; n--) r.num();
        e = m.get(id); if (e) { e[0] |= h & 7; e.push(p, at); } else m.set(id, [h & 7, p, at]);
      }
    });
    return m;
  }
  // مواضع الكلمة في حقل واحد من حديث واحد
  function places(e, field) {
    var s = new Set();
    for (var j = 1; j < e.length; j += 2) {
      var r = reader(e[j], e[j + 1]), h = r.code(); r.num();
      for (var k = 0; k <= field; k++) if (h & 1 << k) for (var n = h & 8 << k ? 1 : r.num(), v = 0; n > 0; n--) { v += r.num(); if (k === field) s.add(v); }
    }
    return s;
  }
  function inRow(U, id, field) {        // هل وردت كلمات الاستعلام متتالية بترتيبها؟
    var s = U.map(function (u) { return places(u.get(id), field); }), ok = false;
    s[0].forEach(function (v) { if (!ok) ok = s.every(function (x, j) { return x.has(v + j); }); });
    return ok;
  }
  function byScore(a, b) { return b.score - a.score || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0); }

  // الحساب نفسه الذي في Index.search، على مواضع الكلمات بدل نصوص الأحاديث
  function find(U, N) {
    var nq = U.length, res = [], partial = false, least = U[0];
    U.forEach(function (u) { if (u.size < least.size) least = u; });
    least.forEach(function (x, id) {
      var es = [], j, k, best = 0, where = "", phrase = false, all = 7;
      for (j = 0; j < nq; j++) { es[j] = U[j].get(id); if (!es[j]) return; all &= es[j][0]; }
      for (k = 0; k < 3; k++) if (all & 1 << k) {
        var ph = nq === 1 || inRow(U, id, k), sc = ph ? (3 - k) * 10 : 3 - k;
        if (sc > best) { best = sc; where = WHERE[k]; phrase = ph; }
      }
      if (best > 0) res.push({ id: String(id), score: best, where: where, phrase: phrase, single: nq === 1 });
    });
    res.sort(byScore);
    if (!res.length && nq >= 3) {
      // لا تطابق كامل: حديث يطابق كل الكلمات إلا واحدة داخل حقل واحد
      var need = nq - 1, cnt = new Map(), wt = U.map(function (u) { return Math.log(N / (1 + u.size)) + 0.1; });
      U.forEach(function (u) { u.forEach(function (x, id) { cnt.set(id, (cnt.get(id) || 0) + 1); }); });
      cnt.forEach(function (n, id) {
        if (n < need) return;
        var bm = 0, bs = 0, bw = 0, where = "", j, k, m, sw, e;
        for (k = 0; k < 3; k++) {
          for (m = 0, sw = 0, j = 0; j < nq; j++) { e = U[j].get(id); if (e && e[0] & 1 << k) { m++; sw += wt[j]; } }
          if (m >= need && (sw > bs || (sw === bs && 3 - k > bw))) { bm = m; bs = sw; bw = 3 - k; where = WHERE[k]; }
        }
        if (bm >= need) res.push({ id: String(id), score: bs * 100 + bw, where: where, phrase: false, single: false, partial: true, matched: bm, of: nq });
      });
      res.sort(byScore); if (res.length > 60) res.length = 60;
      partial = res.length > 0;
    }
    return { hits: res, partial: partial };
  }

  // ------------------------------------------------ الأوامر
  var H = {
    init: function (m) { url = m.url; base = url.replace(/[^/]*$/, ""); return manifest().then(function (P) { return P.json; }); },
    search: function (m, P) {
      var all = (m.lang === "ar" ? C.tokAr : C.tokTr)(m.q), qt = all.slice(0, C.MAXQ), L = lang(P, m.lang);
      return Promise.all(qt.map(function (t) { return expand(P, m.lang, t); })).then(function (ex) {
        var r = ex.length ? find(ex.map(function (e) { return e.docs; }), L.n) : { hits: [], partial: false };
        // ما ورد في الشرح فقط يأتي بعد غيره
        var main = r.hits.filter(function (h) { return h.where !== "explanation"; }), weak = r.hits.filter(function (h) { return h.where === "explanation"; });
        return { lang: m.lang, hits: main.concat(weak), nMain: main.length, partial: r.partial, truncated: all.length > C.MAXQ, sets: ex.map(function (e) { return e.words; }) };
      });
    },
    // يعيد لكل معرّف {id, ar, tr} من اللغات المطلوبة في need
    docs: function (m, P) {
      return Promise.all(m.need.map(function (l) { return pick(lang(P, l).docs, m.ids); })).then(function (got) {
        return m.ids.map(function (id) { var o = { id: id, ar: null, tr: null }; m.need.forEach(function (l, i) { var x = got[i].get(id); o[l] = x ? x[0] : null; }); return o; });
      });
    },
    // الفوائد ومعاني الكلمات لمعرّفات محدَّدة
    more: function (m, P) {
      return pick(lang(P, m.lang).more, m.ids).then(function (got) {
        return { lang: m.lang, rows: m.ids.map(function (id) { var x = got.get(id); return { id: id, more: x ? x[0] : null }; }) };
      });
    },
    // سطور (المعرّف والعنوان والدرجة) لمعرّفات، أو لمواضع في ترتيب المصدر (حديث اليوم)؛ وغير الموجود null
    rows: function (m, P) {
      var L = lang(P, m.lang);
      if (m.at) return Promise.all(m.at.map(function (i) { return span(L, i, i + 1); })).then(function (r) { return { rows: r.map(function (x) { return x[0] || null; }) }; });
      return pick(L.docs, m.ids).then(function (got) { return { rows: m.ids.map(function (id) { var x = got.get(id); return x ? row(x[0]) : null; }) }; });
    },
    // قائمة: جميع الأحاديث (all) أو باب (c + رقمه)، من الموضع from إلى to
    list: function (m, P) {
      var L = lang(P, m.lang);
      if (m.ctx === "all") return span(L, m.from, m.to).then(function (r) { return { total: L.n, rows: r }; });
      return category(L, m.ctx).then(function (c) {
        return { total: c.at.length, rows: c.at.slice(m.from, m.to).map(function (i) { var x = c.rows[i]; return { id: x[0], title: x[1], grade: x[2] }; }) };
      });
    },
    // موضع الحديث في قائمته، والسابق والتالي. i = -1 إن لم يكن فيها
    near: function (m, P) {
      var L = lang(P, m.lang);
      if (m.ctx === "all") return pick(L.docs, [m.near]).then(function (got) {
        var x = got.get(m.near); if (!x) return { i: -1, n: L.n, prev: null, next: null };
        var b = x[2], i = x[1], up = L.docs[b - 1], dn = L.docs[b + 1];
        return part(L.docs[b][0]).then(function (d) {
          return { i: L.from[b] + i, n: L.n, prev: i ? d.docs[i - 1].id : up ? String(up[2]) : null, next: i + 1 < d.docs.length ? d.docs[i + 1].id : dn ? String(dn[1]) : null };
        });
      });
      return category(L, m.ctx).then(function (c) {
        var i = -1, id = function (k) { return k >= 0 && k < c.at.length ? c.rows[c.at[k]][0] : null; };
        c.at.some(function (r, k) { if (c.rows[r][0] === m.near) i = k; return i >= 0; });
        return { i: i, n: c.at.length, prev: i < 0 ? null : id(i - 1), next: i < 0 ? null : id(i + 1) };
      });
    },
    // أيّ هذه المعرّفات موجود في اللغة؟ (المفضلة بعد تحديث البيانات)
    has: function (m, P) {
      return part(lang(P, m.lang).tree).then(function (t) {
        return { has: m.ids.map(function (id) {
          var lo = 0, hi = t.ids.length, v = +id; if (String(v) !== id) return false;
          while (lo < hi) { var mid = (lo + hi) >> 1; if (t.ids[mid] < v) lo = mid + 1; else hi = mid; }
          return t.ids[lo] === v;
        }) };
      });
    },
    // أبواب اللغة: [{id, parent, title, n}]، وn عدد أحاديث الباب الموجودة. null إن لم تكن في البيانات أبواب
    cats: function (m, P) {
      return part(lang(P, m.lang).tree).then(function (t) {
        return t.cats ? { lang: m.lang, cats: t.cats.map(function (x) { return { id: x[0], parent: x[1], title: x[2], n: x[3] }; }) } : null;
      });
    }
  };
  function run(m) {
    var P = man, fn = H[m.cmd];
    return Promise.resolve().then(function () { return fn(m, P); }).catch(function (e) {
      // جزء لم يعد على الخادم: حُدِّثت البيانات والصفحة مفتوحة. يُجلب البيان الجديد ويُعاد الطلب كله عليه
      if (!P || !e || !e.gone) throw e;
      if (man !== P) return fn(m, man);
      refreshing = refreshing || manifest().then(function (n) { refreshing = null; if (n !== P) post({ changed: true, manifest: n.json }); }, function (x) { refreshing = null; throw x; });
      return refreshing.then(function () { if (man === P) throw e; return fn(m, man); });
    });
  }
  return {
    handle: function (m) {
      if (!Object.prototype.hasOwnProperty.call(H, m.cmd)) { post({ id: m.id, ok: false, error: "أمر غير معروف" }); return; }
      run(m).then(function (r) { post({ id: m.id, ok: true, result: r }); }, function (e) { post({ id: m.id, ok: false, error: String(e && e.message || e) }); });
    }
  };
}
