// Feuilles générales FG-PIR-00 : couverture, notes générales, gamme et index.
const { Ctx } = require('./ctx');
const G = require('./geo');
const S = require('./sheet');
const { scaleFigures } = require('./people');

const { T, tr, esc, mm, frameSVG, titleBlock, revTable, DENS } = S;
const GEN = { id: '00', name: { fr: 'Dossier général', en: 'General set' } };
const SHEETS = 3;

const L = {
  kicker: { fr: 'Dossier de consultation · prix et délais', en: 'Request for quotation · price and lead time' },
  title: { fr: 'Décors pirates', en: 'Pirate decor' },
  sub: { fr: '15 pièces de décor grandeur réelle, posées sur et à côté des pistes d\'un minigolf intérieur en lumière noire', en: '15 full-size decor pieces, set on and beside the lanes of an indoor blacklight mini golf' },
  client: { fr: 'Client', en: 'Client' },
  by: { fr: 'Établi par', en: 'Issued by' },
  object: { fr: 'Objet', en: 'Purpose' },
  objectV: { fr: 'Prix, délai et conditions, pièce par pièce', en: 'Price, lead time and terms, piece by piece' },
  reply: { fr: 'Réponse', en: 'Reply' },
  replyV: { fr: 'Sous 15 jours, sur le formulaire de devis', en: 'Within 15 days, on the quotation form' },
  pieces: { fr: 'Les pièces', en: 'The pieces' },
  no: { fr: 'N°', en: 'No.' },
  piece: { fr: 'Pièce', en: 'Piece' },
  cls: { fr: 'Taille', en: 'Size' },
  env: { fr: 'L × l × H (mm)', en: 'L × W × H (mm)' },
  qty: { fr: 'Qté', en: 'Qty' },
  fx: { fr: 'Effets', en: 'Effects' },
  back: { fr: 'Ce que nous attendons en retour', en: 'What we need back' },
  mosaic: { fr: 'Le niveau visé', en: 'The level we aim for' },
  notesT: { fr: 'Notes générales', en: 'General notes' },
  abbr: { fr: 'Abréviations', en: 'Abbreviations' },
  legend: { fr: 'Légende des traits', en: 'Line legend' },
  gamme: { fr: 'La gamme à la même échelle', en: 'The range at one scale' },
  index: { fr: 'Index des feuilles', en: 'Sheet index' },
  typeCover: { fr: 'Couverture', en: 'Cover' },
  typeNotes: { fr: 'Notes générales', en: 'General notes' },
  typeIndex: { fr: 'Gamme et index', en: 'Range and index' },
};

const BACK = [
  { fr: 'Le formulaire de devis rempli pour chaque pièce, ou l\'absence de prix écrite.', en: 'The quotation form filled in for every piece, or a written "no quote".' },
  { fr: 'Les matériaux déclarés : résine, stratification ou épaisseur de paroi, densité de mousse, armature, système de peinture.', en: 'Declared materials: resin, laminate or wall thickness, foam density, steel frame, paint system.' },
  { fr: 'Le délai compté depuis notre approbation de la 3D, Nouvel An chinois compris.', en: 'Lead time counted from our 3D approval, Chinese New Year included.' },
  { fr: 'Le coût et le délai d\'une puce de couleur peinte par teinte, et d\'un premier article.', en: 'Cost and lead time of one painted colour chip per colour, and of a first article.' },
  { fr: 'Les rapports disponibles : réaction au feu EN 13501-1, déclaration UE de conformité pour l\'électrique.', en: 'Available reports: EN 13501-1 reaction to fire, EU declaration of conformity for electrics.' },
  { fr: 'Trois photos de pièces comparables déjà fabriquées, et une vidéo de l\'atelier.', en: 'Three photos of comparable pieces you have made, and a workshop video.' },
];

