// Pièce 14, la proue d'épave. Plan tiré de la 3D (tools/blender/scenes/proue.py) : l'avant du navire « Dutch Ship
// Medium » (Poly Haven, CC0) cassé en arrière du mât de misaine, cabré, couché vers la piste et enfoncé dans un banc
// de sable ; la figure de proue est le scan de celle du HMS Resistance (Scottish Maritime Museum, Sketchfab, CC0).
const V = require('../view3d');

const P = V.load('proue');
const { dim } = V;
const O = P.overall;
const SHIP = Math.round(21960 * P.val('echelle') / 1000 / 100) * 100;   // la coque du modèle d'origine fait 21,96 m
const fC = P.box('front', 'coque'), fF = P.box('front', 'figure'), fS = P.box('front', 'socle'), gS = P.box('left', 'socle');
const socle = { L: fS[2] - fS[0], W: gS[2] - gS[0], H: fS[3] };
const on = (key, name, fx = 0.5, fy = 0.5) => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fy]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const C = 'https://thumb.wikimedia.org/wikipedia/commons/thumb/';
const NW = 'https://natureworks.com.au/wp-content/uploads/';

module.exports = {
  id: '14', key: 'proue', size: 'L',
  name: { fr: 'Proue d\'épave', en: 'Wreck bow' },
  intro: {
    fr: "L'avant d'un galion échoué sort du sable en biais, cassé en arrière du mât de misaine. On voit le bordé délavé, les préceintes, la poulaine et ses lisses, le beaupré et le mât brisés. Tout en haut, hors de portée des mains, la figure de proue : un dieu de la mer barbu, tiré du scan d'une vraie figure de navire. Sous la lumière noire, les lisses de la poulaine et le drapé de la figure s'allument et dessinent la proue dans le noir.",
    en: 'The bow of a stranded galleon rises from the sand at an angle, broken off behind the foremast. You see the washed-out planking, the wales, the beakhead and its rails, the broken bowsprit and mast. At the very top, out of reach of hands, the figurehead: a bearded sea god, taken from the scan of a real ship\'s figurehead. Under blacklight the head rails and the figure\'s drapery glow and draw the bow in the dark.',
  },
  overall: O,
  details: [
    t(`Avant de coque à franc-bord, ${fC[2] - fC[0]} de long, cabré et couché vers la piste, bordé et préceintes`, `Carvel-built bow section, ${fC[2] - fC[0]} long, reared up and heeled towards the lane, planking and wales`),
    t('Poulaine : lisses courbes et caillebotis, de l\'étrave à la figure', 'Beakhead: curved rails and gratings, from the stem to the figure'),
    t(`Figure de proue, dieu de la mer barbu, drapé et aigle, ${fF[3] - fF[1]} de haut, de H ${fF[1]} à H ${fF[3]}`, `Figurehead, bearded sea god, drapery and eagle, ${fF[3] - fF[1]} high, from H ${fF[1]} to H ${fF[3]}`),
    t('Beaupré brisé au ras de la figure, cassure en échardes', 'Bowsprit broken off just past the figure, splintered break'),
    t('Mât de misaine brisé, le tronçon reste planté dans le pont', 'Broken foremast, its stump still standing in the deck'),
    t('Cassure déchiquetée de la coque et deux bordages arrachés côté piste, l\'arrière plonge dans le sable', 'Jagged hull break and two planks torn off on the lane side, the after end plunges into the sand'),
    t(`Banc de sable ${socle.L} × ${socle.W} × ${socle.H}, bord en talus arrondi : le socle`, `Sand bank ${socle.L} × ${socle.W} × ${socle.H}, rounded edge: the base`),
    t('Congères de sable contre la coque, qui cachent la cassure', 'Sand drifts against the hull, hiding the break'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Figure de proue', 'Figurehead'), v: t(`${fF[3] - fF[1]} de haut, au-dessus de ${fF[1]} : hors de portée des mains`, `${fF[3] - fF[1]} high, above ${fF[1]}: out of reach of hands`) },
    { k: t('Navire entier, à cette échelle', 'Whole ship, at this scale'), v: t(`${SHIP} de long : seul l'avant existe`, `${SHIP} long: only the bow exists`) },
    { k: t('Éléments', 'Parts'), v: t('Coque et poulaine en 3 tronçons boulonnés, joints dans les préceintes ; figure, beaupré et mât à part ; banc en 2 parties', 'Hull and beakhead in 3 bolted sections, joints in the wales; figure, bowsprit and mast separate; bank in 2 parts') },
    { k: t('Poids visé', 'Target weight'), v: t('250 kg max au total', '250 kg max in total') },
    { k: t('Charge', 'Load'), v: t('100 kg appuyés n\'importe où ; un enfant suspendu (50 kg) au beaupré, au mât, aux lisses ou à la figure', '100 kg leaning anywhere; a hanging child (50 kg) on the bowsprit, the mast, the rails or the figure') },
    { k: t('Fixation', 'Fixing'), v: t('Châssis acier dans la coque et sous le banc, scellé à la dalle par 8 ancrages chimiques M12 ; âmes acier dans le beaupré, le mât, les lisses et la figure ; lisses pleines, 60 mini ; rien ne porte sur une pointe', 'Steel frame inside the hull and under the bank, fixed to the slab with 8 M12 chemical anchors; steel cores in the bowsprit, the mast, the rails and the figure; solid rails, 60 minimum; nothing bears on a point') },
    { k: t('Électricité', 'Electrics'), v: t('Option : spot UV 24 V caché dans le sable, vers la figure', 'Option: 24 V UV spot hidden in the sand, aimed at the figure') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèles 3D de départ : « Dutch Ship Medium », James Ray Cock, Rico Cilliers et Nicolò Zubbini (Poly Haven), CC0, adapté : l\'avant seul, cassé, posé ; figure de proue « Figurehead of HMS Resistance », Scottish Maritime Museum (Sketchfab), CC0, scan de la sculpture, adapté : socle du musée ôté, mise à l\'échelle, pose. Sable : texture Poly Haven, CC0.', 'Starting 3D models: "Dutch Ship Medium", James Ray Cock, Rico Cilliers and Nicolò Zubbini (Poly Haven), CC0, adapted: bow only, broken, posed; figurehead "Figurehead of HMS Resistance", Scottish Maritime Museum (Sketchfab), CC0, scan of the carving, adapted: museum plinth removed, scaling, posing. Sand: Poly Haven texture, CC0.'),
    t('La figure de proue se tire du scan, à l\'échelle de la fiche (fraisage ou impression 3D, puis reprise à la main) : c\'est la sculpture d\'un vrai navire.', 'The figurehead is made from the scan at the scale of this sheet (milling or 3D printing, then hand finishing): it is the carving of a real ship.'),
    t('Échardes et arêtes de cassure arrondies (R 3 mini) : la cassure se lit, elle ne coupe pas.', 'Splinters and break edges rounded (R 3 minimum): the break reads, it does not cut.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    // le cahier ne dessine que les cotes : une rangée par côté, la hauteur hors tout sur la vue de gauche
    pads: { front: { l: 14, r: 14, t: 6, b: 15 }, left: { l: 4, r: 14, t: 6, b: 15 }, top: { l: 14, r: 14, t: 4, b: 15 } },
    dims: {
      front: [
        dim.below(fS[0], fS[2], 0),
        dim.left(0, fS[3], 0),
        dim.right(0, fF[1], 0),                     // la figure commence ici : hors de portée des mains
        dim.tag(1, ...on('front', 'coque', 0.3, 0.45)),
        dim.tag(2, ...on('front', 'coque', 0.72, 0.62)),
        dim.tag(3, ...on('front', 'figure', 0.5, 0.55)),
        dim.tag(6, ...on('front', 'coque', 0.06, 0.25)),
        dim.tag(7, ...on('front', 'socle', 0.75, 0.4), 'bottom'),
      ],
      left: [
        dim.below(gS[0], gS[2], 0),
        dim.right(0, P.box('left')[3], 0),
        dim.tag(4, ...on('left', 'espars', 0.5, 0.85)),
        dim.tag(5, ...on('left', 'espars', 0.5, 0.3)),
      ],
      top: [
        dim.below(P.box('top')[0], P.box('top')[2], 0),     // longueur hors tout
        dim.right(P.box('top')[1], P.box('top')[3], 0),     // largeur hors tout
        dim.tag(8, ...on('top', 'socle', 0.15, 0.5), 'bottom'),
      ],
    },
  }),
  paint: {
    views: ['front'],
    zones: [
      Z('P1', ['hull'], '#7d6c5c', '#121212', 'Bordé, pont, beaupré et mât', 'Planking, deck, bowsprit and mast', t('bois d\'épave gris-brun, délavé', 'washed-out grey-brown wreck wood'), t('reste sombre', 'stays dark'), t('fond bois gris-brun, veinage brossé, salissures et sel au pied', 'grey-brown wood base, brushed grain, dirt and salt at the foot'), t('mat', 'matt')),
      Z('P2', ['rails'], '#8f5d4f', '#ff5a3c', 'Lisses de poulaine et préceintes', 'Head rails and wales', t('rouge passé, usé aux arêtes', 'faded red, worn on the edges'), t('rouge orangé fluo : la proue se dessine dans le noir', 'fluorescent orange-red: the bow draws itself in the dark'), t('rouge passé au pistolet, usure à l\'éponge, lisses reprises en peinture UV', 'faded red airbrushed, sponge wear, rails picked out in UV paint'), t('satiné', 'satin')),
      Z('P3', ['flesh'], '#c49c80', '#121212', 'Figure : chair, barbe et cheveux', 'Figure: flesh, beard and hair', t('chair pâle, barbe gris clair, comme le bois peint d\'origine', 'pale flesh, light grey beard, like the original painted wood'), t('reste sombre', 'stays dark'), t('peint à la main d\'après le scan, patine dans les creux', 'hand-painted from the scan, patina in the hollows'), t('satiné', 'satin')),
      Z('P4', ['drape'], '#7c90a6', '#46c8ff', 'Figure : drapé', 'Figure: drapery', t('bleu-gris passé', 'faded blue-grey'), t('bleu fluo : la figure s\'allume', 'fluorescent blue: the figure lights up'), t('fond bleu-gris, plis rehaussés en peinture UV au pinceau sec', 'blue-grey base, folds picked out in UV paint by dry brush'), t('satiné', 'satin')),
      Z('P5', ['gilt'], '#b08a45', '#ffe14d', 'Figure : aigle et volutes dorés', 'Figure: gilded eagle and scrolls', t('or usé', 'worn gold'), t('jaune fluo', 'fluorescent yellow'), t('dorure d\'aspect, usée sur les reliefs, volutes en peinture UV', 'gold-look finish, worn on the high points, scrolls in UV paint'), t('satiné', 'satin')),
      Z('P6', ['break'], '#b89c76', '#0c0b09', 'Cassure et échardes', 'Break and splinters', t('bois clair, fibres à vif', 'pale wood, raw fibres'), t('ne fluoresce pas', 'does not glow'), t('ocre clair, fibres marquées au pinceau sec, arêtes adoucies', 'light ochre, fibres picked out by dry brush, softened edges'), t('mat', 'matt')),
      Z('P7', ['sand'], '#cdb48a', '#0c0b09', 'Banc de sable et congères', 'Sand bank and drifts', t('sable blond, ombres brunes', 'blond sand, brown shadows'), t('disparaît dans le noir', 'disappears in the dark'), t('vrai sable collé sur résine, glacis ocre dans les creux', 'real sand bonded on resin, ochre glaze in the hollows'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'proue/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; navire : « Dutch Ship Medium », Poly Haven ; figure : « Figurehead of HMS Resistance », Scottish Maritime Museum, Sketchfab', lic: 'CC0' },
    more: [
      { src: C + '8/85/SHDL_Treasure_Cove_Shipwreck.jpg/1920px-SHDL_Treasure_Cove_Shipwreck.jpg', tag: 'R2', cap: t('Shanghai Disneyland : proue et figure de proue', 'Shanghai Disneyland: bow and figurehead'), credit: 'Wikimedia Commons', lic: 'CC', fit: 'cover', focus: [0.75, 0.45] },
      { src: NW + '2021/02/Undersea-facade01.jpg', tag: 'R3', cap: t('Natureworks : façade de navire sur un minigolf', 'Natureworks: ship facade on a mini golf'), credit: 'natureworks.com.au', lic: 'réalisation fabricant' },
      { src: 'https://www.citygolf.com/media/1661/adventure-golf_hoebridge-golf-centre_england_city-golf-europe_pirate-ship.jpg', tag: 'R4', cap: t('City Golf Europe : navire sur le parcours de Hoebridge', 'City Golf Europe: ship on the Hoebridge course'), credit: 'citygolf.com', lic: 'réalisation fabricant' },
    ],
    take: [
      t('Une figure de proue sculptée qui donne un visage au navire (R2).', 'A carved figurehead that gives the ship a face (R2).'),
      t('Le bordé usé, les couleurs passées, le bleu et l\'or écaillés (R2, R3).', 'Worn planking, faded colours, flaking blue and gold (R2, R3).'),
      t('Un navire à l\'échelle du parcours, posé au bord d\'une piste (R4).', 'A ship at the scale of the course, set beside a lane (R4).'),
    ],
    better: [
      t('Un fragment, pas un navire entier : l\'avant sort du sable en biais, cassé, à 2,4 m.', 'A fragment, not a whole ship: the bow rises from the sand at an angle, broken, 2.4 m high.'),
      t('La figure de proue au-dessus de 1,9 m, hors de portée des mains : c\'est le scan d\'une vraie sculpture de navire.', 'The figurehead above 1.9 m, out of reach of hands: it is the scan of a real ship carving.'),
      t('Sous UV, les lisses de poulaine, le drapé et l\'or de la figure s\'allument ; le bois reste sombre.', 'Under UV the head rails, the drapery and the gold of the figure glow; the wood stays dark.'),
    ],
  },
};
