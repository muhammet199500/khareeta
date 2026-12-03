// Admin endpoint (v3, server-to-server only).
// Actions: issue, list, status, revoke, delete, devices, reset_devices, rotate_admin, pause, resume.
// Auth: X-Admin-Token, compared by hash inside the database. The token lives only in the private folder.
// A new code is made here, returned ONCE, and only its keyed hash is stored. Nothing is logged.
import { createClient } from "npm:@supabase/supabase-js@2.49.4";
import { ALPHABET, keyedHash, readCapped } from "../_shared/secret.ts";

const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, {
  auth: { persistSession: false, autoRefreshToken: false },
});
const H = { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" };
const out = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: H });
const BODY_MAX = 9_000_000; // three 2 MB files as base64 (about 8 MB) plus the text

const MEDIA: Record<string, { type: string; ext: string; max: number; magic: (b: Uint8Array) => boolean }> = {
  ar: { type: "audio/mpeg", ext: "mp3", max: 2_000_000, magic: isMp3 },
  tr: { type: "audio/mpeg", ext: "mp3", max: 2_000_000, magic: isMp3 },
  photo: { type: "image/jpeg", ext: "jpg", max: 2_000_000, magic: (b) => b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff },
};
function isMp3(b: Uint8Array) {
  return (b[0] === 0x49 && b[1] === 0x44 && b[2] === 0x33) || (b[0] === 0xff && (b[1] & 0xe0) === 0xe0);
}

function b64(s: string): Uint8Array {
  let bin: string;
  try { bin = atob(s); } catch { throw new Error("bad file"); }
  const u = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
  return u;
}

function randomFrom(alphabet: string, len: number): string {
  let s = "";
  while (s.length < len) {
    for (const v of crypto.getRandomValues(new Uint8Array(32))) {
      const lim = 256 - (256 % alphabet.length);
      if (v < lim && s.length < len) s += alphabet[v % alphabet.length];
    }
  }
  return s;
}
const hex = (n: number) => Array.from(crypto.getRandomValues(new Uint8Array(n)), (b) => b.toString(16).padStart(2, "0")).join("");
async function sha256hex(s: string) {
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return Array.from(new Uint8Array(d), (b) => b.toString(16).padStart(2, "0")).join("");
}

const text = (v: unknown, max: number, required = false) => {
  if (v === undefined || v === null || v === "") { if (required) throw new Error("required"); return null; }
  if (typeof v !== "string") throw new Error("type");
  const t = v.trim();
  if (t.length === 0 && required) throw new Error("required");
  if (t.length > max || /[\u0000-\u0008\u000b\u000c\u000e-\u001f]/.test(t)) throw new Error("bad text");
  return t || null;
};
const BAD_INPUT = new Set(["required", "type", "bad text", "bad id", "gender", "bad file"]);
const uuid = (v: unknown) => {
  if (typeof v !== "string" || !/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(v)) throw new Error("bad id");
  return v;
};

