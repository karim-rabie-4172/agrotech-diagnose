# -*- coding: utf-8 -*-
import io, os

TOK = dict(g1="#0b2e22", g2="#0e3527", gold="#c8a24a", gold2="#e9c96a", cream="#f7f3e6")

BASE_CSS = """
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:#f7f3e6;color:#0b2e22;font-family:"Segoe UI",Tahoma,Arial,sans-serif;direction:rtl;line-height:1.7}
a{text-decoration:none;color:inherit}
.wrap{max-width:1180px;margin:0 auto;padding:0 20px}
/* header */
.hd{position:sticky;top:0;z-index:90;background:rgba(247,243,230,.9);-webkit-backdrop-filter:saturate(150%) blur(12px);backdrop-filter:saturate(150%) blur(12px);border-bottom:1px solid rgba(11,46,34,.1)}
.hd-in{display:flex;align-items:center;gap:16px;padding:8px 0}
.brand{display:flex;align-items:center;gap:9px;flex:0 0 auto}
.brand img{width:46px;height:46px;border-radius:12px;display:block}
.brand b{font-size:17px;font-weight:900;color:#0b2e22}
.brand span{display:block;font-size:10.5px;color:#5c7266;font-weight:800}
.hd nav{flex:1 1 auto;min-width:0}
.hd nav ul{display:flex;gap:18px;justify-content:flex-end;margin:0;padding:0;list-style:none}
.hd nav a{font-size:13.5px;font-weight:800;color:#20463a}
.hd nav a:hover{color:#8a6d1f}
.hd-act{display:flex;align-items:center;gap:8px;flex:0 0 auto}
.btn-gold{background:#c8a24a;color:#0b2e22;border-radius:11px;padding:9px 16px;font-weight:900;font-size:13px}
.btn-line{border:1.5px solid rgba(11,46,34,.3);border-radius:11px;padding:8px 15px;font-weight:900;font-size:13px;color:#0b2e22}
.menu{width:38px;height:38px;border-radius:11px;border:1px solid rgba(11,46,34,.18);background:#fff;display:flex;align-items:center;justify-content:center;cursor:pointer}
.menu svg{width:19px;height:19px;stroke:#0b2e22}
/* hero shared bits */
.badge{display:inline-block;border:1px solid rgba(233,201,106,.55);background:rgba(11,46,34,.45);color:#f4e6b8;font-size:11.5px;font-weight:900;letter-spacing:.5px;padding:7px 15px;border-radius:9px;margin:0 0 16px}
h1.hero-t{font-size:clamp(30px,3.9vw,50px);line-height:1.24;font-weight:900;margin:0 0 14px;letter-spacing:-.4px}
h1.hero-t em{font-style:normal;display:block;color:#e9c96a}
.hero-d{font-size:clamp(13.5px,1.15vw,15.5px);line-height:1.95;max-width:560px;margin:0 0 22px}
.hero-btns{display:flex;gap:12px;flex-wrap:wrap}
.hero-btns a{display:inline-flex;align-items:center;justify-content:center;gap:9px;padding:14px 28px;border-radius:13px;font-size:15px;font-weight:900}
.b1{background:#e9c96a;color:#0b2e22;box-shadow:0 14px 28px -18px rgba(233,201,106,.9)}
.b2{background:rgba(255,255,255,.06);color:#fff;border:1.5px solid rgba(255,255,255,.45)}
.search{display:flex;gap:6px;max-width:460px;margin:18px 0 0;background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.34);border-radius:13px;padding:4px}
.search input{flex:1;min-width:0;border:0;background:transparent;color:#fff;font:inherit;font-size:13.5px;padding:8px 10px;outline:none}
.search input::placeholder{color:rgba(255,255,255,.75)}
.search button{border:0;border-radius:9px;background:#e9c96a;color:#0b2e22;font:inherit;font-weight:900;font-size:13px;padding:8px 15px;cursor:pointer}
/* stats */
.stats{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px}
.stats a{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:15px 16px;border-radius:16px;background:#0a2b1f;border:1px solid rgba(255,255,255,.14);box-shadow:0 18px 34px -26px rgba(0,0,0,.9)}
.stats .t{display:flex;flex-direction:column;gap:2px;text-align:right}
.stats b{font-size:21px;font-weight:900;color:#fff;line-height:1.2}
.stats i{font-style:normal;font-size:11.5px;font-weight:800;color:#bcd3c6}
.stats .ic{flex:0 0 auto;width:36px;height:36px;border-radius:11px;background:rgba(233,201,106,.13);border:1px solid rgba(233,201,106,.34);display:flex;align-items:center;justify-content:center;color:#e9c96a}
.stats .ic svg{width:18px;height:18px}
/* section shell */
.sec{padding:42px 20px}
.sec.cream{background:#f7f3e6}
.sec.white{background:#fff}
.sec.dark{background:#0b2e22;color:#fff}
.lbl{display:inline-block;color:#8a6d1f;background:rgba(200,162,74,.14);border:1px solid rgba(200,162,74,.4);border-radius:999px;padding:5px 14px;font-size:12px;font-weight:900;margin:0 0 12px}
.sec.dark .lbl{color:#f4e6b8;background:rgba(233,201,106,.12);border-color:rgba(233,201,106,.4)}
h2.st{font-size:clamp(22px,2.5vw,31px);line-height:1.45;font-weight:900;margin:0 0 8px}
p.sd{font-size:14.5px;line-height:1.9;margin:0 0 26px;max-width:620px;color:#3d5c4c}
.sec.dark p.sd{color:#c7dccf}
/* knowledge cards */
.kbg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.kbc{display:flex;flex-direction:column;padding:18px 16px 16px;border-radius:18px;background:linear-gradient(160deg,#0e3527,#0a2b1f);border:1px solid rgba(11,46,34,.22);box-shadow:0 16px 30px -26px rgba(11,46,34,.9);color:#fff}
.kbc .icb{width:44px;height:44px;border-radius:13px;background:rgba(233,201,106,.14);border:1px solid rgba(233,201,106,.36);display:flex;align-items:center;justify-content:center;color:#e9c96a;margin:0 0 12px}
.kbc .icb svg{width:22px;height:22px}
.kbc h3{font-size:18px;margin:0 0 6px;font-weight:900;color:#fff}
.kbc p{font-size:12.5px;line-height:1.75;color:#c7dccf;margin:0 0 12px;min-height:44px}
.kbc .num{font-size:27px;font-weight:900;color:#e9c96a;line-height:1.2}
.kbc .num small{font-size:12px;font-weight:800;color:#a9c3b3;margin-inline-start:5px}
.kbc .tags{display:flex;flex-wrap:wrap;gap:5px;margin:10px 0 0}
.kbc .tags span{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18);border-radius:999px;padding:3px 9px;font-size:11px;font-weight:800;color:#dcebe1}
.kbc .go{margin-top:14px;align-self:flex-start;background:#e9c96a;color:#0b2e22;border-radius:999px;padding:8px 16px;font-size:12.5px;font-weight:900}
.kbc.compact{grid-column:1 / -1;flex-direction:row;align-items:center;gap:16px;padding:12px 16px}
.kbc.compact .icb{margin:0;flex:0 0 auto;width:38px;height:38px}
.kbc.compact h3{margin:0;font-size:16px;flex:0 0 auto}
.kbc.compact p,.kbc.compact .tags{display:none}
.kbc.compact .num{font-size:19px;margin:0;flex:0 0 auto}
.kbc.compact .go{margin:0;padding:7px 14px;flex:0 0 auto}
/* tools */
.tools{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.tool{display:flex;gap:14px;align-items:flex-start;padding:20px;border-radius:18px;background:#fff;border:1px solid rgba(11,46,34,.12);box-shadow:0 18px 34px -30px rgba(11,46,34,.8)}
.tool .icb{width:48px;height:48px;border-radius:14px;background:rgba(11,46,34,.06);border:1px solid rgba(11,46,34,.12);display:flex;align-items:center;justify-content:center;color:#0b2e22;flex:0 0 auto}
.tool .icb svg{width:23px;height:23px}
.tool h3{margin:0 0 4px;font-size:17px;font-weight:900}
.tool p{margin:0 0 12px;font-size:12.5px;color:#4a6357;line-height:1.8}
.tool .go{display:inline-block;background:#0b2e22;color:#e9c96a;border-radius:999px;padding:8px 16px;font-size:12.5px;font-weight:900}
/* contact */
.crows{display:flex;flex-direction:column;gap:10px}
.crow{display:flex;align-items:center;gap:12px;padding:12px 14px;border-radius:14px;background:#fff;border:1px solid rgba(11,46,34,.12)}
.crow .ic{width:40px;height:40px;border-radius:50%;background:rgba(200,162,74,.14);border:1px solid rgba(200,162,74,.35);display:flex;align-items:center;justify-content:center;color:#8a6d1f;flex:0 0 auto}
.crow .ic svg{width:19px;height:19px}
.crow b{display:block;font-size:13.5px}
.crow span{font-size:12px;color:#5c7266}
.contact-grid{display:grid;grid-template-columns:1fr 1fr;gap:22px;align-items:start}
/* form */
form.cf{background:#0e3527;border-radius:18px;padding:18px;border:1px solid rgba(233,201,106,.25)}
form.cf label{display:block;font-size:12px;font-weight:800;color:#dcebe1;margin:0 0 5px}
form.cf input,form.cf textarea{width:100%;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.22);border-radius:11px;color:#fff;font:inherit;font-size:13.5px;padding:10px 12px;margin:0 0 12px;outline:none}
form.cf textarea{min-height:92px;resize:vertical}
form.cf button{width:100%;border:0;border-radius:12px;background:#e9c96a;color:#0b2e22;font:inherit;font-weight:900;font-size:14.5px;padding:12px;cursor:pointer}
/* follow */
.follow{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.follow a{display:flex;align-items:center;justify-content:center;gap:9px;padding:15px;border-radius:14px;background:#fff;border:1px solid rgba(11,46,34,.14);font-weight:900;font-size:13.5px}
.follow a svg{width:20px;height:20px;color:#0b2e22}
/* 24h card */
.reply{display:flex;flex-direction:column;gap:10px;padding:18px;border-radius:18px;background:#0e3527;color:#fff;border:1px solid rgba(233,201,106,.25)}
.reply b{font-size:15px}
.reply span{font-size:12.5px;color:#c7dccf}
.bar{height:9px;border-radius:999px;background:rgba(255,255,255,.14);overflow:hidden}
.bar i{display:block;height:100%;width:82%;background:linear-gradient(90deg,#c8a24a,#e9c96a)}
/* founder */
.founder{display:grid;grid-template-columns:1fr 1fr;gap:22px;align-items:center}
.stars{color:#e9c96a;font-size:15px;letter-spacing:2px}
.founder h3{margin:8px 0 2px;font-size:22px;font-weight:900}
.founder .role{color:#8a6d1f;font-weight:900;font-size:13px;margin:0 0 10px}
.founder p{margin:0;font-size:13.5px;line-height:1.95;color:#3d5c4c}
.quick{display:flex;flex-wrap:wrap;gap:8px}
.quick a{font-size:12.5px;font-weight:800;padding:7px 13px;border-radius:999px;background:rgba(11,46,34,.06);border:1px solid rgba(11,46,34,.12)}
/* footer */
footer{background:#0b2e22;color:#c7dccf;padding:26px 20px;text-align:center;font-size:12.5px}
footer b{color:#e9c96a}
/* mobile */
@media(max-width:900px){
 .hd nav,.hd .btn-line{display:none}
 .kbg,.tools,.follow{grid-template-columns:1fr}
 .contact-grid,.founder{grid-template-columns:1fr}
 .stats{grid-template-columns:repeat(2,minmax(0,1fr))}
 .sec{padding:28px 16px}
 .kbc.compact{flex-wrap:wrap;gap:10px}
}
"""

