#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Find untranslated English leftovers: text nodes identical to English source."""
import io, os, re
from html.parser import HTMLParser

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app")

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.out = []
        self.attrs = []
    def handle_starttag(self, tag, attrs):
        if tag in ("script","style","svg"):
            self.skip += 1
        for k,v in attrs:
            if k in ("placeholder","title","aria-label") and v:
                self.attrs.append(v)
    def handle_endtag(self, tag):
        if tag in ("script","style","svg") and self.skip:
            self.skip -= 1
    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)

def nodes(fname):
    with io.open(os.path.join(BASE, fname), encoding="utf-8") as f:
        p = P(); p.feed(f.read())
    texts = [t.strip() for t in p.out]
    texts += [a.strip() for a in p.attrs]
    return texts

def is_english_ui(t):
    if len(t) < 3: return False
    if re.search(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af\u0400-\u04ff\u0600-\u06ff]", t): return False
    words = re.findall(r"[A-Za-z']{2,}", t)
    if len(words) < 2: return False
    return True

en = [t for t in nodes("index.html") if is_english_ui(t)]
en_set = set(en)
print(f"English source nodes: {len(en_set)}")

for lang in ["zh","ar","de","es","fr","ja","ko","pt","ru"]:
    cur = nodes(f"{lang}.html")
    hits = [t for t in cur if t in en_set]
    # dedupe keep order
    seen, uniq = set(), []
    for h in hits:
        if h not in seen:
            seen.add(h); uniq.append(h)
    print(f"== {lang}: {len(uniq)} identical-to-English nodes ==")
    for h in uniq[:30]:
        print("  -", h[:140])
