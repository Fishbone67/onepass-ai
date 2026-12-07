#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fix EU notices with the actual per-language source strings."""
import os

APP = '/root/workspace/onepass_work/app'

MAP = {
 'ja.html': ("EU圏のお客様へ：本サービスは独立した個人開発者によって運営されています。デジタルコンテンツは購入後直ちに提供され、提供開始後は14日間の法定解約権が消滅します（法定の権利には影響しません）。",
   "EU の消費者の皆さまへ：本サービスは個人開発者が運営しています。オンラインで購入したデジタルコンテンツの14日間の法定解約権が早期に消滅するのは、購入時に即時の履行提供へ明示的に同意し、履行開始後に解約権を失うことを認識していた場合に限ります。それ以外の場合は解約権が適用されます。法令上の権利には影響しません。詳細は返金ポリシーをご覧ください。"),
 'ko.html': ("EU 소비자 안내: 본 서비스는 독립적인 개인 개발자가 운영합니다. 디지털 콘텐츠는 구매 후 즉시 제공되며, 제공이 시작되면 14일 법정 청약철회권은 소멸됩니다(법적 권리에는 영향을 주지 않습니다).",
   "EU 소비자 여러분께: 본 서비스는 독립 개인 개발자가 운영합니다. 온라인으로 구매한 디지털 콘텐츠의 14일 법정 청약철회권이 조기 소멸하는 경우는, 구매 시 즉시 이행에 명시적으로 동의하고 이행이 시작되면 철회권이 소멸한다는 점을 인지한 경우로 한정됩니다. 그 외의 경우 철회권이 적용됩니다. 법정 권리에는 영향을 주지 않습니다. 자세한 내용은 환불 정책을 참고하세요."),
 'de.html': ("Hinweis für Verbraucher in der EU: Dieser Dienst wird von einem unabhängigen Einzelentwickler betrieben. Digitale Inhalte werden sofort nach dem Kauf bereitgestellt; mit Beginn der Bereitstellung erlischt das gesetzliche 14-tägige Widerrufsrecht, unbeschadet Ihrer gesetzlichen Rechte.",
   "Hinweis für EU-Verbraucher: Dieser Dienst wird von einem unabhängigen Einzelentwickler betrieben. Bei online gekauften digitalen Inhalten erlischt das 14-tägige gesetzliche Widerrufsrecht vorzeitig nur, wenn Sie beim Kauf ausdrücklich in die sofortige Ausführung eingewilligt und zur Kenntnis genommen haben, dass das Widerrufsrecht mit Beginn der Ausführung erlischt; andernfalls gilt es. Ihre gesetzlichen Rechte bleiben unberührt — siehe unsere Rückerstattungsrichtlinie."),
 'fr.html': ("Consommateurs de l’UE : ce service est exploité par un développeur individuel indépendant. Les contenus numériques sont délivrés immédiatement après l’achat ; le droit de rétractation légal de 14 jours s’éteint dès le début de la délivrance, sans préjudice de vos droits légaux.",
   "Consommateurs de l'UE : ce service est exploité par un développeur individuel indépendant. Pour les contenus numériques achetés en ligne, le droit de rétractation légal de 14 jours ne prend fin par anticipation que si, lors de l'achat, vous avez expressément consenti à l'exécution immédiate et reconnu que ce droit est perdu dès le début de l'exécution ; sinon il s'applique. Vos droits légaux ne sont pas affectés — voir notre politique de remboursement."),
 'es.html': ("Consumidores de la UE: este servicio es operado por un desarrollador individual independiente. Los contenidos digitales se entregan inmediatamente después de la compra; el derecho legal de desistimiento de 14 días se extingue una vez iniciada la entrega, sin perjuicio de sus derechos legales.",
   "Consumidores de la UE: este servicio es operado por un desarrollador independiente. Para los contenidos digitales comprados en línea, el derecho legal de desistimiento de 14 días solo se pierde antes de tiempo si, en el momento de la compra, usted dio su consentimiento expreso a la ejecución inmediata y reconoció que dicho derecho se pierde una vez iniciada la ejecución; en cualquier otro caso, se aplica. Esto no afecta a sus derechos legales — consulte nuestra política de reembolso."),
 'pt.html': ("Consumidores da UE: este serviço é operado por um desenvolvedor individual independente. Os conteúdos digitais são entregues imediatamente após a compra; o direito legal de retratação de 14 dias caduca quando a entrega começa, sem prejuízo dos seus direitos legais.",
   "Consumidores da UE: este serviço é operado por um desenvolvedor independente. Para conteúdos digitais comprados online, o direito legal de retirada de 14 dias só se perde antecipadamente se, no momento da compra, você deu consentimento expresso para execução imediata e reconheceu que esse direito se perde quando a execução começar; caso contrário, ele se aplica. Isso não afeta seus direitos legais — veja nossa política de reembolso."),
 'ru.html': ("Потребителям в ЕС: сервис управляется независимым разработчиком. Цифровой контент предоставляется сразу после покупки; законное право отказа в течение 14 дней прекращается с момента начала предоставления, без ущерба для ваших законных прав.",
   "Потребителям в ЕС: данный сервис управляется независимым разработчиком. Для цифрового контента, приобретённого онлайн, 14-дневное право на отказ утрачивается досрочно только если при покупке вы прямо согласились на немедленное исполнение и были проинформированы, что право на отказ утрачивается с началом исполнения; в остальных случаях оно применяется. Это не затрагивает ваши законные права — см. политику возврата."),
 'ar.html': ("للمستهلكين في الاتحاد الأوروبي: تُدار هذه الخدمة من مطوّر مستقل. يُوفَّر المحتوى الرقمي فور الشراء؛ ويزول حق الانسحاب القانوني لمدة 14 يوماً بمجرد بدء التوفير، دون الإخلال بحقوقك القانونية.",
   "للمستهلكين في الاتحاد الأوروبي: تدير هذه الخدمة مطوّر مستقل فردي. بالنسبة للمحتوى الرقمي المشترى عبر الإنترنت، لا يسقط حق الانسحاب القانوني البالغ 14 يومًا قبل الأوان إلا إذا وافقت صراحةً عند الشراء على التنفيذ الفوري وأقرت بأن الحق يسقط بمجرد بدء التنفيذ؛ وفي غير ذلك ينطبق الحق. هذا لا يؤثر على حقوقك القانونية — راجع سياسة الاسترداد."),
}

for fname, (old, new) in MAP.items():
    p = os.path.join(APP, fname)
    c = open(p, encoding='utf-8').read()
    if old in c:
        open(p, 'w', encoding='utf-8').write(c.replace(old, new))
        print(f"OK {fname}")
    else:
        print(f"MISS {fname}")
