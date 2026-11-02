// Construit le dossier : HTML -> PDF A3 + aperçus PNG.
// Usage : node src/build.js [fr|en] [id,id...] [--png] [--pdf] [--dsf=2]
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright-core');
const S = require('./sheet');

const ROOT = path.join(__dirname, '..');
const OUT = path.join(ROOT, 'out');
const args = process.argv.slice(2);
const lang = args.find((a) => a === 'fr' || a === 'en') || 'fr';
const ids = (args.find((a) => /^\d\d(,\d\d)*$/.test(a)) || '').split(',').filter(Boolean);
const want = (f) => args.includes(f);
const dsf = Number((args.find((a) => a.startsWith('--dsf=')) || '--dsf=1').slice(6));
const front = want('--front') || !ids.length;

const { loadAll } = require('./fiches');

async function main() {
  const all = loadAll();
  const structs = all.filter((s) => !ids.length || ids.includes(s.id));
  const pages = [];
  if (front && fs.existsSync(path.join(__dirname, 'front.js'))) require('./front').pages(lang, all).forEach((p) => pages.push(p));
  for (const s of structs) S.pieceSheets(s, lang).forEach((p) => pages.push(p));
  fs.mkdirSync(OUT, { recursive: true });
  const tag = ids.length ? `-${ids.join('_')}` : '';
  const htmlPath = path.join(OUT, `dossier-${lang}${tag}.html`);
  fs.writeFileSync(htmlPath, S.doc(pages));
  console.log('html', htmlPath, (fs.statSync(htmlPath).size / 1024).toFixed(0), 'Ko', pages.length, 'feuilles');
  if (!want('--png') && !want('--pdf')) return;
  const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || 'chrome' });
  const ctx = await browser.newContext({ viewport: { width: 1588, height: 1123 }, deviceScaleFactor: dsf });
  const page = await ctx.newPage();
  await page.goto('file:///' + htmlPath.replace(/\\/g, '/'), { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  if (want('--png')) {
    const pd = path.join(OUT, 'png');
    fs.mkdirSync(pd, { recursive: true });
    const secs = await page.$$('section.page');
    for (let i = 0; i < secs.length; i++) {
      const f = path.join(pd, `${lang}${tag}-p${String(i + 1).padStart(2, '0')}.png`);
      await secs[i].screenshot({ path: f });
      console.log('png', f);
    }
  }
  if (want('--pdf')) {
    const f = path.join(OUT, `Decors-pirates-FG-PIR-${lang.toUpperCase()}${tag}.pdf`);
    await page.pdf({ path: f, width: '420mm', height: '297mm', printBackground: true, preferCSSPageSize: true });
    console.log('pdf', f, (fs.statSync(f).size / 1024 / 1024).toFixed(1), 'Mo');
  }
  await browser.close();
}

main().catch((e) => { console.error(e); process.exit(1); });
