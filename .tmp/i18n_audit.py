#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit visible text in language pages for untranslated English remnants."""
import io, os, re, sys
from html.parser import HTMLParser

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app")

ALLOWED = re.compile(r"""^(
 OnePass( Chat| AI)?| OpenRouter| OpenAI| GPT| Claude| Gemini| DeepSeek| Qwen| GLM| ERNIE| Kimi| Mistral| xAI| Meta| Google| Anthropic| Llama| Grok| Seed| Hunyuan| Doubao| MiniMax| Moonshot| Baichuan| Yi| Phi| Nova| Command| Jamba
 |API|FAQ|AI|LLM|LLMs|GPTs|ID|IDs|PDF|CSV|URL|URLs|MD|JSON|SVG|PNG|JPG|JPEG|GIF|WebP|MP3|MP4|WAV|TTS|STT|OCR|RAG|MCP|SSO|2FA|OAuth|GitHub|X|Twitter|Discord|Telegram|WhatsApp|WeChat|Apple|Facebook|Email|email|Token|tokens|Token|perM|per\sM|USD|\$[0-9.,]+|[0-9.,%×x+KMBkmbT\-·—–:;()/. ]+|[A-Z]{1,3}[0-9]*|gpt-[a-z0-9.\-]+|claude[a-z0-9.\-]*|gemini[a-z0-9.\-]*|deepseek[a-z0-9.\-]*|qwen[a-z0-9.\-]*|o[134](-[a-z]+)?|GPT-[0-9o.]+|Llama[0-9.]*|GLM-[0-9.]+|ERNIE[0-9.]*|Kimi[a-z0-9\-]*|QwQ|QVQ|DeepSeek[-A-Z0-9.]*|Free|Pro|Plus|Max|Lite|Flash|Mini|Nano|Ultra|Turbo|Opus|Sonnet|Haiku|Preview|Latest|Stable|Beta|Alpha|Chat|Vision|Image|Video|Audio|Code|Coder|Instruct|ChatML|MoE|LoRA
 |Safari|Chrome|Firefox|Edge|iOS|Android|macOS|Windows|Linux|iPhone|iPad|App|Web|WebApp|app|web
 |OpenRouter\.ai|openrouter\.ai|onepassai\.app|fishbone67|Fishbone67|onepass-ai
 |zh|en|ja|ko|de|fr|es|pt|ru|ar
 |OK|Loading…?|Loading|Search|Settings|Close|Copy|Copied|Delete|Edit|New|Send|Stop|Retry|Cancel|Save|Saved|Confirm|Yes|No|None|All|Free|Paid|Usage|History|Chats?|Models?|Prompts?|Agents?|Tools?|More|Less|Back|Next|Done|Open|Export|Import|Upload|Download|Login|Logout|Sign\s?up|Sign\s?in|Register|Password|Username|Account|Profile|Language|Dark|Light|Theme|About|Help|Support|Contact|Privacy|Terms|Refund|Docs|Blog|Status|Version|Update|Updated
 )$""", re.X)

BRANDISH = re.compile(r"^(OnePass|OpenRouter|OpenAI|GPT|Claude|Gemini|DeepSeek|Qwen|GLM|ERNIE|Kimi|Mistral|xAI|Meta|Google|Anthropic|Llama|Grok|Seed|Hunyuan|Doubao|MiniMax|Moonshot|Baichuan|Yi|Phi|Nova|Command|Jamba)[\s:：\-/0-9.a-zA-Z\-]*$")

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.out = []
        self.attrs = []
    def handle_starttag(self, tag, attrs):
        if tag in ("script","style","svg","code","pre"):
            self.skip += 1
        for k,v in attrs:
            if k in ("placeholder","title","aria-label") and v:
                self.attrs.append((k,v))
    def handle_endtag(self, tag):
        if tag in ("script","style","svg","code","pre") and self.skip:
            self.skip -= 1
    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)

def audit(fname, lang):
    with io.open(os.path.join(BASE, fname), encoding="utf-8") as f:
        html = f.read()
    p = P(); p.feed(html)
    issues = []
    for t in p.out:
        t = t.strip().replace("\u00a0"," ")
        if not t or len(t) < 2: continue
        if re.search(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af\u0400-\u04ff\u0600-\u06ff\u00c0-\u024f\u0370-\u03ff\u0400-\u04FF]", t): continue
        if BRANDISH.match(t): continue
        # split by sentence-ish chunks
        for chunk in re.split(r"(?<=[.!?。！？·|])\s+", t):
            chunk = chunk.strip()
            if not chunk or len(chunk) < 3: continue
            words = re.findall(r"[A-Za-z']+", chunk)
            if len(words) < 2: continue
            if ALLOWED.match(chunk): continue
            issues.append(chunk)
    for k,v in p.attrs:
        v = v.strip()
        if len(v) < 3: continue
        if re.search(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af\u0400-\u04ff\u0600-\u06ff\u00c0-\u024f]", v): continue
        if BRANDISH.match(v): continue
        words = re.findall(r"[A-Za-z']+", v)
        if len(words) >= 3 and not ALLOWED.match(v):
            issues.append(f"[{k}] {v}")
    return issues

for lang in ["zh","ar","de","es","fr","ja","ko","pt","ru"]:
    iss = audit(f"{lang}.html", lang)
    print(f"== {lang}: {len(iss)} suspicious ==")
    seen = set()
    for i in iss[:40]:
        if i in seen: continue
        seen.add(i)
        print("  -", i[:160])
