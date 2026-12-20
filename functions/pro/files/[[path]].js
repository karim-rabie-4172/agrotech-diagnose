// Gated premium files: maps a public /pro/files/<name> path to the real asset on the site.
// Visitors and non-subscribers never reach these assets through this route.
const FILES = {
  "guide-full.pdf": "downloads/guide-full.pdf",
  "spray-reference.pdf": "pdf/agrotech-spray-reference.pdf",
  "recommendations-2026.pdf": "downloads/altawsiyat-2026.pdf",
  "pest-apple-11.pdf": "pdf/pest-apple-11.pdf",
  "pest-apricot-1.pdf": "pdf/pest-apricot-1.pdf",
  "pest-artichoke-1.pdf": "pdf/pest-artichoke-1.pdf",
  "pest-banana-2.pdf": "pdf/pest-banana-2.pdf",
  "pest-bean-6.pdf": "pdf/pest-bean-6.pdf",
  "pest-beet-15.pdf": "pdf/pest-beet-15.pdf",
  "pest-broccoli-2.pdf": "pdf/pest-broccoli-2.pdf",
  "pest-cabbage-10.pdf": "pdf/pest-cabbage-10.pdf",
  "pest-cantaloupe-9.pdf": "pdf/pest-cantaloupe-9.pdf",
  "pest-carrot-3.pdf": "pdf/pest-carrot-3.pdf",
  "pest-cauliflower-3.pdf": "pdf/pest-cauliflower-3.pdf",
  "pest-citrus-22.pdf": "pdf/pest-citrus-22.pdf",
  "pest-corn-7.pdf": "pdf/pest-corn-7.pdf",
  "pest-cotton-12.pdf": "pdf/pest-cotton-12.pdf",
  "pest-cucumber-7.pdf": "pdf/pest-cucumber-7.pdf",
  "pest-cucumber-8.pdf": "pdf/pest-cucumber-8.pdf",
  "pest-cycadpalm-1.pdf": "pdf/pest-cycadpalm-1.pdf",
  "pest-datepalm-2.pdf": "pdf/pest-datepalm-2.pdf",
  "pest-eggplant-2.pdf": "pdf/pest-eggplant-2.pdf",
  "pest-eggplant-3.pdf": "pdf/pest-eggplant-3.pdf",
  "pest-faba-3.pdf": "pdf/pest-faba-3.pdf",
  "pest-garlic-4.pdf": "pdf/pest-garlic-4.pdf",
  "pest-grape-33.pdf": "pdf/pest-grape-33.pdf",
  "pest-guava-5.pdf": "pdf/pest-guava-5.pdf",
  "pest-hibiscus-1.pdf": "pdf/pest-hibiscus-1.pdf",
  "pest-kousa-1.pdf": "pdf/pest-kousa-1.pdf",
  "pest-lettuce-1.pdf": "pdf/pest-lettuce-1.pdf",
  "pest-lubia-4.pdf": "pdf/pest-lubia-4.pdf",
  "pest-mango-11.pdf": "pdf/pest-mango-11.pdf",
  "pest-melon-2.pdf": "pdf/pest-melon-2.pdf",
  "pest-misc-5.pdf": "pdf/pest-misc-5.pdf",
  "pest-okra-3.pdf": "pdf/pest-okra-3.pdf",
  "pest-okra-6.pdf": "pdf/pest-okra-6.pdf",
  "pest-olive-3.pdf": "pdf/pest-olive-3.pdf",
  "pest-onion-8.pdf": "pdf/pest-onion-8.pdf",
  "pest-onion-9.pdf": "pdf/pest-onion-9.pdf",
  "pest-orange-2.pdf": "pdf/pest-orange-2.pdf",
  "pest-pea-5.pdf": "pdf/pest-pea-5.pdf",
  "pest-peach-8.pdf": "pdf/pest-peach-8.pdf",
  "pest-peanut-7.pdf": "pdf/pest-peanut-7.pdf",
  "pest-pear-3.pdf": "pdf/pest-pear-3.pdf",
  "pest-pepper-8.pdf": "pdf/pest-pepper-8.pdf",
  "pest-pepper-8f.pdf": "pdf/pest-pepper-8f.pdf",
  "pest-pomegranate-3.pdf": "pdf/pest-pomegranate-3.pdf",
  "pest-potato-11.pdf": "pdf/pest-potato-11.pdf",
  "pest-potato-13.pdf": "pdf/pest-potato-13.pdf",
  "pest-pumpkin-2.pdf": "pdf/pest-pumpkin-2.pdf",
  "pest-rice-5.pdf": "pdf/pest-rice-5.pdf",
  "pest-seedmelon-7.pdf": "pdf/pest-seedmelon-7.pdf",
  "pest-sesame-2.pdf": "pdf/pest-sesame-2.pdf",
  "pest-shahd-4.pdf": "pdf/pest-shahd-4.pdf",
  "pest-soybean-2.pdf": "pdf/pest-soybean-2.pdf",
  "pest-spinach-1.pdf": "pdf/pest-spinach-1.pdf",
  "pest-strawberry-11.pdf": "pdf/pest-strawberry-11.pdf",
  "pest-strawberry-12.pdf": "pdf/pest-strawberry-12.pdf",
  "pest-sugarcane-4.pdf": "pdf/pest-sugarcane-4.pdf",
  "pest-sunflower-2.pdf": "pdf/pest-sunflower-2.pdf",
  "pest-sweetpotato-7.pdf": "pdf/pest-sweetpotato-7.pdf",
  "pest-tomato-15.pdf": "pdf/pest-tomato-15.pdf",
  "pest-tomato-23.pdf": "pdf/pest-tomato-23.pdf",
  "pest-turnip-1.pdf": "pdf/pest-turnip-1.pdf",
  "pest-watermelon-8.pdf": "pdf/pest-watermelon-8.pdf",
  "pest-wheat-8.pdf": "pdf/pest-wheat-8.pdf",
  "pest-wheatweeds-9.pdf": "pdf/pest-wheatweeds-9.pdf",
  "pest-zucchini-2.pdf": "pdf/pest-zucchini-2.pdf",
  "pest-zucchini-3.pdf": "pdf/pest-zucchini-3.pdf"
};


