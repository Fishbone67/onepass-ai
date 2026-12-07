#!/usr/bin/env python3
# Generate app/assets/model-info.js from OpenRouter public catalog snapshot.
import json, re, time, os

SRC = os.path.join(os.path.dirname(__file__), 'or_models.json')
OUT = os.path.join(os.path.dirname(__file__), '..', 'app', 'assets', 'model-info.js')

data = json.load(open(SRC))['data']
now = time.strftime('%Y-%m-%d')
models = [m for m in data if ':batch' not in m['id'] and ':free' not in m['id'] or True]
# keep everything; only drop entries already expired per OpenRouter metadata
models = [m for m in data if not (m.get('expiration_date') and m['expiration_date'] < now)]

FAMILY = [
 (r'gpt|o[0-9]-|o[34]', 'OpenAI GPT 系列，综合能力均衡，推理与指令跟随强。', "OpenAI's GPT series — balanced generalist with strong reasoning and instruction following."),
 (r'claude', 'Anthropic Claude 系列，写作、编程与长文档理解出色。', 'Anthropic Claude — excellent writing, coding and long-document understanding.'),
 (r'gemini', '谷歌 Gemini 系列，多模态、长上下文，擅长视觉与检索类任务。', 'Google Gemini — multimodal with long context, strong at vision and grounded tasks.'),
 (r'deepseek', '深度求索开源系列，编程与推理强，价格低。', 'DeepSeek open-weight series — top-tier coding & reasoning at low cost.'),
 (r'llama', 'Meta Llama 开源系列，生态最广。', 'Meta Llama — the most widely used open-weight family, broad ecosystem.'),
 (r'qwen', '阿里通义千问系列，多语言、编程与视觉能力强。', 'Alibaba Qwen — strong multilingual, coding and vision capability.'),
 (r'grok', 'xAI Grok 系列，接入 X 实时信息，推理强。', 'xAI Grok — real-time knowledge from X, strong reasoning.'),
 (r'glm|zhipu|thudm', '智谱 GLM 系列，中英双语均衡，有免费版本。', 'Zhipu GLM — bilingual (CN/EN) generalist with free options.'),
 (r'kimi|moonshot', '月之暗面 Kimi 系列，长上下文，中文优秀。', 'Moonshot Kimi — long-context specialist, strong Chinese.'),
 (r'minimax', 'MiniMax 系列，中文创作能力强。', 'MiniMax — strong Chinese creative writing.'),
 (r'mistral|magistral|pixtral|voxtral|devstral|codestral', '法国 Mistral 系列，轻快高效。', 'Mistral — efficient European models, fast and affordable.'),
 (r'ernie|wenxin', '百度文心系列，中文理解扎实。', 'Baidu ERNIE — solid Chinese understanding.'),
 (r'doubao|seed', '字节跳动豆包/Seed 系列，中文对话自然。', 'ByteDance Doubao/Seed — natural Chinese conversation.'),
 (r'hunyuan', '腾讯混元系列，中文场景优化。', 'Tencent Hunyuan — optimized for Chinese scenarios.'),
 (r'nemotron', '英伟达 Nemotron 开源研究模型。', 'NVIDIA Nemotron open research models.'),
 (r'phi', '微软 Phi 小模型，轻量高效。', 'Microsoft Phi — small, lightweight models.'),
 (r'nova', '亚马逊 Nova 系列。', "Amazon Nova — AWS's model family."),
 (r'command', 'Cohere Command 系列，面向企业检索与 RAG。', 'Cohere Command — built for enterprise RAG & retrieval.'),
 (r'sonar', 'Perplexity Sonar 系列，联网检索生成。', 'Perplexity Sonar — search-grounded, online answers.'),
 (r'solar', '韩国 Upstage Solar 系列。', 'Upstage Solar — Korean-strong models.'),
 (r'step|stepfun', '阶跃星辰 Step 系列。', 'StepFun Step series — multimodal Chinese models.'),
 (r'jamba', 'AI21 Jamba 系列，长上下文。', 'AI21 Jamba — long-context hybrid design.'),
 (r'internlm|book', '上海AI实验室书生 InternLM 系列。', 'InternLM (Shanghai AI Lab) open series.'),
 (r'yueyi|yi-', '零一万物 Yi 系列。', 'Yi (01.AI) open series.'),
 (r'k2|kimik2', '月之暗面 Kimi K2 系列。', 'Moonshot Kimi K2 series.'),
 (r'groq/', 'Groq 托管开源模型，速度极快。', 'Groq-hosted open models at very high speed.'),
 (r'stealth/', '隐身内测模型，能力以官方评测为准。', 'Stealth preview model — details under evaluation.'),
 (r'granite', 'IBM Granite 企业级开源系列。', 'IBM Granite — enterprise-grade open models.'),
 (r'ernie|baidu', '百度文心系列。', 'Baidu ERNIE series.'),
 (r'xiaomi', '小米 MiMo 系列。', 'Xiaomi MiMo series.'),
 (r'writer', 'Writer Palmyra 系列，面向企业。', 'Writer Palmyra — enterprise-focused models.'),
 (r'reflection', 'Reflection AI 系列。', 'Reflection AI models.'),
 (r'thinkingmachines', 'Thinking Machines 系列。', 'Thinking Machines models.'),
 (r'nous', 'Nous Research 开源系列。', 'Nous Research open models.'),
 (r'sakana', 'Sakana AI 系列。', 'Sakana AI models.'),
 (r'morph', 'Morph 代码模型。', 'Morph code models.'),
 (r'kt', '韩国 KT 系列。', 'KT (Korea Telecom) models.'),
 (r'inclusionai', '蚂蚁 InclusionAI 开源系列。', 'InclusionAI (Ant Group) open series.'),
 (r'liquid', 'Liquid AI 基础模型。', 'Liquid AI foundation models.'),
 (r'reka', 'Reka AI 多模态系列。', 'Reka AI multimodal models.'),
 (r'recursive|ricursive', 'Recursive 系列。', 'Recursive models.'),
 (r'elorian', 'Elorian 系列。', 'Elorian models.'),
 (r'perceptron|prism|particle|radixark|motif|scaledown|thedrummer|typesafe|aion|cognitive|inference-net|relace|openrouter|unbiased|tinsel', '', ''),
]

