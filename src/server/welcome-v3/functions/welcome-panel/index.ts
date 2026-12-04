// Admin panel endpoint (v4). Called from the private panel page in the owner's browser.
// Every call needs: a Supabase Auth session (JWT checked with Auth itself), TOTP done in that session (aal2, checked
// against auth.sessions in the database), the user on the welcome_admins allow-list, and activity within 15 minutes.
// Dangerous actions also need a step-up ticket: a one-time ticket for that action and target, then a fresh TOTP code.
// Every call is written to the append-only audit log (never a code, token or secret). New codes are shown once.
import { createClient } from "npm:@supabase/supabase-js@2.49.4";
import { ALPHABET, keyedHash, readCapped } from "../_shared/secret.ts";

const URL_ = Deno.env.get("SUPABASE_URL")!;
const db = createClient(URL_, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, {
  auth: { persistSession: false, autoRefreshToken: false },
});
// The panel's own address(es), comma-separated. Nothing else may call this from a browser.
const ORIGINS = (Deno.env.get("WELCOME_PANEL_ORIGIN") ?? "https://admin.tevhidim.com").split(",").map((s) => s.trim()).filter(Boolean);
const DANGEROUS = new Set(["revoke", "replace", "reset_devices", "signout_everyone", "pause", "resume"]);
const BODY_MAX = 8_000;
const KNOWN = new Set(["hello", "list", "status", "audit", "devices", "signout_self", "issue", "stepup", ...DANGEROUS]);

function headers(origin: string | null) {
  const h: Record<string, string> = {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Vary": "Origin",
  };
  if (origin && ORIGINS.includes(origin)) {
    h["Access-Control-Allow-Origin"] = origin;
    h["Access-Control-Allow-Headers"] = "authorization, content-type, apikey, x-client-info";
    h["Access-Control-Allow-Methods"] = "POST, OPTIONS";
    h["Access-Control-Max-Age"] = "600";
  }
  return h;
}

function randomFrom(alphabet: string, len: number): string {
  let s = "";
  const lim = 256 - (256 % alphabet.length);
  while (s.length < len) for (const v of crypto.getRandomValues(new Uint8Array(32))) if (v < lim && s.length < len) s += alphabet[v % alphabet.length];
  return s;
}
const hex = (n: number) => Array.from(crypto.getRandomValues(new Uint8Array(n)), (b) => b.toString(16).padStart(2, "0")).join("");
async function sha256hex(s: string) {
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return Array.from(new Uint8Array(d), (b) => b.toString(16).padStart(2, "0")).join("");
}
function jwtPayload(jwt: string): Record<string, unknown> | null {
  try {
    const p = jwt.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    return JSON.parse(atob(p + "=".repeat((4 - (p.length % 4)) % 4)));
  } catch { return null; }
}
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
const uuid = (v: unknown) => { if (typeof v !== "string" || !UUID.test(v)) throw new Error("bad id"); return v; };
const text = (v: unknown, max: number, required = false) => {
  if (v === undefined || v === null || v === "") { if (required) throw new Error("required"); return null; }
  if (typeof v !== "string") throw new Error("type");
  const t = v.trim();
  if (!t && required) throw new Error("required");
  if (t.length > max || /[\u0000-\u0008\u000b\u000c\u000e-\u001f]/.test(t)) throw new Error("bad text");
  return t || null;
};
const BAD_INPUT = new Set(["required", "type", "bad text", "bad id", "gender"]);
const errText = (e: unknown) => (e instanceof Error ? e.message : String((e as { message?: string })?.message ?? ""));
// The audit log names a person by the last 4 characters of their id, never by name or code.
const short = (id: string | null) => (id ? id.slice(-4) : null);
const audit = (actor: string | null, action: string, target: string | null, ok: boolean, detail: Record<string, unknown> = {}) =>
  db.rpc("welcome_panel_audit", { p_actor: actor, p_action: action.slice(0, 40), p_target: target, p_ok: ok, p_detail: detail });

