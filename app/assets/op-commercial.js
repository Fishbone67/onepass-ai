/* ============================================================
   OnePass Commercial v1 — entitlement + wallet client
   ------------------------------------------------------------
   Server-first entitlement: paid() reads get_entitlement() from
   Supabase (license registry / active subscription / wallet).
   FAIL-CLOSED: until this session's get_entitlement() result is in,
   paid() returns false — localStorage is never trusted (the old
   'opc_lic' key and the entitlement cache were both forgeable from
   the console; task-book part 8: never trust the browser).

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

  function refresh() {
    if (_loading) return _loading;
    _loading = sbClient().then(function (c) {
      return c.rpc('get_entitlement');
    }).then(function (r) {
      if (r.error) throw r.error;
      _ent = r.data;
      return _ent;
    }).catch(function () {
      /* fail-closed: an unreachable server never grants entitlement */
      _ent = { license: false, subscription: null, balance: null };
      return _ent;
    }).finally(function () { _loading = null; });
    return _loading;
  }

  window.OPComm = {
    refresh: refresh,
    /* server-authoritative paid check — fail-closed. Returns false
       until this session's get_entitlement() result is available. */
    paid: function () {
      if (!_ent) { refresh(); return false; }
      return !!(_ent.license || (_ent.subscription && _ent.subscription.plan));
    },
    balance: function () {
      return (_ent && _ent.balance) || null;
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
    /* activate a Gumroad license through the license-verify Edge
       Function (server verifies the key; RLS blocks direct inserts) */
    activateLicense: function (licenseKey) {
      return sbClient().then(function (c) {
        return c.auth.getSession().then(function (s) {
          if (!s || !s.session) throw new Error('not-signed-in');
          return fetch('./functions/v1/license-verify', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              'Authorization': 'Bearer ' + s.session.access_token
            },
            body: JSON.stringify({ license_key: licenseKey })
          }).then(function (r) {
            return r.json().then(function (d) {
              if (!r.ok || !d.ok) throw new Error(d.reason || 'ACTIVATION_FAILED');
              return d;
            });
          });
        });
      }).then(function (d) {
        _ent = null; refresh(); return d;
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
