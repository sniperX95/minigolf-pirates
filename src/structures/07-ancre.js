// Pièce 07, l'ancre et son câble. Plan tiré de la 3D (tools/blender/scenes/ancre.py) : ancre à jas de bois
// « Medieval Anchor » de wolfgar74 (Sketchfab, CC BY 4.0), jas et organeau remis perpendiculaires aux bras, le diamant
// planté dans un rocher Poly Haven (CC0) ; câble de chanvre à trois torons, lové au sol. L'ancienne version dessinée : src/structures-2d.
const V = require('../view3d');

const P = V.load('ancre');
const { dim } = V;
const O = P.overall;
const fer = P.size('fer');
const jas = P.size('jas');
const org = P.size('organeau');
const roc = P.size('rocher');
const at = (name, fx = 0.5, fz = 0.5, key = 'front') => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fz]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const C = 'https://thumb.wikimedia.org/wikipedia/commons/thumb/';

module.exports = {
  id: '07', key: 'ancre', size: 'L',
  name: { fr: 'Ancre et câble', en: 'Anchor and cable' },
  intro: {
    fr: "Une ancre à jas de bois, debout, le diamant planté dans un rocher bas. Verge et bras de fer forgé, jas de chêne noirci cerclé de quatre bandes de fer, organeau en haut. Un câble de chanvre à trois torons passe dans l'organeau, descend en courbe, s'appuie sur le bec du bras droit et se love au sol : avant 1808, aucune ancre ne tenait par une chaîne. Sous la lumière noire, la rouille brossée s'allume en orange et le câble dessine la pièce.",
    en: 'A wooden-stock anchor standing upright, its crown set in a low rock. Forged-iron shank and arms, blackened oak stock bound with four iron bands, ring on top. A three-strand hemp cable runs through the ring, falls in a curve, rests on the right arm bill and coils on the floor: before 1808 no anchor held by a chain. Under blacklight the brushed rust glows orange and the cable draws the piece.',
  },
  overall: O,
  details: [
    t(`Fer de l'ancre : verge à section carrée et bras d'un bloc, H ${fer.H}`, `Anchor iron: square-section shank and arms in one block, H ${fer.H}`),
    t(`Bras et pattes en triangle, envergure ${fer.L}`, `Arms and triangular flukes, span ${fer.L}`),
    t('Becs adoucis R 15 au moins ; le câble s\'appuie sur le bec droit', 'Bills softened to R 15 at least; the cable rests on the right bill'),
    t(`Jas de chêne noirci, L ${jas.W}, perpendiculaire aux bras`, `Blackened oak stock, L ${jas.W}, square to the arms`),
    t('4 bandes de fer 55 × 8, un boulon à tête carrée chacune', '4 iron bands 55 × 8, one square-head bolt each'),
    t(`Organeau Ø ${org.H}, garni par l'étalingure`, `Ring Ø ${org.H}, served by the cable clinch`),
    t('Câble de chanvre 3 torons Ø 80, passé dans l\'organeau, 3 amarrages', 'Three-strand hemp cable Ø 80, through the ring, 3 seizings'),
    t('Glène de 2 tours un quart, Ø 500, lovée au sol devant le rocher', 'Coil of 2¼ turns, Ø 500, laid on the floor in front of the rock'),
    t(`Rocher bas ${roc.L} × ${roc.W} × ${roc.H}, le diamant enfoui de 90`, `Low rock ${roc.L} × ${roc.W} × ${roc.H}, crown buried 90`),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Éléments', 'Parts'), v: t('Ancre d\'un bloc, jas démontable en 2 demi-jas, câble, rocher', 'Anchor in one block, stock in 2 removable halves, cable, rock') },
    { k: t('Poids visé', 'Target weight'), v: t('120 kg max (ancre 70, jas 20, rocher 30)', '120 kg max (anchor 70, stock 20, rock 30)') },
    { k: t('Charge', 'Load'), v: t('150 kg sur un bras, 150 kg suspendus au jas', '150 kg on an arm, 150 kg hanging from the stock') },
    { k: t('Fixation', 'Fixing'), v: t('Âme acier de la verge scellée 300 dans le rocher ; platine acier 400 × 400 × 15 sous le rocher, 4 chevilles chimiques M12', 'Steel core of the shank sealed 300 into the rock; 400 × 400 × 15 steel plate under the rock, 4 M12 chemical anchors') },
    { k: t('Électricité', 'Electrics'), v: t('Aucune', 'None') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèle 3D de départ : « Medieval Anchor (Free) », wolfgar74 (Sketchfab), CC BY 4.0. Adapté : mise à l\'échelle, jas et organeau tournés d\'un quart de tour pour être perpendiculaires aux bras, bandes de fer ajoutées. Rocher « Boulder 01 », Poly Haven, CC0.', 'Starting 3D model: "Medieval Anchor (Free)", wolfgar74 (Sketchfab), CC BY 4.0. Adapted: scaled, stock and ring turned a quarter turn to sit square to the arms, iron bands added. "Boulder 01" rock, Poly Haven, CC0.'),
    t('Pas de chaîne : la chaîne d\'ancre n\'entre dans la Royal Navy qu\'à partir de 1808. Câble de chanvre à 3 torons commis à droite.', 'No chain: anchor chain only enters the Royal Navy from 1808. Three-strand right-laid hemp cable.'),
    t('Escalade attendue : âme acier continue de la platine aux bras et au jas. Entre câble, ancre et rocher, tout jeu est nul (collé) ou supérieur à 230.', 'Climbing expected: continuous steel core from the plate to the arms and the stock. Between cable, anchor and rock every gap is zero (glued) or more than 230.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 14, r: 14, t: 10, b: 20 }, left: { l: 6, r: 6, t: 14, b: 14 }, top: { l: 6, r: 14, t: 6, b: 14 } },
    dims: {
      front: [
        dim.below(P.box('front', 'fer')[0], P.box('front', 'fer')[2], 0),
        dim.below(P.box('front')[0], P.box('front')[2], 1),
        dim.left(0, P.box('front', 'rocher')[3], 0),
        dim.right(0, P.box('front')[3], 0),
        dim.tag(1, ...at('fer', 0.5, 0.62)),
        dim.tag(2, ...at('fer', 0.22, 0.12)),
        dim.tag(3, ...at('fer', 0.97, 0.2)),
        dim.tag(6, ...at('organeau', 0.5, 0.75)),
        dim.tag(7, ...at('cable', 0.55, 0.55)),
        dim.tag(8, ...at('cable', 0.8, 0.05), 'bottom'),
        dim.tag(9, ...at('rocher', 0.3, 0.5), 'bottom'),
      ],
      left: [
        dim.above(P.box('left', 'jas')[0], P.box('left', 'jas')[2], 0),
        dim.below(P.box('left')[0], P.box('left')[2], 0),
        dim.tag(4, ...at('jas', 0.25, 0.5, 'left'), 'bottom'),
        dim.tag(5, ...at('jas', 0.85, 0.5, 'left'), 'bottom'),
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
      Z('P1', ['iron'], '#25282b', '#0a0b0d', 'Fer de l\'ancre', 'Anchor iron', t('fer forgé, noir RAL 9005', 'forged iron, RAL 9005 black'), t('silhouette noire, rouille orange sur les arêtes', 'black silhouette, orange rust on the edges'), t('rouille RAL 8023 brossée sur les arêtes et au diamant, glacis orange fluo UV sur les arêtes', 'RAL 8023 rust brushed on the edges and the crown, UV orange glaze on the edges'), t('satiné', 'satin')),
      Z('P2', ['woodDark'], '#3a2c22', '#0b0907', 'Jas de chêne', 'Oak stock', t('chêne noirci, RAL 8022', 'blackened oak, RAL 8022'), t('ne fluoresce pas', 'no fluorescence'), t('glacis brun dans le fil, gerces marquées, bois de bout plus clair', 'brown glaze in the grain, marked checks, lighter end grain'), t('mat', 'matt')),
      Z('P3', ['band'], '#2f3236', '#0a0a0c', 'Bandes et boulons', 'Bands and bolts', t('fer, gris noir RAL 7021', 'iron, RAL 7021 black grey'), t('ne fluoresce pas', 'no fluorescence'), t('rouille brossée autour des têtes', 'rust brushed around the heads'), t('satiné', 'satin')),
      Z('P4', ['rope'], '#8a6a44', '#ff8a1f', 'Câble et glène', 'Cable and coil', t('chanvre goudronné', 'tarred hemp'), t('orange vif, le câble dessine la pièce', 'bright orange, the cable draws the piece'), t('orange fluo UV sur sous-couche blanche, creux des torons au brun', 'UV orange over a white base coat, strand hollows in brown'), t('mat, vernis Blacklight Clear (Smooth-On) ou équivalent', 'matt, Blacklight Clear varnish (Smooth-On) or equal')),
      Z('P5', ['rock'], '#3b3f45', '#101218', 'Rocher', 'Rock', t('roche gris ardoise, RAL 7015', 'slate grey rock, RAL 7015'), t('sombre, arêtes bleutées', 'dark, bluish edges'), t('lavis noir dans les fissures, arêtes brossées bleu fluo UV', 'black wash in the cracks, edges dry-brushed UV blue'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'ancre/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; ancre : wolfgar74, Sketchfab', lic: 'CC BY 4.0' },
    more: [
      { src: C + '7/7e/Royal_Naval_College%2C_Greenwich-_Anchor_1805_Admiralty_6446.JPG/1920px-Royal_Naval_College%2C_Greenwich-_Anchor_1805_Admiralty_6446.JPG', tag: 'R2', cap: t('Greenwich : ancre de l\'Amirauté de 1805, jas de bois', 'Greenwich: 1805 Admiralty anchor, wooden stock'), credit: 'Wikimedia Commons', lic: 'CC' },
      { src: 'https://live.staticflickr.com/5552/14700534831_092a222d06_b.jpg', tag: 'R3', cap: t('Mystic Seaport : grande ancre à jas', 'Mystic Seaport: large stocked anchor'), credit: 'Flickr, packofhuskies', lic: 'référence de niveau' },
      { src: C + 'e/ea/British_Admiralty_Anchor_%28Linear_Park%2C_Fort_Lauderdale%29.jpg/1920px-British_Admiralty_Anchor_%28Linear_Park%2C_Fort_Lauderdale%29.jpg', tag: 'R4', cap: t('Fort Lauderdale : ancre de l\'Amirauté', 'Fort Lauderdale: Admiralty anchor'), credit: 'Wikimedia Commons', lic: 'CC' },
    ],
    take: [
      t('Une ancre à jas de bois cerclé de fer, organeau et pattes larges (modèle de wolfgar74, CC BY), jas remis perpendiculaire aux bras comme sur une vraie ancre.', 'A wooden-stock anchor bound in iron, with ring and broad flukes (wolfgar74 model, CC BY), stock set square to the arms as on a real anchor.'),
      t('Le jas usé, fendu, cerclé de fer qui fait l\'ancre ancienne (R2, R3).', 'The worn, split, iron-bound stock that makes an old anchor (R2, R3).'),
      t('La rouille vraie : sombre dans les creux, orangée sur les arêtes (R4).', 'True rust: dark in the recesses, orange on the edges (R4).'),
    ],
    better: [
      t('Un câble de chanvre goudronné passé dans l\'organeau, pas une chaîne : avant 1808, les ancres tenaient au chanvre.', 'A tarred hemp cable through the ring, not a chain: before 1808 anchors held by hemp.'),
      t('Debout, le diamant planté dans le rocher, ancrée au sol : aucune prise de pied pour grimper.', 'Upright, crown set in the rock, anchored to the floor: no foothold to climb.'),
      t('Sous UV, la rouille brossée s\'allume en orange et le câble en orange doux.', 'Under UV the brushed rust glows orange and the cable soft orange.'),
    ],
  },
};
