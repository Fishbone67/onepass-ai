# -*- coding: utf-8 -*-
"""OnePass AI batch fix (2026-12-05): 10-item fix list across app pages + landing pages."""
import re, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__)) + '/..'
os.chdir(os.path.abspath(ROOT))

APP_PAGES = ['index','zh','ja','ko','de','fr','es','pt','ru','ar']
LAND_PAGES = ['en','zh','es','pt','ru','ar','ja','ko','de','fr']  # en = root index.html

# ---------- demo conversation (game + product) per language ----------
DEMO = {
 'en': ("Make me a snake game and write a promo blurb for it",
        "Sure! Here is the core game loop:",
        "Promo copy ready: Snake Neo — the classic reborn. Reflexes meet strategy. Play free in your browser!"),
 'zh': ("帮我做一个贪吃蛇小游戏，再写一段推广文案",
        "好的！核心逻辑如下：",
        "文案也备好了：「贪吃蛇 Neo」经典重生——手速与策略的双重考验，浏览器打开即玩！"),
 'ja': ("蛇ゲームを作って、宣伝文句も書いてください",
        "いいですよ！核心のロジックはこちら：",
        "宣伝文句も完成：スネークNeo——名作が蘇る。反射神経と戦略の勝負、ブラウザですぐ遊べる！"),
 'ko': ("지렁이 게임을 만들고 홍보 문구도 써 줘",
        "좋아요! 핵심 로직이에요:",
        "홍보 문구 완성: 스네이크 Neo — 클래식이 다시 태어났다. 반사신경과 전략의 대결, 브라우저에서 바로 플레이!"),
 'de': ("Bau mir ein Snake-Spiel und schreibe einen Werbetext dafür",
        "Klar! Hier die Kernlogik:",
        "Werbetext fertig: Snake Neo – der Klassiker ist zurück. Reaktion trifft Strategie. Sofort im Browser spielbar!"),
 'fr': ("Crée-moi un jeu Snake et rédige un texte promo",
        "Bien sûr ! Voici la logique principale :",
        "Texte promo prêt : Snake Neo – le classique renaît. Réflexes contre stratégie. Jouez gratuitement dans votre navigateur !"),
 'es': ("Hazme un juego de la serpiente y escribe un texto promocional",
        "¡Claro! Aquí está la lógica principal:",
        "Texto listo: Snake Neo — el clásico renace. Reflejos contra estrategia. ¡Juega gratis en tu navegador!"),
 'pt': ("Crie um jogo da cobrinha e escreva um texto promocional",
        "Claro! Aqui está a lógica principal:",
        "Texto pronto: Snake Neo — o clássico renasce. Reflexos contra estratégia. Jogue grátis no navegador!"),
 'ru': ("Сделай игру «Змейка» и напиши промо-текст",
        "Конечно! Вот основная логика:",
        "Промо-текст готов: Змейка Neo — классика возрождается. Реакция против стратегии. Играй бесплатно в браузере!"),
 'ar': ("اصنع لعبة الثعبان واكتب نصاً ترويجياً لها",
        "بالتأكيد! هذا هو المنطق الأساسي:",
        "النص الترويجي جاهز: ثعبان نيو — الكلاسيكية تعود من جديد. سرعة البديهة ضد الاستراتيجية. العب مجاناً في متصفحك!"),
}

NEW_CODE = "function step(){const h={x:snake[0].x+dir.x,y:snake[0].y+dir.y};snake.unshift(h);if(h.x===food.x&&h.y===food.y)food=spawn();else snake.pop()}"
OLD_CODE = "def greet(name):\\n    return f\\'Hello, {name}!\\'"

DARK_CSS = ("html.dark img.micon[src*=\"/openai.\"]{filter:invert(1) brightness(1.15);background:transparent}"
            "html.dark #mIcon img[src*=\"/openai.\"]{filter:invert(1) brightness(1.15)}"
            ".demo-shot img[src*=\"/openai.\"]{filter:invert(1) brightness(1.15)}")

