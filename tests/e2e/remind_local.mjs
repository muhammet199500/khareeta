/* يشغّل كود خدمة التذكير نفسه (remind/worker.js) على هذا الجهاز وحده، بمخزن في الذاكرة ومفاتيح عابرة تزول معه.
   node remind_local.mjs <worker.js>       يطبع رقم المنفذ الذي يعمل عليه
   ‎/_kv يعرض المشتركين وعدد الكتابات، و‎/_drop يحذف الاشتراكات كأن الخدمة فقدتها */
import http from 'node:http';
import { readFileSync } from 'node:fs';
const { default: worker } = await import('data:text/javascript;base64,' + readFileSync(process.argv[2]).toString('base64'));
const kv = new Map(); let writes = 0;
const REMIND = {
  async get(k, t) { const r = kv.get(k); return r ? (t === 'json' ? JSON.parse(r.value) : r.value) : null; },
  async getWithMetadata(k) { const r = kv.get(k); return { value: r ? JSON.parse(r.value) : null, metadata: r ? r.metadata || null : null }; },
  async put(k, value, o) { if (k !== 'vapid') writes++; kv.set(k, { value, metadata: (o || {}).metadata }); },
  async delete(k) { kv.delete(k); }, async list() { return { keys: [], list_complete: true }; },
};
globalThis.fetch = async () => { throw new Error('no network in this test'); };
const server = http.createServer(async (q, s) => {
  const chunks = []; for await (const c of q) chunks.push(c);
  if (q.url === '/_kv') return s.end(JSON.stringify({ writes, subs: [...kv].filter(([k]) => k.startsWith('s:')).map(([k, r]) => ({ id: k.slice(2), endpoint: JSON.parse(r.value).endpoint, ...r.metadata })) }));
  if (q.url === '/_drop') { for (const k of [...kv.keys()]) if (k.startsWith('s:')) kv.delete(k); return s.end('ok'); }
  const r = await worker.fetch(new Request('http://localhost' + q.url, { method: q.method, headers: q.headers, body: chunks.length ? Buffer.concat(chunks) : undefined }), { REMIND });
  s.writeHead(r.status, Object.fromEntries(r.headers)); s.end(Buffer.from(await r.arrayBuffer()));
}).listen(0, '127.0.0.1', () => console.log(server.address().port));
