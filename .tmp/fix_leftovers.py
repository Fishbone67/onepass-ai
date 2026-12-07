#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fix the 5 untranslated UI strings in each non-English page."""
import io, os

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app")

TR = {
 "zh": {"New chat":"新聊天","Type a message…":"输入消息…","pen color":"画笔颜色","HTML preview":"HTML 预览","Provider filter":"供应商筛选"},
 "de": {"New chat":"Neuer Chat","Type a message…":"Nachricht schreiben…","pen color":"Stiftfarbe","HTML preview":"HTML-Vorschau","Provider filter":"Anbieter-Filter"},
 "fr": {"New chat":"Nouvelle discussion","Type a message…":"Saisir un message…","pen color":"Couleur du stylet","HTML preview":"Aperçu HTML","Provider filter":"Filtre de fournisseur"},
 "es": {"New chat":"Nuevo chat","Type a message…":"Escribe un mensaje…","pen color":"Color del lápiz","HTML preview":"Vista previa HTML","Provider filter":"Filtro de proveedor"},
 "pt": {"New chat":"Nova conversa","Type a message…":"Digite uma mensagem…","pen color":"Cor da caneta","HTML preview":"Pré-visualização HTML","Provider filter":"Filtro de provedor"},
 "ru": {"New chat":"Новый чат","Type a message…":"Введите сообщение…","pen color":"Цвет пера","HTML preview":"HTML-предпросмотр","Provider filter":"Фильтр поставщиков"},
 "ja": {"New chat":"新しいチャット","Type a message…":"メッセージを入力…","pen color":"ペンの色","HTML preview":"HTMLプレビュー","Provider filter":"プロバイダー絞り込み"},
 "ko": {"New chat":"새 채팅","Type a message…":"메시지 입력…","pen color":"펜 색상","HTML preview":"HTML 미리보기","Provider filter":"공급자 필터"},
 "ar": {"New chat":"محادثة جديدة","Type a message…":"اكتب رسالة…","pen color":"لون القلم","HTML preview":"معاينة HTML","Provider filter":"تصفية المزوّدين"},
}

PATTERNS = [
 ('aria-label="New chat"', 'aria-label="{t}"'),
 ('placeholder="Type a message…"', 'placeholder="{t}"'),
 ('aria-label="pen color"', 'aria-label="{t}"'),
 ('title="HTML preview"', 'title="{t}"'),
 ('aria-label="Provider filter"', 'aria-label="{t}"'),
]

for lang, m in TR.items():
    path = os.path.join(BASE, f"{lang}.html")
    with io.open(path, encoding="utf-8") as f:
        html = f.read()
    n = 0
    for src, dst in PATTERNS:
        d = dst.format(t=m[src.split('"')[1] if False else next(k for k in m if k in src)])
        if src in html:
            html = html.replace(src, d)
            n += 1
    with io.open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"{lang}: {n} replacements")
