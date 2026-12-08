/* shows formulation codes the right way round: SC%18.56 -> 18.56% SC (display only, data untouched) */
(function(){
  var RE=/\b(SC|EC|WG|SL|WP|SP|SG|OD|CS|FS|DP|GR|WS|TB|SE|ME|EW|ZC|ES|SC)%(\d+(?:[.,]\d+)?)/g;
  function fixText(node){
    var v=node.nodeValue;
    if(!v || v.indexOf('%')<0) return;
    var nv=v.replace(RE, function(m,code,num){ return '\u2066'+num+'% '+code+'\u2069'; });
    if(nv!==v) node.nodeValue=nv;
  }
  function walk(root){
    var it=document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false), n;
    while((n=it.nextNode())){ if(n.parentNode && !/^(SCRIPT|STYLE|TEXTAREA)$/.test(n.parentNode.nodeName)) fixText(n); }
  }
  function init(){
    walk(document.body);
    if(window.MutationObserver){
      new MutationObserver(function(muts){
        muts.forEach(function(m){
          for(var i=0;i<m.addedNodes.length;i++){
            var nd=m.addedNodes[i];
            if(nd.nodeType===1) walk(nd);
            else if(nd.nodeType===3) fixText(nd);
          }
        });
      }).observe(document.body,{childList:true,subtree:true});
    }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