IC = {
 'leaf':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20c-4 0-6-2.6-6-6 0-5 4-9 11-9 0 7-3.4 11-8 11z"/><path d="M7.5 20c1.5-4 4-7 8-9"/></svg>',
 'bug':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M8 8a4 4 0 0 1 8 0v6a4 4 0 0 1-8 0z"/><path d="M4 10h3M17 10h3M4 15h3M17 15h3M9 6 7.5 4M15 6l1.5-2"/></svg>',
 'flask':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 3h6"/><path d="M10 3v5L5.4 17A3 3 0 0 0 8 21.5h8A3 3 0 0 0 18.6 17L14 8V3"/><path d="M7.5 15h9"/></svg>',
 'drop':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3s6 6.2 6 10.2A6 6 0 0 1 6 13.2C6 9.2 12 3 12 3z"/></svg>',
 'crop':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21v-7"/><path d="M12 14C12 9 8 7 4 7c0 5 3.4 7 8 7z"/><path d="M12 14c0-4 3.2-6 7-6 0 4-3 6-7 6z"/></svg>',
 'clip':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="4" width="12" height="17" rx="2"/><path d="M9 4V2.8h6V4"/><path d="M9 10h6M9 14h6M9 18h3"/></svg>',
 'chat':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.3 9 9 0 0 1-3.9-.9L4 20l1.2-3.6A8 8 0 0 1 4 11.5 8.4 8.4 0 0 1 12.5 3.2 8.4 8.4 0 0 1 21 11.5z"/></svg>',
 'cam':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l1.6-2.2h6.8L17 8h3v11H4z"/><circle cx="12" cy="13" r="3.4"/></svg>',
 'wa':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.3 9 9 0 0 1-3.9-.9L4 20l1.2-3.6A8 8 0 0 1 4 11.5 8.4 8.4 0 0 1 12.5 3.2 8.4 8.4 0 0 1 21 11.5z"/><path d="M8.6 9.2c.3 2 2.2 3.9 4.2 4.2l1-1 1.7.8"/></svg>',
 'tg':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 4 3 11l6 2 2 6 3-4 5 3z"/></svg>',
 'pin':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-6.3 7-11a7 7 0 1 0-14 0c0 4.7 7 11 7 11z"/><circle cx="12" cy="10" r="2.6"/></svg>',
}

