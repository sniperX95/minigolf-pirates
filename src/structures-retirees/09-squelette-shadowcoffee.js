// Pièce 09, le capitaine squelette. Plan tiré de la 3D (tools/blender/scenes/squelette.py) : le capitaine
// « Skeleton Pirate The Captin » de ShadowCoffee (Sketchfab, CC BY 4.0), reposé assis sur une caisse de bord,
// les deux pieds à plat sur le pont, le sabre planté à côté de lui ; os repeints en os vieillis.
const V = require('../view3d');

const P = V.load('squelette');
const { dim } = V;
const O = P.overall;
const pont = P.size('pont');
const caisse = P.size('caisse');
const CRANE = P.val('crane');
const ASSISE = P.val('assise');
const fC = P.box('front', 'caisse');
const at = (name, fx = 0.5, fz = 0.5, key = 'front') => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fz]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const NW = 'https://natureworks.com.au/wp-content/uploads/';

module.exports = {
  id: '09', key: 'squelette', size: 'M',
  name: { fr: 'Capitaine squelette', en: 'Skeleton captain' },
  intro: {
    fr: "Un capitaine pirate réduit à ses os, assis sur sa caisse de bord, les mains sur les genoux, le sabre planté dans le pont à côté de lui : tricorne, manteau noir à galons d'or et épaulettes, culotte déchirée d'où sortent les tibias. Il est à taille d'homme assis, crâne à 1,4 m, et la caisse laisse une place libre à sa gauche : un enfant s'assoit à côté de lui pour la photo. Sous la lumière noire, les os s'allument en blanc, les galons en or, le manteau disparaît.",
    en: 'A pirate captain reduced to his bones, sitting on his sea chest, hands on his knees, his cutlass planted in the deck beside him: tricorn, black coat with gold braid and epaulettes, torn breeches with the shins showing through. He is man-size seated, skull at 1.4 m, and the chest leaves a free seat on his left: a child sits next to him for the photo. Under blacklight the bones glow white, the braid gold, the coat disappears.',
  },
  overall: O,
  details: [
    t(`Squelette d'homme aux proportions vraies, assis, crâne à ${CRANE} du sol`, `Man's skeleton with true proportions, seated, skull ${CRANE} above the floor`),
    t('Tricorne noir à galon d\'or', 'Black tricorn with gold braid'),
    t('Manteau noir à galons d\'or et épaulettes, ouvert sur la cage thoracique', 'Black coat with gold braid and epaulettes, open on the rib cage'),
    t('Mains posées sur les genoux, collées aux cuisses', 'Hands resting on the knees, bonded to the thighs'),
    t('Culotte noire déchirée, tibias et pieds osseux à plat sur le pont', 'Torn black breeches, bony shins and feet flat on the deck'),
    t(`Caisse de bord ${caisse.L} × ${caisse.W} × ${caisse.H}, coins de laiton, poignées de corde ; assise à ${ASSISE}`, `Sea chest ${caisse.L} × ${caisse.W} × ${caisse.H}, brass corners, rope handles; seat at ${ASSISE}`),
    t('Sabre de 850, planté dans le pont au bout de la caisse, lame émoussée', '850 cutlass, planted in the deck at the end of the chest, blunt blade'),
    t(`Fragment de pont ${pont.L} × ${pont.W} × ${pont.H}, bordages cloués, joints au brai`, `Deck fragment ${pont.L} × ${pont.W} × ${pont.H}, nailed planks, pitch seams`),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Éléments', 'Parts'), v: t('3 : capitaine d\'un bloc ; caisse ; pont avec le sabre scellé', '3: captain in one block; chest; deck with the cutlass sealed in') },
    { k: t('Poids visé', 'Target weight'), v: t('90 kg max', '90 kg max') },
    { k: t('Charge', 'Load'), v: t('Un adulte de 100 kg assis sur la caisse à côté du capitaine ; 100 kg appuyés sur ses épaules ou son crâne ; 50 kg tirés sur le sabre', 'A 100 kg adult sitting on the chest next to the captain; 100 kg leaning on his shoulders or skull; 50 kg pulled on the cutlass') },
    { k: t('Fixation', 'Fixing'), v: t('Âme acier du bassin au pont à travers la caisse ; caisse boulonnée au pont ; lame du sabre en acier plein scellée 150 dans le pont ; pont chevillé dans la dalle, 6 chevilles chimiques M10', 'Steel core from the pelvis to the deck through the chest; chest bolted to the deck; cutlass blade in solid steel sealed 150 into the deck; deck anchored into the slab, 6 M10 chemical anchors') },
    { k: t('Électricité', 'Electrics'), v: t('Aucune ; option : 2 LED rouges dans les orbites, 24 V', 'None; option: 2 red LEDs in the eye sockets, 24 V') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèle 3D de départ : « Skeleton Pirate “The Captin” », ShadowCoffee (Sketchfab), CC BY 4.0. Adapté : reposé assis, mis à taille d\'homme, os repeints en os vieillis. Caisse : « Wooden Crate 02 », Poly Haven, CC0.', 'Starting 3D model: "Skeleton Pirate “The Captin”", ShadowCoffee (Sketchfab), CC BY 4.0. Adapted: re-posed seated, scaled to man size, bones repainted as aged bone. Chest: "Wooden Crate 02", Poly Haven, CC0.'),
    t('Les os, les habits et les mains sont une seule pièce : aucun doigt, aucune côte ni aucun os démontable.', 'Bones, clothes and hands are one piece: no finger, rib or bone can come off.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 22, r: 14, t: 10, b: 22 }, left: { l: 8, r: 14, t: 10, b: 14 }, top: { l: 8, r: 14, t: 8, b: 14 } },
    dims: {
      front: [
        dim.below(fC[0], fC[2], 0),
        dim.below(P.box('front')[0], P.box('front')[2], 1),
        dim.left(0, ASSISE, 0),
        dim.left(0, CRANE, 1),
        dim.tag(1, ...at('capitaine', 0.5, 0.66)),
        dim.tag(2, ...at('capitaine', 0.5, 0.96)),
        dim.tag(6, ...at('caisse', 0.8, 0.5)),
        dim.tag(7, ...at('sabre', 0.5, 0.6)),
        dim.tag(8, ...at('pont', 0.9, 0.5), 'bottom'),
      ],
      left: [
        dim.below(P.box('left')[0], P.box('left')[2], 0),
        dim.right(0, P.box('left')[3], 0),
        dim.tag(3, ...at('capitaine', 0.5, 0.7, 'left')),
        dim.tag(5, ...at('capitaine', 0.3, 0.12, 'left'), 'bottom'),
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
      Z('P1', ['bone'], '#d9ccb0', '#f2f4ff', 'Os', 'Bones', t('os vieilli, ivoire', 'aged bone, ivory'), t('blanc lumineux', 'bright white'), t('blanc azuré UV sur sous-couche blanche, lavis brun dans les jointures et les creux', 'UV optical white over a white base coat, brown wash in the joints and hollows'), t('satiné', 'satin')),
      Z('P2', ['coat'], '#1d1c1f', '#060607', 'Manteau, tricorne, culotte', 'Coat, tricorn, breeches', t('noir usé', 'worn black'), t('disparaît dans le noir', 'disappears in the dark'), t('noir mat, plis éclaircis au gris, bords effilochés', 'matt black, folds lightened in grey, frayed edges'), t('mat', 'matt')),
      Z('P3', ['gold'], '#b8902e', '#ffd84a', 'Galons, épaulettes, boucle', 'Braid, epaulettes, buckle', t('or patiné', 'weathered gold'), t('or chaud', 'warm gold'), t('or métallisé, glacis jaune fluo UV transparent', 'metallic gold, transparent UV yellow glaze'), t('satiné', 'satin')),
      Z('P4', ['blade'], '#8c8f93', '#0b0b0c', 'Lame du sabre', 'Cutlass blade', t('acier piqué', 'pitted steel'), t('ne fluoresce pas', 'no fluorescence'), t('gris acier, rouille légère au talon', 'steel grey, light rust at the heel'), t('satiné', 'satin')),
      Z('P5', ['crate'], '#8a5a36', '#0d0b09', 'Caisse de bord', 'Sea chest', t('chêne miel patiné', 'weathered honey oak'), t('ne fluoresce pas', 'no fluorescence'), t('teinte chêne, arêtes usées au clair, poignées de corde naturelle', 'oak stain, edges worn lighter, natural rope handles'), t('satiné', 'satin')),
      Z('P6', ['brass'], '#a8823c', '#ffd84a', 'Coins de laiton de la caisse', 'Brass corners of the chest', t('laiton vieilli', 'aged brass'), t('or chaud', 'warm gold'), t('laiton métallisé, patine brune dans les creux', 'metallic brass, brown patina in the hollows'), t('satiné', 'satin')),
      Z('P7', ['deck', 'pitch'], '#6e6558', '#100e0c', 'Pont', 'Deck', t('bordé gris vieilli RAL 7006, coutures au brai', 'aged grey planking RAL 7006, pitch seams'), t('ne fluoresce pas', 'no fluorescence'), t('lavis gris clair dans le fil, brai noir brillant', 'light grey wash in the grain, glossy black pitch'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'squelette/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; capitaine : ShadowCoffee, Sketchfab', lic: 'CC BY 4.0' },
    more: [
      { src: NW + '2024/12/Pirate-forever-skeleton-sitting-on-barrel-with-beer-C-360-Side-view-V3.jpg', tag: 'R2', cap: t('Natureworks : squelette pirate assis, le niveau visé', 'Natureworks: seated pirate skeleton, the level we aim at'), credit: 'natureworks.com.au', lic: 'catalogue fabricant' },
      { src: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/6/66/Treasure_Skeleton_%28Tokyo_Disneyland%29.jpg/1920px-Treasure_Skeleton_%28Tokyo_Disneyland%29.jpg', tag: 'R3', cap: t('Tokyo Disneyland : le squelette au trésor', 'Tokyo Disneyland: the treasure skeleton'), credit: 'Wikimedia Commons', lic: 'CC' },
      { src: NW + '2023/12/Pirate-Skeleton-Statue-Y.FJ_-scaled.jpg', tag: 'R4', cap: t('Natureworks : squelette pirate habillé', 'Natureworks: dressed pirate skeleton'), credit: 'natureworks.com.au', lic: 'catalogue fabricant' },
    ],
    take: [
      t('Un capitaine squelette qui se lit en une seconde : tricorne, manteau galonné, sabre (modèle de ShadowCoffee, CC BY).', 'A skeleton captain that reads in one second: tricorn, braided coat, cutlass (ShadowCoffee model, CC BY).'),
      t('Assis, comme le squelette de Natureworks (R2) : tout le poids porte sur la caisse.', 'Seated, like the Natureworks skeleton (R2): all the weight bears on the chest.'),
    ],
    better: [
      t('Une place libre sur la caisse : la pièce devient le coin photo du parcours.', 'A free seat on the chest: the piece becomes the photo spot of the course.'),
      t('Rien en équilibre, aucun membre libre : on peut s\'appuyer partout.', 'Nothing balanced, no free limb: you can lean on it anywhere.'),
    ],
  },
};
