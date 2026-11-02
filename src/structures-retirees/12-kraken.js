// Pièce 12, la tête de kraken. Plan tiré de la 3D (tools/blender/scenes/kraken.py) : le scan d'une vraie pieuvre
// géante du Pacifique (« CC0 North Pacific Giant Octopus », ffish.asia / floraZia.com, Sketchfab, CC0) mis à 5200 de
// long et dressé, bras plongés dans un banc de sable et de galets (Poly Haven sand_rocks_small_01, CC0).
const V = require('../view3d');

const P = V.load('kraken');
const { dim } = V;
const O = P.overall;
const LEN = P.val('longueur');
const fK = P.box('front', 'kraken'), gK = P.box('left', 'kraken'), fS = P.box('front', 'socle'), gS = P.box('left', 'socle');
const tete = { L: fK[2] - fK[0], W: gK[2] - gK[0], H: fK[3] };
const socle = { L: fS[2] - fS[0], W: gS[2] - gS[0], H: fS[3] };
const on = (key, name, fx = 0.5, fy = 0.5) => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fy]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const FL = 'https://live.staticflickr.com/';

module.exports = {
  id: '12', key: 'kraken', size: 'L',
  name: { fr: 'Tête de kraken', en: 'Kraken head' },
  intro: {
    fr: "Une pieuvre géante sort du sable au bord de la piste et regarde le joueur. Ce n'est pas un dessin : la forme et la peau viennent du scan d'une vraie pieuvre géante du Pacifique, mise à l'échelle d'un monstre, manteau dressé à près de 2 m, œil énorme, bras qui plongent dans le sable. Sous la lumière noire, l'œil et les taches de la peau s'allument : le monstre n'apparaît que dans le noir.",
    en: 'A giant octopus rises from the sand beside the lane and stares at the player. It is not a drawing: the form and the skin come from the scan of a real giant Pacific octopus, scaled up to a monster, mantle raised to nearly 2 m, huge eye, arms plunging into the sand. Under blacklight the eye and the skin spots light up: the monster only appears in the dark.',
  },
  overall: O,
  details: [
    t(`Tête et manteau dressés, ${tete.L} × ${tete.W}, sommet à H ${tete.H}`, `Head and mantle raised, ${tete.L} × ${tete.W}, top at H ${tete.H}`),
    t('Œil Ø 170 environ, tourné vers la piste, pupille en fente', 'Eye about Ø 170, turned to the lane, slit pupil'),
    t('Peau d\'une vraie pieuvre : papilles, plis, taches claires', 'Skin of a real octopus: papillae, folds, pale spots'),
    t('Naissance des bras et palmure, qui plongent dans le sable', 'Arm roots and web, plunging into the sand'),
    t(`Banc de sable ${socle.L} × ${socle.W} × ${socle.H}, socle`, `Sand bank ${socle.L} × ${socle.W} × ${socle.H}, base`),
    t('Galets et rochers pris dans le sable', 'Pebbles and rocks set in the sand'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Tête seule', 'Head only'), v: `${tete.L} × ${tete.W} × ${tete.H}` },
    { k: t('Animal entier, à cette échelle', 'Whole animal, at this scale'), v: t(`${LEN} de long, bras compris (sous le sable)`, `${LEN} long, arms included (under the sand)`) },
    { k: t('Éléments', 'Parts'), v: t('Tête et socle moulés à part, tête emboîtée sur un tenon acier', 'Head and base moulded separately, head fitted on a steel spigot') },
    { k: t('Poids visé', 'Target weight'), v: t('140 kg max au total', '140 kg max in total') },
    { k: t('Charge', 'Load'), v: t('Pas d\'assise ; tient un enfant suspendu : 80 kg à 1,2 m', 'Not a seat; holds a hanging child: 80 kg at 1.2 m') },
    { k: t('Fixation', 'Fixing'), v: t('Âme acier dans la tête sur platine, 6 chevilles dans la dalle', 'Steel core in the head on a base plate, 6 anchors into the slab') },
    { k: t('Électricité', 'Electrics'), v: t('Option : spot UV 24 V caché dans le sable, vers l\'œil', 'Option: 24 V UV spot hidden in the sand, aimed at the eye') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèle 3D de départ : « CC0 North Pacific Giant Octopus », ffish.asia / floraZia.com (Sketchfab), CC0 : scan d\'un vrai spécimen, adapté : mise à l\'échelle, dressé, bras coupés au niveau du sable. Sable : Poly Haven, CC0.', 'Starting 3D model: "CC0 North Pacific Giant Octopus", ffish.asia / floraZia.com (Sketchfab), CC0: scan of a real specimen, adapted: scaling, raised, arms cut at sand level. Sand: Poly Haven, CC0.'),
    t('L\'œil est une pièce à part en résine claire coulée, peinte au dos : il a de la profondeur et brille.', 'The eye is a separate cast clear-resin part, painted on the back: it has depth and shine.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 22, r: 22, t: 12, b: 25 }, left: { l: 8, r: 18, t: 12, b: 25 }, top: { l: 12, r: 18, t: 8, b: 18 } },
    dims: {
      front: [
        dim.below(fK[0], fK[2], 0),
        dim.below(P.box('front')[0], P.box('front')[2], 1),
        dim.left(0, fS[3], 0),
        dim.right(0, fK[3], 0),
        dim.tag(1, ...on('front', 'kraken', 0.6, 0.75)),
        dim.tag(2, ...on('front', 'kraken', 0.62, 0.32)),
        dim.tag(4, ...on('front', 'kraken', 0.4, 0.1)),
        dim.tag(5, ...on('front', 'socle', 0.15, 0.4), 'bottom'),
      ],
      left: [
        dim.below(gK[0], gK[2], 0),
        dim.below(gS[0], gS[2], 1),
        dim.right(0, P.box('left')[3], 0),
        dim.tag(3, ...on('left', 'kraken', 0.5, 0.6)),
      ],
      top: [
        dim.below(P.box('top')[0], P.box('top')[2], 0),
        dim.right(P.box('top')[1], P.box('top')[3], 0),
        dim.tag(6, ...on('top', 'socle', 0.2, 0.35), 'bottom'),
      ],
    },
  }),
  paint: {
    views: ['front'],
    zones: [
      Z('P1', ['skin'], '#c0643a', '#1a0a06', 'Peau du manteau et de la tête', 'Mantle and head skin', t('orange brique, ventre plus pâle', 'brick orange, paler belly'), t('reste sombre', 'stays dark'), t('fond orange brique au pistolet, dégradé pâle vers le bas, papilles rehaussées au pinceau sec, vernis d\'aspect mouillé', 'brick orange airbrushed base, pale gradient downwards, papillae picked out by dry brush, wet-look varnish'), t('satiné brillant', 'satin gloss')),
      Z('P2', ['spots'], '#e9c9a8', '#7dff3a', 'Taches claires de la peau', 'Pale skin spots', t('crème, presque invisibles', 'cream, almost invisible'), t('vert fluo : le motif n\'apparaît que sous UV', 'fluorescent green: the pattern only appears under UV'), t('taches au pochoir en peinture UV invisible au jour, sur le motif du scan', 'stencilled spots in daylight-invisible UV paint, following the scan pattern'), t('mat')),
      Z('P3', ['eye'], '#24303a', '#ffe14d', 'Œil', 'Eye', t('noir bleuté, cercle clair, pupille en fente', 'bluish black, pale ring, slit pupil'), t('jaune fluo, l\'œil s\'allume seul', 'fluorescent yellow, the eye lights up on its own'), t('résine claire coulée, iris et pupille peints au dos, cercle en fluo UV', 'cast clear resin, iris and pupil painted on the back, ring in fluorescent UV'), t('brillant', 'gloss')),
      Z('P4', ['sand'], '#cdb48a', '#0c0b09', 'Sable', 'Sand', t('sable blond, ombres brunes', 'blond sand, brown shadows'), t('disparaît dans le noir', 'disappears in the dark'), t('vrai sable collé sur résine, glacis ocre dans les creux', 'real sand bonded on resin, ochre glaze in the hollows'), t('mat', 'matt')),
      Z('P5', ['stone'], '#b5ab9c', '#121212', 'Galets et rochers', 'Pebbles and rocks', t('gris beige', 'beige grey'), t('ne fluoresce pas', 'does not glow'), t('gris beige, brossage clair sur les arêtes', 'beige grey, light dry-brush on the edges'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'kraken/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; pieuvre : « CC0 North Pacific Giant Octopus », ffish.asia / floraZia.com, Sketchfab', lic: 'CC0 ; sable Poly Haven CC0' },
    more: [
      { src: FL + '5231/5830449798_6052b80e59_b.jpg', tag: 'R2', cap: t('SeaWorld, le monstre du Kraken', 'SeaWorld, the Kraken monster'), credit: 'Flickr', lic: 'référence de niveau' },
      { src: 'https://precisionboard.com/wp-content/uploads/2018/07/4-kraken-sign-finished.png', tag: 'R3', cap: t('Skallywag Bay : kraken en mousse sculptée et résine', 'Skallywag Bay: kraken in carved foam and resin'), credit: 'precisionboard.com', lic: 'réalisation fabricant' },
      { src: FL + '1847/30584007968_8c4df58d6a_b.jpg', tag: 'R4', cap: t('Heide Park : dans la gueule du Krake', 'Heide Park: in the mouth of the Krake'), credit: 'Flickr, coastermadmatt', lic: 'référence de niveau' },
    ],
    take: [
      t('Un œil énorme qui suit le joueur (R2).', 'A huge eye that follows the player (R2).'),
      t('Une peau à motifs qui se lit de loin, faite pour la lumière noire (R2, R3).', 'A patterned skin that reads from afar, made for blacklight (R2, R3).'),
      t('La forme vraie d\'une pieuvre : manteau, tête, palmure (scan d\'un vrai spécimen, CC0).', 'The true form of an octopus: mantle, head, web (scan of a real specimen, CC0).'),
    ],
    better: [
      t('Pas un dessin animé : la peau, les plis et l\'œil sont ceux d\'un vrai animal, à l\'échelle d\'un monstre.', 'No cartoon: the skin, folds and eye are those of a real animal, at monster scale.'),
      t('La tête sort du sable au bord de la piste, les bras plongent dessous : la bête est sous le parcours.', 'The head rises from the sand beside the lane, the arms plunge below: the beast lives under the course.'),
      t('Sous UV, seuls l\'œil et les taches s\'allument : le monstre n\'apparaît que dans le noir.', 'Under UV only the eye and the spots glow: the monster only appears in the dark.'),
    ],
  },
};