Deno.serve(async (req) => {
  if (req.method !== "POST") return out({ ok: false }, 405);
  const token = req.headers.get("x-admin-token") ?? "";
  const chk = await db.rpc("welcome_admin_check", { p_token: token });
  if (chk.error || chk.data !== true) return out({ ok: false }, 401);
  const raw = await readCapped(req, BODY_MAX);
  if (raw === null) return out({ ok: false }, 413);
  // deno-lint-ignore no-explicit-any
  let b: any;
  try { b = JSON.parse(new TextDecoder().decode(raw)); } catch { return out({ ok: false }, 400); }
  try {
    if (b?.action === "issue") {
      const nameAr = text(b.name_ar, 80, true), nameTr = text(b.name_tr, 80, true);
      const gender = b.gender ?? "m";
      if (gender !== "m" && gender !== "f") throw new Error("gender");
      const msgAr = text(b.msg_ar, 600), msgTr = text(b.msg_tr, 600);
      const files: Record<string, Uint8Array> = {};
      for (const k of ["ar", "tr", "photo"]) {
        if (typeof b[k] === "string" && b[k]) {
          const bytes = b64(b[k]);
          if (bytes.length > MEDIA[k].max || !MEDIA[k].magic(bytes)) return out({ ok: false, bad: k }, 400);
          files[k] = bytes;
        }
      }
      const code = randomFrom(ALPHABET, 12);
      const ins = await db.rpc("welcome_admin_issue3", {
        p_code_hash: await keyedHash("code", code), p_name_ar: nameAr, p_name_tr: nameTr, p_gender: gender,
        p_msg_ar: msgAr, p_msg_tr: msgTr,
      });
      if (ins.error) throw ins.error;
      const id = ins.data as string;
      const done: string[] = [];
      try {
        for (const [k, bytes] of Object.entries(files)) {
          const path = `${crypto.randomUUID()}.${MEDIA[k].ext}`; // random name, unrelated to the code or the person
          const up = await db.storage.from("welcome").upload(path, bytes, { contentType: MEDIA[k].type, cacheControl: "0", upsert: false });
          if (up.error) throw up.error;
          done.push(path);
          const r = await db.rpc("welcome_admin_media", { p_id: id, p_kind: k, p_path: path });
          if (r.error) throw r.error;
        }
      } catch (e) {
        // Undo: nothing half-made stays behind.
        if (done.length) await db.storage.from("welcome").remove(done);
        await db.rpc("welcome_admin_delete", { p_id: id });
        throw e;
      }
      return out({ ok: true, id, code: `${code.slice(0, 4)}-${code.slice(4, 8)}-${code.slice(8)}` });
    }
    if (b?.action === "revoke") {
      const { error } = await db.rpc("welcome_admin_revoke", { p_id: uuid(b.id) });
      if (error) throw error;
      return out({ ok: true });
    }
    if (b?.action === "list") {
      const { data, error } = await db.rpc("welcome_admin_list");
      if (error) throw error;
      return out({ ok: true, people: data });
    }
    if (b?.action === "status") {
      const { data, error } = await db.rpc("welcome_admin_status");
      if (error) throw error;
      return out({ ok: true, status: data });
    }
    if (b?.action === "delete") {
      // Remove the person, their devices and their audio/photo files for good.
      const { data, error } = await db.rpc("welcome_admin_delete", { p_id: uuid(b.id) });
      if (error) throw error;
      if (!data?.found) return out({ ok: false, found: false }, 404); // a mistyped id must not look like success
      const paths = ((data?.paths ?? []) as unknown[]).filter((p): p is string => typeof p === "string" && p.length > 0);
      if (paths.length) {
        const rm = await db.storage.from("welcome").remove(paths);
        // The row is already gone, so the file names are returned for a later clean-up (they are random names).
        if (rm.error) return out({ ok: false, files_left: paths }, 500);
      }
      return out({ ok: true, files_removed: paths.length });
    }
    if (b?.action === "devices") {
      const { data, error } = await db.rpc("welcome_admin_devices", { p_id: uuid(b.id) });
      if (error) throw error;
      return out({ ok: true, devices: data });
    }
    if (b?.action === "reset_devices") {
      const { data, error } = await db.rpc("welcome_admin_reset_devices", { p_id: uuid(b.id) });
      if (error) throw error;
      return out({ ok: true, revoked: data });
    }
    if (b?.action === "rotate_admin") {
      const fresh = hex(32);
      const { error } = await db.rpc("welcome_admin_set_token", { p_hash: await sha256hex(fresh) });
      if (error) throw error;
      return out({ ok: true, token: fresh }); // shown once; store it in the private folder
    }
    if (b?.action === "pause" || b?.action === "resume") {
      const { error } = await db.rpc("welcome_admin_pause", { p_on: b.action === "pause" });
      if (error) throw error;
      return out({ ok: true });
    }
    return out({ ok: false }, 400);
  } catch (e) {
    // Bad input from the admin tool is a 400; anything else is a 500. No details either way.
    if (e instanceof Error && BAD_INPUT.has(e.message)) return out({ ok: false, bad_input: true }, 400);
    return out({ ok: false, error: true }, 500);
  }
});
