// POST /api/auth/logout  (also GET for simple links)
import { destroySession, clearCookie, redirect, json } from '../../lib/auth.js';

async function signOut({ request, env }) {
  try { await destroySession(request, env); } catch {}
  return redirect('/', { 'set-cookie': clearCookie('at_session') });
}

export async function onRequestPost(ctx) { return signOut(ctx); }
export async function onRequestGet(ctx) { return signOut(ctx); }
