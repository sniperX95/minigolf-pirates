// Pièce 02, le coffre au trésor qui déborde. Plan tiré de la 3D (tools/blender/scenes/coffre.py) :
// coffre Poly Haven (CC0) à nos cotes, doublons moulés sur de vraies pièces (Smithsonian, domaine public),
// gobelets, dague, montre, sabre et boussole Poly Haven (CC0). L'ancienne version dessinée : src/structures-2d.
const V = require('../view3d');

const P = V.load('coffre');
const { dim } = V;
const O = P.overall;
const corps = P.size('corps');
const RIM = P.val('rim');
const tasZ = P.box('front', 'tas')[3];
// centre d'un repère dans la vue de face (x, z), décalé de dz
const at = (name, fz = 0.5, dz = 0) => { const b = P.box('front', name); return [(b[0] + b[2]) / 2, b[1] + (b[3] - b[1]) * fz + dz]; };
// point d'un repère dans une autre vue, en fractions de sa boîte
const on = (key, name, fx = 0.5, fy = 0.5) => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fy]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';

module.exports = {
  id: '02', key: 'coffre', size: 'M',
  name: { fr: 'Coffre au trésor', en: 'Treasure chest' },
  intro: {
    fr: "Le coffre de pirate tel qu'on le rêve : bois sombre, ferrures découpées, couvercle bombé ouvert en grand, et l'or qui déborde. Les doublons sont moulés sur de vraies pièces de 1687 et 1729 ; ils coulent par-dessus le bord, s'entassent contre la façade et roulent au sol. Gobelets, dague, sabre et perles finissent la scène. Sous la lumière noire, l'or s'allume, le coffre s'efface.",
    en: 'The pirate chest as everyone dreams it: dark wood, pierced ironwork, domed lid wide open, and gold spilling out. The doubloons are moulded on real coins from 1687 and 1729; they pour over the edge, pile up against the front and roll across the floor. Goblets, dagger, sabre and pearls finish the scene. Under blacklight the gold lights up and the chest fades away.',
  },
  overall: O,
  details: [
    t('Caisse en bois sculpté, ferrures découpées et rivetées, poignées de fer aux deux bouts', 'Carved wooden body, pierced and riveted ironwork, iron handles at both ends'),
    t('Couvercle bombé ouvert à 104° et fixé : il ne se referme pas', 'Domed lid open at 104° and fixed: it cannot close'),
    t('Tas de doublons Ø 38 et Ø 35 en relief, faces moulées sur de vraies pièces', 'Heap of Ø 38 and Ø 35 doubloons in relief, faces moulded on real coins'),
    t('Coulée de pièces par-dessus le bord avant gauche', 'Coins pouring over the front left edge'),
    t('Tas au sol contre la façade, moulé avec le coffre', 'Floor heap against the front, moulded with the chest'),
    t('Gobelet de laiton planté dans les pièces', 'Brass goblet set into the coins'),
    t('Second gobelet couché au sol, ouverture vers l\'avant', 'Second goblet lying on the floor, mouth to the front'),
    t('Dague plantée dans le tas', 'Dagger stuck into the heap'),
    t('Montre de gousset posée sur le tas', 'Pocket watch lying on the heap'),
    t('Collier de perles Ø 9 pendu en façade', 'Ø 9 pearl necklace hanging on the front'),
    t('Sabre d\'abordage appuyé sur l\'arête, pointe au sol', 'Boarding sabre resting on the edge, tip on the floor'),
    t('Boussole ouverte au sol', 'Open compass on the floor'),
    t('13 pierres taillées : rubis, émeraude, saphir, améthyste, Ø 28 à 56', '13 cut stones: ruby, emerald, sapphire, amethyst, Ø 28 to 56'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Caisse seule', 'Body only'), v: `${corps.L} × ${corps.W} × ${RIM}` },
    { k: t('Éléments', 'Parts'), v: t('Un bloc : coffre, trésor et accessoires. Pièces éparses sur plaque de sol à part', 'One block: chest, treasure and props. Loose coins on a separate floor plate') },
    { k: t('Poids visé', 'Target weight'), v: t('60 kg max', '60 kg max') },
    { k: t('Charge', 'Load'), v: t('Un adulte de 100 kg appuyé ou assis sur le bord ; pièces, pierres, sabre et gobelets collés et goujonnés : rien ne s\'arrache', 'A 100 kg adult leaning or sitting on the rim; coins, gems, cutlass and goblets bonded and dowelled: nothing pulls off') },
    { k: t('Fixation', 'Fixing'), v: t('Coffre, tas d\'or et pièces éparses d\'un seul bloc sur un châssis acier, couvercle fixe ; 4 chevilles chimiques M10 dans la dalle par les patins', 'Chest, gold heap and scattered coins in one block on a steel frame, fixed lid; 4 M10 chemical anchors into the slab through the skids') },
    { k: t('Électricité', 'Electrics'), v: t('Option : ruban LED UV 24 V sous la lèvre du couvercle, vers le trésor', 'Option: 24 V UV LED strip under the lid lip, aimed at the treasure') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Le trésor fait corps avec le coffre : aucune pièce détachable. Les ≈ 60 pièces éparses et les 3 piles du rendu sont moulées sur une plaque de sol de 8, collée au sol du parcours.', 'The treasure is one with the chest: no loose part. The ≈ 60 loose coins and 3 stacks of the render are moulded on an 8 floor plate, bonded to the course floor.'),
    t('Lame du sabre et pointe de la dague arrondies (rayon 3 mini) : rien qui coupe ou qui pique.', 'Sabre blade and dagger point rounded (3 minimum radius): nothing that cuts or pricks.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 22, r: 26, t: 14, b: 25 }, left: { l: 8, r: 26, t: 14, b: 25 }, top: { l: 12, r: 26, t: 8, b: 25 } },
    // 13 bulles ne tiennent pas en une rangée sur 1270 au 1:20 : chaque repère va sur la vue qui le montre le mieux
    dims: {
      front: [
        dim.below(P.box('front', 'corps')[0], P.box('front', 'corps')[2], 0),
        dim.below(P.box('front')[0], P.box('front')[2], 1),
        dim.left(0, RIM, 0),
        dim.right(0, tasZ, 0),
        dim.right(0, P.box('front')[3], 1),
        dim.tag(3, ...at('tas', 0.75)),
        dim.tag(4, P.box('front', 'corps')[0] + 120, RIM - 20),
        dim.tag(5, ...at('tas_sol', 0.4)),
        dim.tag(6, ...at('gobelet', 0.8)),
        dim.tag(8, ...at('dague', 0.85)),
        dim.tag(9, ...at('montre', 0.5)),
        dim.tag(10, ...at('perles', 0.15)),
        dim.tag(11, ...at('sabre', 0.7)),
        dim.tag(13, ...at('gemme', 0.5)),
      ],
      left: [
        dim.below(P.box('left', 'corps')[0], P.box('left', 'corps')[2], 0),
        dim.below(P.box('left')[0], P.box('left')[2], 1),
        dim.right(0, P.box('left')[3], 0),
        dim.tag(1, ...on('left', 'corps', 0.75, 0.45)),
        dim.tag(2, ...on('left', 'couvercle', 0.35, 0.5)),
      ],
      top: [
        dim.below(P.box('top')[0], P.box('top')[2], 0),
        dim.right(P.box('top')[1], P.box('top')[3], 0),
        dim.tag(7, ...on('top', 'gobelet_sol'), 'bottom'),
        dim.tag(12, ...on('top', 'boussole'), 'bottom'),
      ],
    },
  }),
  paint: {
    views: ['front'],
    zones: [
      Z('P1', ['wood'], '#5a3a24', '#0c0a08', 'Bois du coffre', 'Chest wood', t('chêne huilé sombre', 'dark oiled oak'), t('reste sombre, les arêtes brossées luisent à peine', 'stays dark, the brushed edges barely glow'), t('fond brun, veinage au peigne, patine noire dans les creux, brossage à sec ocre clair', 'brown base, combed grain, black patina in the recesses, light ochre dry-brush'), t('satiné', 'satin')),
      Z('P2', ['iron'], '#55504a', '#101014', 'Ferrures, poignées, rivets', 'Ironwork, handles, rivets', t('fer forgé noirci', 'blackened wrought iron'), t('ne fluoresce pas', 'does not glow'), t('noir graphite, arêtes frottées acier, rouille légère au pied des rivets', 'graphite black, edges rubbed steel, light rust at the rivets'), t('satiné', 'satin')),
      Z('P3', ['gold'], '#c9a13b', '#f0ff3a', 'Pièces et tas d\'or', 'Coins and gold heap', t('or riche métallisé', 'rich metallic gold'), t('jaune très vif, le cœur de la pièce', 'very bright yellow, the heart of the piece'), t('glacis jaune fluo UV transparent, reliefs des faces rehaussés or clair, creux brunis', 'transparent fluorescent yellow glaze, face reliefs picked out in light gold, dark recesses'), t('brillant', 'gloss')),
      Z('P4', ['gem'], '#b0213a', '#ff3fb4', 'Pierres', 'Stones', t('rubis, émeraude, saphir, améthyste', 'ruby, emerald, sapphire, amethyst'), t('rose, vert, bleu et violet vifs', 'bright pink, green, blue and violet'), t('résine teintée transparente sur fond argent, ou fluo UV pur sur sous-couche blanche', 'transparent tinted resin over silver, or pure fluorescent UV over a white undercoat'), t('vernis brillant', 'gloss varnish'),
        // une teinte par pierre : le cahier montre les quatre au lieu d'un seul RAL
        { baseLabel: t('Résines teintées', 'Tinted resins'), chips: ['#b0213a', '#1e7a46', '#1f3f9a', '#6b2f8a'],
          uvLabel: t('Fluo UV rose, vert, bleu, violet', 'UV pink, green, blue, violet'), uvChips: ['#ff3fb4', '#39ff5a', '#3d6bff', '#9b3dff'] }),
      Z('P5', ['pearl'], '#ece6da', '#e8f3ff', 'Perles', 'Pearls', t('blanc nacré', 'pearl white'), t('blanc lumineux', 'bright white'), t('blanc fluo UV, reflet nacré au pinceau', 'fluorescent UV white, pearly sheen by brush'), t('satiné', 'satin')),
      Z('P6', ['brass'], '#b08a3e', '#ffcc33', 'Gobelets, montre, boussole', 'Goblets, watch, compass', t('laiton vieilli', 'aged brass'), t('or chaud', 'warm gold'), t('laiton métallisé, patine brune dans les gravures', 'metallic brass, brown patina in the engravings'), t('satiné', 'satin')),
      Z('P7', ['steel'], '#b9bcbf', '#cfe0ff', 'Lames du sabre et de la dague', 'Sabre and dagger blades', t('acier poli, poignées bois et fer', 'polished steel, wood and iron grips'), t('reflet bleuté', 'bluish sheen'), t('argent métallisé, fil de lame vieilli', 'metallic silver, aged edge'), t('satiné', 'satin')),
    ],
  },
  refs: {
    hero: { src: B + 'coffre/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender', lic: 'coffre Poly Haven CC0' },
    more: [
      { src: B + 'coffre-gros-plan/hero-blanc.png', tag: 'R2', cap: t('Gros plan : la coulée et le tas au sol', 'Close-up: the pour and the floor heap'), credit: 'Fun Galaxy Factory, Blender', lic: 'pièces : Smithsonian, domaine public' },
      { src: 'https://natureworks.com.au/wp-content/uploads/2025/09/Davy-Jones-Treasure-chest-NT0023-with-opening-lid-angle-view.jpg', tag: 'R3', cap: t('Natureworks, coffre Davy Jones : le niveau de finition visé', 'Natureworks, Davy Jones chest: the finish level we aim at'), credit: 'natureworks.com.au', lic: 'catalogue fabricant' },
      { src: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/50/Spain_1687_8_Escudo.jpg/960px-Spain_1687_8_Escudo.jpg', tag: 'R4', cap: t('8 escudos d\'Espagne, 1687 : la face des doublons', '8 escudos of Spain, 1687: the doubloon faces'), credit: 'National Numismatic Collection, Smithsonian', lic: 'domaine public' },
    ],
    take: [
      t('Le coffre de pirate archétypal : bois sombre, ferrures découpées, couvercle bombé (modèle Poly Haven, CC0).', 'The archetypal pirate chest: dark wood, pierced ironwork, domed lid (Poly Haven model, CC0).'),
      t('Des doublons qui sont de vraies pièces : avers et revers relevés sur des pièces de 1687 et 1729.', 'Doubloons that are real coins: obverse and reverse taken from coins of 1687 and 1729.'),
      t('Le niveau de finition des coffres de parc à thème (R3) : rien de lisse, tout est patiné.', 'The finish of theme-park chests (R3): nothing smooth, everything aged.'),
    ],
    better: [
      t('Le trésor déborde vraiment : coulée par-dessus le bord, tas contre la façade, pièces jusqu\'au sol.', 'The treasure really overflows: a pour over the edge, a heap against the front, coins down to the floor.'),
      t('Une scène autour du coffre : gobelets, dague, sabre, perles, boussole, au lieu d\'un coffre seul.', 'A scene around the chest: goblets, dagger, sabre, pearls, compass, instead of a bare chest.'),
      t('Sous UV, l\'or et les pierres s\'allument, le bois et le fer restent dans le noir.', 'Under UV the gold and the stones light up, the wood and the iron stay dark.'),
    ],
  },
};
