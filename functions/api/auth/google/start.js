// GET /api/auth/google/start?next=/my
// Starts the Google OAuth flow. Free: no email service needed, Google verifies the address.
import { redirect, randomToken, safeNext } from '../../../lib/auth.js';

export async function onRequestGet({ request, env }) {
  if (!env.GOOGLE_CLIENT_ID) {
    return redirect('/account?e=not_configured');
  }
  const url = new URL(request.url);
  const next = safeNext(url.searchParams.get('next'), '/my');
  const state = randomToken(16);
  const redirectUri = url.origin + '/api/auth/google/callback';

  const auth = new URL('https://accounts.google.com/o/oauth2/v2/auth');
  auth.searchParams.set('client_id', env.GOOGLE_CLIENT_ID);
  auth.searchParams.set('redirect_uri', redirectUri);
  auth.searchParams.set('response_type', 'code');
  auth.searchParams.set('scope', 'openid email profile');
  auth.searchParams.set('state', state);
  auth.searchParams.set('access_type', 'online');
  auth.searchParams.set('prompt', 'select_account');

  const stateCookie =
    `at_oauth=${state}|${encodeURIComponent(next)}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=600`;
  return redirect(auth.toString(), { 'set-cookie': stateCookie });
}
