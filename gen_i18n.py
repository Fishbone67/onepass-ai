# -*- coding: utf-8 -*-
"""Generate localized index.html for OnePass AI (i18n revamp 2026-12-04).
Facts (prices, model list, discount figures) are identical across languages; only prose is translated."""
import os, json

BASE = "https://fishbone67.github.io/onepass-ai"
LANGS = ["en","zh","es","pt","ru","ar","ja","ko","de","fr"]
HREFLANG = {"en":"en","zh":"zh-CN","es":"es","pt":"pt","ru":"ru","ar":"ar","ja":"ja","ko":"ko","de":"de","fr":"fr"}
DIRS = {"ar":"rtl"}

T = {}

T["en"] = dict(
 title="OnePass AI — One API for Every Major LLM",
 desc="OnePass AI aggregates GPT, Claude, Gemini, DeepSeek and more into one API: unified billing, automatic failover, pay-as-you-go. Save up to 50% on model costs.",
 ogdesc="Access GPT, Claude, Gemini, DeepSeek and 400+ models through one API. Unified billing, automatic failover, pay-as-you-go. Save up to 50%.",
 twdesc="One API for GPT, Claude, Gemini, DeepSeek and more. Pay as you go, save up to 50%.",
 nav_models="Models", nav_calc="Calculator", nav_pricing="Pricing", nav_faq="FAQ", nav_cta="Get Started Free",
 pill="⚡ One API Key for Every Major LLM",
 h1a="Stop juggling model accounts.", h1b="One endpoint. Every model.",
 sub="OnePass AI brings GPT, Claude, Gemini, DeepSeek, Qwen and more into a single API: unified billing, automatic failover, pay-as-you-go. Less plumbing for developers, up to 50% lower model costs.",
 btn1="Start Free — 50K Tokens", btn2="Calculate Your Savings",
 k_models="Model Wall", h2_models="Tap a model to see live pricing",
 lbl_in="Input price", lbl_out="Output price", lbl_fit="Best for", lbl_fail="Failover", fail_val="Automatic backup ✓",
 m=[["GPT Series","OpenAI flagship, strongest general reasoning","$2.50 / 1M in (GPT-4o)","$10 / 1M out","Complex reasoning, code, agents"],
    ["Claude Series","Excels at long context and code","$3 / 1M in (Sonnet)","$15 / 1M out","Long-document analysis, coding"],
    ["Gemini Series","Multimodal with ultra-long context","$0.30–1.25 / 1M in (Flash / Pro)","$2.50–10 / 1M out","Image+text, very long inputs"],
    ["DeepSeek","Best value per dollar","from $0.14 / 1M in","from $0.28 / 1M out","Everyday chat, batch jobs"],
    ["Qwen","Reliable multilingual performance","from $0.12 / 1M in","from $0.30 / 1M out","Multilingual support, content gen"],
    ["Llama / Open Source","Preferred for private deployment","Priced per deployment","Priced per deployment","Data-sensitive, custom builds"]],
 k_calc="Cost Calculator", h2_calc="How much would OnePass AI save you?",
 lbl_type="Your application type",
 opt_chat="Chatbot / customer support (conversation-heavy)", opt_agent="AI agents / automation (tool-call heavy)", opt_gen="Content generation / batch copywriting (long-form)",
 lbl_vol="Monthly calls (10k calls)", lbl_tok="Avg input + output tokens per call (thousands)",
 out_direct="Direct from vendor · est. monthly", out_one="Via OnePass AI · est. monthly",
 save_note="Estimate based on GPT-4o vendor list pricing · actual billing applies once live billing is connected",
 k_price="Pricing", h2_price="Pay as you go. No subscription lock-in.",
 p1name="Starter", p1f=["50K free tokens on signup","All major models included","Standard concurrency","Community support"], b1="Start Free",
 p2name="Pay-as-you-go", p2sub="only pay for what you use", p2f=["From 30–50% off vendor list price","Automatic failover, zero downtime","Usage reports & budget alerts","Invoices & statements"], b2="Add Credits",
 p3name="Enterprise", p3price="Contact us", p3f=["Dedicated capacity & concurrency","Private / on-prem model access","SLA & security audit","Dedicated success manager"], b3="Book a Call",
 k_faq="FAQ", h2_faq="You might be wondering",
 faq=[["How can OnePass AI be cheaper than going direct?","We pool bulk quotas and free-tier capacity across channels and route intelligently between equivalent models, passing the savings on to you."],
      ["What happens when a model goes down?","Nothing you will notice. Requests automatically fail over to an equivalent backup model, so your service keeps running."],
      ["Is my data safe?","By default we do not store request content — only metering data such as call counts and latency. Enterprise plans can opt into private deployment and audit logs."],
      ["How do I integrate?","We are OpenAI-API compatible: point your base_url at OnePass AI, drop in your key, and existing code works with almost zero changes."]],
 footer="© 2026 OnePass AI · One endpoint for every major LLM",
 lang_label="Language",
 toast1="You are on the early access list (demo)", toast2="Added to early access (demo)", toast3="Top-up opens soon (demo)", toast4="Noted — we will reach out (demo)",
)

T["zh"] = dict(
 title="OnePass AI — 一个 API 接入所有主流大模型",
 desc="OnePass AI 将 GPT、Claude、Gemini、DeepSeek 等模型聚合为一个 API：统一计费、自动故障切换、按量付费。模型成本最高省 50%。",
 ogdesc="一个 API 调用 GPT、Claude、Gemini、DeepSeek 等 400+ 模型。统一计费、自动故障切换、按量付费，最高省 50%。",
 twdesc="一个 API 接入 GPT、Claude、Gemini、DeepSeek 等。按量付费，最高省 50%。",
 nav_models="模型", nav_calc="计算器", nav_pricing="价格", nav_faq="常见问题", nav_cta="免费开始",
 pill="⚡ 一把 API Key，通连所有主流大模型",
 h1a="别再来回切换模型账号了。", h1b="一个接口，全部模型。",
 sub="OnePass AI 把 GPT、Claude、Gemini、DeepSeek、Qwen 等模型收进同一个 API：统一计费、自动故障切换、按量付费。开发者少写胶水代码，模型成本最高降 50%。",
 btn1="免费开始 — 5 万 Token", btn2="算算能省多少",
 k_models="模型墙", h2_models="点一个模型，看实时价格",
 lbl_in="输入价格", lbl_out="输出价格", lbl_fit="适用场景", lbl_fail="故障切换", fail_val="自动备用通道 ✓",
 m=[["GPT 系列","OpenAI 旗舰，通用推理能力最强","$2.50 / 百万输入（GPT-4o）","$10 / 百万输出","复杂推理、代码、智能体"],
    ["Claude 系列","长上下文与代码见长","$3 / 百万输入（Sonnet）","$15 / 百万输出","长文档分析、编程"],
    ["Gemini 系列","多模态，超长上下文","$0.30–1.25 / 百万输入（Flash / Pro）","$2.50–10 / 百万输出","图文混合、超长输入"],
    ["DeepSeek","性价比之王","低至 $0.14 / 百万输入","低至 $0.28 / 百万输出","日常对话、批量任务"],
    ["Qwen","多语言表现稳定","低至 $0.12 / 百万输入","低至 $0.30 / 百万输出","多语言支持、内容生成"],
    ["Llama / 开源","私有部署首选","按部署定价","按部署定价","数据敏感、定制化场景"]],
 k_calc="成本计算器", h2_calc="用 OnePass AI 能省多少？",
 lbl_type="你的应用类型",
 opt_chat="聊天机器人 / 客服（对话密集）", opt_agent="AI 智能体 / 自动化（工具调用密集）", opt_gen="内容生成 / 批量文案（长文本）",
 lbl_vol="每月调用次数（万次）", lbl_tok="每次调用平均输入+输出 Token（千）",
 out_direct="直连厂商 · 每月估算", out_one="经 OnePass AI · 每月估算",
 save_note="基于 GPT-4o 厂商牌价估算 · 正式计费接入后按实际账单为准",
 k_price="价格", h2_price="按量付费，无订阅捆绑。",
 p1name="入门版", p1f=["注册即送 5 万免费 Token","包含所有主流模型","标准并发","社区支持"], b1="免费开始",
 p2name="按量付费", p2sub="用多少付多少", p2f=["厂商牌价 3–5 折起","自动故障切换，零停机","用量报表与预算提醒","发票与对账单"], b2="充值",
 p3name="企业版", p3price="联系我们", p3f=["专属容量与并发","私有化 / 本地模型接入","SLA 与安全审计","专属客户成功经理"], b3="预约洽谈",
 k_faq="常见问题", h2_faq="你可能想问",
 faq=[["OnePass AI 为什么比直连便宜？","我们把各渠道的批量额度和免费层容量汇聚起来，在等价模型之间智能路由，把省下的钱让给你。"],
      ["模型挂了怎么办？","你完全感觉不到。请求会自动切换到等价的备用模型，你的服务照常运行。"],
      ["我的数据安全吗？","默认我们不存储请求内容——只记录调用量、延迟等计量数据。企业版可选私有化部署和审计日志。"],
      ["怎么接入？","兼容 OpenAI API：把 base_url 指向 OnePass AI，填上你的 Key，现有代码几乎零改动即可运行。"]],
 footer="© 2026 OnePass AI · 一个接口，通连所有主流大模型",
 lang_label="语言",
 toast1="已加入抢先体验名单（演示）", toast2="已加入抢先体验（演示）", toast3="充值功能即将开放（演示）", toast4="已记录——我们会尽快联系你（演示）",
)

T["es"] = dict(
 title="OnePass AI — Una API para todos los grandes modelos",
 desc="OnePass AI reúne GPT, Claude, Gemini, DeepSeek y más en una sola API: facturación unificada, conmutación automática y pago por uso. Ahorra hasta un 50% en costos de modelos.",
 ogdesc="Accede a GPT, Claude, Gemini, DeepSeek y más de 400 modelos con una sola API. Facturación unificada, conmutación automática, pago por uso. Ahorra hasta un 50%.",
 twdesc="Una API para GPT, Claude, Gemini, DeepSeek y más. Paga por uso y ahorra hasta un 50%.",
 nav_models="Modelos", nav_calc="Calculadora", nav_pricing="Precios", nav_faq="Preguntas", nav_cta="Empieza gratis",
 pill="⚡ Una sola clave de API para todos los grandes modelos",
 h1a="Deja de cambiar de cuenta en cada modelo.", h1b="Un endpoint. Todos los modelos.",
 sub="OnePass AI reúne GPT, Claude, Gemini, DeepSeek, Qwen y más en una sola API: facturación unificada, conmutación automática y pago por uso. Menos trabajo de integración y hasta un 50% menos en costos de modelos.",
 btn1="Empieza gratis — 50 000 tokens", btn2="Calcula tu ahorro",
 k_models="Muro de modelos", h2_models="Toca un modelo para ver precios en vivo",
 lbl_in="Precio de entrada", lbl_out="Precio de salida", lbl_fit="Ideal para", lbl_fail="Conmutación", fail_val="Respaldo automático ✓",
 m=[["Serie GPT","Buque insignia de OpenAI, el mejor razonamiento general","$2.50 / 1M de entrada (GPT-4o)","$10 / 1M de salida","Razonamiento complejo, código, agentes"],
    ["Serie Claude","Sobresale en contexto largo y código","$3 / 1M de entrada (Sonnet)","$15 / 1M de salida","Análisis de documentos largos, programación"],
    ["Serie Gemini","Multimodal con contexto ultralargo","$0.30–1.25 / 1M de entrada (Flash / Pro)","$2.50–10 / 1M de salida","Imagen+texto, entradas muy largas"],
    ["DeepSeek","La mejor relación calidad-precio","desde $0.14 / 1M de entrada","desde $0.28 / 1M de salida","Chat diario, trabajos por lotes"],
    ["Qwen","Rendimiento multilingüe confiable","desde $0.12 / 1M de entrada","desde $0.30 / 1M de salida","Soporte multilingüe, generación de contenido"],
    ["Llama / Código abierto","Preferido para despliegue privado","Precio por despliegue","Precio por despliegue","Datos sensibles, proyectos a medida"]],
 k_calc="Calculadora de costos", h2_calc="¿Cuánto ahorrarías con OnePass AI?",
 lbl_type="Tipo de aplicación",
 opt_chat="Chatbot / atención al cliente (mucho diálogo)", opt_agent="Agentes de IA / automatización (muchas llamadas a herramientas)", opt_gen="Generación de contenido / redacción por lotes (textos largos)",
 lbl_vol="Llamadas mensuales (en 10 000)", lbl_tok="Tokens promedio de entrada + salida por llamada (miles)",
 out_direct="Directo del proveedor · estimado mensual", out_one="Vía OnePass AI · estimado mensual",
 save_note="Estimación basada en precios de lista de GPT-4o · la facturación real aplica al conectar el cobro en vivo",
 k_price="Precios", h2_price="Pago por uso. Sin suscripciones forzosas.",
 p1name="Inicial", p1f=["50 000 tokens gratis al registrarte","Todos los modelos principales","Concurrencia estándar","Soporte de la comunidad"], b1="Empieza gratis",
 p2name="Pago por uso", p2sub="solo pagas lo que usas", p2f=["Desde 30–50% de descuento sobre la lista del proveedor","Conmutación automática, cero caídas","Informes de uso y alertas de presupuesto","Facturas y estados de cuenta"], b2="Agregar saldo",
 p3name="Empresarial", p3price="Contáctanos", p3f=["Capacidad y concurrencia dedicadas","Acceso privado o local a modelos","SLA y auditoría de seguridad","Gerente de éxito dedicado"], b3="Agendar llamada",
 k_faq="Preguntas frecuentes", h2_faq="Quizás te preguntes",
 faq=[["¿Cómo puede OnePass AI ser más barato que ir directo?","Agrupamos cuotas mayoristas y capacidad de niveles gratuitos entre canales, y enrutamos con inteligencia entre modelos equivalentes para transferirte el ahorro."],
      ["¿Qué pasa si un modelo se cae?","No lo notarás. Las solicitudes conmutan automáticamente a un modelo de respaldo equivalente, así tu servicio sigue funcionando."],
      ["¿Mis datos están seguros?","Por defecto no almacenamos el contenido de las solicitudes: solo métricas como número de llamadas y latencia. Los planes empresariales pueden optar por despliegue privado y registros de auditoría."],
      ["¿Cómo me integro?","Somos compatibles con la API de OpenAI: apunta tu base_url a OnePass AI, agrega tu clave y tu código existente funciona casi sin cambios."]],
 footer="© 2026 OnePass AI · Un endpoint para todos los grandes modelos",
 lang_label="Idioma",
 toast1="Estás en la lista de acceso anticipado (demo)", toast2="Añadido al acceso anticipado (demo)", toast3="La recarga se abre pronto (demo)", toast4="Anotado — te contactaremos (demo)",
)

