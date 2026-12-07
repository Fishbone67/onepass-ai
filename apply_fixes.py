#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Round-2 final fixes: EU notice rewrite (10 langs), zh hero copy,
model-count.js include on all pages, version bump."""
import os, re, sys

APP = '/root/workspace/onepass_work/app'
BLOG = '/root/workspace/onepass_work/blog'

OLD_EU_EN = "For consumers in the EU: this service is operated by an independent individual developer. Digital content is delivered immediately after purchase; the statutory 14-day right of withdrawal is lost once delivery begins, without prejudice to your statutory rights."
NEW_EU_EN = "EU consumers: this service is operated by an independent individual developer. For digital content bought online, the 14-day statutory right of withdrawal is lost early only if, at purchase, you gave express consent to immediate performance and acknowledged that the right is lost once performance begins; otherwise it applies. This does not affect your statutory rights — see our Refund Policy."

EU_MAP = {
 'zh.html': ("欧盟消费者须知：本服务由独立个人开发者运营。数字内容在购买后立即交付；一旦开始交付，14 天法定撤销权即告失效，但不影响您的法定权利。",
   "欧盟消费者须知：本服务由独立个人开发者运营。对于在线购买的数字内容，只有在您购买时已明确同意立即开始交付、并确认知悉交付开始后 14 天法定撤销权即告丧失的情况下，撤销权才会提前失效；否则撤销权照常适用。这不影响您依法享有的其他权利，详见退款政策。"),
 'ja.html': ("EU の消費者の皆さまへ：本サービスは個人開発者が運営しており、デジタルコンテンツは購入後直ちに提供されます。提供開始後は法定の14日間の解約権が失われます（法令上の権利は失われません）。",
   "EU の消費者の皆さまへ：本サービスは個人開発者が運営しています。オンラインで購入したデジタルコンテンツの14日間の法定解約権が早期に消滅するのは、購入時に即時の履行提供へ明示的に同意し、履行開始後に解約権を失うことを認識していた場合に限ります。それ以外の場合は解約権が適用されます。法令上の権利には影響しません。詳細は返金ポリシーをご覧ください。"),
 'ko.html': ("EU 소비자 고지: 본 서비스는 독립 개인 개발자가 운영합니다. 디지털 콘텐츠는 구매 후 즉시 제공되며, 제공이 시작되면 14일 법정 철회권이 소멸합니다(법정 권리는 영향을 받지 않습니다).",
   "EU 소비자 여러분께: 본 서비스는 독립 개인 개발자가 운영합니다. 온라인으로 구매한 디지털 콘텐츠의 14일 법정 청약철회권이 조기 소멸하는 경우는, 구매 시 즉시 이행에 명시적으로 동의하고 이행이 시작되면 철회권이 소멸한다는 점을 인지한 경우로 한정됩니다. 그 외의 경우 철회권이 적용됩니다. 법정 권리에는 영향을 주지 않습니다. 자세한 내용은 환불 정책을 참고하세요."),
 'de.html': ("Hinweis für EU-Verbraucher: Dieser Dienst wird von einem unabhängigen Einzelentwickler betrieben. Digitale Inhalte werden sofort nach dem Kauf bereitgestellt; das gesetzliche 14-tägige Widerrufsrecht erlischt mit Beginn der Bereitstellung, ohne Ihre gesetzlichen Rechte zu beeinträchtigen.",
   "Hinweis für EU-Verbraucher: Dieser Dienst wird von einem unabhängigen Einzelentwickler betrieben. Bei online gekauften digitalen Inhalten erlischt das 14-tägige gesetzliche Widerrufsrecht vorzeitig nur, wenn Sie beim Kauf ausdrücklich in die sofortige Ausführung eingewilligt und zur Kenntnis genommen haben, dass das Widerrufsrecht mit Beginn der Ausführung erlischt; andernfalls gilt es. Ihre gesetzlichen Rechte bleiben unberührt — siehe unsere Rückerstattungsrichtlinie."),
 'fr.html': ("Pour les consommateurs de l'UE : ce service est exploité par un développeur individuel indépendant. Le contenu numérique est fourni immédiatement après l'achat ; le droit de rétractation légal de 14 jours est perdu dès le début de la fourniture, sans préjudice de vos droits légaux.",
   "Consommateurs de l'UE : ce service est exploité par un développeur individuel indépendant. Pour les contenus numériques achetés en ligne, le droit de rétractation légal de 14 jours ne prend fin par anticipation que si, lors de l'achat, vous avez expressément consenti à l'exécution immédiate et reconnu que ce droit est perdu dès le début de l'exécution ; sinon il s'applique. Vos droits légaux ne sont pas affectés — voir notre politique de remboursement."),
 'es.html': ("Para consumidores de la UE: este servicio es operado por un desarrollador individual independiente. El contenido digital se entrega inmediatamente después de la compra; el derecho legal de desistimiento de 14 días se pierde una vez comienza la entrega, sin perjuicio de sus derechos legales.",
   "Consumidores de la UE: este servicio es operado por un desarrollador independiente. Para los contenidos digitales comprados en línea, el derecho legal de desistimiento de 14 días solo se pierde antes de tiempo si, en el momento de la compra, usted dio su consentimiento expreso a la ejecución inmediata y reconoció que dicho derecho se pierde una vez iniciada la ejecución; en cualquier otro caso, se aplica. Esto no afecta a sus derechos legales — consulte nuestra política de reembolso."),
 'pt.html': ("Para consumidores da UE: este serviço é operado por um desenvolvedor individual independente. O conteúdo digital é entregue imediatamente após a compra; o direito legal de retirada de 14 dias perde-se assim que a entrega começa, sem prejuízo dos seus direitos legais.",
   "Consumidores da UE: este serviço é operado por um desenvolvedor independente. Para conteúdos digitais comprados online, o direito legal de retirada de 14 dias só se perde antecipadamente se, no momento da compra, você deu consentimento expresso para execução imediata e reconheceu que esse direito se perde quando a execução começar; caso contrário, ele se aplica. Isso não afeta seus direitos legais — veja nossa política de reembolso."),
 'ru.html': ("Потребителям в ЕС: данный сервис управляется независимым разработчиком. Цифровой контент предоставляется сразу после покупки; 14-дневное право на отказ утрачивается с началом предоставления без ущерба для ваших законных прав.",
   "Потребителям в ЕС: данный сервис управляется независимым разработчиком. Для цифрового контента, приобретённого онлайн, 14-дневное право на отказ утрачивается досрочно только если при покупке вы прямо согласились на немедленное исполнение и были проинформированы, что право на отказ утрачивается с началом исполнения; в остальных случаях оно применяется. Это не затрагивает ваши законные права — см. политику возврата."),
 'ar.html': ("للمستهلكين في الاتحاد الأوروبي: تدير هذه الخدمة مطوّر مستقل فردي. يتم تسليم المحتوى الرقمي فور الشراء؛ ويسقط حق الانسحاب القانوني البالغ 14 يومًا بمجرد بدء التسليم، دون التأثير على حقوقك القانونية.",
   "للمستهلكين في الاتحاد الأوروبي: تدير هذه الخدمة مطوّر مستقل فردي. بالنسبة للمحتوى الرقمي المشترى عبر الإنترنت، لا يسقط حق الانسحاب القانوني البالغ 14 يومًا قبل الأوان إلا إذا وافقت صراحةً عند الشراء على التنفيذ الفوري وأقرت بأن الحق يسقط بمجرد بدء التنفيذ؛ وفي غير ذلك ينطبق الحق. هذا لا يؤثر على حقوقك القانونية — راجع سياسة الاسترداد."),
}

def sub_once(content, old, new, label, fname):
    if old in content:
        return content.replace(old, new), True
    print(f"  !! NOT FOUND ({label}): {fname}")
    return content, False

changed = {}

# 1) index.html: EN EU notice (footer + ZH_TXT mapping), ZH_TXT hero copy
p = os.path.join(APP, 'index.html')
c = open(p, encoding='utf-8').read()
n0 = c
c, ok1 = sub_once(c, OLD_EU_EN, NEW_EU_EN, 'EN EU footer', 'index.html')
# ZH_TXT mapping entries (English EU string maps to old zh string)
c, ok2 = sub_once(c, '"For consumers in the EU: this service is operated by an independent individual developer. Digital content is delivered immediately after purchase; the statutory 14-day right of withdrawal is lost once delivery begins, without prejudice to your statutory rights.":"欧盟消费者须知：本服务由独立个人开发者运营。数字内容在购买后立即交付；一旦开始交付，14 天法定撤销权即告失效，但不影响您的法定权利。"',
  f'"{NEW_EU_EN}":"{EU_MAP["zh.html"][1]}"', 'ZH_TXT EU map', 'index.html')
# ZH hero copy
c, ok3 = sub_once(c, '"Every AI model.":"全部主流模型。"', '"Every AI model.":"主流 AI 模型。"', 'ZH hero h1', 'index.html')
c, ok4 = sub_once(c, '"One workspace. Your own key.":"一个工作台，密钥归你。"', '"One workspace. Your own key.":"一个工作台，密钥由你掌控。"', 'ZH hero h1b', 'index.html')
c, ok5 = sub_once(c, '"Bring your own OpenRouter key. Chat with GPT, Claude, Gemini, DeepSeek and 470+ more — usage is billed by OpenRouter directly. We never touch your key.":"自带 OpenRouter 密钥，一个应用聊遍 GPT、Claude、Gemini、DeepSeek 等 470+ 模型——用量由 OpenRouter 直接收取，密钥不经过我们。"',
  '"Bring your own OpenRouter key. Chat with GPT, Claude, Gemini, DeepSeek and 470+ more — usage is billed by OpenRouter directly. We never touch your key.":"接入 OpenRouter，一个工作台使用 GPT、Claude、Gemini、DeepSeek 等 470+ 个模型。模型数量随服务器实时更新。使用自己的 API Key，模型费用由对应服务商直接计费。"', 'ZH hero sub', 'index.html')
if c != n0: changed['index.html'] = True
open(p, 'w', encoding='utf-8').write(c)

# 2) all language pages: EU notice + model-count.js include + version bump
for fname, (old, new) in EU_MAP.items():
    p = os.path.join(APP, fname)
    c = open(p, encoding='utf-8').read()
    n0 = c
    c, _ = sub_once(c, old, new, 'EU notice', fname)
    if 'assets/model-count.js' not in c:
        c = c.replace('<script src="auth-config.js"></script>',
                      '<script src="assets/model-count.js" defer></script><script src="auth-config.js"></script>', 1)
        if '<script src="assets/model-count.js"' not in c:
            print(f"  !! script include anchor missing in {fname}")
    if c != n0: changed[fname] = True
    open(p, 'w', encoding='utf-8').write(c)

# index.html script include
p = os.path.join(APP, 'index.html')
c = open(p, encoding='utf-8').read()
if 'assets/model-count.js' not in c:
    c = c.replace('<script src="auth-config.js"></script>',
                  '<script src="assets/model-count.js" defer></script><script src="auth-config.js"></script>', 1)
    open(p, 'w', encoding='utf-8').write(c)

# 3) blog pages: model-count.js include (path ../app/assets/)
for f in sorted(os.listdir(BLOG)):
    if not f.endswith('.html'): continue
    p = os.path.join(BLOG, f)
    c = open(p, encoding='utf-8').read()
    n0 = c
    if 'model-count.js' not in c:
        if '</body>' in c:
            c = c.replace('</body>', '<script src="../app/assets/model-count.js" defer></script></body>', 1)
        else:
            print(f"  !! no </body> in blog/{f}")
    if c != n0: changed['blog/'+f] = True
    open(p, 'w', encoding='utf-8').write(c)

# 4) version bump v20261207-61 -> v20261207-62 in all app pages
for f in sorted(os.listdir(APP)):
    if not f.endswith('.html'): continue
    p = os.path.join(APP, f)
    c = open(p, encoding='utf-8').read()
    n0 = c
    c = c.replace("OP_VER='v20261207-61'", "OP_VER='v20261207-62'")
    if c != n0: changed[f+'/ver'] = True
    open(p, 'w', encoding='utf-8').write(c)

print("CHANGED:", sorted(changed.keys()))
