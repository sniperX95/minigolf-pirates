// Pièce 13, la chaloupe échouée. Plan tiré de la 3D (tools/blender/scenes/chaloupe.py) : le canot « Old Rowboat »
// (TooManyDemons, Sketchfab, CC BY 4.0) mis à 3100, cassé en deux, deux bordages arrachés, couché dans une plage de
// sable (texture Poly Haven, CC0). Garnie le 2026-10-27 des affaires du naufragé (Movsar, sur la porte : « je le voyais
// plus garni ») : rame plantée et sa lanterne, carte au trésor clouée d'une dague, seconde rame, tonnelet échoué,
// bouteille à la mer, cordage, étoiles de mer, conque, pièces.
const V = require('../view3d');

const P = V.load('chaloupe');
const { dim } = V;
const O = P.overall;
const LB = P.val('longueur');
const BEAM = Math.round(LB * 0.406 / 10) * 10;      // rapport largeur / longueur du modèle (272 634 / 671 525)
const fA = P.box('front', 'avant'), fR = P.box('front', 'arriere'), fP = P.box('front', 'plage'), gP = P.box('left', 'plage');
const plage = { L: fP[2] - fP[0], W: gP[2] - gP[0], H: fP[3] };
const on = (key, name, fx = 0.5, fy = 0.5) => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fy]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const C = 'https://thumb.wikimedia.org/wikipedia/commons/thumb/';