T["pt"] = dict(
 title="OnePass AI — Uma API para todos os grandes modelos",
 desc="OnePass AI reúne GPT, Claude, Gemini, DeepSeek e mais em uma única API: faturamento unificado, failover automático e pagamento por uso. Economize até 50% nos custos de modelos.",
 ogdesc="Acesse GPT, Claude, Gemini, DeepSeek e mais de 400 modelos com uma API. Faturamento unificado, failover automático, pagamento por uso. Economize até 50%.",
 twdesc="Uma API para GPT, Claude, Gemini, DeepSeek e mais. Pague conforme usar, economize até 50%.",
 nav_models="Modelos", nav_calc="Calculadora", nav_pricing="Preços", nav_faq="Dúvidas", nav_cta="Comece grátis",
 pill="⚡ Uma chave de API para todos os grandes modelos",
 h1a="Pare de trocar de conta a cada modelo.", h1b="Um endpoint. Todos os modelos.",
 sub="OnePass AI reúne GPT, Claude, Gemini, DeepSeek, Qwen e mais em uma única API: faturamento unificado, failover automático e pagamento por uso. Menos trabalho de integração e até 50% menos nos custos de modelos.",
 btn1="Comece grátis — 50 mil tokens", btn2="Calcule sua economia",
 k_models="Mural de modelos", h2_models="Toque em um modelo para ver preços em tempo real",
 lbl_in="Preço de entrada", lbl_out="Preço de saída", lbl_fit="Ideal para", lbl_fail="Failover", fail_val="Backup automático ✓",
 m=[["Série GPT","Carro-chefe da OpenAI, melhor raciocínio geral","$2.50 / 1M de entrada (GPT-4o)","$10 / 1M de saída","Raciocínio complexo, código, agentes"],
    ["Série Claude","Destaca-se em contexto longo e código","$3 / 1M de entrada (Sonnet)","$15 / 1M de saída","Análise de documentos longos, programação"],
    ["Série Gemini","Multimodal com contexto ultralongo","$0.30–1.25 / 1M de entrada (Flash / Pro)","$2.50–10 / 1M de saída","Imagem+texto, entradas muito longas"],
    ["DeepSeek","Melhor custo-benefício","a partir de $0.14 / 1M de entrada","a partir de $0.28 / 1M de saída","Conversas do dia a dia, tarefas em lote"],
    ["Qwen","Desempenho multilíngue confiável","a partir de $0.12 / 1M de entrada","a partir de $0.30 / 1M de saída","Suporte multilíngue, geração de conteúdo"],
    ["Llama / Código aberto","Preferido para implantação privada","Preço por implantação","Preço por implantação","Dados sensíveis, projetos sob medida"]],
 k_calc="Calculadora de custos", h2_calc="Quanto você economizaria com a OnePass AI?",
 lbl_type="Tipo de aplicação",
 opt_chat="Chatbot / atendimento ao cliente (muitas conversas)", opt_agent="Agentes de IA / automação (muitas chamadas de ferramentas)", opt_gen="Geração de conteúdo / redação em lote (textos longos)",
 lbl_vol="Chamadas mensais (em 10 mil)", lbl_tok="Tokens médios de entrada + saída por chamada (milhares)",
 out_direct="Direto do fornecedor · estimativa mensal", out_one="Via OnePass AI · estimativa mensal",
 save_note="Estimativa com base nos preços de tabela do GPT-4o · a cobrança real vale quando o faturamento ao vivo for conectado",
 k_price="Preços", h2_price="Pague conforme usar. Sem assinatura obrigatória.",
 p1name="Inicial", p1f=["50 mil tokens grátis ao se cadastrar","Todos os modelos principais","Concorrência padrão","Suporte da comunidade"], b1="Comece grátis",
 p2name="Pagamento por uso", p2sub="pague só o que usar", p2f=["De 30–50% de desconto sobre a tabela do fornecedor","Failover automático, zero downtime","Relatórios de uso e alertas de orçamento","Faturas e extratos"], b2="Adicionar créditos",
 p3name="Empresarial", p3price="Fale conosco", p3f=["Capacidade e concorrência dedicadas","Acesso privado ou local a modelos","SLA e auditoria de segurança","Gerente de sucesso dedicado"], b3="Agendar chamada",
 k_faq="Perguntas frequentes", h2_faq="Você deve estar se perguntando",
 faq=[["Como a OnePass AI pode ser mais barata que ir direto à fonte?","Reunimos cotas atacadistas e capacidade de níveis gratuitos entre canais e fazemos roteamento inteligente entre modelos equivalentes, repassando a economia para você."],
      ["E se um modelo sair do ar?","Você não vai perceber. As requisições fazem failover automaticamente para um modelo de backup equivalente, e seu serviço continua rodando."],
      ["Meus dados estão seguros?","Por padrão não armazenamos o conteúdo das requisições — apenas métricas como contagem de chamadas e latência. Planos empresariais podem optar por implantação privada e logs de auditoria."],
      ["Como faço a integração?","Somos compatíveis com a API da OpenAI: aponte seu base_url para a OnePass AI, insira sua chave e seu código atual funciona com quase nenhuma alteração."]],
 footer="© 2026 OnePass AI · Um endpoint para todos os grandes modelos",
 lang_label="Idioma",
 toast1="Você está na lista de acesso antecipado (demo)", toast2="Adicionado ao acesso antecipado (demo)", toast3="Recarga em breve (demo)", toast4="Anotado — entraremos em contato (demo)",
)

T["ru"] = dict(
 title="OnePass AI — один API для всех крупных LLM",
 desc="OnePass AI объединяет GPT, Claude, Gemini, DeepSeek и другие в один API: единый биллинг, автоматическое переключение, оплата по факту. Экономия до 50% на стоимости моделей.",
 ogdesc="Доступ к GPT, Claude, Gemini, DeepSeek и 400+ моделям через один API. Единый биллинг, автоматическое переключение, оплата по факту. Экономия до 50%.",
 twdesc="Один API для GPT, Claude, Gemini, DeepSeek и других. Оплата по факту, экономия до 50%.",
 nav_models="Модели", nav_calc="Калькулятор", nav_pricing="Тарифы", nav_faq="Вопросы", nav_cta="Начать бесплатно",
 pill="⚡ Один API-ключ для всех крупных LLM",
 h1a="Хватит жонглировать аккаунтами моделей.", h1b="Одна точка входа. Все модели.",
 sub="OnePass AI объединяет GPT, Claude, Gemini, DeepSeek, Qwen и другие в единый API: единый биллинг, автоматическое переключение, оплата по факту. Меньше интеграционной работы и до 50% экономии на моделях.",
 btn1="Начать бесплатно — 50 тыс. токенов", btn2="Рассчитайте экономию",
 k_models="Стена моделей", h2_models="Нажмите на модель, чтобы увидеть актуальные цены",
 lbl_in="Цена входа", lbl_out="Цена выхода", lbl_fit="Лучше всего для", lbl_fail="Переключение", fail_val="Автоматический резерв ✓",
 m=[["Серия GPT","Флагман OpenAI, сильнейшее универсальное рассуждение","$2.50 / 1 млн входа (GPT-4o)","$10 / 1 млн выхода","Сложные рассуждения, код, агенты"],
    ["Серия Claude","Силён в длинном контексте и коде","$3 / 1 млн входа (Sonnet)","$15 / 1 млн выхода","Анализ длинных документов, программирование"],
    ["Серия Gemini","Мультимодальность с ультрадлинным контекстом","$0.30–1.25 / 1 млн входа (Flash / Pro)","$2.50–10 / 1 млн выхода","Изображения+текст, очень длинные вводы"],
    ["DeepSeek","Лучшая цена за доллар","от $0.14 / 1 млн входа","от $0.28 / 1 млн выхода","Повседневный чат, пакетные задачи"],
    ["Qwen","Стабильная многоязычность","от $0.12 / 1 млн входа","от $0.30 / 1 млн выхода","Многоязычная поддержка, генерация контента"],
    ["Llama / Open Source","Выбор для приватного развёртывания","Цена по развёртыванию","Цена по развёртыванию","Чувствительные данные, кастомные сборки"]],
 k_calc="Калькулятор затрат", h2_calc="Сколько вы сэкономите с OnePass AI?",
 lbl_type="Тип приложения",
 opt_chat="Чат-бот / поддержка клиентов (много диалогов)", opt_agent="ИИ-агенты / автоматизация (много вызовов инструментов)", opt_gen="Генерация контента / пакетные тексты (длинные тексты)",
 lbl_vol="Вызовы в месяц (десятки тысяч)", lbl_tok="Среднее входных + выходных токенов за вызов (тысяч)",
 out_direct="Напрямую у вендора · оценка за месяц", out_one="Через OnePass AI · оценка за месяц",
 save_note="Оценка на основе прейскуранта GPT-4o · реальный биллинг применяется после подключения живой оплаты",
 k_price="Тарифы", h2_price="Оплата по факту. Без обязательных подписок.",
 p1name="Стартовый", p1f=["50 тыс. бесплатных токенов при регистрации","Все основные модели","Стандартная конкурентность","Поддержка сообщества"], b1="Начать бесплатно",
 p2name="Оплата по факту", p2sub="платите только за использование", p2f=["От 30–50% ниже прейскуранта вендора","Автоматическое переключение, ноль простоя","Отчёты об использовании и лимитные оповещения","Счета и выписки"], b2="Пополнить",
 p3name="Корпоративный", p3price="Свяжитесь с нами", p3f=["Выделенные мощности и конкурентность","Приватный / локальный доступ к моделям","SLA и аудит безопасности","Персональный менеджер"], b3="Записаться на звонок",
 k_faq="Частые вопросы", h2_faq="Возможно, вы спросите",
 faq=[["Как OnePass AI может быть дешевле прямого подключения?","Мы объединяем оптовые квоты и бесплатные лимиты разных каналов и умно маршрутизируем запросы между эквивалентными моделями, передавая экономию вам."],
      ["Что будет, если модель упадёт?","Вы ничего не заметите. Запросы автоматически переключаются на эквивалентную резервную модель, и ваш сервис продолжает работать."],
      ["Безопасны ли мои данные?","По умолчанию мы не храним содержимое запросов — только метрики: число вызовов и задержку. Корпоративные тарифы могут включать приватное развёртывание и журналы аудита."],
      ["Как подключиться?","Мы совместимы с API OpenAI: направьте base_url на OnePass AI, вставьте свой ключ — и существующий код работает почти без изменений."]],
 footer="© 2026 OnePass AI · Одна точка входа для всех крупных LLM",
 lang_label="Язык",
 toast1="Вы в списке раннего доступа (демо)", toast2="Добавлено в ранний доступ (демо)", toast3="Пополнение скоро откроется (демо)", toast4="Записали — мы свяжемся с вами (демо)",
)

