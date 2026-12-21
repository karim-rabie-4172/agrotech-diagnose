css = """
/* القايمة متثبتة في سيكشن بخلفية صلبة — مش كروت عايمة فوق الصورة */
.cp-page .cp-directory{
  background:#0b2e22!important;
  margin-left:calc(50% - 50vw)!important;
  margin-right:calc(50% - 50vw)!important;
  padding:26px calc(50vw - 50% + 16px) 34px!important;
  border-top:1px solid rgba(255,255,255,.10);
  border-bottom:1px solid rgba(255,255,255,.10);
}
.cp-page .cp-directory-head h2{color:#ffffff!important;text-shadow:0 1px 3px rgba(0,0,0,.5)!important}
.cp-page .cp-list{gap:6px!important}
.cp-page .cp-row{
  background:#123a2b!important;
  border:1px solid rgba(255,255,255,.12)!important;
  -webkit-backdrop-filter:none!important;backdrop-filter:none!important;
  box-shadow:0 1px 0 rgba(0,0,0,.25)!important;
}
.cp-page .cp-row:hover{background:#17492f!important;border-color:rgba(255,255,255,.30)!important}
.cp-page .cp-row:active{background:#0e2f22!important;border-color:rgba(253,249,210,.60)!important;box-shadow:inset 0 2px 8px rgba(0,0,0,.45)!important}
.cp-page .cp-list .cp-row .cp-txt b{color:#ffffff!important}
.cp-page .cp-list .cp-row .cp-txt i{color:#cfe6d4!important}
.cp-page .cp-row .cp-thumb{border:1px solid rgba(255,255,255,.20)!important;background:#0b2e22!important}
.cp-page .cp-row .cp-go{background:rgba(255,255,255,.10)!important;border:1px solid rgba(255,255,255,.20)!important}
@media(max-width:560px){
  .cp-page .cp-directory{padding:20px calc(50vw - 50% + 12px) 26px!important}
  .cp-page .cp-list{gap:5px!important}
}
"""
open('crops-pro.css', 'a', encoding='utf-8').write(css)
print('ok')