Deno.serve(async (req) => {
  const origin = req.headers.get("origin");
  const H = headers(origin);
  const out = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: H });
  if (!origin || !ORIGINS.includes(origin)) return out({ ok: false }, 403);
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: H });
  if (req.method !== "POST") return out({ ok: false }, 405);

  // 1) Who is calling: the token is checked by Auth itself (signature, user, and that the session still exists).
  const jwt = (req.headers.get("authorization") ?? "").replace(/^Bearer\s+/i, "");
  if (!jwt) return out({ ok: false, why: "signin" }, 401);
  const who = await db.auth.getUser(jwt);
  const claims = jwtPayload(jwt);
  const user = who.data?.user?.id ?? null;
  const session = typeof claims?.session_id === "string" ? claims.session_id : null;
  if (who.error || !user || !session || claims?.sub !== user) return out({ ok: false, why: "signin" }, 401);

  const raw = await readCapped(req, BODY_MAX);
  if (raw === null) return out({ ok: false }, 413);
  // deno-lint-ignore no-explicit-any
  let b: any;
  try { b = JSON.parse(new TextDecoder().decode(raw)); } catch { return out({ ok: false }, 400); }
  const action = typeof b?.action === "string" ? b.action : "";

  // 2) In the database: allow-list, session alive, TOTP recorded on it with the owner's pinned authenticator (and no
  //    other authenticator on the account), idle limit. Non-admins are refused without writing to the audit log,
  //    so strangers cannot flood it.
  const gate = await db.rpc("welcome_panel_gate", { p_user: user, p_session: session });
  if (gate.error) return out({ ok: false, error: true }, 500);
  const known = KNOWN.has(action) ? action : "?";
  if (!gate.data?.ok) {
    if (gate.data?.why === "not_admin") return out({ ok: false, why: "not_admin" }, 403);
    await audit(user, "denied:" + known, null, false, { why: gate.data?.why });
    return out({ ok: false, why: gate.data?.why === "idle" || gate.data?.why === "need_mfa" ? gate.data.why : "signin" }, 401);
  }
  // 3) The token itself must also say TOTP was done (an older token of the same session is refused).
  if (claims?.aal !== "aal2") {
    await audit(user, "denied:" + known, null, false, { why: "need_mfa" });
    return out({ ok: false, why: "need_mfa" }, 401);
  }

  let target: string | null = null;
  try {
    if (action === "hello") return out({ ok: true });

    if (action === "list") {
      const { data, error } = await db.rpc("welcome_panel_list");
      if (error) throw error;
      return out({ ok: true, people: data });
    }
    if (action === "status") {
      const { data, error } = await db.rpc("welcome_admin_status");
      if (error) throw error;
      return out({ ok: true, status: data });
    }
    if (action === "audit") {
      const { data, error } = await db.rpc("welcome_panel_audit_list", { p_limit: 100 });
      if (error) throw error;
      return out({ ok: true, log: data });
    }
    if (action === "devices") {
      const id = uuid(b.id);
      const { data, error } = await db.rpc("welcome_admin_devices", { p_id: id });
      if (error) throw error;
      return out({ ok: true, devices: data });
    }
    if (action === "signout_self") {
      await audit(user, action, null, true);
      const { error } = await db.rpc("welcome_panel_signout_admin", { p_session: session });
      if (error) throw error;
      return out({ ok: true });
    }
    if (action === "issue") {
      const nameAr = text(b.name_ar, 80, true), nameTr = text(b.name_tr, 80, true);
      const gender = b.gender ?? "m";
      if (gender !== "m" && gender !== "f") throw new Error("gender");
      const code = randomFrom(ALPHABET, 12);
      const { data, error } = await db.rpc("welcome_panel_issue", {
        p_code_hash: await keyedHash("code", code), p_tail: code.slice(8), p_name_ar: nameAr, p_name_tr: nameTr, p_gender: gender,
      });
      if (error) throw error;
      target = short(data as string);
      await audit(user, action, target, true);
      return out({ ok: true, id: data, code: `${code.slice(0, 4)}-${code.slice(4, 8)}-${code.slice(8)}` }); // shown once
    }

    // Step-up, part 1: a ticket for one dangerous action on one target. The panel then asks for a fresh TOTP code.
    if (action === "stepup") {
      const what = String(b.for ?? "");
      if (!DANGEROUS.has(what)) throw new Error("type");
      const tgt = what === "signout_everyone" || what === "pause" || what === "resume" ? "*" : uuid(b.id);
      const ticket = hex(32);
      const { error } = await db.rpc("welcome_panel_stepup_begin", {
        p_user: user, p_session: session, p_ticket_hash: await sha256hex(ticket), p_action: what, p_target: tgt,
      });
      if (error) throw error;
      await audit(user, "stepup:" + what, tgt === "*" ? "*" : short(tgt), true);
      return out({ ok: true, ticket });
    }

    if (DANGEROUS.has(action)) {
      const tgt = action === "signout_everyone" || action === "pause" || action === "resume" ? "*" : uuid(b.id);
      target = tgt === "*" ? "*" : short(tgt);
      if (typeof b.ticket !== "string" || !/^[0-9a-f]{64}$/.test(b.ticket)) {
        await audit(user, action, target, false, { why: "ticket" });
        return out({ ok: false, why: "stepup" }, 403);
      }
      const st = await db.rpc("welcome_panel_stepup_use", {
        p_user: user, p_session: session, p_ticket_hash: await sha256hex(b.ticket), p_action: action, p_target: tgt,
      });
      if (st.error) throw st.error;
      if (!st.data?.ok) {
        await audit(user, action, target, false, { why: st.data?.why });
        return out({ ok: false, why: st.data?.why === "need_fresh_mfa" ? "need_fresh_mfa" : "stepup" }, 403);
      }
      let result: Record<string, unknown> = {};
      if (action === "revoke") {
        const { error } = await db.rpc("welcome_admin_revoke", { p_id: tgt });
        if (error) throw error;
      } else if (action === "reset_devices") {
        const { data, error } = await db.rpc("welcome_admin_reset_devices", { p_id: tgt });
        if (error) throw error;
        result = { revoked: data };
      } else if (action === "replace") {
        const code = randomFrom(ALPHABET, 12);
        const { data, error } = await db.rpc("welcome_panel_replace", { p_id: tgt, p_code_hash: await keyedHash("code", code), p_tail: code.slice(8) });
        if (error) throw error;
        if (data !== true) { await audit(user, action, target, false, { why: "not_found" }); return out({ ok: false, found: false }, 404); }
        result = { code: `${code.slice(0, 4)}-${code.slice(4, 8)}-${code.slice(8)}` }; // shown once
      } else if (action === "signout_everyone") {
        const { data, error } = await db.rpc("welcome_panel_signout_everyone");
        if (error) throw error;
        result = { revoked: data };
      } else {
        const { error } = await db.rpc("welcome_admin_pause", { p_on: action === "pause" });
        if (error) throw error;
      }
      await audit(user, action, target, true, "revoked" in result ? { count: result.revoked } : {});
      return out({ ok: true, ...result });
    }
    return out({ ok: false }, 400);
  } catch (e) {
    if (errText(e).includes("issue_limit")) {
      await audit(user, "issue", null, false, { why: "limit" });
      return out({ ok: false, why: "limit" }, 429);
    }
    const bad = e instanceof Error && BAD_INPUT.has(e.message);
    await audit(user, known, target, false, { why: bad ? "bad_input" : "error" });
    return out(bad ? { ok: false, bad_input: true } : { ok: false, error: true }, bad ? 400 : 500);
  }
});