T["ar"] = dict(
 title="OnePass AI — واجهة API واحدة لكل النماذج الكبرى",
 desc="يجمع OnePass AI نماذج GPT وClaude وGemini وDeepSeek وغيرها في واجهة API واحدة: فوترة موحدة، وتحويل تلقائي عند الأعطال، ودفع حسب الاستخدام. وفّر حتى 50% من تكاليف النماذج.",
 ogdesc="اطلب GPT وClaude وGemini وDeepSeek وأكثر من 400 نموذج عبر واجهة API واحدة. فوترة موحدة، تحويل تلقائي، دفع حسب الاستخدام. وفّر حتى 50%.",
 twdesc="واجهة API واحدة لـ GPT وClaude وGemini وDeepSeek وغيرها. ادفع حسب الاستخدام ووفّر حتى 50%.",
 nav_models="النماذج", nav_calc="الحاسبة", nav_pricing="الأسعار", nav_faq="الأسئلة", nav_cta="ابدأ مجانًا",
 pill="⚡ مفتاح API واحد لكل النماذج الكبرى",
 h1a="كفّى عن التنقل بين حسابات النماذج.", h1b="نقطة وصول واحدة. كل النماذج.",
 sub="يجمع OnePass AI نماذج GPT وClaude وGemini وDeepSeek وQwen وغيرها في واجهة API واحدة: فوترة موحدة، وتحويل تلقائي عند الأعطال، ودفع حسب الاستخدام. جهد تكامل أقل وتكاليف نماذج أقل بنسبة تصل إلى 50%.",
 btn1="ابدأ مجانًا — 50 ألف توكن", btn2="احسب وفرك",
 k_models="جدار النماذج", h2_models="اضغط على نموذج لرؤية الأسعار المباشرة",
 lbl_in="سعر الإدخال", lbl_out="سعر الإخراج", lbl_fit="الأفضل لـ", lbl_fail="التحويل عند الأعطال", fail_val="نسخ احتياطي تلقائي ✓",
 m=[["سلسلة GPT","رائد OpenAI، الأقوى في الاستدلال العام","$2.50 / مليون إدخال (GPT-4o)","$10 / مليون إخراج","استدلال معقد، برمجة، وكلاء ذكاء"],
    ["سلسلة Claude","متميز في السياق الطويل والبرمجة","$3 / مليون إدخال (Sonnet)","$15 / مليون إخراج","تحليل المستندات الطويلة، البرمجة"],
    ["سلسلة Gemini","متعدد الوسائط بسياق فائق الطول","$0.30–1.25 / مليون إدخال (Flash / Pro)","$2.50–10 / مليون إخراج","صورة+نص، مدخلات طويلة جدًا"],
    ["DeepSeek","أفضل قيمة مقابل السعر","من $0.14 / مليون إدخال","من $0.28 / مليون إخراج","محادثات يومية، مهام دفعية"],
    ["Qwen","أداء متعدد اللغات موثوق","من $0.12 / مليون إدخال","من $0.30 / مليون إخراج","دعم متعدد اللغات، توليد المحتوى"],
    ["Llama / مفتوح المصدر","الخيار المفضل للنشر الخاص","السعر حسب النشر","السعر حسب النشر","بيانات حساسة، حلول مخصصة"]],
 k_calc="حاسبة التكاليف", h2_calc="كم ستوفر مع OnePass AI؟",
 lbl_type="نوع تطبيقك",
 opt_chat="روبوت محادثة / دعم العملاء (حوار كثيف)", opt_agent="وكلاء ذكاء اصطناعي / أتمتة (استدعاءات أدوات كثيفة)", opt_gen="توليد المحتوى / كتابة دفعية (نصوص طويلة)",
 lbl_vol="المكالمات الشهرية (بآلاف العشرة)", lbl_tok="متوسط التوكنات داخلة + خارجة لكل مكالمة (بآلاف)",
 out_direct="مباشرة من المزوّد · تقدير شهري", out_one="عبر OnePass AI · تقدير شهري",
 save_note="تقدير مبني على قائمة أسعار GPT-4o الرسمية · تُطبق الفوترة الفعلية عند تشغيل الدفع المباشر",
 k_price="الأسعار", h2_price="ادفع حسب الاستخدام. بلا اشتراك إلزامي.",
 p1name="المبتدئ", p1f=["50 ألف توكن مجاني عند التسجيل","جميع النماذج الرئيسية مشمولة","تزامن قياسي","دعم المجتمع"], b1="ابدأ مجانًا",
 p2name="دفع حسب الاستخدام", p2sub="تدفع فقط مقابل ما تستخدمه", p2f=["خصم من 30–50% عن قائمة المزوّد","تحويل تلقائي بلا توقف","تقارير الاستخدام وتنبيهات الميزانية","فواتير وكشوف حساب"], b2="إضافة رصيد",
 p3name="المؤسسات", p3price="تواصل معنا", p3f=["سعة وتزامن مخصصان","وصول خاص أو محلي للنماذج","اتفاقية مستوى خدمة وتدقيق أمني","مدير نجاح مخصص"], b3="احجز مكالمة",
 k_faq="الأسئلة الشائعة", h2_faq="ربما تتساءل",
 faq=[["كيف يمكن لـ OnePass AI أن يكون أرخص من الاتصال المباشر؟","نجمع الحصص بالجملة وسعة الطبقات المجانية عبر القنوات، ونوجّه الطلبات بذكاء بين النماذج المكافئة، ونمرر لك التوفير."],
      ["ماذا يحدث عند تعطل نموذج؟","لن تلاحظ شيئًا. تُحوَّل الطلبات تلقائيًا إلى نموذج احتياطي مكافئ، فيستمر خدمتك بالعمل."],
      ["هل بياناتي آمنة؟","افتراضيًا لا نخزّن محتوى الطلبات — بل بيانات القياس فقط مثل عدد المكالمات وزمن الاستجابة. خطط المؤسسات يمكنها اختيار النشر الخاص وسجلات التدقيق."],
      ["كيف أتكامل؟","نحن متوافقون مع واجهة OpenAI: وجّه base_url إلى OnePass AI، وأضف مفتاحك، ويعمل كودك الحالي بتغييرات شبه معدومة."]],
 footer="© 2026 OnePass AI · نقطة وصول واحدة لكل النماذج الكبرى",
 lang_label="اللغة",
 toast1="أنت في قائمة الوصول المبكر (تجريبي)", toast2="تمت الإضافة إلى الوصول المبكر (تجريبي)", toast3="إعادة الشحن تُفتح قريبًا (تجريبي)", toast4="تم التسجيل — سنتواصل معك (تجريبي)",
)

T["ja"] = dict(
 title="OnePass AI — すべての主要LLMをひとつのAPIで",
 desc="OnePass AI は GPT、Claude、Gemini、DeepSeek などをひとつの API に集約：統合請求、自動フェイルオーバー、従量課金。モデルコストを最大 50% 削減。",
 ogdesc="GPT、Claude、Gemini、DeepSeek など 400 以上のモデルに 1 つの API でアクセス。統合請求、自動フェイルオーバー、従量課金。最大 50% お得。",
 twdesc="GPT、Claude、Gemini、DeepSeek などを 1 つの API で。従量課金で最大 50% 節約。",
 nav_models="モデル", nav_calc="計算機", nav_pricing="料金", nav_faq="よくある質問", nav_cta="無料で始める",
 pill="⚡ 1 つの API キーで主要 LLM すべてに対応",
 h1a="モデルごとのアカウント管理はもう不要。", h1b="1 つのエンドポイント。すべてのモデル。",
 sub="OnePass AI は GPT、Claude、Gemini、DeepSeek、Qwen などを 1 つの API に集約：統合請求、自動フェイルオーバー、従量課金。開発者の結合作業を減らし、モデルコストを最大 50% 削減します。",
 btn1="無料で開始 — 5 万トークン", btn2="節約額を計算する",
 k_models="モデルウォール", h2_models="モデルをタップして最新料金を表示",
 lbl_in="入力価格", lbl_out="出力価格", lbl_fit="こんな用途に", lbl_fail="フェイルオーバー", fail_val="自動バックアップ ✓",
 m=[["GPT シリーズ","OpenAI の旗艦、総合推論力は最強","$2.50 / 100万入力 (GPT-4o)","$10 / 100万出力","複雑な推論、コード、エージェント"],
    ["Claude シリーズ","長文コンテキストとコードに強い","$3 / 100万入力 (Sonnet)","$15 / 100万出力","長文書分析、プログラミング"],
    ["Gemini シリーズ","超長コンテキストのマルチモーダル","$0.30–1.25 / 100万入力 (Flash / Pro)","$2.50–10 / 100万出力","画像+テキスト、超長入力"],
    ["DeepSeek","コスパNo.1","入力 $0.14 / 100万から","出力 $0.28 / 100万から","日常チャット、バッチ処理"],
    ["Qwen","多言語性能が安定","入力 $0.12 / 100万から","出力 $0.30 / 100万から","多言語対応、コンテンツ生成"],
    ["Llama / オープンソース","プライベート導入に最適","導入ごとに価格設定","導入ごとに価格設定","機微データ、カスタム構築"]],
 k_calc="コスト計算機", h2_calc="OnePass AI でどれくらい節約できる？",
 lbl_type="アプリケーションの種類",
 opt_chat="チャットボット / カスタマーサポート（会話多め）", opt_agent="AI エージェント / 自動化（ツール呼び出し多め）", opt_gen="コンテンツ生成 / 一括ライティング（長文）",
 lbl_vol="月間呼び出し数（万回単位）", lbl_tok="1 回あたりの平均入力+出力トークン（千単位）",
 out_direct="ベンダー直接 · 月額推定", out_one="OnePass AI 経由 · 月額推定",
 save_note="GPT-4o のベンダー定価に基づく推定 · 実課金接続後は実際の請求額が適用されます",
 k_price="料金", h2_price="従量課金。サブスク縛りはありません。",
 p1name="スターター", p1f=["登録で 5 万トークン無料","主要モデルをすべて収録","標準の同時実行","コミュニティサポート"], b1="無料で始める",
 p2name="従量課金", p2sub="使った分だけ支払い", p2f=["ベンダー定価の 30〜50% 引から","自動フェイルオーバーでダウンタイムゼロ","使用レポートと予算アラート","請求書と明細"], b2="チャージする",
 p3name="エンタープライズ", p3price="お問い合わせ", p3f=["専用キャパシティと同時実行","プライベート / オンプレミスのモデルアクセス","SLA とセキュリティ監査","専任サクセスマネージャー"], b3="相談する",
 k_faq="よくある質問", h2_faq="気になるポイント",
 faq=[["なぜ OnePass AI は直接契約より安いの？","各チャネルの大口クォータと無料枠の容量をプールし、同等モデル間でインテリジェントにルーティングすることで、削減分をお客様にお渡しします。"],
      ["モデルがダウンしたら？","気づかないレベルです。リクエストは自動で同等のバックアップモデルにフェイルオーバーし、サービスは動き続けます。"],
      ["データは安全？","デフォルトではリクエスト内容を保存しません。呼び出し回数やレイテンシなどの計測データのみです。エンタープライズプランではプライベート導入や監査ログも選択できます。"],
      ["導入方法は？","OpenAI API 互換です。base_url を OnePass AI に向けて、キーを差し込むだけ。既存のコードがほぼ無変更で動きます。"]],
 footer="© 2026 OnePass AI · すべての主要 LLM をひとつのエンドポイントで",
 lang_label="言語",
 toast1="アーリーアクセスリストに追加されました（デモ）", toast2="アーリーアクセスに追加（デモ）", toast3="チャージは近日オープン（デモ）", toast4="承りました — こちらからご連絡します（デモ）",
)

T["ko"] = dict(
 title="OnePass AI — 모든 주요 LLM을 하나의 API로",
 desc="OnePass AI는 GPT, Claude, Gemini, DeepSeek 등을 하나의 API로 통합합니다: 통합 빌링, 자동 장애 조치, 종량제. 모델 비용을 최대 50% 절감.",
 ogdesc="GPT, Claude, Gemini, DeepSeek 등 400개 이상 모델을 하나의 API로 이용. 통합 빌링, 자동 장애 조치, 종량제. 최대 50% 절약.",
 twdesc="GPT, Claude, Gemini, DeepSeek 등을 하나의 API로. 종량제로 최대 50% 절약.",
 nav_models="모델", nav_calc="계산기", nav_pricing="요금", nav_faq="FAQ", nav_cta="무료로 시작",
 pill="⚡ API 키 하나로 모든 주요 LLM 연결",
 h1a="모델 계정을 오갈 필요가 없습니다.", h1b="엔드포인트 하나. 모든 모델.",
 sub="OnePass AI는 GPT, Claude, Gemini, DeepSeek, Qwen 등을 하나의 API로 모읍니다: 통합 빌링, 자동 장애 조치, 종량제. 개발자의 연결 작업은 줄이고, 모델 비용은 최대 50% 절감합니다.",
 btn1="무료 시작 — 5만 토큰", btn2="절감액 계산하기",
 k_models="모델 월", h2_models="모델을 눌러 실시간 가격 확인",
 lbl_in="입력 가격", lbl_out="출력 가격", lbl_fit="추천 용도", lbl_fail="장애 조치", fail_val="자동 백업 ✓",
 m=[["GPT 시리즈","OpenAI 플래그십, 범용 추론 최강","$2.50 / 100만 입력 (GPT-4o)","$10 / 100만 출력","복잡한 추론, 코드, 에이전트"],
    ["Claude 시리즈","긴 컨텍스트와 코드에 강점","$3 / 100만 입력 (Sonnet)","$15 / 100만 출력","장문 문서 분석, 코딩"],
    ["Gemini 시리즈","초장문 컨텍스트의 멀티모달","$0.30–1.25 / 100만 입력 (Flash / Pro)","$2.50–10 / 100만 출력","이미지+텍스트, 초장문 입력"],
    ["DeepSeek","가성비 1위","입력 $0.14 / 100만부터","출력 $0.28 / 100만부터","일상 채팅, 배치 작업"],
    ["Qwen","안정적인 다국어 성능","입력 $0.12 / 100만부터","출력 $0.30 / 100만부터","다국어 지원, 콘텐츠 생성"],
    ["Llama / 오픈소스","프라이빗 배포에 최적","배포별 가격","배포별 가격","민감 데이터, 맞춤 구축"]],
 k_calc="비용 계산기", h2_calc="OnePass AI로 얼마나 절약할까요?",
 lbl_type="애플리케이션 유형",
 opt_chat="챗봇 / 고객 지원 (대화 많음)", opt_agent="AI 에이전트 / 자동화 (도구 호출 많음)", opt_gen="콘텐츠 생성 / 대량 카피 (장문)",
 lbl_vol="월간 호출 수 (만 단위)", lbl_tok="호출당 평균 입력+출력 토큰 (천 단위)",
 out_direct="벤더 직접 이용 · 월 추정", out_one="OnePass AI 이용 · 월 추정",
 save_note="GPT-4o 벤더 정가 기준 추정치 · 실제 과금 연결 후 실제 청구액이 적용됩니다",
 k_price="요금", h2_price="종량제. 구독 묶임 없음.",
 p1name="스타터", p1f=["가입 시 5만 토큰 무료","주요 모델 전부 포함","표준 동시성","커뮤니티 지원"], b1="무료 시작",
 p2name="종량제", p2sub="사용한 만큼만 결제", p2f=["벤더 정가 대비 30–50% 할인부터","자동 장애 조치, 다운타임 제로","사용 리포트 및 예산 알림","인보이스 및 명세서"], b2="크레딧 충전",
 p3name="엔터프라이즈", p3price="문의하기", p3f=["전용 용량 및 동시성","프라이빗 / 온프레미스 모델 접근","SLA 및 보안 감사","전담 성공 매니저"], b3="상담 예약",
 k_faq="자주 묻는 질문", h2_faq="궁금할 수 있는 것들",
 faq=[["OnePass AI가 직접 이용보다 저렴할 수 있나요?","각 채널의 대량 쿼터와 무료 티어 용량을 모아 동등한 모델 간에 지능적으로 라우팅해, 절감분을 고객께 돌려드립니다."],
      ["모델이 다운되면 어떻게 되나요?","전혀 느끼지 못하실 겁니다. 요청이 자동으로 동등한 백업 모델로 전환되어 서비스가 계속 돌아갑니다."],
      ["데이터는 안전한가요?","기본적으로 요청 내용은 저장하지 않습니다. 호출 수, 지연 시간 같은 계량 데이터만 기록합니다. 엔터프라이즈 플랜은 프라이빗 배포와 감사 로그를 선택할 수 있습니다."],
      ["연동은 어떻게 하나요?","OpenAI API 호환입니다. base_url을 OnePass AI로 향하고 키만 넣으면, 기존 코드가 거의 수정 없이 동작합니다."]],
 footer="© 2026 OnePass AI · 모든 주요 LLM을 위한 하나의 엔드포인트",
 lang_label="언어",
 toast1="얼리 액세스 목록에 등록되었습니다 (데모)", toast2="얼리 액세스에 추가되었습니다 (데모)", toast3="충전이 곧 열립니다 (데모)", toast4="기록했습니다 — 연락드리겠습니다 (데모)",
)