HEADER = """
<header class="hd"><div class="wrap hd-in">
  <div class="brand"><img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب" width="46" height="46"><span><b>اجرو تيك جروب</b><span>AgroTech Group</span></span></div>
  <nav><ul>
    <li><a href="amrad.html">أمراض المحاصيل</a></li>
    <li><a href="crops.html">المحاصيل</a></li>
    <li><a href="products.html">المستحضرات</a></li>
    <li><a href="library.html">المكتبة</a></li>
    <li><a href="#contact">تواصل معنا</a></li>
  </ul></nav>
  <div class="hd-act">
    <a class="btn-gold" href="camera.html">شخّص بالكاميرا</a>
    <button class="menu" type="button" aria-label="القائمة"><svg viewBox="0 0 24 24" fill="none" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
  </div>
</div></header>
"""

STATS = """
<div class="stats">
  <a href="amrad.html"><span class="t"><b>١٦٣١</b><i>كارت مرض موثّق</i></span><span class="ic">%s</span></a>
  <a href="crops.html"><span class="t"><b>٦٩</b><i>محصول</i></span><span class="ic">%s</span></a>
  <a href="actives.html"><span class="t"><b>٢٣٠</b><i>مادة فعالة</i></span><span class="ic">%s</span></a>
  <a href="products.html"><span class="t"><b>٢٤٤٩</b><i>مستحضر مسجّل</i></span><span class="ic">%s</span></a>
  <a href="camera.html"><span class="t"><b>٢٤/٧</b><i>مساعد ذكي</i></span><span class="ic">%s</span></a>
</div>""" % (IC['leaf'], IC['crop'], IC['flask'], IC['clip'], IC['chat'])

