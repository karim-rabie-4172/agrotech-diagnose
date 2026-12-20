// GET/POST /api/hit — عدّاد زوار بسيط (بدون كوكيز، بدون تخزين IP)
// كل زيارة = صف واحد: المسار + الوقت + اليوم + البلد (من هيدر Cloudflare).
import { json } from '../lib/auth.js';

const NOCACHE = { 'cache-control': 'no-store' };

async function ensure(env) {
  await env.DB.prepare(
    'CREATE TABLE IF NOT EXISTS visits (id INTEGER PRIMARY KEY AUTOINCREMENT, path TEXT, ts INTEGER, day TEXT, country TEXT)'
  ).run();
}

export async function onRequestPost({ request, env }) {
  try {
    if (!env || !env.DB) return json({ ok: false, reason: 'no-db' }, 200, NOCACHE);
    const body = await request.json().catch(() => ({}));
    let path = String(body.p || '/').split('?')[0].slice(0, 120) || '/';
    const now = Date.now();
    const day = new Date(now).toISOString().slice(0, 10);
    const country = request.headers.get('cf-ipcountry') || '';
    await ensure(env);
    await env.DB.prepare('INSERT INTO visits (path, ts, day, country) VALUES (?,?,?,?)')
      .bind(path, now, day, country).run();
    return json({ ok: true }, 200, NOCACHE);
  } catch (e) {
    return json({ ok: false }, 200, NOCACHE);
  }
}

export async function onRequestGet({ env }) {
  try {
    if (!env || !env.DB) return json({ ok: false, reason: 'no-db' }, 200, NOCACHE);
    await ensure(env);
    const day = new Date().toISOString().slice(0, 10);
    const total = await env.DB.prepare('SELECT COUNT(*) AS n FROM visits').first();
    const today = await env.DB.prepare('SELECT COUNT(*) AS n FROM visits WHERE day = ?').bind(day).first();
    const pages = await env.DB.prepare('SELECT path, COUNT(*) AS n FROM visits GROUP BY path ORDER BY n DESC LIMIT 10').all();
    const days = await env.DB.prepare('SELECT day, COUNT(*) AS n FROM visits GROUP BY day ORDER BY day DESC LIMIT 7').all();
    return json({
      ok: true,
      total: (total && total.n) || 0,
      today: (today && today.n) || 0,
      pages: pages.results || [],
      days: days.results || [],
    }, 200, NOCACHE);
  } catch (e) {
    return json({ ok: false }, 200, NOCACHE);
  }
}
