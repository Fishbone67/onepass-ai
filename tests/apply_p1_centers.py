# -*- coding: utf-8 -*-
"""P1 centers: add AI Product Development (prod) + AI Game Development (game)
workspace centers to index.html and all 9 language pages.

Real BYOK tools only (OpenRouter text generation via the existing wsRun
channel). No fake features: video generation stays BLOCKED/coming-soon.
Each file gets: rail button, mobile tab, ws-view panel, WS_TOOLS entries,
ICONS, English base i18n keys, and per-language OPX_T translations.
"""
import sys

APPS = ["index.html", "zh.html", "ja.html", "ko.html", "de.html", "fr.html", "es.html", "pt.html", "ru.html", "ar.html"]

# ---------- icons ----------
ICONS_NEW = (
 '"prd": "<svg viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"2\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\" width=\\"19\\" height=\\"19\\" aria-hidden=\\"true\\"><path d=\\"M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z\\"/><path d=\\"M14 2v6h6\\"/><path d=\\"m9 15 2 2 4-4\\"/></svg>", '
 '"stack": "<svg viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"2\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\" width=\\"19\\" height=\\"19\\" aria-hidden=\\"true\\"><path d=\\"m12 2 9 5-9 5-9-5z\\"/><path d=\\"m3 12 9 5 9-5\\"/><path d=\\"m3 17 9 5 9-5\\"/></svg>", '
 '"story": "<svg viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"2\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\" width=\\"19\\" height=\\"19\\" aria-hidden=\\"true\\"><rect x=\\"5\\" y=\\"4\\" width=\\"14\\" height=\\"17\\" rx=\\"2\\"/><path d=\\"M9 4h6v3H9z\\"/><path d=\\"M9 11h6M9 15h4\\"/></svg>", '
 '"landing": "<svg viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"2\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\" width=\\"19\\" height=\\"19\\" aria-hidden=\\"true\\"><rect x=\\"3\\" y=\\"4\\" width=\\"18\\" height=\\"16\\" rx=\\"2\\"/><path d=\\"M3 9h18\\"/><path d=\\"M8 9v11\\"/></svg>", '
 '"gdd": "<svg viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"2\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\" width=\\"19\\" height=\\"19\\" aria-hidden=\\"true\\"><path d=\\"M4 19.5A2.5 2.5 0 0 1 6.5 17H20\\"/><path d=\\"M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z\\"/></svg>", '
 '"mech": "<svg viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"2\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\" width=\\"19\\" height=\\"19\\" aria-hidden=\\"true\\"><circle cx=\\"12\\" cy=\\"12\\" r=\\"3\\"/><path d=\\"M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9 17 7M7 17l-2.1 2.1\\"/></svg>", '
 '"play": "<svg viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"2\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\" width=\\"19\\" height=\\"19\\" aria-hidden=\\"true\\"><rect x=\\"2\\" y=\\"7\\" width=\\"20\\" height=\\"11\\" rx=\\"4\\"/><path d=\\"M7 11v3M5.5 12.5h3\\"/><circle cx=\\"16\\" cy=\\"11.5\\" r=\\".8\\"/><circle cx=\\"18.5\\" cy=\\"14\\" r=\\".8\\"/></svg>", '
 '"gart": "<svg viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"2\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\" width=\\"19\\" height=\\"19\\" aria-hidden=\\"true\\"><path d=\\"m14.5 3.5 6 6L9 21H3v-6z\\"/><path d=\\"m12.5 5.5 6 6\\"/></svg>"'
)

# ---------- WS_TOOLS entries (sys prompts in English, same for all UI languages) ----------
PROD_TOOLS = """prod:[
  {id:'prd',ic:'prd',nm:'tl_prd',ds:'dl_prd',ph:'ph_prd',sys:'You are a senior product manager. From the user\\'s product idea write a lean PRD in the requested output language: 1) Problem statement, 2) Target users (2-3 personas), 3) Core user stories (top 5), 4) MVP scope (must-have / should-have / later), 5) Success metrics (3-5 measurable), 6) Key risks with mitigations. Use clean headings, keep it under 800 words.'},
  {id:'stack',ic:'stack',nm:'tl_stack',ds:'dl_stack',ph:'ph_stack',sys:'You are a pragmatic software architect. Recommend a tech stack for the user\\'s product in the requested output language: frontend, backend, database, auth, hosting, payments. Prefer proven, boring technology and free tiers for a solo developer or small team. Justify each choice in one line. End with a numbered build-order roadmap (what to build first).'},
  {id:'story',ic:'story',nm:'tl_story',ds:'dl_story',ph:'ph_story',sys:'You are an experienced product owner. Break the user\\'s feature or product into user stories in the requested output language. For each story: ID, priority (P0/P1/P2), story text (As a <user>, I want <goal>, so that <benefit>), and 3-5 acceptance criteria in Given/When/Then format. Order by priority. Output as a clean list.'},
  {id:'landing',ic:'landing',nm:'tl_landing',ds:'dl_landing',ph:'ph_landing',sys:'You are a conversion copywriter. Write landing page copy for the user\\'s product in the requested output language: 3 hero headline options, 1 subheadline, 3 benefit blocks (headline + 2 sentences each), 1 social-proof placeholder line, 4 FAQ questions with answers, and 2 CTA button texts. Keep it specific and benefit-driven.'}
 ],"""