def family_line(mid, name):
    for pat, zh, en in FAMILY:
        if pat and (re.search(pat, mid, re.I) or re.search(pat, name, re.I)):
            if zh: return zh, en
    return None, None

def modality_line(m):
    a = m.get('architecture') or {}
    inp = a.get('input_modalities') or []
    out = a.get('output_modalities') or []
    bits_z, bits_e = [], []
    if 'image' in out: bits_z.append('可生成图片'); bits_e.append('image generation')
    if 'audio' in out: bits_z.append('可输出语音'); bits_e.append('audio output')
    if 'image' in inp: bits_z.append('支持看图'); bits_e.append('vision input')
    if 'audio' in inp: bits_z.append('支持音频输入'); bits_e.append('audio input')
    if 'video' in inp: bits_z.append('支持视频输入'); bits_e.append('video input')
    return bits_z, bits_e

def ctx_word(cl):
    if not cl: return ('', '')
    k = cl/1000
    if k >= 1000: return '百万级上下文', '1M+ context'
    if k >= 200: return '长上下文', 'long context'
    return ('', '')

def tier_of(pin, pout):
    if pin == 0 and pout == 0: return 0
    blend = (pin*3 + pout)/4
    if blend < 0.5e-6*1e6/1e6:  # < $0.5/M blended
        return 1
    if blend < 3e-6: return 2
    return 3

def tier_of(pin, pout):
    if pin == 0 and pout == 0: return 0
    blend = (pin + pout)/2  # $/M
    if blend < 0.5: return 1
    if blend < 3: return 2
    return 3

