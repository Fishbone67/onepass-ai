/* ============================================================
   OnePass Visitor Gate v2 — final usage flow (user-approved)
   1) Not signed in: browsing & model intros only. Any usage
      action (send / pick model / run tool) opens a sign-up prompt.
   2) Signed in + own OpenRouter key: free models allowed. Free
      quotas/limits are set by the user's own OpenRouter account
      and the model provider — the platform imposes no daily cap
      of its own and never fronts any cost.
   3) Paid / premium models: $10 one-time license via Gumroad
      (existing licGate flow, untouched).
   Keys stay on the device; nothing here ever transmits them.
   ============================================================ */
(function () {
  'use strict';

  var L = {
    en: { reg_t: 'Create your free account', reg_d: 'Sign up free and add your own OpenRouter key to start. Free models come with a daily quota provided by your own OpenRouter account.', reg_go: 'Create free account', reg_in: 'Sign in', later: 'Later' },
    zh: { reg_t: '创建免费账号', reg_d: '免费注册并填入你自己的 OpenRouter Key 即可开始。免费模型的每日额度由你自己的 OpenRouter 账号提供。', reg_go: '免费注册', reg_in: '登录', later: '稍后再说' },
    ja: { reg_t: '無料アカウントを作成', reg_d: '無料登録して自分の OpenRouter キーを追加すれば開始できます。無料モデルの1日あたり枠はあなた自身の OpenRouter アカウントが提供し、当社が費用を負担することはありません。', reg_go: '無料で登録', reg_in: 'ログイン', later: '後で' },
    ko: { reg_t: '무료 계정 만들기', reg_d: '무료로 가입하고 자신의 OpenRouter 키를 추가하면 바로 시작할 수 있습니다. 무료 모델의 일일 한도는 자신의 OpenRouter 계정에서 제공되며, 당사는 비용을 대지 않습니다.', reg_go: '무료로 가입', reg_in: '로그인', later: '나중에' },
    de: { reg_t: 'Kostenloses Konto erstellen', reg_d: 'Kostenlos registrieren und deinen eigenen OpenRouter-Key hinterlegen \u2014 dann geht es los. Das Tageskontingent der kostenlosen Modelle stellt dein eigener OpenRouter-Account; wir übernehmen keine Kosten.', reg_go: 'Kostenlos registrieren', reg_in: 'Anmelden', later: 'Später' },
    fr: { reg_t: 'Créez votre compte gratuit', reg_d: 'Inscrivez-vous gratuitement et ajoutez votre propre clé OpenRouter pour commencer. Le quota quotidien des modèles gratuits est fourni par votre propre compte OpenRouter \u2014 nous n\u2019avançons aucun coût.', reg_go: 'Inscription gratuite', reg_in: 'Connexion', later: 'Plus tard' },
    es: { reg_t: 'Crea tu cuenta gratis', reg_d: 'Regístrate gratis y añade tu propia clave de OpenRouter para empezar. El cupo diario de modelos gratis lo proporciona tu propia cuenta de OpenRouter \u2014 nosotros no adelantamos ningún costo.', reg_go: 'Registro gratis', reg_in: 'Iniciar sesión', later: 'Más tarde' },
    pt: { reg_t: 'Crie sua conta grátis', reg_d: 'Cadastre-se grátis e adicione sua própria chave OpenRouter para começar. A cota diária de modelos grátis é fornecida pela sua própria conta OpenRouter \u2014 nós não adiantamos nenhum custo.', reg_go: 'Cadastro grátis', reg_in: 'Entrar', later: 'Mais tarde' },
    ru: { reg_t: 'Создайте бесплатный аккаунт', reg_d: 'Зарегистрируйтесь бесплатно и добавьте свой ключ OpenRouter, чтобы начать. Дневная квота бесплатных моделей предоставляется вашим собственным аккаунтом OpenRouter \u2014 мы не оплачиваем никакие расходы.', reg_go: 'Бесплатная регистрация', reg_in: 'Войти', later: 'Позже' },
    ar: { reg_t: 'أنشئ حسابك المجاني', reg_d: 'سجّل مجانًا وأضف مفتاح OpenRouter الخاص بك للبدء. حصة النماذج المجانية اليومية يوفرها حسابك الخاص في OpenRouter — لا نتحمل أي تكلفة نيابةً عنك.', reg_go: 'تسجيل مجاني', reg_in: 'تسجيل الدخول', later: 'لاحقًا' }
  };

  function lang() {
    var l = (document.documentElement.getAttribute('lang') || 'en').toLowerCase();
    if (l.indexOf('zh') === 0) return 'zh';
    var k = l.split('-')[0];
    return L[k] ? k : 'en';
  }
  function t(key) { return L[lang()][key] || L.en[key]; }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  /* ---------- shared modal ---------- */
  var modalEl = null;
  function showModal(inner) {
    closeModal();
    modalEl = document.createElement('div');
    modalEl.id = 'opGateModal';
    modalEl.style.cssText = 'position:fixed;inset:0;background:rgba(15,15,20,.55);z-index:80;display:flex;align-items:center;justify-content:center;padding:24px';
    modalEl.innerHTML = '<div style="background:#fff;border-radius:22px;max-width:420px;width:100%;padding:26px 24px;box-shadow:0 24px 60px rgba(20,10,50,.25);font-family:inherit">' + inner + '</div>';
    modalEl.addEventListener('click', function (e) { if (e.target === modalEl) closeModal(); });
    document.body.appendChild(modalEl);
  }
  function closeModal() { if (modalEl) { if (modalEl.parentNode) modalEl.parentNode.removeChild(modalEl); modalEl = null; } }

  function showRegister() {
    showModal('<h3 style="margin:0 0 10px;font-size:20px;color:#111">' + esc(t('reg_t')) + '</h3>'
      + '<p style="margin:0 0 18px;color:#6b7280;font-size:14px;line-height:1.7">' + esc(t('reg_d')) + '</p>'
      + '<a class="btn btn-primary" style="display:block;width:100%;text-align:center;box-sizing:border-box" href="dashboard.html#signup">' + esc(t('reg_go')) + '</a>'
      + '<a class="btn btn-ghost" style="display:block;width:100%;text-align:center;box-sizing:border-box;margin-top:10px" href="dashboard.html">' + esc(t('reg_in')) + '</a>'
      + '<button id="opGateLater" class="btn btn-ghost" style="width:100%;margin-top:10px">' + esc(t('later')) + '</button>');
    var later = document.getElementById('opGateLater');
    if (later) later.onclick = closeModal;
  }

  /* fail-closed: entitlement comes only from the server (OPComm);
     the old localStorage 'opc_lic' key was forgeable and is gone */
  function hasLicense() { try { return !!(window.OPComm && OPComm.paid()); } catch (e) { return false; } }
  function hasKey() { try { return !!localStorage.getItem('op_key'); } catch (e) { return false; } }

  function getSession() {
    if (window.OPAuth && typeof window.OPAuth.getSession === 'function') {
      return window.OPAuth.getSession().catch(function () { return null; });
    }
    return Promise.resolve(null);
  }

  /* gate: returns Promise<true> if allowed to proceed */
  function gate() {
    return getSession().then(function (sess) {
      if (!sess) { showRegister(); return false; }
      return true;
    });
  }

  /* ---------- wrap global actions ---------- */
  function wrapGlobal(name, before) {
    var orig = window[name];
    if (typeof orig !== 'function' || orig.__opgated) return;
    var wrapped = function () {
      var args = arguments, self = this;
      return before().then(function (ok) {
        if (!ok) return undefined;
        return orig.apply(self, args);
      });
    };
    wrapped.__opgated = true;
    window[name] = wrapped;
  }

  function install() {
    wrapGlobal('send', function () { return gate(); });
    wrapGlobal('pick', function () { return gate(); });
    wrapGlobal('wsRun', function () { return gate(); });
    /* user decision: "开始使用" for visitors opens the sign-up prompt
       (register/login page) instead of entering the workspace */
    wrapGlobal('enterApp', function () { return gate(); });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', install);
  else install();
})();