import { currentUser, subscriptionActive } from '../../lib/auth.js';

function denied(status, title, body) {
  const html = `<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>${title}</title>
<link rel="stylesheet" href="/fonts/cairo.css?v=567">
<style>body{font-family:'Cairo',system-ui,Tahoma,sans-serif;background:#F7F6F1;color:#1B231D;display:grid;place-items:center;min-height:100vh;margin:0;padding:24px;text-align:center}
.card{background:#fff;border:1px solid #E6EAE4;border-radius:18px;padding:28px;max-width:420px}
h1{font-size:20px;color:#1E4620;margin:0 0 10px}p{font-size:14px;line-height:1.9;color:#5F6B62;margin:0 0 18px}
a.btn{display:inline-block;background:#E8710A;color:#fff;text-decoration:none;font-weight:800;font-size:14px;padding:12px 22px;border-radius:999px}
a.alt{display:block;margin-top:12px;color:#1E4620;font-weight:700;font-size:13px;text-decoration:none}</style></head>
<body><div class="card"><h1>${title}</h1><p>${body}</p>
<a class="btn" href="/plans">شوف الباقات</a><a class="alt" href="/account">تسجيل الدخول</a></div></body></html>`;
  return new Response(html, { status, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });
}

export async function onRequestGet({ request, env, params }) {
  const name = Array.isArray(params.path) ? params.path.join('/') : (params.path || '');
  const asset = FILES[name];
  if (!asset) return new Response('Not found', { status: 404 });

  const user = await currentUser(request, env);
  if (!user) {
    return denied(401, 'الملف ده للمشتركين', 'سجّل دخول الأول، وبعدها تقدر تنزّل الملفات المتقدمة.');
  }
  if (!subscriptionActive(user)) {
    return denied(403, 'اشتراكك مش مفعّل', 'الملف ده ضمن المحتوى المتقدم. شوف الباقات لتفعيل الاشتراك.');
  }

  const url = new URL(request.url);
  const target = new URL('/' + asset, url.origin);
  let res;
  if (env.ASSETS && env.ASSETS.fetch) {
    res = await env.ASSETS.fetch(new Request(target.toString(), { method: 'GET', headers: request.headers }));
  } else {
    res = await fetch(target.toString());
  }
  if (!res.ok) return new Response('Asset unavailable', { status: 502 });

  const out = new Headers(res.headers);
  out.set('cache-control', 'private, no-store');
  out.set('content-disposition', `attachment; filename="${name}"`);
  return new Response(res.body, { status: 200, headers: out });
}
