#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gallery.html: بعد اختيار محصول، الصفحة تنزل للصور عشان الرد يبان على الموبايل."""
import io

p = 'gallery.html'
t = io.open(p, encoding='utf-8').read()

old = """    document.getElementById('g-crops').addEventListener('click',function(e){
      var b=e.target.closest('.gal-chip'); if(!b) return;
      cur=b.getAttribute('data-c');
      Array.prototype.forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});
      setG(cur); render();
    });"""

new = """    document.getElementById('g-crops').addEventListener('click',function(e){
      var b=e.target.closest('.gal-chip'); if(!b) return;
      cur=b.getAttribute('data-c');
      Array.prototype.forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});
      setG(cur); render();
      var grid=document.getElementById('g-grid');
      if(grid){ var y=grid.getBoundingClientRect().top+window.pageYOffset-64; if(y>window.pageYOffset+8) window.scrollTo({top:y,behavior:'smooth'}); }
    });"""

assert t.count(old) == 1, 'crop click anchor'
t = t.replace(old, new, 1)

old2 = """    document.getElementById('pg-crops').addEventListener('click',function(e){
      var b=e.target.closest('.gal-chip'); if(!b) return;
      cur=b.getAttribute('data-c');
      Array.prototype.forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});
      setG(cur); render();
    });"""

new2 = """    document.getElementById('pg-crops').addEventListener('click',function(e){
      var b=e.target.closest('.gal-chip'); if(!b) return;
      cur=b.getAttribute('data-c');
      Array.prototype.forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});
      setG(cur); render();
      var grid=document.getElementById('pg-grid');
      if(grid){ var y=grid.getBoundingClientRect().top+window.pageYOffset-64; if(y>window.pageYOffset+8) window.scrollTo({top:y,behavior:'smooth'}); }
    });"""

assert t.count(old2) == 1, 'pg crop click anchor'
t = t.replace(old2, new2, 1)

io.open(p, 'w', encoding='utf-8').write(t)
print('gallery: scroll-to-grid after crop tap')