OLD_MIC = """function toggleMic(){
 if(!SR){alert(window.LIC_I18N.mic);return}
 if(micOn){rec.stop();return}
 rec=new SR();rec.lang=SR_LOCALE[document.documentElement.lang.slice(0,2)]||'en-US';
 rec.interimResults=true;rec.continuous=false;
 rec.onresult=e=>{let s='';for(const r of e.results)s+=r[0].transcript;document.getElementById('input').value=s};
 rec.onend=()=>{micOn=false;const b=document.getElementById('micBtn');if(b)b.style.background=''};
 rec.onerror=rec.onend;
 rec.start();micOn=true;document.getElementById('micBtn').style.background='#f1ebff';
}"""
NEW_MIC = """function toggleMic(){
 if(!SR){alert(window.LIC_I18N.mic);return}
 if(micOn){micOn=false;try{rec.stop()}catch(x){}const b=document.getElementById('micBtn');if(b)b.style.background='';return}
 rec=new SR();rec.lang=SR_LOCALE[document.documentElement.lang.slice(0,2)]||'en-US';
 rec.interimResults=true;rec.continuous=true;
 rec.onresult=e=>{let s='';for(const r of e.results)s+=r[0].transcript;document.getElementById('input').value=s};
 rec.onend=()=>{if(micOn){try{rec.start()}catch(x){}}else{micOn=false;const b=document.getElementById('micBtn');if(b)b.style.background=''}};
 rec.onerror=e=>{if(e&&(e.error==='not-allowed'||e.error==='service-not-allowed')){micOn=false;const b=document.getElementById('micBtn');if(b)b.style.background=''}};
 rec.start();micOn=true;document.getElementById('micBtn').style.background='#f1ebff';
}"""

report = []

# ================= APP PAGES =================
for lang in APP_PAGES:
    fn = 'app/index.html' if lang == 'en' else 'app/%s.html' % lang
    s = open(fn, encoding='utf-8').read()
    orig = s
    ok = []

    # 1. remove gallery with 3 photos
    n = len(re.findall(r'<section class="sect" id="gal">.*?</section>', s))
    s = re.sub(r'<section class="sect" id="gal">.*?</section>', '', s, count=1)
    ok.append(('gal-removed', n == 1))

    # 4. demo conversation -> game + product
    q, a1, a2 = DEMO['en' if lang == 'index' else lang]
    s2 = re.sub(r'"d_q": "[^"]*"', '"d_q": "%s"' % q, s, count=1)
    ok.append(('d_q', s2 != s)); s = s2
    s2 = re.sub(r'"d_a1": "[^"]*"', '"d_a1": "%s"' % a1, s, count=1)
    ok.append(('d_a1', s2 != s)); s = s2
    s2 = re.sub(r'"d_a2": "[^"]*"', '"d_a2": "%s"' % a2, s, count=1)
    ok.append(('d_a2', s2 != s)); s = s2
    # code snippet + meta model
    if OLD_CODE in s:
        s = s.replace(OLD_CODE, NEW_CODE, 1); ok.append(('code', True))
    else:
        ok.append(('code', False))
    s2 = s.replace('deepseek-chat-v4 · ~$0.00012 · 0.0s', 'gpt-5.2 · ~$0.00012 · 0.0s', 1)
    ok.append(('meta', s2 != s)); s = s2

    # 5. GPT icon dark variants
    anchor = 'html.dark .micon{background:#f1f5f9;border-radius:7px}'
    if anchor in s and 'demo-shot img[src*="/openai."]' not in s:
        s = s.replace(anchor, anchor + DARK_CSS, 1); ok.append(('gpt-dark', True))
    else:
        ok.append(('gpt-dark', False))

    # 7. remove calculator module (section + render call)
    s2 = s.replace('<section class="sect" id="calc"></section>', '', 1)
    ok.append(('calc-section', s2 != s)); s = s2
    s2 = s.replace('function renderXAll(){renderCalc();renderCmpTable();renderFaqX()}',
                   'function renderXAll(){renderCmpTable();renderFaqX()}', 1)
    ok.append(('calc-call', s2 != s)); s = s2

    # 8. continuous dictation
    if OLD_MIC in s:
        s = s.replace(OLD_MIC, NEW_MIC, 1); ok.append(('dictation', True))
    else:
        ok.append(('dictation', False))

    # 10. footer language switcher clickable
    s2 = s.replace('.lang-sw{position:absolute;top:18px;right:76px;z-index:6}',
                   '.lang-sw{position:relative;display:inline-block;z-index:6}', 1)
    ok.append(('langsw', s2 != s)); s = s2

    # version bump
    s2 = re.sub(r"OP_VER='[^']*'", "OP_VER='v20261205-1'", s, count=1)
    ok.append(('opver', s2 != s)); s = s2

    if s != orig:
        open(fn, 'w', encoding='utf-8').write(s)
    bad = [k for k, v in ok if not v]
    report.append((fn, 'OK' if not bad else 'MISS:' + ','.join(bad)))

