// Pièce 06, le canon sur affût qui « tire ». Plan tiré de la 3D (tools/blender/scenes/canon.py) :
// canon de marine Poly Haven (CC0) à sa taille réelle, pont de planches (texture Poly Haven), seau et lanterne
// Poly Haven. L'effet : lueur LED dans l'âme, bouffée de brume, détonation. L'ancienne version dessinée : src/structures-2d.
// Garnie le 2026-10-27 des affaires du servant : écouvillon-refouloir, boulets sur leur rond, boutefeu dans sa baille.
const V = require('../view3d');

const P = V.load('canon');
const { dim } = V;
const O = P.overall;
const tube = P.size('tube');
const AXE = P.val('axe');
const pont = P.size('pont');
const roue = P.size('roue');
const at = (name, fx = 0.5, fz = 0.5) => { const b = P.box('front', name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fz]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';

module.exports = {
  id: '06', key: 'canon', size: 'L',
  name: { fr: 'Canon sur affût qui « tire »', en: 'Carriage gun that "fires"' },
  intro: {
    fr: "Un vrai canon de marine sur son affût à quatre roues, posé sur un morceau de pont. Fût de fer patiné, flasques de chêne cerclées de fer, chaîne, anneaux, seau et lanterne à côté. Autour, les affaires du servant : l'écouvillon-refouloir couché le long du bord, quatre boulets sur leur rond de cordage, le boutefeu planté dans sa baille, la mèche allumée. Quand on s'approche, il tire : la bouche s'allume orange, une bouffée de brume sort de l'âme, la détonation part. Sous la lumière noire, la bouche reste allumée et la brume luit.",
    en: 'A real naval gun on its four-truck carriage, set on a piece of deck. Weathered iron barrel, iron-bound oak cheeks, chain, rings, a bucket and a lantern beside it. Around it, the gun crew\'s things: the sponge and rammer lying along the edge, four balls on their rope grommet, the linstock standing in its sand tub, its match lit. When you come close it fires: the muzzle glows orange, a puff of haze leaves the bore, the bang goes off. Under blacklight the muzzle stays lit and the haze glows.',
  },
  overall: O,
  details: [
    t(`Fût de fer, L ${tube.L}, axe à ${AXE} du sol`, `Iron barrel, L ${tube.L}, axis ${AXE} above the floor`),
    t('Flasques de chêne, ferrures, sus-bandes et chaîne', 'Oak cheeks, ironwork, capsquares and chain'),
    t(`4 roues pleines Ø ${roue.H}, essieux et esses de fer`, `4 solid trucks Ø ${roue.H}, iron axletrees and linchpins`),
    t('Coin de mire sous la culasse', 'Quoin under the breech'),
    t(`Socle technique en pont, ${pont.L} × ${pont.W} × ${pont.H}, trappe d'accès vissée`, `Technical deck base, ${pont.L} × ${pont.W} × ${pont.H}, screwed access hatch`),
    t('Seau d\'écouvillon sur le pont', 'Sponge bucket on the deck'),
    t('Lanterne de pont', 'Deck lantern'),
    t('Lueur LED derrière un diffuseur à 150 dans l\'âme, sortie de brume dans l\'âme', 'LED glow behind a diffuser 150 inside the bore, haze outlet inside the bore'),
    t('Écouvillon-refouloir couché le long du bord : hampe de 2 250, écouvillon en peau de mouton Ø 120 à un bout, refouloir de bois cerclé Ø 110 à l\'autre', 'Sponge and rammer lying along the edge: 2,250 staff, sheepskin sponge Ø 120 at one end, iron-hooped wooden rammer Ø 110 at the other'),
    t('Quatre boulets Ø 138 sur un rond de cordage, sous la volée', 'Four Ø 138 balls on a rope grommet, under the chase'),
    t('Boutefeu planté dans sa baille à sable, H 1 020 : tête fourchue de fer, mèche lente roulée autour, allumée aux deux bouts', 'Linstock standing in its sand tub, H 1,020: forked iron head, slow match wound around it, lit at both ends'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Éléments', 'Parts'), v: t('3 : socle, affût, fût ; écouvillon, boulets, baille et boutefeu collés et vissés au socle', '3: base, carriage, barrel; sponge, balls, tub and linstock bonded and screwed to the base') },
    { k: t('Poids visé', 'Target weight'), v: t('165 kg max', '165 kg max') },
    { k: t('Charge', 'Load'), v: t('100 kg appuyés ou assis sur le fût ; 50 kg tirés sur le boutefeu ; seau, baille, boulets, écouvillon et lanterne collés et vissés au socle', '100 kg leaning or sitting on the barrel; 50 kg pulled on the linstock; bucket, tub, balls, sponge and lantern bonded and screwed to the base') },
    { k: t('Fixation', 'Fixing'), v: t('Fût sur âme acier boulonnée à l\'affût, affût boulonné au socle ; socle chevillé dans la dalle, 6 chevilles chimiques M10, têtes cachées ; boutefeu et écouvillon vissés au socle sur tiges acier', 'Barrel on a steel core bolted to the carriage, carriage bolted to the base; base anchored into the slab, 6 M10 chemical anchors, heads hidden; linstock and sponge screwed to the base on steel rods') },
    { k: t('Électricité', 'Electrics'), v: t('TBTS 24 V : LED 20 W, machine à brouillard à l\'eau, haut-parleur 30 W, détecteur de présence, coffret dans le socle ; alimentation hors de la pièce ; option : braises LED au bout de la mèche, qui s\'avivent au tir', '24 V SELV: 20 W LED, water-based haze machine, 30 W loudspeaker, presence sensor, control box in the base; power supply outside the piece; option: LED embers at the match ends, brightening at each shot') },
    { k: t('Effet', 'Effect'), v: t('Un tir de 3 s, 45 s au moins entre deux tirs, son ≤ 85 dB(A) à 1 m', 'One 3 s shot, at least 45 s between shots, sound ≤ 85 dB(A) at 1 m') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque à sa taille réelle. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model at its real size. The factory makes its own production 3D and has it approved before the mould.'),
    t('Âme borgne : le diffuseur en polycarbonate est à 150 de la bouche, rien ne peut entrer plus loin.', 'Blind bore: the polycarbonate diffuser sits 150 from the muzzle, nothing can go further in.'),
    t('La brume ne doit pas déclencher la détection incendie de la salle : débit et emplacement validés avec l\'exploitant.', 'The haze must not trigger the room fire detection: output and position approved with the operator.'),
    t('Trappe à vis inviolables : accès au coffret, à la machine à brume et au haut-parleur.', 'Hatch with tamper-proof screws: access to the control box, the haze machine and the speaker.'),
    t('Rien ne s\'emporte : boulets, écouvillon, baille et boutefeu collés et vissés par en dessous ; la mèche est en résine, ses braises sont froides (peinture ou LED).', 'Nothing can be carried off: balls, sponge, tub and linstock bonded and screwed from below; the match is resin, its embers are cold (paint or LED).'),
    t('Modèles 3D de départ : canon « Cannon 01 », seaux « Wooden Bucket 01 » et « Wooden Bucket 02 », lanterne « Wooden Lantern 01 », planches : Poly Haven, CC0. Écouvillon, boutefeu, mèche et rond de cordage modelés pour la pièce.', 'Starting 3D models: cannon "Cannon 01", buckets "Wooden Bucket 01" and "Wooden Bucket 02", lantern "Wooden Lantern 01", planks: Poly Haven, CC0. Sponge, linstock, match and rope grommet modelled for the piece.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 22, r: 26, t: 14, b: 25 }, left: { l: 8, r: 18, t: 14, b: 25 }, top: { l: 12, r: 18, t: 8, b: 18 } },
    dims: {
      front: [
        dim.below(P.box('front', 'tube')[0], P.box('front', 'tube')[2], 0),
        dim.below(P.box('front')[0], P.box('front')[2], 1),
        dim.left(0, AXE, 0),
        dim.left(0, pont.H, 1),
        dim.right(0, P.box('front')[3], 0),
        dim.tag(1, ...at('tube', 0.35, 0.8)),
        dim.tag(2, ...at('affut', 0.55, 0.85)),
        dim.tag(3, ...at('roue', 0.5, 0.5)),
        dim.tag(5, ...at('pont', 0.2, 0.5), 'bottom'),
        dim.tag(8, P.val('bouche') + 20, AXE),
        dim.tag(9, ...at('ecouvillon', 0.08, 0.5), 'bottom'),
        dim.tag(10, ...at('boulets', 0.5, 0.6)),
        dim.tag(11, ...at('boutefeu', 0.5, 0.85)),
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
      Z('P1', ['iron'], '#3d3a36', '#101014', 'Fût, ferrures, boulets', 'Barrel, ironwork, balls', t('fer patiné, presque noir', 'weathered iron, nearly black'), t('reste sombre', 'stays dark'), t('noir graphite, renforts frottés acier, rouille dans les creux', 'graphite black, reinforces rubbed steel, rust in the recesses'), t('satiné', 'satin')),
      Z('P2', ['wood'], '#8a6a46', '#0c0a08', 'Affût, roues, hampes, baille', 'Carriage, trucks, staffs, tub', t('chêne délavé', 'weathered oak'), t('reste sombre, arêtes à peine claires', 'stays dark, edges barely light'), t('fond chêne, veinage au peigne, patine grise, brossage à sec', 'oak base, combed grain, grey patina, dry-brush'), t('mat', 'matt')),
      Z('P3', ['deck'], '#6e5a44', '#0c0a08', 'Pont', 'Deck', t('planches de pont usées', 'worn deck planks'), t('reste sombre', 'stays dark'), t('planches peintes, joints noirs au brai, usure claire au milieu', 'painted planks, black pitch seams, lighter wear in the middle'), t('mat antidérapant', 'matt non-slip')),
      Z('P4', ['muzzle'], '#c25a1c', '#ff8a2a', 'Bouche allumée', 'Lit muzzle', t('orange braise (LED)', 'ember orange (LED)'), t('orange vif', 'bright orange'), t('diffuseur polycarbonate opale, LED 24 V ambre', 'opal polycarbonate diffuser, amber 24 V LED'), t('sans objet', 'n/a')),
      Z('P5', ['brass'], '#b08a3e', '#ffcc33', 'Lanterne', 'Lantern', t('laiton', 'brass'), t('or chaud', 'warm gold'), t('laiton métallisé, verre fumé', 'metallic brass, smoked glass'), t('satiné', 'satin')),
      Z('P6', ['fleece'], '#3a2b1e', '#0c0a08', 'Écouvillon', 'Sponge', t('peau de mouton brun foncé', 'dark brown sheepskin'), t('reste sombre', 'stays dark'), t('résine texturée au pinceau en touffes, brun foncé, pointes éclaircies', 'resin textured in tufts with a brush, dark brown, lightened tips'), t('mat', 'matt')),
      Z('P7', ['rope'], '#8a6a44', '#ff8a1f', 'Mèche et rond de cordage', 'Match and rope grommet', t('chanvre', 'hemp'), t('orange doux', 'soft orange'), t('orange fluo UV dilué, creux au brun', 'diluted UV orange, hollows in brown'), t('mat', 'matt')),
      Z('P8', ['ember'], '#e0521a', '#ff6a1a', 'Braises de la mèche', 'Match embers', t('braise orange', 'ember orange'), t('orange vif', 'bright orange'), t('orange fluo UV, ou LED ambre 24 V en option', 'UV orange, or amber 24 V LED as an option'), t('satiné', 'satin')),
      Z('P9', ['sand'], '#b89a6a', '#0c0a08', 'Sable de la baille', 'Tub sand', t('sable sec', 'dry sand'), t('reste sombre', 'stays dark'), t('sable collé à la résine, ton ocre clair', 'sand bonded in resin, light ochre tone'), t('mat', 'matt')),
      Z('P10', ['hoops'], '#2b2f32', '#0a0a0c', 'Cerclages des seaux', 'Bucket hoops', t('fer noirci', 'blackened iron'), t('ne fluoresce pas', 'no fluorescence'), t('noir fer satiné, rouille légère aux rivets', 'satin iron black, light rust at the rivets'), t('satiné', 'satin')),
    ],
  },
  refs: {
    hero: { src: B + 'canon/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D', 'Target: the piece rendered in 3D'), credit: 'Fun Galaxy Factory, Blender', lic: 'canon Poly Haven CC0' },
    more: [
      { src: B + 'canon-tir/hero.png', tag: 'R2', cap: t('Le tir : lueur dans l\'âme et bouffée de brume', 'The shot: glow in the bore and a puff of haze'), credit: 'Fun Galaxy Factory, Blender', lic: 'simulation de fumée' },
      { src: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/2/22/Treasure_Cove_Cannon.jpg/1920px-Treasure_Cove_Cannon.jpg', tag: 'R3', cap: t('Shanghai Disneyland, Treasure Cove : le niveau visé', 'Shanghai Disneyland, Treasure Cove: the level we aim at'), credit: 'Wikimedia Commons', lic: 'CC' },
      { src: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/11/Canon_de_12_livres_-_20150802_14h13_%2810704%29.jpg/1920px-Canon_de_12_livres_-_20150802_14h13_%2810704%29.jpg', tag: 'R4', cap: t('Disneyland Paris : canon de 12 sur son affût', 'Disneyland Paris: 12-pounder on its carriage'), credit: 'Wikimedia Commons', lic: 'CC' },
    ],
    take: [
      t('Un canon de marine juste : fût à renforts, affût à flasques et quatre roues pleines (modèle Poly Haven, CC0).', 'A correct naval gun: reinforced barrel, cheeked carriage and four solid trucks (Poly Haven model, CC0).'),
      t('Les accessoires du servant autour : seau, lanterne, chaîne.', 'The gun crew props around it: bucket, lantern, chain.'),
    ],
    better: [
      t('Il tire : lueur orange dans l\'âme, bouffée de brume, détonation, au passage des joueurs.', 'It fires: orange glow in the bore, a puff of haze, a bang, as players walk by.'),
      t('Sous UV, la bouche reste allumée et la brume luit dans le noir.', 'Under UV the muzzle stays lit and the haze glows in the dark.'),
      t('Les affaires du servant autour du canon : écouvillon-refouloir, boulets sur leur rond, boutefeu mèche allumée.', 'The gun crew\'s things around the gun: sponge and rammer, balls on their grommet, linstock with its match lit.'),
    ],
  },
};