KB = """
<section class="sec cream" id="kb"><div class="wrap">
  <span class="lbl">قاعدة المعرفة</span>
  <h2 class="st">اكتشف قاعدة بياناتنا</h2>
  <p class="sd">كل حاجة عن أمراض المحاصيل والحشرات والمبيدات المسجّلة، في مكان واحد وبتدور فيها بالعربي.</p>
  <div class="kbg">
    <a class="kbc" href="amrad.html"><span class="icb">%s</span><h3>أمراض المحاصيل</h3><p>أعراض بالصور وعلاج لكل محصول، من المراجع المسجّلة.</p><div class="num">١٦٣١<small>كارت</small></div><div class="tags"><span>فطرية</span><span>بكتيرية</span><span>فيروسية</span></div><div class="go">استكشف ←</div></a>
    <a class="kbc" href="amrad.html?sec=insects"><span class="icb">%s</span><h3>الحشرات والآفات</h3><p>الآفة ووصفها وأعراضها على النبات والعلاج.</p><div class="num">٣١<small>كارت</small></div><div class="tags"><span>حشرات</span><span>أكاروسات</span></div><div class="go">استكشف ←</div></a>
    <a class="kbc" href="products.html"><span class="icb">%s</span><h3>المبيدات الزراعية</h3><p>المستحضرات المسجّلة والمواد الفعالة والجرعات.</p><div class="num">٢٤٤٩<small>مستحضر</small></div><div class="tags"><span>لجنة المبيدات</span><span>مواد فعالة</span></div><div class="go">استكشف ←</div></a>
    <a class="kbc compact" href="deficiency.html"><span class="icb">%s</span><h3>نقص العناصر</h3><div class="num">٦٩٠<small>حالة</small></div><div class="go">استكشف ←</div></a>
  </div>
</div></section>""" % (IC['leaf'], IC['bug'], IC['flask'], IC['drop'])