# ================= LANDING PAGES =================
LAND_MODELS = {
 'en': [("GPT-5.2","OpenAI flagship, strongest reasoning","$0.25 / 1M in","$2.00 / 1M out","Chat, writing, complex reasoning"),
        ("Claude Opus 4.6","Anthropic flagship for coding & agents","$5 / 1M in","$25 / 1M out","Coding, agents, long documents"),
        ("Gemini 3 Pro","Google multimodal, 1M context","$1.25 / 1M in","$10 / 1M out","Image+text, very long inputs"),
        ("DeepSeek V4","Best value per dollar","$0.25 / 1M in","$0.95 / 1M out","Everyday chat, batch jobs"),
        ("Qwen 3 Max","Alibaba flagship, multilingual","$0.26 / 1M in","$0.78 / 1M out","Multilingual support, content gen"),
        ("Kimi K2","Long-context agentic model","$0.63 / 1M in","$3.50 / 1M out","Long documents, agentic tasks")],
 'zh': [("GPT-5.2","OpenAI 旗舰，综合推理最强","$0.25 / 百万输入","$2.00 / 百万输出","日常对话、写作、复杂推理"),
        ("Claude Opus 4.6","Anthropic 旗舰，编程与智能体","$5 / 百万输入","$25 / 百万输出","写代码、智能体、长文档"),
        ("Gemini 3 Pro","谷歌多模态，超长上下文","$1.25 / 百万输入","$10 / 百万输出","图文混合、超长输入"),
        ("DeepSeek V4","同价位性价比最高","$0.25 / 百万输入","$0.95 / 百万输出","日常对话、批量任务"),
        ("Qwen 3 Max","阿里旗舰，多语言均衡","$0.26 / 百万输入","$0.78 / 百万输出","多语言支持、内容生成"),
        ("Kimi K2","长上下文智能体模型","$0.63 / 百万输入","$3.50 / 百万输出","长文档、智能体任务")],
 'ja': [("GPT-5.2","OpenAIの旗艦、推論力が最強クラス","$0.25 / 100万入力","$2.00 / 100万出力","日常会話・執筆・複雑な推論"),
        ("Claude Opus 4.6","Anthropicの旗艦、コードとエージェント","$5 / 100万入力","$25 / 100万出力","コーディング・エージェント・長文"),
        ("Gemini 3 Pro","Googleのマルチモーダル、長文コンテキスト","$1.25 / 100万入力","$10 / 100万出力","画像+テキスト・超長文入力"),
        ("DeepSeek V4","コスパ最高峰","$0.25 / 100万入力","$0.95 / 100万出力","日常チャット・バッチ処理"),
        ("Qwen 3 Max","Alibabaの旗艦、多言語対応","$0.26 / 100万入力","$0.78 / 100万出力","多言語・コンテンツ生成"),
        ("Kimi K2","長文コンテキストのエージェント模型","$0.63 / 100万入力","$3.50 / 100万出力","長文書類・エージェント作業")],
 'ko': [("GPT-5.2","OpenAI 플래그십, 최강 추론","$0.25 / 100만 입력","$2.00 / 100만 출력","일상 대화, 글쓰기, 복잡한 추론"),
        ("Claude Opus 4.6","Anthropic 플래그십, 코딩·에이전트","$5 / 100만 입력","$25 / 100만 출력","코딩, 에이전트, 긴 문서"),
        ("Gemini 3 Pro","구글 멀티모달, 긴 컨텍스트","$1.25 / 100만 입력","$10 / 100만 출력","이미지+텍스트, 초장문 입력"),
        ("DeepSeek V4","가성비 최고","$0.25 / 100만 입력","$0.95 / 100만 출력","일상 채팅, 배치 작업"),
        ("Qwen 3 Max","알리바바 플래그십, 다국어","$0.26 / 100만 입력","$0.78 / 100만 출력","다국어 지원, 콘텐츠 생성"),
        ("Kimi K2","긴 컨텍스트 에이전트 모델","$0.63 / 100만 입력","$3.50 / 100만 출력","긴 문서, 에이전트 작업")],
 'de': [("GPT-5.2","OpenAI-Flaggschiff, stärkstes Reasoning","$0.25 / 1M in","$2.00 / 1M out","Chat, Texte, komplexe Analyse"),
        ("Claude Opus 4.6","Anthropic-Flaggschiff für Code & Agents","$5 / 1M in","$25 / 1M out","Coding, Agents, lange Dokumente"),
        ("Gemini 3 Pro","Google multimodal, langer Kontext","$1.25 / 1M in","$10 / 1M out","Bild+Text, sehr lange Eingaben"),
        ("DeepSeek V4","Bester Preis pro Dollar","$0.25 / 1M in","$0.95 / 1M out","Alltags-Chat, Batch-Jobs"),
        ("Qwen 3 Max","Alibaba-Flaggschiff, mehrsprachig","$0.26 / 1M in","$0.78 / 1M out","Mehrsprachigkeit, Content-Erstellung"),
        ("Kimi K2","Langkontext-Agentenmodell","$0.63 / 1M in","$3.50 / 1M out","Lange Dokumente, Agenten-Aufgaben")],
 'fr': [("GPT-5.2","Fleuron OpenAI, raisonnement hors pair","$0.25 / 1M entrée","$2.00 / 1M sortie","Chat, rédaction, raisonnement complexe"),
        ("Claude Opus 4.6","Fleuron Anthropic pour code et agents","$5 / 1M entrée","$25 / 1M sortie","Code, agents, longs documents"),
        ("Gemini 3 Pro","Google multimodal, long contexte","$1.25 / 1M entrée","$10 / 1M sortie","Image+texte, très longues entrées"),
        ("DeepSeek V4","Meilleur rapport qualité-prix","$0.25 / 1M entrée","$0.95 / 1M sortie","Chat quotidien, tâches en lot"),
        ("Qwen 3 Max","Fleuron Alibaba, multilingue","$0.26 / 1M entrée","$0.78 / 1M sortie","Support multilingue, génération de contenu"),
        ("Kimi K2","Modèle agent à long contexte","$0.63 / 1M entrée","$3.50 / 1M sortie","Longs documents, tâches d'agent")],
 'es': [("GPT-5.2","Buque insignia de OpenAI, el mejor razonamiento","$0.25 / 1M entrada","$2.00 / 1M salida","Chat, redacción, razonamiento complejo"),
        ("Claude Opus 4.6","Buque insignia de Anthropic para código y agentes","$5 / 1M entrada","$25 / 1M salida","Código, agentes, documentos largos"),
        ("Gemini 3 Pro","Google multimodal, contexto largo","$1.25 / 1M entrada","$10 / 1M salida","Imagen+texto, entradas muy largas"),
        ("DeepSeek V4","La mejor relación calidad-precio","$0.25 / 1M entrada","$0.95 / 1M salida","Chat diario, trabajos por lotes"),
        ("Qwen 3 Max","Buque insignia de Alibaba, multilingüe","$0.26 / 1M entrada","$0.78 / 1M salida","Soporte multilingüe, generación de contenido"),
        ("Kimi K2","Modelo agente de contexto largo","$0.63 / 1M entrada","$3.50 / 1M salida","Documentos largos, tareas de agente")],
 'pt': [("GPT-5.2","Carro-chefe da OpenAI, raciocínio máximo","$0.25 / 1M entrada","$2.00 / 1M saída","Chat, redação, raciocínio complexo"),
        ("Claude Opus 4.6","Carro-chefe da Anthropic para código e agentes","$5 / 1M entrada","$25 / 1M saída","Código, agentes, documentos longos"),
        ("Gemini 3 Pro","Google multimodal, contexto longo","$1.25 / 1M entrada","$10 / 1M saída","Imagem+texto, entradas muito longas"),
        ("DeepSeek V4","Melhor custo-benefício","$0.25 / 1M entrada","$0.95 / 1M saída","Chat diário, tarefas em lote"),
        ("Qwen 3 Max","Carro-chefe da Alibaba, multilíngue","$0.26 / 1M entrada","$0.78 / 1M saída","Suporte multilíngue, geração de conteúdo"),
        ("Kimi K2","Modelo agente de contexto longo","$0.63 / 1M entrada","$3.50 / 1M saída","Documentos longos, tarefas de agente")],
 'ru': [("GPT-5.2","Флагман OpenAI, сильнейший в рассуждениях","$0.25 / 1 млн ввод","$2.00 / 1 млн вывод","Чат, тексты, сложные задачи"),
        ("Claude Opus 4.6","Флагман Anthropic: код и агенты","$5 / 1 млн ввод","$25 / 1 млн вывод","Код, агенты, длинные документы"),
        ("Gemini 3 Pro","Мультимодальный Google, длинный контекст","$1.25 / 1 млн ввод","$10 / 1 млн вывод","Изображения+текст, длинный ввод"),
        ("DeepSeek V4","Лучшая цена за качество","$0.25 / 1 млн ввод","$0.95 / 1 млн вывод","Обычный чат, пакетные задачи"),
        ("Qwen 3 Max","Флагман Alibaba, мультиязычный","$0.26 / 1 млн ввод","$0.78 / 1 млн вывод","Мультиязычность, генерация контента"),
        ("Kimi K2","Модель-агент с длинным контекстом","$0.63 / 1 млн ввод","$3.50 / 1 млн вывод","Длинные документы, агентские задачи")],
 'ar': [("GPT-5.2","رائد OpenAI، الأقوى في الاستدلال","$0.25 / مليون إدخال","$2.00 / مليون إخراج","محادثة، كتابة، استدلال معقد"),
        ("Claude Opus 4.6","رائد Anthropic للبرمجة والوكلاء","$5 / مليون إدخال","$25 / مليون إخراج","برمجة، وكلاء، مستندات طويلة"),
        ("Gemini 3 Pro","جوجل متعدد الوسائط، سياق طويل","$1.25 / مليون إدخال","$10 / مليون إخراج","صورة+نص، مدخلات طويلة جداً"),
        ("DeepSeek V4","أفضل قيمة مقابل السعر","$0.25 / مليون إدخال","$0.95 / مليون إخراج","محادثة يومية، مهام دفعية"),
        ("Qwen 3 Max","رائد Alibaba، متعدد اللغات","$0.26 / مليون إدخال","$0.78 / مليون إخراج","دعم متعدد اللغات، توليد المحتوى"),
        ("Kimi K2","نموذج وكيل بسياق طويل","$0.63 / مليون إدخال","$3.50 / مليون إخراج","مستندات طويلة، مهام الوكلاء")],
}

