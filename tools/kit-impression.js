// La page d'impression des portes de l'entrée (16) : ce qu'un imprimeur doit savoir pour refaire une pièce seule, sans nous.
// Lit out/blender/entree/impression/pieces.json, écrit par la scène Blender avec les fichiers (une pièce par surface, fond perdu
// compris, à l'échelle 1, et son masque d'encre néon au même cadrage). Movsar (2026-10-29) : « fais en sorte qu'ils puissent les
// refaire facilement ».
// Usage : node tools/kit-impression.js [fr|en]
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright-core');

const ROOT = path.join(__dirname, '..');
const arg = (k) => (process.argv.find((x) => x.startsWith(`--${k}=`)) || '').slice(k.length + 3);
const KIT = arg('kit') || path.join(ROOT, 'out', 'blender', 'entree', 'impression');   // --kit=<dossier> pour un essai
const MST = path.join(KIT, 'visuel.png'), NEO = path.join(KIT, 'visuel-neon.png');
const NEON = '#fff04a';                                                                  // le jaune fluo du cahier
const lang = process.argv.includes('en') ? 'en' : 'fr';
const t = (fr, en) => (lang === 'en' ? en : fr);
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const N = (v) => (lang === 'en' ? String(v) : String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ' '));

const M = JSON.parse(fs.readFileSync(path.join(KIT, 'pieces.json'), 'utf8'));
const [VX0, VZ0, VX1, VZ1] = M.visuel_mm, B = M.fond_perdu_mm;

// ce que chaque pièce couvre, ce qu'on y coupe ou y cache, dans l'ordre de pose
const ROLE = {
  haut: { k: 'A', pose: t('Derrière les dents du haut, jusque sous le crâne ; posée en premier, avant lui.', 'Behind the upper teeth, up under the skull; fitted first, before it.') },
  'cadre-gauche': { k: 'B', pose: t(`Mur et dormant : ${M.sous_relief_mm} sous le bord de la mâchoire en relief (sous H 890, coupée au ras des 70), 20 retournés dans l'embrasure.`, `Wall and door frame: ${M.sous_relief_mm} under the edge of the relief jaw (below H 890, cut flush with the 70), 20 wrapped into the reveal.`) },
  'cadre-droit': { k: 'C', pose: t('Comme B, en miroir.', 'As B, mirrored.') },
  'battant-gauche': { k: 'D', pose: t('Sur la face hall du battant, coupée sur place à ses bords réels (30 de fond perdu tout autour), percée à la clinche et à la serrure.', 'On the hall face of the leaf, trimmed on site to its real edges (30 of bleed all round), cut out at the pull and the lock.') },
  'battant-droit': { k: 'E', pose: t('Comme D.', 'As D.') },
};
const order = ['haut', 'cadre-gauche', 'cadre-droit', 'battant-gauche', 'battant-droit'];
const pieces = order.map((n) => ({ ...M.pieces.find((p) => p.nom === n), ...ROLE[n] }));

// l'aperçu du visuel entier, pour le plan de découpe, l'encre néon teintée en jaune par-dessus
const AP = path.join(KIT, 'apercu.jpg');
if (!fs.existsSync(AP) || fs.statSync(AP).mtimeMs < Math.max(fs.statSync(MST).mtimeMs, fs.statSync(NEO).mtimeMs)) {
  execFileSync('magick', [MST, '-resize', 'x1400', '-alpha', 'off',
    '(', '+clone', '-fill', NEON, '-colorize', '100', '(', NEO, '-resize', 'x1400', '-colorspace', 'Gray', '-level', '6%,70%', '-evaluate', 'multiply', '0.85', ')',
    '-alpha', 'off', '-compose', 'CopyOpacity', '-composite', ')', '-compose', 'Over', '-composite', '-quality', '84', AP]);
}

