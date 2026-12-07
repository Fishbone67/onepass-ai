#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Insert EU notice + owner links into footers of all 10 language pages."""
import re, io, os

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app")

EU = {
 "index": "For consumers in the EU: this service is operated by an independent individual developer. Digital content is delivered immediately after purchase; the statutory 14-day right of withdrawal is lost once delivery begins, without prejudice to your statutory rights.",
 "zh": "欧盟消费者须知：本服务由独立个人开发者运营。数字内容在购买后立即交付；一旦开始交付，14 天法定撤销权即告失效，但不影响您的法定权利。",
 "de": "Hinweis für Verbraucher in der EU: Dieser Dienst wird von einem unabhängigen Einzelentwickler betrieben. Digitale Inhalte werden sofort nach dem Kauf bereitgestellt; mit Beginn der Bereitstellung erlischt das gesetzliche 14-tägige Widerrufsrecht, unbeschadet Ihrer gesetzlichen Rechte.",
 "fr": "Consommateurs de l’UE : ce service est exploité par un développeur individuel indépendant. Les contenus numériques sont délivrés immédiatement après l’achat ; le droit de rétractation légal de 14 jours s’éteint dès le début de la délivrance, sans préjudice de vos droits légaux.",
 "es": "Consumidores de la UE: este servicio es operado por un desarrollador individual independiente. Los contenidos digitales se entregan inmediatamente después de la compra; el derecho legal de desistimiento de 14 días se extingue una vez iniciada la entrega, sin perjuicio de sus derechos legales.",
 "pt": "Consumidores da UE: este serviço é operado por um desenvolvedor individual independente. Os conteúdos digitais são entregues imediatamente após a compra; o direito legal de retratação de 14 dias caduca quando a entrega começa, sem prejuízo dos seus direitos legais.",
 "ru": "Потребителям в ЕС: сервис управляется независимым разработчиком. Цифровой контент предоставляется сразу после покупки; законное право отказа в течение 14 дней прекращается с момента начала предоставления, без ущерба для ваших законных прав.",
 "ja": "EU圏のお客様へ：本サービスは独立した個人開発者によって運営されています。デジタルコンテンツは購入後直ちに提供され、提供開始後は14日間の法定解約権が消滅します（法定の権利には影響しません）。",
 "ko": "EU 소비자 안내: 본 서비스는 독립적인 개인 개발자가 운영합니다. 디지털 콘텐츠는 구매 후 즉시 제공되며, 제공이 시작되면 14일 법정 청약철회권은 소멸됩니다(법적 권리에는 영향을 주지 않습니다).",
 "ar": "للمستهلكين في الاتحاد الأوروبي: تُدار هذه الخدمة من مطوّر مستقل. يُوفَّر المحتوى الرقمي فور الشراء؛ ويزول حق الانسحاب القانوني لمدة 14 يوماً بمجرد بدء التوفير، دون الإخلال بحقوقك القانونية.",
}

OWNER = '<p class="f2-note f2-owner"><a href="https://github.com/fishbone67" target="_blank" rel="noopener">GitHub</a> · <a href="https://x.com/Fishbonephxd" target="_blank" rel="noopener">X (Twitter)</a></p>'

for lang, text in EU.items():
    path = os.path.join(BASE, f"{lang}.html")
    with io.open(path, encoding="utf-8") as f:
        html = f.read()
    if 'f2-owner' in html:
        print(f"{lang}: already patched, skip")
        continue
    # insert EU notice + owner links right before </footer> of foot2
    eu_html = f'<p class="f2-note f2-eu">{text}</p>'
    marker = '</p></footer>'
    idx = html.find('<footer class="foot2">')
    assert idx != -1, f"{lang}: no footer"
    endf = html.find('</footer>', idx)
    assert endf != -1
    seg = html[idx:endf]
    assert seg.rstrip().endswith('</p>'), f"{lang}: footer does not end with </p>: {seg[-60:]}"
    new_seg = seg + eu_html + OWNER
    html = html[:idx] + new_seg + html[endf:]
    with io.open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"{lang}: patched")
print("done")