def models_js(models):
    lines = ['const MODELS=[']
    for n, d, i, o, f in models:
        lines.append(' {n:"%s",d:"%s",in:"%s",out:"%s",fit:"%s"},' % (n, d, i, o, f))
    lines[-1] = lines[-1][:-1]  # drop trailing comma on last entry
    lines.append('];')
    return '\n'.join(lines)

for lang in LAND_PAGES:
    fn = 'index.html' if lang == 'en' else '%s/index.html' % lang
    s = open(fn, encoding='utf-8').read()
    orig = s
    ok = []

    # 2. chips upgrade
    m = re.search(r'const MODELS=\[.*?\n\];', s, re.S)
    if m:
        s = s[:m.start()] + models_js(LAND_MODELS[lang]) + s[m.end():]
        ok.append(('chips', True))
    else:
        ok.append(('chips', False))
    s = s.replace('prices checked 2026-12-04', 'prices checked 2026-12-05', 1)

    # 7. remove calculator: nav link, hero ghost button, section, JS
    s2 = re.sub(r'\s*<a href="#calc">[^<]*</a>', '', s, count=1)
    ok.append(('calc-nav', s2 != s)); s = s2
    s2 = re.sub(r'\s*<a href="#calc" class="btn btn-ghost">[^<]*</a>', '', s, count=1)
    ok.append(('calc-btn', s2 != s)); s = s2
    s2 = re.sub(r'<section id="calc"[^>]*>.*?</section>\n*', '', s, count=1)
    ok.append(('calc-section', s2 != s)); s = s2
    s2 = re.sub(r'/\* Calculator: single-side estimate.*?\ncalc\(\);\n', '', s, count=1, flags=re.S)
    ok.append(('calc-js', s2 != s)); s = s2

    if s != orig:
        open(fn, 'w', encoding='utf-8').write(s)
    bad = [k for k, v in ok if not v]
    report.append((fn, 'OK' if not bad else 'MISS:' + ','.join(bad)))

for fn, st in report:
    print(fn, st)