TOOLS = """
<section class="sec white"><div class="wrap">
  <span class="lbl">الأدوات</span>
  <h2 class="st">أدوات بتشتغل معاك في الحقل</h2>
  <p class="sd">شخّص بالكاميرا أو اسأل المساعد الذكي، وارجع بالمعلومة اللي تحتاجها في نفس اللحظة.</p>
  <div class="tools">
    <div class="tool"><span class="icb">%s</span><div><h3>فحص النبات بالكاميرا</h3><p>صوّر الورقة أو الثمرة، والموقع يقارنها بقاعدة الأمراض ويوريك أقرب احتمال.</p><a class="go" href="camera.html">الآن</a></div></div>
    <div class="tool"><span class="icb">%s</span><div><h3>المساعد الذكي</h3><p>اسأل عن مرض أو مادة فعالة أو جرعة، وهيرد عليك من مكتبة الموقع.</p><a class="go" href="camera.html">الآن</a></div></div>
  </div>
</div></section>""" % (IC['cam'], IC['chat'])

CONTACT = """
<section class="sec cream" id="contact"><div class="wrap">
  <span class="lbl">تواصل معنا</span>
  <h2 class="st">محتاج مساعدة في حالة على أرضك؟</h2>
  <p class="sd">ابعت صورة الحالة أو اكتبلنا، وبنرد على واتساب أو تليجرام.</p>
  <div class="contact-grid">
    <div class="crows">
      <a class="crow" href="https://wa.me/201101871185"><span class="ic">%s</span><span><b>واتساب</b><span>0110 187 1185</span></span></a>
      <a class="crow" href="https://t.me/AgroTech_Help_bot"><span class="ic">%s</span><span><b>تليجرام</b><span>بوت اجرو تيك جروب</span></span></a>
      <div class="crow"><span class="ic">%s</span><span><b>مكان الخدمة</b><span>مصر — خدمة عن بُعد عبر واتساب وتليجرام</span></span></div>
    </div>
    <form class="cf" onsubmit="return false">
      <label for="f1">الاسم</label><input id="f1" type="text" placeholder="اسمك">
      <label for="f2">رقم الموبايل أو واتساب</label><input id="f2" type="tel" placeholder="01xxxxxxxxx">
      <label for="f3">اكتب حالتك</label><textarea id="f3" placeholder="المحصول، الأعراض، ومن امتى"></textarea>
      <button type="submit">إرسال الرسالة</button>
    </form>
  </div>
</div></section>""" % (IC['wa'], IC['tg'], IC['pin'])

