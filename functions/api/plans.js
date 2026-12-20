// GET /api/plans -> plan list with prices taken from the `settings` table.
// Empty price = Karim has not decided yet; the UI shows a dash, never a made-up number.
import { json } from '../lib/auth.js';

const PLANS = [
  { id: 'free', name: 'مجاني', price_key: null },
  { id: 'monthly', name: 'مشترك شهري', price_key: 'price_egp_monthly' },
  { id: 'yearly', name: 'مشترك سنوي', price_key: 'price_egp_yearly' },
];

export async function onRequestGet({ env }) {
  let map = {};
  try {
    const rows = await env.DB.prepare('SELECT key, value FROM settings').all();
    map = Object.fromEntries((rows.results || []).map((r) => [r.key, r.value]));
  } catch {}
  return json({
    ok: true,
    plans: PLANS.map((p) => ({
      id: p.id,
      name: p.name,
      price_egp: p.price_key && map[p.price_key] ? Number(map[p.price_key]) : null,
    })),
  });
}
