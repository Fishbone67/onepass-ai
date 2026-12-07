const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  await page.goto('http://localhost:8901/index.html', { waitUntil: 'domcontentloaded' });
  const r = await page.evaluate(() => {
    const doc = document.documentElement;
    const w = () => doc.scrollWidth;
    const before = w();
    const link = document.getElementById('opAuthLink');
    if (link) link.remove();
    const after = w();
    return { before, after };
  });
  console.log('scrollWidth with link:', r.before, '| without link:', r.after);
  await browser.close();
})();