AFTER = """
<section class="sec white"><div class="wrap">
  <span class="lbl">تابعنا</span>
  <h2 class="st">قنواتنا</h2>
  <p class="sd">كل جديد في المكتبة والتوصيات بينزل على القنوات دي.</p>
  <div class="follow">
    <a href="https://wa.me/201101871185">%s واتساب</a>
    <a href="https://t.me/AgroTech_Help_bot">%s تليجرام</a>
    <a href="videos.html">%s الفيديوهات</a>
  </div>
  <div class="reply" style="margin-top:22px">
    <b>بنرد عادة خلال ٢٤ ساعة</b>
    <span>ابعت الصور والتفاصيل مرة واحدة، وهنرد عليك بأقرب وقت.</span>
    <div class="bar"><i></i></div>
  </div>
</div></section>
<section class="sec cream"><div class="wrap founder">
  <div>
    <div class="stars">★★★★★</div>
    <h3>م. كريم ربيع</h3>
    <p class="role">مهندس مكافحة آفات — المدير التنفيذي</p>
    <p>شغل على الأرض مع المزارعين في تشخيص الأمراض والآفات، وبناء مكتبة مراجع عربية تقدر تعتمد عليها في القرار.</p>
  </div>
  <div>
    <span class="lbl">روابط سريعة</span>
    <div class="quick">
      <a href="amrad.html">أمراض المحاصيل</a><a href="crops.html">المحاصيل</a><a href="products.html">المستحضرات</a>
      <a href="actives.html">المواد الفعالة</a><a href="deficiency.html">نقص العناصر</a><a href="library.html">المكتبة</a>
      <a href="safety.html">السلامة والإسعاف</a><a href="sources.html">المراجع</a>
    </div>
  </div>
</div></section>
<footer>اجرو تيك جروب — <b>AgroTech Group</b> · معاينة تصميم، مش الصفحة الرسمية</footer>
""" % (IC['wa'], IC['tg'], IC['cam'])

HERO_A = """
<section class="heroA">
  <img class="heroA-bg" src="images/hero-home2.webp" alt="بستان موالح" width="1200" height="675">
  <div class="heroA-scrim"></div>
  <div class="wrap heroA-in">
    <span class="badge">تشخيص ذكي مدعوم بالمراجع</span>
    <h1 class="hero-t">شخّص مرض نباتك من صورة،<em>قبل ما تشتري أي مبيد.</em></h1>
    <p class="hero-d">صوّر الورقة المصابة، والموقع يوريك الأعراض والاحتمالات والمواد الفعالة المسجّلة بالجرعة.</p>
    <div class="hero-btns"><a class="b1" href="camera.html">شخّص نباتك الآن</a><a class="b2" href="#kb">استكشف قاعدة المعرفة</a></div>
    <form class="search" action="library.html"><input name="q" type="search" placeholder="اسم محصول أو مرض أو حشرة"><button type="submit">ابحث</button></form>
  </div>
</section>
<div class="band"><div class="wrap">%s</div></div>
""" % STATS

HERO_B = """
<section class="heroB"><div class="wrap heroB-in">
  <div class="heroB-txt">
    <span class="badge">تشخيص ذكي مدعوم بالمراجع</span>
    <h1 class="hero-t">شخّص مرض نباتك من صورة،<em>قبل ما تشتري أي مبيد.</em></h1>
    <p class="hero-d">صوّر الورقة المصابة، والموقع يوريك الأعراض والاحتمالات والمواد الفعالة المسجّلة بالجرعة.</p>
    <div class="hero-btns"><a class="b1" href="camera.html">شخّص نباتك الآن</a><a class="b2" href="#kb">استكشف قاعدة المعرفة</a></div>
    <form class="search" action="library.html"><input name="q" type="search" placeholder="اسم محصول أو مرض أو حشرة"><button type="submit">ابحث</button></form>
  </div>
  <div class="heroB-img"><img src="images/hero-home2.webp" alt="بستان موالح" width="1200" height="675"></div>
</div></section>
<div class="band"><div class="wrap">%s</div></div>
""" % STATS

