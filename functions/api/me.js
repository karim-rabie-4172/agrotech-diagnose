// GET /api/me -> { ok, user } — session status for the account pages.
import { currentUser, json } from '../lib/auth.js';

export async function onRequestGet({ request, env }) {
  const user = await currentUser(request, env);
  return json({ ok: true, user: user || null });
}
