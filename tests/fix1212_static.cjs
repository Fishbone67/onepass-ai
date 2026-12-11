/* fix-main-1212 static self-check: language switcher, theme, links, sitemap, pricing */
const fs = require('fs');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const results = [];
const t = (name, pass, note) => results.push({ name, pass, note: note || '' });
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
const exists = f => fs.existsSync(path.join(ROOT, f));

const LANGS = ['zh','ja','ko','de','fr','es','pt','ru','ar','it','tr','id','th','vi','hi','pl','nl','sv','uk'];
const langPages = ['app/index.html', ...LANGS.map(l => `app/${l}.html`)];
const publicPages = ['index.html','about.html','privacy.html','terms.html','refund.html',
  ...langPages, 'app/workspace.html','app/agents.html','app/dashboard.html','app/admin.html','app/admin-stats.html'];

// 1. lang-menu: 20 entries on every language page, targets exist
for (const p of langPages) {
  const s = read(p);
  const m = s.match(/<div class="lang-menu">([\s\S]*?)<\/div>/);
  if (!m) { t('langmenu:' + p, false, 'no lang-menu'); continue; }
  const links = [...m[1].matchAll(/<a href="([^"]+)"/g)].map(x => x[1]);
  t('langmenu-count:' + p, links.length === 20, 'items=' + links.length);
  let bad = [];
  for (const h of links) {
    let rel = h.startsWith('https://fishbone67.github.io/onepass-ai/')
      ? h.replace('https://fishbone67.github.io/onepass-ai/', '')
      : path.normalize(path.join(path.dirname(p), h));
    if (!exists(rel)) bad.push(h);
  }
  t('langmenu-targets:' + p, bad.length === 0, bad.join(','));
}
// root index lang links
{
  const s = read('index.html');
  const links = [...s.matchAll(/href="\.?\/?app\/([a-z-]+)\.html"/g)].map(x => 'app/' + x[1] + '.html');
  const uniq = [...new Set(links)];
  t('root-lang-links', uniq.length >= 20, 'unique=' + uniq.length + ' missing=' + uniq.filter(f => !exists(f)).join(','));
}

// 2. theme toggle present everywhere public; no dark-by-default pattern
for (const p of publicPages) {
  const s = read(p);
  t('theme:' + p, /toggleTheme|btnTheme|themeFix/.test(s), '');
  t('no-dark-default:' + p, !/!==\s*'light'/.test(s), '');
}

// 3. no old-domain links anywhere outside docs/
{
  let offenders = [];
  const walk = d => {
    for (const e of fs.readdirSync(d, { withFileTypes: true })) {
      if (e.name === 'docs' || e.name === '.git' || e.name === 'node_modules') continue;
      const fp = path.join(d, e.name);
      if (e.isDirectory()) walk(fp);
      else if (/\.(html|js|css|xml|json|md|txt)$/.test(e.name)) {
        const s = fs.readFileSync(fp, 'utf8');
        if (/postmint|ai-canvas-video/i.test(s)) offenders.push(path.relative(ROOT, fp));
      }
    }
  };
  walk(ROOT);
  t('no-old-domain', offenders.length === 0, offenders.join(','));
}

// 4. all internal hrefs resolve (html files)
{
  let bad = [];
  for (const p of publicPages) {
    const s = read(p);
    const dir = path.dirname(p);
    for (const mm of s.matchAll(/href="([^"]+)"/g)) {
      const h = mm[1];
      if (/^(https?:)?\/\//.test(h) || h.startsWith('mailto:') || h.startsWith('#') || h.startsWith('javascript:')) {
        if (/^https:\/\/fishbone67\.github\.io\/onepass-ai\//.test(h)) {
          const rel = h.replace('https://fishbone67.github.io/onepass-ai/', '').split('#')[0].split('?')[0];
          if (rel && !exists(rel)) bad.push(p + ' -> ' + h);
        }
        continue;
      }
      const rel = path.normalize(path.join(dir, h.split('#')[0].split('?')[0]));
      if (/\.(html|css|js|xml|txt|json|png|svg|ico)$/.test(rel) && !exists(rel)) bad.push(p + ' -> ' + h);
    }
  }
  t('internal-hrefs', bad.length === 0, bad.slice(0, 8).join(' | '));
}

// 5. sitemap URLs map to files
{
  const s = read('sitemap.xml');
  const urls = [...s.matchAll(/<loc>([^<]+)<\/loc>/g)].map(x => x[1]
    .replace('https://fishbone67.github.io/onepass-ai/', ''));
  const missing = urls.filter(u => u && !exists(u));
  t('sitemap-files', missing.length === 0, 'urls=' + urls.length + ' missing=' + missing.join(','));
}

// 6. pricing copy
{
  const s = read('index.html');
  t('pricing-10', /\$10/.test(s), '');
  const a = read('app/index.html');
  t('pricing-10-app', /\$10/.test(a), '');
  // min top-up copy lives on the app landing page (how-to-top-up section)
  const w = read('app/index.html');
  t('pricing-5-min-app', /top up from \$5|最低充 \$5|from \$5/.test(w), '');
}

// 7. hreflang cluster = 21 on every language page
for (const p of langPages) {
  const n = (read(p).match(/rel="alternate"/g) || []).length;
  t('hreflang:' + p, n === 21, 'count=' + n);
}

let fail = 0;
for (const r of results) { if (!r.pass) fail++; console.log((r.pass ? 'PASS' : 'FAIL') + '  ' + r.name + (r.note ? '  [' + r.note + ']' : '')); }
console.log(`\n${results.length - fail} PASS / ${fail} FAIL`);
process.exit(fail ? 1 : 0);
