// Public welcome endpoint (v3): claim a personal code, or check a saved device session.
// Security rules (2026-12-02, revised after the independent review):
//  - codes are checked on the server only; they and caller addresses are hashed here with a server
//    secret kept outside the database (HMAC-SHA256), so the database never sees a code;
//  - each browser gets a server-issued random session token (the browser's own id is never trusted);
//  - audio/photo live in a private bucket and are returned as 60-second signed links, on claim only;
//  - the session check answers only valid / revoked;
//  - the body is capped at 2 KB while it is read; nothing personal is logged; every response is no-store.
import { createClient } from "npm:@supabase/supabase-js@2.49.4";
import { keyedHash, normCode, readCapped } from "../_shared/secret.ts";

const ORIGINS = (Deno.env.get("WELCOME_ORIGINS") ?? "https://tevhidim.com,https://www.tevhidim.com")
  .split(",").map((s) => s.trim()).filter(Boolean);
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, {
  auth: { persistSession: false, autoRefreshToken: false },
});
const LINK_SECONDS = 60;

function headers(origin: string): Record<string, string> {
  return {
    "Access-Control-Allow-Origin": ORIGINS.includes(origin) ? origin : ORIGINS[0],
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "content-type",
    "Access-Control-Max-Age": "600",
    "Vary": "Origin",
    "Cache-Control": "no-store",
    "Content-Type": "application/json; charset=utf-8",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
  };
}

// Caller address for rate limiting, taken only from headers the platform sets (Cloudflare's header first).
// Handles "IPv4:port", "[IPv6]:port" and IPv4-mapped IPv6 ("::ffff:1.2.3.4"); IPv6 is grouped by its /64 network,
// which one customer usually controls whole. With no usable address, all such callers share one bucket ("unknown").
export function source(cfHeader: string | null, xffHeader: string | null): string {
  const xff = (xffHeader ?? "").split(",").map((s) => s.trim()).filter(Boolean);
  let ip = ((cfHeader ?? "").trim() || xff[xff.length - 1] || "").toLowerCase();
  const br = ip.match(/^\[([0-9a-f:.]+)\](?::\d+)?$/);
  if (br) ip = br[1];
  const v4port = ip.match(/^(\d{1,3}(?:\.\d{1,3}){3}):\d+$/);
  if (v4port) ip = v4port[1];
  if (ip.includes(":") && ip.includes(".")) ip = ip.slice(ip.lastIndexOf(":") + 1); // ::ffff:1.2.3.4 → 1.2.3.4
  if (/^\d{1,3}(?:\.\d{1,3}){3}$/.test(ip)) return ip;
  if (!/^[0-9a-f:]+$/.test(ip) || !ip.includes(":") || (ip.match(/::/g) ?? []).length > 1) return "unknown";
  const [a, b] = ip.includes("::") ? ip.split("::") : [ip, null];
  const L = a ? a.split(":") : [], R = b ? b.split(":") : [];
  const full = b === null ? L : [...L, ...Array(Math.max(0, 8 - L.length - R.length)).fill("0"), ...R];
  if (full.length !== 8) return "unknown";
  return full.slice(0, 4).map((g) => g.replace(/^0+(?=.)/, "")).join(":") + "::/64";
}

async function link(path: unknown): Promise<string | null> {
  if (typeof path !== "string" || !path) return null;
  const { data, error } = await db.storage.from("welcome").createSignedUrl(path, LINK_SECONDS);
  return error || !data ? null : data.signedUrl;
}

// deno-lint-ignore no-explicit-any
async function withLinks(p: any) {
  return {
    name: p.name, g: p.g, m: p.m,
    audio: { ar: await link(p.audio?.ar), tr: await link(p.audio?.tr) },
    photo: await link(p.photo),
  };
}

const str = (v: unknown, max: number) => (typeof v === "string" && v.length > 0 && v.length <= max ? v : null);

Deno.serve(async (req) => {
  const h = headers(req.headers.get("origin") ?? "");
  const out = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: h });
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: h });
  if (req.method !== "POST") return out({ ok: false }, 405);
  // JSON only: a browser must then ask permission first (CORS preflight), so another website cannot make a
  // visitor's browser send claims here and use up that visitor's attempts.
  if (!(req.headers.get("content-type") ?? "").toLowerCase().startsWith("application/json")) return out({ ok: false }, 415);
  const raw = await readCapped(req, 2048);
  if (raw === null) return out({ ok: false }, 413);
  // deno-lint-ignore no-explicit-any
  let b: any;
  try { b = JSON.parse(new TextDecoder().decode(raw)); } catch { return out({ ok: false }, 400); }
  try {
    if (b?.action === "claim") {
      const code = str(b.code, 40);
      if (!code) return out({ ok: false });
      const c = normCode(code);
      const [codeHash, srcHash] = await Promise.all([
        keyedHash("code", c.length === 12 ? c : "invalid:" + c), keyedHash("src", source(req.headers.get("cf-connecting-ip"), req.headers.get("x-forwarded-for"))),
      ]);
      const { data, error } = await db.rpc("welcome_claim3", { p_code_hash: codeHash, p_src: srcHash, p_token: str(b.token, 128) });
      if (error) throw error;
      if (data?.ok) data.p = await withLinks(data.p);
      return out(data);
    }
    if (b?.action === "session") {
      const token = str(b.token, 128);
      if (!token) return out({ ok: false, revoked: true });
      const { data, error } = await db.rpc("welcome_session3", { p_token: token });
      if (error) throw error;
      return out(data?.ok ? { ok: true } : { ok: false, revoked: true });
    }
    return out({ ok: false }, 400);
  } catch {
    // No details: errors may hold request data.
    return out({ ok: false, busy: true });
  }
});
