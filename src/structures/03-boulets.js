// Pièce 03, la pyramide de boulets et le baril de poudre. Plan tiré de la 3D (tools/blender/scenes/boulets.py) :
// boulets Poly Haven (CC0) en pyramide dans leur cadre, baril Poly Haven réduit avec pochoir POUDRE, lanterne,
// sur un morceau de pont (texture Poly Haven). L'ancienne version dessinée : src/structures-2d.
const V = require('../view3d');

const P = V.load('boulets');
const { dim } = V;
const O = P.overall;
const pont = P.size('pont');
const baril = P.size('baril');
const cadre = P.size('cadre');
const D = Math.round(2 * P.val('rayon'));
const at = (name, fx = 0.5, fz = 0.5, key = 'front') => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fz]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const FL = 'https://live.staticflickr.com/';

module.exports = {
  id: '03', key: 'boulets', size: 'S',
  name: { fr: 'Pyramide de boulets et baril de poudre', en: 'Cannonball pyramid and powder keg' },
  intro: {
    fr: "Trente boulets de 24 livres empilés comme à bord, dans leur cadre de chêne, à côté d'un baril de poudre marqué au pochoir et d'une lanterne. Le tout pose sur un morceau de pont. Sous la lumière noire, chaque boulet est dessiné par un reflet bleu froid et le mot POUDRE s'allume en rouge.",
    en: 'Thirty 24-pound balls stacked as on board, in their oak frame, beside a stencilled powder keg and a lantern. All on a piece of deck. Under blacklight each ball is drawn by a cold blue glint and the word POUDRE glows red.',
  },
  overall: O,
  details: [
    t(`30 boulets Ø ${D} en pyramide carrée 4 × 4`, `30 balls Ø ${D} in a 4 × 4 square pyramid`),
    t(`Cadre à boulets ${cadre.L} × ${cadre.W} en chêne, autour du premier lit`, `Oak shot frame ${cadre.L} × ${cadre.W}, round the first layer`),
    t(`Baril de poudre H ${baril.H}, Ø ${baril.W} au bouge, cercles peints cuivre`, `Powder keg H ${baril.H}, Ø ${baril.W} at the bilge, hoops painted copper`),
    t('Pochoir POUDRE posé sur le bouge', 'POUDRE stencil on the bilge'),
    t('Lanterne de bois et verre', 'Wood and glass lantern'),
    t(`Morceau de pont ${pont.L} × ${pont.W} × ${pont.H}, planches usées`, `Deck piece ${pont.L} × ${pont.W} × ${pont.H}, worn planks`),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Éléments', 'Parts'), v: t('Un seul bloc sur son pont', 'One block on its deck') },
    { k: t('Poids visé', 'Target weight'), v: t('45 kg max', '45 kg max') },
    { k: t('Charge', 'Load'), v: t('On peut marcher sur le pont : 120 kg ; 100 kg appuyés sur la pyramide ou le baril ; boulets collés entre eux et goujonnés au cadre', 'The deck may be stepped on: 120 kg; 100 kg leaning on the pyramid or the keg; balls bonded together and dowelled to the frame') },
    { k: t('Fixation', 'Fixing'), v: t('Pont chevillé dans la dalle, 4 chevilles chimiques M10 sous bouchons ; baril et lanterne boulonnés au pont', 'Deck anchored into the slab, 4 M10 chemical anchors under plugs; keg and lantern bolted to the deck') },
    { k: t('Électricité', 'Electrics'), v: t('Aucune', 'None') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque à sa taille réelle. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model at its real size. The factory makes its own production 3D and has it approved before the mould.'),
    t('Les boulets sont collés entre eux et au cadre : aucun boulet ne se détache ni ne roule.', 'The balls are bonded to each other and to the frame: none comes loose or rolls.'),
    t('Cercles du baril peints cuivre : pas de fer près de la poudre, comme à bord.', 'Keg hoops painted copper: no iron near the powder, as on board.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 22, r: 26, t: 14, b: 25 }, left: { l: 8, r: 18, t: 14, b: 25 }, top: { l: 12, r: 18, t: 8, b: 18 } },
    dims: {
      front: [
        dim.below(P.box('front', 'cadre')[0], P.box('front', 'cadre')[2], 0),
        dim.below(P.box('front')[0], P.box('front')[2], 1),
        dim.left(0, P.box('front', 'pyramide')[3], 0),
        dim.left(0, pont.H, 1),
        dim.right(0, P.box('front')[3], 0),
        dim.tag(1, ...at('pyramide', 0.5, 0.9)),
        dim.tag(2, ...at('cadre', 0.1, 0.5), 'bottom'),
        dim.tag(3, ...at('baril', 0.6, 0.85)),
        dim.tag(4, ...at('baril', 0.5, 0.55)),
        dim.tag(5, ...at('lanterne', 0.5, 0.7)),
        dim.tag(6, ...at('pont', 0.9, 0.5), 'bottom'),
      ],
      left: [
        dim.below(P.box('left')[0], P.box('left')[2], 0),
        dim.right(0, P.box('left')[3], 0),
      ],
      top: [
        dim.below(P.box('top')[0], P.box('top')[2], 0),
        dim.right(P.box('top')[1], P.box('top')[3], 0),
      ],
    },
  }),
  paint: {
    views: ['front'],
    zones: [
      Z('P1', ['iron'], '#3a3836', '#141c2c', 'Boulets', 'Shot', t('fer noir patiné', 'weathered black iron'), t('un reflet bleu froid dessine chaque boulet', 'a cold blue glint draws each ball'), t('noir graphite, rehaut acier au sommet, filet bleu fluo UV très fin', 'graphite black, steel highlight on top, very fine fluorescent blue line'), t('satiné', 'satin')),
      Z('P2', ['wood'], '#4a3a2c', '#0a0908', 'Cadre et pont', 'Frame and deck', t('chêne brun sombre', 'dark brown oak'), t('reste sombre', 'stays dark'), t('brun sombre, joints noirs au brai, usure claire', 'dark brown, black pitch seams, light wear'), t('mat antidérapant', 'matt non-slip')),
      Z('P3', ['keg'], '#7a5233', '#0c0a08', 'Baril', 'Keg', t('chêne vieilli', 'aged oak'), t('reste sombre', 'stays dark'), t('fond chêne, patine brune dans les joints', 'oak base, brown patina in the joints'), t('satiné', 'satin')),
      Z('P4', ['hoops'], '#9a5a32', '#2a120a', 'Cercles du baril', 'Keg hoops', t('cuivre patiné', 'weathered copper'), t('sombre', 'dark'), t('cuivre métallisé, vert-de-gris léger', 'metallic copper, light verdigris'), t('satiné', 'satin')),
      Z('P5', ['stencil'], '#c8b89a', '#ff2a3a', 'Pochoir POUDRE', 'POUDRE stencil', t('blanc cassé usé', 'worn off-white'), t('rouge vif', 'bright red'), t('pochoir, rouge fluo UV, usure à l\'éponge', 'stencil, fluorescent UV red, sponge wear'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'boulets/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D', 'Target: the piece rendered in 3D'), credit: 'Fun Galaxy Factory, Blender', lic: t('boulets et baril Poly Haven CC0', 'cannonballs and keg Poly Haven CC0') },
    more: [
      { src: FL + '3858/14282267938_8a2f22cf5c_b.jpg', tag: 'R2', cap: t('Magic Kingdom, l\'armurerie de Pirates of the Caribbean', 'Magic Kingdom, the Pirates of the Caribbean armory'), credit: 'Flickr', lic: 'référence de niveau' },
      { src: FL + '2712/4130047028_532c8a47d8_b.jpg', tag: 'R3', cap: t('Pirates of the Caribbean : barils et boulets', 'Pirates of the Caribbean: kegs and shot'), credit: 'Flickr, angiev', lic: 'référence de niveau' },
      { src: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ad/Cannonballs_stacked_in_the_St._Louis_Arsenal_yard_after_the_Civil_War.jpg/1920px-Cannonballs_stacked_in_the_St._Louis_Arsenal_yard_after_the_Civil_War.jpg', tag: 'R4', cap: t('Arsenal de Saint-Louis : vraies pyramides', 'St. Louis Arsenal: real pyramids'), credit: 'Wikimedia Commons', lic: 'domaine public' },
    ],
    take: [
      t('Des boulets de fer au vrai diamètre, empilés en pyramide dans un cadre carré, comme dans un vrai arsenal (R4).', 'Iron balls at true diameter, stacked in a pyramid in a square frame, as in a real arsenal (R4).'),
      t('Le baril de poudre marqué au pochoir, à côté des boulets (R2, R3).', 'The stencilled powder keg beside the shot (R2, R3).'),
    ],
    better: [
      t('Un seul bloc sur son morceau de pont, posé sur ou à côté d\'une piste, sans pièce détachable.', 'One block on its piece of deck, set on or beside a lane, with no loose part.'),
      t('Sous UV, POUDRE s\'allume en rouge et chaque boulet garde un reflet bleu.', 'Under UV, POUDRE glows red and each ball keeps a blue glint.'),
    ],
  },
};
