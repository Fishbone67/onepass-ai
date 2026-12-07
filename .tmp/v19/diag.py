import asyncio, json
from playwright.async_api import async_playwright
URL = "https://fishbone67.github.io/onepass-ai/app/index.html"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--ignore-certificate-errors"])
        pg = await b.new_page(viewport={"width":390,"height":844}, ignore_https_errors=True)
        await pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
        await pg.wait_for_timeout(8000)
        off = await pg.evaluate("""() => {
            const bad = [];
            const W = 390;
            document.querySelectorAll('*').forEach(el => {
                const r = el.getBoundingClientRect();
                if (r.right > W + 1 && r.width > 0) {
                    bad.push({tag: el.tagName, cls: (el.className||'').toString().slice(0,40), right: Math.round(r.right), w: Math.round(r.width)});
                }
            });
            return bad.slice(0, 25);
        }""")
        print("HOME_OFFENDING:", json.dumps(off, ensure_ascii=False))
        # models: scroll through list to trigger lazy load, then list broken srcs
        await pg.evaluate("enterApp(); openModels()")
        await pg.wait_for_timeout(2000)
        await pg.evaluate("""async () => { const box=document.getElementById('mlist'); for(let y=0;y<box.scrollHeight;y+=600){box.scrollTop=y;await new Promise(r=>setTimeout(r,100))} box.scrollTop=0; }""")
        await pg.wait_for_timeout(3000)
        broken = await pg.evaluate("""() => Array.from(document.querySelectorAll('.mitem img.micon')).filter(i=>i.naturalWidth===0).map(i=>i.getAttribute('src')).filter((v,i,a)=>a.indexOf(v)===i)""")
        print("BROKEN_SRCS:", json.dumps(broken))
        await b.close()
asyncio.run(main())
