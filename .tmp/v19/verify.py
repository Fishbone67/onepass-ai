import asyncio, json
from playwright.async_api import async_playwright

URL = "https://fishbone67.github.io/onepass-ai/app/index.html"
OUT = "/root/workspace/projects/3379882/AI聚合平台/site/.tmp/v19"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--ignore-certificate-errors"])
        pg = await b.new_page(viewport={"width":390,"height":844}, ignore_https_errors=True)
        await pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
        await pg.wait_for_timeout(8000)
        # home screenshot
        await pg.screenshot(path=f"{OUT}/home_390.png", full_page=False)
        m = await pg.evaluate("""() => ({
            sw: document.documentElement.scrollWidth,
            bw: document.body.scrollWidth,
            icons: Array.from(document.querySelectorAll('.orb img')).filter(i=>i.naturalWidth>0).length,
            orbs: document.querySelectorAll('.orb').length,
            tcount: document.getElementById('tCount')?.textContent || ''
        })""")
        print("HOME:", json.dumps(m))
        # open models panel
        await pg.evaluate("enterApp(); openModels()")
        await pg.wait_for_timeout(3000)
        m2 = await pg.evaluate("""() => {
            const items = document.querySelectorAll('.mitem').length;
            const info = document.querySelectorAll('.mitem .tag.info').length;
            const icons = Array.from(document.querySelectorAll('.mitem img.micon')).filter(i=>i.naturalWidth>0).length;
            const broken = Array.from(document.querySelectorAll('.mitem img.micon')).filter(i=>i.naturalWidth===0).length;
            const chips = Array.from(document.querySelectorAll('#chips .chip')).map(c=>c.textContent);
            const pill = document.getElementById('pill')?.textContent || '';
            return {items, info, icons, broken, chips, pill,
                    sw: document.documentElement.scrollWidth, bw: document.body.scrollWidth};
        }""")
        print("MODELS:", json.dumps(m2, ensure_ascii=False))
        await pg.screenshot(path=f"{OUT}/models_390.png", full_page=False)
        # test info toggle
        if m2["info"]:
            await pg.evaluate("""() => { const t=document.querySelector('.mitem .tag.info'); t.click(); }""")
            await pg.wait_for_timeout(300)
            vis = await pg.evaluate("""() => { const d=document.querySelector('.mitem .mdesc'); return d ? getComputedStyle(d).display : 'none'; }""")
            print("INFO_TOGGLE_DISPLAY:", vis)
        await b.close()

asyncio.run(main())