T["de"] = dict(
 title="OnePass AI — Eine API für alle großen LLMs",
 desc="OnePass AI bündelt GPT, Claude, Gemini, DeepSeek und mehr in einer API: einheitliche Abrechnung, automatisches Failover, Pay-as-you-go. Bis zu 50% Modelleinsparung.",
 ogdesc="GPT, Claude, Gemini, DeepSeek und 400+ Modelle über eine API. Einheitliche Abrechnung, automatisches Failover, Pay-as-you-go. Bis zu 50% sparen.",
 twdesc="Eine API für GPT, Claude, Gemini, DeepSeek und mehr. Pay-as-you-go, bis zu 50% sparen.",
 nav_models="Modelle", nav_calc="Rechner", nav_pricing="Preise", nav_faq="FAQ", nav_cta="Kostenlos starten",
 pill="⚡ Ein API-Schlüssel für alle großen LLMs",
 h1a="Schluss mit dem Modell-Konto-Hüpfen.", h1b="Ein Endpunkt. Jedes Modell.",
 sub="OnePass AI bringt GPT, Claude, Gemini, DeepSeek, Qwen und mehr in eine einzige API: einheitliche Abrechnung, automatisches Failover, Pay-as-you-go. Weniger Integrationsaufwand, bis zu 50% geringere Modellkosten.",
 btn1="Kostenlos starten — 50K Token", btn2="Ersparnis berechnen",
 k_models="Modellwand", h2_models="Modell antippen für Live-Preise",
 lbl_in="Eingabepreis", lbl_out="Ausgabepreis", lbl_fit="Ideal für", lbl_fail="Failover", fail_val="Automatisches Backup ✓",
 m=[["GPT-Serie","OpenAI-Flaggschiff, stärkstes allgemeines Reasoning","$2.50 / 1M Eingabe (GPT-4o)","$10 / 1M Ausgabe","Komplexes Reasoning, Code, Agenten"],
    ["Claude-Serie","Stark bei langem Kontext und Code","$3 / 1M Eingabe (Sonnet)","$15 / 1M Ausgabe","Langdokumenten-Analyse, Coding"],
    ["Gemini-Serie","Multimodal mit ultralangem Kontext","$0.30–1.25 / 1M Eingabe (Flash / Pro)","$2.50–10 / 1M Ausgabe","Bild+Text, sehr lange Eingaben"],
    ["DeepSeek","Bestes Preis-Leistungs-Verhältnis","ab $0.14 / 1M Eingabe","ab $0.28 / 1M Ausgabe","Alltags-Chat, Batch-Jobs"],
    ["Qwen","Zuverlässige Mehrsprachigkeit","ab $0.12 / 1M Eingabe","ab $0.30 / 1M Ausgabe","Mehrsprachigkeit, Content-Generierung"],
    ["Llama / Open Source","Erste Wahl für Private Deployment","Preis je Deployment","Preis je Deployment","Sensible Daten, kundenspezifische Builds"]],
 k_calc="Kostenrechner", h2_calc="Wie viel würden Sie mit OnePass AI sparen?",
 lbl_type="Ihr Anwendungstyp",
 opt_chat="Chatbot / Kundensupport (dialoglastig)", opt_agent="KI-Agenten / Automatisierung (viele Tool-Aufrufe)", opt_gen="Content-Generierung / Batch-Texte (lang)",
 lbl_vol="Monatliche Aufrufe (in 10.000)", lbl_tok="Ø Eingabe- + Ausgabe-Tokens pro Aufruf (Tausend)",
 out_direct="Direkt beim Anbieter · geschätzt/Monat", out_one="Über OnePass AI · geschätzt/Monat",
 save_note="Schätzung auf Basis der GPT-4o-Listpreise · tatsächliche Abrechnung gilt ab Anbindung der Live-Abrechnung",
 k_price="Preise", h2_price="Pay-as-you-go. Keine Abo-Falle.",
 p1name="Starter", p1f=["50K kostenlose Token bei Anmeldung","Alle großen Modelle inklusive","Standard-Konkurrenzfähigkeit","Community-Support"], b1="Kostenlos starten",
 p2name="Pay-as-you-go", p2sub="nur zahlen, was Sie nutzen", p2f=["Ab 30–50% unter Anbieter-Listenpreis","Automatisches Failover, null Ausfallzeit","Nutzungsberichte & Budget-Alerts","Rechnungen & Kontoauszüge"], b2="Guthaben aufladen",
 p3name="Enterprise", p3price="Kontakt", p3f=["Dedizierte Kapazität & Konkurrenzfähigkeit","Privater / On-Premise-Modellzugriff","SLA & Sicherheitsaudit","Persönlicher Success Manager"], b3="Gespräch buchen",
 k_faq="FAQ", h2_faq="Vielleicht fragen Sie sich",
 faq=[["Wie kann OnePass AI günstiger sein als der Direktbezug?","Wir bündeln Großhandelskontingente und Free-Tier-Kapazitäten über Kanäle und routen intelligent zwischen gleichwertigen Modellen — die Ersparnis geben wir an Sie weiter."],
      ["Was passiert, wenn ein Modell ausfällt?","Sie merken nichts. Anfragen wechseln automatisch zu einem gleichwertigen Backup-Modell, Ihr Dienst läuft weiter."],
      ["Sind meine Daten sicher?","Standardmäßig speichern wir keine Anfrageinhalte — nur Messdaten wie Aufrufanzahl und Latenz. Enterprise-Pläne können Private Deployment und Audit-Logs wählen."],
      ["Wie integriere ich?","Wir sind OpenAI-API-kompatibel: base_url auf OnePass AI zeigen lassen, Schlüssel einsetzen — bestehender Code läuft fast ohne Änderungen."]],
 footer="© 2026 OnePass AI · Ein Endpunkt für alle großen LLMs",
 lang_label="Sprache",
 toast1="Sie sind auf der Early-Access-Liste (Demo)", toast2="Zur Early Access hinzugefügt (Demo)", toast3="Aufladung öffnet bald (Demo)", toast4="Notiert — wir melden uns (Demo)",
)

T["fr"] = dict(
 title="OnePass AI — Une seule API pour tous les grands LLM",
 desc="OnePass AI regroupe GPT, Claude, Gemini, DeepSeek et plus dans une seule API : facturation unifiée, bascule automatique, paiement à l'usage. Jusqu'à 50% d'économie sur les modèles.",
 ogdesc="Accédez à GPT, Claude, Gemini, DeepSeek et plus de 400 modèles via une seule API. Facturation unifiée, bascule automatique, paiement à l'usage. Jusqu'à 50% d'économie.",
 twdesc="Une API pour GPT, Claude, Gemini, DeepSeek et plus. Payez à l'usage, économisez jusqu'à 50%.",
 nav_models="Modèles", nav_calc="Calculateur", nav_pricing="Tarifs", nav_faq="FAQ", nav_cta="Commencer gratuitement",
 pill="⚡ Une clé API pour tous les grands LLM",
 h1a="Fini de jongler entre les comptes de modèles.", h1b="Un endpoint. Tous les modèles.",
 sub="OnePass AI réunit GPT, Claude, Gemini, DeepSeek, Qwen et plus dans une seule API : facturation unifiée, bascule automatique, paiement à l'usage. Moins de plomberie pour les développeurs, jusqu'à 50% d'économie sur les modèles.",
 btn1="Commencer gratuitement — 50K tokens", btn2="Calculez votre économie",
 k_models="Mur des modèles", h2_models="Touchez un modèle pour voir les prix en direct",
 lbl_in="Prix d'entrée", lbl_out="Prix de sortie", lbl_fit="Idéal pour", lbl_fail="Bascule", fail_val="Sauvegarde automatique ✓",
 m=[["Série GPT","Fleuron d'OpenAI, le meilleur raisonnement général","$2.50 / 1M entrée (GPT-4o)","$10 / 1M sortie","Raisonnement complexe, code, agents"],
    ["Série Claude","Excelle en contexte long et code","$3 / 1M entrée (Sonnet)","$15 / 1M sortie","Analyse de longs documents, code"],
    ["Série Gemini","Multimodal avec contexte ultra-long","$0.30–1.25 / 1M entrée (Flash / Pro)","$2.50–10 / 1M sortie","Image+texte, entrées très longues"],
    ["DeepSeek","Le meilleur rapport qualité-prix","dès $0.14 / 1M entrée","dès $0.28 / 1M sortie","Chat quotidien, traitements par lots"],
    ["Qwen","Performance multilingue fiable","dès $0.12 / 1M entrée","dès $0.30 / 1M sortie","Support multilingue, génération de contenu"],
    ["Llama / Open Source","Privilégié pour le déploiement privé","Prix par déploiement","Prix par déploiement","Données sensibles, builds sur mesure"]],
 k_calc="Calculateur de coûts", h2_calc="Combien économiseriez-vous avec OnePass AI ?",
 lbl_type="Type d'application",
 opt_chat="Chatbot / support client (beaucoup de dialogue)", opt_agent="Agents IA / automatisation (appels d'outils fréquents)", opt_gen="Génération de contenu / rédaction par lots (textes longs)",
 lbl_vol="Appels mensuels (en dizaines de milliers)", lbl_tok="Tokens moyens entrée + sortie par appel (milliers)",
 out_direct="Direct chez le fournisseur · estimation mensuelle", out_one="Via OnePass AI · estimation mensuelle",
 save_note="Estimation basée sur les prix publics de GPT-4o · la facturation réelle s'applique une fois le paiement en direct connecté",
 k_price="Tarifs", h2_price="Paiement à l'usage. Sans abonnement imposé.",
 p1name="Starter", p1f=["50K tokens gratuits à l'inscription","Tous les grands modèles inclus","Concurrence standard","Support communautaire"], b1="Commencer gratuitement",
 p2name="Paiement à l'usage", p2sub="payez seulement ce que vous utilisez", p2f=["Jusqu'à 30–50% sous le tarif public du fournisseur","Bascule automatique, zéro interruption","Rapports d'usage et alertes budget","Factures et relevés"], b2="Ajouter des crédits",
 p3name="Entreprise", p3price="Contactez-nous", p3f=["Capacité et concurrence dédiées","Accès privé / on-premise aux modèles","SLA et audit de sécurité","Success manager dédié"], b3="Réserver un appel",
 k_faq="FAQ", h2_faq="Vous vous demandez peut-être",
 faq=[["Comment OnePass AI peut-il être moins cher qu'en direct ?","Nous mutualisons les quotas de gros et les capacités des offres gratuites entre canaux, et routons intelligemment entre modèles équivalents — l'économie vous est reversée."],
      ["Que se passe-t-il si un modèle tombe ?","Vous ne remarquerez rien. Les requêtes basculent automatiquement vers un modèle de secours équivalent, votre service continue de tourner."],
      ["Mes données sont-elles en sécurité ?","Par défaut, nous ne stockons pas le contenu des requêtes — uniquement des données de mesure (nombre d'appels, latence). Les offres Entreprise peuvent opter pour un déploiement privé et des journaux d'audit."],
      ["Comment intégrer ?","Nous sommes compatibles avec l'API OpenAI : pointez votre base_url vers OnePass AI, insérez votre clé, et votre code existant fonctionne presque sans modification."]],
 footer="© 2026 OnePass AI · Un endpoint pour tous les grands LLM",
 lang_label="Langue",
 toast1="Vous êtes sur la liste d'accès anticipé (démo)", toast2="Ajouté à l'accès anticipé (démo)", toast3="La recharge ouvre bientôt (démo)", toast4="Noté — nous vous contacterons (démo)",
)