const NOTES = [
  { fr: '<b>Intention.</b> Ce dossier fixe la forme, l\'encombrement, l\'aspect, l\'interaction et les contraintes. L\'usine choisit les matériaux, la structure et les procédés, et les déclare dans son devis.', en: '<b>Design intent.</b> This set fixes shape, overall size, look, interaction and constraints. The factory chooses materials, structure and processes, and declares them in its quotation.' },
  { fr: '<b>Cotes</b> en millimètres. Ne pas mesurer sur les plans. Projection européenne (premier dièdre). Tolérance d\'enveloppe à proposer par l\'usine ; valeur visée : ± 2 % sur les cotes hors tout, sauf cote marquée.', en: '<b>Dimensions</b> in millimetres. Do not scale the drawings. First-angle projection. Envelope tolerance to be proposed by the factory; target: ± 2 % on overall dimensions unless marked.' },
  { fr: '<b>Références.</b> Les photos et modèles de chaque feuille 1 donnent le niveau de finition et l\'esprit. La forme et les cotes sont celles du plan, feuille 2. Les formes sculptées libres sont validées sur la 3D de l\'usine.', en: '<b>References.</b> The photos and models on each sheet 1 set the finish level and the spirit. Shape and dimensions are those of the drawing, sheet 2. Free sculpted forms are approved on the factory 3D.' },
  { fr: '<b>Lumière.</b> Salle intérieure sous lumière noire UV-A 365 nm, avec un éclairage blanc de service. Chaque pièce doit être belle sous les deux.', en: '<b>Lighting.</b> Indoor room under 365 nm UV-A blacklight, with white work lighting. Every piece must look good under both.' },
  { fr: '<b>Peinture.</b> Les zones marquées UV reçoivent une peinture fluorescente sous UV ; les autres ne doivent pas fluorescer (blancs et vernis sans azurant optique). Une puce de couleur par teinte, approuvée sous nos lampes et en lumière blanche, témoin conservé. Le vernis final ne doit pas éteindre la fluorescence. Kit de retouche et formules livrés avec les pièces.', en: '<b>Paint.</b> Zones marked UV get UV-fluorescent paint; all others must not fluoresce (no optical brightener in whites or varnish). One colour chip per colour, approved under our lamps and in white light, reference kept. The final varnish must not kill the fluorescence. Touch-up kit and formulas shipped with the pieces.' },
  { fr: '<b>Sécurité</b> (public d\'enfants, toucher permis). Aucune ouverture accessible entre 89 et 229 mm. Aucun jeu de 8 à 25 mm à portée de main. Arêtes et angles arrondis. Rien qui écrase ou cisaille. Aucun ancrage en saillie. Aucune pièce démontable sans outil. Toute pièce de plus de 600 mm est ancrée au sol. Les charges sont données sur chaque feuille 2.', en: '<b>Safety</b> (children, touching allowed). No accessible opening between 89 and 229 mm. No gap of 8 to 25 mm within reach. Rounded edges and corners. Nothing that crushes or shears. No protruding anchor. No part removable without a tool. Every piece taller than 600 mm is anchored to the floor. Loads are given on each sheet 2.' },
  { fr: '<b>Feu.</b> Établissement recevant du public en Belgique. Déclarer la réaction au feu de l\'assemblage complet (support, revêtement, peinture) selon EN 13501-1, avec le rapport d\'essai. « B1 » sans nom de norme n\'est pas accepté. Classe visée : B-s1,d0, à confirmer avec le service d\'incendie.', en: '<b>Fire.</b> Public building in Belgium. Declare the reaction to fire of the complete assembly (substrate, coating, paint) to EN 13501-1, with the test report. "B1" without a named standard is not accepted. Target class: B-s1,d0, to be confirmed with the fire service.' },
  { fr: '<b>Électrique</b> (pièces à effets). Très basse tension de sécurité 24 V. Drivers et raccordements accessibles par une trappe. Déclaration UE de conformité et documentation technique fournies.', en: '<b>Electrics</b> (pieces with effects). 24 V safety extra-low voltage. Drivers and connections reachable through a hatch. EU declaration of conformity and technical file supplied.' },
  { fr: '<b>Emballage.</b> Caisse en bois traitée ISPM 15, calage mousse, une caisse par pièce ou par tronçon, marquée FG-PIR-xx, liste de colisage. La découpe en tronçons se décide sur la 3D, pour le conteneur et pour le chemin de livraison du site (fourni à la commande).', en: '<b>Packing.</b> ISPM 15 treated wooden crate, foam bracing, one crate per piece or section, marked FG-PIR-xx, packing list. Sectioning is decided on the 3D, for the container and for the site delivery path (supplied with the order).' },
  { fr: '<b>Approbations</b>, dans l\'ordre : révision 3D numérotée et plans d\'atelier ; puce de finition sous UV ; premier article, photos datées ; vidéo à mi-production ; inspection avant expédition et photos d\'emballage. Le solde est payé à l\'acceptation, pas à une date.', en: '<b>Approvals</b>, in order: numbered 3D revision and shop drawings; finish chip under UV; first article, dated photos; mid-production video; pre-shipment inspection and packing photos. The balance is paid on acceptance, not on a date.' },
  { fr: '<b>Devis</b>, par pièce : 3D, moule ou outillage, fabrication, finition, effets, emballage. Total FOB (port chinois nommé), fret maritime jusqu\'à Anvers, DAP Belgique en option. Le Nouvel An chinois tombe le 6 février 2027.', en: '<b>Quotation</b>, per piece: 3D, mould or tooling, fabrication, finish, effects, packing. FOB total (named Chinese port), sea freight to Antwerp, DAP Belgium as an option. Chinese New Year falls on 6 February 2027.' },
  { fr: '<b>Propriété.</b> Les fichiers 3D, les moules et le design appartiennent à Fun Galaxy. Aucune réutilisation, copie ni revente.', en: '<b>Ownership.</b> 3D files, moulds and design belong to Fun Galaxy. No reuse, copy or resale.' },
];

