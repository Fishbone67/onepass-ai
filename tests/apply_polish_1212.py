# -*- coding: utf-8 -*-
"""polish-1212: apply boss feedback to all 20 landing pages.
1) big visible language bar  2) labeled theme pill  3) AI Model Hub card (11th)
4) galaxy hero + vendor marquee restored  5) pricing section + nav links
6) new verb-first card copy  7) free quota (3/tool, localStorage) + watermark
"""
import re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from polish1212_data import PAGES, LANG, CARDS, HUB, THEME, PRICE, QT, LANG_CHIPS

APP = os.path.join(os.path.dirname(__file__), "..", "app")

CSS = """<style id="polish1212Css">
/* ---- polish 1212 ---- */
.langbar{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;max-width:1160px;margin:20px auto 0;padding:0 24px}
.langbar a{font-size:12.5px;font-weight:700;padding:6px 13px;border-radius:99px;border:1px solid var(--line);background:var(--glass);color:var(--muted);text-decoration:none;transition:color .15s,border-color .15s}
.langbar a:hover{color:var(--ink);border-color:#a78bfa}
.langbar a.cur{background:linear-gradient(135deg,#8b5cf6,#3b82f6);color:#fff;border-color:transparent}
.theme-pill{display:inline-flex;align-items:center;gap:6px;background:#fff;border:1px solid var(--line);border-radius:99px;padding:7px 14px;font-size:13px;font-weight:700;color:var(--ink);cursor:pointer;line-height:1}
.theme-pill svg{width:15px;height:15px;flex-shrink:0}
html.dark .theme-pill{background:#1a1a24;border-color:#2a2a38;color:#e5e5ee}
.cc-hub{cursor:pointer;border:1.5px solid rgba(139,92,246,.55);background:linear-gradient(160deg,rgba(139,92,246,.10),rgba(59,130,246,.08));animation:hubGlow 2.6s ease-in-out infinite;font:inherit;color:inherit;text-align:start;width:100%}
@keyframes hubGlow{0%,100%{box-shadow:0 0 14px rgba(139,92,246,.18)}50%{box-shadow:0 0 30px rgba(139,92,246,.45)}}
.cc-hub .hub-ic{background:linear-gradient(135deg,#8b5cf6,#3b82f6);border:0}
.cc-hub .hub-ic svg{stroke:#fff;filter:drop-shadow(0 0 6px rgba(255,255,255,.85))}
#crGallery.op-wm .cr-item::after{content:var(--opwm,'Free trial');position:absolute;right:8px;bottom:8px;background:rgba(15,15,20,.62);color:#fff;font-size:11px;font-weight:700;padding:3px 8px;border-radius:6px;pointer-events:none;z-index:2}
</style>"""

def data_script(lg):
    dark, light = THEME[lg]
    ex, left, wm = QT[lg]
    tag, h2, badge, buy, refund, note, inc = PRICE[lg]
    ht, hd = HUB[lg]
    inc_js = ",".join('"%s"' % i.replace('"', '\\"') for i in inc)
    return ('<script id="polish1212Data">'
            'window.OP_TLBL={dark:"%s",light:"%s"};'
            'window.OP_QT_TXT={ex:"%s",left:"%s",wm:"%s"};'
            'window.OP_PRICE={tag:"%s",h2:"%s",badge:"%s",buy:"%s",refund:"%s",note:"%s",inc:[%s]};'
            'window.OP_HUB={t:"%s",d:"%s"};</script>'
            ) % (dark, light, ex, left, wm, tag, h2, badge, buy, refund, note, inc_js, ht, hd)

QUOTA_JS = """<script id="polish1212Quota">
(function(){
  var LIMIT=3;
  function paid(){try{return !!localStorage.getItem('opc_lic')}catch(e){return false}}
  function used(id){try{return parseInt(localStorage.getItem('op_q_'+id)||'0',10)||0}catch(e){return 0}}
  function left(id){return paid()?Infinity:Math.max(0,LIMIT-used(id))}
  function consume(id){if(paid())return;try{localStorage.setItem('op_q_'+id,String(used(id)+1))}catch(e){}}
  function gate(id){if(paid())return true;if(left(id)<=0){var t=window.OP_QT_TXT||{};try{alert(t.ex||'Free trial used up (3/3).')}catch(e){}try{openGate()}catch(e){}return false}return true}
  window.OP_QT={paid:paid,left:left,consume:consume,gate:gate,LIMIT:LIMIT};
})();
</script>"""

SUN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="15" height="15" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>'
MOON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="15" height="15" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>'

THEME_BTN_OLD = '<button class="icon-btn" id="themeBtn" onclick="toggleTheme()" aria-label="Theme" style="width:38px;height:38px"></button>'
THEME_BTN_NEW = '<button class="theme-pill" id="themeBtn" onclick="toggleTheme()" aria-label="Theme"></button>'

