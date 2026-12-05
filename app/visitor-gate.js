/* ============================================================
   OnePass Visitor Gate v1 — final usage flow (user-approved)
   1) Not signed in: browsing & model intros only. Any usage
      action (send / pick model / run tool) opens a sign-up prompt.
   2) Signed in + own OpenRouter key: free models allowed with a
      daily cap (configurable constant below). The free quota is
      provided by the user's own OpenRouter account — the platform
      never fronts any cost.
   3) Paid / premium models: $10 one-time license via Gumroad
      (existing licGate flow, untouched).
   Keys stay on the device; nothing here ever transmits them.
   ============================================================ */
(function () {
  'use strict';

  /* ---- CONFIG: daily free-model message cap per account ---- */
  var FREE_DAILY_LIMIT = 50; /* user may tune this; single source of truth */

  var L = {
    en: { reg_t: 'Create your free account', reg_d: 'Sign up free and add your own OpenRouter key to start. Free models come with a daily quota provided by your own OpenRouter account.', reg_go: 'Create free account', reg_in: 'Sign in', quota_t: 'Daily free quota used up', quota_d: 'You have used today\u2019s free messages ({N}/day). The free quota is provided by your own OpenRouter account. It resets tomorrow, or unlock paid models with a $10 lifetime license.', quota_up: 'Unlock paid models \u2014 $10', later: 'Later' },
    zh: { reg_t: '创建免费账号', reg_d: '免费注册并填入你自己的 OpenRouter Key 即可开始。免费模型的每日额度由你自己的 OpenRouter 账号提供。', reg_go: '免费注册', reg_in: '登录', quota_t: '今日免费次数已用完', quota_d: '今天的免费消息额度（每天 {N} 次）已用完。免费额度由你自己的 OpenRouter 账号提供；明天自动恢复，或花 $10 终身解锁付费模型。', quota_up: '解锁付费模型 — $10', later: '稍后再说' },
    ja: { reg_t: '無料アカウントを作成', reg_d: '無料登録して自分の OpenRouter キーを追加すれば開始できます。無料モデルの1日あたり枠はあなた自身の OpenRouter アカウントが提供し、当社が費用を負担することはありません。', reg_go: '無料で登録', reg_in: 'ログイン', quota_t: '本日の無料枠を使い切りました', quota_d: '本日の無料メッセージ枠（1日 {N} 回）を使い切りました。無料枠はあなた自身の OpenRouter アカウントが提供するものであり、当社は負担しません。明日自動的にリセットされます。または $10 の買い切りライセンスで有料モデルを解放できます。', quota_up: '有料モデルを解放 — $10', later: '後で' },
    ko: { reg_t: '무료 계정 만들기', reg_d: '무료로 가입하고 자신의 OpenRouter 키를 추가하면 바로 시작할 수 있습니다. 무료 모델의 일일 한도는 자신의 OpenRouter 계정에서 제공되며, 당사는 비용을 대지 않습니다.', reg_go: '무료로 가입', reg_in: '로그인', quota_t: '오늘의 무료 한도 소진', quota_d: '오늘의 무료 메시지 한도(하루 {N}회)를 모두 사용했습니다. 무료 한도는 자신의 OpenRouter 계정에서 제공되며 당사는 비용을 대지 않습니다. 내일 자동으로 초기화되거나, $10 평생 이용권으로 유료 모델을 해제할 수 있습니다.', quota_up: '유료 모델 해제 — $10', later: '나중에' },
    de: { reg_t: 'Kostenloses Konto erstellen', reg_d: 'Kostenlos registrieren und deinen eigenen OpenRouter-Key hinterlegen \u2014 dann geht es los. Das Tageskontingent der kostenlosen Modelle stellt dein eigener OpenRouter-Account; wir übernehmen keine Kosten.', reg_go: 'Kostenlos registrieren', reg_in: 'Anmelden', quota_t: 'Tageskontingent aufgebraucht', quota_d: 'Dein heutiges Gratis-Kontingent ({N}/Tag) ist aufgebraucht. Das Kontingent stellt dein eigener OpenRouter-Account \u2014 wir zahlen nichts ein. Es setzt sich morgen zurück, oder schalte bezahlte Modelle mit einem $10-Lebenslizenz frei.', quota_up: 'Bezahlte Modelle freischalten — $10', later: 'Später' },
    fr: { reg_t: 'Créez votre compte gratuit', reg_d: 'Inscrivez-vous gratuitement et ajoutez votre propre clé OpenRouter pour commencer. Le quota quotidien des modèles gratuits est fourni par votre propre compte OpenRouter \u2014 nous n\u2019avançons aucun coût.', reg_go: 'Inscription gratuite', reg_in: 'Connexion', quota_t: 'Quota gratuit quotidien épuisé', quota_d: 'Vous avez utilisé le quota gratuit du jour ({N}/jour). Ce quota est fourni par votre propre compte OpenRouter \u2014 nous n\u2019avançons rien. Il se réinitialise demain, ou débloquez les modèles payants avec une licence à vie de 10 $.', quota_up: 'Débloquer les modèles payants — 10 $', later: 'Plus tard' },
    es: { reg_t: 'Crea tu cuenta gratis', reg_d: 'Regístrate gratis y añade tu propia clave de OpenRouter para empezar. El cupo diario de modelos gratis lo proporciona tu propia cuenta de OpenRouter \u2014 nosotros no adelantamos ningún costo.', reg_go: 'Registro gratis', reg_in: 'Iniciar sesión', quota_t: 'Cupo gratis diario agotado', quota_d: 'Has usado el cupo gratis de hoy ({N}/día). El cupo lo proporciona tu propia cuenta de OpenRouter \u2014 nosotros no adelantamos nada. Se restablece mañana, o desbloquea modelos de pago con una licencia de por vida de $10.', quota_up: 'Desbloquear modelos de pago — $10', later: 'Más tarde' },
    pt: { reg_t: 'Crie sua conta grátis', reg_d: 'Cadastre-se grátis e adicione sua própria chave OpenRouter para começar. A cota diária de modelos grátis é fornecida pela sua própria conta OpenRouter \u2014 nós não adiantamos nenhum custo.', reg_go: 'Cadastro grátis', reg_in: 'Entrar', quota_t: 'Cota grátis diária esgotada', quota_d: 'Você usou a cota grátis de hoje ({N}/dia). A cota é fornecida pela sua própria conta OpenRouter \u2014 nós não adiantamos nada. Ela renova amanhã, ou desbloqueie modelos pagos com uma licença vitalícia de US$ 10.', quota_up: 'Desbloquear modelos pagos — US$ 10', later: 'Mais tarde' },
    ru: { reg_t: 'Создайте бесплатный аккаунт', reg_d: 'Зарегистрируйтесь бесплатно и добавьте свой ключ OpenRouter, чтобы начать. Дневная квота бесплатных моделей предоставляется вашим собственным аккаунтом OpenRouter \u2014 мы не оплачиваем никакие расходы.', reg_go: 'Бесплатная регистрация', reg_in: 'Войти', quota_t: 'Дневная бесплатная квота исчерпана', quota_d: 'Вы использовали сегодняшнюю бесплатную квоту ({N}/день). Квоту предоставляет ваш собственный аккаунт OpenRouter \u2014 мы ничего не оплачиваем. Она обновится завтра, или откройте платные модели с вечной лицензией за $10.', quota_up: 'Открыть платные модели — $10', later: 'Позже' },
    ar: { reg_t: 'أنشئ حسابك المجاني', reg_d: 'سجّل مجانًا وأضف مفتاح OpenRouter الخاص بك للبدء. حصة النماذج المجانية اليومية يوفرها حسابك الخاص في OpenRouter — لا نتحمل أي تكلفة نيابةً عنك.', reg_go: 'تسجيل مجاني', reg_in: 'تسجيل الدخول', quota_t: 'انتهت الحصة المجانية اليومية', quota_d: 'لقد استخدمت الحصة المجانية اليوم ({N}/يوم). الحصة يوفرها حسابك الخاص في OpenRouter ولا نتحمل أي تكلفة. تتجدد غدًا، أو افتح النماذج المدفوعة بترخيص مدى الحياة بقيمة 10 دولار.', quota_up: 'افتح النماذج المدفوعة — $10', later: 'لاحقًا' }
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
  function showQuota() {
    showModal('<h3 style="margin:0 0 10px;font-size:20px;color:#111">' + esc(t('quota_t')) + '</h3>'
      + '<p style="margin:0 0 18px;color:#6b7280;font-size:14px;line-height:1.7">' + esc(t('quota_d').replace('{N}', String(FREE_DAILY_LIMIT))) + '</p>'
      + '<button id="opGateUp" class="btn btn-primary" style="width:100%">' + esc(t('quota_up')) + '</button>'
      + '<button id="opGateLater" class="btn btn-ghost" style="width:100%;margin-top:10px">' + esc(t('later')) + '</button>');
    var up = document.getElementById('opGateUp');
    if (up) up.onclick = function () { closeModal(); if (typeof window.openGate === 'function') window.openGate(); };
    var later2 = document.getElementById('opGateLater');
    if (later2) later2.onclick = closeModal;
  }

  /* ---------- daily counter ---------- */
  function today() { var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function getCount() {
    try { var v = JSON.parse(localStorage.getItem('op_free_usage') || '{}'); return (v && v.d === today()) ? (v.n || 0) : 0; } catch (e) { return 0; }
  }
  function bumpCount() {
    var n = getCount() + 1;
    try { localStorage.setItem('op_free_usage', JSON.stringify({ d: today(), n: n })); } catch (e) {}
    return n;
  }
  function quotaExceeded() { return getCount() >= FREE_DAILY_LIMIT; }

  function isFreeId(mid) {
    try {
      var mm = (window.models || []).filter(function (x) { return x.id === mid; })[0];
      return !!(mm && window.isFree && window.isFree(mm));
    } catch (e) { return false; }
  }
  function hasLicense() { try { return !!localStorage.getItem('opc_lic'); } catch (e) { return false; } }
  function hasKey() { try { return !!localStorage.getItem('op_key'); } catch (e) { return false; } }

  function getSession() {
    if (window.OPAuth && typeof window.OPAuth.getSession === 'function') {
      return window.OPAuth.getSession().catch(function () { return null; });
    }
    return Promise.resolve(null);
  }

  /* gate: returns Promise<true> if allowed to proceed */
  function gate(needModelCheck) {
    return getSession().then(function (sess) {
      if (!sess) { showRegister(); return false; }
      if (needModelCheck && isFreeId(window.model) && !hasLicense() && quotaExceeded()) { showQuota(); return false; }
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
    wrapGlobal('send', function () { return gate(true); });
    wrapGlobal('pick', function () { return gate(false); });
    wrapGlobal('wsRun', function () { return gate(true); });
    /* user decision: "开始使用" for visitors opens the sign-up prompt
       (register/login page) instead of entering the workspace */
    wrapGlobal('enterApp', function () { return gate(false); });

    /* count successful free-model completions via opxLog (called on success only) */
    var tries = 0;
    var hookLog = setInterval(function () {
      var ol = window.opxLog;
      if (typeof ol === 'function' && !ol.__opgated) {
        clearInterval(hookLog);
        var wrappedLog = function (mid) {
          try { if (isFreeId(mid) && !hasLicense()) bumpCount(); } catch (e) {}
          return ol.apply(this, arguments);
        };
        wrappedLog.__opgated = true;
        window.opxLog = wrappedLog;
      } else if (++tries > 25) clearInterval(hookLog);
    }, 200);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', install);
  else install();
})();
