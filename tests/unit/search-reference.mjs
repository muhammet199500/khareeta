/* خوارزمية البحث كما كانت في src/assets/site.js قبل تسريعها (الإصدار 03d1f31)، منقولة حرفيًّا: مرجع المساواة في search.test.mjs.
   لا تُعدَّل. الزيادة الوحيدة: حفظ ناتج normMap لكل نص (memo)، لأن الأصل كان يعيد حسابه مع كل بحث فيطول الاختبار. */
export const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ًͯ-ٰٟـ’'ʿ‘]/g, '')
  .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه').replace(/ı/g, 'i').replace(/\s+/g, ' ').trim();

export const oldChar = c => c.toLowerCase().normalize('NFD').replace(/[̀-ًͯ-ٰٟـ’'ʿ‘]/g, '')
  .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه').replace(/ı/g, 'i');

export function reference(IDX, D) {
  const normChar = oldChar;
  function normMap0(s) {
    let out = '', map = [];
    for (let i = 0; i < s.length; i++) { const c = normChar(s[i]); for (const ch of c) { out += ch; map.push(i); } }
    return [out, map];
  }
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const memo = new Map(), normMap = s => { if (!memo.has(s)) memo.set(s, normMap0(s)); return memo.get(s); };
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
  return t => {
    const hits = [];
    const words = t.split(' ').filter(w => w.length >= 2);
    if (IDX && words.length) {
      for (const row of IDX) {
        const n = row[0], where = row[1], url = row[2], text = row[3];
        const nm = normMap(text), spans = spansOf(nm[0], nm[1], words);
        if (!spans) continue;
        hits.push({ u: url, w: ((D[n] && D[n].t) || '') + (where ? ' · ' + where : ''), s: snippet(text, spans) });
      }
    }
    return hits;
  };
}