TOGGLE_OLD = "function toggleTheme(){var d=document.documentElement.classList.toggle('dark');try{localStorage.setItem('op_theme',d?'dark':'light')}catch(e){}var b=document.getElementById('themeBtn');if(b)b.innerHTML=d?\"<svg viewBox=\\\"0 0 24 24\\\" fill=\\\"none\\\" stroke=\\\"currentColor\\\" stroke-width=\\\"2\\\" stroke-linecap=\\\"round\\\" stroke-linejoin=\\\"round\\\" width=\\\"17\\\" height=\\\"17\\\" aria-hidden=\\\"true\\\"><circle cx=\\\"12\\\" cy=\\\"12\\\" r=\\\"4\\\"/><path d=\\\"M12 2v2\\\"/><path d=\\\"M12 20v2\\\"/><path d=\\\"m4.93 4.93 1.41 1.41\\\"/><path d=\\\"m17.66 17.66 1.41 1.41\\\"/><path d=\\\"M2 12h2\\\"/><path d=\\\"M20 12h2\\\"/><path d=\\\"m6.34 17.66-1.41 1.41\\\"/><path d=\\\"m19.07 4.93-1.41 1.41\\\"/></svg>\":\"<svg viewBox=\\\"0 0 24 24\\\" fill=\\\"none\\\" stroke=\\\"currentColor\\\" stroke-width=\\\"2\\\" stroke-linecap=\\\"round\\\" stroke-linejoin=\\\"round\\\" width=\\\"17\\\" height=\\\"17\\\" aria-hidden=\\\"true\\\"><path d=\\\"M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z\\\"/></svg>\"}"
INIT_OLD = "function initThemeBtn(){var b=document.getElementById('themeBtn');if(b)b.innerHTML=document.documentElement.classList.contains('dark')?\"<svg viewBox=\\\"0 0 24 24\\\" fill=\\\"none\\\" stroke=\\\"currentColor\\\" stroke-width=\\\"2\\\" stroke-linecap=\\\"round\\\" stroke-linejoin=\\\"round\\\" width=\\\"17\\\" height=\\\"17\\\" aria-hidden=\\\"true\\\"><circle cx=\\\"12\\\" cy=\\\"12\\\" r=\\\"4\\\"/><path d=\\\"M12 2v2\\\"/><path d=\\\"M12 20v2\\\"/><path d=\\\"m4.93 4.93 1.41 1.41\\\"/><path d=\\\"m17.66 17.66 1.41 1.41\\\"/><path d=\\\"M2 12h2\\\"/><path d=\\\"M20 12h2\\\"/><path d=\\\"m6.34 17.66-1.41 1.41\\\"/><path d=\\\"m19.07 4.93-1.41 1.41\\\"/></svg>\":\"<svg viewBox=\\\"0 0 24 24\\\" fill=\\\"none\\\" stroke=\\\"currentColor\\\" stroke-width=\\\"2\\\" stroke-linecap=\\\"round\\\" stroke-linejoin=\\\"round\\\" width=\\\"17\\\" height=\\\"17\\\" aria-hidden=\\\"true\\\"><path d=\\\"M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z\\\"/></svg>\"}"

TOGGLE_NEW = ("function toggleTheme(){var d=document.documentElement.classList.toggle('dark');"
              "try{localStorage.setItem('op_theme',d?'dark':'light')}catch(e){}"
              "var L=window.OP_TLBL||{dark:'Dark',light:'Light'};"
              "var b=document.getElementById('themeBtn');"
              "if(b)b.innerHTML=(d?'" + SUN + "':'" + MOON + "')+'<span>'+(d?L.dark:L.light)+'</span>'}")
INIT_NEW = ("function initThemeBtn(){var L=window.OP_TLBL||{dark:'Dark',light:'Light'};"
            "var d=document.documentElement.classList.contains('dark');"
            "var b=document.getElementById('themeBtn');"
            "if(b)b.innerHTML=(d?'" + SUN + "':'" + MOON + "')+'<span>'+(d?L.dark:L.light)+'</span>'}")

GALAXY_HERO = '<div class="galaxy-hero" aria-hidden="true"><div class="galaxy" id="galaxy"></div></div>'
MARQUEE = '<div class="marquee" aria-hidden="true"><div class="mq-track" id="mqTrack"></div></div>'
GALAXY_HIDDEN = '<div id="galaxy" style="display:none"></div>'

def hub_card(lg):
    t, d = HUB[lg]
    return ('<button class="ccard cc-hub" type="button" onclick="enterApp()" aria-label="%s">'
            '<span class="ic hub-ic"><svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M16.9 16.9l2.1 2.1M4.9 19.1l2.1-2.1M16.9 7.1l2.1-2.1"/></svg></span>'
            '<h3>%s</h3><p>%s</p><span class="badge ok">470+</span>'
            '<span class="go">Open hub <svg viewBox="0 0 24 24" fill="none" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>'
            '</button>') % (t, t, d)