GAME_TOOLS = """game:[
  {id:'gdd',ic:'gdd',nm:'tl_gdd',ds:'dl_gdd',ph:'ph_gdd',sys:'You are a senior game designer. From the user\\'s concept write a one-page game design document in the requested output language: core loop (30-second description), genre and platform, controls, progression and difficulty, art style references, monetization (optional, mark clearly), and top 3 risks. Keep it concrete and under 600 words.'},
  {id:'mech',ic:'mech',nm:'tl_mech',ds:'dl_mech',ph:'ph_mech',sys:'You are a game systems designer. Specify the user\\'s game mechanics in detail in the requested output language: player actions and inputs, core rules, win/lose conditions, scoring, difficulty curve across 5 phases, and 5 concrete level ideas with escalating complexity. Use numbered lists.'},
  {id:'play',ic:'play',nm:'tl_play',ds:'dl_play',ph:'ph_play',sys:'You are an expert HTML5 game developer. Build a complete, playable single-file HTML5 game (HTML+CSS+JS in one file, no external dependencies, no APIs) based on the user\\'s description. Output ONLY one complete html code block containing the full game: canvas rendering, keyboard and touch controls, score display, game over state and restart. Keep it under 300 lines but fully functional. Do not use placeholder code.'},
  {id:'gart',ic:'gart',nm:'tl_gart',ds:'dl_gart',ph:'ph_gart',sys:'You are a game art director. Produce 8 AI image prompts (the prompts themselves in English) for the user\\'s game in the requested output language: 2 characters, 3 environments, 2 UI/icon elements, 1 key-art scene. Keep style keywords consistent across all prompts (same art style, palette, lighting). Number them; explanations in the requested language.'}
 ]"""

# ---------- English base keys (LIC_I18N) ----------
EN_KEYS = ("Object.assign(window.LIC_I18N,{"
 "ws_prod:'Product Dev',prod_h:'AI Product Development',prod_sub:'From idea to spec: PRD, tech stack, user stories and landing copy — powered by your own key.',"
 "tl_prd:'PRD Generator',dl_prd:'Turn a product idea into a lean PRD: problem, users, MVP scope, metrics, risks.',ph_prd:'Describe your product idea, target users and any constraints…',"
 "tl_stack:'Tech Stack Advisor',dl_stack:'Get a proven, budget-friendly stack recommendation with a build-order roadmap.',ph_stack:'What are you building? Platform, scale, team size, budget…',"
 "tl_story:'User Stories',dl_story:'Break a feature into prioritized user stories with Given/When/Then acceptance criteria.',ph_story:'Describe the feature or product area to break down…',"
 "tl_landing:'Landing Copy',dl_landing:'Hero, benefits, FAQ and CTA copy for your product landing page.',ph_landing:'What is the product, who is it for, and what makes it different…',"
 "ws_game:'Game Dev',game_h:'AI Game Development',game_sub:'Design docs, mechanics, playable HTML5 prototypes and art prompts — from your own key.',"
 "tl_gdd:'Design Doc',dl_gdd:'One-page game design doc: core loop, controls, progression, art style, risks.',ph_gdd:'Describe your game concept, genre and platform…',"
 "tl_mech:'Mechanics & Levels',dl_mech:'Detailed mechanics spec: rules, win/lose conditions, difficulty curve, 5 level ideas.',ph_mech:'What gameplay do you have in mind? Genre, references, feel…',"
 "tl_play:'Playable Prototype',dl_play:'Generate a complete single-file HTML5 game — save it as .html and play it in any browser.',ph_play:'Describe the game to build: genre, controls, visual style…',"
 "tl_gart:'Art Prompts',dl_gart:'Consistent AI art prompts for characters, environments, UI and icons.',ph_gart:'Describe the game\\'s world, characters and art style…'"
 "});")