const ABBR = [
  ['Ø', { fr: 'diamètre', en: 'diameter' }],
  ['FRP', { fr: 'stratifié verre-résine (fibre de verre)', en: 'fibre-reinforced plastic (fibreglass)' }],
  ['EPS', { fr: 'polystyrène expansé', en: 'expanded polystyrene' }],
  ['PU', { fr: 'polyuréthane', en: 'polyurethane' }],
  ['UV-A', { fr: 'ultraviolet proche, lampe 365 nm', en: 'near ultraviolet, 365 nm lamp' }],
  ['RAL', { fr: 'nuancier de référence des teintes', en: 'colour reference chart' }],
  ['TBTS', { fr: 'très basse tension de sécurité (SELV)', en: 'safety extra-low voltage (SELV)' }],
  ['FOB', { fr: 'franco à bord, port de départ', en: 'free on board, port of loading' }],
  ['DAP', { fr: 'rendu au lieu de destination', en: 'delivered at place' }],
  ['ISPM 15', { fr: 'norme de traitement des bois d\'emballage', en: 'wood packaging treatment standard' }],
  ['AXE', { fr: 'cote prise sur l\'axe', en: 'dimension to the axis' }],
];

// Légende des traits : le système retenu, imprimé une fois (ISO 128, groupe 0,35).
const LEG = [
  ['out', { fr: 'Contour vu', en: 'Visible outline' }, '0,35'],
  ['det', { fr: 'Arête secondaire, détail', en: 'Secondary edge, detail' }, '0,18'],
  ['hid', { fr: 'Contour caché', en: 'Hidden outline' }, '0,18'],
  ['axis', { fr: 'Axe', en: 'Centre line' }, '0,13'],
  ['hatch', { fr: 'Coupe, hachures à 45°', en: 'Section, 45° hatching' }, '0,13'],
  ['dim', { fr: "Cote et ligne d'attache", en: 'Dimension and extension line' }, '0,18'],
  ['break', { fr: 'Ligne de rupture', en: 'Break line' }, '0,18'],
  ['floor', { fr: 'Sol fini', en: 'Finished floor' }, '0,7'],
  ['tag', { fr: 'Repère de la nomenclature', en: 'Item balloon' }, ''],
  ['zone', { fr: 'Zone de peinture', en: 'Paint zone' }, ''],
  ['detail', { fr: 'Renvoi à un détail', en: 'Detail callout' }, ''],
];
function legSVG(kind) {
  const k = 'stroke="#111" fill="none" stroke-linecap="round"';
  const F = 'font-family="Bahnschrift, Arial"';
  const L2 = (sw, dash = '') => `<line x1="1" y1="3" x2="21" y2="3" ${k} stroke-width="${sw}"${dash ? ` stroke-dasharray="${dash}"` : ''}/>`;
  const m = {
    out: L2(0.35), det: L2(0.18), hid: L2(0.18, '2.2 0.55'), axis: L2(0.13, '4.3 0.55 0.15 0.55'),
    hatch: `<rect x="2" y="0.6" width="18" height="4.8" ${k} stroke-width="0.35"/><path d="M2.6 5.4 L7.4 0.6 M6.2 5.4 L11 0.6 M9.8 5.4 L14.6 0.6 M13.4 5.4 L18.2 0.6 M17 5.4 L20 2.4" ${k} stroke-width="0.13"/>`,
    dim: `<path d="M2 0.6 V5.4 M20 0.6 V5.4" ${k} stroke-width="0.13"/><line x1="2" y1="4.2" x2="20" y2="4.2" ${k} stroke-width="0.18"/><path d="M2 4.2 l2.2 -0.7 v1.4z M20 4.2 l-2.2 -0.7 v1.4z" fill="#111"/><text x="11" y="3.3" font-size="2.2" text-anchor="middle" ${F}>845</text>`,
    break: `<path d="M1 3 H9 L10 1 L12 5 L13 3 H21" ${k} stroke-width="0.18"/>`,
    floor: L2(0.7) + `<path d="${[3, 5.2, 7.4, 9.6, 11.8, 14, 16.2, 18.4, 20.6].map((x) => `M${x} 3 L${x - 1.6} 4.6`).join(' ')}" ${k} stroke-width="0.12"/>`,
    tag: `<line x1="8.6" y1="3" x2="20" y2="3" ${k} stroke-width="0.18"/><circle cx="20" cy="3" r="0.55" fill="#111"/><circle cx="6" cy="3" r="2.6" stroke="#111" stroke-width="0.3" fill="#fff"/><text x="6" y="4" font-size="2.8" text-anchor="middle" font-weight="600" ${F}>3</text>`,
    zone: `<rect x="1" y="0.8" width="11" height="4.4" rx="0.8" stroke="#111" stroke-width="0.22" fill="#fff"/><rect x="1.7" y="1.5" width="3" height="3" rx="0.4" fill="#6b4a2f" stroke="#111" stroke-width="0.15"/><text x="8.3" y="4.1" font-size="2.8" text-anchor="middle" font-weight="600" ${F}>P1</text><line x1="12" y1="3" x2="20" y2="3" ${k} stroke-width="0.2"/><circle cx="20" cy="3" r="0.65" fill="#111"/>`,
    detail: `<circle cx="9" cy="3" r="2.7" ${k} stroke-width="0.25"/><text x="13.4" y="2.4" font-size="2.8" font-weight="600" ${F}>A</text>`,
  };
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 22 6" width="22mm" height="6mm">${m[kind]}</svg>`;
}

