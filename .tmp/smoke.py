#!/usr/bin/env python3
"""Local smoke test for OnePass v19 model-sync fixes."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright

APP = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'app'))
OUT = os.path.join(os.path.dirname(__file__), 'shots')
os.makedirs(OUT, exist_ok=True)

async def main():
    from aiohttp import web
    # simple static server with CORS-free same origin
    from playwright.async_api import async_playwright as ap
    import threading, functools, http.server, socketserver

    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw): super().__init__(*a, directory=APP, **kw)
        def log_message(self, *a): pass
    PORT = 8791
    ctx = socketserver.TCPServer(('127.0.0.1', PORT), H)
    threading.Thread(target=ctx.serve_forever, daemon=True).start()

    results = {}
    async with ap() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 390, 'height': 844})
        await page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='networkidle')
        await page.wait_for_timeout(2500)
        # ensure models loaded; if live fetch failed, inject snapshot
        n = await page.evaluate("() => models.length")
        if not n:
            snap = open(os.path.join(os.path.dirname(__file__), 'or_models.json'), encoding='utf-8').read()
            await page.evaluate("(s) => { models = JSON.parse(s).data; renderModels(); fillStats(); }", snap)
        await page.wait_for_timeout(500)

        # suppress the Asia/Shanghai redirect effect: we are not in Shanghai tz in this env, but force locale page directly anyway
        results['url'] = page.url
        results['op_ver'] = await page.evaluate("() => (document.documentElement.outerHTML.match(/OP_VER='([^']+)'/)||[])[1]")
        results['model_count'] = await page.evaluate("() => models.length")
        results['dispN'] = await page.evaluate("() => dispN()")
        results['pill'] = await page.evaluate("() => document.getElementById('pill') && document.getElementById('pill').textContent")
        results['tCount'] = await page.evaluate("() => document.getElementById('tCount') && document.getElementById('tCount').textContent")

        # icons: check google & meta-llama models get img not letter fallback
        results['google_icon'] = await page.evaluate("() => iconOf('google/gemini-4-neon')")
        results['meta_icon'] = await page.evaluate("() => iconOf('meta-llama/llama-4-maverick')")
        results['meta_vendor'] = await page.evaluate("() => vendorOf('meta-llama/llama-4-maverick')")
        results['alias_vendor'] = await page.evaluate("() => vendorOf('~deepseek/deepseek-pro-latest')")

        # info panel for one model
        results['info_gpt'] = await page.evaluate("() => modelInfo(models.find(m=>m.id==='openai/gpt-6.2-astra'))")

        # open models modal, click an info tag
        await page.evaluate("() => openModels()")
        await page.wait_for_timeout(800)
        info_btn = page.locator('#mlist .mitem .tag.info').first
        await info_btn.click()
        await page.wait_for_timeout(300)
        desc = page.locator('#mlist .mitem .mdesc').first
        results['info_visible'] = await desc.is_visible()
        results['info_text_head'] = (await desc.inner_text())[:160].replace('\n', ' | ')

        # chips: no duplicate image category
        chips = await page.evaluate("() => Array.from(document.querySelectorAll('#chips .chip')).map(c=>c.textContent)")
        results['chips'] = chips
        results['chip_dupes'] = len(chips) != len(set(chips))

        # model presence: batch + new vendors
        results['has_batch'] = await page.evaluate("() => models.some(m=>m.id.indexOf(':batch')>=0)")
        results['has_ibm'] = await page.evaluate("() => models.some(m=>m.id.startsWith('ibm-granite/'))")
        results['vendor_groups'] = await page.evaluate("() => document.querySelectorAll('#mlist .vgroup').length")

        # mobile overflow check on landing
        await page.evaluate("() => closeModels()")
        await page.wait_for_timeout(300)
        results['scrollWidth_home'] = await page.evaluate("() => document.documentElement.scrollWidth")

        await page.screenshot(path=os.path.join(OUT, 'local_home_390.png'), full_page=False)

        # models page screenshot: open modal then shoot
        await page.evaluate("() => openModels()")
        await page.wait_for_timeout(600)
        await page.screenshot(path=os.path.join(OUT, 'local_models_390.png'), full_page=False)

        # zh page check
        page2 = await browser.new_page(viewport={'width': 390, 'height': 844})
        await page2.goto(f'http://127.0.0.1:{PORT}/zh.html', wait_until='networkidle')
        await page2.wait_for_timeout(2000)
        results['zh_dispN'] = await page2.evaluate("() => dispN()")
        results['zh_info'] = await page2.evaluate("() => modelInfo(models.find(m=>m.id==='openai/gpt-6.2-astra')||models[0])")
        results['zh_chips'] = await page2.evaluate("() => Array.from(document.querySelectorAll('#chips .chip')).map(c=>c.textContent)")
        results['zh_scrollWidth'] = await page2.evaluate("() => document.documentElement.scrollWidth")
        await browser.close()
    ctx.shutdown()
    print(json.dumps(results, ensure_ascii=False, indent=1))

asyncio.run(main())
