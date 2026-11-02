// Pièce 04, le pierrier. Plan tiré de la 3D (tools/blender/scenes/pierrier.py) : fût de bronze rouge scanné
// par les Musées virtuels de Petite-Pologne (Sketchfab, CC0), mis à 1100, sur son chandelier de fer forgé planté
// dans un poteau de bastingage, sur un fragment de pont. L'ancienne version dessinée : src/structures-2d.
const V = require('../view3d');

const P = V.load('pierrier');
const { dim } = V;
const O = P.overall;
const fut = P.size('canon');
const AXE = P.val('axe');
const tour = P.size('tourillons');
const queue = P.size('queue');
const pont = P.size('pont');
const poteau = P.size('poteau');
const at = (name, fx = 0.5, fz = 0.5, key = 'front') => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fz]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const C = 'https://thumb.wikimedia.org/wikipedia/commons/thumb/';

module.exports = {
  id: '04', key: 'pierrier', size: 'S',
  name: { fr: 'Canon sur pivot (pierrier)', en: 'Swivel gun' },
  intro: {
    fr: "Un vrai fût de bronze, scanné sur une pièce de musée, posé par ses tourillons dans un chandelier de fer forgé, planté dans un poteau de bastingage. On le saisit par la queue et il pivote de 40° de chaque côté : les enfants visent la piste. Sous la lumière noire, le bronze reste sombre et ses moulures patinées de vert-de-gris se dessinent en vert.",
    en: 'A real bronze barrel, scanned from a museum piece, resting by its trunnions in a forged-iron yoke set in a rail post. You grab it by the tiller and it swivels 40° each way: children aim down the lane. Under blacklight the bronze stays dark and its verdigris mouldings draw themselves in green.',
  },
  overall: O,
  details: [
    t(`Fût de bronze, L ${fut.L}, scan d'une pièce réelle : moulures, anses et bouche d'origine`, `Bronze barrel, L ${fut.L}, scan of a real piece: original mouldings, handles and muzzle`),
    t(`Tourillons Ø ${tour.H}, à ${AXE} du sol, dans les yeux du chandelier`, `Trunnions Ø ${tour.H}, ${AXE} above the floor, in the yoke eyes`),
    t('Chandelier de fer forgé : 2 yeux, fourche en fer plat 42 × 22, broche Ø 48', 'Forged-iron yoke: 2 eyes, fork in 42 × 22 flat bar, Ø 48 pin'),
    t('Plateau tournant Ø 160 sur bague de friction', 'Ø 160 turntable on a friction ring'),
    t(`Queue de fer Ø 28, L ${queue.L}, pommeau Ø 48`, `Iron tiller Ø 28, L ${queue.L}, Ø 48 knob`),
    t('Poignée gainée de ligne goudronnée, 26 tours', 'Grip served with tarred line, 26 turns'),
    t('Frette de fer 60 × 6 en tête de poteau, 8 boulons à tête carrée', '60 × 6 iron band at the post head, 8 square-head bolts'),
    t(`Poteau de bastingage ${poteau.L} × ${poteau.W}, chanfreins 18, chêne grisé`, `Rail post ${poteau.L} × ${poteau.W}, 18 chamfers, greyed oak`),
    t(`Fragment de pont ${pont.L} × ${pont.W} × ${pont.H}, 4 bordages cloués, joints au brai`, `Deck fragment ${pont.L} × ${pont.W} × ${pont.H}, 4 nailed planks, pitch seams`),
    t('4 boulets d\'une livre Ø 50, collés sur le pont', '4 one-pound shot Ø 50, glued to the deck'),
    t('Seau d\'écouvillon : pièce à part, voir le rendu', 'Sponge bucket: separate item, see the render'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Éléments', 'Parts'), v: t('2 : socle et poteau ; fût et chandelier', '2: base and post; barrel and yoke') },
    { k: t('Mouvement', 'Movement'), v: t('Pivot vertical ±40°, freiné, butées ; élévation fixe', 'Vertical pivot ±40°, braked, end stops; fixed elevation') },
    { k: t('Poids visé', 'Target weight'), v: t('50 kg max', '50 kg max') },
    { k: t('Charge', 'Load'), v: t('80 kg suspendus à la queue ; pas d\'escalade', '80 kg hanging from the tiller; no climbing') },
    { k: t('Fixation', 'Fixing'), v: t('4 vis dans le sol par le pont, têtes noyées sous bouchons', '4 floor screws through the deck, heads sunk under plugs') },
    { k: t('Électricité', 'Electrics'), v: t('Aucune', 'None') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèle 3D de départ : « Barrel of red bronze cannon », Musées virtuels de Petite-Pologne (Sketchfab), CC0. Mis à l\'échelle et monté sur un chandelier.', 'Starting 3D model: "Barrel of red bronze cannon", Virtual Museums of Małopolska (Sketchfab), CC0. Scaled and mounted on a yoke.'),
    t('Entre plateau tournant et poteau : jeu de 4 mm au plus, aucun interstice de 8 à 25 mm où un doigt entre.', 'Between turntable and post: 4 mm play at most, no 8 to 25 mm gap a finger could enter.'),
    t('Âme borgne de 300, fond arrondi, peinte noir mat : rien ne doit pouvoir être glissé dans la bouche et y rester.', 'Blind bore 300 deep, rounded bottom, matt black: nothing may be pushed into the muzzle and stay there.'),
    t('Pivot : broche Ø 50 dans une douille acier, plateau Ø 160 sur bague de friction réglable. Le canon tourne sous la main et ne part pas seul.', 'Pivot: Ø 50 pin in a steel bush, Ø 160 turntable on an adjustable friction ring. The gun turns under the hand and never swings on its own.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 24, r: 26, t: 14, b: 25 }, left: { l: 10, r: 20, t: 14, b: 25 }, top: { l: 12, r: 20, t: 8, b: 20 } },
    dims: {
      front: [
        dim.below(P.box('front', 'canon')[0], P.box('front', 'canon')[2], 0),
        dim.below(P.box('front')[0], P.box('front')[2], 1),
        dim.left(0, AXE, 0),
        dim.left(0, pont.H, 1),
        dim.right(0, P.box('front')[3], 0),
        dim.tag(1, ...at('canon', 0.22, 0.6)),
        dim.tag(3, ...at('chandelier', 0.5, 0.15)),
        dim.tag(5, ...at('queue', 0.45, 0.5)),
        dim.tag(6, ...at('queue', 0.78, 0.5)),
        dim.tag(8, ...at('poteau', 0.5, 0.3), 'bottom'),
        dim.tag(9, ...at('pont', 0.85, 0.5), 'bottom'),
        dim.tag(10, ...at('boulets', 0.5, 0.5), 'bottom'),
      ],
      left: [
        dim.below(P.box('left', 'pont')[0], P.box('left', 'pont')[2], 0),
        dim.above(P.box('left', 'tourillons')[0], P.box('left', 'tourillons')[2], 0),
        dim.right(0, AXE, 0),
        dim.tag(2, ...at('tourillons', 0.9, 0.5, 'left'), 'bottom'),
        dim.tag(4, ...at('plateau', 0.2, 0.5, 'left'), 'bottom'),
        dim.tag(7, ...at('frette', 0.85, 0.5, 'left'), 'bottom'),
      ],
      top: [
        dim.below(P.box('top')[0], P.box('top')[2], 0),
        dim.right(P.box('top', 'pont')[1], P.box('top', 'pont')[3], 0),
      ],
    },
  }),
  paint: {
    views: ['front'],
    zones: [
      Z('P1', ['bronze'], '#5d4b27', '#110d07', 'Fût de bronze', 'Bronze barrel', t('bronze patiné, base RAL 8000', 'weathered bronze, RAL 8000 base'), t('le fût reste sombre, les moulures s\'allument en vert', 'the barrel stays dark, the mouldings glow green'), t('vert-de-gris RAL 6033 dans les moulures en glacis vert fluo UV, frottis or sur les reliefs', 'RAL 6033 verdigris in the mouldings as a UV green glaze, gold rub on the high points'), t('satiné', 'satin')),
      Z('P2', ['iron'], '#2b2f32', '#0a0a0c', 'Fer : chandelier, queue, frette, boulets', 'Iron: yoke, tiller, band, shot', t('gris noir RAL 7021', 'RAL 7021 black grey'), t('ne fluoresce pas', 'no fluorescence'), t('rouille RAL 8023 brossée, usure brillante sur le pommeau', 'brushed RAL 8023 rust, polished wear on the knob'), t('satiné', 'satin')),
      Z('P3', ['wood'], '#6b4e36', '#1a1009', 'Poteau', 'Post', t('chêne grisé, base RAL 8025', 'greyed oak, RAL 8025 base'), t('sombre, arêtes en orange', 'dark, edges in orange'), t('glacis gris brun dans le fil, gerces marquées, brossage orange fluo sur les chanfreins', 'grey-brown glaze in the grain, marked checks, orange UV dry-brush on the chamfers'), t('mat', 'matt')),
      Z('P4', ['deck', 'pitch'], '#6e6558', '#100e0c', 'Pont', 'Deck', t('bordé gris vieilli RAL 7006, coutures au brai', 'aged grey planking RAL 7006, pitch seams'), t('ne fluoresce pas', 'no fluorescence'), t('lavis gris clair dans le fil, brai noir brillant', 'light grey wash in the grain, glossy black pitch'), t('mat', 'matt')),
      Z('P5', ['rope'], '#7c6a4c', '#ffb24d', 'Poignée de ligne goudronnée', 'Tarred-line grip', t('chanvre goudronné', 'tarred hemp'), t('orange doux', 'soft orange'), t('glacis orange fluo dilué sur les tours, creux au goudron', 'diluted orange UV glaze on the turns, tar in the hollows'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'pierrier/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; fût : Musées virtuels de Petite-Pologne, Sketchfab', lic: 'CC0' },
    more: [
      { src: C + 'c/c5/Lynx_swivel_gun.JPG/1920px-Lynx_swivel_gun.JPG', tag: 'R2', cap: t('Goélette Lynx : pierrier sur la lisse', 'Lynx schooner: swivel gun on the rail'), credit: 'Wikimedia Commons', lic: 'CC' },
      { src: C + '2/2d/Swivel_Gun_at_Castillo_de_San_Marcos_National_Monument_%282023%29.jpg/1920px-Swivel_Gun_at_Castillo_de_San_Marcos_National_Monument_%282023%29.jpg', tag: 'R3', cap: t('Castillo de San Marcos : pièce de bronze sur pivot', 'Castillo de San Marcos: bronze swivel piece'), credit: 'Wikimedia Commons', lic: 'CC' },
      { src: C + '1/1e/Cannons_and_Swivel_Gun_at_Castillo_de_San_Marcos_National_Monument_%282023%29.jpg/1920px-Cannons_and_Swivel_Gun_at_Castillo_de_San_Marcos_National_Monument_%282023%29.jpg', tag: 'R4', cap: t('Castillo de San Marcos : bronzes en batterie', 'Castillo de San Marcos: bronzes in battery'), credit: 'Wikimedia Commons', lic: 'CC' },
    ],
    take: [
      t('Un vrai fût de bronze, scanné sur une pièce de musée : moulures, anses, bouche en tulipe (modèle CC0).', 'A real bronze barrel scanned from a museum piece: mouldings, handles, tulip muzzle (CC0 model).'),
      t('Le chandelier de fer et sa broche dans le poteau, comme sur la lisse de la goélette (R2).', 'The iron yoke and its pin in the post, as on the schooner rail (R2).'),
      t('Les ferrures noires boulonnées sur le bois.', 'Black ironwork bolted onto the wood.'),
    ],
    better: [
      t('Il pivote à la main sur ±40°, freiné, sans pouvoir pincer : les enfants visent la piste.', 'It swivels by hand over ±40°, braked, with no pinch point: children aim down the lane.'),
      t(`Planté dans un poteau de bastingage, à hauteur d'enfant (axe à ${AXE}).`, `Set in a rail post, at child height (axis at ${AXE}).`),
      t('Sous UV, seules les moulures patinées s\'allument en vert : la forme se dessine dans le noir.', 'Under UV only the weathered mouldings glow green: the shape draws itself in the dark.'),
    ],
  },
};