# ---------- per-language OPX_T ----------
OPX = {
 "zh.html": '''{"ws_prod": "产品开发", "prod_h": "AI 产品开发中心", "prod_sub": "从想法到规格：PRD、技术选型、用户故事与落地页文案——用你自己的 Key 驱动。", "tl_prd": "PRD 生成器", "dl_prd": "把产品想法变成精简 PRD：问题、用户、MVP 范围、指标、风险。", "ph_prd": "描述你的产品想法、目标用户和约束条件…", "tl_stack": "技术选型顾问", "dl_stack": "给出稳妥且省钱的推荐技术栈，附搭建顺序路线图。", "ph_stack": "你要做什么产品？平台、规模、团队人数、预算…", "tl_story": "用户故事", "dl_story": "把功能拆成带优先级的用户故事，附 Given/When/Then 验收标准。", "ph_story": "描述要拆解的功能或产品模块…", "tl_landing": "落地页文案", "dl_landing": "为产品落地页生成主标题、卖点、FAQ 与行动号召文案。", "ph_landing": "产品是什么、给谁用、差异点是什么…", "ws_game": "游戏开发", "game_h": "AI 游戏制作中心", "game_sub": "策划案、机制规格、可直接玩的 HTML5 原型与美术提示词——用你自己的 Key 驱动。", "tl_gdd": "游戏策划案", "dl_gdd": "一页游戏设计文档：核心循环、操作、成长、美术风格与风险。", "ph_gdd": "描述你的游戏概念、类型和目标平台…", "tl_mech": "机制与关卡", "dl_mech": "详细机制规格：规则、胜负条件、难度曲线与 5 个关卡创意。", "ph_mech": "你想要什么样的玩法？类型、参考作品、手感…", "tl_play": "可玩原型", "dl_play": "生成完整的单文件 HTML5 游戏代码，保存为 .html 即可打开游玩。", "ph_play": "描述要做的游戏：类型、操作方式、视觉风格…", "tl_gart": "美术提示词", "dl_gart": "风格一致的角色、场景、UI 与图标 AI 绘图提示词。", "ph_gart": "描述游戏的世界观、角色和美术风格…"}''',
 "ja.html": '''{"ws_prod": "プロダクト開発", "prod_h": "AIプロダクト開発センター", "prod_sub": "アイデアを仕様へ：PRD、技術選定、ユーザーストーリー、ランディングコピー。あなたのキーで動きます。", "tl_prd": "PRDジェネレーター", "dl_prd": "製品のアイデアを簡潔なPRDに：課題、ユーザー、MVP範囲、指標、リスク。", "ph_prd": "製品アイデア、対象ユーザー、制約を記入してください…", "tl_stack": "技術スタック相談", "dl_stack": "実績ありで予算に優しい技術スタックと構築順序のロードマップを提案。", "ph_stack": "何を作りますか？プラットフォーム、規模、チーム人数、予算…", "tl_story": "ユーザーストーリー", "dl_story": "機能を優先度付きのユーザーストーリーに分解し、Given/When/Then の受け入れ基準を付けます。", "ph_story": "分解したい機能やプロダクト領域を記入…", "tl_landing": "ランディングコピー", "dl_landing": "製品ランディングページのヘッドライン、ベネフィット、FAQ、CTA文案。", "ph_landing": "製品の内容、対象者、差別化ポイント…", "ws_game": "ゲーム開発", "game_h": "AIゲーム制作センター", "game_sub": "設計書、メカニクス、そのまま遊べるHTML5プロトタイプ、アートプロンプト。あなたのキーで動きます。", "tl_gdd": "ゲーム設計書", "dl_gdd": "1ページのGDD：コアループ、操作、成長、アートスタイル、リスク。", "ph_gdd": "ゲームのコンセプト、ジャンル、プラットフォームを記入…", "tl_mech": "メカニクスとレベル", "dl_mech": "詳細なメカニクス仕様：ルール、勝敗条件、難易度曲線、レベル案5件。", "ph_mech": "どんなゲームプレイを想定？ジャンル、参考作品、手触り…", "tl_play": "遊べるプロトタイプ", "dl_play": "開いたらすぐ遊ける完全な単一ファイルHTML5ゲームを生成。保存して .html として開けます。", "ph_play": "作るゲームを記入：ジャンル、操作、ビジュアルスタイル…", "tl_gart": "アートプロンプト", "dl_gart": "キャラ・環境・UI・アイコンの一貫したAIアートプロンプト。", "ph_gart": "ゲームの世界観、キャラクター、アートスタイルを記入…"}''',
 "ko.html": '''{"ws_prod": "제품 개발", "prod_h": "AI 제품 개발 센터", "prod_sub": "아이디어를 명세로: PRD, 기술 스택, 사용자 스토리, 랜딩 카피 — 내 키로 실행됩니다.", "tl_prd": "PRD 생성기", "dl_prd": "제품 아이디어를 간결한 PRD로: 문제, 사용자, MVP 범위, 지표, 리스크.", "ph_prd": "제품 아이디어, 대상 사용자, 제약 조건을 적어주세요…", "tl_stack": "기술 스택 어드바이저", "dl_stack": "검증되고 저비용의 기술 스택과 구축 순서 로드맵을 제안합니다.", "ph_stack": "무엇을 만드나요? 플랫폼, 규모, 팀 규모, 예산…", "tl_story": "사용자 스토리", "dl_story": "기능을 우선순위가 있는 사용자 스토리로 나누고 Given/When/Then 기준을 붙입니다.", "ph_story": "분해할 기능이나 제품 영역을 적어주세요…", "tl_landing": "랜딩 카피", "dl_landing": "제품 랜딩 페이지용 헤드라인, 베네핏, FAQ, CTA 카피.", "ph_landing": "제품이 무엇인지, 누구를 위한 것인지, 차별점은…", "ws_game": "게임 개발", "game_h": "AI 게임 제작 센터", "game_sub": "기획서, 메커니즘, 바로 플레이 가능한 HTML5 프로토타입, 아트 프롬프트 — 내 키로 실행됩니다.", "tl_gdd": "게임 기획서", "dl_gdd": "한 페이지 GDD: 핵심 루프, 조작, 성장, 아트 스타일, 리스크.", "ph_gdd": "게임 콘셉트, 장르, 플랫폼을 적어주세요…", "tl_mech": "메커니즘과 레벨", "dl_mech": "상세 메커니즘 명세: 규칙, 승패 조건, 난이도 곡선, 레벨 아이디어 5개.", "ph_mech": "어떤 게임플레이를 구상 중인가요? 장르, 레퍼런스, 감각…", "tl_play": "플레이 가능한 프로토타입", "dl_play": "열자마자 플레이할 수 있는 완전한 단일 파일 HTML5 게임을 생성합니다. .html 로 저장해 플레이하세요.", "ph_play": "만들 게임을 적어주세요: 장르, 조작, 비주얼 스타일…", "tl_gart": "아트 프롬프트", "dl_gart": "캐릭터, 환경, UI, 아이콘을 위한 일관된 AI 아트 프롬프트.", "ph_gart": "게임의 세계관, 캐릭터, 아트 스타일을 적어주세요…"}''',
 "de.html": '''{"ws_prod": "Produktentwicklung", "prod_h": "KI-Produktentwicklung", "prod_sub": "Von der Idee zur Spezifikation: PRD, Tech-Stack, User Stories und Landing-Copy — mit deinem eigenen Key.", "tl_prd": "PRD-Generator", "dl_prd": "Verwandle eine Produktidee in eine schlanke PRD: Problem, Nutzer, MVP-Umfang, Metriken, Risiken.", "ph_prd": "Beschreibe deine Produktidee, Zielnutzer und Rahmenbedingungen…", "tl_stack": "Tech-Stack-Berater", "dl_stack": "Bewährte, günstige Stack-Empfehlung mit Aufbau-Roadmap.", "ph_stack": "Was baust du? Plattform, Skalierung, Teamgröße, Budget…", "tl_story": "User Stories", "dl_story": "Feature in priorisierte User Stories mit Given/When/Then-Kriterien gliedern.", "ph_story": "Beschreibe das Feature oder den Produktbereich…", "tl_landing": "Landing-Copy", "dl_landing": "Headline, Vorteile, FAQ und CTA-Texte für deine Landingpage.", "ph_landing": "Was ist das Produkt, für wen, was macht es anders…", "ws_game": "Spieleentwicklung", "game_h": "KI-Spieleentwicklung", "game_sub": "Design-Dokumente, Mechaniken, sofort spielbare HTML5-Prototypen und Art-Prompts — mit deinem eigenen Key.", "tl_gdd": "Spieldesign-Dokument", "dl_gdd": "Einseitiges GDD: Kernschleife, Steuerung, Progression, Art-Stil, Risiken.", "ph_gdd": "Beschreibe Konzept, Genre und Plattform…", "tl_mech": "Mechaniken & Level", "dl_mech": "Detaillierte Mechanik-Spezifikation: Regeln, Sieg/Niederlage, Schwierigkeitskurve, 5 Level-Ideen.", "ph_mech": "Welches Gameplay schwebt dir vor? Genre, Referenzen, Gefühl…", "tl_play": "Spielbarer Prototyp", "dl_play": "Erzeugt ein komplettes Single-File-HTML5-Spiel — als .html speichern und im Browser spielen.", "ph_play": "Beschreibe das Spiel: Genre, Steuerung, visueller Stil…", "tl_gart": "Art-Prompts", "dl_gart": "Konsistente KI-Art-Prompts für Charaktere, Umgebungen, UI und Icons.", "ph_gart": "Beschreibe Welt, Charaktere und Art-Stil des Spiels…"}''',
 "fr.html": '''{"ws_prod": "Développement produit", "prod_h": "Centre de développement produit IA", "prod_sub": "De l'idée au cahier des charges : PRD, stack technique, user stories et copy de landing — avec votre propre clé.", "tl_prd": "Générateur de PRD", "dl_prd": "Transformez une idée en PRD concise : problème, utilisateurs, périmètre MVP, métriques, risques.", "ph_prd": "Décrivez votre idée, vos utilisateurs cibles et vos contraintes…", "tl_stack": "Conseiller stack technique", "dl_stack": "Recommandation de stack éprouvée et économique, avec feuille de route de construction.", "ph_stack": "Que construisez-vous ? Plateforme, échelle, taille d'équipe, budget…", "tl_story": "User stories", "dl_story": "Décomposez une fonctionnalité en user stories priorisées avec critères Given/When/Then.", "ph_story": "Décrivez la fonctionnalité ou le domaine à décomposer…", "tl_landing": "Copy de landing page", "dl_landing": "Titres, bénéfices, FAQ et CTA pour la landing page de votre produit.", "ph_landing": "Quel est le produit, pour qui, quelle différence…", "ws_game": "Développement de jeux", "game_h": "Centre de création de jeux IA", "game_sub": "Documents de design, mécaniques, prototypes HTML5 jouables et prompts d'art — avec votre propre clé.", "tl_gdd": "Document de design", "dl_gdd": "GDD d'une page : boucle centrale, contrôles, progression, style artistique, risques.", "ph_gdd": "Décrivez votre concept, le genre et la plateforme…", "tl_mech": "Mécaniques & niveaux", "dl_mech": "Spécification détaillée : règles, conditions de victoire/défaite, courbe de difficulté, 5 idées de niveaux.", "ph_mech": "Quel gameplay imaginez-vous ? Genre, références, feeling…", "tl_play": "Prototype jouable", "dl_play": "Génère un jeu HTML5 complet en un seul fichier — enregistrez-le en .html et jouez dans le navigateur.", "ph_play": "Décrivez le jeu : genre, contrôles, style visuel…", "tl_gart": "Prompts d'art", "dl_gart": "Prompts d'art IA cohérents pour personnages, environnements, UI et icônes.", "ph_gart": "Décrivez l'univers, les personnages et le style artistique…"}''',
 "es.html": '''{"ws_prod": "Desarrollo de producto", "prod_h": "Centro de desarrollo de producto IA", "prod_sub": "De la idea a la especificación: PRD, stack técnico, historias de usuario y copy de landing — con tu propia clave.", "tl_prd": "Generador de PRD", "dl_prd": "Convierte una idea en un PRD conciso: problema, usuarios, alcance MVP, métricas, riesgos.", "ph_prd": "Describe tu idea de producto, usuarios objetivo y restricciones…", "tl_stack": "Asesor de stack técnico", "dl_stack": "Recomendación de stack probado y económico, con hoja de ruta de construcción.", "ph_stack": "¿Qué estás construyendo? Plataforma, escala, tamaño de equipo, presupuesto…", "tl_story": "Historias de usuario", "dl_story": "Divide una función en historias priorizadas con criterios Given/When/Then.", "ph_story": "Describe la función o área del producto a desglosar…", "tl_landing": "Copy de landing", "dl_landing": "Titulares, beneficios, FAQ y CTA para la landing page de tu producto.", "ph_landing": "Qué es el producto, para quién, qué lo hace diferente…", "ws_game": "Desarrollo de videojuegos", "game_h": "Centro de creación de juegos IA", "game_sub": "Documentos de diseño, mecánicas, prototipos HTML5 jugables y prompts de arte — con tu propia clave.", "tl_gdd": "Documento de diseño", "dl_gdd": "GDD de una página: bucle central, controles, progresión, estilo artístico, riesgos.", "ph_gdd": "Describe tu concepto, género y plataforma…", "tl_mech": "Mecánicas y niveles", "dl_mech": "Especificación detallada: reglas, condiciones de victoria/derrota, curva de dificultad, 5 ideas de niveles.", "ph_mech": "¿Qué gameplay tienes en mente? Género, referencias, sensación…", "tl_play": "Prototipo jugable", "dl_play": "Genera un juego HTML5 completo en un solo archivo — guárdalo como .html y juega en el navegador.", "ph_play": "Describe el juego: género, controles, estilo visual…", "tl_gart": "Prompts de arte", "dl_gart": "Prompts de arte IA coherentes para personajes, entornos, UI e iconos.", "ph_gart": "Describe el mundo, los personajes y el estilo artístico…"}''',
 "pt.html": '''{"ws_prod": "Desenvolvimento de produto", "prod_h": "Centro de desenvolvimento de produto IA", "prod_sub": "Da ideia à especificação: PRD, stack técnica, histórias de usuário e copy de landing — com a sua própria chave.", "tl_prd": "Gerador de PRD", "dl_prd": "Transforme uma ideia em um PRD enxuto: problema, usuários, escopo do MVP, métricas, riscos.", "ph_prd": "Descreva sua ideia de produto, usuários-alvo e restrições…", "tl_stack": "Consultor de stack", "dl_stack": "Recomendação de stack comprovada e econômica, com roteiro de construção.", "ph_stack": "O que você está construindo? Plataforma, escala, tamanho da equipe, orçamento…", "tl_story": "Histórias de usuário", "dl_story": "Divida uma funcionalidade em histórias priorizadas com critérios Given/When/Then.", "ph_story": "Descreva a funcionalidade ou área do produto…", "tl_landing": "Copy de landing", "dl_landing": "Headlines, benefícios, FAQ e CTA para a landing page do seu produto.", "ph_landing": "O que é o produto, para quem, o que o torna diferente…", "ws_game": "Desenvolvimento de jogos", "game_h": "Centro de criação de jogos IA", "game_sub": "Documentos de design, mecânicas, protótipos HTML5 jogáveis e prompts de arte — com a sua própria chave.", "tl_gdd": "Documento de design", "dl_gdd": "GDD de uma página: loop central, controles, progressão, estilo de arte, riscos.", "ph_gdd": "Descreva seu conceito, gênero e plataforma…", "tl_mech": "Mecânicas e níveis", "dl_mech": "Especificação detalhada: regras, condições de vitória/derrota, curva de dificuldade, 5 ideias de níveis.", "ph_mech": "Que gameplay você tem em mente? Gênero, referências, sensação…", "tl_play": "Protótipo jogável", "dl_play": "Gera um jogo HTML5 completo em um único arquivo — salve como .html e jogue no navegador.", "ph_play": "Descreva o jogo: gênero, controles, estilo visual…", "tl_gart": "Prompts de arte", "dl_gart": "Prompts de arte IA consistentes para personagens, cenários, UI e ícones.", "ph_gart": "Descreva o mundo, os personagens e o estilo de arte…"}''',
 "ru.html": '''{"ws_prod": "Разработка продуктов", "prod_h": "Центр разработки продуктов ИИ", "prod_sub": "От идеи до спецификации: PRD, технологический стек, пользовательские истории и тексты для лендинга — на вашем ключе.", "tl_prd": "Генератор PRD", "dl_prd": "Превратите идею в компактный PRD: проблема, пользователи, объём MVP, метрики, риски.", "ph_prd": "Опишите идею продукта, целевых пользователей и ограничения…", "tl_stack": "Консультант по стеку", "dl_stack": "Проверенный и недорогой стек с дорожной картой разработки.", "ph_stack": "Что вы создаёте? Платформа, масштаб, размер команды, бюджет…", "tl_story": "Пользовательские истории", "dl_story": "Разбейте функцию на приоритизированные истории с критериями Given/When/Then.", "ph_story": "Опишите функцию или область продукта…", "tl_landing": "Тексты для лендинга", "dl_landing": "Заголовки, выгоды, FAQ и CTA для лендинга вашего продукта.", "ph_landing": "Что за продукт, для кого, чем отличается…", "ws_game": "Разработка игр", "game_h": "Центр создания игр ИИ", "game_sub": "Дизайн-документы, механики, играбельные HTML5-прототипы и промпты для арта — на вашем ключе.", "tl_gdd": "Дизайн-документ", "dl_gdd": "GDD на одну страницу: основной цикл, управление, прогрессия, стиль, риски.", "ph_gdd": "Опишите концепцию, жанр и платформу…", "tl_mech": "Механики и уровни", "dl_mech": "Подробная спецификация: правила, условия победы/поражения, кривая сложности, 5 идей уровней.", "ph_mech": "Какой геймплей вы задумали? Жанр, референсы, ощущение…", "tl_play": "Играбельный прототип", "dl_play": "Создаёт полную HTML5-игру в одном файле — сохраните как .html и играйте в браузере.", "ph_play": "Опишите игру: жанр, управление, визуальный стиль…", "tl_gart": "Промпты для арта", "dl_gart": "Согласованные ИИ-промпты для персонажей, окружения, UI и иконок.", "ph_gart": "Опишите мир, персонажей и художественный стиль…"}''',
 "ar.html": '''{"ws_prod": "تطوير المنتجات", "prod_h": "مركز تطوير المنتجات بالذكاء الاصطناعي", "prod_sub": "من الفكرة إلى المواصفات: PRD، والبنية التقنية، وقصص المستخدمين، ونصوص صفحة الهبوط — بمفتاحك الخاص.", "tl_prd": "مولّد PRD", "dl_prd": "حوّل فكرة المنتج إلى وثيقة متطلبات مختصرة: المشكلة، المستخدمون، نطاق MVP، المؤشرات، المخاطر.", "ph_prd": "صف فكرة منتجك، والمستخدمين المستهدفين، والقيود…", "tl_stack": "مستشار البنية التقنية", "dl_stack": "توصية ببنية تقنية مجرّبة واقتصادية مع خارطة طريق للبناء.", "ph_stack": "ماذا تبني؟ المنصة، الحجم، حجم الفريق، الميزانية…", "tl_story": "قصص المستخدمين", "dl_story": "قسّم الميزة إلى قصص مستخدمين مرتبة بالأولوية مع معايير Given/When/Then.", "ph_story": "صف الميزة أو مجال المنتج المطلوب تفكيكه…", "tl_landing": "نصوص صفحة الهبوط", "dl_landing": "عناوين، وفوائد، وأسئلة شائعة، ودعوات لاتخاذ إجراء لصفحة هبوط منتجك.", "ph_landing": "ما المنتج، ولمن، وما الذي يميزه…", "ws_game": "تطوير الألعاب", "game_h": "مركز صنع الألعاب بالذكاء الاصطناعي", "game_sub": "وثائق تصميم، وميكانيكيات، ونماذج HTML5 قابلة للعب فورًا، وأوامر توليد الفن — بمفتاحك الخاص.", "tl_gdd": "وثيقة تصميم اللعبة", "dl_gdd": "وثيقة تصميم من صفحة واحدة: الحلقة الأساسية، التحكم، التقدم، الأسلوب الفني، المخاطر.", "ph_gdd": "صف مفهوم لعبتك ونوعها والمنصة…", "tl_mech": "الميكانيكيات والمراحل", "dl_mech": "مواصفة مفصلة: القواعد، وشروط الفوز والخسارة، ومنحنى الصعوبة، و5 أفكار للمراحل.", "ph_mech": "أي أسلوب لعب تتخيله؟ النوع، والألعاب المرجعية، والإحساس…", "tl_play": "نموذج قابل للعب", "dl_play": "ينشئ لعبة HTML5 كاملة في ملف واحد — احفظها بصيغة .html والعب في المتصفح.", "ph_play": "صف اللعبة: النوع، والتحكم، والأسلوب البصري…", "tl_gart": "أوامر توليد الفن", "dl_gart": "أوامر فنية متسقة للذكاء الاصطناعي للشخصيات والبيئات وواجهة المستخدم والأيقونات.", "ph_gart": "صف عالم اللعبة وشخصياتها وأسلوبها الفني…"}''',
}

