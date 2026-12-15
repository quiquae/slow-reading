// Slow Reading Club API (Cloudflare Worker "slow-reading-club", D1 binding DB):
// passed copies, clubs (everyone with the club link reads one copy together) and the sign-up list.
const ORIGINS = ["https://quiquae.github.io"];
const ID_CHARS = "abcdefghjkmnpqrstuvwxyz23456789";
const newId = (n = 7) => [...crypto.getRandomValues(new Uint8Array(n))].map((x) => ID_CHARS[x % ID_CHARS.length]).join("");
const EMAIL = /^[^\s@<>()",;:]{1,64}@[^\s@<>()",;:]{1,190}\.[a-z]{2,24}$/i;
const MAX_COPY = 250000, MAX_MEMBERS = 60;
const ID = /^[a-z0-9]{6,12}$/, SECRET = /^[A-Za-z0-9]{16,40}$/, PIECE = /^[a-z0-9-]{1,40}$/;
const sha = async (t) => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t)))].map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, 16);
function cors(req) {
  const o = req.headers.get("origin") || "";
  return ORIGINS.includes(o) ? { "access-control-allow-origin": o, "access-control-allow-methods": "GET, POST, PUT, OPTIONS", "access-control-allow-headers": "content-type", "access-control-max-age": "86400", vary: "origin" } : {};
}
const json = (req, obj, status = 200, extra = {}) => new Response(typeof obj === "string" ? obj : JSON.stringify(obj), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...cors(req), ...extra } });
async function readJson(req, limit) {
  if (+(req.headers.get("content-length") || 0) > limit) return null;
  const t = await req.text(); if (t.length > limit) return null;
  try { return JSON.parse(t); } catch { return null; }
}
export default {
  async fetch(req, env) {
    const url = new URL(req.url), path = url.pathname, M = req.method;
    if (M === "OPTIONS") return new Response(null, { status: 204, headers: cors(req) });

    // passed copies
    if (path === "/api/copies" && M === "POST") {
      const p = await readJson(req, MAX_COPY);
      if (!p || !Array.isArray(p.m) || p.m.length > 2000) return json(req, { error: "bad copy" }, 400);
      const copy = { m: p.m, i: String(p.i || "").slice(0, 300), h: Math.max(1, Math.min(999, +p.h || 1)) };
      const parent = typeof p.parent === "string" && ID.test(p.parent) ? p.parent : null;
      for (let k = 0; k < 4; k++) {
        const id = newId();
        try { await env.DB.prepare("INSERT INTO copies (id, parent, payload, hands) VALUES (?1, ?2, ?3, ?4)").bind(id, parent, JSON.stringify(copy), copy.h).run(); return json(req, { id }); }
        catch (e) { if (!String(e).includes("UNIQUE")) return json(req, { error: "could not keep the copy" }, 500); }
      }
      return json(req, { error: "try again" }, 503);
    }
    let m = path.match(/^\/api\/copies\/([a-z0-9]{6,12})$/);
    if (m && M === "GET") {
      const row = await env.DB.prepare("SELECT payload FROM copies WHERE id = ?1").bind(m[1]).first();
      return row ? json(req, row.payload, 200, { "cache-control": "public, max-age=60" }) : json(req, { error: "no such copy" }, 404);
    }

    // clubs
    if (path === "/api/clubs" && M === "POST") {
      const p = await readJson(req, 2000) || {};
      const name = String(p.name || "").trim().slice(0, 60), piece = PIECE.test(p.piece || "") ? p.piece : "woolf";
      for (let k = 0; k < 4; k++) {
        const id = newId(8);
        try { await env.DB.prepare("INSERT INTO clubs (id, name, piece) VALUES (?1, ?2, ?3)").bind(id, name, piece).run(); return json(req, { id }); }
        catch (e) { if (!String(e).includes("UNIQUE")) return json(req, { error: "could not start the club" }, 500); }
      }
      return json(req, { error: "try again" }, 503);
    }
    m = path.match(/^\/api\/clubs\/([a-z0-9]{6,12})$/);
    if (m && M === "GET") {
      const club = await env.DB.prepare("SELECT name, piece, created_at FROM clubs WHERE id = ?1").bind(m[1]).first();
      if (!club) return json(req, { error: "no such club" }, 404);
      const rows = await env.DB.prepare("SELECT reader, marks, updated_at FROM club_marks WHERE club = ?1 ORDER BY updated_at").bind(m[1]).all();
      return json(req, { ...club, readers: rows.results.map((r) => ({ reader: r.reader, marks: JSON.parse(r.marks), at: r.updated_at })) });
    }
    m = path.match(/^\/api\/clubs\/([a-z0-9]{6,12})\/marks$/);
    if (m && M === "PUT") {
      const p = await readJson(req, MAX_COPY);
      if (!p || !SECRET.test(p.secret || "") || !Array.isArray(p.marks) || p.marks.length > 2000) return json(req, { error: "bad marks" }, 400);
      const club = await env.DB.prepare("SELECT id FROM clubs WHERE id = ?1").bind(m[1]).first();
      if (!club) return json(req, { error: "no such club" }, 404);
      const reader = await sha(m[1] + ":" + p.secret); // readers are known only by a hash of a secret kept in their own browser
      const known = await env.DB.prepare("SELECT 1 FROM club_marks WHERE club = ?1 AND reader = ?2").bind(m[1], reader).first();
      if (!known) { const n = await env.DB.prepare("SELECT COUNT(*) AS n FROM club_marks WHERE club = ?1").bind(m[1]).first(); if (n.n >= MAX_MEMBERS) return json(req, { error: "club is full" }, 403); }
      await env.DB.prepare("INSERT INTO club_marks (club, reader, marks, updated_at) VALUES (?1, ?2, ?3, CURRENT_TIMESTAMP) ON CONFLICT(club, reader) DO UPDATE SET marks = excluded.marks, updated_at = CURRENT_TIMESTAMP")
        .bind(m[1], reader, JSON.stringify(p.marks)).run();
      return json(req, { reader });
    }

    // sign-ups
    if (path === "/api/join" && M === "POST") {
      const p = await readJson(req, 2000);
      const email = String((p && p.email) || "").trim().toLowerCase();
      if (email.length > 254 || !EMAIL.test(email)) return json(req, { error: "bad address" }, 400);
      await env.DB.prepare("INSERT OR IGNORE INTO signups (email, source) VALUES (?1, ?2)").bind(email, String((p && p.from) || "").slice(0, 16)).run();
      return json(req, { ok: true });
    }
    if (path === "/") return Response.redirect("https://quiquae.github.io/slow-reading/", 302);
    return new Response("Not found", { status: 404 });
  },
};