const FX = {
  '06': { fr: 'éclair LED, fumée, son', en: 'LED flash, smoke, sound' },
};

function page(type, sheet, body, lang) {
  return `<section class="page">${frameSVG(lang)}${body}${revTable(lang)}${titleBlock(GEN, lang, { type, scale: lang === 'fr' ? 'sans' : 'NTS', sheet, of: SHEETS })}</section>`;
}

function pieceRows(all, lang) {
  return all.map((s) => `<tr><td class="n">${esc(s.id)}</td><td><b>${esc(tr(s.name, lang))}</b><span>${esc(tr(s.name, lang === 'fr' ? 'en' : 'fr'))}</span></td><td>${esc(s.size || '')}</td>`
    + `<td>${s.overall ? `${s.overall.L} × ${s.overall.W} × ${s.overall.H}` : ''}</td><td>${(s.qty || 1)}</td><td>${esc(tr(FX[s.id] || '', lang))}</td></tr>`).join('');
}

function cover(lang, all) {
  const heroes = all.filter((s) => s.refs && s.refs.hero).slice(0, 6);
  const mos = heroes.map((s) => `<figure><img src="${esc(s.refs.hero.src)}" referrerpolicy="no-referrer" alt=""><figcaption>${esc(s.id)} · ${esc(tr(s.name, lang))}</figcaption></figure>`).join('');
  const body = `
  <div class="cv" style="left:${mm(26)};top:${mm(16)};width:${mm(196)}">
    <p class="k">${esc(tr(L.kicker, lang))}</p>
    <h1>${esc(tr(L.title, lang))}</h1>
    <p class="sub">${esc(all.length < 15 ? tr(L.sub, lang).replace('15 pièces', `${all.length} des 15 pièces`).replace('15 full-size', `${all.length} of the 15 full-size`) : tr(L.sub, lang))}</p>
    <table class="kv">
      <tr><th>${esc(tr(L.client, lang))}</th><td>Fun Galaxy · ${esc(tr(T.owner, lang))}</td></tr>
      <tr><th>${esc(tr(L.by, lang))}</th><td>Fun Galaxy Factory</td></tr>
      <tr><th>${esc(tr(L.object, lang))}</th><td>${esc(tr(L.objectV, lang))}</td></tr>
      <tr><th>${esc(tr(T.date, lang))}</th><td>${S.DATE}</td></tr>
      <tr><th>${esc(tr(L.reply, lang))}</th><td>${esc(tr(L.replyV, lang))}</td></tr>
    </table>
    <h3>${esc(tr(L.back, lang))}</h3>
    <ol class="bk">${BACK.map((b) => `<li>${esc(tr(b, lang))}</li>`).join('')}</ol>
  </div>
  ${heroes.length ? `<div class="mos" style="left:${mm(228)};top:${mm(16)};width:${mm(178)};height:${mm(118)}"><h3>${esc(tr(L.mosaic, lang))}</h3><div class="mg">${mos}</div></div>` : ''}
  <div class="cv2" style="left:${mm(228)};top:${mm(heroes.length ? 138 : 16)};width:${mm(178)}">
    <h3>${esc(tr(L.pieces, lang))}</h3>
    <table class="pl"><tr><th>${esc(tr(L.no, lang))}</th><th>${esc(tr(L.piece, lang))}</th><th>${esc(tr(L.cls, lang))}</th><th>${esc(tr(L.env, lang))}</th><th>${esc(tr(L.qty, lang))}</th><th>${esc(tr(L.fx, lang))}</th></tr>${pieceRows(all, lang)}</table>
  </div>`;
  return page(L.typeCover, 1, body, lang);
}

