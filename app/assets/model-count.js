/* OnePass AI — dynamic model count (single source: OpenRouter live list)
   - Fetches https://openrouter.ai/api/v1/models (public, no key).
   - Caches count in localStorage for 6h; on failure shows last known count
     with a visible "updated at" note instead of silently stale data.
   - Updates every [data-op-count] element, #tCount, search placeholders,
     meta/JSON-LD descriptions, and replaces static "470+" text in content. */
(function () {
  'use strict';
  var KEY = 'op_model_count_v1';
  var TTL = 6 * 60 * 60 * 1000; /* 6 hours */
  var STATIC = /470\s*\+/g;

  function num(n) { return n > 470 ? n + '+' : String(n); }

  function cached() {
    try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { return null; }
  }

  function noteEl(ts) {
    var el = document.getElementById('op-count-note');
    if (!el) {
      el = document.createElement('span');
      el.id = 'op-count-note';
      el.style.cssText = 'font-size:11px;color:var(--gray,#8b96ad);display:inline-block';
      var anchor = document.getElementById('tCount');
      if (anchor && anchor.parentNode) anchor.parentNode.appendChild(el);
      else document.body.appendChild(el);
    }
    var d = new Date(ts || Date.now());
    var pad = function (x) { return (x < 10 ? '0' : '') + x; };
    el.textContent = '\u00b7 ' + d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()) + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes());
    return el;
  }

  function apply(n, ts, isFallback) {
    if (!n) return;
    window.OP_MODEL_COUNT = n;
    window.OP_MODEL_COUNT_TS = ts || Date.now();
    var rep = num(n);
    /* 1. explicit markers */
    try {
      document.querySelectorAll('[data-op-count]').forEach(function (el) { el.textContent = rep; });
    } catch (e) {}
    /* 2. hero badge */
    try {
      var tc = document.getElementById('tCount');
      if (tc) tc.textContent = rep;
    } catch (e) {}
    /* 3. text nodes in visible content */
    try {
      document.querySelectorAll('main, header, footer, section, nav').forEach(function (root) {
        var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
        var nodes = [], m;
        while ((m = w.nextNode())) nodes.push(m);
        nodes.forEach(function (node) {
          var t = node.textContent;
          if (t && STATIC.test(t)) {
            STATIC.lastIndex = 0;
            node.textContent = t.replace(STATIC, rep);
          }
          STATIC.lastIndex = 0;
        });
      });
    } catch (e) {}
    /* 4. search placeholders */
    try {
      document.querySelectorAll('input#msearch, input#pmSearch').forEach(function (i) {
        if (i.placeholder && STATIC.test(i.placeholder)) { STATIC.lastIndex = 0; i.placeholder = i.placeholder.replace(STATIC, rep); }
        else if (i.placeholder && /470/.test(i.placeholder)) i.placeholder = i.placeholder.replace(/470/, rep);
        STATIC.lastIndex = 0;
      });
    } catch (e) {}
    /* 5. meta + JSON-LD (best effort for JS-aware crawlers) */
    try {
      document.querySelectorAll('meta[name="description"],meta[property="og:description"]').forEach(function (mEl) {
        if (STATIC.test(mEl.content)) { STATIC.lastIndex = 0; mEl.content = mEl.content.replace(STATIC, rep); }
        STATIC.lastIndex = 0;
      });
      document.querySelectorAll('script[type="application/ld+json"]').forEach(function (s) {
        if (STATIC.test(s.textContent)) { STATIC.lastIndex = 0; s.textContent = s.textContent.replace(STATIC, rep); }
        STATIC.lastIndex = 0;
      });
    } catch (e) {}
    /* 6. fallback note: show data age when serving cached data */
    try {
      if (isFallback) noteEl(ts);
      else { var old = document.getElementById('op-count-note'); if (old) old.textContent = ''; }
    } catch (e) {}
  }

  function fetchList() {
    if (window.OP_MODEL_FETCHED) return;
    window.OP_MODEL_FETCHED = true;
    var ctrl = typeof AbortController !== 'undefined' ? new AbortController() : null;
    var opts = ctrl ? { signal: ctrl.signal } : {};
    if (ctrl) setTimeout(function () { try { ctrl.abort(); } catch (e) {} }, 10000);
    fetch('https://openrouter.ai/api/v1/models', opts)
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (j) {
        var n = j && j.data ? j.data.length : 0;
        if (!n) throw new Error('empty');
        try { localStorage.setItem(KEY, JSON.stringify({ n: n, ts: Date.now() })); } catch (e) {}
        apply(n, Date.now(), false);
      })
      .catch(function () {
        var c = cached();
        if (c && c.n) apply(c.n, c.ts, true); /* stale-but-honest: keep count + show updated-at */
      });
  }

  function boot() {
    var c = cached();
    if (c && c.n) {
      apply(c.n, c.ts, Date.now() - c.ts > TTL); /* serve cache instantly; mark stale if old */
      if (Date.now() - c.ts > TTL) fetchList();
    } else {
      fetchList();
    }
    /* late-rendered sections (comparison tables, i18n swaps) */
    setTimeout(function () {
      var n = window.OP_MODEL_COUNT;
      if (n) apply(n, window.OP_MODEL_COUNT_TS, false);
    }, 3000);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
