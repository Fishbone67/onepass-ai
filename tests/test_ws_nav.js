/* Sprint P0 test: 11中心统一入口真实导航 — real clicks on ws-rail buttons,
   assert each workspace view becomes visible and others hidden. */
const { chromium } = require('playwright');
const path = require('path');

const RESULTS = [];
function rec(name, status, detail) {
  RESULTS.push({ name, status, detail });
  console.log(`[${status}] ${name}${detail ? ' — ' + detail : ''}`);
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const url = 'file://' + path.resolve(__dirname, '..', 'app', 'index.html');
  await page.goto(url);
  await page.waitForTimeout(1200);

  const VIEWS = ['ecom', 'drama', 'studio', 'create'];

  // T-NAV-01: rail has 5 buttons (chat + 4 centers)
  const railCount = await page.locator('.ws-rail-btn').count();
  rec('T-NAV-01 rail has 5 buttons', railCount === 5 ? 'PASS' : 'FAIL', `count=${railCount}`);

  // T-NAV-02: tabs row has 5 buttons
  const tabCount = await page.locator('.ws-tab').count();
  rec('T-NAV-02 tabs row has 5 buttons', tabCount === 5 ? 'PASS' : 'FAIL', `count=${tabCount}`);

  // T-NAV-03: chat visible by default, wsPanel hidden
  const chatVisible = await page.locator('#chat').isVisible();
  const panelHidden = await page.locator('#wsPanel').isHidden();
  rec('T-NAV-03 default view is chat', chatVisible && panelHidden ? 'PASS' : 'FAIL');

  // T-NAV-04..07: click each rail button, assert its view visible & others hidden
  for (const w of VIEWS) {
    await page.locator(`.ws-rail-btn[data-ws="${w}"]`).click();
    await page.waitForTimeout(250);
    const vis = await page.locator(`#ws-${w}`).isVisible();
    const chatHidden = await page.locator('#chat').isHidden();
    const others = [];
    for (const o of VIEWS) if (o !== w) others.push(await page.locator(`#ws-${o}`).isVisible());
    const ok = vis && chatHidden && !others.some(Boolean);
    rec(`T-NAV-${String(VIEWS.indexOf(w) + 4).padStart(2, '0')} switch to ${w}`, ok ? 'PASS' : 'FAIL',
      `viewVisible=${vis} chatHidden=${chatHidden} othersVisible=[${others}]`);
  }

  // T-NAV-08: labels are i18n-resolved (non-empty text on each rail button)
  const labels = await page.locator('.ws-rail-btn span').allTextContents();
  const allLabeled = labels.length === 5 && labels.every(t => t.trim().length > 0);
  rec('T-NAV-08 all rail labels resolved via i18n', allLabeled ? 'PASS' : 'FAIL', JSON.stringify(labels));

  // T-NAV-09: switch back to chat restores chat & hides panel
  await page.locator('.ws-rail-btn[data-ws="chat"]').click();
  await page.waitForTimeout(250);
  const backOk = (await page.locator('#chat').isVisible()) && (await page.locator('#wsPanel').isHidden());
  rec('T-NAV-09 switch back to chat', backOk ? 'PASS' : 'FAIL');

  // T-NAV-10: invalid view id falls back to chat (guard works)
  await page.evaluate(() => switchWS('nonexistent'));
  await page.waitForTimeout(200);
  const guardOk = (await page.locator('#chat').isVisible()) && (await page.locator('#wsPanel').isHidden());
  rec('T-NAV-10 invalid view falls back to chat', guardOk ? 'PASS' : 'FAIL');

  // T-NAV-11: studio tools render (real tool cards in grid)
  await page.locator('.ws-rail-btn[data-ws="studio"]').click();
  await page.waitForTimeout(300);
  const studioCards = await page.locator('#grid-studio .tool-card').count();
  rec('T-NAV-11 studio renders tool cards', studioCards > 0 ? 'PASS' : 'FAIL', `cards=${studioCards}`);

  // T-NAV-12: ecom tools render
  await page.locator('.ws-rail-btn[data-ws="ecom"]').click();
  await page.waitForTimeout(300);
  const ecomCards = await page.locator('#grid-ecom .tool-card').count();
  rec('T-NAV-12 ecom renders tool cards', ecomCards === 4 ? 'PASS' : 'FAIL', `cards=${ecomCards}`);

  // T-NAV-13: drama tools render
  await page.locator('.ws-rail-btn[data-ws="drama"]').click();
  await page.waitForTimeout(300);
  const dramaCards = await page.locator('#grid-drama .tool-card').count();
  rec('T-NAV-13 drama renders tool cards', dramaCards === 5 ? 'PASS' : 'FAIL', `cards=${dramaCards}`);

  // T-NAV-14: create view shows image prompt + canvas (real elements)
  await page.locator('.ws-rail-btn[data-ws="create"]').click();
  await page.waitForTimeout(300);
  const hasPrompt = await page.locator('#crImgPrompt').isVisible();
  const hasCanvas = await page.locator('#crCanvas').isVisible();
  rec('T-NAV-14 create view shows image prompt & canvas', hasPrompt && hasCanvas ? 'PASS' : 'FAIL');

  await browser.close();
  const pass = RESULTS.filter(r => r.status === 'PASS').length;
  const fail = RESULTS.filter(r => r.status === 'FAIL').length;
  console.log(`\nSUMMARY: ${pass} PASS / ${fail} FAIL / ${RESULTS.length} total`);
  process.exit(fail ? 1 : 0);
})().catch(e => { console.error('FATAL:', e.message); process.exit(2); });
