const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  page.on('console', m => { if (m.type() === 'error') console.log('CONSOLE:', m.text(), m.location ? m.location().url : ''); });
  page.on('requestfailed', r => console.log('REQFAIL:', r.url().slice(0, 100), r.failure() && r.failure().errorText));
  await page.goto('http://localhost:8901/index.html', { waitUntil: 'networkidle' });
  const info = await page.evaluate(() => {
    const doc = document.documentElement;
    const bad = [];
    const vw = doc.clientWidth;
    document.querySelectorAll('*').forEach(el => {
      const r = el.getBoundingClientRect();
      if (r.right > vw + 1 || r.left < -1) {
        if (bad.length < 12) bad.push(el.tagName + '.' + (el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className) + ' right=' + Math.round(r.right) + ' left=' + Math.round(r.left));
      }
    });
    return { scrollW: doc.scrollWidth, clientW: vw, bad };
  });
  console.log(JSON.stringify(info, null, 1));
  await browser.close();
})();