GUARD_OLD = "if(['chat','ecom','drama','studio','create'].indexOf(w)<0)w='chat';"
GUARD_NEW = "if(['chat','ecom','drama','studio','create','prod','game'].indexOf(w)<0)w='chat';"

ICON_RAIL = {
 "prod": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="{s}" height="{s}" aria-hidden="true"><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M9 3v18"/><path d="M13 8h4M13 12h4"/></svg>',
 "game": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="{s}" height="{s}" aria-hidden="true"><rect x="2" y="7" width="20" height="11" rx="4"/><path d="M7 11v3M5.5 12.5h3"/><circle cx="16" cy="11.5" r=".8"/><circle cx="18.5" cy="14" r=".8"/></svg>',
}
ARIA = {"prod": "AI Product Development", "game": "AI Game Development"}

def buttons(cls, size):
    parts = []
    for w in ["prod", "game"]:
        ic = ICON_RAIL[w].replace("{s}", str(size))
        parts.append(f'<button class="{cls}" data-ws="{w}" onclick="switchWS(\'{w}\')" aria-label="{ARIA[w]}">{ic}<span data-ws-i="ws_{w}"></span></button>')
    return "".join(parts)

RAIL_OLD = '<span data-ws-i="ws_create"></span></button></aside>'
RAIL_NEW = '<span data-ws-i="ws_create"></span></button>' + buttons("ws-rail-btn", 18) + '</aside>'
TAB_OLD = '<span data-ws-i="ws_create"></span></button></div>'
TAB_NEW = '<span data-ws-i="ws_create"></span></button>' + buttons("ws-tab", 15) + '</div>'

