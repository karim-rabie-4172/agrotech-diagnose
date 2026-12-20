import INDEX from "../../lib/ai-index.js";

const MODEL_PRIMARY = "@cf/meta/llama-3.1-8b-instruct-fp8-fast";
const MODEL_FALLBACK = "@cf/meta/llama-3.2-3b-instruct";
const MAX_Q = 400;
const PER_HOUR = 15;
const MIN_GAP_MS = 1500;

const STOP = new Set(("من في على عن ايه إيه ازاي إزاي كام امتى إمتى هل هو هي انا أنا عندي عندى فيه فيها اللي اللى ده دي دى كده كدا يا او أو ممكن عايز عاوز محتاج عشان علشان بس بقي بقى مش لا نعم بتاع بتاعة مع كل شيء حاجه حاجة اكون أكون بيقول بقول قول لي ليا ليه لاني لأني ازاى إزاى اى أي هو ده").split(/\s+/));

function norm(s){
  s = String(s == null ? "" : s);
  s = s.replace(/[\u064B-\u0652\u0670\u0640]/g, "");
  s = s.replace(/[أإآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه").replace(/ؤ/g, "و").replace(/ئ/g, "ي");
  s = s.replace(/[٠-٩]/g, d => String("٠١٢٣٤٥٦٧٨٩".indexOf(d)));
  s = s.replace(/[^\w\u0621-\u064A0-9\s%\.]/g, " ");
  return s.replace(/\s+/g, " ").trim().toLowerCase();
}

const CROP_NAMES = (() => {
  const s = [];
  for(const r of INDEX){ if(r.k === "محصول" && r.n) s.push(r.n); }
  return s;
})();

function tokHits(t, text){
  if(!text) return false;
  if(text.indexOf(t) >= 0) return true;
  const ws = text.split(" ");
  for(let i = 0; i < ws.length; i++){
    const w = ws[i];
    if(w.length >= 3 && (w.indexOf(t) === 0 || t.indexOf(w) === 0)) return true;
  }
  return false;
}

const SYN = {
  "حشيش": "حشايش", "حشيشه": "حشايش", "حشائش": "حشايش", "عشب": "حشايش", "اعشاب": "حشايش",
  "دوده": "دود", "ديدان": "دود", "حشره": "حشرات", "حشرات": "حشرات",
  "فطريات": "فطري", "فطر": "فطري", "بكتيريا": "بكتيري",
  "مبيدات": "مستحضرات", "مبيد": "مستحضرات"
};

function qTokens(nq){
  const out = new Set();
  const raw = nq.split(" ").filter(Boolean);
  for(let w of raw){
    if(w.length < 3 || STOP.has(w)) continue;
    if(w.indexOf("ال") === 0 && w.length > 4) w = w.slice(2);
    out.add(w);
    if(SYN[w]) out.add(SYN[w]);
    if(w.length > 4 && (w.endsWith("ه") || w.endsWith("ات") || w.endsWith("ين"))) out.add(w.slice(0, -1));
  }
  return Array.from(out);
}

function search(q, limit){
  const nq = norm(q);
  if(!nq) return [];
  const toks = qTokens(nq);
  if(!toks.length) return [];
  const qCrops = CROP_NAMES.filter(c => c.length > 2 && tokHits(c, nq));
  const out = [];
  for(let i = 0; i < INDEX.length; i++){
    const r = INDEX[i];
    let s = 0;
    for(let j = 0; j < toks.length; j++){
      const t = toks[j];
      if(tokHits(t, r.n)) s += 6;
      else if(r.cn && tokHits(t, r.cn)) s += 4;
      else if(tokHits(t, r.w)) s += 2;
    }
    if(!s) continue;
    if(qCrops.length && r.cn){
      if(qCrops.indexOf(r.cn) >= 0) s += 10;
      else s -= 5;
    }
    if(!s || s < 0) continue;
    if(nq.length > 4 && r.w.indexOf(nq) >= 0) s += 8;
    if(r.n === nq) s += 12;
    if(r.a && r.a.length) s += 5; else if(r.k !== "محصول" && r.k !== "مادة فعالة") s -= 4;
    if(r.k === "محصول") s -= 3;
    out.push([s, r]);
  }
  out.sort((a, b) => b[0] - a[0]);
  return out.slice(0, limit).map(x => x[1]);
}

function buildContext(recs){
  const lines = [];
  recs.forEach((r, i) => {
    let head = "[" + (i + 1) + "] ";
    if(r.c) head += "المحصول: " + r.c + " — ";
    head += "الاسم: " + r.t + (r.k ? " — النوع: " + r.k : "");
    lines.push(head);
    if(r.s) lines.push("   الأعراض/الوصف: " + r.s);
    if(r.a && r.a.length) lines.push("   المواد الفعالة والمعدلات (من مكتبة الموقع): " + r.a.join(" ؛ "));
    if(r.u) lines.push("   صفحة الموقع: /" + r.u);
  });
  return lines.join("\n");
}

const SYSTEM = [
  "انت «مساعد أجروتك» على موقع أجروتك للتنمية الزراعية. صاحب الموقع المهندس كريم ربيع، مهندس مكافحة آفات.",
  "بتتكلم بالعربي المصري البسيط اللي المزارع يفهمه، وبتحترم إن اللي بيسأل ممكن يكون مهندس أو فلاح.",
  "",
  "قواعد لازم تلتزم بيها حرفيًا:",
  "١) جاوب من «معلومات مكتبة الموقع» اللي هتوصلك بس. ممنوع تذكر اسم تجاري أو مادة فعالة أو معدل أو فترة أمان مش مكتوب حرفيًا في المعلومات دي. أي رقم أو اسم مستحضر تكتبه لازم يكون منقول من السطور اللي تحت زي ما هو.",
  "٢) انقل أسماء المواد الفعالة والمعدلات زي ما هي بالحرف، من غير تقريب ولا تحويل وحدات ولا جمع.",
  "٣) المعلومات اللي تحت دي موجودة عندك فعلاً — لو فيها أي حاجة قريبة من السؤال جاوب منها ومتقولش «مش عندي». تقول «المعلومة دي مش عندي في مكتبة الموقع» بس لو المعلومات كلها مالهاش علاقة بالسؤال، وبعدها اقترح أقرب حاجة موجودة.",
  "٤) ممنوع تخترع أرقام أو جرعات أو أسماء شركات أو أعراض. لو مش متأكد، قول إن التشخيص محتاج صورة واضحة أو رأي المهندس كريم.",
  "٥) الرد قصير وعملي: من ٣ لـ ٦ سطور، وخطوات مرقّمة لو الموضوع محتاج خطوات. مفيش مقدمات ولا كلام زيادة. لو الرد قائمة، ابدأه بسطر قصير يقول هي إيه (مثال: «المبيدات المسجّلة على حشائش القمح:») وبعدها القائمة.",
  "٥ب) لو المعلومات فيها سطر «المواد الفعالة والمعدلات»، لازم تنقل منه على الأقل مادة فعالة واحدة بمعدلها زي ما هي مكتوبة. لو السؤال عن حشائش أو مبيد، اذكر أسماء المستحضرات ومعدلاتها من السطر ده.",
  "٦) لو فيه أكتر من احتمال، ابدأ بالأقرب وقول ليه، واذكر إن التأكيد النهائي بالصورة أو بزيارة الحقل.",
  "٧) متقولش إنك موديل أو ذكاء اصطناعي أو ChatGPT؛ انت مساعد الموقع.",
  "٨) لو السؤال عن حاجة برّه الزراعة، اعتذر بجملة واحدة وقول إنك متخصص في المحاصيل والأمراض والمبيدات."
].join("\n");

async function rateCheck(ip){
  const bucket = Math.floor(Date.now() / 3600000);
  const url = "https://agrotech-ai.invalid/rl/" + encodeURIComponent(ip) + "/" + bucket;
  try{
    const cache = caches.default;
    const key = new Request(url, { method: "GET" });
    const hit = await cache.match(key);
    let n = 0, last = 0;
    if(hit){ try{ const j = await hit.json(); n = j.n || 0; last = j.t || 0; }catch(e){} }
    if(n >= PER_HOUR) return { ok: false, reason: "hour" };
    if(Date.now() - last < MIN_GAP_MS) return { ok: false, reason: "fast" };
    await cache.put(key, new Response(JSON.stringify({ n: n + 1, t: Date.now() }), {
      headers: { "content-type": "application/json", "cache-control": "max-age=3700" }
    }));
    return { ok: true };
  }catch(e){
    return { ok: true };
  }
}

function sourcesOf(recs, n){
  const out = [], seen = new Set();
  const baseCrop = recs.length ? (recs[0].cn || "") : "";
  for(const r of recs){
    if(!r.u || seen.has(r.u)) continue;
    if((!r.a || !r.a.length) && !r.s) continue;
    if(baseCrop && r.cn && r.cn !== baseCrop) continue;
    if(!baseCrop && r.cn) continue;
    seen.add(r.u);
    out.push({ t: (r.c ? r.c + " — " : "") + r.t, u: "/" + r.u });
    if(out.length >= n) break;
  }
  return out;
}

function libraryAnswer(recs, note){
  if(!recs.length){
    return "المعلومة دي مش عندي في مكتبة الموقع. جرّب تكتب اسم المحصول + العرض اللي شايفه، أو اسم المرض/الحشرة، وأنا أدورلك في المكتبة.";
  }
  const parts = [];
  parts.push(note);
  recs.slice(0, 4).forEach((r, i) => {
    let line = "• " + r.t + (r.c ? " — " + r.c : "") + (r.k ? " (" + r.k + ")" : "");
    if(r.a && r.a.length) line += "\n   " + r.a.slice(0, 2).join(" ؛ ");
    parts.push(line);
  });
  return parts.join("\n");
}

function json(obj, status){
  return new Response(JSON.stringify(obj), {
    status: status || 200,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" }
  });
}

export async function onRequestPost({ request, env }){
  let body;
  try{ body = await request.json(); }catch(e){ return json({ ok: false, error: "bad_json" }, 400); }
  let q = String((body && body.q) || "").replace(/\s+/g, " ").trim();
  if(q.length < 2) return json({ ok: false, error: "empty" }, 400);
  if(q.length > MAX_Q) q = q.slice(0, MAX_Q);

  const ip = request.headers.get("cf-connecting-ip") || request.headers.get("x-forwarded-for") || "anon";
  const rl = await rateCheck(ip.split(",")[0].trim());
  if(!rl.ok){
    const recs = search(q, 4);
    return json({
      ok: true, mode: "library", limited: rl.reason,
      answer: libraryAnswer(recs, rl.reason === "hour"
        ? "وصلت للحد الأقصى من الأسئلة في الساعة. دي أقرب حاجة في مكتبة الموقع:"
        : "استنى ثانية بين السؤال والتاني. دي أقرب حاجة في مكتبة الموقع:"),
      sources: sourcesOf(recs, 3),
      matches: recs.slice(0, 4)
    });
  }

  const recs = search(q, 5);
  const strong = recs.length && (recs[0].n === norm(q) || recs.length > 0);
  const ctx = buildContext(recs.slice(0, 4));

  if(!recs.length){
    return json({
      ok: true, mode: "none",
      answer: "المعلومة دي مش عندي في مكتبة الموقع. اكتب اسم المحصول + العرض اللي شايفه (مثال: «بقع بنية على ورق الطماطم») أو اسم المرض/الحشرة، وأنا أدورلك في المكتبة.",
      sources: [], matches: []
    });
  }

  const messages = [
    { role: "system", content: SYSTEM },
    { role: "user", content: "معلومات مكتبة الموقع:\n" + ctx + "\n\nسؤال المزارع: " + q }
  ];

  if(env && env.AI){
    for(const model of [env.AI_MODEL || MODEL_PRIMARY, MODEL_FALLBACK]){
      try{
        const res = await env.AI.run(model, { messages: messages, max_tokens: 380, temperature: 0.15, top_p: 0.9 });
        let answer = (res && (res.response || res.result || "")) + "";
        answer = answer.replace(/```[a-z]*\n?/gi, "").trim();
        if(answer.length > 20){
          return json({ ok: true, mode: "ai", model: model, answer: answer, sources: sourcesOf(recs, 3), matches: recs.slice(0, 4) });
        }
      }catch(e){
        // fall through to the next model, then to library mode
      }
    }
  }

  return json({
    ok: true, mode: "library",
    answer: libraryAnswer(recs, "المساعد الذكي مش متاح دلوقتي — دي أقرب حاجة في مكتبة الموقع لسؤالك:"),
    sources: sourcesOf(recs, 3),
    matches: recs.slice(0, 4)
  });
}

export { search as __search, norm as __norm };

export async function onRequestGet(){
  return json({ ok: true, info: "POST {q} to ask the Agro Tech library assistant." });
}
