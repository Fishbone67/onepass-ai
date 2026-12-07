#!/usr/bin/env python3
# OnePass v20261207-63 patch: unify model counts (dual-label), auto-refresh models,
# SW network-first + cache bump, version params, bubble contrast reinforcement.
import re, io, os, sys

APP = os.path.dirname(os.path.abspath(__file__)) + '/app'
VER = 'v20261207-63'
PAGES = ['index.html','zh.html','ja.html','ko.html','de.html','fr.html','es.html','pt.html','ru.html','ar.html']

I18N = {
 'index.html': ("chat-ready", "in global catalog"),
 'zh.html':  ("个可即时聊天", "个全球目录"),
 'ja.html':  ("チャット対応", "グローバルカタログ"),
 'ko.html':  ("채팅 가능", "전체 카탈로그"),
 'de.html':  ("chat-fähig", "im Gesamtkatalog"),
 'fr.html':  ("compatibles chat", "catalogue global"),
 'es.html':  ("listos para chat", "catálogo global"),
 'pt.html':  ("prontos para chat", "catálogo global"),
 'ru.html':  ("для чата", "весь каталог"),
 'ar.html':  ("جاهزة للمحادثة", "في الكتالوج الكامل"),
}

NEW_LOAD = """async function loadModels(force){
  var cache=null;try{cache=JSON.parse(localStorage.getItem('op_models')||'null')}catch(e){}
  if(cache&&cache.d&&cache.d.length&&!models.length){models=cache.d;afterModels()}
  if(force||!cache||!cache.d||!cache.d.length||Date.now()-cache.t>600000){
    try{
      const r=await fetch(LIST,{cache:'no-store'});const j=await r.json();
      if(j&&j.data&&j.data.length){
        models=j.data;
        try{localStorage.setItem('op_models',JSON.stringify({t:Date.now(),d:models}))}catch(e){}
        window._opMdlTs=Date.now();
        afterModels();
      }
    }catch(e){
      if(!models.length){var bx=document.getElementById('mlist');if(bx)bx.innerHTML='<div class="empty">'+window.LIC_I18N.loaderr+'</div>'}
    }
  }
}
function afterModels(){
  if(models.length&&!models.some(m=>m.id===model)){model=DEFAULT_MODEL;localStorage.setItem('op_model',model);document.getElementById('curModel').textContent=mDispName(model);if(window.opxEstUpd)opxEstUpd();setMIcon();}
  if(!localStorage.getItem('op_model')&&models.length){var ff=models.find(m=>isFree(m)&&m.id.indexOf('deepseek/')===0)||models.find(m=>isFree(m));if(ff){model=ff.id;localStorage.setItem('op_model',model);document.getElementById('curModel').textContent=mDispName(model);if(window.opxEstUpd)opxEstUpd();setMIcon();}}
  fillStats();
}"""

def new_fillstats(chat_lbl, total_lbl):
    return ("function fillStats(){if(!models.length)return;var pv={};models.forEach(function(m){pv[m.id.split('/')[0]]=1});"
            "var chatN=chatEligible();var fr=0;models.forEach(function(m){if(isFree(m))fr++});var T=window.LIC_I18N;"
            "var s=document.getElementById('stats');if(s)s.innerHTML='<span><b>'+chatN+'</b> '+T.sm+'</span><span><b>'+Object.keys(pv).length+'</b> '+T.sp+'</span><span><b>'+fr+'</b> '+T.sf+'</span>';"
            "var tc=document.getElementById('tCount');if(tc)tc.textContent=String(window.OP_MODEL_COUNT||models.length);"
            "var mc=document.getElementById('mcount');if(mc)mc.textContent='('+chatN+' '+T.cat_chat+' · '+models.length+' '+T.cat_total+')';"
            "var pl=document.getElementById('pill');if(pl)pl.textContent=chatN+T.pill;"
            "var ms=document.getElementById('msearch');if(ms)ms.placeholder=T.srch+' '+chatN+'…';"
            "popModels();}\n"
            "function chatEligible(){var n=0;for(var i=0;i<models.length;i++){if(models[i].id.indexOf(':batch')<0)n++}return n}")

