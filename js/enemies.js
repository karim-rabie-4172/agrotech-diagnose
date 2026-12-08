/* دليل الأعداء الطبيعية: كل سطر بمصدره. اللي مش ليه مصدر مقروء بيظهر «غير متوفر» */
(function(){
  var listEl=document.getElementById('en-list'); if(!listEl) return;
  var qEl=document.getElementById('en-q'), cntEl=document.getElementById('en-count');

  var BOOK='من الكتاب — الملحق الأول (ص ٣٥٣–٣٥٨)';

  var DATA=[
    {
      name:'أبو العيد (الدعسوقة)',
      latin:'',
      pest:'المنّ أساسًا، وكمان الحلم والحشرات الصغيرة وبيض الحشرات.',
      tag:'ext',
      book:BOOK,
      srcName:'Cornell University — Biological Control (Lady beetles)',
      srcUrl:'https://biocontrol.entomology.cornell.edu/predators/ladybeetles.php'
    },
    {
      name:'خنفساء الروداليا',
      latin:'Rodolia cardinalis',
      pest:'الحشرة القشرية الرخوة (Icerya purchasi). الكبار واليرقات الكبيرة بتتغذى على كل أطوار الحشرة، والصغار على البيض.',
      tag:'ext',
      book:BOOK,
      srcName:'Cornell University — Biological Control (Rodolia cardinalis)',
      srcUrl:'https://biocontrol.entomology.cornell.edu/predators/Rodolia.php'
    },
    {
      name:'خنفساء الكالوسوما',
      latin:'Calosoma chinense (النوع اللي في الدراسة)',
      pest:'دودة الحشد الخريفية (Spodoptera frugiperda): يرقات وعذارى وحشرات كاملة. الدراسة اتعملت على النوع ده من جنس الكالوسوما.',
      tag:'ext',
      book:BOOK,
      srcName:'Insects (MDPI) — ورقة محكّمة عن Calosoma chinense ودودة الحشد',
      srcUrl:'https://www.mdpi.com/2075-4450/16/5/437'
    },
    {
      name:'خنفساء السكمنس',
      latin:'Scymnus spp.',
      pest:'المنّ أساسًا، وكمان حلم العنكبوت والحشرات القشرية والذبابة البيضاء وبيض الحشرات.',
      tag:'ext',
      book:BOOK,
      srcName:'The Hebrew University of Jerusalem — Scymnus',
      srcUrl:'http://www.agri.huji.ac.il/mepests/enemy/Scymnus/'
    },
    {
      name:'إبرة العجوز (اليعسوب)',
      latin:'',
      pest:'البعوض وحشرات طايرة صغيرة. الحوريات المائية بتتغذى على يرقات البعوض.',
      tag:'ext',
      book:BOOK,
      srcName:'NC State Extension — Beneficial Predators (Dragonfly)',
      srcUrl:'https://entomology.ces.ncsu.edu/biological-control-information-center/beneficial-predators/dragonfly/'
    },
    {
      name:'أسد النمل',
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
    var html='<div class="en-card"><div class="en-top"><span class="en-name">'+esc(r.name)+'</span>'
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
