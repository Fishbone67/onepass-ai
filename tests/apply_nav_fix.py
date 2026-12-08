# Apply the unified-entry nav fix (same as index.html) to all 9 language pages.
import re, sys

GUARD_OLD = "if(w!=='chat')w='chat';"
GUARD_NEW = "if(['chat','ecom','drama','studio','create'].indexOf(w)<0)w='chat';"

ICONS = {
    "ecom": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="{s}" height="{s}" aria-hidden="true"><circle cx="9" cy="21" r="1.6"/><circle cx="19" cy="21" r="1.6"/><path d="M2.5 3h2l2.6 12.4a2 2 0 0 0 2 1.6h8.7a2 2 0 0 0 2-1.6L21.5 7H6"/></svg>',
    "drama": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="{s}" height="{s}" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="3"/><path d="M7 4v16M17 4v16M2 9h5M2 15h5M17 9h5M17 15h5"/></svg>',
    "studio": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="{s}" height="{s}" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/><path d="M10 6.5h4a2 2 0 0 1 2 2V14"/></svg>',
    "create": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="{s}" height="{s}" aria-hidden="true"><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/></svg>',
}
ARIA = {"ecom": "E-commerce", "drama": "AI Short Drama", "studio": "AI Studio", "create": "Create"}

def buttons(cls, size):
    parts = []
    for w in ["ecom", "drama", "studio", "create"]:
        ic = ICONS[w].replace("{s}", str(size))
        parts.append(f'<button class="{cls}" data-ws="{w}" onclick="switchWS(\'{w}\')" aria-label="{ARIA[w]}">{ic}<span data-ws-i="ws_{w}"></span></button>')
    return "".join(parts)

RAIL_OLD = '<span data-ws-i="ws_chat"></span></button></aside>'
RAIL_NEW = '<span data-ws-i="ws_chat"></span></button>' + buttons("ws-rail-btn", 18) + '</aside>'
TAB_OLD = '<span data-ws-i="ws_chat"></span></button></div>'
TAB_NEW = '<span data-ws-i="ws_chat"></span></button>' + buttons("ws-tab", 15) + '</div>'
I18N_OLD = "function wsApplyI18n(){\n  var T=wsT();"
I18N_NEW = "function wsApplyI18n(){\n  var T=Object.assign({},wsT(),window.OPX_T||{});"

files = sys.argv[1:]
for f in files:
    src = open(f, encoding="utf-8").read()
    n_guard = src.count(GUARD_OLD)
    n_rail = src.count(RAIL_OLD)
    n_tab = src.count(TAB_OLD)
    n_i18n = src.count(I18N_OLD)
    if n_guard != 1 or n_rail != 1 or n_tab != 1:
        print(f"SKIP {f}: guard={n_guard} rail={n_rail} tab={n_tab} i18n={n_i18n} (structure mismatch)")
        continue
    src = src.replace(GUARD_OLD, GUARD_NEW)
    src = src.replace(RAIL_OLD, RAIL_NEW)
    src = src.replace(TAB_OLD, TAB_NEW)
    if n_i18n == 1:
        src = src.replace(I18N_OLD, I18N_NEW)
    open(f, "w", encoding="utf-8").write(src)
    print(f"OK   {f}: guard/rail/tab patched, i18n_merge={'yes' if n_i18n else 'NO-PATTERN'}")
