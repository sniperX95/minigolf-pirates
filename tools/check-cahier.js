// Contrôle d'un cahier sorti par src/cahier.js, page par page, dans le navigateur qui l'imprime :
// en-tête (Fixation, Charge, conditions) en 4 lignes au plus et fini avant le rendu (52 mm), liste des couleurs finie
// avant la marge du bas, aucun tiret cadratin ni demi-cadratin, Fixation et EN 13501-1 sur chaque page, et pour la
// version anglaise aucun reste de français (accents, mots courants).
//   node tools/check-cahier.js out/cahier-en.html [en]
const path = require('path');
const { chromium } = require('playwright-core');

const [file, lang = 'fr'] = process.argv.slice(2);
const FRENCH = /[éèêàùçôîœ]|\b(le|la|les|des|du|et|sur|sous|avec|sans|dans|pour|une?)\b/i;
const DASHES = new RegExp(`[${String.fromCharCode(0x2013, 0x2014)}]`);       // écrits en code : ce fichier n'en contient aucun

(async () => {
  const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || 'chrome' });
  const page = await browser.newPage();
  await page.goto('file://' + path.resolve(file));
  const rows = await page.evaluate(() => {
    const mm = (px) => px * 25.4 / 96;
    return [...document.querySelectorAll('section.page')].map((sec) => {
      const top = sec.getBoundingClientRect().top;
      const fx = sec.querySelector('.fx'), co = sec.querySelector('.co');
      const lh = parseFloat(getComputedStyle(fx).lineHeight);
      return {
        title: sec.querySelector('h1').textContent,
        fxLines: Math.round(fx.getBoundingClientRect().height / lh),
        fxEnd: mm(fx.getBoundingClientRect().bottom - top),
        coEnd: co ? mm(co.getBoundingClientRect().bottom - top) : 0,
        text: sec.innerText,
      };
    });
  });
  await browser.close();
  let bad = 0;
  for (const r of rows) {
    const errs = [];
    if (r.fxLines > 4) errs.push(`en-tête sur ${r.fxLines} lignes`);
    if (r.fxEnd > 50.9) errs.push(`en-tête fini à ${r.fxEnd.toFixed(1)} mm`);
    if (r.coEnd > 279.7) errs.push(`couleurs finies à ${r.coEnd.toFixed(1)} mm`);
    if (DASHES.test(r.text)) errs.push('tiret cadratin ou demi-cadratin');
    if (!/Fixation|Fixing/.test(r.text)) errs.push('pas de fixation');
    if (!/EN 13501-1/.test(r.text)) errs.push('pas de EN 13501-1');
    if (lang === 'en') {
      const hits = r.text.split('\n').filter((l) => FRENCH.test(l) && !/GARE AU KRAKEN|MINI-GOLF|LE REPAIRE/.test(l));
      if (hits.length) errs.push(`français : ${hits.slice(0, 2).join(' | ')}`);
    }
    if (errs.length) bad++;
    console.log(`${errs.length ? 'KO' : 'ok'}  ${r.title.padEnd(40)} en-tête ${r.fxLines} l. ${r.fxEnd.toFixed(1)} mm, couleurs ${r.coEnd.toFixed(1)} mm${errs.length ? '  ' + errs.join(' ; ') : ''}`);
  }
  console.log(`${rows.length} pages, ${bad} en défaut`);
  process.exit(bad ? 1 : 0);
})();
