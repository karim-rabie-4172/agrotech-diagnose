// POST /api/auth/login { email, password }
import { json, createSession, sessionCookie } from '../../lib/auth.js';
import { verifyPassword, normalEmail } from '../../lib/password.js';

export async function onRequestPost({ request, env }) {
  let body = {};
  try { body = await request.json(); } catch { return json({ ok: false, error: 'bad_request' }, 400); }
  const email = normalEmail(body.email);
  const password = typeof body.password === 'string' ? body.password : '';
  if (!email || !password) return json({ ok: false, error: 'invalid_credentials' }, 400);

  let row = null, ok = false;
  try {
    row = await env.DB.prepare('SELECT id, email, name, password_hash FROM users WHERE email = ?').bind(email).first();
    ok = row && row.password_hash ? await verifyPassword(password, row.password_hash) : false;
  } catch (e) {
    return json({ ok: false, error: 'server_error', where: 'login', detail: String((e && e.message) || e).slice(0, 120) }, 500);
  }
  if (!ok) {
    // Same answer whether the account is missing or the password is wrong.
    return json({ ok: false, error: 'invalid_credentials' }, 401);
  }
  await env.DB.prepare('UPDATE users SET last_login_at = ? WHERE id = ?').bind(new Date().toISOString(), row.id).run();
  const token = await createSession(env, row.id, request);
  return json({ ok: true, user: { id: row.id, email: row.email, name: row.name } }, 200, { 'set-cookie': sessionCookie(token) });
}
