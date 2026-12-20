// GET /api/auth/google/callback?code=...&state=...
import {
  redirect, json, parseCookies, clearCookie, createSession, upsertGoogleUser, safeNext,
} from '../../../lib/auth.js';

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const code = url.searchParams.get('code');
  const state = url.searchParams.get('state');
  const cookieRaw = parseCookies(request).at_oauth || '';
  const [cookieState, encodedNext] = cookieRaw.split('|');
  const next = safeNext(encodedNext ? decodeURIComponent(encodedNext) : null, '/my');
  const clearState = clearCookie('at_oauth');

  if (url.searchParams.get('error')) {
    return redirect('/account?e=denied', { 'set-cookie': clearState });
  }
  if (!code || !state || !cookieState || state !== cookieState) {
    return redirect('/account?e=state', { 'set-cookie': clearState });
  }
  if (!env.GOOGLE_CLIENT_ID || !env.GOOGLE_CLIENT_SECRET) {
    return redirect('/account?e=not_configured', { 'set-cookie': clearState });
  }

  const redirectUri = url.origin + '/api/auth/google/callback';
  let tokens;
  try {
    const res = await fetch('https://oauth2.googleapis.com/token', {
      method: 'POST',
      headers: { 'content-type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({
        code,
        client_id: env.GOOGLE_CLIENT_ID,
        client_secret: env.GOOGLE_CLIENT_SECRET,
        redirect_uri: redirectUri,
        grant_type: 'authorization_code',
      }),
    });
    tokens = await res.json();
    if (!res.ok || !tokens.access_token) throw new Error('token_exchange_failed');
  } catch {
    return redirect('/account?e=google', { 'set-cookie': clearState });
  }

  let profile;
  try {
    const res = await fetch('https://openidconnect.googleapis.com/v1/userinfo', {
      headers: { authorization: 'Bearer ' + tokens.access_token },
    });
    profile = await res.json();
    if (!res.ok || !profile.email) throw new Error('userinfo_failed');
  } catch {
    return redirect('/account?e=google', { 'set-cookie': clearState });
  }

  let userId;
  try {
    userId = await upsertGoogleUser(env, profile);
  } catch {
    return redirect('/account?e=db', { 'set-cookie': clearState });
  }

  const token = await createSession(env, userId, request);
  return redirect(next, {
    'set-cookie': [clearState, `${'at_session'}=${token}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${30 * 86400}`],
  });
}
