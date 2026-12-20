// Agro Tech — shared auth helpers (Cloudflare Pages Functions + D1)
// No plaintext secrets are stored: session tokens are kept as SHA-256 hashes.

export const SESSION_COOKIE = 'at_session';
const SESSION_DAYS = 30;

export function json(data, status = 200, headers = {}) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      'content-type': 'application/json; charset=utf-8',
      'cache-control': 'no-store',
      ...headers,
    },
  });
}

export function redirect(location, headers = {}) {
  return new Response(null, {
    status: 302,
    headers: { location, 'cache-control': 'no-store', ...headers },
  });
}

export function parseCookies(request) {
  const raw = request.headers.get('cookie') || '';
  const out = {};
  for (const part of raw.split(';')) {
    const i = part.indexOf('=');
    if (i < 0) continue;
    const k = part.slice(0, i).trim();
    const v = part.slice(i + 1).trim();
    if (!k) continue;
    try { out[k] = decodeURIComponent(v); } catch { out[k] = v; }
  }
  return out;
}

export function randomToken(bytes = 32) {
  const a = new Uint8Array(bytes);
  crypto.getRandomValues(a);
  let s = '';
  for (const b of a) s += String.fromCharCode(b);
  return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

export async function sha256hex(str) {
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(str));
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

export function sessionCookie(token, maxAgeSeconds = SESSION_DAYS * 86400) {
  return `${SESSION_COOKIE}=${token}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${maxAgeSeconds}`;
}

export function clearCookie(name = SESSION_COOKIE) {
  return `${name}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0`;
}

export async function createSession(env, userId, request) {
  const token = randomToken(32);
  const tokenHash = await sha256hex(token);
  const now = new Date();
  const expires = new Date(now.getTime() + SESSION_DAYS * 86400000);
  await env.DB.prepare(
    'INSERT INTO sessions (token_hash, user_id, created_at, expires_at, user_agent) VALUES (?, ?, ?, ?, ?)'
  )
    .bind(tokenHash, userId, now.toISOString(), expires.toISOString(), (request.headers.get('user-agent') || '').slice(0, 200))
    .run();
  return token;
}

export async function destroySession(request, env) {
  const token = parseCookies(request)[SESSION_COOKIE];
  if (!token) return;
  const tokenHash = await sha256hex(token);
  await env.DB.prepare('DELETE FROM sessions WHERE token_hash = ?').bind(tokenHash).run();
}

export async function currentUser(request, env) {
  if (!env || !env.DB) return null;
  const token = parseCookies(request)[SESSION_COOKIE];
  if (!token) return null;
  try {
    return await lookupUser(request, env, token);
  } catch {
    return null; // DB not migrated / transient error: treat as signed out
  }
}

async function lookupUser(request, env, token) {
  const tokenHash = await sha256hex(token);
  const row = await env.DB.prepare(
    `SELECT s.expires_at, u.id, u.email, u.name, u.picture, u.role, u.created_at
       FROM sessions s JOIN users u ON u.id = s.user_id
      WHERE s.token_hash = ?`
  ).bind(tokenHash).first();
  if (!row) return null;
  if (new Date(row.expires_at).getTime() < Date.now()) {
    await env.DB.prepare('DELETE FROM sessions WHERE token_hash = ?').bind(tokenHash).run();
    return null;
  }
  const sub = await env.DB.prepare(
    `SELECT plan, status, started_at, expires_at
       FROM subscriptions WHERE user_id = ? AND status = 'active'
      ORDER BY created_at DESC LIMIT 1`
  ).bind(row.id).first();
  return {
    id: row.id,
    email: row.email,
    name: row.name,
    picture: row.picture,
    role: row.role,
    created_at: row.created_at,
    subscription: sub || null,
  };
}

export function subscriptionActive(user) {
  if (!user || !user.subscription) return false;
  const s = user.subscription;
  if (s.status !== 'active') return false;
  if (!s.expires_at) return true;
  return new Date(s.expires_at).getTime() > Date.now();
}

// Google account -> local user. One row per email; google_sub keeps the link.
export async function upsertGoogleUser(env, profile) {
  const email = String(profile.email || '').toLowerCase();
  if (!email) throw new Error('no_email');
  const now = new Date().toISOString();
  const existing = await env.DB.prepare('SELECT * FROM users WHERE google_sub = ? OR email = ?')
    .bind(String(profile.sub), email)
    .first();
  if (existing) {
    await env.DB.prepare(
      'UPDATE users SET google_sub = ?, name = COALESCE(?, name), picture = COALESCE(?, picture), email_verified = 1, last_login_at = ? WHERE id = ?'
    )
      .bind(String(profile.sub), profile.name || null, profile.picture || null, now, existing.id)
      .run();
    return existing.id;
  }
  const id = 'usr_' + randomToken(12);
  await env.DB.prepare(
    `INSERT INTO users (id, email, name, picture, google_sub, email_verified, role, created_at, last_login_at)
     VALUES (?, ?, ?, ?, ?, 1, 'user', ?, ?)`
  )
    .bind(id, email, profile.name || null, profile.picture || null, String(profile.sub), now, now)
    .run();
  return id;
}

export function safeNext(value, fallback = '/my') {
  if (typeof value !== 'string') return fallback;
  if (!value.startsWith('/') || value.startsWith('//') || value.includes('\\')) return fallback;
  return value;
}