// le plan de découpe : le visuel, chaque pièce à sa taille finie (elles se touchent sans se recouvrir), sa lettre ; le fond perdu
// du visuel, hors des pièces, voilé. Les fichiers ont en plus leur propre fond perdu, dit dans le tableau : dessinés avec, les
// rectangles se recouvraient et le plan ne se lisait plus
const W0 = VX0 - B, W1 = VX1 + B, Z0 = VZ0 - B, Z1 = VZ1 + B;
const sx = (x) => x - W0, sy = (z) => Z1 - z;
const rects = pieces.map((p) => {
  const [x0, x1, z0, z1] = p.visible_mm;
  const lx = (x0 + x1) / 2, lz = p.nom === 'haut' ? (z0 + z1) / 2 : z0 + (z1 - z0) * 0.5;
  return `<rect x="${sx(x0)}" y="${sy(z1)}" width="${x1 - x0}" height="${z1 - z0}" class="pc"/>`
    + `<circle cx="${sx(lx)}" cy="${sy(lz)}" r="${p.type === 'cadre' ? 34 : 46}" class="lb"/><text x="${sx(lx)}" y="${sy(lz) + (p.type === 'cadre' ? 16 : 22)}" class="lt${p.type === 'cadre' ? ' sm' : ''}">${p.k}</text>`;
}).join('');
const veil = `<path d="M0 0H${W1 - W0}V${Z1 - Z0}H0Z M${sx(VX0)} ${sy(VZ1)}V${sy(VZ0)}H${sx(VX1)}V${sy(VZ1)}Z" class="vl"/>`;
const svg = `<svg viewBox="0 0 ${W1 - W0} ${Z1 - Z0}" xmlns="http://www.w3.org/2000/svg"><image href="apercu.jpg" x="0" y="0" width="${W1 - W0}" height="${Z1 - Z0}" preserveAspectRatio="none"/>${veil}${rects}</svg>`;

const size = (b) => `${N(b[1] - b[0])} × ${N(b[3] - b[2])}`;
const rows = pieces.map((p) => `<tr><td class="k">${p.k}</td><td class="f"><b>${esc(p.fichier)}</b><br>${esc(t('fini', 'finished'))} ${size(p.visible_mm)} · ${esc(t('fichier', 'file'))} ${size(p.image_mm)} mm</td><td>${esc(p.pose)}</td></tr>`).join('');

