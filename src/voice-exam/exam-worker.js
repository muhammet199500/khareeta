// الاختبار الصوتي: خادم التقييم (Cloudflare Worker) — نموذج أولي، لم يُنشر.
// ملف المرجع REF يُولَّد خارج المستودع (ref.js) قبل النشر، ولا يُرفع إلى GitHub.
//
// متغيرات البيئة:
//   OPENAI_KEY     مفتاح الواجهة (secret) — يضعه صاحب الموقع في الإعدادات، لا في المحادثة
//   MODEL          اسم النموذج النصي المختار
//   COOKIE_SECRET  نفس سرّ بوابة الرموز، للتحقق من أن المستخدم دخل بالرمز
//   ALLOW_ORIGIN   أصل الموقع الذي يُسمح له بالاستدعاء، مثل https://tevhidim.com

import { REF } from './ref.js';

const COOKIE = 'tvh';
const enc = new TextEncoder();
const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
async function hmacHex(secret, s) {
  const k = await crypto.subtle.importKey('raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return hex(await crypto.subtle.sign('HMAC', k, enc.encode(s)));
}
function getCookie(req, name) {
  const m = (req.headers.get('cookie') || '').match(new RegExp('(?:^|;\\s*)' + name + '=([^;]+)'));
  return m ? m[1] : null;
}
async function isAuthorized(env, req) {
  const v = getCookie(req, COOKIE);
  if (!v) return false;
  const [kid, exp, sig] = v.split('.');
  if (!kid || !exp || !sig || Date.now() > Number(exp)) return false;
  return (await hmacHex(env.COOKIE_SECRET, `${kid}.${exp}`)) === sig;
}

// أسئلة الاختبار تُقرأ من عناوين ### في المرجع، فلا تُكتب مرتين.
function questionsOf(lang) {
  return [...REF[lang].matchAll(/^### (.+)$/gm)].map((m) => m[1].trim()).filter((q) => /^(س|S)\d+/.test(q));
}

const ALLOWED = (env) => env.ALLOW_ORIGIN || 'https://tevhidim.com';
const cors = (env) => ({ 'access-control-allow-origin': ALLOWED(env), 'access-control-allow-headers': 'content-type', 'access-control-allow-methods': 'GET,POST,OPTIONS', 'access-control-allow-credentials': 'true', vary: 'origin' });
const json = (env, obj, status = 200) =>
  new Response(JSON.stringify(obj), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...cors(env) } });

const RULES = {
  ar: `أنت تُجري اختبارًا شفهيًا قصيرًا على درس الطهارة والمياه. تعتمد حصرًا على المرجع المرفق، ولا تضيف مسائل من خارجه.
- إن كانت الإجابة صحيحة في معناها، فالحكم "correct" ولو اختلفت الألفاظ.
- إن كانت ناقصة، فالحكم "partial" واطرح سؤالًا واحدًا للاستكمال في followup.
- إن كانت خاطئة فالحكم "wrong"، واشرح الصواب بعبارة قصيرة من الدرس.
- إن كان الطالب يخالف "الصحيح" في الدرس بقول معتبر، فلا تحكم عليه بالخطأ؛ بيّن أن الدرس اختار قولًا وأعطِ المعيار، واجعل الحكم "undecided".
- إن كان الدرس لا يكفي للحكم، فالحكم "undecided".
- أجب بالعربية الفصحى المبسطة، بجملتين أو ثلاث، ودون أن تذكر أنك نموذج أو ذكاء اصطناعي.
- أعد JSON فقط بالشكل: {"verdict":"correct|partial|wrong|undecided","feedback":"...","followup":""}`,
  tr: `Temizlik ve sular dersi üzerine kısa bir sözlü sınav yapıyorsun. Yalnızca ekteki referansa dayan, dışarıdan mesele ekleme.
- Cevap anlam olarak doğruysa "correct"; kelimeler farklı olsa da bu böyledir.
- Eksikse "partial" ve tamamlatmak için tek bir soru followup alanına yaz.
- Yanlışsa "wrong"; dersten kısa bir ifadeyle doğruyu söyle.
- Öğrenci dersin "sahih" dediği görüşe karşı geçerli bir görüş söylerse, onu yanlış sayma; dersin bir görüşü seçtiğini belirt ve "undecided" ver.
- Ders hüküm için yetmiyorsa "undecided".
- Sadece Türkçe, sade bir dille, iki üç cümleyle yanıtla. Yapay zekâ olduğundan bahsetme.
- Yalnızca şu JSON biçimini döndür: {"verdict":"correct|partial|wrong|undecided","feedback":"...","followup":""}`,
};

async function evaluate(env, lang, qIndex, answer) {
  const qs = questionsOf(lang);
  const q = qs[qIndex];
  if (!q) return { error: 'bad_question' };
  const system = `${RULES[lang]}\n\n=== المرجع ===\n${REF[lang]}`;
  const user = `السؤال: ${q}\nجواب الطالب: ${String(answer || '').slice(0, 1500)}`;
  const r = await fetch('https://api.openai.com/v1/chat/completions', {
    method: 'POST',
    headers: { authorization: `Bearer ${env.OPENAI_KEY}`, 'content-type': 'application/json' },
    body: JSON.stringify({
      model: env.MODEL,
      temperature: 0,
      response_format: { type: 'json_object' },
      messages: [{ role: 'system', content: system }, { role: 'user', content: user }],
    }),
  });
  if (!r.ok) return { error: 'model_failed' };
  const data = await r.json();
  let out;
  try { out = JSON.parse(data.choices[0].message.content); } catch { return { error: 'bad_output' }; }
  const verdict = ['correct', 'partial', 'wrong', 'undecided'].includes(out.verdict) ? out.verdict : 'undecided';
  return { verdict, feedback: String(out.feedback || ''), followup: String(out.followup || '') };
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors(env) });
    if (!(await isAuthorized(env, req))) return json(env, { error: 'unauthorized' }, 401);

    if (req.method === 'GET' && url.pathname === '/api/questions') {
      const lang = url.searchParams.get('lang') === 'tr' ? 'tr' : 'ar';
      return json(env, { lang, total: questionsOf(lang).length, questions: questionsOf(lang) });
    }
    if (req.method === 'POST' && url.pathname === '/api/turn') {
      const body = await req.json().catch(() => ({}));
      const lang = body.lang === 'tr' ? 'tr' : 'ar';
      const result = await evaluate(env, lang, Number(body.i) || 0, body.answer);
      return json(env, result, result.error ? 502 : 200);
    }
    return json(env, { error: 'not_found' }, 404);
  },
};