# ---- accuracy overrides (2026-12-04): real catalog ~289 models via OpenRouter; GPT/Claude/Gemini NOT available (billing-region restriction).
# Real per-token rates pulled from OpenRouter API 2026-12-04. No fake "save 50%" claims — value prop is convenience (PayPal, instant key, no international card).
OVERRIDE = {
"en": dict(
 title="OnePass AI — One API Key for 200+ Open Models",
 desc="OnePass AI gives you one API key for DeepSeek, Qwen, Llama, GLM, Kimi and 200+ more open models. Pay with PayPal, get your key instantly, credits never expire — no international card needed.",
 ogdesc="One API key for DeepSeek, Qwen, Llama, GLM, Kimi and 200+ open models. PayPal checkout, instant delivery, credits never expire.",
 twdesc="One API key for DeepSeek, Qwen, Llama and 200+ open models. Instant delivery, pay as you go.",
 pill="⚡ One API Key · 200+ Open Models",
 h1a="Stop wrestling with signups and cards.", h1b="One key. 200+ models.",
 sub="OnePass AI gives you a single API key for DeepSeek, Qwen, Llama, GLM, Kimi and 200+ more open models. Pay with PayPal, get your key in minutes, and your credits never expire — no international card required.",
 btn1="Get Credits — from $10", btn2="Estimate your usage",
 lbl_fail="Billing", fail_val="Pay per token ✓",
 m=[["DeepSeek V3.1","Best value per dollar","$0.25 / 1M in","$0.95 / 1M out","Everyday chat, batch jobs"],
    ["Qwen Plus","Reliable multilingual performance","$0.26 / 1M in","$0.78 / 1M out","Multilingual support, content gen"],
    ["GLM 4.6","Strong at agents and coding","$0.30 / 1M in","$0.90 / 1M out","Agents, tool calls, code"],
    ["Llama 3.3 70B","The open-source workhorse","$0.59 / 1M in","$0.79 / 1M out","General purpose, self-hosted parity"],
    ["Kimi K2","Long-context agentic model","$0.63 / 1M in","$3.50 / 1M out","Long documents, agentic tasks"],
    ["MiniMax M2","Fast, efficient reasoning","$0.60 / 1M in","$1.80 / 1M out","Chat, drafting, summarization"]],
 h2_calc="Estimate your monthly cost",
 out_direct="Your monthly usage", out_one="Estimated monthly cost",
 save_note="Based on DeepSeek-class rates ($0.25 in / $0.95 out per 1M tokens), 3:1 input-output mix. Actual cost depends on the models you use.",
 p1name="Starter", p1f=["$6 in API credits","All 200+ models included","Credits never expire","Instant delivery"], b1="Buy Now",
 p2f=["Credit packs from $10 to $100","Spend at listed model rates","Works with the OpenAI SDK","Email support"],
 faq=[["Why buy from OnePass AI instead of signing up directly?","OnePass AI works with PayPal — no international credit card needed. Buy credits, get your API key in minutes, and start calling 200+ open models through one OpenAI-compatible endpoint."],
      ["What if a model I rely on goes down?","Your key keeps working. We route across multiple providers for the same model and keep the catalog up to date, so a single provider outage doesn't leave you stranded."],
      ["Is my data safe?","By default we do not store request content — only metering data such as call counts and latency. Enterprise plans can opt into private deployment and audit logs."],
      ["How do I integrate?","We are OpenAI-API compatible: point your base_url at OnePass AI, drop in your key, and existing code works with almost zero changes."]],
),
"zh": dict(
 title="OnePass AI — 一个 Key，接入 200+ 开源模型",
 desc="OnePass AI 为你提供一把 API Key，调用 DeepSeek、Qwen、Llama、GLM、Kimi 等 200+ 主流开源模型。支持 PayPal 付款，Key 即时到账，额度永不过期——无需国际信用卡。",
 ogdesc="一把 API Key 调用 DeepSeek、Qwen、Llama、GLM、Kimi 等 200+ 开源模型。PayPal 付款、即时发货、额度永不过期。",
 twdesc="一把 API Key 接入 DeepSeek、Qwen、Llama 等 200+ 开源模型。即时发货，按量付费。",
 pill="⚡ 一把 API Key · 200+ 开源模型",
 h1a="别再折腾注册和国际卡了。", h1b="一个 Key，200+ 模型。",
 sub="OnePass AI 为你提供一把 API Key，即可调用 DeepSeek、Qwen、Llama、GLM、Kimi 等 200+ 主流开源模型。PayPal 付款，几分钟拿到 Key，额度永不过期——不需要国际信用卡。",
 btn1="购买额度 — $10 起", btn2="估算你的用量",
 lbl_fail="计费方式", fail_val="按 Token 计费 ✓",
 m=[["DeepSeek V3.1","性价比之王","$0.25 / 百万输入","$0.95 / 百万输出","日常对话、批量任务"],
    ["Qwen Plus","多语言表现稳定","$0.26 / 百万输入","$0.78 / 百万输出","多语言支持、内容生成"],
    ["GLM 4.6","智能体与代码见长","$0.30 / 百万输入","$0.90 / 百万输出","智能体、工具调用、编程"],
    ["Llama 3.3 70B","开源主力模型","$0.59 / 百万输入","$0.79 / 百万输出","通用场景、自托管对等"],
    ["Kimi K2","长上下文智能体模型","$0.63 / 百万输入","$3.50 / 百万输出","长文档、智能体任务"],
    ["MiniMax M2","快速高效推理","$0.60 / 百万输入","$1.80 / 百万输出","聊天、起草、摘要"]],
 h2_calc="估算你的每月成本",
 out_direct="你的每月用量", out_one="预计每月成本",
 save_note="基于 DeepSeek 级模型费率（百万 Token 输入 $0.25 / 输出 $0.95）、输入输出 3:1 估算。实际成本取决于你调用的模型。",
 p1name="入门包", p1f=["$6 API 额度","包含全部 200+ 模型","额度永不过期","即时发货"], b1="立即购买",
 p2f=["额度包 $10 至 $100","按所列模型费率扣费","兼容 OpenAI SDK","邮件支持"],
 faq=[["为什么不直接去官方注册，要买 OnePass AI？","OnePass AI 支持 PayPal 付款——不需要国际信用卡。购买额度，几分钟拿到 API Key，通过一个兼容 OpenAI 的接口调用 200+ 开源模型。"],
      ["依赖的模型挂了怎么办？","你的 Key 不受影响。同一模型我们接入多家服务线路并保持目录更新，单一线路故障不会让你陷入停摆。"],
      ["我的数据安全吗？","默认我们不存储请求内容——只记录调用量、延迟等计量数据。企业版可选私有化部署和审计日志。"],
      ["怎么接入？","兼容 OpenAI API：把 base_url 指向 OnePass AI，填上你的 Key，现有代码几乎零改动即可运行。"]],
),
"es": dict(
 title="OnePass AI — Una clave de API para más de 200 modelos abiertos",
 desc="OnePass AI te da una sola clave de API para DeepSeek, Qwen, Llama, GLM, Kimi y más de 200 modelos abiertos. Paga con PayPal, recibe tu clave al instante y los créditos nunca caducan: sin tarjeta internacional.",
 ogdesc="Una clave de API para DeepSeek, Qwen, Llama, GLM, Kimi y más de 200 modelos abiertos. Pago con PayPal, entrega instantánea, créditos sin caducidad.",
 twdesc="Una clave de API para DeepSeek, Qwen, Llama y más de 200 modelos abiertos. Entrega instantánea, pago por uso.",
 pill="⚡ Una clave de API · Más de 200 modelos abiertos",
 h1a="Deja de pelear con registros y tarjetas.", h1b="Una clave. Más de 200 modelos.",
 sub="OnePass AI te da una sola clave de API para DeepSeek, Qwen, Llama, GLM, Kimi y más de 200 modelos abiertos. Paga con PayPal, recibe tu clave en minutos y los créditos nunca caducan: no necesitas tarjeta internacional.",
 btn1="Compra créditos — desde $10", btn2="Estima tu consumo",
 lbl_fail="Facturación", fail_val="Pago por token ✓",
 m=[["DeepSeek V3.1","La mejor relación calidad-precio","$0.25 / 1M de entrada","$0.95 / 1M de salida","Chat diario, trabajos por lotes"],
    ["Qwen Plus","Rendimiento multilingüe confiable","$0.26 / 1M de entrada","$0.78 / 1M de salida","Soporte multilingüe, generación de contenido"],
    ["GLM 4.6","Fuerte en agentes y código","$0.30 / 1M de entrada","$0.90 / 1M de salida","Agentes, llamadas a herramientas, código"],
    ["Llama 3.3 70B","El caballo de batalla del código abierto","$0.59 / 1M de entrada","$0.79 / 1M de salida","Uso general, paridad autoalojada"],
    ["Kimi K2","Modelo agéntico de contexto largo","$0.63 / 1M de entrada","$3.50 / 1M de salida","Documentos largos, tareas agénticas"],
    ["MiniMax M2","Razonamiento rápido y eficiente","$0.60 / 1M de entrada","$1.80 / 1M de salida","Chat, redacción, resúmenes"]],
 h2_calc="Estima tu costo mensual",
 out_direct="Tu consumo mensual", out_one="Costo mensual estimado",
 save_note="Basado en tarifas de nivel DeepSeek ($0.25 entrada / $0.95 salida por 1M de tokens), mezcla 3:1 entrada-salida. El costo real depende de los modelos que uses.",
 p1name="Inicial", p1f=["$6 en créditos de API","Todos los más de 200 modelos incluidos","Créditos sin caducidad","Entrega instantánea"], b1="Comprar ahora",
 p2f=["Paquetes de créditos de $10 a $100","Consume a las tarifas de modelo listadas","Compatible con el SDK de OpenAI","Soporte por correo"],
 faq=[["¿Por qué comprar en OnePass AI en lugar de registrarse directamente?","OnePass AI funciona con PayPal: no necesitas tarjeta de crédito internacional. Compra créditos, recibe tu clave de API en minutos y llama a más de 200 modelos abiertos desde un endpoint compatible con OpenAI."],
      ["¿Qué pasa si un modelo que uso se cae?","Tu clave sigue funcionando. Enrutamos entre varios proveedores para el mismo modelo y mantenemos el catálogo al día, así una caída puntual no te deja tirado."],
      ["¿Mis datos están seguros?","Por defecto no almacenamos el contenido de las solicitudes: solo métricas como número de llamadas y latencia. Los planes empresariales pueden optar por despliegue privado y registros de auditoría."],
      ["¿Cómo me integro?","Somos compatibles con la API de OpenAI: apunta tu base_url a OnePass AI, agrega tu clave y tu código existente funciona casi sin cambios."]],
),
"pt": dict(
 title="OnePass AI — Uma chave de API para mais de 200 modelos abertos",
 desc="A OnePass AI te dá uma única chave de API para DeepSeek, Qwen, Llama, GLM, Kimi e mais de 200 modelos abertos. Pague com PayPal, receba sua chave na hora e os créditos nunca expiram: sem cartão internacional.",
 ogdesc="Uma chave de API para DeepSeek, Qwen, Llama, GLM, Kimi e mais de 200 modelos abertos. Pagamento via PayPal, entrega instantânea, créditos sem expiração.",
 twdesc="Uma chave de API para DeepSeek, Qwen, Llama e mais de 200 modelos abertos. Entrega instantânea, pagamento por uso.",
 pill="⚡ Uma chave de API · Mais de 200 modelos abertos",
 h1a="Pare de sofrer com cadastros e cartões.", h1b="Uma chave. Mais de 200 modelos.",
 sub="A OnePass AI te dá uma única chave de API para DeepSeek, Qwen, Llama, GLM, Kimi e mais de 200 modelos abertos. Pague com PayPal, receba sua chave em minutos e os créditos nunca expiram — sem precisar de cartão internacional.",
 btn1="Comprar créditos — a partir de $10", btn2="Estime seu consumo",
 lbl_fail="Faturamento", fail_val="Pagamento por token ✓",
 m=[["DeepSeek V3.1","Melhor custo-benefício","$0.25 / 1M de entrada","$0.95 / 1M de saída","Conversas do dia a dia, tarefas em lote"],
    ["Qwen Plus","Desempenho multilíngue confiável","$0.26 / 1M de entrada","$0.78 / 1M de saída","Suporte multilíngue, geração de conteúdo"],
    ["GLM 4.6","Forte em agentes e código","$0.30 / 1M de entrada","$0.90 / 1M de saída","Agentes, chamadas de ferramentas, código"],
    ["Llama 3.3 70B","O cavalo de batalha do código aberto","$0.59 / 1M de entrada","$0.79 / 1M de saída","Uso geral, paridade self-hosted"],
    ["Kimi K2","Modelo agético de contexto longo","$0.63 / 1M de entrada","$3.50 / 1M de saída","Documentos longos, tarefas agéticas"],
    ["MiniMax M2","Raciocínio rápido e eficiente","$0.60 / 1M de entrada","$1.80 / 1M de saída","Chat, redação, resumos"]],
 h2_calc="Estime seu custo mensal",
 out_direct="Seu consumo mensal", out_one="Custo mensal estimado",
 save_note="Com base nas tarifas de nível DeepSeek ($0.25 entrada / $0.95 saída por 1M de tokens), mistura 3:1 entrada-saída. O custo real depende dos modelos que você usar.",
 p1name="Inicial", p1f=["$6 em créditos de API","Todos os mais de 200 modelos incluídos","Créditos sem expiração","Entrega instantânea"], b1="Comprar agora",
 p2f=["Pacotes de créditos de $10 a $100","Consumo nas tarifas de modelo listadas","Compatível com o SDK da OpenAI","Suporte por e-mail"],
 faq=[["Por que comprar na OnePass AI em vez de se cadastrar direto?","A OnePass AI aceita PayPal — você não precisa de cartão de crédito internacional. Compre créditos, receba sua chave de API em minutos e chame mais de 200 modelos abertos por um endpoint compatível com a OpenAI."],
      ["E se um modelo que eu uso sair do ar?","Sua chave continua funcionando. Fazemos roteamento entre vários provedores para o mesmo modelo e mantemos o catálogo atualizado, então uma falha pontual não te deixa na mão."],
      ["Meus dados estão seguros?","Por padrão não armazenamos o conteúdo das requisições — apenas métricas como contagem de chamadas e latência. Planos empresariais podem optar por implantação privada e logs de auditoria."],
      ["Como faço a integração?","Somos compatíveis com a API da OpenAI: aponte seu base_url para a OnePass AI, insira sua chave e seu código atual funciona com quase nenhuma alteração."]],
),
"ru": dict(
 title="OnePass AI — один API-ключ для 200+ открытых моделей",
 desc="OnePass AI даёт вам один API-ключ для DeepSeek, Qwen, Llama, GLM, Kimi и ещё 200+ открытых моделей. Оплата через PayPal, ключ мгновенно, кредиты не сгорают — международная карта не нужна.",
 ogdesc="Один API-ключ для DeepSeek, Qwen, Llama, GLM, Kimi и 200+ открытых моделей. Оплата PayPal, мгновенная выдача, кредиты без срока действия.",
 twdesc="Один API-ключ для DeepSeek, Qwen, Llama и 200+ открытых моделей. Мгновенная выдача, оплата по факту.",
 pill="⚡ Один API-ключ · 200+ открытых моделей",
 h1a="Хватит возиться с регистрациями и картами.", h1b="Один ключ. 200+ моделей.",
 sub="OnePass AI даёт вам один API-ключ для DeepSeek, Qwen, Llama, GLM, Kimi и ещё 200+ открытых моделей. Оплатите через PayPal, получите ключ за считаные минуты — кредиты не сгорают, международная карта не нужна.",
 btn1="Купить кредиты — от $10", btn2="Оцените расход",
 lbl_fail="Тарификация", fail_val="Оплата за токен ✓",
 m=[["DeepSeek V3.1","Лучшая цена за доллар","$0.25 / 1М вход","$0.95 / 1М выход","Повседневный чат, пакетные задачи"],
    ["Qwen Plus","Стабильное многоязычие","$0.26 / 1М вход","$0.78 / 1М выход","Многоязычная поддержка, генерация контента"],
    ["GLM 4.6","Силён в агентах и коде","$0.30 / 1М вход","$0.90 / 1М выход","Агенты, вызовы инструментов, код"],
    ["Llama 3.3 70B","Рабочая лошадка open-source","$0.59 / 1М вход","$0.79 / 1М выход","Универсальные задачи, паритет self-hosted"],
    ["Kimi K2","Агентная модель с длинным контекстом","$0.63 / 1М вход","$3.50 / 1М выход","Длинные документы, агентные задачи"],
    ["MiniMax M2","Быстрые и эффективные рассуждения","$0.60 / 1М вход","$1.80 / 1М выход","Чат, черновики, резюме"]],
 h2_calc="Рассчитайте месячный расход",
 out_direct="Ваш месячный объём", out_one="Ожидаемые расходы в месяц",
 save_note="Расчёт по тарифам уровня DeepSeek ($0.25 вход / $0.95 выход за 1М токенов), соотношение вход-выход 3:1. Фактическая стоимость зависит от используемых моделей.",
 p1name="Стартовый", p1f=["$6 в виде API-кредитов","Все 200+ моделей включены","Кредиты не сгорают","Мгновенная выдача"], b1="Купить сейчас",
 p2f=["Пакеты кредитов от $10 до $100","Списание по тарифам моделей","Совместимость с OpenAI SDK","Поддержка по email"],
 faq=[["Зачем покупать у OnePass AI, а не регистрироваться напрямую?","OnePass AI работает с PayPal — международная кредитная карта не нужна. Купите кредиты, получите API-ключ за минуты и вызывайте 200+ открытых моделей через один эндпоинт, совместимый с OpenAI."],
      ["Что делать, если нужная модель упала?","Ваш ключ продолжает работать. Мы маршрутизируем запросы между несколькими провайдерами одной модели и следим за актуальностью каталога — сбой одного провайдера не оставит вас в простое."],
      ["Мои данные в безопасности?","По умолчанию мы не храним содержимое запросов — только метрики: количество вызовов и задержку. Корпоративные планы могут выбрать приватное развёртывание и журналы аудита."],
      ["Как интегрировать?","Мы совместимы с API OpenAI: направьте base_url на OnePass AI, вставьте свой ключ — и существующий код работает почти без изменений."]],
),
"ar": dict(
 title="OnePass AI — مفتاح API واحد لأكثر من 200 نموذج مفتوح",
 desc="يمنحك OnePass AI مفتاح API واحدًا لـ DeepSeek وQwen وLlama وGLM وKimi وأكثر من 200 نموذج مفتوح. ادفع عبر PayPal، واحصل على مفتاحك فورًا، والأرصدة لا تنتهي أبدًا — دون الحاجة إلى بطاقة دولية.",
 ogdesc="مفتاح API واحد لـ DeepSeek وQwen وLlama وGLM وKimi وأكثر من 200 نموذج مفتوح. دفع عبر PayPal، تسليم فوري، أرصدة لا تنتهي.",
 twdesc="مفتاح API واحد لـ DeepSeek وQwen وLlama وأكثر من 200 نموذج مفتوح. تسليم فوري، دفع حسب الاستخدام.",
 pill="⚡ مفتاح API واحد · أكثر من 200 نموذج مفتوح",
 h1a="كفّى عنك عن عناء التسجيلات والبطاقات.", h1b="مفتاح واحد. أكثر من 200 نموذج.",
 sub="يمنحك OnePass AI مفتاح API واحدًا للاتصال بـ DeepSeek وQwen وLlama وGLM وKimi وأكثر من 200 نموذج مفتوح. ادفع عبر PayPal، واحصل على مفتاحك في دقائق، وأرصدتك لا تنتهي أبدًا — لا حاجة إلى بطاقة دولية.",
 btn1="اشترِ رصيدًا — من $10", btn2="قدّر استهلاكك",
 lbl_fail="الفوترة", fail_val="دفع لكل رمز ✓",
 m=[["DeepSeek V3.1","أفضل قيمة مقابل السعر","$0.25 / مليون إدخال","$0.95 / مليون إخراج","محادثة يومية، مهام دفعية"],
    ["Qwen Plus","أداء متعدد اللغات موثوق","$0.26 / مليون إدخال","$0.78 / مليون إخراج","دعم متعدد اللغات، توليد المحتوى"],
    ["GLM 4.6","قوي في الوكلاء والبرمجة","$0.30 / مليون إدخال","$0.90 / مليون إخراج","الوكلاء، استدعاء الأدوات، البرمجة"],
    ["Llama 3.3 70B","حصان العمل مفتوح المصدر","$0.59 / مليون إدخال","$0.79 / مليون إخراج","استخدام عام، مكافئة الاستضافة الذاتية"],
    ["Kimi K2","نموذج وكيل بسياق طويل","$0.63 / مليون إدخال","$3.50 / مليون إخراج","مستندات طويلة، مهام الوكلاء"],
    ["MiniMax M2","استدلال سريع وفعال","$0.60 / مليون إدخال","$1.80 / مليون إخراج","دردشة، صياغة، تلخيص"]],
 h2_calc="احسب تكلفتك الشهرية",
 out_direct="استهلاكك الشهري", out_one="التكلفة الشهرية التقديرية",
 save_note="استنادًا إلى أسعار فئة DeepSeek ($0.25 إدخال / $0.95 إخراج لكل مليون رمز)، بنسبة 3:1 بين الإدخال والإخراج. التكلفة الفعلية تعتمد على النماذج التي تستخدمها.",
 p1name="الباقة الأساسية", p1f=["رصيد API بقيمة $6","جميع النماذج الـ 200+ مشمولة","الرصيد لا ينتهي أبدًا","تسليم فوري"], b1="اشترِ الآن",
 p2f=["حزم رصيد من $10 إلى $100","الاستهلاك بأسعار النماذج المدرجة","متوافق مع OpenAI SDK","دعم عبر البريد الإلكتروني"],
 faq=[["لماذا أشتري من OnePass AI بدلاً من التسجيل مباشرة؟","يعمل OnePass AI مع PayPal — لا حاجة إلى بطاقة ائتمان دولية. اشترِ الرصيد، واحصل على مفتاح API في دقائق، وابدأ الاتصال بأكثر من 200 نموذج مفتوح عبر نقطة نهاية واحدة متوافقة مع OpenAI."],
      ["ماذا لو تعطل نموذج أعتمد عليه؟","مفتاحك يظل يعمل. نوجه الطلبات بين عدة مزودين للنموذج نفسه ونحافظ على تحديث الكتالوج، فانقطاع مزود واحد لا يتركك معطلًا."],
      ["هل بياناتي آمنة؟","افتراضيًا لا نخزن محتوى الطلبات — فقط بيانات قياس مثل عدد الاستدعاءات وزمن الاستجابة. الخطط المؤسسية يمكنها اختيار النشر الخاص وسجلات التدقيق."],
      ["كيف أدمج؟","نحن متوافقون مع واجهة OpenAI: وجّه base_url إلى OnePass AI، وأدرج مفتاحك، ويعمل كودك الحالي تقريبًا دون أي تغيير."]],
),
"ja": dict(
 title="OnePass AI — 200以上のオープンモデルをひとつのAPIキーで",
 desc="OnePass AI は、DeepSeek、Qwen、Llama、GLM、Kimi など 200 以上のオープンモデルをひとつの API キーで利用できます。PayPal で支払うとキーは即時発行、クレジットは無期限——国際カードは不要です。",
 ogdesc="DeepSeek、Qwen、Llama、GLM、Kimi など 200 以上のオープンモデルをひとつの API キーで。PayPal 決済、即時発行、クレジット無期限。",
 twdesc="DeepSeek、Qwen、Llama など 200 以上のオープンモデルをひとつの API キーで。即時発行、従量課金。",
 pill="⚡ ひとつの API キー · 200以上のオープンモデル",
 h1a="登録作業やカード手配ともうお別れ。", h1b="ひとつのキーで、200以上のモデル。",
 sub="OnePass AI は、DeepSeek、Qwen、Llama、GLM、Kimi など 200 以上のオープンモデルをひとつの API キーで呼び出せます。PayPal で支払えば数分でキーを取得でき、クレジットは無期限——国際カードは不要です。",
 btn1="クレジット購入 — $10 から", btn2="利用量を見積もる",
 lbl_fail="課金方式", fail_val="トークン単位の従量課金 ✓",
 m=[["DeepSeek V3.1","コスパ最高峰","入力 $0.25 / 100万","出力 $0.95 / 100万","日常チャット、バッチ処理"],
    ["Qwen Plus","安定の多言語性能","入力 $0.26 / 100万","出力 $0.78 / 100万","多言語対応、コンテンツ生成"],
    ["GLM 4.6","エージェントとコードに強い","入力 $0.30 / 100万","出力 $0.90 / 100万","エージェント、ツール呼び出し、コード"],
    ["Llama 3.3 70B","オープンソースの主力","入力 $0.59 / 100万","出力 $0.79 / 100万","汎用、セルフホスト同等"],
    ["Kimi K2","長コンテキストのエージェント型","入力 $0.63 / 100万","出力 $3.50 / 100万","長文書、エージェント業務"],
    ["MiniMax M2","高速で効率的な推論","入力 $0.60 / 100万","出力 $1.80 / 100万","チャット、下書き、要約"]],
 h2_calc="月額コストを見積もる",
 out_direct="あなたの月間利用量", out_one="推定月額コスト",
 save_note="DeepSeek クラスのレート（100万トークンあたり入力 $0.25 / 出力 $0.95）、入出力比 3:1 で試算。実際のコストは利用モデルにより異なります。",
 p1name="スターター", p1f=["$6 分の API クレジット","200以上の全モデル対応","クレジットは無期限","即時発行"], b1="今すぐ購入",
 p2f=["$10〜$100 のクレジットパック","記載のモデルレートで消費","OpenAI SDK 互換","メールサポート"],
 faq=[["直接契約ではなく OnePass AI で買う理由は？","OnePass AI は PayPal 決済に対応——国際クレジットカードは不要です。クレジットを購入して数分で API キーを受け取り、OpenAI 互換のエンドポイントひとつで 200 以上のオープンモデルを呼び出せます。"],
      ["利用中のモデルが落ちたら？","キーはそのまま使えます。同じモデルを複数プロバイダーでルーティングし、カタログも最新に保つため、一部の障害でもサービスは止まりません。"],
      ["データは安全ですか？","既定ではリクエスト内容を保存せず、呼び出し回数やレイテンシなどの計測データのみ記録します。エンタープライズプランではプライベートデプロイや監査ログも選択できます。"],
      ["組み込み方は？","OpenAI API 互換です。base_url を OnePass AI に向けてキーを設定すれば、既存のコードがほぼそのまま動きます。"]],
),
"ko": dict(
 title="OnePass AI — 200개 이상 오픈 모델을 위한 단 하나의 API 키",
 desc="OnePass AI는 DeepSeek, Qwen, Llama, GLM, Kimi 등 200개 이상의 오픈 모델을 하나의 API 키로 사용하게 해줍니다. PayPal 결제, 키 즉시 발급, 크레딧 무기한 — 국제 카드가 필요 없습니다.",
 ogdesc="DeepSeek, Qwen, Llama, GLM, Kimi 등 200개 이상 오픈 모델을 하나의 API 키로. PayPal 결제, 즉시 발급, 크레딧 무기한.",
 twdesc="DeepSeek, Qwen, Llama 등 200개 이상 오픈 모델을 하나의 API 키로. 즉시 발급, 사용량 기반 과금.",
 pill="⚡ 하나의 API 키 · 200개 이상 오픈 모델",
 h1a="가입 절차와 카드 고민은 이제 그만.", h1b="하나의 키. 200개 이상의 모델.",
 sub="OnePass AI는 DeepSeek, Qwen, Llama, GLM, Kimi 등 200개 이상의 오픈 모델을 하나의 API 키로 호출할 수 있게 해줍니다. PayPal로 결제하면 몇 분 안에 키를 받고, 크레딧은 무기한 — 국제 카드가 필요 없습니다.",
 btn1="크레딧 구매 — $10부터", btn2="사용량 추정하기",
 lbl_fail="과금 방식", fail_val="토큰 단위 과금 ✓",
 m=[["DeepSeek V3.1","가성비 최강","입력 $0.25 / 100만","출력 $0.95 / 100만","일상 채팅, 배치 작업"],
    ["Qwen Plus","안정적인 다국어 성능","입력 $0.26 / 100만","출력 $0.78 / 100만","다국어 지원, 콘텐츠 생성"],
    ["GLM 4.6","에이전트와 코드에 강함","입력 $0.30 / 100만","출력 $0.90 / 100만","에이전트, 도구 호출, 코드"],
    ["Llama 3.3 70B","오픈소스의 주력","입력 $0.59 / 100만","출력 $0.79 / 100만","범용, 셀프호스팅 대등"],
    ["Kimi K2","긴 컨텍스트 에이전트 모델","입력 $0.63 / 100만","출력 $3.50 / 100만","긴 문서, 에이전트 작업"],
    ["MiniMax M2","빠르고 효율적인 추론","입력 $0.60 / 100만","출력 $1.80 / 100만","채팅, 초안 작성, 요약"]],
 h2_calc="월간 비용 추정하기",
 out_direct="월간 사용량", out_one="추정 월간 비용",
 save_note="DeepSeek 급 요금 기준(100만 토큰당 입력 $0.25 / 출력 $0.95), 입력:출력 3:1 혼합으로 추산했습니다. 실제 비용은 사용 모델에 따라 달라집니다.",
 p1name="스타터", p1f=["API 크레딧 $6","200개 이상 전 모델 포함","크레딧 무기한","즉시 발급"], b1="지금 구매",
 p2f=["$10~$100 크레딧 팩","표시된 모델 요금으로 사용","OpenAI SDK 호환","이메일 지원"],
 faq=[["직접 가입하지 않고 OnePass AI에서 사는 이유는?","OnePass AI는 PayPal 결제를 지원합니다 — 국제 신용카드가 필요 없어요. 크레딧을 구매하고 몇 분 만에 API 키를 받아, OpenAI 호환 엔드포인트 하나로 200개 이상의 오픈 모델을 호출하세요."],
      ["내가 쓰는 모델이 다운되면?","키는 계속 작동합니다. 동일 모델을 여러 공급사로 라우팅하고 카탈로그를 최신으로 유지해, 일부 공급사 장애로도 서비스가 멈추지 않습니다."],
      ["내 데이터는 안전한가요?","기본적으로 요청 내용은 저장하지 않고 호출 수, 지연 시간 같은 계측 데이터만 기록합니다. 엔터프라이즈 플랜은 프라이빗 배포와 감사 로그를 선택할 수 있습니다."],
      ["연동 방법은?","OpenAI API와 호환됩니다. base_url을 OnePass AI로 향하고 키를 넣으면 기존 코드가 거의 수정 없이 동작합니다."]],
),
"de": dict(
 title="OnePass AI — Ein API-Schlüssel für 200+ offene Modelle",
 desc="OnePass AI gibt Ihnen einen einzigen API-Schlüssel für DeepSeek, Qwen, Llama, GLM, Kimi und 200+ weitere offene Modelle. Zahlung mit PayPal, Schlüssel sofort, Credits verfallen nie — keine internationale Karte nötig.",
 ogdesc="Ein API-Schlüssel für DeepSeek, Qwen, Llama, GLM, Kimi und 200+ offene Modelle. PayPal-Zahlung, sofortige Lieferung, Credits ohne Ablauf.",
 twdesc="Ein API-Schlüssel für DeepSeek, Qwen, Llama und 200+ offene Modelle. Sofortige Lieferung, Pay-as-you-go.",
 pill="⚡ Ein API-Schlüssel · 200+ offene Modelle",
 h1a="Schluss mit Anmeldungen und Karten-Hickhack.", h1b="Ein Schlüssel. 200+ Modelle.",
 sub="OnePass AI gibt Ihnen einen einzigen API-Schlüssel für DeepSeek, Qwen, Llama, GLM, Kimi und 200+ weitere offene Modelle. Zahlen Sie mit PayPal, erhalten Sie Ihren Schlüssel in Minuten — Credits verfallen nie, keine internationale Karte nötig.",
 btn1="Credits kaufen — ab $10", btn2="Verbrauch schätzen",
 lbl_fail="Abrechnung", fail_val="Zahlung pro Token ✓",
 m=[["DeepSeek V3.1","Bestes Preis-Leistungs-Verhältnis","$0.25 / 1M Eingabe","$0.95 / 1M Ausgabe","Alltäglicher Chat, Batch-Jobs"],
    ["Qwen Plus","Zuverlässige Mehrsprachigkeit","$0.26 / 1M Eingabe","$0.78 / 1M Ausgabe","Mehrsprachige Unterstützung, Content-Generierung"],
    ["GLM 4.6","Stark bei Agenten und Code","$0.30 / 1M Eingabe","$0.90 / 1M Ausgabe","Agenten, Tool-Aufrufe, Code"],
    ["Llama 3.3 70B","Das Open-Source-Arbeitstier","$0.59 / 1M Eingabe","$0.79 / 1M Ausgabe","Universell einsetzbar, Self-Hosting-nah"],
    ["Kimi K2","Agentenmodell mit langem Kontext","$0.63 / 1M Eingabe","$3.50 / 1M Ausgabe","Lange Dokumente, Agenten-Aufgaben"],
    ["MiniMax M2","Schnelles, effizientes Reasoning","$0.60 / 1M Eingabe","$1.80 / 1M Ausgabe","Chat, Entwürfe, Zusammenfassungen"]],
 h2_calc="Monatskosten schätzen",
 out_direct="Ihr Monatsverbrauch", out_one="Geschätzte Monatskosten",
 save_note="Basis: DeepSeek-Klassen-Tarife ($0.25 Eingabe / $0.95 Ausgabe pro 1M Token), 3:1 Eingabe-Ausgabe-Mix. Tatsächliche Kosten hängen von den genutzten Modellen ab.",
 p1name="Starter", p1f=["$6 in API-Credits","Alle 200+ Modelle inklusive","Credits verfallen nie","Sofortige Lieferung"], b1="Jetzt kaufen",
 p2f=["Credit-Pakete von $10 bis $100","Verbrauch zu den gelisteten Modelltarifen","Kompatibel mit dem OpenAI SDK","E-Mail-Support"],
 faq=[["Warum bei OnePass AI kaufen statt direkt anzumelden?","OnePass AI funktioniert mit PayPal — keine internationale Kreditkarte nötig. Credits kaufen, API-Schlüssel in Minuten erhalten und 200+ offene Modelle über einen OpenAI-kompatiblen Endpunkt aufrufen."],
      ["Was, wenn ein Modell ausfällt, das ich nutze?","Ihr Schlüssel funktioniert weiter. Wir routen zwischen mehreren Anbietern desselben Modells und halten den Katalog aktuell — ein einzelner Ausfall bringt Sie nicht zum Stehen."],
      ["Sind meine Daten sicher?","Standardmäßig speichern wir keine Anfrageinhalte — nur Messdaten wie Aufrufanzahl und Latenz. Enterprise-Pläne können Private Deployment und Audit-Logs wählen."],
      ["Wie integriere ich?","Wir sind OpenAI-API-kompatibel: base_url auf OnePass AI zeigen lassen, Schlüssel einsetzen — bestehender Code läuft fast ohne Änderungen."]],
),
"fr": dict(
 title="OnePass AI — Une clé API pour plus de 200 modèles ouverts",
 desc="OnePass AI vous donne une seule clé API pour DeepSeek, Qwen, Llama, GLM, Kimi et plus de 200 modèles ouverts. Payez avec PayPal, recevez votre clé instantanément, les crédits n'expirent jamais — sans carte internationale.",
 ogdesc="Une clé API pour DeepSeek, Qwen, Llama, GLM, Kimi et plus de 200 modèles ouverts. Paiement PayPal, livraison instantanée, crédits sans expiration.",
 twdesc="Une clé API pour DeepSeek, Qwen, Llama et plus de 200 modèles ouverts. Livraison instantanée, paiement à l'usage.",
 pill="⚡ Une clé API · Plus de 200 modèles ouverts",
 h1a="Fini de vous battre avec les inscriptions et les cartes.", h1b="Une clé. Plus de 200 modèles.",
 sub="OnePass AI vous donne une seule clé API pour DeepSeek, Qwen, Llama, GLM, Kimi et plus de 200 modèles ouverts. Payez avec PayPal, recevez votre clé en quelques minutes, et vos crédits n'expirent jamais — aucune carte internationale requise.",
 btn1="Acheter des crédits — dès $10", btn2="Estimez votre consommation",
 lbl_fail="Facturation", fail_val="Paiement au token ✓",
 m=[["DeepSeek V3.1","Le meilleur rapport qualité-prix","$0.25 / 1M entrée","$0.95 / 1M sortie","Chat quotidien, traitements par lots"],
    ["Qwen Plus","Performance multilingue fiable","$0.26 / 1M entrée","$0.78 / 1M sortie","Support multilingue, génération de contenu"],
    ["GLM 4.6","Fort en agents et en code","$0.30 / 1M entrée","$0.90 / 1M sortie","Agents, appels d'outils, code"],
    ["Llama 3.3 70B","Le cheval de bataille open source","$0.59 / 1M entrée","$0.79 / 1M sortie","Usage général, équivalent auto-hébergé"],
    ["Kimi K2","Modèle agentique à long contexte","$0.63 / 1M entrée","$3.50 / 1M sortie","Longs documents, tâches agentiques"],
    ["MiniMax M2","Raisonnement rapide et efficace","$0.60 / 1M entrée","$1.80 / 1M sortie","Chat, rédaction, résumés"]],
 h2_calc="Estimez votre coût mensuel",
 out_direct="Votre consommation mensuelle", out_one="Coût mensuel estimé",
 save_note="Basé sur les tarifs de classe DeepSeek ($0.25 entrée / $0.95 sortie par 1M de tokens), mix 3:1 entrée-sortie. Le coût réel dépend des modèles utilisés.",
 p1name="Starter", p1f=["$6 en crédits API","Tous les 200+ modèles inclus","Crédits sans expiration","Livraison instantanée"], b1="Acheter maintenant",
 p2f=["Packs de crédits de $10 à $100","Consommation aux tarifs de modèles listés","Compatible avec le SDK OpenAI","Support par e-mail"],
 faq=[["Pourquoi acheter chez OnePass AI plutôt que s'inscrire directement ?","OnePass AI fonctionne avec PayPal — aucune carte de crédit internationale requise. Achetez des crédits, recevez votre clé API en quelques minutes et appelez plus de 200 modèles ouverts via un endpoint compatible OpenAI."],
      ["Que se passe-t-il si un modèle que j'utilise tombe ?","Votre clé continue de fonctionner. Nous routons entre plusieurs fournisseurs pour un même modèle et gardons le catalogue à jour — une panne isolée ne vous bloque pas."],
      ["Mes données sont-elles en sécurité ?","Par défaut, nous ne stockons pas le contenu des requêtes — uniquement des données de mesure (nombre d'appels, latence). Les offres Entreprise peuvent opter pour un déploiement privé et des journaux d'audit."],
      ["Comment intégrer ?","Nous sommes compatibles avec l'API OpenAI : pointez votre base_url vers OnePass AI, insérez votre clé, et votre code existant fonctionne presque sans modification."]],
),
}
for _c, _o in OVERRIDE.items():
    T[_c].update(_o)

