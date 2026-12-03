// Server secret for hashing codes and caller addresses (HMAC-SHA256). It lives only in the function
// environment: WELCOME_PEPPER if the owner set one, otherwise a value derived from the project's
// server key (also only in the environment). The database stores hashes only and never this secret.
const enc = new TextEncoder();
let key: CryptoKey | null = null;

async function hmacKey(raw: Uint8Array): Promise<CryptoKey> {
  return await crypto.subtle.importKey("raw", raw, { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
}

async function pepperKey(): Promise<CryptoKey> {
  if (key) return key;
  const own = Deno.env.get("WELCOME_PEPPER");
  if (own && own.length >= 32) {
    key = await hmacKey(enc.encode(own));
  } else {
    const base = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
    if (!base) throw new Error("no server secret");
    const k = await hmacKey(enc.encode(base));
    const derived = new Uint8Array(await crypto.subtle.sign("HMAC", k, enc.encode("tevhidim-welcome-pepper-v1")));
    key = await hmacKey(derived);
  }
  return key;
}

export async function keyedHash(label: string, value: string): Promise<string> {
  const sig = await crypto.subtle.sign("HMAC", await pepperKey(), enc.encode(label + ":" + value));
  return Array.from(new Uint8Array(sig), (b) => b.toString(16).padStart(2, "0")).join("");
}

// Codes: 12 characters from an alphabet without look-alikes (no 0/O, 1/I/L).
export const ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";
export const normCode = (s: string) => s.toUpperCase().replace(/[^A-Z0-9]/g, "");

// Read at most `max` bytes of the body, whatever Content-Length says (or does not say).
export async function readCapped(req: Request, max: number): Promise<Uint8Array | null> {
  if (!req.body) return new Uint8Array();
  const r = req.body.getReader();
  const parts: Uint8Array[] = [];
  let n = 0;
  for (;;) {
    const { done, value } = await r.read();
    if (done) break;
    n += value.length;
    if (n > max) { try { await r.cancel(); } catch { /* ignore */ } return null; }
    parts.push(value);
  }
  const out = new Uint8Array(n);
  let o = 0;
  for (const p of parts) { out.set(p, o); o += p.length; }
  return out;
}
