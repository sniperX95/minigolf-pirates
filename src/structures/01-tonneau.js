// Pièce 01, le tonneau de rhum. Plan tiré de la 3D (tools/blender/scenes/tonneau.py) :
// fût Poly Haven (CC0) couché sur son chantier, pochoir RHUM usé sur le fond, seau et lanterne Poly Haven.
// L'ancienne version dessinée : src/structures-2d.
const V = require('../view3d');

const P = V.load('tonneau');
const { dim } = V;
const O = P.overall;
const fut = P.size('fut');
const AXE = P.val('axe');
const at = (name, fx = 0.5, fz = 0.5) => { const b = P.box('front', name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fz]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const FL = 'https://live.staticflickr.com/';

module.exports = {
  id: '01', key: 'tonneau', size: 'S',
  name: { fr: 'Tonneau de rhum', en: 'Rum barrel' },
  intro: {
    fr: "Un fût de chêne au gabarit réel, couché sur son chantier, bonde en l'air, RHUM peint au pochoir sur le fond. Il se pose au bord d'une piste ou à l'entrée d'un trou, seul ou par trois, avec son seau et sa lanterne. Sous la lumière noire, le pochoir s'allume, les cercles découpent le bois en noir et le chantier disparaît : le fût semble flotter.",
    en: 'A full-size oak barrel lying on its stand, bung up, RHUM stencilled on the head. It stands beside a lane or at a hole entrance, alone or in threes, with its bucket and lantern. Under blacklight the stencil lights up, the hoops cut the wood in black and the stand disappears: the barrel seems to float.',
  },
  overall: O,
  details: [
    t(`Fût de chêne, L ${fut.L}, Ø ${fut.W} au bouge, douelles et 6 cercles de fer`, `Oak barrel, L ${fut.L}, Ø ${fut.W} at the bilge, staves and 6 iron hoops`),
    t('Fond en planches, en retrait derrière le bout des douelles', 'Head in boards, set back behind the stave ends'),
    t('Pochoir RHUM 1718 sur le fond, peinture usée', 'RHUM 1718 stencil on the head, worn paint'),
    t('Bonde en relief, en haut', 'Raised bung, on top'),
    t(`Chantier : 2 selles creusées au rayon du fût, sur 2 longrines ; axe du fût à ${AXE}`, `Stand: 2 saddles cut to the barrel radius, on 2 rails; barrel axis at ${AXE}`),
    t('Seau de bois cerclé, au pied du fond : pièce à part, voir le rendu', 'Hooped wooden bucket, at the foot of the head: separate item, see the render'),
    t('Lanterne de bois et verre : pièce à part, voir le rendu', 'Wood and glass lantern: separate item, see the render'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Fût seul', 'Barrel only'), v: `${fut.L} × Ø ${fut.W}` },
    { k: t('Éléments', 'Parts'), v: t('Fût et chantier assemblés ; seau et lanterne à part', 'Barrel and stand assembled; bucket and lantern separate') },
    { k: t('Poids visé', 'Target weight'), v: t('40 kg max, porté à deux', '40 kg max, two-person lift') },
    { k: t('Charge', 'Load'), v: t('Un adulte de 120 kg assis ou appuyé sur le tonneau ; seau et lanterne vissés au sol par dessous, 50 kg tirés', 'A 120 kg adult sitting or leaning on the barrel; bucket and lantern screwed to the floor from below, 50 kg pulled') },
    { k: t('Fixation', 'Fixing'), v: t('Tonneau boulonné au chantier ; chantier chevillé dans la dalle par les longrines, 4 chevilles chimiques M10, têtes noyées et bouchées', 'Barrel bolted to the cradle; cradle anchored into the slab through the rails, 4 M10 chemical anchors, heads sunk and plugged') },
    { k: t('Électricité', 'Electrics'), v: t('Aucune', 'None') },
    { k: t('Quantité', 'Quantity'), v: t('1, chiffrer aussi 3', '1, also quote 3') },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Le fond reste en retrait derrière le bout des douelles : un fond plat au ras du fût est refusé.', 'The head stays set back behind the stave ends: a flat head flush with the barrel is rejected.'),
    t('Coque creuse fermée admise. Les cercles et la bonde restent en relief.', 'A closed hollow shell is accepted. Hoops and bung stay in relief.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 22, r: 26, t: 14, b: 25 }, left: { l: 8, r: 18, t: 14, b: 25 }, top: { l: 12, r: 18, t: 8, b: 18 } },
    dims: {
      front: [
        dim.below(P.box('front', 'fut')[0], P.box('front', 'fut')[2], 0),
        dim.left(0, AXE, 0),
        dim.right(0, P.box('front')[3], 0),
        dim.tag(1, ...at('fut', 0.62, 0.85)),
        dim.tag(4, ...at('bonde', 0.5, 0.8)),
        dim.tag(5, ...at('chantier', 0.7, 0.4), 'bottom'),
      ],
      left: [
        dim.below(P.box('left', 'fut')[0], P.box('left', 'fut')[2], 0),
        dim.right(0, P.box('left')[3], 0),
        dim.tag(2, ...(() => { const b = P.box('left', 'fond'); return [(b[0] + b[2]) / 2 + 120, (b[1] + b[3]) / 2 + 150]; })()),
        dim.tag(3, ...(() => { const b = P.box('left', 'fond'); return [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2]; })()),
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
      Z('P1', ['wood'], '#7a5233', '#0c0a08', 'Douelles et fond', 'Staves and head', t('chêne vieilli, ton miel foncé', 'aged oak, dark honey'), t('reste sombre', 'stays dark'), t('fond chêne, veinage au peigne, patine brune dans les joints, brossage à sec clair', 'oak base, combed grain, brown patina in the joints, light dry-brush'), t('satiné', 'satin')),
      Z('P2', ['iron'], '#6b6863', '#101014', 'Cercles', 'Hoops', t('fer patiné', 'weathered iron'), t('noir, découpe le fût', 'black, cuts the barrel'), t('gris fer, arêtes frottées acier, rouille légère aux rivets', 'iron grey, edges rubbed steel, light rust at the rivets'), t('satiné', 'satin')),
      Z('P3', ['stencil'], '#d8ceb4', '#f3ff4a', 'Pochoir RHUM 1718', 'RHUM 1718 stencil', t('blanc cassé usé', 'worn off-white'), t('jaune-vert vif', 'bright yellow-green'), t('pochoir, peinture fluo UV, usure à l\'éponge', 'stencil, fluorescent UV paint, sponge wear'), t('mat', 'matt')),
      Z('P4', ['stand'], '#4a3a2c', '#0a0908', 'Chantier', 'Stand', t('chêne brun sombre', 'dark brown oak'), t('disparaît dans le noir', 'disappears in the dark'), t('brun sombre, sans rehaut', 'dark brown, no highlight'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'tonneau/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender', lic: t('fût Poly Haven CC0', 'barrel Poly Haven CC0') },
    more: [
      { src: FL + '65535/49068370192_1127cf51d6_b.jpg', tag: 'R2', cap: t('Disneyland Paris, la Réserve du Capitaine : le niveau visé', 'Disneyland Paris, the Captain\'s store: the level we aim at'), credit: 'Flickr, about_pixels', lic: 'référence de niveau' },
      { src: FL + '2816/10646825033_ef112be05e_b.jpg', tag: 'R3', cap: t('Magic Kingdom : douelles et bonde', 'Magic Kingdom: staves and bung'), credit: 'Flickr, day92783', lic: 'référence de niveau' },
      { src: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3b/Rum_Barrels_%283210040173%29.jpg/1920px-Rum_Barrels_%283210040173%29.jpg', tag: 'R4', cap: t('Vrais fûts de rhum en chai', 'Real rum barrels in a cellar'), credit: 'Wikimedia Commons', lic: 'CC' },
    ],
    take: [
      t('Un vrai fût : douelles marquées, cercles de fer, fond en retrait, bonde (modèle Poly Haven, CC0).', 'A real barrel: marked staves, iron hoops, set-back head, bung (Poly Haven model, CC0).'),
      t('Une inscription peinte qui raconte une histoire, en grandes lettres usées (R2).', 'A painted inscription that tells a story, in big worn letters (R2).'),
    ],
    better: [
      t('Couché sur son chantier avec seau et lanterne : une petite scène, pas un fût posé seul.', 'Lying on its stand with bucket and lantern: a small scene, not a lone barrel.'),
      t('Sous UV, seul le pochoir s\'allume : le fût semble flotter dans le noir.', 'Under UV only the stencil glows: the barrel seems to float in the dark.'),
      t('Coque creuse assez solide pour qu\'un adulte s\'assoie sur le bouge (120 kg).', 'Hollow shell strong enough for an adult to sit on the bilge (120 kg).'),
    ],
  },
};