function notes(lang) {
  const body = `<div class="gn" style="left:${mm(26)};top:${mm(16)};width:${mm(380)};height:${mm(222)}">
    <h3>${esc(tr(L.notesT, lang))}</h3>
    <ol>${NOTES.map((n) => `<li>${tr(n, lang)}</li>`).join('')}</ol>
    <h3>${esc(tr(L.legend, lang))}</h3>
    <table class="lg">${LEG.map(([kd, d, w]) => `<tr><td>${legSVG(kd)}</td><td>${esc(tr(d, lang))}</td><td class="w">${w ? w + ' mm' : ''}</td></tr>`).join('')}</table>
    <h3>${esc(tr(L.abbr, lang))}</h3>
    <table class="ab">${ABBR.map(([a, d]) => `<tr><th>${esc(a)}</th><td>${esc(tr(d, lang))}</td></tr>`).join('')}</table>
  </div>`;
  return page(L.typeNotes, 2, body, lang);
}

// Toutes les pièces au trait, à une seule échelle, rangées par taille, avec un adulte et un enfant en tête de rangée.
function gamme(lang, all) {
  const box = { x: 26, y: 22, w: 268, h: 210 };
  const rows = ['S', 'M', 'L'].map((c) => all.filter((s) => s.size === c)).filter((r) => r.length);
  const gap = 260, fig = 0.27 * 1830 + 0.08 * 1830 + 0.26 * 1100 + gap;
  const vw = (s) => { const v = s.views[(s.paint && s.paint.views[0]) || 'front']; const b = v.paintBox || v.bbox; return b[2] - b[0]; };
  const wide = (r) => fig + r.reduce((a, s) => a + vw(s) + gap, 0);
  const high = (r) => Math.max(1830, ...r.map((s) => s.overall.H)) + 500;
  let den = DENS.find((n) => rows.every((r) => wide(r) / n <= box.w) && rows.reduce((a, r) => a + high(r), 0) / n <= box.h) || 100;
  let y = box.y;
  let html = '';
  for (const r of rows) {
    const c = new Ctx({ mode: 'line', k: den, lang, profile: 'illus' });
    scaleFigures(c, 0);
    let x = fig;
    for (const s of r) {
      const v = s.views[(s.paint && s.paint.views[0]) || 'front'];
      const b = v.paintBox || v.bbox;
      c.g({ transform: `translate(${G.R(x - b[0])} 0)` }, () => v.draw(c));
      c.push(`<text x="${G.fx(x + (b[2] - b[0]) / 2)}" y="${G.fy(-2.6 * den)}" font-size="${G.R(2.6 * den)}" text-anchor="middle" font-family="Bahnschrift, Arial" font-weight="600" fill="#111">${esc(s.id)}</text>`);
      x += (b[2] - b[0]) + gap;
    }
    c.floor(-100, x);
    const hh = high(r) / den, ww = box.w;
    const vb = { x0: -60, x1: ww * den - 60, y0: -4.2 * den, y1: hh * den - 4.2 * den };
    html += `<div class="abs" style="left:${mm(box.x)};top:${mm(y)};width:${mm(ww)};height:${mm(hh)}">${c.toSVG(vb, ww, hh)}</div>`;
    y += hh;
  }
  const idx = [
    ['FG-PIR-00', '1', L.typeCover], ['FG-PIR-00', '2', L.typeNotes], ['FG-PIR-00', '3', L.typeIndex],
    ...all.flatMap((s) => [[`FG-PIR-${s.id}`, '1', s.refs ? T.typeRef : T.typePaint, s.name], [`FG-PIR-${s.id}`, '2', T.typeFab, s.name]]),
  ];
  const col = `<div class="col" style="left:${mm(S.Z.col.x)};top:${mm(S.Z.col.y)};width:${mm(S.Z.col.w)};height:${mm(S.Z.col.h)}">
    <h3>${esc(tr(L.index, lang))}</h3>
    <table class="ix">${idx.map(([id, sh, ty, nm]) => `<tr><td>${id}</td><td>${sh}</td><td>${esc(tr(ty, lang))}${nm ? ` · ${esc(tr(nm, lang))}` : ''}</td></tr>`).join('')}</table></div>`;
  const head = `<div class="vtitle" style="left:${mm(box.x)};top:${mm(15)}">${esc(tr(L.gamme, lang))} · 1:${den}</div>`;
  return page(L.typeIndex, 3, head + html + col, lang);
}

