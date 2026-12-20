// POST /api/billing/checkout
// PLACEHOLDER — no payment provider is connected yet and nothing here spends money.
// When Karim sets the price and picks a provider (Paymob / Fawry / Stripe are the usual
// options for Egypt), the provider call goes inside createCheckoutSession() below.
import { currentUser, json } from '../../lib/auth.js';

const PROVIDERS = {
  // e.g. paymob: { apiKey: env.PAYMOB_API_KEY, integrationId: env.PAYMOB_INTEGRATION_ID }
};

async function createCheckoutSession({ env, user, plan, amountEgp }) {
  // TODO(billing): call the chosen provider, create a pending row in `subscriptions`,
  // return { url } to redirect the buyer to the provider's hosted checkout.
  return null;
}

export async function onRequestPost({ request, env }) {
  const user = await currentUser(request, env);
  if (!user) return json({ ok: false, error: 'login_required' }, 401);

  let body = {};
  try { body = await request.json(); } catch {}
  const plan = String(body.plan || '');
  if (!plan) return json({ ok: false, error: 'plan_required' }, 400);

  const settings = await env.DB.prepare('SELECT key, value FROM settings').all();
  const map = Object.fromEntries((settings.results || []).map((r) => [r.key, r.value]));
  const priceKey = 'price_egp_' + plan;
  const amountEgp = map[priceKey] ? Number(map[priceKey]) : null;

  // Price is set by Karim in the `settings` table (price_egp_<plan>). Empty = not decided yet.
  if (!amountEgp) {
    return json({
      ok: false,
      error: 'price_not_set',
      message: 'السعر لسه ما اتحددش. الدفع هيشتغل أول ما كريم يحدد سعر الباقة.',
      plan,
    }, 409);
  }

  const session = await createCheckoutSession({ env, user, plan, amountEgp });
  if (!session) {
    return json({
      ok: false,
      error: 'billing_not_enabled',
      message: 'الدفع لسه مش مفعّل. السعر متسجل بس مفيش مزود دفع متوصل.',
      plan,
      amount_egp: amountEgp,
    }, 501);
  }
  return json({ ok: true, url: session.url });
}

export async function onRequestGet() {
  return json({ ok: true, info: 'POST {plan} to start a subscription checkout (not enabled yet).' });
}