TIERS = {
 'en': ['Free', 'Budget tier', 'Mid-range', 'Premium'],
 'zh': ['免费档', '低价档', '中档价位', '高端价位'],
 'ja': ['無料', '低価格帯', '中価格帯', '高価格帯'],
 'ko': ['무료', '저가형', '중간 가격', '프리미엄'],
 'de': ['Kostenlos', 'Günstig', 'Mittleres Preisniveau', 'Premium'],
 'fr': ['Gratuit', 'Entrée de gamme', 'Milieu de gamme', 'Premium'],
 'es': ['Gratis', 'Económico', 'Gama media', 'Premium'],
 'pt': ['Grátis', 'Custo baixo', 'Preço médio', 'Premium'],
 'ru': ['Бесплатно', 'Бюджетный', 'Средний уровень', 'Премиум'],
 'ar': ['مجاني', 'اقتصادي', 'متوسط السعر', 'متميز'],
}

info = {}
vendors = {}
for m in models:
    mid = m['id']
    name = m.get('name') or mid
    prefix = mid.split('/')[0].lstrip('~')
    pin = float((m.get('pricing') or {}).get('prompt') or 0) * 1e6
    pout = float((m.get('pricing') or {}).get('completion') or 0) * 1e6
    tier = tier_of(pin, pout)
    fz, fe = family_line(mid, name)
    bz, be = modality_line(m)
    cz, ce = ctx_word(m.get('context_length'))
    if not fz:
        parts_z = ['通用对话模型'] + bz + ([cz] if cz else [])
        parts_e = ['General-purpose chat model'] + be + ([ce] if ce else [])
        fz = '，'.join(parts_z) + '。'
        fe = ', '.join(parts_e) + '.'
    else:
        extra_z = '，'.join(bz)
        extra_e = ', '.join(be)
        if extra_z:
            fz = fz.rstrip('。') + '，' + extra_z + '。'
            fe = fe.rstrip('.') + ', ' + extra_e + '.'
    vendors[prefix] = prefix  # placeholder, replaced below
    info[mid] = {'t': tier, 'p': [round(pin, 6), round(pout, 6)], 'c': fe}
    if fz != fe:
        info[mid]['cz'] = fz

# vendor display names for prefixes not already in page VENDOR map
VN = {
 'aion-labs':'Aion Labs','bytedance-seed':'ByteDance Seed','cognitivecomputations':'Cognitive Computations',
 'elorian':'Elorian','ibm-granite':'IBM Granite','inclusionai':'InclusionAI','inference-net':'Inference.Net',
 'kt':'KT','morph':'Morph','motif-technologies':'Motif Technologies','nousresearch':'Nous Research',
 'particle-ai':'Particle AI','perceptron':'Perceptron AI','prism-ml':'Prism ML','radixark':'RadixArk',
 'recursive':'Recursive','reflection':'Reflection AI','rekaai':'Reka AI','relace':'Relace',
 'ricursiveai':'Ricursive AI','sakana':'Sakana AI','scaledown':'ScaleDown','stealth':'Stealth',
 'thedrummer':'TheDrummer','thinkingmachines':'Thinking Machines','typesafe':'Typesafe','writer':'Writer',
 'xiaomi':'Xiaomi','meta-llama':'Meta Llama','meta':'Meta','~unbiased':'Unbiased',
}
vendors_out = {k: v for k, v in VN.items()}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    f.write('/* OnePass built-in model info — generated from OpenRouter public catalog on %s. Do not edit by hand. */\n' % now)
    f.write('window.MODEL_INFO_TIERS=' + json.dumps(TIERS, ensure_ascii=False) + ';\n')
    f.write('window.MODEL_VENDORS=' + json.dumps(vendors_out, ensure_ascii=False) + ';\n')
    f.write('window.MODEL_INFO=' + json.dumps(info, ensure_ascii=False, separators=(",", ":")) + ';\n')
print('models:', len(info), 'size:', os.path.getsize(OUT))
