// Planche de choix : pour chaque pièce, la référence principale, les secondaires, ce qu'on reprend, ce qu'on fait mieux.
// node src/shortlist.js [fr|en]  -> out/png/choix-references-{lang}-N.png (5 pièces par image)
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright-core');
const REFS = require('./refs');

const lang = process.argv[2] === 'en' ? 'en' : 'fr';
const OUT = path.join(__dirname, '..', 'out', 'png');
const NAMES = {
  '01': ['Tonneau de rhum', 'Rum barrel'], '02': ['Coffre au trésor', 'Treasure chest'], '03': ['Pyramide de boulets et baril', 'Shot pyramid and powder keg'],
  '04': ['Canon sur pivot', 'Swivel gun'], '05': ['Perroquet sur perchoir', 'Parrot on a perch'], '06': ['Canon sur affût qui « tire »', 'Carriage gun that "fires"'],
  '07': ['Ancre et câble', 'Anchor and cable'], '08': ['Barre à roue', 'Ship\'s wheel'], '09': ['Squelette de pirate', 'Pirate skeleton'],
  '10': ['Mât brisé et pavillon noir', 'Broken mast and black flag'], '11': ['Tentacules de kraken', 'Kraken tentacles'], '12': ['Tête de kraken', 'Kraken head'],
  '13': ['Chaloupe brisée', 'Broken longboat'], '14': ['Proue d\'épave', 'Wreck bow'], '15': ['Rocher à tête de mort', 'Skull rock'],
};
const L = {
  title: { fr: 'Les modèles qu\'on copie, en mieux', en: 'The models we copy, and improve' },
  take: { fr: 'On reprend', en: 'We take' },
  better: { fr: 'En mieux', en: 'Better' },
  note: { fr: 'Photos de référence : le niveau et l\'esprit. Les cotes viennent des plans.', en: 'Reference photos: the level and the spirit. Dimensions come from the drawings.' },
};
const tr = (o) => (o && (o[lang] || o.fr)) || '';
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const fig = (r, cls) => {
  const cover = r.fit === 'cover' || cls === 'm';
  const [fx, fy] = r.focus || [0.5, 0.5];
  return `<figure class="${cls}"><img src="${esc(r.src)}" referrerpolicy="no-referrer" style="object-fit:${cover ? 'cover' : 'contain'};object-position:${fx * 100}% ${fy * 100}%"><figcaption>${esc(tr(r.cap))}</figcaption></figure>`;
};
const row = (id) => {
  const R = REFS[id];
  const n = NAMES[id];
  return `<section><div class="h"><b>${id}</b><span>${esc(lang === 'fr' ? n[0] : n[1])}</span></div>
  ${fig(R.hero, 'hero')}<div class="more">${(R.more || []).slice(0, 3).map((r) => fig(r, 'm')).join('')}</div>
  <div class="txt"><h4>${esc(tr(L.take))}</h4><ol>${R.take.map((x) => `<li>${esc(tr(x))}</li>`).join('')}</ol>
  <h4>${esc(tr(L.better))}</h4><ul>${R.better.map((x) => `<li>${esc(tr(x))}</li>`).join('')}</ul></div></section>`;
};
const ids = Object.keys(REFS).sort();
const pages = [];
for (let i = 0; i < ids.length; i += 5) pages.push(ids.slice(i, i + 5));
const css = `body{margin:0;background:#f3f1ec;color:#141414;font:15px/1.38 Bahnschrift,Arial,sans-serif}
.pg{width:1500px;padding:26px 30px 18px}
header{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid #111;padding-bottom:8px;margin-bottom:14px}
header h1{margin:0;font-size:30px;letter-spacing:-.3px}header p{margin:0;color:#555;font-size:14px}
section{display:grid;grid-template-columns:44px 470px 200px 1fr;gap:14px;padding:12px 0;border-bottom:1px solid #b9b4aa;height:300px;box-sizing:border-box}
.h b{display:block;font-size:26px;font-weight:700}.h span{display:block;writing-mode:vertical-rl;transform:rotate(180deg);font-weight:600;font-size:15px;margin-top:8px}
figure{margin:0;position:relative;background:#e6e1d6;border:1px solid #111;overflow:hidden}
figure img{width:100%;height:100%;display:block}
figure figcaption{position:absolute;left:0;right:0;bottom:0;background:rgba(255,255,255,.9);font-size:12px;padding:2px 6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hero{height:274px}.more{display:grid;grid-template-rows:repeat(3,1fr);gap:6px;height:274px}
.txt h4{margin:0 0 4px;font-size:13px;text-transform:uppercase;letter-spacing:1px;border-bottom:1px solid #111;padding-bottom:2px}
.txt ol,.txt ul{margin:0 0 10px;padding-left:20px}.txt li{margin-bottom:3px}
footer{color:#555;font-size:13px;margin-top:8px}`;
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ channel: process.env.PW_CHANNEL || 'chrome' });
  const p = await b.newPage({ viewport: { width: 1500, height: 1000 }, deviceScaleFactor: 1, userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36' });
  for (let i = 0; i < pages.length; i++) {
    const html = `<!doctype html><meta charset="utf-8"><style>${css}</style><div class="pg"><header><h1>${esc(tr(L.title))}</h1><p>Fun Galaxy Factory · FG-PIR · ${i + 1}/${pages.length}</p></header>${pages[i].map(row).join('')}<footer>${esc(tr(L.note))}</footer></div>`;
    const f = path.join(OUT, `choix-references-${lang}-${i + 1}.html`);
    fs.writeFileSync(f, html);
    await p.goto('file:///' + f.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 120000 });
    await p.waitForTimeout(800);
    const png = f.replace(/\.html$/, '.png');
    await (await p.$('.pg')).screenshot({ path: png });
    console.log(png);
  }
  await b.close();
})();