HERO_C = """
<section class="heroC">
  <img class="heroC-bg" src="images/hero-home2.webp" alt="بستان موالح" width="1200" height="675">
  <div class="heroC-scrim"></div>
  <div class="wrap heroC-in">
    <div class="glass">
      <span class="badge">تشخيص ذكي مدعوم بالمراجع</span>
      <h1 class="hero-t">شخّص مرض نباتك من صورة،<em>قبل ما تشتري أي مبيد.</em></h1>
      <p class="hero-d">صوّر الورقة المصابة، والموقع يوريك الأعراض والاحتمالات والمواد الفعالة المسجّلة بالجرعة.</p>
      <div class="glass-stats">%s</div>
    </div>
    <div class="hero-btns" style="margin-top:16px"><a class="b1" href="camera.html">شخّص نباتك الآن</a><a class="b2" href="#kb">استكشف قاعدة المعرفة</a></div>
    <form class="search" action="library.html"><input name="q" type="search" placeholder="اسم محصول أو مرض أو حشرة"><button type="submit">ابحث</button></form>
  </div>
</section>
""" % STATS

VAR_CSS = {
 'a': """
.heroA{position:relative;display:flex;align-items:center;min-height:min(78vh,660px);padding:70px 0 90px;overflow:hidden;background:#0b2e22}
.heroA-bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 60%}
.heroA-scrim{position:absolute;inset:0;background:linear-gradient(270deg,rgba(6,38,26,.94),rgba(6,38,26,.86) 38%,rgba(6,38,26,.55) 68%,rgba(6,38,26,.3))}
.heroA-in{position:relative;z-index:2;color:#fff;text-align:right}
.heroA .hero-d{color:#e8f1ea}
.band{position:relative;z-index:6;background:#06261a;padding:0 0 26px}
.band .stats{position:relative;z-index:7;margin-top:-46px}
@media(max-width:900px){
 .heroA{min-height:0;padding:38px 0 0}
 .heroA-scrim{background:linear-gradient(180deg,rgba(6,38,26,.6),rgba(6,38,26,.95))}
 .heroA-in{padding-bottom:22px}
 .band .stats{margin-top:0;padding-top:6px}
}
""",
 'b': """
.heroB{background:#0b2e22;padding:0}
.heroB-in{display:grid;grid-template-columns:1.05fr .95fr;gap:0;align-items:stretch}
.heroB-txt{color:#fff;padding:64px 40px 64px 20px;align-self:center;text-align:right}
.heroB-txt .hero-d{color:#dbe8df}
.heroB-img{position:relative;min-height:440px}
.heroB-img img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.heroB-img:after{content:"";position:absolute;inset:0;background:linear-gradient(270deg,rgba(11,46,34,.55),rgba(11,46,34,0) 45%)}
.band{position:relative;z-index:6;background:#f7f3e6;padding:26px 0 0}
@media(max-width:900px){
 .heroB-in{grid-template-columns:1fr}
 .heroB-txt{padding:34px 16px 22px}
 .heroB-img{min-height:240px;order:-1}
 .band{padding:18px 0 0}
}
""",
 'c': """
.heroC{position:relative;display:flex;align-items:center;min-height:min(80vh,690px);padding:56px 0;overflow:hidden;background:#0b2e22}
.heroC-bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.heroC-scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,38,26,.35),rgba(6,38,26,.72))}
.heroC-in{position:relative;z-index:2;color:#fff;text-align:right}
.glass{background:rgba(8,40,29,.62);border:1px solid rgba(255,255,255,.22);border-radius:24px;padding:26px;max-width:720px;-webkit-backdrop-filter:blur(14px) saturate(130%);backdrop-filter:blur(14px) saturate(130%);box-shadow:0 30px 60px -40px rgba(0,0,0,.9)}
.glass .hero-d{color:#e8f1ea}
.glass-stats .stats{grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin-top:18px}
.glass-stats .stats a{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.16);padding:11px 10px}
.glass-stats .stats b{font-size:17px}
.glass-stats .stats i{font-size:10.5px}
.glass-stats .stats .ic{width:30px;height:30px;border-radius:9px}
.glass-stats .stats .ic svg{width:15px;height:15px}
@media(max-width:900px){
 .heroC{min-height:0;padding:26px 0}
 .glass{padding:18px;border-radius:18px}
 .glass-stats .stats{grid-template-columns:repeat(2,minmax(0,1fr))}
}
""", 'd': """
.heroD{background:linear-gradient(180deg,#f7f3e6,#fdfcf7);padding:44px 0 34px}
.heroD-in{display:grid;grid-template-columns:1.02fr .98fr;gap:30px;align-items:center}
.heroD-txt{text-align:right}
.badge.lt{background:rgba(200,162,74,.14);border-color:rgba(200,162,74,.45);color:#8a6d1f}
.hero-t.dk{color:#0b2e22}
.hero-d.dk{color:#3d5c4c}
.b2.dk{border-color:rgba(11,46,34,.3);color:#0b2e22;background:#fff}
.search.dk{background:#fff;border-color:rgba(11,46,34,.16);box-shadow:0 12px 26px -22px rgba(11,46,34,.8)}
.search.dk input{color:#0b2e22}
.search.dk input::placeholder{color:#7d9186}
.heroD-img{border-radius:22px;overflow:hidden;box-shadow:0 30px 60px -40px rgba(11,46,34,.9);border:1px solid rgba(11,46,34,.12)}
.heroD-img img{display:block;width:100%;height:100%;object-fit:cover;aspect-ratio:4/3}
.dkrow .stats{margin-top:26px}
@media(max-width:900px){
 .heroD{padding:26px 0 20px}
 .heroD-in{grid-template-columns:1fr;gap:18px}
 .heroD-img{order:-1;border-radius:16px}
 .dkrow .stats{margin-top:16px}
}
""",
}


