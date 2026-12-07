import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--ignore-certificate-errors","--no-sandbox"])
        pg = await b.new_page()
        try:
            r = await pg.goto("https://fishbone67.github.io/onepass-ai/app/index.html", timeout=30000)
            print("status:", r.status if r else None)
        except Exception as e:
            print("ERR:", str(e)[:300])
        await b.close()
asyncio.run(main())
