/* i18n residue scan: visible untranslated strings on zh/ja/ko/ar/en pages */
const { chromium } = require('playwright');
const path = require('path');
const ROOT = '/root/workspace/projects/3379882/onepass-ai';
const pages = ['app/zh.html','app/ja.html','app/ko.html','app/ar.html','app/en.html','app/index.html','index.html'];
// en.html may not exist; handle below
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/local/bin/chromium', args: ['--no-sandbox'] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  for (const p of pages) {
    let url = 'file://' + path.join(ROOT, p);
    try {
      await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 15000 });
    } catch (e) { console.log(p, 'LOAD-FAIL', String(e).slice(0, 80)); continue; }
    await page.waitForTimeout(1200);
    const texts = await page.evaluate(() => {
      const out = [];
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      let n;
      while ((n = walker.nextNode())) {
        const t = n.textContent.replace(/\u00a0/g, ' ').trim();
        if (!t || t.length < 2) continue;
        const st = window.getComputedStyle(n.parentElement || document.body);
        if (st.display === 'none' || st.visibility === 'hidden') continue;
        out.push(t);
      }
      return out;
    });
    const isLang = p.match(/app\/([a-z-]+)\.html/);
    const lang = isLang ? isLang[1] : 'root-en';
    let residue = [];
    for (const t of texts) {
      if (lang === 'en' || lang === 'root-en') {
        // flag CJK residue on English pages
        if (/[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]/.test(t)) residue.push(t);
      } else {
        // flag English sentences (3+ consecutive ascii words) on zh/ja/ko/ar pages
        const asciiWords = t.match(/[A-Za-z][A-Za-z'’\-]*/g) || [];
        const hasCJK = /[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af\u0600-\u06ff]/.test(t);
        if (!hasCJK && asciiWords.length >= 3 && !/^(OnePass|OpenRouter|GPT|Claude|Gemini|DeepSeek)/.test(t) === false) residue.push(t);
        else if (!hasCJK && asciiWords.length >= 4) residue.push(t);
      }
    }
    residue = [...new Set(residue)].slice(0, 25);
    console.log('==== ' + p + ' residue=' + residue.length);
    residue.forEach(r => console.log('   | ' + r.slice(0, 110)));
  }
  await browser.close();
})();
