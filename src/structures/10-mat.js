// Pièce 10, le mât brisé et le pavillon. Plan tiré de la 3D (tools/blender/scenes/mat.py) : tronc mort scanné
// Poly Haven (CC0) dressé en tronçon de mât, bout éclaté en haut, planté dans un pont ; pavillon noir « Pirate Flag
// animated » de SusanKing (Sketchfab, CC BY 4.0) sur sa hampe ligaturée ; poulie scannée (Portland Museum, CC BY 4.0).
// Garnie le 2026-10-27 de ce qui est tombé avec le mât : vergue cassée et voile déchirée, glène, hache plantée.
const V = require('../view3d');

const P = V.load('mat');
const { dim } = V;
const O = P.overall;
const pont = P.size('pont');
const drap = P.size('drapeau');
const HAUT = P.val('haut_mat');
const mat = P.size('mat');
const at = (name, fx = 0.5, fz = 0.5, key = 'front') => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fz]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';

module.exports = {
  id: '10', key: 'mat', size: 'L',
  name: { fr: 'Mât brisé et pavillon noir', en: 'Broken mast and black flag' },
  intro: {
    fr: "Le tronçon d'un mât cassé net, le bois éclaté au bout, encore planté dans un morceau de pont : deux cercles de fer, une poulie qui pend à son cordage, et le pavillon noir à tête de mort et sabres croisés, figé dans le vent sur sa hampe ligaturée au mât. Au pied, ce qui est tombé avec lui : un bout de vergue cassé et sa voile déchirée retombée sur le pont, le cordage de la poulie lové en glène, et la hache d'abordage encore plantée dans le mât. Il se pose au bord d'une piste ou derrière un trou. Sous la lumière noire, la tête de mort et les sabres s'allument en blanc, la voile en blanc pâle, le mât disparaît dans le noir.",
    en: 'The stump of a mast snapped clean off, the wood splintered at the end, still standing in a piece of deck: two iron hoops, a block hanging from its rope, and the black flag with skull and crossed cutlasses, frozen in the wind on its staff lashed to the mast. At its foot, what fell with it: a broken piece of yard and its torn sail fallen over the deck, the block rope coiled down, and the boarding axe still stuck in the mast. It stands beside a lane or behind a hole. Under blacklight the skull and cutlasses glow white, the sail pale white, and the mast disappears into the dark.',
  },
  overall: O,
  details: [
    t(`Tronçon de mât, Ø ${mat.L} au pied, haut ${HAUT}, bout éclaté (scan d'un vrai tronc mort)`, `Mast stump, Ø ${mat.L} at the foot, top ${HAUT}, splintered end (scan of a real dead trunk)`),
    t('2 cercles de fer 50 × 10', '2 iron hoops 50 × 10'),
    t(`Pavillon noir ${drap.L} × ${drap.H}, tête de mort et sabres croisés, figé dans le vent`, `Black flag ${drap.L} × ${drap.H}, skull and crossed cutlasses, frozen in the wind`),
    t('Hampe et pomme de laiton, ligaturée au mât par 3 ligatures de chanvre', 'Staff with a brass ball, lashed to the mast with 3 hemp lashings'),
    t('Poulie simple (scan d\'une vraie poulie de musée), pendue au cercle haut', 'Single block (scan of a real museum block), hanging from the upper hoop'),
    t('Cordage Ø 24 de la poulie jusqu\'au pont, collé sur le pont', 'Ø 24 rope from the block down to the deck, glued to the deck'),
    t('Étambrai : collier de chêne autour du pied du mât', 'Mast partner: oak collar around the mast foot'),
    t(`Fragment de pont ${pont.L} × ${pont.W} × ${pont.H}, bordages cloués, joints au brai`, `Deck fragment ${pont.L} × ${pont.W} × ${pont.H}, nailed planks, pitch seams`),
    t('Bout de vergue cassé couché sur le pont, L 950, Ø 110 au bout éclaté, Ø 84 au bout de vergue cerclé de fer', 'Broken piece of yard lying on the deck, L 950, Ø 110 at the splintered end, Ø 84 at the iron-hooped yardarm'),
    t('Voile déchirée 780 × 580 amarrée à la vergue par 6 rabans, retombée sur le pont et par-dessus son bord, trouée', 'Torn sail 780 × 580 tied to the yard with 6 robands, fallen over the deck and over its edge, holed'),
    t('Le cordage de la poulie finit en glène sur le pont : 3 tours à plat, Ø 220', 'The block rope ends coiled down on the deck: 3 flat turns, Ø 220'),
    t('Hache d\'abordage plantée dans le mât, tête à 800 du sol, manche de 700 qui pend', 'Boarding axe stuck in the mast, head 800 above the floor, 700 handle hanging down'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Éléments', 'Parts'), v: t('4 : mât et pont, vergue, voile et glène moulées avec ; pavillon et hampe ; poulie et cordage ; hache', '4: mast and deck, with yard, sail and coil moulded on; flag and staff; block and rope; axe') },
    { k: t('Poids visé', 'Target weight'), v: t('85 kg max', '85 kg max') },
    { k: t('Charge', 'Load'), v: t('100 kg suspendus au cordage ; un enfant de 50 kg suspendu au manche de la hache ; voile sur contre-forme pleine, vergue pleine : 100 kg debout dessus ; pas d\'escalade', '100 kg hanging from the rope; a 50 kg child hanging from the axe handle; sail on a solid backing form, solid yard: 100 kg standing on them; no climbing') },
    { k: t('Fixation', 'Fixing'), v: t('Âme acier du mât sur platine sous le pont, 6 chevilles M10 ; vergue, voile et glène moulées avec le pont ; hache sur une tige acier Ø 16 soudée à l\'âme du mât', 'Steel core of the mast on a plate under the deck, 6 M10 anchors; yard, sail and coil moulded with the deck; axe on a Ø 16 steel rod welded to the mast core') },
    { k: t('Électricité', 'Electrics'), v: t('Aucune ; option : ventilateur 24 V caché qui fait vibrer le pavillon', 'None; option: hidden 24 V fan that makes the flag flutter') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèles 3D de départ : « Dead Tree Trunk », Poly Haven, CC0 ; « Pirate Flag animated », SusanKing (Sketchfab), CC BY 4.0, figé à une image de son animation ; « Medium Pulley Block EOA:2022.24 », Portland Museum (Sketchfab), CC BY 4.0 ; hache « Wooden Axe 02 », Poly Haven, CC0. Vergue, voile (drapée par simulation de tissu) et glène modelées pour la pièce.', 'Starting 3D models: "Dead Tree Trunk", Poly Haven, CC0; "Pirate Flag animated", SusanKing (Sketchfab), CC BY 4.0, frozen at one frame of its animation; "Medium Pulley Block EOA:2022.24", Portland Museum (Sketchfab), CC BY 4.0; axe "Wooden Axe 02", Poly Haven, CC0. Yard, sail (draped by cloth simulation) and coil modelled for the piece.'),
    t('Pavillon en résine ou tôle sculptée, pas en tissu : rien ne se déchire ni ne s\'arrache.', 'Flag in resin or sculpted sheet metal, not fabric: nothing tears or comes off.'),
    t('Le bout éclaté du mât est hors de portée (au-dessus de 2 m) et ses échardes sont arrondies R 5 au moins.', 'The splintered mast end is out of reach (above 2 m) and its splinters are rounded R 5 at least.'),
    t('Les échardes de la vergue, les bords de la voile et le tranchant de la hache sont à portée de main : pleins, arrondis R 8 au moins, rien de coupant.', 'The yard splinters, the sail edges and the axe blade are within reach: solid, rounded R 8 at least, nothing sharp.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 22, r: 24, t: 19, b: 25 }, left: { l: 10, r: 20, t: 14, b: 25 }, top: { l: 12, r: 20, t: 8, b: 18 } },
    dims: {
      front: [
        dim.below(P.box('front', 'pont')[0], P.box('front', 'pont')[2], 0),
        dim.below(P.box('front')[0], P.box('front')[2], 1),
        dim.above(P.box('front', 'drapeau')[0], P.box('front', 'drapeau')[2], 1),
        dim.left(0, HAUT, 0),
        dim.right(0, P.box('front', 'hampe')[3], 0),
        dim.tag(1, ...at('mat', 0.4, 0.55)),
        dim.tag(3, ...at('drapeau', 0.6, 0.55)),
        dim.tag(5, ...at('poulie', 0.5, 0.5)),
        dim.tag(6, ...at('cordages', 0.3, 0.2), 'bottom'),
        dim.tag(7, ...at('etambrai', 0.7, 0.5), 'bottom'),
        dim.tag(8, ...at('pont', 0.9, 0.5), 'bottom'),
        dim.tag(9, ...at('vergue', 0.3, 0.5), 'bottom'),
        dim.tag(10, ...at('voile', 0.6, 0.6), 'bottom'),
        dim.tag(11, ...at('cordages', 0.6, 0.01), 'bottom'),
        dim.tag(12, ...at('hache', 0.5, 0.6)),
      ],
      left: [
        dim.below(P.box('left')[0], P.box('left')[2], 0),
        dim.tag(2, ...at('cercles', 0.5, 0.9, 'left')),
        dim.tag(4, ...at('ligatures', 0.5, 0.55, 'left')),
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
      Z('P1', ['mast'], '#6d655b', '#0b0a09', 'Mât et vergue', 'Mast and yard', t('bois délavé gris, resté à la mer ; la vergue un ton plus chaud', 'grey bleached wood, long at sea; the yard a shade warmer'), t('disparaît dans le noir', 'disappears in the dark'), t('glacis gris brun dans les fentes, bout éclaté plus clair, brossage à sec', 'grey-brown glaze in the splits, lighter splintered end, dry-brush'), t('mat', 'matt')),
      Z('P2', ['flag'], '#1a1a1c', '#050506', 'Pavillon', 'Flag', t('noir passé', 'faded black'), t('reste noir', 'stays black'), t('noir mat, plis éclaircis au gris', 'matt black, folds lightened in grey'), t('mat', 'matt')),
      Z('P3', ['skull'], '#ece8dc', '#f5f7ff', 'Tête de mort et sabres', 'Skull and cutlasses', t('blanc cassé', 'off-white'), t('blanc lumineux', 'bright white'), t('blanc azuré UV sur sous-couche blanche, bords usés', 'UV optical white over a white base coat, worn edges'), t('mat', 'matt')),
      Z('P4', ['iron'], '#2b2f32', '#0a0a0c', 'Cercles et clous', 'Hoops and nails', t('fer, gris noir RAL 7021', 'iron, RAL 7021 black grey'), t('ne fluoresce pas', 'no fluorescence'), t('rouille brossée', 'brushed rust'), t('satiné', 'satin')),
      Z('P5', ['rope'], '#8a6a44', '#ff8a1f', 'Ligatures, cordage, glène, rabans', 'Lashings, rope, coil, robands', t('chanvre goudronné', 'tarred hemp'), t('orange doux', 'soft orange'), t('orange fluo UV dilué, creux au brun', 'diluted UV orange, hollows in brown'), t('mat', 'matt')),
      Z('P6', ['brass'], '#b48f3e', '#e4f53a', 'Hampe et pomme', 'Staff and ball', t('laiton terni', 'tarnished brass'), t('jaune vif', 'bright yellow'), t('laiton métallisé, glacis jaune fluo UV', 'metallic brass, UV yellow glaze'), t('satiné', 'satin')),
      Z('P7', ['deck', 'pitch'], '#6e6558', '#100e0c', 'Pont et étambrai', 'Deck and partner', t('bordé gris vieilli RAL 7006, coutures au brai', 'aged grey planking RAL 7006, pitch seams'), t('ne fluoresce pas', 'no fluorescence'), t('lavis gris clair dans le fil, brai noir brillant', 'light grey wash in the grain, glossy black pitch'), t('mat', 'matt')),
      Z('P8', ['sail'], '#c9bb98', '#eef0fa', 'Voile', 'Sail', t('toile écrue tachée, bords effilochés', 'stained raw canvas, frayed edges'), t('blanc pâle', 'pale white'), t('stratifié sur contre-forme, ton écru au pistolet, taches au jus brun ; glacis blanc UV dilué', 'laminate on a backing form, raw-canvas tone airbrushed, brown-wash stains; diluted UV white glaze'), t('mat', 'matt')),
      Z('P9', ['handle'], '#8a6440', '#100c08', 'Manche de hache', 'Axe handle', t('bois brun huilé, poli par les mains', 'oiled brown wood, polished by hands'), t('reste sombre', 'stays dark'), t('teinte noyer, usure plus claire au milieu du manche', 'walnut stain, lighter wear in the middle of the handle'), t('satiné', 'satin')),
      Z('P10', ['axe'], '#33373a', '#0a0a0c', 'Fer de hache', 'Axe head', t('acier noirci, tranchant éclairci', 'blackened steel, lightened edge'), t('ne fluoresce pas', 'no fluorescence'), t('noir acier métallisé, tranchant brossé à l\'argent, arrondi R 8', 'metallic steel black, edge dry-brushed silver, rounded R 8'), t('satiné', 'satin')),
    ],
  },
  refs: {
    hero: { src: B + 'mat/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; pavillon : SusanKing, poulie : Portland Museum, Sketchfab', lic: 'CC BY 4.0 ; tronc et hache Poly Haven CC0' },
    more: [
      { src: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/8/85/SHDL_Treasure_Cove_Shipwreck.jpg/1920px-SHDL_Treasure_Cove_Shipwreck.jpg', tag: 'R2', cap: t('Shanghai Disneyland : mât et voiles déchirées', 'Shanghai Disneyland: mast and torn sails'), credit: 'Wikimedia Commons', lic: 'CC' },
      { src: 'https://live.staticflickr.com/6051/6223418884_939cb3b1df_b.jpg', tag: 'R3', cap: t('Pavillon noir sur un vrai mât', 'Black flag on a real mast'), credit: 'Flickr, netfalls', lic: 'référence de niveau' },
      { src: 'https://www.eventprophire.com/wp-content/uploads/2024/11/SN14550-_Pirate-Galleon-with-Pirate-Sail_event_prop_hire_EPH_Creative_413-_optimised.jpg', tag: 'R4', cap: t('EPH Creative : voile sombre et pavillon', 'EPH Creative: dark sail and flag'), credit: 'eventprophire.com', lic: 'catalogue fabricant' },
    ],
    take: [
      t('Le mât cassé net, le bois éclaté au bout : un vrai tronc mort scanné (Poly Haven, CC0).', 'The mast snapped clean off, splintered at the end: a real scanned dead trunk (Poly Haven, CC0).'),
      t('Le pavillon noir figé dans le vent (R3) et la poulie qui pend du mât (R2).', 'The black flag frozen in the wind (R3) and the block hanging from the mast (R2).'),
      t('Les cercles de fer et les ligatures qui disent « mât », pas « tronc ».', 'The iron hoops and lashings that say "mast", not "trunk".'),
    ],
    better: [
      t('Un tronçon planté dans son bout de pont : il se pose seul, au bord d\'une piste.', 'A stump set in its piece of deck: it stands on its own beside a lane.'),
      t('Pavillon en résine ou tôle sculptée, pas en tissu : rien ne se déchire ni ne s\'arrache.', 'Flag in resin or sculpted sheet metal, not fabric: nothing tears or comes off.'),
      t('Sous UV, la tête de mort du pavillon s\'allume en blanc, la voile déchirée en blanc pâle, et le mât disparaît.', 'Under UV the flag skull glows white, the torn sail pale white, and the mast disappears.'),
      t('Ce qui est tombé avec le mât raconte le combat : la vergue cassée, sa voile déchirée (R2), la hache encore plantée.', 'What fell with the mast tells the fight: the broken yard, its torn sail (R2), the axe still stuck in.'),
    ],
  },
};
