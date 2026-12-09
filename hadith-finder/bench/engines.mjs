// تعريف المحركات المقارَنة. كلها تأخذ نفس التطبيع والتجذير (tokAr/tokTr) لتُعزل مقارنة المحرك عن مقارنة التطبيع.
import MiniSearch from "minisearch";
import FlexSearch from "flexsearch";
import { PRE } from "./common.mjs";

export const NAMES = ["current", "minisearch_AND", "minisearch_AND_fuzzy", "minisearch_OR", "flexsearch_forward"];

export function build(name, C, lang, docs) {
  const tk = lang === "ar" ? C.tokAr : C.tokTr;
  const rows = () => docs.map((d) => ({ id: d.id, title: d.title || "", hadith_text: d.hadith_text || "", explanation: d.explanation || "" }));
  if (name === "current") {
    const cur = new C.Index(docs, tk, lang === "ar" ? { pre: PRE } : undefined);
    return { search: (q) => cur.search(q), _keep: cur };
  }
  if (name.startsWith("minisearch")) {
    const ms = new MiniSearch({ fields: ["title", "hadith_text", "explanation"], idField: "id", tokenize: (s) => s.split(/\s+/), processTerm: (w) => { const x = tk(w); return x.length ? x[0] : null; } });
    ms.addAll(rows());
    const o = { AND: { combineWith: "AND" }, AND_fuzzy: { combineWith: "AND", fuzzy: 0.2 }, OR: { combineWith: "OR" } }[name.slice("minisearch_".length)];
    return { search: (q) => ms.search(q, { prefix: true, boost: { title: 3, hadith_text: 2 }, ...o }).map((r) => ({ id: r.id })), _keep: ms };
  }
  if (name === "flexsearch_forward") {
    const fx = new FlexSearch.Document({ document: { id: "id", index: ["title", "hadith_text", "explanation"] }, tokenize: "forward", encode: (s) => tk(s) });
    rows().forEach((r) => fx.add(r));
    return {
      search: (q) => {
        const words = tk(q); if (!words.length) return [];
        let acc = null;
        for (const w of words) { const s = new Set(); fx.search(w, { limit: 5000 }).forEach((f) => f.result.forEach((id) => s.add(id))); acc = acc ? new Set([...acc].filter((x) => s.has(x))) : s; }
        return [...acc].map((id) => ({ id }));
      }, _keep: fx,
    };
  }
  throw new Error("محرك غير معروف: " + name);
}