module.exports = {
  id: '13', key: 'chaloupe', size: 'L',
  name: { fr: 'Chaloupe échouée', en: 'Stranded longboat' },
  intro: {
    fr: "Le canot d'un navire, cassé en deux sur la plage. L'avant se dresse sur le flanc, l'intérieur tourné vers la piste : bancs de nage, membrures, deux bordages arrachés. L'arrière est couché de travers, le tableau à moitié dans le sable. Le bois est gris, la peinture blanche part en plaques, la cassure montre le bois clair. Autour, les affaires du naufragé : sa rame plantée dans le sable, la pelle en l'air, une lanterne pendue au manche ; la carte de l'île au trésor clouée d'une dague sur le flanc ; une seconde rame couchée, un tonnelet échoué et quelques pièces d'or, une bouteille à la mer, un cordage lové, deux étoiles de mer et une conque. Sous la lumière noire, le liseré du plat-bord s'allume et dessine la coque brisée dans le noir ; la croix de la carte, les étoiles de mer et la bouteille s'allument aussi.",
    en: "A ship's boat broken in two on the beach. The bow rears up on its side, the inside turned to the lane: thwarts, frames, two planks torn off. The stern lies askew, its transom half in the sand. The wood is grey, the white paint flakes off in patches, the break shows pale wood. Around it, the castaway's things: his oar planted in the sand, blade up, a lantern hanging from the shaft; the map of the treasure island nailed to the side with a dagger; a second oar lying down, a stranded keg and a few gold coins, a message in a bottle, a coiled rope, two starfish and a conch. Under blacklight the gunwale stripe glows and draws the broken hull in the dark; the cross on the map, the starfish and the bottle glow too.",
  },
  overall: O,
  details: [
    t(`Avant du canot, ${fA[2] - fA[0]} de long, couché sur le flanc, étrave à H ${fA[3]}, intérieur vers la piste`, `Bow half, ${fA[2] - fA[0]} long, lying on its side, stem at H ${fA[3]}, inside to the lane`),
    t(`Arrière du canot, ${fR[2] - fR[0]} de long, couché de travers, tableau à H ${fR[3]}`, `Stern half, ${fR[2] - fR[0]} long, lying askew, transom at H ${fR[3]}`),
    t('Cassure déchiquetée : bordé, plat-bord et bancs cassés net, échardes', 'Jagged break: planking, gunwale and thwarts snapped, splinters'),
    t('Deux bordages arrachés sur l\'avant, 830 × 90 et 500 × 80 : on voit dedans', 'Two planks torn off the bow half, 830 × 90 and 500 × 80: you see inside'),
    t('Bancs de nage, membrures et vaigrage visibles dans l\'avant', 'Thwarts, frames and ceiling visible in the bow half'),
    t('Plat-bord continu, liseré peint de 40', 'Continuous gunwale, 40 painted stripe'),
    t(`Plage de sable ${plage.L} × ${plage.W} × ${plage.H}, socle commun`, `Sand beach ${plage.L} × ${plage.W} × ${plage.H}, common base`),
    t('Congères de sable poussées contre les deux coques', 'Sand drifts pushed against both hulls'),
    t(`Rame plantée derrière l'arrière, pelle en l'air, H ${P.box('front', 'rame')[3]} ; lanterne pendue au manche par un bout de corde`, `Oar planted behind the stern, blade up, H ${P.box('front', 'rame')[3]}; lantern hung from the shaft by a rope end`),
    t('Carte de l\'île au trésor, 360 × 260, clouée d\'une dague sur le flanc de l\'arrière, côté piste : elle renvoie à l\'île au trésor (pièce 12)', 'Map of the treasure island, 360 × 260, nailed with a dagger to the side of the stern, lane side: it points to the treasure island (piece 12)'),
    t('Devant : seconde rame couchée, tonnelet échoué enfoncé d\'un tiers et pièces d\'or, bouteille à la mer avec son message, cordage lové, deux étoiles de mer, une conque', 'In front: second oar lying down, stranded keg sunk by a third and gold coins, message in a bottle, coiled rope, two starfish, a conch'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Canot entier, avant la casse', 'Whole boat, before the break'), v: `${LB} × ${BEAM}` },
    { k: t('Éléments', 'Parts'), v: t('Avant, arrière et plage moulés à part, assemblés et collés sur place ; rame plantée et lanterne ; petites pièces (rame couchée, tonnelet, bouteille, cordage, étoiles, conque, pièces) moulées dans la plage ou collées dessus', 'Bow, stern and beach moulded separately, assembled and bonded on site; planted oar and lantern; small pieces (lying oar, keg, bottle, rope, starfish, conch, coins) moulded into the beach or bonded on it') },
    { k: t('Poids visé', 'Target weight'), v: t('150 kg max au total', '150 kg max in total') },
    { k: t('Charge', 'Load'), v: t('Coques pleines et renforcées : enfants assis ou debout dedans, 200 kg répartis ; un enfant de 50 kg suspendu à la rame ou à la lanterne ; petites pièces en résine pleine : rien de fin à casser', 'Solid, reinforced hulls: children sitting or standing inside, 200 kg spread; a 50 kg child hanging from the oar or the lantern; small pieces in solid resin: nothing thin to break') },
    { k: t('Fixation', 'Fixing'), v: t('Platines cachées sous le sable, 8 chevilles dans la dalle ; rame sur tube acier Ø 30 scellé 300 dans la plage ; lanterne figée sur un câble inox dans la corde : elle ne se balance pas ; carte et dague moulées avec le flanc ; petites pièces collées et goujonnées', 'Plates hidden under the sand, 8 anchors into the slab; oar on a Ø 30 steel tube sealed 300 into the beach; lantern fixed on a stainless cable inside the rope: it does not swing; map and dagger moulded with the side; small pieces bonded and dowelled') },
    { k: t('Électricité', 'Electrics'), v: t('Option : flamme LED 24 V dans la lanterne, câble dans la rame', 'Option: 24 V LED flame in the lantern, cable inside the oar') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèles 3D de départ : « Old Rowboat », TooManyDemons (Sketchfab), CC BY 4.0, adapté : mise à l\'échelle, coupe en deux, bordages ôtés, pose. Lanterne « Wooden Lantern 01 », dague « Ornate Medieval Dagger », tonnelet « Wooden Barrels 01 », conque « Lambis Shell », sable : Poly Haven, CC0. Rames, carte, bouteille, cordage et étoiles de mer modelés pour la pièce.', 'Starting 3D models: "Old Rowboat", TooManyDemons (Sketchfab), CC BY 4.0, adapted: scaling, cut in two, planks removed, posing. Lantern "Wooden Lantern 01", dagger "Ornate Medieval Dagger", keg "Wooden Barrels 01", conch "Lambis Shell", sand: Poly Haven, CC0. Oars, map, bottle, rope and starfish modelled for the piece.'),
    t('Bordé à clin demandé : l\'usine marque le recouvrement des virures (20) sur toute la coque, comme une chaloupe du XVIIIe.', 'Clinker planking required: the factory marks the strake overlap (20) over the whole hull, like an 18th-century ship\'s boat.'),
    t('Échardes et arêtes de cassure arrondies (R 3 mini) : la cassure se lit, elle ne coupe pas.', 'Splinters and break edges rounded (R 3 minimum): the break reads, it does not cut.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 16, r: 16, t: 12, b: 25 }, left: { l: 6, r: 14, t: 12, b: 25 }, top: { l: 12, r: 14, t: 8, b: 18 } },
    dims: {
      front: [
        dim.below(fP[0], fP[2], 0, { textAt: 0.72 }), // texte hors de l'attache du repère 7
        dim.below(P.box('front')[0], P.box('front')[2], 1, { textAt: 0.25 }), // texte hors du repère 7
        dim.left(0, fR[3], 0),
        dim.right(0, fA[3], 0),
        dim.tag(1, ...on('front', 'avant', 0.75, 0.6)),
        dim.tag(2, ...on('front', 'arriere', 0.3, 0.55)),
        dim.tag(3, ...on('front', 'avant', 0.08, 0.5)),
        dim.tag(7, ...on('front', 'plage', 0.5, 0.4), 'bottom'),
      ],
      left: [
        dim.below(gP[0], gP[2], 0),
        dim.right(0, P.box('left')[3], 0),
        dim.tag(4, ...on('left', 'avant', 0.35, 0.55)),
        dim.tag(5, ...on('left', 'avant', 0.65, 0.5)),
        dim.tag(6, ...on('left', 'avant', 0.8, 0.9)),
      ],
      top: [
        dim.below(P.box('top')[0], P.box('top')[2], 0, { textAt: 0.25 }), // texte hors du repère 8
        dim.right(P.box('top')[1], P.box('top')[3], 0),
        dim.tag(8, ...on('top', 'plage', 0.45, 0.45), 'bottom'),
      ],
    },
  }),
  paint: {
    views: ['front'],
    zones: [
      Z('P1', ['hull'], '#9d978a', '#121212', 'Bordé et intérieur', 'Planking and inside', t('bois gris délavé, plaques de peinture blanc cassé', 'washed-out grey wood, flakes of off-white paint'), t('reste sombre', 'stays dark'), t('fond bois gris, veinage brossé, peinture blanc cassé écaillée en plaques au masque, salissures au pied', 'grey wood base, brushed grain, off-white paint flaking in patches by masking, dirt at the foot'), t('mat', 'matt')),
      Z('P2', ['stripe'], '#2f5e7a', '#33e8ff', 'Liseré du plat-bord', 'Gunwale stripe', t('bleu de marine passé, usé', 'faded navy blue, worn'), t('cyan fluo vif, il dessine la coque', 'bright fluorescent cyan, it draws the hull'), t('bande de 40 sur le plat-bord, peinture fluo UV, usure à l\'éponge', '40 band on the gunwale, fluorescent UV paint, sponge wear'), t('satiné', 'satin')),
      Z('P3', ['break'], '#b89c76', '#0c0b09', 'Cassure et échardes', 'Break and splinters', t('bois clair, fibres à vif', 'pale wood, raw fibres'), t('ne fluoresce pas', 'does not glow'), t('ocre clair, fibres marquées au pinceau sec, arêtes adoucies', 'light ochre, fibres picked out by dry brush, softened edges'), t('mat', 'matt')),
      Z('P4', ['sand'], '#cdb48a', '#0c0b09', 'Plage et congères', 'Beach and drifts', t('sable blond, ombres brunes', 'blond sand, brown shadows'), t('disparaît dans le noir', 'disappears in the dark'), t('vrai sable collé sur résine, glacis ocre dans les creux', 'real sand bonded on resin, ochre glaze in the hollows'), t('mat', 'matt')),
      Z('P5', ['map'], '#d8c294', '#ff3b30', 'Carte', 'Map', t('parchemin taché, bords brûlés, encre brune, croix rouge', 'stained parchment, burnt edges, brown ink, red cross'), t('la croix s\'allume en rouge', 'the cross glows red'), t('impression sur toile marouflée dans la résine, bords brûlés à l\'aérographe, croix en rouge fluo UV', 'print on canvas laid into the resin, edges burnt by airbrush, cross in UV red'), t('mat', 'matt')),
      Z('P6', ['oar', 'keg'], '#8b7a62', '#0f0d0b', 'Rames, tonnelet, lanterne', 'Oars, keg, lantern', t('bois gris délavé comme le canot ; tonnelet et lanterne en bois brun', 'washed-out grey wood like the boat; keg and lantern in brown wood'), t('reste sombre', 'stays dark'), t('comme la coque ; tonnelet teinte chêne, cercles noircis', 'as the hull; keg oak stain, blackened hoops'), t('mat', 'matt')),
      Z('P7', ['rope'], '#8a6a45', '#141210', 'Cordages', 'Ropes', t('chanvre brun clair', 'light brown hemp'), t('reste sombre', 'stays dark'), t('torons moulés, ocre au pistolet, jus brun dans les creux', 'moulded strands, ochre airbrushed, brown wash in the hollows'), t('mat', 'matt')),
      Z('P8', ['star'], '#d9692e', '#ff8a1f', 'Étoiles de mer, conque', 'Starfish, conch', t('orange corail ; conque rose et crème', 'coral orange; pink and cream conch'), t('orange fluo', 'fluorescent orange'), t('orange au pistolet, picots éclaircis ; conque rose pâle, intérieur nacré', 'orange airbrushed, lightened bumps; pale pink conch, pearly inside'), t('satiné', 'satin')),
      Z('P9', ['glass'], '#2e5a3c', '#39ff6a', 'Bouteille', 'Bottle', t('verre vert, message en papier dedans, bouchon liège', 'green glass, paper message inside, cork stopper'), t('vert fluo', 'fluorescent green'), t('résine transparente teintée verte, glacis vert fluo UV', 'transparent resin tinted green, UV green glaze'), t('brillant', 'gloss')),
      Z('P10', ['gold'], '#c9a13b', '#f0ff3a', 'Pièces, dague', 'Coins, dagger', t('or métallisé ; dague acier et laiton', 'metallic gold; steel and brass dagger'), t('jaune fluo', 'fluorescent yellow'), t('or métallisé, glacis jaune fluo UV ; lame argent', 'metallic gold, UV yellow glaze; silver blade'), t('satiné', 'satin')),
    ],
  },
  refs: {
    hero: { src: B + 'chaloupe/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; canot : « Old Rowboat », TooManyDemons, Sketchfab', lic: 'CC BY 4.0 ; sable Poly Haven CC0' },
    more: [
      { src: C + '6/6c/Boat_Wreck_-_Abersoch_Harbour_-_geograph.org.uk_-_3948476.jpg/1920px-Boat_Wreck_-_Abersoch_Harbour_-_geograph.org.uk_-_3948476.jpg', tag: 'R2', cap: t('Abersoch : une vraie épave de canot', 'Abersoch: a real boat wreck'), credit: 'Wikimedia Commons, geograph.org.uk', lic: 'CC BY-SA', fit: 'cover', focus: [0.5, 0.7] },
      { src: C + '3/3d/Small_boat_wreck_in_Nea_Artaki_Euboea_Greece.jpg/1920px-Small_boat_wreck_in_Nea_Artaki_Euboea_Greece.jpg', tag: 'R3', cap: t('Nea Artaki : épave dans l\'eau', 'Nea Artaki: wreck in the water'), credit: 'Wikimedia Commons', lic: 'CC0' },
      { src: C + '6/66/Shipwreck_Shore_%2829510847112%29.jpg/1920px-Shipwreck_Shore_%2829510847112%29.jpg', tag: 'R4', cap: t('Shanghai Disneyland : Shipwreck Shore', 'Shanghai Disneyland: Shipwreck Shore'), credit: 'Wikimedia Commons', lic: 'CC' },
    ],
    take: [
      t('Un vrai canot de bois : bordé, plat-bord, bancs de nage, membrures (modèle « Old Rowboat », CC BY).', 'A real wooden boat: planking, gunwale, thwarts, frames ("Old Rowboat" model, CC BY).'),
      t('La peinture écaillée en plaques, le bois gris dessous (R2).', 'Paint flaking in patches, grey wood beneath (R2).'),
      t('Le bateau couché de travers, enfoncé dans le sol (R2, R4).', 'The boat lying askew, sunk into the ground (R2, R4).'),
    ],
    better: [
      t('Cassé en deux : l\'avant se dresse et montre l\'intérieur, l\'arrière reste couché.', 'Broken in two: the bow rears up and shows the inside, the stern stays down.'),
      t('Bordages arrachés et cassure à vif sculptés d\'un bloc : rien ne se décolle.', 'Torn planks and raw break sculpted as one block: nothing comes loose.'),
      t('Sous UV, le liseré du plat-bord dessine la coque brisée dans le noir ; la croix de la carte, les étoiles de mer et la bouteille s\'allument autour.', 'Under UV the gunwale stripe draws the broken hull in the dark; the cross on the map, the starfish and the bottle glow around it.'),
      t('Les affaires du naufragé racontent l\'histoire à hauteur d\'enfant, et la carte envoie chercher le trésor sur l\'île (12).', 'The castaway\'s things tell the story at child height, and the map sends you to look for the treasure on the island (12).'),
    ],
  },
};
