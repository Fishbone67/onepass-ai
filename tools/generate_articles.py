#!/usr/bin/env python3
"""
OnePass AI — SEO article generator & sitemap updater.

WHAT IT DOES
  1. Reads article sources from site/blog/content/<slug>.md
     (Markdown with a small YAML-ish front matter: title, description, faq).
  2. Renders each into a full standalone HTML page at site/blog/<slug>.html
     with: SEO meta tags, FAQPage JSON-LD (GEO: quotable by AI answers),
     51.LA analytics (LA_COLLECT, hashMode:true), and internal links to /app/.
  3. Updates site/sitemap.xml: adds new URLs, refreshes lastmod.

DAILY CADENCE STANDARD (approved 2026-12-06)
  Generate 1-3 quality articles per day. Quality over quantity — never spam.
  Every article MUST contain:
    - real concrete numbers (470+ models, $10 one-time unlock, free tier:
      user's own OpenRouter key, free models at $0)
    - an honest pros/cons comparison (vs ChatGPT Plus / OpenRouter etc.)
    - a "Who is it for / Who should skip it" section (AI-quotable)
    - FAQ schema
  A handful of strong, quotable pages beat hundreds of thin ones; thin
  content risks search-engine demotion.

USAGE
  cd site
  python3 tools/generate_articles.py                # build all + update sitemap
  python3 tools/generate_articles.py slug-a slug-b  # build specific slugs

Front matter format (between --- lines):
  ---
  title: Page title (H1 + <title>)
  description: meta description ~150 chars
  faq:
    - q: Question 1
      a: Answer 1
    - q: Question 2
      a: Answer 2
  ---
  Markdown body (## headings, paragraphs, lists).
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
BLOG = SITE / "blog"
CONTENT = BLOG / "content"
SITEMAP = SITE / "sitemap.xml"
BASE = "https://fishbone67.github.io/onepass-ai"

LA_SCRIPT = ('<script>!function(p){"use strict";!function(t){var s=window,e=document,'
             'i=p,c="".concat("https:"===e.location.protocol?"https://":"http://",'
             '"sdk.51.la/js-sdk-pro.min.js"),n=e.createElement("script"),'
             'r=e.getElementsByTagName("script")[0];n.type="text/javascript",'
             'n.setAttribute("charset","UTF-8"),n.async=!0,n.src=c,n.id="LA_COLLECT",'
             'i.d=n;var o=function(){s.LA.ids.push(i)};s.LA?s.LA.ids&&o():(s.LA=p,'
             's.LA.ids=[],o()),r.parentNode.insertBefore(n,r)}()}({id:"3S3LuOfGWQQP0Hiv",'
             'ck:"3S3LuOfGWQQP0Hiv",hashMode:true});</script>')

PAGE_TMPL = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} | OnePass AI</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{base}/blog/{slug}.html">
<meta property="og:title" content="{title} | OnePass AI">
<meta property="og:description" content="{description}">
<meta property="og:type" content="article">
<meta property="og:url" content="{base}/blog/{slug}.html">
<link rel="icon" type="image/png" href="{base}/app/apple-touch-icon.png">
<script type="application/ld+json">
{faq_ld}
</script>
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "OnePass AI",
  "description": "AI aggregator with 470+ models (GPT, Claude, Gemini and more) in one workspace. Free tier with your own OpenRouter key; $10 one-time unlock for premium models.",
  "brand": {{"@type": "Brand", "name": "OnePass AI"}},
  "offers": {{"@type": "Offer", "price": "10.00", "priceCurrency": "USD",
    "url": "{base}/app/index.html",
    "availability": "https://schema.org/InStock"}}
}}
</script>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:#f8f7f4;color:#1a1a1a;line-height:1.7}}
header{{background:#fff;border-bottom:1px solid #e5e2dc;padding:14px 24px;display:flex;justify-content:space-between;align-items:center}}
header a{{color:#1a1a1a;text-decoration:none;font-weight:700;font-size:18px}}
header .cta{{background:#1a1a1a;color:#fff;padding:8px 18px;border-radius:8px;font-size:14px}}
main{{max-width:760px;margin:0 auto;padding:40px 24px}}
h1{{font-size:32px;line-height:1.25;margin-bottom:8px}}
.meta{{color:#6b6b6b;font-size:14px;margin-bottom:32px}}
h2{{font-size:24px;margin:36px 0 14px}}
h3{{font-size:19px;margin:24px 0 10px}}
p{{margin:12px 0}}
ul,ol{{margin:12px 0 12px 24px}}
li{{margin:6px 0}}
a{{color:#0b5cad}}
.cta-box{{background:#fff;border:2px solid #1a1a1a;border-radius:12px;padding:20px 24px;margin:32px 0;text-align:center}}
.cta-box a.btn{{display:inline-block;background:#1a1a1a;color:#fff;padding:12px 28px;border-radius:10px;text-decoration:none;font-weight:700;margin-top:8px}}
.cta-box p{{margin:4px 0}}
blockquote{{border-left:4px solid #1a1a1a;padding:8px 16px;margin:16px 0;background:#fff;border-radius:0 8px 8px 0}}
footer{{text-align:center;color:#8a8a8a;font-size:13px;padding:32px 24px}}
footer a{{color:#0b5cad}}
</style>
</head>
<body>
<header>
  <a href="{base}/app/index.html">OnePass AI</a>
  <a class="cta" href="{base}/app/index.html">Start Free</a>
</header>
<main>
<h1>{title}</h1>
<p class="meta">Updated {today} · OnePass AI · 470+ models · Free tier + $10 one-time unlock</p>
{body_html}
<div class="cta-box">
  <p><strong>470+ AI models. One workspace. $10 once — not per month.</strong></p>
  <p>Free tier works with your own OpenRouter key — model usage is billed by OpenRouter. No subscription.</p>
  <a class="btn" href="{base}/app/index.html">Open OnePass AI — Free</a>
</div>
<h2>More reading</h2>
<ul>
{related}
</ul>
</main>
<footer>
  <p><a href="{base}/app/index.html">OnePass AI</a> · <a href="{base}/privacy.html">Privacy</a> · <a href="{base}/terms.html">Terms</a></p>
  <p>© 2026 OnePass AI. Model counts and prices reflect the platform at time of writing.</p>
</footer>
{la}
</body>
</html>
"""

