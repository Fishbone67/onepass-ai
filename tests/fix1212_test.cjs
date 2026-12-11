/* OnePass fix-main-1212 sandbox test: 10 workspaces + theme + links */
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/local/bin/chromium', args: ['--no-sandbox'] });
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  const base = 'file:///root/workspace/projects/3379882/onepass-ai/app/index.html';
  const results = [];
  const t = (name, pass, note) => results.push({ name, pass, note });

  // Mock a signed-in session so the visitor gate lets enterApp through.
  // Must be re-injected after every load: auth.js overwrites window.OPAuth.
  const mockSession = () => page.evaluate(() => {
    window.OPAuth = { getSession: () => Promise.resolve({ user: { id: 'test', email: 'test@example.com' } }) };
  });
  await page.goto(base, { waitUntil: 'domcontentloaded' });
  await mockSession();
  // dismiss settings modal if any
  await page.waitForTimeout(800);

  // Theme: default light
  const darkOnLoad = await page.evaluate(() => document.documentElement.classList.contains('dark'));
  t('default-light', !darkOnLoad, darkOnLoad ? 'dark class present on first load' : 'no dark class');
  // Toggle works
  await page.evaluate(() => { try { localStorage.setItem('op_theme', 'dark'); } catch (e) {} });
  await page.reload({ waitUntil: 'domcontentloaded' });
  await mockSession();
  await page.waitForTimeout(500);
  const darkAfter = await page.evaluate(() => document.documentElement.classList.contains('dark'));
  t('dark-toggle-persists', darkAfter, 'op_theme=dark -> dark class ' + darkAfter);
  await page.evaluate(() => { try { localStorage.setItem('op_theme', 'light'); } catch (e) {} });
  await page.reload({ waitUntil: 'domcontentloaded' });
  await mockSession();
  await page.waitForTimeout(500);

  // Enter app
  await page.evaluate(() => enterApp());
  await page.waitForTimeout(800);

  const wsList = ['chat', 'ecom', 'drama', 'studio', 'create', 'prod', 'game', 'free', 'auto', 'code', 'research'];
  for (const w of wsList) {
    try {
      await page.evaluate(w2 => switchWS(w2), w);
      await page.waitForTimeout(300);
      const state = await page.evaluate(w2 => {
        const panel = document.getElementById('wsPanel');
        if (w2 === 'chat') {
          // chat is the default view: panel hidden means chat is showing
          const visible = panel && panel.style.display === 'none';
          return { visible, cards: -1 };
        }
        const view = document.getElementById('ws-' + w2);
        const visible = panel && panel.style.display !== 'none' && view && !view.hidden;
        let cards = 0;
        const grid = document.getElementById('grid-' + w2);
        if (grid) cards = grid.querySelectorAll('.tool-card').length;
        return { visible, cards };
      }, w);
      t('ws-' + w, state.visible, 'visible=' + state.visible + ' cards=' + state.cards);
    } catch (e) {
      t('ws-' + w, false, String(e).slice(0, 120));
    }
  }

  // Free tools actually run (no API key needed)
  await page.evaluate(() => switchWS('free'));
  await page.waitForTimeout(200);
  try {
    await page.evaluate(() => openTool('free', 'b64'));
    await page.waitForTimeout(200);
    await page.fill('#trInput', 'hello onepass');
    await page.evaluate(() => wsRun());
    await page.waitForTimeout(800);
    const out = await page.evaluate(() => document.getElementById('trOut').textContent);
    t('free-b64', out.includes('aGVsbG8') || out.toLowerCase().includes('agvsbgv'), out.slice(0, 60));
  } catch (e) { t('free-b64', false, String(e).slice(0, 120)); }

  // Research calculator
  try {
    await page.evaluate(() => switchWS('research'));
    await page.waitForTimeout(200);
    await page.fill('#rsInP', '2'); await page.fill('#rsOutP', '8');
    await page.fill('#rsInT', '2000'); await page.fill('#rsOutT', '1000'); await page.fill('#rsQpd', '50');
    await page.evaluate(() => rsCalc());
    await page.waitForTimeout(300);
    const perQ = await page.evaluate(() => document.getElementById('rsPerQ').textContent);
    t('research-calc', perQ.startsWith('$'), perQ);
  } catch (e) { t('research-calc', false, String(e).slice(0, 120)); }

  // Pricing: $10 one-time unlock intact
  const price = await page.evaluate(() => document.body.innerHTML.includes('$10'));
  t('pricing-10-usd', price, 'body contains $10');

  // No dead old-site links
  const deadLinks = await page.evaluate(() => {
    const bad = [];
    document.querySelectorAll('a[href]').forEach(a => {
      const h = a.getAttribute('href') || '';
      if (h.includes('ai-canvas-video') || h.includes('postmint')) bad.push(h);
    });
    return bad;
  });
  t('no-dead-links', deadLinks.length === 0, deadLinks.join(','));

  // Console errors
  const errors = [];
  page.on('pageerror', e => errors.push(String(e).slice(0, 100)));
  await page.evaluate(() => switchWS('studio'));
  await page.waitForTimeout(400);
  t('no-js-errors', errors.length === 0, errors.join(' | ').slice(0, 200));

  let pass = 0, fail = 0;
  for (const r of results) { if (r.pass) pass++; else fail++; console.log((r.pass ? 'PASS' : 'FAIL') + '  ' + r.name + '  ' + r.note); }
  console.log('SUMMARY: ' + pass + ' PASS / ' + fail + ' FAIL');
  await browser.close();
  process.exit(fail > 0 ? 1 : 0);
})();
