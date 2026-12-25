// يشغّل محركي الموسوعة في Node، بالملفات نفسها التي يحمّلها المتصفح، لأدوات الفحص والاختبارات:
//   const N = open(مجلد البيانات);  const call = N.parts();  await call("search", { lang: "ar", q: "…" })
// fetch هنا يقرأ من القرص، وN.asked فيها اسم كل ملف طُلب بترتيبه. وN.serve(اسم الملف، مرة أخرى؟) تُستبدل لمحاكاة عطل.
import fs from "node:fs"; import path from "node:path"; import vm from "node:vm"; import { createRequire } from "node:module"; import { fileURLToPath } from "node:url";
export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
export const C = createRequire(import.meta.url)(path.join(ROOT, "src", "assets", "hadith-core.js"));
export const URL_ = "http://x/manifest.json";

export function open(data) {
  const N = { data, asked: [], notes: [], serve: null, parts: () => start("src/assets/hadith-parts.js", "makePartsEngine"), whole: () => start("hadith-finder/src/engine.js", "makeEngine") };
  function start(file, name) {
    if (!globalThis[name]) vm.runInThisContext(fs.readFileSync(path.join(ROOT, file), "utf8"), { filename: file });
    const wait = new Map(); let n = 0;
    const E = globalThis[name](C, m => { const p = wait.get(m.id); if (!p) { N.notes.push(m); return; } wait.delete(m.id); m.ok ? p[0](m.result) : p[1](new Error(m.error)); });
    return (cmd, x) => { globalThis.fetch = N.fetch; return new Promise((ok, no) => { wait.set(++n, [ok, no]); E.handle({ id: n, cmd, ...x }); }); };
  }
  N.fetch = async (u, o) => {
    const f = decodeURIComponent(new URL(u).pathname).slice(1), at = path.join(N.data, f); N.asked.push(f);
    const r = N.serve && N.serve(f, !!o && o.cache === "reload"); if (r) return r;
    return fs.existsSync(at) ? new Response(fs.readFileSync(at)) : new Response("", { status: 404 });
  };
  return N;
}