def patch_page(fn):
    path = os.path.join(APP, fn)
    with io.open(path, 'r', encoding='utf-8') as f:
        src = f.read()
    orig = src
    chat_lbl, total_lbl = I18N[fn]

    # 1. version bump
    src = src.replace("OP_VER='v20261207-62'", "OP_VER='" + VER + "'")

    # 2. SW registration with version param
    src = src.replace("navigator.serviceWorker.register('sw.js')",
                      "navigator.serviceWorker.register('sw.js?v=" + VER + "')")

    # 3. local script tags get version params
    src = src.replace('src="assets/model-info.js"', 'src="assets/model-info.js?v=' + VER + '"')
    src = src.replace('src="assets/model-desc-i18n.js"', 'src="assets/model-desc-i18n.js?v=' + VER + '"')
    src = src.replace('src="assets/model-count.js"', 'src="assets/model-count.js?v=' + VER + '"')
    src = src.replace('src="auth.js"', 'src="auth.js?v=' + VER + '"')
    src = src.replace('src="visitor-gate.js"', 'src="visitor-gate.js?v=' + VER + '"')

    # 4. replace loadModels with refresh-capable version
    m = re.search(r"async function loadModels\(\)\{[\s\S]*?\n\}\n", src)
    if not m:
        raise SystemExit(fn + ': loadModels not found')
    src = src[:m.start()] + NEW_LOAD + '\n' + src[m.end():]

    # 5. i18n keys for dual count labels (insert right before afterModels definition)
    assign = "Object.assign(window.LIC_I18N,{cat_chat:'" + chat_lbl + "',cat_total:'" + total_lbl + "'});\n"
    src = src.replace("function afterModels(){", assign + "function afterModels(){", 1)

    # 6. replace fillStats with dual-count version
    m = re.search(r"function fillStats\(\)\{.*?popModels\(\);\}\n", src)
    if not m:
        raise SystemExit(fn + ': fillStats not found')
    src = src[:m.start()] + new_fillstats(chat_lbl, total_lbl) + src[m.end():]

    # 7. in-app chat picker: exclude :batch models from the chat list
    src = src.replace("const pass=m=>(!fo||isFree(m))",
                      "const pass=m=>m.id.indexOf(':batch')<0&&(!fo||isFree(m))")

    # 8. homepage popular-models counter: dual label
    old_cnt = "var cnt=document.getElementById('pmCount');if(cnt)cnt.textContent=list.length+T.pill;"
    new_cnt = ("var cnt=document.getElementById('pmCount');if(cnt)cnt.textContent=list.length+' '+T.cat_chat+' · '+(window.OP_MODEL_COUNT||models.length)+' '+T.cat_total;")
    if old_cnt not in src:
        raise SystemExit(fn + ': pmCount line not found')
    src = src.replace(old_cnt, new_cnt)

    # 9. refresh models when page returns to foreground (throttled 5 min)
    old_vis = "document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible')checkVer()});"
    new_vis = ("document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible'){checkVer();"
               "if(Date.now()-(window._opMdlTs||0)>300000)loadModels(true)}});")
    if old_vis not in src:
        raise SystemExit(fn + ': visibilitychange line not found')
    src = src.replace(old_vis, new_vis)

    # 10. periodic refresh every 10 minutes after the initial load call
    src = src.replace("\nloadModels();\n", "\nloadModels();\nsetInterval(function(){loadModels(true)},600000);\n", 1)

    # 11. reinforce user-bubble contrast (both themes) right after existing rules
    anchor = ".msg.user .ma-btn:hover{background:rgba(255,255,255,.16);color:#fff}"
    extra = (anchor + "\n/* v63: enforce contrast regardless of theme rule order */\n"
             ".msg.user .msg-act .ma-btn,.msg.user .msg-meta{color:rgba(255,255,255,.92)}\n"
             ".msg.user .msg-act .ma-btn:hover{background:rgba(255,255,255,.2);color:#fff}\n"
             "html.dark .msg.user{background:#5b21b6;color:#fff}")
    if anchor in src and '.msg.user .msg-act .ma-btn' not in src:
        src = src.replace(anchor, extra, 1)

    if src == orig:
        print(fn + ': NO CHANGES')
    else:
        with io.open(path, 'w', encoding='utf-8') as f:
            f.write(src)
        print(fn + ': patched')

for fn in PAGES:
    patch_page(fn)
print('done')