VIEWS_NEW = ('<div id="ws-prod" class="ws-view" hidden><div class="ws-hero"><h2 data-ws-i="prod_h"></h2><p data-ws-i="prod_sub"></p></div><div class="tool-grid" id="grid-prod"></div></div>'
             '<div id="ws-game" class="ws-view" hidden><div class="ws-hero"><h2 data-ws-i="game_h"></h2><p data-ws-i="game_sub"></p></div><div class="tool-grid" id="grid-game"></div></div>')
VIEWS_ANCHOR = '<div id="toolRun" hidden'

SW_OLD = "document.getElementById('ws-create').hidden=w!=='create';if(w==='create')crShow();"
SW_NEW = SW_OLD + "document.getElementById('ws-prod').hidden=w!=='prod';document.getElementById('ws-game').hidden=w!=='game';"

OT_OLD = "document.getElementById('ws-drama').hidden=true;"
OT_NEW = OT_OLD + "document.getElementById('ws-prod').hidden=true;document.getElementById('ws-game').hidden=true;"

TOOLS_ANCHOR = "]\n};\nvar WS_CUR='chat', WS_TOOL=null, WS_AB=null;"
TOOLS_NEW = "],\n " + PROD_TOOLS + "\n " + GAME_TOOLS + "\n};\nvar WS_CUR='chat', WS_TOOL=null, WS_AB=null;"

