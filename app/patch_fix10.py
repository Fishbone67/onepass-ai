#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ux-fix 10/10: language-switcher entries follow the UI language.
Previously every page listed all 20 language names in their native script
(中文, 日本語, …) regardless of the interface language. Now each page shows the
language names translated into that page's UI language (English page: English /
Japanese / Chinese…; Chinese page: 英语 / 日语 / 中文…), across all 20 pages.
The current-language label next to the globe follows the same matrix.
"""
import io, os, re

ORDER = ["en","zh","ja","ko","de","fr","es","pt","ru","ar","it","tr","id","th","vi","hi","pl","nl","sv","uk"]
FILE = {"en":"index.html","zh":"zh.html","ja":"ja.html","ko":"ko.html","de":"de.html","fr":"fr.html",
        "es":"es.html","pt":"pt.html","ru":"ru.html","ar":"ar.html","it":"it.html","tr":"tr.html",
        "id":"id.html","th":"th.html","vi":"vi.html","hi":"hi.html","pl":"pl.html","nl":"nl.html",
        "sv":"sv.html","uk":"uk.html"}

M = {
"en":["English","Chinese","Japanese","Korean","German","French","Spanish","Portuguese","Russian","Arabic","Italian","Turkish","Indonesian","Thai","Vietnamese","Hindi","Polish","Dutch","Swedish","Ukrainian"],
"zh":["英语","中文","日语","韩语","德语","法语","西班牙语","葡萄牙语","俄语","阿拉伯语","意大利语","土耳其语","印尼语","泰语","越南语","印地语","波兰语","荷兰语","瑞典语","乌克兰语"],
"ja":["英語","中国語","日本語","韓国語","ドイツ語","フランス語","スペイン語","ポルトガル語","ロシア語","アラビア語","イタリア語","トルコ語","インドネシア語","タイ語","ベトナム語","ヒンディー語","ポーランド語","オランダ語","スウェーデン語","ウクライナ語"],
"ko":["영어","중국어","일본어","한국어","독일어","프랑스어","스페인어","포르투갈어","러시아어","아랍어","이탈리아어","터키어","인도네시아어","태국어","베트남어","힌디어","폴란드어","네덜란드어","스웨덴어","우크라이나어"],
"de":["Englisch","Chinesisch","Japanisch","Koreanisch","Deutsch","Französisch","Spanisch","Portugiesisch","Russisch","Arabisch","Italienisch","Türkisch","Indonesisch","Thailändisch","Vietnamesisch","Hindi","Polnisch","Niederländisch","Schwedisch","Ukrainisch"],
"fr":["Anglais","Chinois","Japonais","Coréen","Allemand","Français","Espagnol","Portugais","Russe","Arabe","Italien","Turc","Indonésien","Thaï","Vietnamien","Hindi","Polonais","Néerlandais","Suédois","Ukrainien"],
"es":["Inglés","Chino","Japonés","Coreano","Alemán","Francés","Español","Portugués","Ruso","Árabe","Italiano","Turco","Indonesio","Tailandés","Vietnamita","Hindi","Polaco","Neerlandés","Sueco","Ucraniano"],
"pt":["Inglês","Chinês","Japonês","Coreano","Alemão","Francês","Espanhol","Português","Russo","Árabe","Italiano","Turco","Indonésio","Tailandês","Vietnamita","Hindi","Polonês","Holandês","Sueco","Ucraniano"],
"ru":["Английский","Китайский","Японский","Корейский","Немецкий","Французский","Испанский","Португальский","Русский","Арабский","Итальянский","Турецкий","Индонезийский","Тайский","Вьетнамский","Хинди","Польский","Нидерландский","Шведский","Украинский"],
"ar":["الإنجليزية","الصينية","اليابانية","الكورية","الألمانية","الفرنسية","الإسبانية","البرتغالية","الروسية","العربية","الإيطالية","التركية","الإندونيسية","التايلاندية","الفيتنامية","الهندية","البولندية","الهولندية","السويدية","الأوكرانية"],
"it":["Inglese","Cinese","Giapponese","Coreano","Tedesco","Francese","Spagnolo","Portoghese","Russo","Arabo","Italiano","Turco","Indonesiano","Thailandese","Vietnamita","Hindi","Polacco","Olandese","Svedese","Ucraino"],
"tr":["İngilizce","Çince","Japonca","Korece","Almanca","Fransızca","İspanyolca","Portekizce","Rusça","Arapça","İtalyanca","Türkçe","Endonezce","Tayca","Vietnamca","Hintçe","Lehçe","Felemenkçe","İsveççe","Ukraynaca"],
"id":["Inggris","Tionghoa","Jepang","Korea","Jerman","Prancis","Spanyol","Portugis","Rusia","Arab","Italia","Turki","Indonesia","Thai","Vietnam","Hindi","Polandia","Belanda","Swedia","Ukraina"],
"th":["อังกฤษ","จีน","ญี่ปุ่น","เกาหลี","เยอรมัน","ฝรั่งเศส","สเปน","โปรตุเกส","รัสเซีย","อาหรับ","อิตาลี","ตุรกี","อินโดนีเซีย","ไทย","เวียดนาม","ฮินดี","โปแลนด์","ดัตช์","สวีเดน","ยูเครน"],
"vi":["Tiếng Anh","Tiếng Trung","Tiếng Nhật","Tiếng Hàn","Tiếng Đức","Tiếng Pháp","Tiếng Tây Ban Nha","Tiếng Bồ Đào Nha","Tiếng Nga","Tiếng Ả Rập","Tiếng Ý","Tiếng Thổ Nhĩ Kỳ","Tiếng Indonesia","Tiếng Thái","Tiếng Việt","Tiếng Hindi","Tiếng Ba Lan","Tiếng Hà Lan","Tiếng Thụy Điển","Tiếng Ukraine"],
"hi":["अंग्रेज़ी","चीनी","जापानी","कोरियाई","जर्मन","फ़्रेंच","स्पेनिश","पुर्तगाली","रूसी","अरबी","इतालवी","तुर्की","इंडोनेशियाई","थाई","वियतनामी","हिंदी","पोलिश","डच","स्वीडिश","यूक्रेनियन"],
"pl":["Angielski","Chiński","Japoński","Koreański","Niemiecki","Francuski","Hiszpański","Portugalski","Rosyjski","Arabski","Włoski","Turecki","Indonezyjski","Tajski","Wietnamski","Hindi","Polski","Niderlandzki","Szwedzki","Ukraiński"],
"nl":["Engels","Chinees","Japans","Koreaans","Duits","Frans","Spaans","Portugees","Russisch","Arabisch","Italiaans","Turks","Indonesisch","Thai","Vietnamees","Hindi","Pools","Nederlands","Zweeds","Oekraïens"],
"sv":["Engelska","Kinesiska","Japanska","Koreanska","Tyska","Franska","Spanska","Portugisiska","Ryska","Arabiska","Italienska","Turkiska","Indonesiska","Thailändska","Vietnamesiska","Hindi","Polska","Nederländska","Svenska","Ukrainska"],
"uk":["Англійська","Китайська","Японська","Корейська","Німецька","Французька","Іспанська","Португальська","Російська","Арабська","Італійська","Турецька","Індонезійська","Тайська","В'єтнамська","Гінді","Польська","Нідерландська","Шведська","Українська"],
}

for ui in ORDER:
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), FILE[ui])
    s = io.open(p, encoding="utf-8").read()
    names = M[ui]
    # rebuild each lang-menu block
    def rebuild(m):
        block = m.group(0)
        for i, code in enumerate(ORDER):
            href = FILE[code]
            cur = ' class="cur"' if code == ui else ''
            block = re.sub(
                r'<a href="%s"( class="cur")?>[^<]*</a>' % re.escape(href),
                '<a href="%s"%s>%s</a>' % (href, cur, names[i]),
                block)
        return block
    s2, n = re.subn(r'<div class="lang-menu">.*?</div>', rebuild, s, flags=re.S)
    if n == 0:
        print("WARN no lang-menu in", ui); continue
    # summary label next to the globe: current UI language name in UI language
    cur_name = names[ORDER.index(ui)]
    s2, nb = re.subn(r'(<details class="lang-sw"><summary[^>]*>.*?<bdi>)[^<]*(</bdi>)',
                     lambda m: m.group(1) + cur_name + m.group(2), s2, flags=re.S)
    io.open(p, "w", encoding="utf-8").write(s2)
    print("patched", ui, "menus:", n, "summary:", nb)
print("done")
