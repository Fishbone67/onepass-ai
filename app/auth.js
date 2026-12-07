/* ============================================================
   OnePass Auth v1 — pluggable sign-in adapters
   - Local demo mode (default): accounts & data stay in this browser
   - Supabase mode: paste project URL + anon key in auth-config.js
     -> email+password and magic link become real immediately;
        OAuth providers activate as soon as their keys are configured.
   Exposes window.OPAuth. Also injects the "Sign in / Dashboard"
   entry into the landing nav of every locale page.
   ============================================================ */
(function () {
  'use strict';
  var CFG = (window.OP_AUTH_CONFIG = window.OP_AUTH_CONFIG || {});
  var SB_OK = !!(CFG.supabase && CFG.supabase.url && CFG.supabase.anonKey);

  /* ---------- tiny utils ---------- */
  function lsGet(k, d) { try { var v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function uid() { return 'u_' + Date.now().toString(36) + Math.random().toString(36).slice(2, 8); }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function hash(s) {
    if (!(window.crypto && crypto.subtle)) return 'p:' + s;
    return crypto.subtle.digest('SHA-256', new TextEncoder().encode('op1:' + s)).then(function (b) {
      return Array.prototype.map.call(new Uint8Array(b), function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
    });
  }
  function toast(msg, bad) {
    var t = document.createElement('div');
    t.className = 'op-toast' + (bad ? ' op-toast-bad' : '');
    t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(function () { t.classList.add('on'); }, 10);
    setTimeout(function () { t.classList.remove('on'); setTimeout(function () { t.remove(); }, 400); }, 3400);
  }

  /* ---------- local demo backend ---------- */
  var Local = {
    users: function () { return lsGet('opd_users', []); },
    saveUsers: function (u) { lsSet('opd_users', u); },
    find: function (ident) {
      ident = String(ident || '').trim().toLowerCase();
      return this.users().filter(function (u) { return u.ident === ident; })[0] || null;
    },
    signUp: function (ident, pass, name) {
      var self = this;
      return hash(pass).then(function (h) {
        var users = self.users();
        if (users.some(function (u) { return u.ident === ident; })) throw new Error('exists');
        var u = { id: uid(), ident: ident, pass: h, name: name || ident.split('@')[0], created: Date.now() };
        users.push(u); self.saveUsers(users);
        return self.startSession(u);
      });
    },
    signIn: function (ident, pass) {
      var self = this;
      return hash(pass).then(function (h) {
        var u = self.find(ident);
        if (!u || u.pass !== h) throw new Error('badcred');
        return self.startSession(u);
      });
    },
    startSession: function (u) {
      var s = { id: u.id, ident: u.ident, name: u.name, token: 'demo-' + uid(), mode: 'demo', t: Date.now() };
      lsSet('opd_session', s);
      return s;
    },
    session: function () { return lsGet('opd_session', null); },
    signOut: function () { try { localStorage.removeItem('opd_session'); } catch (e) {} }
  };

  /* ---------- Supabase backend (lazy) ---------- */
  var sb = null, sbLoading = null;
  function loadSupabase() {
    if (sb) return Promise.resolve(sb);
    if (sbLoading) return sbLoading;
    sbLoading = new Promise(function (res, rej) {
      var s = document.createElement('script');
      s.src = 'https://unpkg.com/@supabase/supabase-js@2';
      s.onload = function () {
        try {
          sb = window.supabase.createClient(CFG.supabase.url, CFG.supabase.anonKey);
          res(sb);
        } catch (e) { rej(e); }
      };
      s.onerror = function () { rej(new Error('supabase-js failed to load')); };
      document.head.appendChild(s);
    });
    return sbLoading;
  }

  /* ---------- adapter registry ---------- */
  function svg(path, extra) {
    return '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"' + (extra || '') + '>' + path + '</svg>';
  }
  var ICONS = {
    google: '<svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><path fill="#4285F4" d="M23.5 12.27c0-.85-.08-1.66-.22-2.44H12v4.62h6.46a5.52 5.52 0 0 1-2.39 3.62v3h3.87c2.26-2.09 3.56-5.16 3.56-8.8z"/><path fill="#34A853" d="M12 24c3.24 0 5.96-1.08 7.94-2.93l-3.87-3c-1.08.72-2.45 1.15-4.07 1.15-3.13 0-5.78-2.11-6.73-4.96H1.29v3.1A12 12 0 0 0 12 24z"/><path fill="#FBBC05" d="M5.27 14.26A7.2 7.2 0 0 1 4.9 12c0-.78.13-1.55.37-2.26v-3.1H1.29a12 12 0 0 0 0 10.72l3.98-3.1z"/><path fill="#EA4335" d="M12 4.77c1.76 0 3.34.6 4.59 1.79l3.44-3.44C17.95 1.19 15.24 0 12 0A12 12 0 0 0 1.29 6.64l3.98 3.1C6.22 6.88 8.87 4.77 12 4.77z"/></svg>',
    apple: '<svg viewBox="0 0 24 24" width="17" height="17" fill="currentColor" aria-hidden="true"><path d="M16.7 12.7c0-2.4 2-3.6 2.1-3.6-1.1-1.7-2.9-1.9-3.5-1.9-1.5-.2-2.9.9-3.7.9-.8 0-1.9-.9-3.2-.8-1.6 0-3.1 1-4 2.4-1.7 3-.4 7.4 1.2 9.8.8 1.2 1.8 2.5 3.1 2.4 1.2 0 1.7-.8 3.2-.8s1.9.8 3.2.8c1.3 0 2.2-1.2 3-2.4.9-1.4 1.3-2.7 1.3-2.8-.1 0-2.7-1-2.7-4zM14.4 5.2c.7-.8 1.1-1.9 1-3.1-1 0-2.2.7-2.9 1.5-.6.7-1.2 1.9-1 3 1.1.1 2.2-.6 2.9-1.4z"/></svg>',
    github: '<svg viewBox="0 0 24 24" width="17" height="17" fill="currentColor" aria-hidden="true"><path d="M12 .5A11.5 11.5 0 0 0 .5 12a11.5 11.5 0 0 0 7.86 10.92c.58.1.79-.25.79-.56v-2c-3.2.7-3.87-1.36-3.87-1.36-.53-1.33-1.28-1.69-1.28-1.69-1.05-.71.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.76 2.7 1.25 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.23-1.28-5.23-5.68 0-1.26.45-2.28 1.19-3.09-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11 11 0 0 1 5.8 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.83 1.19 3.09 0 4.41-2.69 5.38-5.25 5.67.41.36.78 1.05.78 2.12v3.14c0 .31.2.67.8.56A11.5 11.5 0 0 0 23.5 12 11.5 11.5 0 0 0 12 .5z"/></svg>',
    x: '<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M18.9 1.2h3.7l-8.1 9.3L24 22.8h-7.5l-5.9-7.7-6.7 7.7H.2l8.7-9.9L0 1.2h7.7l5.3 7 6-7zm-1.3 19.4h2L6.6 3.3H4.4l13.2 17.3z"/></svg>',
    facebook: '<svg viewBox="0 0 24 24" width="17" height="17" fill="#1877F2" aria-hidden="true"><path d="M24 12a12 12 0 1 0-13.9 11.9v-8.4h-3V12h3V9.4c0-3 1.8-4.7 4.5-4.7 1.3 0 2.7.2 2.7.2v3h-1.5c-1.5 0-2 .9-2 1.9V12h3.4l-.5 3.5h-2.9v8.4A12 12 0 0 0 24 12z"/></svg>',
    whatsapp: '<svg viewBox="0 0 24 24" width="17" height="17" fill="#25D366" aria-hidden="true"><path d="M17.5 14.4c-.3-.2-1.8-.9-2-1-.3-.1-.5-.2-.7.1-.2.3-.8 1-.9 1.1-.2.2-.4.2-.6.1-.3-.2-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2-.2-.3 0-.5.1-.6l.5-.6c.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5 0-.2-.7-1.7-1-2.3-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.2.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.3-.7.3-1.3.2-1.4-.1-.2-.3-.3-.6-.4zM12 21.8a9.7 9.7 0 0 1-5-1.4l-.4-.2-3.6 1 1-3.5-.2-.4a9.7 9.7 0 1 1 8.2 4.5zM12 0A12 12 0 0 0 1.7 18l-1.6 6 6.1-1.6A12 12 0 1 0 12 0z"/></svg>',
    wechat: '<svg viewBox="0 0 24 24" width="17" height="17" fill="#07C160" aria-hidden="true"><path d="M8.7 2C4.5 2 1 4.9 1 8.5c0 2 1.1 3.8 2.9 5l-.7 2.2 2.5-1.3c.7.2 1.4.4 2.2.4h.4a5.6 5.6 0 0 1-.2-1.5c0-3.4 3.3-6.2 7.3-6.2h.4C15 4.3 12.2 2 8.7 2zM6.3 7.1a.9.9 0 1 1 0-1.8.9.9 0 0 1 0 1.8zm4.9 0a.9.9 0 1 1 0-1.8.9.9 0 0 1 0 1.8zM23 13.4c0-3-3-5.5-6.6-5.5s-6.6 2.5-6.6 5.5 3 5.5 6.6 5.5c.7 0 1.4-.1 2-.3l2.2 1.1-.6-1.9A5.4 5.4 0 0 0 23 13.4zm-8.8-1.1a.8.8 0 1 1 0-1.6.8.8 0 0 1 0 1.6zm4.4 0a.8.8 0 1 1 0-1.6.8.8 0 0 1 0 1.6z"/></svg>',
    telegram: '<svg viewBox="0 0 24 24" width="17" height="17" fill="#26A5E4" aria-hidden="true"><path d="M12 0a12 12 0 1 0 0 24 12 12 0 0 0 0-24zm5.6 8.2-1.9 9c-.1.6-.5.8-1.1.5l-3-2.2-1.4 1.4c-.2.2-.3.3-.6.3l.2-3 5.5-5c.2-.2 0-.3-.4-.1L7.6 13.7l-3-.9c-.6-.2-.6-.6.2-.9L16.7 7c.6-.2 1.1.2.9 1.2z"/></svg>',
    mail: svg('<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m3.5 7 8.5 6 8.5-6"/>'),
    phone: svg('<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M10 18.5h4"/>'),
    key: svg('<circle cx="8" cy="15" r="4.5"/><path d="m11 12 9-9"/><path d="m17 4 3 3"/><path d="m14.5 6.5 3 3"/>')
  };

  /* All sign-in methods. `on` = real sign-in available right now. */
  var ADAPTERS = [
    { id: 'google',   name: 'Google',   icon: ICONS.google,   sbProvider: 'google',    on: function () { return SB_OK && !!(CFG.oauth && CFG.oauth.google); } },
    { id: 'apple',    name: 'Apple',    icon: ICONS.apple,    sbProvider: 'apple',     on: function () { return SB_OK && !!(CFG.oauth && CFG.oauth.apple); } },
    { id: 'email_password', name: 'Email + Password', icon: ICONS.mail, on: function () { return SB_OK; } },
    { id: 'email_magic',    name: 'Magic Link',       icon: ICONS.mail, on: function () { return SB_OK; } },
    { id: 'phone_sms',      name: 'Phone + SMS',      icon: ICONS.phone, on: function () { return SB_OK && !!(CFG.sms && CFG.sms.provider); } },
    { id: 'github',   name: 'GitHub',   icon: ICONS.github,   sbProvider: 'github',    on: function () { return SB_OK && !!(CFG.oauth && CFG.oauth.github); } },
    { id: 'x',        name: 'X (Twitter)', icon: ICONS.x,     sbProvider: 'twitter',   on: function () { return SB_OK && !!(CFG.oauth && CFG.oauth.twitter); } },
    { id: 'facebook', name: 'Facebook', icon: ICONS.facebook, sbProvider: 'facebook',  on: function () { return SB_OK && !!(CFG.oauth && CFG.oauth.facebook); } },
    { id: 'whatsapp', name: 'WhatsApp', icon: ICONS.whatsapp, custom: true,            on: function () { return false; } },
    { id: 'wechat',   name: 'WeChat',   icon: ICONS.wechat,   custom: true,            on: function () { return false; } },
    { id: 'telegram', name: 'Telegram', icon: ICONS.telegram, custom: true,            on: function () { return false; } }
  ];

  function adapter(id) { return ADAPTERS.filter(function (a) { return a.id === id; })[0] || null; }

  /* ---------- public API ---------- */
  var API = {
    mode: SB_OK ? 'supabase' : 'demo',
    supabaseReady: SB_OK,
    adapters: ADAPTERS,
    adapter: adapter,
    icons: ICONS,
    toast: toast,
    esc: esc,
    /* Public access to the shared Supabase client (resolves only in Supabase mode). */
    getClient: function () {
      if (!SB_OK) return Promise.reject(new Error('supabase-not-configured'));
      return loadSupabase();
    },

    /* session: {id, ident, name, mode} or null */
    getSession: function () {
      if (SB_OK) return loadSupabase().then(function (c) {
        return c.auth.getSession();
      }).then(function (r) {
        if (!r || !r.data || !r.data.session) return null;
        var u = r.data.session.user;
        return { id: u.id, ident: u.email || u.phone || u.id, name: (u.user_metadata && (u.user_metadata.full_name || u.user_metadata.name)) || (u.email || 'user').split('@')[0], mode: 'supabase' };
      }).catch(function () { return null; });
      return Promise.resolve(Local.session());
    },

    onChange: function (fn) {
      if (SB_OK && sb) { sb.auth.onAuthStateChange(function (e, s) { fn(s && s.user ? s.user : null); }); return; }
      window.addEventListener('opauth', function () { fn(Local.session()); });
    },

    signUpEmail: function (email, pass, name) {
      email = String(email || '').trim().toLowerCase();
      if (SB_OK) return loadSupabase().then(function (c) {
        return c.auth.signUp({ email: email, password: pass, options: { data: { full_name: name || '' } } });
      }).then(function (r) { if (r.error) throw r.error; return r; });
      return Local.signUp(email, pass, name);
    },
    signInEmail: function (email, pass) {
      email = String(email || '').trim().toLowerCase();
      if (SB_OK) return loadSupabase().then(function (c) { return c.auth.signInWithPassword({ email: email, password: pass }); })
        .then(function (r) { if (r.error) throw r.error; return r; });
      return Local.signIn(email, pass);
    },
    sendMagicLink: function (email) {
      email = String(email || '').trim().toLowerCase();
      if (SB_OK) return loadSupabase().then(function (c) {
        return c.auth.signInWithOtp({ email: email, options: { emailRedirectTo: location.origin + location.pathname } });
      }).then(function (r) { if (r.error) throw r.error; return r; });
      /* demo: sign in directly and tell the user */
      var u = Local.find(email);
      var p = u ? Promise.resolve(u) : Local.signUp(String(email).toLowerCase(), 'magic-' + uid(), email.split('@')[0]);
      return p.then(function () { return { demo: true }; });
    },
    sendOtp: function (phone) {
      if (SB_OK && CFG.sms && CFG.sms.provider) return loadSupabase().then(function (c) {
        return c.auth.signInWithOtp({ phone: phone });
      }).then(function (r) { if (r.error) throw r.error; return r; });
      return Promise.reject(new Error('not-configured'));
    },
    verifyOtp: function (phone, token) {
      if (SB_OK && CFG.sms && CFG.sms.provider) return loadSupabase().then(function (c) {
        return c.auth.verifyOtp({ phone: phone, token: token, type: 'sms' });
      }).then(function (r) { if (r.error) throw r.error; return r; });
      return Promise.reject(new Error('not-configured'));
    },
    signInOAuth: function (id) {
      var a = adapter(id);
      if (!a || !a.on()) return Promise.reject(new Error('not-configured'));
      return loadSupabase().then(function (c) {
        /* redirectTo = where the user's browser lands AFTER Supabase
           finishes the OAuth round-trip (the site page itself).
           The Supabase /auth/v1/callback URL is the provider-side
           redirect registered in the Google/GitHub console — these are
           two different things and must not be swapped. */
        return c.auth.signInWithOAuth({ provider: a.sbProvider, options: { redirectTo: location.origin + location.pathname } });
      }).then(function (r) { if (r.error) throw r.error; return r; });
    },
    signOut: function () {
      /* Supabase mode: always end the real Supabase session, even if
         supabase-js was never loaded in this tab (lazy loader). */
      if (SB_OK) return loadSupabase().then(function (c) { return c.auth.signOut(); })
        .catch(function () {}).then(function () {
          Local.signOut();
          try { window.dispatchEvent(new Event('opauth')); } catch (e) {}
        });
      Local.signOut();
      try { window.dispatchEvent(new Event('opauth')); } catch (e) {}
      return Promise.resolve();
    }
  };
  window.OPAuth = API;
  window.OPDemoLocal = Local;

  /* ---------- nav entry injection (landing pages) ---------- */
  var L10N = {
    en: ['Sign in', 'Dashboard'], zh: ['登录', '后台'], ja: ['ログイン', 'ダッシュボード'], ko: ['로그인', '대시보드'],
    de: ['Anmelden', 'Dashboard'], fr: ['Connexion', 'Tableau de bord'], es: ['Iniciar sesión', 'Panel'],
    pt: ['Entrar', 'Painel'], ru: ['Войти', 'Кабинет'], ar: ['تسجيل الدخول', 'لوحة التحكم']
  };
  var L10N_OUT = {
    en: 'Sign out', zh: '退出', ja: 'ログアウト', ko: '로그아웃',
    de: 'Abmelden', fr: 'Déconnexion', es: 'Salir', pt: 'Sair', ru: 'Выйти', ar: 'تسجيل الخروج'
  };
  function navLang() {
    var l = (document.documentElement.getAttribute('lang') || 'en').toLowerCase();
    if (l.indexOf('zh') === 0) return 'zh';
    var k = l.split('-')[0];
    return L10N[k] ? k : 'en';
  }
  function injectNav(sess) {
    if (!document.querySelector('.nav-right')) return;
    if (document.getElementById('opAuthLink')) return;
    /* Session comes from the caller (OPAuth.getSession): in Supabase mode
       that is the REAL Supabase session only — a stale Local demo session
       must never show a Dashboard entry. */
    if (!sess) return; /* signed-in users only: visitors keep a clean header */
    var lang = navLang(), pair = L10N[lang] || L10N.en;
    var a = document.createElement('a');
    a.id = 'opAuthLink';
    a.className = 'op-authlink op-authlink-in';
    a.href = 'dashboard.html';
    a.setAttribute('aria-label', pair[1]);
    a.innerHTML = '<span>' + esc(pair[1]) + '</span>';
    var anchor = document.querySelector('.nav-right .btn') || document.querySelector('.nav-right .lang-sw');
    if (anchor && anchor.parentNode) anchor.parentNode.insertBefore(a, anchor);
    else document.querySelector('.nav-right').appendChild(a);
    /* sign-out entry: same signed-in-only rule, placed next to Dashboard */
    var so = document.createElement('a');
    so.id = 'opSignOutLink';
    so.className = 'op-authlink';
    so.href = '#';
    so.setAttribute('aria-label', L10N_OUT[lang] || L10N_OUT.en);
    so.innerHTML = '<span>' + esc(L10N_OUT[lang] || L10N_OUT.en) + '</span>';
    so.onclick = function (e) {
      e.preventDefault();
      var done = function () { location.reload(); };
      try {
        var r = window.OPAuth && typeof window.OPAuth.signOut === 'function' ? window.OPAuth.signOut() : null;
        if (r && typeof r.then === 'function') r.then(done, done); else done();
      } catch (err) { done(); }
    };
    if (anchor && anchor.parentNode) anchor.parentNode.insertBefore(so, anchor);
    else document.querySelector('.nav-right').appendChild(so);
    var st = document.createElement('style');
    st.textContent = '.op-authlink{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--line);background:var(--soft);color:var(--ink);border-radius:12px;padding:9px 14px;font-size:13.5px;font-weight:600;text-decoration:none;white-space:nowrap}.op-authlink:hover{border-color:var(--purple);color:var(--purple)}.op-authlink svg{flex:0 0 auto}.op-authlink-in{border-color:var(--purple);color:var(--purple)}@media(max-width:420px){.op-authlink{padding:8px 10px;font-size:12px;gap:4px}.nav-right .lang-sw summary bdi{display:none}}';
    document.head.appendChild(st);
  }
  /* ---------- free / paid rule notice (landing pages only) ----------
     The premium-model count is NEVER hardcoded here: {N} is filled from
     the page's own live model stat (dispN / #mcount / #tCount / #pill),
     so it always matches whatever the landing page currently shows. */
  var FREE_NOTE = {
    en: ['Free models — sign up free and start using them.', 'Your daily free quota is provided by your own OpenRouter account.'],
    zh: ['免费模型 — 免费注册，注册即可使用。', '每日免费额度由你自己的 OpenRouter 账号提供。'],
    ja: ['無料モデル — 無料登録ですぐに使えます。', '1日の無料枠は、あなた自身の OpenRouter アカウントが提供します。'],
    ko: ['무료 모델 — 무료 가입 후 바로 사용하세요.', '일일 무료 한도는 자신의 OpenRouter 계정에서 제공됩니다.'],
    de: ['Kostenlose Modelle — gratis registrieren und sofort loslegen.', 'Das Tageskontingent stellt dein eigener OpenRouter-Account bereit.'],
    fr: ['Modèles gratuits — inscrivez-vous gratuitement et commencez.', 'Le quota quotidien est fourni par votre propre compte OpenRouter.'],
    es: ['Modelos gratis — regístrate gratis y empieza a usarlos.', 'El cupo diario lo proporciona tu propia cuenta de OpenRouter.'],
    pt: ['Modelos grátis — cadastre-se grátis e comece a usar.', 'A cota diária é fornecida pela sua própria conta OpenRouter.'],
    ru: ['Бесплатные модели — зарегистрируйтесь бесплатно и начните работу.', 'Дневная квота предоставляется вашим собственным аккаунтом OpenRouter.'],
    ar: ['نماذج مجانية — سجّل مجانًا وابدأ الاستخدام فورًا.', 'الحصة اليومية يوفرها حسابك الخاص في OpenRouter.']
  };
  function modelCount() {
    try { if (typeof window.dispN === 'function') { var n = window.dispN(); if (n) return String(n); } } catch (e) {}
    var ids = ['mcount', 'tCount', 'pill'];
    for (var i = 0; i < ids.length; i++) {
      var el = document.getElementById(ids[i]);
      if (el) { var m = (el.textContent || '').match(/\d+/); if (m) return m[0] + '+'; }
    }
    return '';
  }
  function injectFreeNote() {
    if (/dashboard\.html$/.test(location.pathname)) return;
    if (document.getElementById('opFreeNote')) return;
    var lang = navLang(), pair = FREE_NOTE[lang] || FREE_NOTE.en;
    var bar = document.createElement('div');
    bar.id = 'opFreeNote';
    bar.setAttribute('role', 'note');
    bar.innerHTML = '<span class="opfn-dot" aria-hidden="true"></span><p><b>' + esc(pair[0]) + '</b> ' + esc(pair[1].replace('{N}', '')) + ' <a href="dashboard.html">' + esc(L10N[lang] ? L10N[lang][0] : 'Sign in') + ' →</a></p>'
      + '<button class="opfn-x" aria-label="Dismiss">×</button>';
    /* fill the live model count as soon as the page's own stat is ready */
    var p = bar.querySelector('p');
    var tries = 0;
    var fillN = function () {
      if (!document.getElementById('opFreeNote')) return clearInterval(iv);
      var n = modelCount();
      if (n) {
        p.innerHTML = '<b>' + esc(pair[0]) + '</b> ' + esc(pair[1].replace('{N}', n + ' ')) + ' <a href="dashboard.html">' + esc(L10N[lang] ? L10N[lang][0] : 'Sign in') + ' →</a>';
        clearInterval(iv);
      } else if (++tries > 12) clearInterval(iv);
    };
    var iv = setInterval(fillN, 500);
    bar.querySelector('.opfn-x').onclick = function () {
      bar.classList.remove('on');
      setTimeout(function () { bar.remove(); }, 300);
      try { localStorage.setItem('opfreenote', '1'); } catch (e) {}
    };
    var host = document.querySelector('header.nav');
    if (host && host.parentNode) host.parentNode.insertBefore(bar, host.nextSibling);
    else document.body.insertBefore(bar, document.body.firstChild);
    requestAnimationFrame(function () { requestAnimationFrame(function () { bar.classList.add('on'); }); });
    var st = document.createElement('style');
    st.textContent = '#opFreeNote{display:flex;align-items:center;gap:10px;max-width:1060px;margin:10px auto 0;padding:9px 14px;border:1px solid rgba(139,92,246,.35);background:linear-gradient(90deg,rgba(139,92,246,.12),rgba(124,58,237,.05));border-radius:14px;font-size:13px;line-height:1.5;opacity:0;transform:translateY(-6px);transition:.4s}'
      + '#opFreeNote.on{opacity:1;transform:none}#opFreeNote p{flex:1;min-width:0;color:var(--ink);margin:0}#opFreeNote b{color:var(--purple)}#opFreeNote a{color:var(--purple);font-weight:700;white-space:nowrap}'
      + '.opfn-dot{width:8px;height:8px;border-radius:50%;background:var(--purple);flex:0 0 auto;box-shadow:0 0 0 4px rgba(124,58,237,.15)}'
      + '.opfn-x{border:none;background:none;color:var(--gray);font-size:17px;line-height:1;padding:2px 6px;flex:0 0 auto}'
      + '@media(max-width:560px){#opFreeNote{margin:8px 12px 0;font-size:12.5px;flex-wrap:wrap}#opFreeNote a{white-space:normal}}';
    document.head.appendChild(st);
  }
  /* injectNav restored (2026-12-06): signed-in users get a text-only
     "Dashboard" entry in the landing header; visitors still see no
     key/auth icon (user decision kept). */
  function maybeNav() {
    /* Single source of truth: OPAuth.getSession() returns the real
       Supabase session in Supabase mode, and the Local demo session
       only in demo mode. */
    if (window.OPAuth && typeof window.OPAuth.getSession === 'function') {
      window.OPAuth.getSession().then(function (s) { if (s) injectNav(s); }).catch(function () {});
    } else {
      try { injectNav(Local.session()); } catch (e) {}
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { maybeNav(); });
  else { maybeNav(); }
  /* Free-note banner is for visitors only: signed-in users never see it
     (user decision 2026-12-06: no login reminder after signing in). */
  function maybeFreeNote() {
    /* Same session source as maybeNav: real Supabase session in
       Supabase mode; Local demo session only in demo mode. */
    if (window.OPAuth && typeof window.OPAuth.getSession === 'function') {
      window.OPAuth.getSession().then(function (s) { if (!s) injectFreeNote(); })
        .catch(function () { injectFreeNote(); });
    } else { injectFreeNote(); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { maybeFreeNote(); });
  else { maybeFreeNote(); }
})();
