/* ============================================================
   OnePass Commercial v1 — entitlement + wallet client
   ------------------------------------------------------------
   Server-first entitlement: paid() reads get_entitlement() from
   Supabase (license registry / active subscription / wallet), with
   a short-TTL localStorage cache for paint speed. The old
   localStorage-only 'opc_lic' check is demoted to a fallback hint —
   the server is authoritative (task-book part 8: never trust the
   browser).

   Wallet: reserve/settle/release call the SECURITY DEFINER RPCs.
   A paid task can only start after wallet_reserve() succeeds —
   zero-advance rule enforced server-side; this client merely
   surfaces the errors.

   Payment: topup_confirm is service-role-only. The browser can
   create a PENDING order; until a payment webhook exists (BLOCKED:
   needs a backend endpoint), orders stay pending and no paid
   service unlocks. This is intentional.
   ============================================================ */
(function () {
  'use strict';
  var CACHE_KEY = 'op_ent_cache', TTL = 5 * 60 * 1000;
  var _ent = null, _loading = null;

  function sbReady() {
    return !!(window.OP_AUTH_CONFIG && window.OP_AUTH_CONFIG.supabase &&
      window.OP_AUTH_CONFIG.supabase.url && window.supabase && window.supabase.createClient);
  }
  function sbClient() {
    if (!sbReady()) return Promise.reject(new Error('no-supabase'));
    var C = window.OP_AUTH_CONFIG.supabase;
    return Promise.resolve(window.supabase.createClient(C.url, C.anonKey));
  }
  function cacheGet() {
    try {
      var c = JSON.parse(localStorage.getItem(CACHE_KEY) || 'null');
      if (c && Date.now() - c.t < TTL) return c.v;
    } catch (e) {}
    return null;
  }
  function cacheSet(v) {
    try { localStorage.setItem(CACHE_KEY, JSON.stringify({ t: Date.now(), v: v })); } catch (e) {}
  }

  function refresh() {
    if (_loading) return _loading;
    _loading = sbClient().then(function (c) {
      return c.rpc('get_entitlement');
    }).then(function (r) {
      if (r.error) throw r.error;
      _ent = r.data; cacheSet(r.data);
      return _ent;
    }).catch(function () {
      _ent = cacheGet() || { license: false, subscription: null, balance: null };
      return _ent;
    }).finally(function () { _loading = null; });
    return _loading;
  }

  window.OPComm = {
    refresh: refresh,
    /* server-authoritative paid check; falls back to cached entitlement,
       then to the legacy Gumroad localStorage key (hint only) */
    paid: function () {
      if (_ent) return !!(_ent.license || (_ent.subscription && _ent.subscription.plan));
      var c = cacheGet();
      if (c) return !!(c.license || (c.subscription && c.subscription.plan));
      try { return !!localStorage.getItem('opc_lic'); } catch (e) { return false; }
    },
    balance: function () {
      if (_ent && _ent.balance) return _ent.balance;
      var c = cacheGet();
      return (c && c.balance) || null;
    },
    /* ---- wallet RPCs (server enforces the zero-advance rule) ---- */
    reserve: function (clientRef, amountCents) {
      return sbClient().then(function (c) { return c.rpc('wallet_reserve', { p_client_ref: clientRef, p_amount_cents: amountCents }); });
    },
    settle: function (clientRef, costCents) {
      return sbClient().then(function (c) { return c.rpc('wallet_settle', { p_client_ref: clientRef, p_cost_cents: costCents }); });
    },
    release: function (clientRef) {
      return sbClient().then(function (c) { return c.rpc('wallet_release', { p_client_ref: clientRef }); });
    },
    /* create a PENDING topup order (never credits anything by itself) */
    createTopupOrder: function (orderNo, sku, amountCents) {
      return sbClient().then(function (c) {
        return c.from('topup_orders').insert({ order_no: orderNo, sku: sku, amount_cents: amountCents, status: 'pending' });
      });
    },
    /* register a Gumroad-verified license hash (server stores digest only) */
    registerLicense: function (keySha256Hex) {
      return sbClient().then(function (c) {
        return c.from('licenses').insert({ license_key_hash: keySha256Hex, status: 'verified' });
      });
    }
  };

  /* ---- pricing section renderer (injected after #pricing) ---- */
  function render() {
    var T = window.OP_COMM || {}; if (!T.h2) return;
    var host = document.getElementById('pricing-commercial');
    if (!host) return;
    var card = function (badge, price, title, note, cta) {
      return '<div class="price-card" style="flex:1;min-width:240px">' +
        '<span class="badge2">' + badge + '</span>' +
        '<div class="price-num" style="font-size:30px">' + price + '</div>' +
        '<div style="font-weight:700;margin:6px 0">' + title + '</div>' +
        '<p style="font-size:13px;opacity:.75;line-height:1.6">' + note + '</p>' +
        (cta || '') + '</div>';
    };
    host.innerHTML =
      '<div class="wrap"><div class="sec-head"><span class="tag">' + T.tag + '</span><h2>' + T.h2 + '</h2></div>' +
      '<div style="display:flex;gap:14px;flex-wrap:wrap;align-items:stretch">' +
      card(T.sub_m, T.sub_m_p, T.sub_m, T.sub_note, '') +
      card(T.sub_y, T.sub_y_p, T.sub_y, T.sub_note, '') +
      card(T.sub_t, T.sub_t_p, T.sub_t, T.sub_note, '') +
      '</div>' +
      '<div style="display:flex;gap:14px;flex-wrap:wrap;margin-top:14px;align-items:stretch">' +
      card(T.topup, '$5–$200', T.topup, T.topup_d, '') +
      card(T.peruse, '$0.05+', T.upscale + '<br>' + T.drama,
        '<span style="display:inline-block;padding:2px 8px;border-radius:999px;border:1px solid currentColor;font-size:11.5px">' + T.pending + '</span><br>' + T.byok, '') +
      '</div></div>';
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', render);
  else render();
  refresh();
})();
