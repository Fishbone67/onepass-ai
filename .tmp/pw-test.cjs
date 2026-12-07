const { chromium } = require('playwright');
const fs = require('fs');
const OUT = '/root/workspace/projects/3379882/AI聚合平台/site/.tmp/shots';
fs.mkdirSync(OUT, { recursive: true });

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  const errors = [];
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push('console: ' + m.text()); });

  const base = 'http://localhost:8901';

  // 1. landing page: nav entry injected?
  await page.goto(base + '/index.html', { waitUntil: 'networkidle' });
  const link = await page.$('#opAuthLink');
  console.log('nav entry injected:', !!link);
  const overflow1 = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);
  console.log('landing 390px overflow:', overflow1);
  await page.screenshot({ path: OUT + '/landing-nav.png' });

  // 2. dashboard login page
  await page.goto(base + '/dashboard.html', { waitUntil: 'networkidle' });
  await page.screenshot({ path: OUT + '/01-login.png', fullPage: false });
  const ovf = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);
  console.log('dashboard login 390px overflow:', ovf);

  // 3. social tab
  await page.click('#atSocial');
  await page.screenshot({ path: OUT + '/02-login-social.png' });

  // 4. register flow
  await page.click('#atEmail');
  await page.click('#modeSignUp');
  await page.fill('#fName', 'Tester');
  await page.fill('#fEmail', 'tester@example.com');
  await page.fill('#fPass', 'secret123');
  await page.click('#btnEmailGo');
  await page.waitForTimeout(600);
  const appVisible = await page.isVisible('#appView');
  console.log('after signup app view visible:', appVisible);
  await page.screenshot({ path: OUT + '/03-overview.png' });

  // 5. balance tab
  await page.click('#tabBalance');
  await page.waitForTimeout(200);
  await page.screenshot({ path: OUT + '/04-balance.png' });

  // 6. usage tab
  await page.click('#tabUsage');
  await page.waitForTimeout(200);
  await page.screenshot({ path: OUT + '/05-usage.png' });
  const usageRows = await page.$$eval('#usageList .urow', els => els.length);
  console.log('usage rows rendered:', usageRows);

  // 7. CSV export works
  const dl = page.waitForEvent('download', { timeout: 5000 }).catch(() => null);
  await page.click('#btnCsv');
  const d = await dl;
  console.log('csv download:', d ? await d.suggestedFilename() : 'FAILED');

  // 8. keys tab: add a key
  await page.click('#tabKeys');
  await page.fill('#kLabel', 'My OpenRouter');
  await page.fill('#kVal', 'sk-or-v1-abc123def456');
  await page.click('#btnAddKey');
  await page.waitForTimeout(200);
  const keyRows = await page.$$eval('#keyList .lrow', els => els.length);
  console.log('key rows:', keyRows);
  await page.screenshot({ path: OUT + '/06-keys.png' });

  // 9. assets + history
  await page.click('#tabAssets');
  await page.waitForTimeout(150);
  await page.screenshot({ path: OUT + '/07-assets.png' });
  await page.click('#tabHistory');
  await page.waitForTimeout(150);
  await page.screenshot({ path: OUT + '/08-history.png' });

  // 10. zh check
  await page.goto(base + '/dashboard.html?lang=zh', { waitUntil: 'networkidle' });
  await page.waitForTimeout(300);
  const zhTitle = await page.textContent('#tabOverview').catch(() => '');
  console.log('zh tab label:', zhTitle);
  await page.screenshot({ path: OUT + '/09-zh-overview.png' });

  // 11. session persistence + logout
  await page.goto(base + '/dashboard.html', { waitUntil: 'networkidle' });
  await page.waitForTimeout(400);
  const stillIn = await page.isVisible('#appView');
  console.log('session persisted (app view on reload):', stillIn);
  await page.click('#btnLogout');
  await page.waitForTimeout(400);
  const backToAuth = await page.isVisible('#authView');
  console.log('logout returns to auth view:', backToAuth);

  console.log('JS errors:', errors.length ? errors : 'none');
  await browser.close();
})();