const SPEC = specHTML();
const html = `<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><title>${esc(t('Entrée, impression des portes', 'Entrance, door print'))}</title><style>
@page { size: 420mm 297mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Arial, Helvetica, sans-serif; color: #111; width: 420mm; height: 297mm; position: relative; background: #fff; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
h1 { position: absolute; left: 18mm; top: 16mm; font-size: 8mm; }
.sub { position: absolute; left: 18mm; top: 27mm; font-size: 4.2mm; color: #333; }
.plan { position: absolute; left: 18mm; top: 40mm; height: 238mm; }
.plan svg { height: 100%; width: auto; display: block; }
.pc { fill: none; stroke: #ff2d2d; stroke-width: 7; }
.vl { fill: rgba(255, 255, 255, 0.62); fill-rule: evenodd; }
.lt.sm { font-size: 46px; }
.lb { fill: #ff2d2d; }
.lt { fill: #fff; font: 700 64px Arial, sans-serif; text-anchor: middle; }
.cap { position: absolute; left: 18mm; top: 280mm; font-size: 2.8mm; color: #555; }
.col { position: absolute; left: 212mm; top: 40mm; width: 190mm; font-size: 3.1mm; line-height: 1.38; }
h2 { font-size: 4.2mm; margin: 0 0 1.6mm; }
table { border-collapse: collapse; width: 100%; margin-bottom: 5mm; }
td { border-top: 0.2mm solid #bbb; padding: 1.6mm 1.6mm 1.6mm 0; vertical-align: top; }
td.k { width: 8mm; font-weight: 700; color: #ff2d2d; font-size: 4.2mm; }
td.f { width: 80mm; }
td.f b { white-space: nowrap; }
ul { list-style: none; margin-bottom: 4mm; }
li { padding: 0.8mm 0; }
li b { font-weight: 700; }
</style></head><body>
<h1>16. ${esc(t('Entrée : impression des portes', 'Entrance: door print'))}</h1>
<p class="sub">${esc(t(`Un seul visuel de ${N(VX1 - VX0)} × ${N(VZ1 - VZ0)} mm, découpé en cinq pièces à l'échelle 1 : chacune se réimprime seule depuis son fichier et son masque d'encre néon.`, `One visual of ${N(VX1 - VX0)} × ${N(VZ1 - VZ0)} mm, cut into five full-scale pieces: each one is reprinted on its own from its file and its neon ink mask.`))}</p>
<div class="plan">${svg}</div>
<p class="cap">${esc(t(`En rouge, chaque pièce à sa taille finie ; en jaune, l'encre néon ; voilé, le fond perdu du visuel. Chaque fichier a en plus son propre fond perdu (tableau). Cotes en mm.`, `In red, each piece at its finished size; in yellow, the neon ink; veiled, the bleed of the visual. Each file also has its own bleed (table). Dimensions in mm.`))}</p>
<div class="col">
<h2>${esc(t('Les pièces, dans l\'ordre de pose', 'The pieces, in fitting order'))}</h2>
<table>${rows}</table>
${SPEC}
</div>
</body></html>`;

(async () => {
  const hp = path.join(KIT, `impression-${lang}.html`);
  fs.writeFileSync(hp, html);
  const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || 'chrome' });
  const page = await (await browser.newContext({ viewport: { width: 1588, height: 1123 } })).newPage();
  await page.goto('file:///' + hp.replace(/\\/g, '/'), { waitUntil: 'load' });
  const broken = await page.evaluate(() => [...document.images].filter((i) => !i.complete || !i.naturalWidth).length);
  if (broken) throw new Error(`${broken} image(s) introuvable(s)`);
  const over = await page.evaluate(() => { const c = document.querySelector('.col'); return c.getBoundingClientRect().bottom > document.body.getBoundingClientRect().bottom - 12; });
  if (over) throw new Error('la colonne de droite déborde de la page');
  const f = path.join(KIT, `16-entree_impression-portes-${lang.toUpperCase()}.pdf`);
  await page.pdf({ path: f, width: '420mm', height: '297mm', printBackground: true, preferCSSPageSize: true });
  await page.screenshot({ path: path.join(KIT, `apercu-page-${lang}.png`), fullPage: true });
  await browser.close();
  console.log('pdf', f);
})().catch((e) => { console.error(e); process.exit(1); });

// ---------- la matière, les fichiers, la pose, refaire une pièce : ce que l'imprimeur doit savoir ----------
function specHTML() {
  const sec = (h, items) => `<h2>${esc(h)}</h2><ul>${items.map(([k, v]) => `<li><b>${esc(k)}</b> ${esc(v)}</li>`).join('')}</ul>`;
  return SPEC_SECTIONS().map(([h, items]) => sec(h, items)).join('');
}
function SPEC_SECTIONS() {
  return [
    [t('Matière', 'Material'), MATIERE()],
    [t('Fichiers', 'Files'), [
      [t('Couleur', 'Colour'), t(`JPEG RVB (sRGB), qualité 95, ${Math.round(M.dpi)} dpi à l'échelle 1, fond perdu compris : imprimer à 100 %, sans agrandir ni réduire ; chaque fichier porte sa taille dans son nom.`, `JPEG RGB (sRGB), quality 95, ${Math.round(M.dpi)} dpi at full scale, bleed included: print at 100 %, no enlarging or reducing; each file carries its size in its name.`)],
      [t('Encre néon', 'Neon ink'), t('chaque pièce a son masque, même nom terminé par _neon.tif (TIFF en gris, même taille, même cadrage) : noir = encre néon jaune à 100 %, blanc = rien. Il passe en ton direct ; converti en jaune quadri, il ne s\'allumerait pas.', 'each piece has its mask, same name ending in _neon.tif (greyscale TIFF, same size, same framing): black = neon yellow ink at 100 %, white = none. It goes on as a spot colour; converted to process yellow it would not light up.')],
      [t('Maître', 'Master'), t(`${M.maitre} et son masque : le visuel entier, ${B} de fond perdu tout autour, pour refaire une autre découpe si les portes réelles diffèrent.`, `${M.maitre} and its mask: the whole visual, ${B} of bleed all round, to make another cut if the real doors differ.`)],
    ]],
    [t('Pose', 'Fitting'), [
      [t('Ordre', 'Order'), t('A, avant le crâne ; puis B et C, qui recouvrent le bas de A sur 20 ; puis D et E.', 'A, before the skull; then B and C, which overlap the bottom of A by 20; then D and E.')],
      [t('Battants', 'Leaves'), t('Clinches, serrure et ferme-porte déposés ; film posé à plat, l\'air chassé, coupé au bord réel du battant, détouré autour de la serrure, des paumelles et des pieds de clinche avant de les remonter.', 'Pulls, lock and door closer taken off; film laid flat, air pushed out, trimmed to the real edge of the leaf, cut round the lock, the hinges and the pull feet before refitting them.')],
      [t('Cadre', 'Frame'), t('Les 20 retournés dans l\'embrasure ne doivent pas faire frotter le battant.', 'The 20 wrapped into the reveal must not make the leaf rub.')],
    ]],
    [t('Refaire une pièce', 'Remaking a piece'), [
      [t('Pièce abîmée', 'Damaged piece'), t('On réimprime ses deux fichiers, sur le même film, à 100 %, et on remplace l\'ancienne. Battants et cadre se changent sans rien démonter ; le haut, seulement en déposant le crâne.', 'Reprint its two files, on the same film, at 100 %, and replace the old one. Leaves and frame are changed without taking anything down; the top only by taking the skull down.')],
      [t('Rechange', 'Spares'), t('à la première commande, B, C, D et E en double, gardés à plat et dans le noir : l\'encre néon pâlit à la lumière.', 'on the first order, B, C, D and E twice, kept flat and in the dark: neon ink fades in light.')],
      [t('Même couleur', 'Same colour'), t('le même film, les mêmes encres et le même profil d\'une fois sur l\'autre ; à la première commande, une épreuve d\'un morceau de dents à l\'échelle 1, validée sous la lumière noire du hall.', 'the same film, inks and profile from one print to the next; on the first order, a full-scale proof of a piece of teeth, approved under the hall\'s blacklight.')],
    ]],
  ];
}
// la technique : un film imprimé, parce qu'il se réimprime pièce par pièce ; l'encre néon, parce que c'est la seule qui s'allume
function MATIERE() {
  return [
    [t('Film', 'Film'), t('vinyle imprimable mat (PVC coulé ou polymère), adhésif gris opaque et enlevable : la porte ne transparaît pas, et une pièce s\'enlève sans l\'abîmer.', 'printable matt vinyl (cast or polymeric PVC), opaque grey removable adhesive: the door does not show through, and a piece comes off without harming it.')],
    [t('Encres', 'Inks'), t('la quadri pour l\'image ; l\'encre néon jaune en ton direct d\'après les masques (par exemple les encres Neon de swissQprint). Sous la lumière noire, seule une encre néon s\'allume : un blanc ou un jaune quadri restent éteints.', 'process colours for the image; neon yellow ink as a spot colour from the masks (for instance swissQprint Neon inks). Under blacklight only a neon ink lights up: a printed white or process yellow stays dark.')],
    [t('Laminé', 'Laminate'), t('mat, sur B, C, D et E, là où l\'on touche ; A, hors de portée, s\'en passe. Un laminé anti-UV (le Mactac LF 9500 CM-UV, par exemple) peut éteindre l\'encre néon : avant de commander, trois échantillons film, encre et laminé regardés sous les lampes du hall, on garde celui qui brille.', 'matt, on B, C, D and E, where people touch; A, out of reach, does without. A UV-blocking laminate (Mactac LF 9500 CM-UV, for instance) can put the neon ink out: before ordering, three samples of film, ink and laminate looked at under the hall lamps, keep the one that glows.')],
    [t('Feu', 'Fire'), t('film et laminé classés B-s1,d0 (EN 13501-1), avec leur procès-verbal ; si le hall exige plus, sa règle passe avant. Porte coupe-feu : accord écrit de son fabricant avant la pose, joints et bandes intumescentes laissés libres.', 'film and laminate classed B-s1,d0 (EN 13501-1), with their test report; if the hall requires more, its rule comes first. Fire door: its maker\'s written approval before fitting, seals and intumescent strips left free.')],
  ];
}