RELATED_POOL = [
    ("cheap-ai-api-aggregator", "Cheapest Way to Access 470+ AI Models"),
    ("openrouter-alternative", "OnePass AI vs OpenRouter"),
    ("one-subscription-all-ai-models", "One Subscription, Every AI Model"),
    ("10-dollar-ai-subscription", "Is a $10 AI Subscription With 470+ Models Real?"),
    ("ai-chatbot-aggregator-comparison", "Best AI Chatbot Aggregators Compared"),
]


def parse_front_matter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        raise SystemExit(f"Missing front matter in article source")
    fm, body = m.group(1), m.group(2)
    meta = {"faq": []}
    cur = None
    for line in fm.splitlines():
        ls = line.strip()
        if ls.startswith("- q:"):
            cur = {"q": ls[4:].strip()}
            meta["faq"].append(cur)
        elif ls.startswith("a:") and cur is not None:
            cur["a"] = ls[2:].strip()
        elif ":" in ls and not ls.startswith("-"):
            k, v = ls.split(":", 1)
            k, v = k.strip(), v.strip()
            if v:  # list keys (faq:) are handled by their "- q:"/"a:" lines
                meta[k] = v
    return meta, body


def md_to_html(md):
    html, in_list = [], False
    for line in md.splitlines():
        s = line.strip()
        if s.startswith("- "):
            if not in_list:
                html.append("<ul>"); in_list = True
            html.append(f"<li>{inline(s[2:])}</li>")
        elif re.match(r"^\d+\.\s", s):
            if not in_list:
                html.append("<ol>"); in_list = True
            html.append(f"<li>{inline(re.sub(r'^\\d+\\.\\s', '', s))}</li>")
        else:
            if in_list:
                html.append("</ul>" if html[-2] == "<ul>" else "</ol>"); in_list = False
            if s.startswith("## "):
                html.append(f"<h2>{inline(s[3:])}</h2>")
            elif s.startswith("### "):
                html.append(f"<h3>{inline(s[4:])}</h3>")
            elif s.startswith("> "):
                html.append(f"<blockquote>{inline(s[2:])}</blockquote>")
            elif s:
                html.append(f"<p>{inline(s)}</p>")
    if in_list:
        html.append("</ul>" if "<ul>" in html else "</ol>")
    return "\n".join(html)


def inline(t):
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', t)
    return t


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def build(slug):
    src = CONTENT / f"{slug}.md"
    if not src.exists():
        print(f"SKIP {slug}: no source"); return None
    meta, body_md = parse_front_matter(src.read_text(encoding="utf-8"))
    title = meta["title"]
    desc = meta["description"]
    faq = meta.get("faq", [])
    faq_ld = json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": f["q"],
                        "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in faq]
    }, ensure_ascii=False, indent=2)
    body_html = md_to_html(body_md)
    related = "\n".join(
        f'<li><a href="{BASE}/blog/{s}.html">{t}</a></li>'
        for s, t in RELATED_POOL if s != slug)
    html = PAGE_TMPL.format(
        title=esc(title), description=esc(desc), slug=slug, base=BASE,
        faq_ld=faq_ld, body_html=body_html, related=related,
        today=date.today().isoformat(), la=LA_SCRIPT)
    out = BLOG / f"{slug}.html"
    out.write_text(html, encoding="utf-8")
    print(f"BUILT {out} ({len(html)} bytes, {len(faq)} FAQs)")
    return out


def update_sitemap(slugs):
    text = SITEMAP.read_text(encoding="utf-8")
    today = date.today().isoformat()
    for slug in slugs:
        url = f"{BASE}/blog/{slug}.html"
        entry = (f'<url><loc>{url}</loc><lastmod>{today}</lastmod>'
                 f'<changefreq>weekly</changefreq><priority>0.8</priority></url>')
        if url not in text:
            text = text.replace("</urlset>", entry + "</urlset>")
        else:
            text = re.sub(
                rf'(<loc>{re.escape(url)}</loc><lastmod>)[^<]*(</lastmod>)',
                rf'\g<1>{today}\g<2>', text)
    SITEMAP.write_text(text, encoding="utf-8")
    print(f"SITEMAP updated: {len(slugs)} blog URL(s) ensured")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args:
        slugs = args
    else:
        slugs = [p.stem for p in CONTENT.glob("*.md")]
    built = [s for s in slugs if build(s)]
    if built:
        update_sitemap(built)
