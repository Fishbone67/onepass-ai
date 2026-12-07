#!/usr/bin/env python3
"""Apply v19 model-sync edits to all app locale pages."""
import os, re, sys, glob

APP = os.path.join(os.path.dirname(__file__), '..', 'app')

OLD_ICONOF = "function iconOf(id){const p=id.split('/')[0];return VICON[p]?ICON+VICON[p]+'.svg':null}"
NEW_ICONOF = "function iconOf(id){const p=id.split('/')[0].replace(/^~/,'');const v=VICON[p]||(window.MODEL_ICONS||{})[p];return v?ICON+v+'.svg':null}"
OLD_VENDOROF = "function vendorOf(id){const p=id.split('/')[0];return VENDOR[p]||p.charAt(0).toUpperCase()+p.slice(1)}"
NEW_VENDOROF = "function vendorOf(id){const p=id.split('/')[0].replace(/^~/,'');return (window.MODEL_VENDORS&&window.MODEL_VENDORS[p])||VENDOR[p]||p.charAt(0).toUpperCase()+p.slice(1)}"
OLD_VICON_SEG = "meta:'meta-color'"
NEW_VICON_SEG = "meta:'meta-color','meta-llama':'meta-color','rekaai':'reka'"
OLD_DISPN = "function dispN(){return models.length>=380?'380+':''+models.length}"
NEW_DISPN = "function dispN(){var n=models.length;return n>=100?(Math.floor(n/10)*10)+'+':''+n}"
OLD_BATCH = "    models=models.filter(m=>m.id.indexOf(':batch')<0);\n"
OLD_MODELINFO_SIG = "function modelInfo(m){"
NEW_SCRIPT_TAG = '<script src="assets/model-info.js"></script>\n<script>\nwindow.LIC_I18N={'
OLD_SCRIPT_TAG = '<script>\nwindow.LIC_I18N={'

NEW_MODELINFO = (
"function modelInfo(m){var p=m.pricing||{};var MI=(window.MODEL_INFO||{})[m.id]||{};"
"var pp={prompt:p.prompt!=null?p.prompt:(MI.p?String(MI.p[0]/1e6):'0'),completion:p.completion!=null?p.completion:(MI.p?String(MI.p[1]/1e6):'0')};"
"var lang=window.LIC_LANG||'en';"
"var f=function(x){var v=parseFloat(x||'0')*1e6;return v===0?window.LIC_I18N.free:'$'+(v<0.01?v.toFixed(3):v.toFixed(2))+' '+window.LIC_I18N.perM};"
"var ctx=m.context_length?Math.round(m.context_length/1000)+'K':'\\u2014';"
"var cap=lang==='zh'?(MI.cz||MI.c):(MI.c||MI.cz);"
"if(!cap){var D=window.LDESC||{};var ld=D[m.id]||D[m.id.split('/')[0]+'/'];cap=ld||(lang==='en'?(m.description||'\\u2014'):(m.description||vendorOf(m.id)+' model.'))}"
"cap=String(cap).replace(/</g,'&lt;');"
"var TR=(window.MODEL_INFO_TIERS||{})[lang]||(window.MODEL_INFO_TIERS||{}).en||[];"
"var tier=TR[MI.t]!=null?TR[MI.t]:'';"
"var s='<b>'+m.name+'</b><br>'+escH(vendorOf(m.id));"
"if(cap)s+='<br>'+cap;"
"s+='<br>'+window.LIC_I18N.ctx+' '+ctx+' \\u00b7 '+window.LIC_I18N.price+' '+f(pp.prompt)+' \\u00b7 '+window.LIC_I18N.outp+' '+f(pp.completion);"
"if(tier)s+=' \\u00b7 '+tier;"
"if(p.input_cache_read!==undefined)s+=' \\u00b7 '+window.LIC_I18N.cache+': '+f(p.input_cache_read);"
"return s}"
)

def extract_fn(src, sig):
    i = src.index(sig)
    # find end: the closing of this function — match braces from sig
    depth = 0
    j = src.index('{', i)
    k = j
    while True:
        c = src[k]
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: break
        k += 1
    return src[i:k+1]

changed = []
for path in sorted(glob.glob(os.path.join(APP, '*.html'))):
    base = os.path.basename(path)
    if base in ('dashboard.html', 'admin.html'):
        continue
    src = open(path, encoding='utf-8').read()
    orig = src
    n = []

    # 1. script tag for model-info.js
    if 'assets/model-info.js' not in src:
        if OLD_SCRIPT_TAG in src:
            src = src.replace(OLD_SCRIPT_TAG, NEW_SCRIPT_TAG, 1)
            n.append('script-tag')
        else:
            print(f'{base}: WARN no main script anchor'); 

    # 2. VICON additions
    if "'meta-llama':'meta-color'" not in src:
        if OLD_VICON_SEG in src:
            src = src.replace(OLD_VICON_SEG, NEW_VICON_SEG, 1)
            n.append('vicon')
        else:
            print(f'{base}: WARN no VICON segment')

    # 3. iconOf
    if OLD_ICONOF in src:
        src = src.replace(OLD_ICONOF, NEW_ICONOF, 1); n.append('iconOf')

    # 4. vendorOf
    if OLD_VENDOROF in src:
        src = src.replace(OLD_VENDOROF, NEW_VENDOROF, 1); n.append('vendorOf')

    # 5. modelInfo replacement
    if OLD_MODELINFO_SIG in src and 'window.MODEL_INFO||{})[m.id]' not in src:
        old_fn = extract_fn(src, OLD_MODELINFO_SIG)
        src = src.replace(old_fn, NEW_MODELINFO, 1); n.append('modelInfo')

    # 6. dispN
    if OLD_DISPN in src:
        src = src.replace(OLD_DISPN, NEW_DISPN, 1); n.append('dispN')

    # 7. drop :batch filter in loadModels
    if OLD_BATCH in src:
        src = src.replace(OLD_BATCH, '', 1); n.append('batch-filter')

    # 8. 380+ -> 470+
    c = src.count('380+')
    if c:
        src = src.replace('380+', '470+'); n.append(f'380x{c}')

    # 9. OP_VER bump
    if "OP_VER='v20261205-8'" in src:
        src = src.replace("OP_VER='v20261205-8'", "OP_VER='v20261205-9'", 1); n.append('OP_VER')

    if src != orig:
        open(path, 'w', encoding='utf-8').write(src)
        changed.append((base, n))

for b, n in changed:
    print(b, n)
print('files changed:', len(changed))
