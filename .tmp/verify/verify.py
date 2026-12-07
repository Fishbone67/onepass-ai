import asyncio, json
from playwright.async_api import async_playwright

BASE = "http://localhost:8901/"
OUT = "/root/workspace/projects/3379882/AI聚合平台/site/.tmp/verify/"
results = {}

async def overflow_check(page):
    return await page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--ignore-certificate-errors"])
        ctx = await browser.new_context(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True, ignore_https_errors=True)
        page = await ctx.new_page()

        # 1. Landing page as guest — free notice + models
        await page.goto(BASE + "index.html", wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(3000)
        results["landing_overflow"] = await overflow_check(page)
        body = await page.content()
        results["free_notice_present"] = ("no sign-up" in body.lower() or "no sign" in body.lower())
        results["premium_notice_present"] = ("premium" in body.lower() or "create your free account" in body.lower())
        # check no hardcoded 380/470 in the free/paid notice
        results["signin_btn"] = await page.locator("a[href*='dashboard'], #navAuth, .nav-auth").count()
        await page.screenshot(path=OUT+"01_landing_guest.png", full_page=False)

        # 2. Login page
        await page.goto(BASE + "dashboard.html", wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(2500)
        results["login_overflow"] = await overflow_check(page)
        results["demo_banner"] = await page.locator("text=/demo/i").count()
        await page.screenshot(path=OUT+"02_login.png", full_page=False)

        # 3. Register flow (demo mode): switch to sign-up, fill email+password
        try:
            tab = page.locator("text=/sign up|register|create account/i").first
            await tab.click(timeout=5000)
            await page.wait_for_timeout(800)
        except Exception as e:
            results["signup_tab_error"] = str(e)[:120]
        await page.screenshot(path=OUT+"03_signup.png", full_page=False)
        email = f"verify{int(asyncio.get_event_loop().time()*1000)}@test.com"
        filled = True
        for sel, val in [("input[type='email']", email), ("input[type='password']", "Test1234!")]:
            try:
                await page.locator(sel).first.fill(val, timeout=4000)
            except Exception as e:
                filled = False
                results["fill_error"] = f"{sel}: {str(e)[:100]}"
        if filled:
            try:
                await page.locator("button:has-text('Sign up'), button:has-text('Create'), button[type='submit']").first.click(timeout=4000)
                await page.wait_for_timeout(2500)
            except Exception as e:
                results["submit_error"] = str(e)[:120]
        await page.screenshot(path=OUT+"04_after_register.png", full_page=False)
        results["after_register_overflow"] = await overflow_check(page)
        results["dashboard_visible"] = await page.locator("text=/balance|overview/i").count() > 0

        # 4. Dashboard overview
        await page.screenshot(path=OUT+"05_dashboard_overview.png", full_page=False)

        # 5. Usage tab with transparency statement
        try:
            await page.locator("text=/usage|spend|consumption/i").first.click(timeout=4000)
            await page.wait_for_timeout(1200)
        except Exception as e:
            results["usage_tab_error"] = str(e)[:100]
        results["usage_overflow"] = await overflow_check(page)
        body2 = await page.content()
        results["transparency_statement"] = ("transparency" in body2.lower() or "verify" in body2.lower())
        await page.screenshot(path=OUT+"06_usage_transparency.png", full_page=False)

        # 6. Balance tab
        try:
            await page.locator("text=/balance/i").first.click(timeout=4000)
            await page.wait_for_timeout(1200)
        except Exception as e:
            results["balance_tab_error"] = str(e)[:100]
        results["balance_overflow"] = await overflow_check(page)
        await page.screenshot(path=OUT+"07_balance.png", full_page=False)

        await browser.close()
    print(json.dumps(results, indent=1, ensure_ascii=False))

asyncio.run(main())
