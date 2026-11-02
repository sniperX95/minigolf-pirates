// Pièce 08, la barre à roue. Plan tiré de la 3D (tools/blender/scenes/barre.py) : scan de la vraie double roue de
// l'HMS Unicorn, 1824 (HMS Unicorn, Sketchfab, CC BY 4.0), tambour et drosse compris, sur un fragment de pont ;
// drosse jusqu'à deux poulies scannées (Portland Museum, CC BY 4.0). L'ancienne version dessinée : src/structures-2d.
const V = require('../view3d');

const P = V.load('barre');
const { dim } = V;
const O = P.overall;
const roue = P.size('roue');
const pont = P.size('pont');
const AXE = P.val('axe');
const TAMB = P.val('tambour');
const at = (name, fx = 0.5, fz = 0.5, key = 'front') => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fz]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const FL = 'https://live.staticflickr.com/';

module.exports = {
  id: '08', key: 'barre', size: 'L',
  name: { fr: 'Barre à roue', en: 'Ship\'s wheel' },
  intro: {
    fr: "La vraie double roue de gouvernail de la frégate HMS Unicorn (1824), scannée avec son tambour, sa drosse et ses deux montants, plantée sur un fragment de pont. Deux roues à poignées tournées sur un même tambour : les enfants la tournent à deux, elle tourne pour de vrai, freinée. La drosse descend du tambour à deux poulies crochées au pont. Sous la lumière noire, les poignées usées et la drosse s'allument, la roue se découpe dans le noir.",
    en: 'The real double steering wheel of the frigate HMS Unicorn (1824), scanned with its drum, tiller rope and two standards, set on a deck fragment. Two wheels with turned handles on one drum: children turn it in pairs and it really turns, braked. The tiller rope runs from the drum to two blocks hooked to the deck. Under blacklight the worn handles and the rope glow and the wheel cuts out against the dark.',
  },
  overall: O,
  details: [
    t('Double roue de l\'HMS Unicorn, scan d\'une vraie barre de 1824 : 2 roues à rayons tournés sur un même tambour', 'HMS Unicorn double wheel, scan of a real 1824 helm: 2 wheels with turned spokes on one drum'),
    t(`Jantes assemblées, Ø ${roue.L} poignées comprises`, `Assembled rims, Ø ${roue.L} including handles`),
    t('Poignées tournées, usées et plus claires là où les mains la tiennent', 'Turned handles, worn and lighter where hands hold them'),
    t(`Tambour Ø ${TAMB}, axe à ${AXE} du sol, garni de sa drosse à tours jointifs`, `Drum Ø ${TAMB}, axis ${AXE} above the floor, wound with its tiller rope in close turns`),
    t('2 montants de chêne moulurés, chapeaux de palier en fer', '2 moulded oak standards, iron bearing caps'),
    t('Drosse Ø 30 du dessous du tambour aux poulies, puis dans le pont par 2 bagues de laiton', 'Ø 30 tiller rope from under the drum to the blocks, then into the deck through 2 brass bushes'),
    t('2 poulies simples (scan d\'une vraie poulie de musée), crochées au pont', '2 single blocks (scan of a real museum block), hooked to the deck'),
    t(`Fragment de pont ${pont.L} × ${pont.W} × ${pont.H}, bordages cloués, joints au brai`, `Deck fragment ${pont.L} × ${pont.W} × ${pont.H}, nailed planks, pitch seams`),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Éléments', 'Parts'), v: t('3 : roues et tambour d\'un bloc ; montants ; pont', '3: wheels and drum in one block; standards; deck') },
    { k: t('Mouvement', 'Movement'), v: t('Rotation libre sur 360°, frein à friction réglable, couple 10 à 20 N·m', 'Free 360° rotation, adjustable friction brake, 10 to 20 N·m torque') },
    { k: t('Poids visé', 'Target weight'), v: t('150 kg max', '150 kg max') },
    { k: t('Charge', 'Load'), v: t('100 kg suspendus à une poignée ; pont 200 kg', '100 kg hanging from a handle; deck 200 kg') },
    { k: t('Fixation', 'Fixing'), v: t('Pont : 6 chevilles M10 sous bouchons ; montants sur platines cachées sous le pont', 'Deck: 6 M10 anchors under plugs; standards on plates hidden under the deck') },
    { k: t('Électricité', 'Electrics'), v: t('Aucune', 'None') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèles 3D de départ : « Ship\'s Wheel from HMS Unicorn », HMS Unicorn (Sketchfab), CC BY 4.0, mis à l\'échelle ; « Medium Pulley Block EOA:2022.24 », Portland Museum (Sketchfab), CC BY 4.0.', 'Starting 3D models: "Ship\'s Wheel from HMS Unicorn", HMS Unicorn (Sketchfab), CC BY 4.0, scaled; "Medium Pulley Block EOA:2022.24", Portland Museum (Sketchfab), CC BY 4.0.'),
    t('La roue et le tambour tournent, les montants et la drosse sont fixes. Aucun interstice de 8 à 25 mm entre une pièce qui tourne et une pièce fixe.', 'Wheels and drum turn; standards and rope are fixed. No 8 to 25 mm gap between a turning part and a fixed one.'),
    t('Un disque de polycarbonate clair, non fluorescent, ferme le dos de chaque roue : une tête ou un bras d\'enfant ne se coince pas entre deux rayons pendant la rotation.', 'A clear, non-fluorescent polycarbonate disc closes the back of each wheel: a child\'s head or arm cannot get caught between two spokes while it turns.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 22, r: 24, t: 14, b: 25 }, left: { l: 10, r: 20, t: 14, b: 25 }, top: { l: 12, r: 20, t: 8, b: 18 } },
    dims: {
      front: [
        dim.below(P.box('front', 'pont')[0], P.box('front', 'pont')[2], 0),
        dim.below(P.box('front', 'roue')[0], P.box('front', 'roue')[2], 1),
        dim.left(0, AXE, 0),
        dim.left(0, pont.H, 1),
        dim.right(0, P.box('front')[3], 0),
        dim.tag(1, ...at('roue', 0.30, 0.72)),
        dim.tag(2, ...at('roue', 0.04, 0.5)),
        dim.tag(3, ...at('roue', 0.5, 0.985)),
        dim.tag(5, ...at('roue', 0.5, 0.35)),
        dim.tag(7, ...at('poulies', 0.5, 0.6), 'bottom'),
        dim.tag(8, ...at('pont', 0.85, 0.5), 'bottom'),
      ],
      left: [
        dim.below(P.box('left', 'pont')[0], P.box('left', 'pont')[2], 0),
        dim.tag(4, ...at('roue', 0.5, 0.5, 'left')),
        dim.tag(6, ...at('drosse', 0.5, 0.4, 'left'), 'bottom'),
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
      Z('P1', ['wheel'], '#6b2f1f', '#1a0b07', 'Rayons, jantes et moyeux', 'Spokes, rims and hubs', t('acajou patiné, comme le scan', 'weathered mahogany, as in the scan'), t('sombre, reflets orange sur les tournages', 'dark, orange glints on the turnings'), t('teinte acajou, vernis au tampon, filets du tournage brossés orange fluo', 'mahogany stain, padded varnish, turning lines dry-brushed UV orange'), t('satiné', 'satin')),
      Z('P2', ['handles'], '#8a4a2a', '#ff8a2a', 'Poignées', 'Handles', t('acajou usé, plus clair', 'worn mahogany, lighter'), t('orange, les mains les ont polies', 'orange, polished by hands'), t('glacis orange fluo UV sur les parties usées', 'UV orange glaze on the worn parts'), t('satiné', 'satin')),
      Z('P3', ['rope'], '#a8875a', '#ff8a1f', 'Drosse', 'Tiller rope', t('chanvre goudronné clair', 'light tarred hemp'), t('orange vif', 'bright orange'), t('orange fluo UV, creux des torons au brun', 'UV orange, strand hollows in brown'), t('mat', 'matt')),
      Z('P4', ['post', 'drum', 'block'], '#4a3626', '#0d0906', 'Montants, tambour, poulies', 'Standards, drum, blocks', t('chêne brun, RAL 8017', 'brown oak, RAL 8017'), t('ne fluoresce pas', 'no fluorescence'), t('glacis brun dans le fil, arêtes usées', 'brown glaze in the grain, worn edges'), t('mat', 'matt')),
      Z('P5', ['brass'], '#b48f3e', '#e4f53a', 'Bagues de laiton', 'Brass bushes', t('laiton', 'brass'), t('jaune vif', 'bright yellow'), t('glacis jaune fluo UV transparent sur l\'or', 'transparent UV yellow glaze over gold'), t('brillant', 'gloss')),
      Z('P6', ['deck', 'pitch'], '#6e6558', '#100e0c', 'Pont', 'Deck', t('bordé gris vieilli RAL 7006, coutures au brai', 'aged grey planking RAL 7006, pitch seams'), t('ne fluoresce pas', 'no fluorescence'), t('lavis gris clair dans le fil, brai noir brillant', 'light grey wash in the grain, glossy black pitch'), t('mat', 'matt')),
      Z('P7', ['iron'], '#2b2f32', '#0a0a0c', 'Ferrures', 'Ironwork', t('fer, gris noir RAL 7021', 'iron, RAL 7021 black grey'), t('ne fluoresce pas', 'no fluorescence'), t('rouille brossée autour des boulons', 'rust brushed around the bolts'), t('satiné', 'satin')),
    ],
  },
  refs: {
    hero: { src: B + 'barre/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; roue : HMS Unicorn, poulie : Portland Museum, Sketchfab', lic: 'CC BY 4.0' },
    more: [
      { src: 'https://natureworks.com.au/wp-content/uploads/2020/08/undersea-pirate-wheel-minigolf.jpeg', tag: 'R2', cap: t('Undersea Putt & Play : barre à roue sur un minigolf', 'Undersea Putt & Play: ship\'s wheel on a mini golf'), credit: 'natureworks.com.au', lic: 'catalogue fabricant' },
      { src: FL + '6112/6336634157_07309990dc_b.jpg', tag: 'R3', cap: t('Disneyland Paris : le timonier squelette', 'Disneyland Paris: the skeleton helmsman'), credit: 'Flickr, houseofsecrets', lic: 'référence de niveau' },
      { src: FL + '2864/9120015825_6548920954_b.jpg', tag: 'R4', cap: t('Disneyland : « Hold fast, skeleton! »', 'Disneyland: "Hold fast, skeleton!"'), credit: 'Flickr, malimawolf', lic: 'référence de niveau' },
    ],
    take: [
      t('La vraie double roue de l\'HMS Unicorn (1824), scannée avec son tambour et sa drosse (CC BY).', 'The real HMS Unicorn double wheel (1824), scanned with its drum and tiller rope (CC BY).'),
      t('Des poignées tournées et une jante épaisse : la roue se lit de loin (R2).', 'Turned handles and a thick rim: the wheel reads from afar (R2).'),
      t('Le bois sombre et usé là où les mains la tiennent ; dans la pénombre, la silhouette suffit (R3, R4).', 'Dark wood worn where hands hold it; in the half-light the silhouette is enough (R3, R4).'),
    ],
    better: [
      t(`Une vraie roue de frégate (Ø ${roue.L}) sur son pont, qui tourne à la main, freinée, sans rayon où coincer un doigt.`, `A real frigate wheel (Ø ${roue.L}) on its deck, turning by hand, braked, with no spoke to trap a finger.`),
      t('Deux roues sur un tambour : on la tourne à deux, comme à bord.', 'Two wheels on one drum: turned by two, as on board.'),
      t('Sous UV, les poignées usées et la drosse s\'allument ; le reste découpe le noir.', 'Under UV the worn handles and the rope glow; the rest cuts out against the dark.'),
    ],
  },
};