const CSS = `
.cv .k { font-size: 3.2mm; text-transform: uppercase; letter-spacing: 0.4mm; font-weight: 600; color: #9b2316; }
.cv h1 { font-size: 21mm; line-height: 1; letter-spacing: -0.3mm; margin: 3mm 0 3mm; font-weight: 700; }
.cv .sub { font-size: 4.6mm; line-height: 1.3; max-width: 180mm; }
.cv .kv { border-collapse: collapse; margin: 7mm 0 5mm; font-size: 3mm; width: 150mm; }
.cv .kv th { text-align: left; font-weight: 400; color: #555; width: 30mm; padding: 1mm 0; border-bottom: 0.15mm solid #999; }
.cv .kv td { padding: 1mm 0; border-bottom: 0.15mm solid #999; font-weight: 600; }
.cv h3, .cv2 h3, .mos h3, .gn h3 { font-size: 2.8mm; text-transform: uppercase; letter-spacing: 0.35mm; font-weight: 600; border-bottom: 0.25mm solid #111; padding-bottom: 0.6mm; margin: 0 0 1.6mm; }
.cv .bk { padding-left: 5mm; font-size: 2.9mm; line-height: 1.4; }
.cv .bk li { margin-bottom: 1mm; }
.mos .mg { display: grid; grid-template-columns: repeat(3, 1fr); gap: 2mm; height: 110mm; }
.mos figure { position: relative; background: #f3f1ec; border: 0.25mm solid #111; overflow: hidden; }
.mos img { width: 100%; height: 100%; object-fit: cover; display: block; }
.mos figcaption { position: absolute; left: 0; bottom: 0; background: rgba(255,255,255,.88); font-size: 2.1mm; padding: 0.4mm 1.2mm; font-weight: 600; }
.pl { border-collapse: collapse; width: 100%; font-size: 2.35mm; }
.pl th { text-align: left; font-weight: 600; font-size: 2mm; text-transform: uppercase; letter-spacing: 0.2mm; border-bottom: 0.25mm solid #111; padding: 0 0.8mm 0.6mm; }
.pl td { border-bottom: 0.13mm solid #999; padding: 0.55mm 0.8mm; vertical-align: top; }
.pl td.n { font-weight: 600; width: 7mm; }
.pl td span { display: block; color: #555; font-size: 2mm; }
.gn { column-count: 3; column-gap: 8mm; font-size: 2.75mm; line-height: 1.42; }
.gn ol { padding-left: 5mm; }
.gn li { margin-bottom: 1.6mm; break-inside: avoid; }
.gn li b { font-weight: 600; }
.gn h3 { break-after: avoid; }
.gn .lg { border-collapse: collapse; width: 100%; break-inside: avoid; margin-bottom: 3mm; }
.gn .lg td { border-bottom: 0.13mm solid #999; padding: 0.4mm 0; vertical-align: middle; }
.gn .lg td:first-child { width: 25mm; }
.gn .lg td svg { display: block; }
.gn .lg td.w { width: 14mm; text-align: right; color: #555; }
.gn .ab { border-collapse: collapse; width: 100%; break-inside: avoid; }
.gn .ab th { text-align: left; width: 18mm; font-weight: 600; padding: 0.5mm 0; border-bottom: 0.13mm solid #999; vertical-align: top; }
.gn .ab td { padding: 0.5mm 0; border-bottom: 0.13mm solid #999; }
.ix { border-collapse: collapse; width: 100%; font-size: 2.3mm; }
.ix td { border-bottom: 0.13mm solid #999; padding: 0.45mm 0.6mm; vertical-align: top; white-space: nowrap; }
.ix td:last-child { white-space: normal; }
`;

function pages(lang, all) {
  return [`<style>${CSS}</style>` + cover(lang, all), notes(lang), gamme(lang, all)];
}

module.exports = { pages, NOTES, BACK };