HERO_D = """
<section class="heroD"><div class="wrap heroD-in">
  <div class="heroD-txt">
    <span class="badge lt">تشخيص ذكي مدعوم بالمراجع</span>
    <h1 class="hero-t dk">شخّص مرض نباتك من صورة،<em>قبل ما تشتري أي مبيد.</em></h1>
    <p class="hero-d dk">صوّر الورقة المصابة، والموقع يوريك الأعراض والاحتمالات والمواد الفعالة المسجّلة بالجرعة.</p>
    <div class="hero-btns"><a class="b1" href="camera.html">شخّص نباتك الآن</a><a class="b2 dk" href="#kb">استكشف قاعدة المعرفة</a></div>
    <form class="search dk" action="library.html"><input name="q" type="search" placeholder="اسم محصول أو مرض أو حشرة"><button type="submit">ابحث</button></form>
  </div>
  <div class="heroD-img"><img src="images/hero-home2.webp" alt="بستان موالح" width="1200" height="675"></div>
</div>
<div class="wrap dkrow">%s</div>
</section>
""" % STATS

HEROES = {'a': HERO_A, 'b': HERO_B, 'c': HERO_C, 'd': HERO_D}

def build(v):
    html = """<!doctype html>
<html lang="ar" dir="rtl"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>اجرو تيك جروب — معاينة الرئيسية (%s)</title>
<style>%s%s</style>
</head><body>
%s
%s
%s
%s
%s
%s
</body></html>""" % (v.upper(), BASE_CSS, VAR_CSS[v], HEADER, HEROES[v], KB, TOOLS, CONTACT, AFTER)
    out = 'preview-home-%s.html' % v
    io.open(out, 'w', encoding='utf-8').write(html)
    return out, len(html)

for v in ('a','b','c','d'):
    print(build(v))
# المعاينة القديمة تبقى نفس النسخة A المصلَّحة
io.open('preview-home.html','w',encoding='utf-8').write(io.open('preview-home-a.html',encoding='utf-8').read())
print('preview-home.html = A')