# ---- template ----
def hreflang_block(path_slug=""):
    lines = []
    for code in LANGS:
        hl = HREFLANG[code]
        href = BASE + (path_slug if code == "en" else f"/{code}/")
        lines.append(f'<link rel="alternate" hreflang="{hl}" href="{href}">')
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{BASE}{path_slug}">')
    return "\n".join(lines)

def lang_options(current):
    names = {"en":"English","zh":"简体中文","es":"Español","pt":"Português","ru":"Русский","ar":"العربية","ja":"日本語","ko":"한국어","de":"Deutsch","fr":"Français"}
    out = []
    for code in LANGS:
        sel = " selected" if code == current else ""
        out.append(f'<option value="{code}"{sel}>{names[code]}</option>')
    return "\n      ".join(out)

def build(code):
    t = T[code]
    d = DIRS.get(code, "ltr")
    slug = "" if code == "en" else f"/{code}"
    canonical = BASE + "/" if code == "en" else f"{BASE}/{code}/"
    hl = HREFLANG[code]
    mrows = ",\n ".join(f'{{n:"{m[0]}",d:"{m[1]}",in:"{m[2]}",out:"{m[3]}",fit:"{m[4]}"}}' for m in t["m"])
    pre = "" if code == "en" else "../"
    faq_html = "".join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in t["faq"])
    p1f = "".join(f"<li>{x}</li>" for x in t["p1f"])
    p2f = "".join(f"<li>{x}</li>" for x in t["p2f"])
    p3f = "".join(f"<li>{x}</li>" for x in t["p3f"])
    return f'''<!DOCTYPE html>
<html lang="{hl}" dir="{d}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{t['title']}</title>
<meta name="description" content="{t['desc']}">
<meta name="keywords" content="LLM API, unified AI API, DeepSeek API, Qwen API, Llama API, GLM API, Kimi API, open model API, pay-as-you-go AI, OnePass AI">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{canonical}">
{hreflang_block(slug)}
<meta property="og:type" content="website">
<meta property="og:site_name" content="OnePass AI">
<meta property="og:title" content="{t['title']}">
<meta property="og:description" content="{t['ogdesc']}">
<meta property="og:url" content="{canonical}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t['title']}">
<meta name="twitter:description" content="{t['twdesc']}">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  "name": "OnePass AI",
  "applicationCategory": "DeveloperApplication",
  "operatingSystem": "Web",
  "description": {json.dumps(t['desc'], ensure_ascii=False)},
  "offers": {{
    "@type": "Offer",
    "price": "10.00",
    "priceCurrency": "USD"
  }}
}}
</script>

<style>
:root{{--bg:#0b0f1a;--panel:#131a2b;--panel2:#1a2338;--line:#26304a;--txt:#e8eef7;--dim:#8b96ad;
  --acc:#5b8cff;--acc2:#22d3ee;--grad:linear-gradient(135deg,#5b8cff,#22d3ee);--ok:#34d17b;--gold:#f5c542}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:var(--bg);color:var(--txt);font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.7}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 20px}}
nav{{position:sticky;top:0;background:rgba(11,15,26,.92);backdrop-filter:blur(10px);border-bottom:1px solid var(--line);z-index:50}}
nav .wrap{{display:flex;align-items:center;gap:18px;height:58px}}
.logo{{font-weight:800;font-size:17px}}.logo b{{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}}
nav a{{color:var(--dim);text-decoration:none;font-size:13.5px}}
nav a:hover{{color:var(--acc)}}
.nav-right{{margin-left:auto;display:flex;align-items:center;gap:10px}}
.lang-sel{{background:var(--panel2);border:1px solid var(--line);color:var(--txt);border-radius:8px;padding:7px 9px;font-size:12.5px;cursor:pointer}}
.nav-cta{{background:var(--grad);color:#fff;border:none;border-radius:9px;padding:8px 18px;font-weight:700;font-size:13px;cursor:pointer}}
header{{padding:72px 0 56px;text-align:center;background:radial-gradient(700px 340px at 50% -60px,rgba(91,140,255,.28),transparent)}}
.pill{{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:5px 14px;font-size:12px;color:#a9b8d8;margin-bottom:20px}}
h1{{font-size:clamp(30px,5vw,50px);line-height:1.2;font-weight:800}}
h1 span{{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}}
header p.sub{{max-width:620px;margin:18px auto 28px;color:var(--dim);font-size:16px}}
.btn{{display:inline-block;border-radius:11px;padding:12px 26px;font-weight:700;font-size:14.5px;cursor:pointer;border:none;text-decoration:none}}
.btn-grad{{background:var(--grad);color:#fff}}
.btn-ghost{{border:1px solid var(--line);color:var(--txt);margin-left:10px;background:transparent}}
section{{padding:60px 0}}
h2{{font-size:clamp(22px,3vw,30px);text-align:center;font-weight:800}}
.kicker{{display:block;text-align:center;color:var(--acc);font-size:12.5px;font-weight:700;letter-spacing:.12em;margin-bottom:8px;text-transform:uppercase}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px;margin-top:38px}}
.models{{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:34px}}
.mchip{{background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:8px 18px;font-size:13px;cursor:pointer;transition:.2s}}
.mchip:hover,.mchip.on{{border-color:var(--acc);color:var(--acc);background:rgba(91,140,255,.08)}}
.minfo{{max-width:560px;margin:22px auto 0;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px;text-align:start;font-size:13.5px}}
.minfo b{{color:var(--acc)}}
.minfo .row{{display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px dashed var(--line)}}
.minfo .row:last-child{{border:none}}
.calc{{max-width:620px;margin:38px auto 0;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:26px}}
.calc label{{display:block;font-size:13px;color:var(--dim);margin:12px 0 6px}}
.calc input,.calc select{{width:100%;background:var(--panel2);border:1px solid var(--line);border-radius:8px;color:var(--txt);padding:10px 12px;font-size:14px}}
.calc .out{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:18px}}
.calc .out div{{background:var(--panel2);border-radius:10px;padding:14px;text-align:center}}
.calc .out b{{font-size:22px;color:var(--gold);display:block}}
.calc .out span{{font-size:11.5px;color:var(--dim)}}
.calc .save{{margin-top:14px;text-align:center;font-size:13px;color:var(--ok);font-weight:700}}
.price-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px;margin-top:38px}}
.plan{{border:1px solid var(--line);border-radius:16px;padding:26px;text-align:center;background:var(--panel)}}
.plan.hot{{border:2px solid var(--acc);position:relative;transform:scale(1.02)}}
.plan.hot::after{{content:"★";position:absolute;top:-11px;inset-inline-start:50%;transform:translateX(-50%);background:var(--grad);color:#fff;font-size:10px;font-weight:800;border-radius:999px;padding:3px 12px}}
.plan .price{{font-size:34px;font-weight:800;margin:8px 0}}
.plan .price small{{font-size:13px;color:var(--dim);font-weight:400}}
.plan ul{{list-style:none;margin:14px 0 20px;text-align:start;font-size:13px;color:#c4cede}}
.plan li{{padding:4px 0 4px 22px;position:relative}}
[dir="rtl"] .plan li{{padding:4px 22px 4px 0}}
.plan li::before{{content:"✓";position:absolute;inset-inline-start:0;color:var(--acc);font-weight:800}}
.faq{{max-width:680px;margin:36px auto 0}}
details{{border-bottom:1px solid var(--line);padding:14px 4px}}
summary{{font-weight:700;cursor:pointer;font-size:14.5px}}
details p{{color:var(--dim);font-size:13.5px;margin-top:8px;padding-inline-start:20px}}
footer{{border-top:1px solid var(--line);color:var(--dim);padding:30px 0;font-size:12.5px;text-align:center}}
footer a{{color:var(--dim);text-decoration:none;margin:0 8px}}
footer a:hover{{color:var(--acc)}}
.toast{{position:fixed;bottom:24px;inset-inline-start:50%;transform:translateX(-50%);background:var(--ok);color:#04120a;padding:9px 18px;border-radius:20px;font-size:13px;font-weight:600;opacity:0;transition:.3s;pointer-events:none}}
[dir="rtl"] .toast{{transform:translateX(50%)}}
.toast.show{{opacity:1}}
@media(max-width:640px){{nav a:not(.nav-cta){{display:none}}.calc .out{{grid-template-columns:1fr}}.nav-cta{{display:none}}}}
</style>
</head>
<body>
<nav>
  <div class="wrap">
    <div class="logo">OnePass <b>AI</b></div>
    <a href="#models">{t['nav_models']}</a>
    <a href="#calc">{t['nav_calc']}</a>
    <a href="#pricing">{t['nav_pricing']}</a>
    <a href="#faq">{t['nav_faq']}</a>
    <div class="nav-right">
      <select class="lang-sel" id="langSel" aria-label="{t['lang_label']}">
      {lang_options(code)}
      </select>
      <button class="nav-cta" onclick="toast('{t['toast1']}')">{t['nav_cta']}</button>
    </div>
  </div>
</nav>

<header>
  <div class="wrap">
    <span class="pill">{t['pill']}</span>
    <h1>{t['h1a']}<br><span>{t['h1b']}</span></h1>
    <p class="sub">{t['sub']}</p>
    <a href="#pricing" class="btn btn-grad">{t['btn1']}</a>
    <a href="#calc" class="btn btn-ghost">{t['btn2']}</a>
  </div>
</header>

<section id="models">
  <div class="wrap">
    <span class="kicker">{t['k_models']}</span>
    <h2>{t['h2_models']}</h2>
    <div class="models" id="modelChips"></div>
    <div class="minfo" id="modelInfo"></div>
  </div>
</section>

<section id="calc" style="background:var(--panel)">
  <div class="wrap">
    <span class="kicker">{t['k_calc']}</span>
    <h2>{t['h2_calc']}</h2>
    <div class="calc">
      <label>{t['lbl_vol']}</label>
      <input id="cVol" type="number" min="1" value="10">
      <label>{t['lbl_tok']}</label>
      <input id="cTok" type="number" min="1" value="2">
      <div class="out">
        <div><b id="oDirect">$--</b><span>{t['out_direct']}</span></div>
        <div><b id="oOne">$--</b><span>{t['out_one']}</span></div>
      </div>
      <div class="save" id="oSave"></div>
    </div>
  </div>
</section>

<section id="pricing">
  <div class="wrap">
    <span class="kicker">{t['k_price']}</span>
    <h2>{t['h2_price']}</h2>
    <div class="price-grid">
      <div class="plan">
        <h3>{t['p1name']}</h3><div class="price">$0</div>
        <ul>{p1f}</ul>
        <button class="btn btn-ghost" style="width:100%" onclick="toast('{t['toast2']}')">{t['b1']}</button>
      </div>
      <div class="plan hot">
        <h3>{t['p2name']}</h3><div class="price">{P2PRICE[code]}<small>{t['p2sub']}</small></div>
        <ul>{p2f}</ul>
        <button class="btn btn-grad" style="width:100%" onclick="toast('{t['toast3']}')">{t['b2']}</button>
      </div>
      <div class="plan">
        <h3>{t['p3name']}</h3><div class="price">{t['p3price']}</div>
        <ul>{p3f}</ul>
        <button class="btn btn-ghost" style="width:100%" onclick="toast('{t['toast4']}')">{t['b3']}</button>
      </div>
    </div>
  </div>
</section>

<section id="faq">
  <div class="wrap">
    <span class="kicker">{t['k_faq']}</span>
    <h2>{t['h2_faq']}</h2>
    <div class="faq">
      {faq_html}
    </div>
  </div>
</section>

<footer>
  <div class="wrap">{t['footer']}<br>
  <a href="{pre}privacy.html">Privacy Policy</a> · <a href="{pre}terms.html">Terms of Service</a> · <a href="{pre}refund.html">Refund Policy</a></div>
</footer>
<div class="toast" id="toast"></div>

<script>
function toast(t){{const e=document.getElementById('toast');e.textContent=t;e.classList.add('show');setTimeout(()=>e.classList.remove('show'),1600)}}
document.getElementById('langSel').addEventListener('change',function(){{location.href='{pre}'+''.concat(this.value==='en'?'':this.value+'/')}});
/* Model wall: vendor list prices checked 2026-12-04; shown in USD, subject to vendor live pricing */
const MODELS=[
 {mrows}
];
const chips=document.getElementById('modelChips'),info=document.getElementById('modelInfo');
MODELS.forEach((m,i)=>{{
  const c=document.createElement('div');c.className='mchip'+(i===0?' on':'');c.textContent=m.n;
  c.onclick=()=>{{document.querySelectorAll('.mchip').forEach(x=>x.classList.remove('on'));c.classList.add('on');show(i)}};
  chips.appendChild(c);
}});
function show(i){{const m=MODELS[i];info.innerHTML=`<b>${{m.n}}</b> — ${{m.d}}<div class="row"><span>{t['lbl_in']}</span><span>${{m.in}}</span></div><div class="row"><span>{t['lbl_out']}</span><span>${{m.out}}</span></div><div class="row"><span>{t['lbl_fit']}</span><span>${{m.fit}}</span></div><div class="row"><span>{t['lbl_fail']}</span><span>{t['fail_val']}</span></div>`}}
show(0);
/* Calculator: single-side estimate using DeepSeek-class rates ($0.25 in / $0.95 out per 1M tokens), 3:1 input-output mix */
const IN_P=0.25, OUT_P=0.95;
function calc(){{
  const t=+document.getElementById('cVol').value||0, k=+document.getElementById('cTok').value||0;
  const tokens=t*10000*k*1000;
  const cost=tokens*(0.75*IN_P+0.25*OUT_P)/1e6;
  const usage=tokens>=1e6?(tokens/1e6).toLocaleString('en-US',{{maximumFractionDigits:1}})+'M':tokens.toLocaleString('en-US');
  document.getElementById('oDirect').textContent=usage;
  document.getElementById('oOne').textContent='$'+cost.toLocaleString('en-US',{{maximumFractionDigits:2}});
  document.getElementById('oSave').textContent='{t['save_note']}';
}}
['cVol','cTok'].forEach(id=>document.getElementById(id).addEventListener('input',calc));
calc();
</script>
</body>
</html>'''

P2PRICE = {"en":"Top-up","zh":"充值","es":"Recarga","pt":"Recarga","ru":"Пополнение","ar":"شحن الرصيد","ja":"チャージ","ko":"충전","de":"Aufladung","fr":"Recharge"}
ROOT = os.path.dirname(os.path.abspath(__file__))
for code in LANGS:
    if code == "en":
        path = os.path.join(ROOT, "index.html")
    else:
        os.makedirs(os.path.join(ROOT, code), exist_ok=True)
        path = os.path.join(ROOT, code, "index.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(build(code))
    print("wrote", path)
