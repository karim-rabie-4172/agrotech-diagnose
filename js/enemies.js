/* دليل الأعداء الطبيعية: كل سطر بمصدره. اللي مش ليه مصدر مقروء بيظهر «غير متوفر» */
(function(){
  var listEl=document.getElementById('en-list'); if(!listEl) return;
  var qEl=document.getElementById('en-q'), cntEl=document.getElementById('en-count');

  var BOOK='في بيانات الموقع — الملحق الأول (ص ٣٥٣–٣٥٨)';

  var DATA=[
    {
      name:'أبو العيد (الدعسوقة)',
      img:'images/enemies/ladybird.jpg',
      cred:'الصورة: James K. Lindsey — CC BY-SA 3.0 — ويكيميديا كومنز. النوع في الصورة: Coccinella septempunctata',
      credUrl:'https://commons.wikimedia.org/wiki/File:Coccinella.7-punctata.adult.jpg',
      latin:'',
      pest:'المنّ أساسًا، وكمان الحلم والحشرات الصغيرة وبيض الحشرات.',
      tag:'ext',
      book:BOOK,
      srcName:'Cornell University — Biological Control (Lady beetles)',
      srcUrl:'https://biocontrol.entomology.cornell.edu/predators/ladybeetles.php'
    },
    {
      name:'خنفساء الروداليا',
      img:'images/enemies/rodolia.jpg',
      cred:'الصورة: Gilles San Martin — CC BY-SA 4.0 — ويكيميديا كومنز. النوع في الصورة: Novius cardinalis (Rodolia cardinalis)',
      credUrl:'https://commons.wikimedia.org/wiki/File:Novius_cardinalis_384959276.jpg',
      latin:'Rodolia cardinalis',
      pest:'الحشرة القشرية الرخوة (Icerya purchasi). الكبار واليرقات الكبيرة بتتغذى على كل أطوار الحشرة، والصغار على البيض.',
      tag:'ext',
      book:BOOK,
      srcName:'Cornell University — Biological Control (Rodolia cardinalis)',
      srcUrl:'https://biocontrol.entomology.cornell.edu/predators/Rodolia.php'
    },
    {
      name:'خنفساء الكالوسوما',
      img:'images/enemies/calosoma.jpg',
      cred:'الصورة: Maurice Flesier — CC BY-SA 4.0 — ويكيميديا كومنز. النوع في الصورة: Calosoma sycophanta',
      credUrl:'https://commons.wikimedia.org/wiki/File:A_Calosoma_sycophanta_eating_Thaumetopoea_pityocampa.jpg',
      latin:'Calosoma chinense (النوع اللي في الدراسة)',
      pest:'دودة الحشد الخريفية (Spodoptera frugiperda): يرقات وعذارى وحشرات كاملة. الدراسة اتعملت على النوع ده من جنس الكالوسوما.',
      tag:'ext',
      book:BOOK,
      srcName:'Insects (MDPI) — ورقة محكّمة عن Calosoma chinense ودودة الحشد',
      srcUrl:'https://www.mdpi.com/2075-4450/16/5/437'
    },
    {
      name:'خنفساء السكمنس',
      img:'images/enemies/scymnus.jpg',
      cred:'الصورة: URSchmidt — CC BY-SA 4.0 — ويكيميديا كومنز. النوع في الصورة: Scymnus abietis',
      credUrl:'https://commons.wikimedia.org/wiki/File:Scymnus_abietis_(Paykull,_1798).png',
      latin:'Scymnus spp.',
      pest:'المنّ أساسًا، وكمان حلم العنكبوت والحشرات القشرية والذبابة البيضاء وبيض الحشرات.',
      tag:'ext',
      book:BOOK,
      srcName:'The Hebrew University of Jerusalem — Scymnus',
      srcUrl:'http://www.agri.huji.ac.il/mepests/enemy/Scymnus/'
    },
    {
      name:'إبرة العجوز (اليعسوب)',
      img:'images/enemies/dragonfly.jpg',
      cred:'الصورة: Ian Kirk from Broadstone, Dorset, UK — CC BY 2.0 — ويكيميديا كومنز. النوع في الصورة: Sympetrum striolatum',
      credUrl:'https://commons.wikimedia.org/wiki/File:A_Common_Darter_-_on_a_reasonable_perch_too!_(10224492064).jpg',
      latin:'',
      pest:'البعوض وحشرات طايرة صغيرة. الحوريات المائية بتتغذى على يرقات البعوض.',
      tag:'ext',
      book:BOOK,
      srcName:'NC State Extension — Beneficial Predators (Dragonfly)',
      srcUrl:'https://entomology.ces.ncsu.edu/biological-control-information-center/beneficial-predators/dragonfly/'
    },
    {
      name:'أسد النمل',
      img:'images/enemies/antlion.jpg',
      cred:'الصورة: yakovlev.alexey from Moscow, Russia — CC BY-SA 2.0 — ويكيميديا كومنز. النوع في الصورة: Myrmeleontidae',
      credUrl:'https://commons.wikimedia.org/wiki/File:Antlion_(Myrmeleontidae)_(6227484425).jpg',
      latin:'',
      pest:'',
      tag:'na',
      book:BOOK,
      srcName:'',
      srcUrl:''
    }
  ];

  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}) }
  function norm(s){
    return String(s||'').replace(/[\u064B-\u065F\u0670]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').toLowerCase().trim();
  }
  var TAG={ext:'مصدر خارجي مقروء', na:'غير متوفر', wait:'بانتظار تأكيد'};

  function card(r){
    var html='<div class="en-card">';
    if(r.img){
      html+='<div class="en-photo"><img src="'+esc(r.img)+'" alt="'+esc(r.name)+'" loading="lazy" decoding="async">'
        +'<span class="en-cred">'+esc(r.cred)+' — <a href="'+esc(r.credUrl)+'" target="_blank" rel="noopener">صفحة الصورة</a></span></div>';
    }
    html+='<div class="en-top"><span class="en-name">'+esc(r.name)+'</span>'
      +(r.latin?'<span class="en-latin">'+esc(r.latin)+'</span>':'')
      +'<span class="en-tag '+r.tag+'">'+TAG[r.tag]+'</span></div>';
    if(r.tag==='na'){
      html+='<p class="en-na">الآفة: غير متوفر — مفيش مصدر مقروء يحددها.</p>';
    } else {
      html+='<p class="en-pest"><b>الآفة اللي بيقاومها:</b> '+esc(r.pest)+'</p>';
    }
    if(r.srcUrl){
      html+='<p class="en-src">المصدر: <a href="'+esc(r.srcUrl)+'" target="_blank" rel="noopener">'+esc(r.srcName)+'</a></p>';
    }
    if(r.note) html+='<p class="en-src" style="color:#8a5a10;font-weight:800">'+esc(r.note)+'</p>';
    html+='<p class="en-bookline">'+esc(r.book)+'</p></div>';
    return html;
  }
  function render(){
    var q=norm(qEl.value);
    var rows=DATA.filter(function(r){
      if(!q) return true;
      return norm(r.name+' '+r.pest+' '+r.latin).indexOf(q)>-1;
    });
    listEl.innerHTML=rows.length?rows.map(card).join(''):'<p class="calc-out">مفيش عدو طبيعي بالاسم ده في الدليل.</p>';
    if(cntEl) cntEl.textContent=rows.length+' من '+DATA.length;
  }
  qEl.addEventListener('input',render);
  render();
})();