def langbar_html(cur_page):
    items = []
    for href, name in LANG_CHIPS:
        cls = ' class="cur"' if href == cur_page else ''
        items.append('<a href="%s"%s>%s</a>' % (href, cls, name))
    return '<div class="langbar" aria-label="Languages">' + "".join(items) + "</div>"

def pricing_html(lg):
    tag, h2, badge, buy, refund, note, inc = PRICE[lg]
    incs = "".join('<li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" width="16" height="16"><path d="M20 6 9 17l-5-5"/></svg>%s</li>' % i for i in inc)
    return ('<section class="sect" id="pricing"><div class="wrap">'
            '<div class="sec-head"><span class="tag">%s</span><h2>%s</h2></div>'
            '<div class="price-card"><span class="badge2">%s</span><div class="price-num">$10</div>'
            '<ul class="inc">%s</ul>'
            '<a class="btn btn-primary" style="width:100%%" href="https://fyuvision.gumroad.com/l/ovygbq" target="_blank" rel="noopener noreferrer">%s</a>'
            '<a class="refund" href="../refund.html" target="_blank" rel="noopener">%s</a></div>'
            '<p class="price-note">%s</p></div></section>') % (tag, h2, badge, incs, buy, refund, note)

def apply_page(page):
    path = os.path.join(APP, page)
    with open(path, encoding="utf-8") as f:
        s = f.read()
    lg = LANG[page]
    log = []
    if "polish1212Css" in s:
        return ["SKIP (already patched)"]

    # 1) head: css + per-language data
    assert "</head>" in s
    s = s.replace("</head>", CSS + data_script(lg) + "</head>", 1)

    # 2) theme pill button
    assert THEME_BTN_OLD in s, page + " themeBtn"
    s = s.replace(THEME_BTN_OLD, THEME_BTN_NEW, 1)

    # 3) theme functions with labels
    assert TOGGLE_OLD in s and INIT_OLD in s, page + " theme fns"
    s = s.replace(TOGGLE_OLD, TOGGLE_NEW, 1).replace(INIT_OLD, INIT_NEW, 1)

    # 4) galaxy hero + remove hidden galaxy
    hero_re = re.compile(r'(<section class="hero">\s*<div class="wrap">)')
    m = hero_re.search(s)
    assert m, page + " hero"
    s = hero_re.sub(r'\1\n      ' + GALAXY_HERO, s, count=1)
    assert GALAXY_HIDDEN in s
    s = s.replace(GALAXY_HIDDEN, "", 1)

    # 5) marquee before centers
    assert '<section id="centers">' in s
    s = s.replace('<section id="centers">', MARQUEE + '\n\n  <section id="centers">', 1)

    # 6) card copy rewrite
    for href, texts in CARDS.items():
        pat = re.compile(r'(<a class="ccard" href="' + re.escape(href) + r'">.*?</a>)', re.S)
        m = pat.search(s)
        assert m, page + " card " + href
        block = m.group(1)
        newblock, n = re.subn(r'<p>.*?</p>', '<p>' + texts[lg] + '</p>', block, count=1, flags=re.S)
        assert n == 1, page + " p " + href
        s = s.replace(block, newblock, 1)

    # 7) AI hub card after free card
    free_pat = re.compile(r'(<a class="ccard" href="index\.html\?ws=free">.*?</a>)', re.S)
    m = free_pat.search(s)
    assert m, page + " free card"
    s = s.replace(m.group(1), m.group(1) + "\n        " + hub_card(lg), 1)

    # 8) langbar after <main>
    assert "<main>" in s
    s = s.replace("<main>", "<main>\n  " + langbar_html(page), 1)

    # 9) pricing before </main>
    assert "</main>" in s
    s = s.replace("</main>", pricing_html(lg) + "\n</main>", 1)

    # 10) nav pricing link (desktop + mobile)
    navcta = '<a class="nav-cta" onclick="enterApp()">'
    assert navcta in s
    s = s.replace(navcta, '<a href="#pricing">' + PRICE[lg][0] + '</a>\n      ' + navcta, 1)
    mob_anchor = '<a href="./" onclick="document.getElementById(\'mobnav\').classList.remove(\'open\')">'
    if mob_anchor in s:
        s = s.replace(mob_anchor, '<a href="#pricing" onclick="document.getElementById(\'mobnav\').classList.remove(\'open\')">' + PRICE[lg][0] + '</a>\n    ' + mob_anchor, 1)

    # 11) quota script before </body>
    assert "</body>" in s
    s = s.replace("</body>", QUOTA_JS + "\n</body>", 1)

    # 12) hooks: wsRun
    ws_lic = "if(!localStorage.getItem('opc_lic')){var mm=models.find(function(x){return x.id===model});if(!isFree(mm)){openGate();return}}\n  var p=document.getElementById('trInput').value.trim();"
    assert ws_lic in s, page + " wsRun lic"
    s = s.replace(ws_lic,
        "if(!localStorage.getItem('opc_lic')){var mm=models.find(function(x){return x.id===model});if(!isFree(mm)){openGate();return}}\n"
        "  if(window.OP_QT&&!OP_QT.gate('ws_'+((WS_TOOL&&WS_TOOL.id)||'x')))return;\n"
        "  var p=document.getElementById('trInput').value.trim();", 1)
    ws_done = "wsSetStatus('ok',T.tool_done);"
    assert ws_done in s, page + " wsRun done"
    s = s.replace(ws_done,
        "if(window.OP_QT&&!OP_QT.paid()){var _qid='ws_'+((WS_TOOL&&WS_TOOL.id)||'x');OP_QT.consume(_qid);"
        "out.textContent+='\\n\\n— '+(OP_QT_TXT.wm||'Free trial')+' —';"
        "wsSetStatus('ok',(OP_QT_TXT.left||'').replace('{n}',OP_QT.left(_qid)))}\n"
        "    " + ws_done, 1)

    # hooks: atRun
    at_lic = "if(!localStorage.getItem('opc_lic')){var mm=models.find(function(x){return x.id===model});if(!isFree(mm)){openGate();return}}\n  var items=document.getElementById('atItems').value"
    assert at_lic in s, page + " atRun lic"
    s = s.replace(at_lic,
        "if(!localStorage.getItem('opc_lic')){var mm=models.find(function(x){return x.id===model});if(!isFree(mm)){openGate();return}}\n"
        "  if(window.OP_QT&&!OP_QT.gate('auto_batch'))return;\n"
        "  var items=document.getElementById('atItems').value", 1)
    at_done = "else atSetStatus('ok',(T.at_done||'Done.').replace('{d}',doneN).replace('{t}',items.length));"
    assert at_done in s, page + " atRun done"
    s = s.replace(at_done, at_done + "\n  if(window.OP_QT&&!OP_QT.paid()&&doneN>0){OP_QT.consume('auto_batch');"
        "out.textContent+='\\n— '+(OP_QT_TXT.wm||'Free trial')+' —';"
        "if(!AT_STOP)atSetStatus('ok',(OP_QT_TXT.left||'').replace('{n}',OP_QT.left('auto_batch')))}", 1)

    # hooks: crGen
    cr_key = "if(!key){st.textContent=T.cr_needkey;st.className='cr-status err';return}"
    assert cr_key in s, page + " crGen key"
    s = s.replace(cr_key, cr_key + "if(window.OP_QT&&!OP_QT.gate('create_img'))return", 1)
    cr_ok = "st.textContent=T.cr_saved;st.className='cr-status ok';"
    assert cr_ok in s, page + " crGen ok"
    s = s.replace(cr_ok,
        "if(window.OP_QT&&!OP_QT.paid()){OP_QT.consume('create_img');"
        "st.textContent=(OP_QT_TXT.left||'').replace('{n}',OP_QT.left('create_img'));st.className='cr-status ok';"
        "var _gal=document.getElementById('crGallery');if(_gal){_gal.classList.add('op-wm');_gal.style.setProperty('--opwm','\"'+(OP_QT_TXT.wm||'Free trial')+'\"')}}"
        "else{" + cr_ok + "}", 1)

    # hooks: flowRun
    fl_key = "if(!key){if(window.openSettings)openSettings();return}"
    assert fl_key in s, page + " flowRun key"
    s = s.replace(fl_key, fl_key + "\n  if(window.OP_QT&&!OP_QT.gate('studio_flow'))return", 1)
    fl_done = "document.getElementById('flowTotal').textContent=t('flow_total')+': '+fmtC(total.c)+' · '+(total.s/1000).toFixed(1)+'s · '+t('flow_done');"
    assert fl_done in s, page + " flowRun done"
    s = s.replace(fl_done, fl_done + "\n    if(window.OP_QT&&!OP_QT.paid()&&total.c>0){OP_QT.consume('studio_flow');"
        "var _fte=document.getElementById('flowTotal');if(_fte)_fte.textContent+=' · '+(OP_QT_TXT.wm||'Free trial')}", 1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    return ["OK"]

def main():
    for p in PAGES:
        try:
            res = apply_page(p)
            print(p, res)
        except AssertionError as e:
            print(p, "FAIL:", e)
            sys.exit(1)

if __name__ == "__main__":
    main()