I18N_ANCHOR = "function wsApplyI18n(){"

files = sys.argv[1:] or APPS
for f in files:
    path = "app/" + f
    src = open(path, encoding="utf-8").read()
    if 'data-ws="prod"' in src:
        print(f"SKIP {f}: already patched")
        continue
    counts = {
        "guard": src.count(GUARD_OLD),
        "rail": src.count(RAIL_OLD),
        "tab": src.count(TAB_OLD),
        "views": src.count(VIEWS_ANCHOR),
        "sw": src.count(SW_OLD),
        "ot": src.count(OT_OLD),
        "tools": src.count(TOOLS_ANCHOR),
        "i18n": src.count(I18N_ANCHOR),
    }
    if any(v != 1 for v in counts.values()):
        print(f"SKIP {f}: anchor mismatch {counts}")
        continue
    src = src.replace(GUARD_OLD, GUARD_NEW)
    src = src.replace(RAIL_OLD, RAIL_NEW)
    src = src.replace(TAB_OLD, TAB_NEW)
    src = src.replace(VIEWS_ANCHOR, VIEWS_NEW + VIEWS_ANCHOR)
    src = src.replace(SW_OLD, SW_NEW)
    src = src.replace(OT_OLD, OT_NEW)
    src = src.replace(TOOLS_ANCHOR, TOOLS_NEW)
    # ICONS: append before the closing of the ICONS object literal
    i = src.index("var ICONS={")
    end = src.index("};", i)
    src = src[:end] + ", " + ICONS_NEW + src[end:]
    # English base keys
    src = src.replace(I18N_ANCHOR, EN_KEYS + "\n" + I18N_ANCHOR)
    # per-language OPX_T
    if f in OPX:
        j = src.index("window.OPX_T={")
        endj = src.index("};", j) + 2
        src = src[:endj] + "\nObject.assign(window.OPX_T," + OPX[f] + ");" + src[endj:]
    open(path, "w", encoding="utf-8").write(src)
    print(f"OK   {f}: patched")
