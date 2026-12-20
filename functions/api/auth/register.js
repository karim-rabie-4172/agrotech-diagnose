// POST /api/auth/register { email, password, name }
import { json, createSession, randomToken, sessionCookie } from '../../lib/auth.js';
import { hashPassword, passwordProblem, normalEmail } from '../../lib/password.js';

export async function onRequestPost({ request, env }) {
  let body = {};
  try { body = await request.json(); } catch { return json({ ok: false, error: 'bad_request' }, 400); }
  const email = normalEmail(body.email);
  if (!email) return json({ ok: false, error: 'invalid_email' }, 400);
  const pwProblem = passwordProblem(body.password);
  if (pwProblem) return json({ ok: false, error: pwProblem }, 400);
  const name = String(body.name || '').trim().slice(0, 60) || null;

  const existing = await env.DB.prepare('SELECT id, google_sub, password_hash FROM users WHERE email = ?').bind(email).first();
  if (existing && existing.password_hash) {
    return json({ ok: false, error: 'email_taken' }, 409);
  }

  const now = new Date().toISOString();
  let hash;
  try {
    hash = await hashPassword(body.password);
  } catch (e) {
    return json({ ok: false, error: 'server_error', where: 'hash', detail: String((e && e.message) || e).slice(0, 120) }, 500);
  }
  let userId;
  try {
    if (existing) {
      // Account created earlier through Google: add a password to it.
      userId = existing.id;
      await env.DB.prepare('UPDATE users SET password_hash = ?, name = COALESCE(name, ?), last_login_at = ? WHERE id = ?')
        .bind(hash, name, now, userId).run();
    } else {
      userId = 'usr_' + randomToken(12);
      await env.DB.prepare(
        `INSERT INTO users (id, email, name, password_hash, email_verified, role, created_at, last_login_at)
         VALUES (?, ?, ?, ?, 0, 'user', ?, ?)`
      ).bind(userId, email, name, hash, now, now).run();
    }
  } catch (e) {
    return json({ ok: false, error: 'server_error', where: 'db', detail: String((e && e.message) || e).slice(0, 120) }, 500);
  }

  const token = await createSession(env, userId, request);
  return json({ ok: true, user: { id: userId, email, name } }, 200, { 'set-cookie': sessionCookie(token) });
}
