#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gallery.html: الصور متظهرش غير لما المستخدم يفتح قسم (زي المطلوب من كريم)."""
import io

p = 'gallery.html'
t = io.open(p, encoding='utf-8').read()

old1 = """  function render(){
    var q=document.getElementById('g-q').value.trim().toLowerCase();
    var out=CARDS.filter(function(c){
      if(cur!=='الكل' && c.crop!==cur) return false;
      if(!q) return true;
      return (c.name+' '+c.crop).toLowerCase().indexOf(q)>-1;
    });
    document.getElementById('g-count').textContent=out.length?('عدد الصور: '+out.length):'مفيش صور مطابقة';"""

new1 = """  function render(){
    var q=document.getElementById('g-q').value.trim().toLowerCase();
    var grid=document.getElementById('g-grid');
    if(!CURG && !q){ grid.innerHTML=''; document.getElementById('g-count').textContent='اختار القسم الأول (خضر / فاكهة / حقلية) عشان تشوف الصور، أو اكتب اسم المرض في البحث.'; return; }
    var scope=CURG?GROUPS[CURG].crops:null;
    var out=CARDS.filter(function(c){
      if(scope && scope.indexOf(c.crop)<0) return false;
      if(cur!=='الكل' && c.crop!==cur) return false;
      if(!q) return true;
      return (c.name+' '+c.crop).toLowerCase().indexOf(q)>-1;
    });
    document.getElementById('g-count').textContent=out.length?('عدد الصور: '+out.length):'مفيش صور مطابقة';"""

assert t.count(old1) == 1, 'render1 anchor'
t = t.replace(old1, new1, 1)

old2 = """  function render(){
    var out=ITEMS.filter(function(c){return cur==='الكل'||c.crop===cur});
    document.getElementById('pg-count').textContent='عدد الصور: '+out.length;"""

new2 = """  function render(){
    var grid=document.getElementById('pg-grid');
    if(!CURG){ grid.innerHTML=''; document.getElementById('pg-count').textContent='اختار القسم الأول عشان تشوف الصور.'; return; }
    var scope=GROUPS[CURG].crops;
    var out=ITEMS.filter(function(c){ return scope.indexOf(c.crop)>-1 && (cur==='الكل'||c.crop===cur) });
    document.getElementById('pg-count').textContent='عدد الصور: '+out.length;"""

assert t.count(old2) == 1, 'render2 anchor'
t = t.replace(old2, new2, 1)

io.open(p, 'w', encoding='utf-8').write(t)
print('patched both render functions')
