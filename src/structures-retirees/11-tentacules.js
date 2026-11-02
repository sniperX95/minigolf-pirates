// Pièce 11, les tentacules. Plan tiré de la 3D (tools/blender/scenes/tentacules.py) : trois bras du modèle
// « Octopus Tentacle » (Daniel Gryningstjerna, Sketchfab, CC BY 4.0) posés en crosse à trois hauteurs,
// qui sortent d'un banc de sable et de galets (Poly Haven sand_rocks_small_01, CC0).
const V = require('../view3d');

const P = V.load('tentacules');
const { dim } = V;
const O = P.overall;
// le socle se cote sur ses vues, comme sur le plan (pas d'écart d'arrondi entre la nomenclature et les cotes)
const sF = P.box('front', 'socle'), sG = P.box('left', 'socle');
const socle = { L: sF[2] - sF[0], W: sG[2] - sG[0], H: sF[3] };
const H1 = P.box('front', 'bras_1')[3], H2 = P.box('front', 'bras_2')[3], H3 = P.box('front', 'bras_3')[3];
const D1 = P.val('base_1'), D2 = P.val('base_2'), D3 = P.val('base_3');
// point d'un repère dans une vue, en fractions de sa boîte
const on = (key, name, fx = 0.5, fy = 0.5) => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fy]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const FL = 'https://live.staticflickr.com/';
const NW = 'https://natureworks.com.au/wp-content/uploads/';

module.exports = {
  id: '11', key: 'tentacules', size: 'L',
  name: { fr: 'Tentacules', en: 'Tentacles' },
  intro: {
    fr: "Trois bras de kraken qui crèvent un banc de sable au bord d'une piste, comme si la bête dormait sous le parcours. Chaque bras monte, s'affine et s'enroule en crosse, ventouses à l'intérieur, comme un vrai bras de pieuvre. Trois hauteurs, de l'enfant à l'adulte. Sous la lumière noire, les ventouses s'allument en rose et les bras se découpent dans le noir ; le sable disparaît.",
    en: 'Three kraken arms bursting out of a sand bank beside a lane, as if the beast slept under the course. Each arm rises, tapers and curls into a crook, suckers on the inside, like a real octopus arm. Three heights, from child to adult. Under blacklight the suckers glow pink and the arms cut out of the dark; the sand disappears.',
  },
  overall: O,
  details: [
    t(`Bras 1, H ${H1}, Ø ${D1} à la sortie du sable, crosse d'un tour`, `Arm 1, H ${H1}, Ø ${D1} where it leaves the sand, one-turn crook`),
    t(`Bras 2, H ${H2}, Ø ${D2}, crosse tournée vers l'extérieur, en porte-à-faux sur 390`, `Arm 2, H ${H2}, Ø ${D2}, crook turned outwards, overhanging by 390`),
    t(`Bras 3, H ${H3}, Ø ${D3}, à hauteur d'enfant`, `Arm 3, H ${H3}, Ø ${D3}, at child height`),
    t('Ventouses en 2 rangées sur la face intérieure, Ø 190 environ en bas du bras 1 jusqu\'à 20 à la pointe', 'Suckers in 2 rows on the inner face, about Ø 190 at the foot of arm 1 down to 20 at the tip'),
    t('Crosse : le bout du bras s\'enroule sur lui-même, ventouses dedans', 'Crook: the arm tip curls on itself, suckers inside'),
    t(`Banc de sable ${socle.L} × ${socle.W} × ${socle.H}, socle des trois bras`, `Sand bank ${socle.L} × ${socle.W} × ${socle.H}, base of the three arms`),
    t('Galets et rochers pris dans le sable', 'Pebbles and rocks set in the sand'),
    t('Bourrelet de sable soulevé au pied de chaque bras', 'Ridge of lifted sand at the foot of each arm'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Socle seul', 'Base only'), v: `${socle.L} × ${socle.W} × ${socle.H}` },
    { k: t('Éléments', 'Parts'), v: t('Socle et 3 bras moulés à part, emboîtés par tenons et collés sur place', 'Base and 3 arms moulded separately, fitted by spigots and bonded on site') },
    { k: t('Poids visé', 'Target weight'), v: t('120 kg max au total, bras 1 : 35 kg', '120 kg max in total, arm 1: 35 kg') },
    { k: t('Charge', 'Load'), v: t('Chaque bras tient un enfant suspendu : 60 kg à 1,2 m', 'Each arm holds a hanging child: 60 kg at 1.2 m') },
    { k: t('Fixation', 'Fixing'), v: t('Âme acier dans chaque bras sur platine, 4 chevilles par bras dans la dalle', 'Steel core in each arm on a base plate, 4 anchors per arm into the slab') },
    { k: t('Électricité', 'Electrics'), v: t('Aucune', 'None') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèle 3D de départ : « Octopus Tentacle », Daniel Gryningstjerna (Sketchfab), CC BY 4.0, adapté : mise à l\'échelle, pose, trois exemplaires. Banc de sable : Poly Haven, CC0.', 'Starting 3D model: "Octopus Tentacle", Daniel Gryningstjerna (Sketchfab), CC BY 4.0, adapted: scaling, posing, three copies. Sand bank: Poly Haven, CC0.'),
    t('Ventouses à bords arrondis (R 5 mini) et creux de 15 au plus : aucun trou où coincer un doigt.', 'Suckers with rounded rims (R 5 minimum) and cups 15 deep at most: no hole to trap a finger.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 26, r: 26, t: 12, b: 25 }, left: { l: 8, r: 18, t: 12, b: 25 }, top: { l: 12, r: 18, t: 8, b: 18 } },
    dims: {
      front: [
        dim.below(P.box('front', 'socle')[0], P.box('front', 'socle')[2], 0),
        dim.below(P.box('front')[0], P.box('front')[2], 1),
        dim.left(0, H2, 0),
        dim.left(0, P.box('front', 'socle')[3], 1),
        dim.right(0, H3, 0),
        dim.right(0, H1, 1),
        dim.tag(1, ...on('front', 'bras_1', 0.5, 0.45)),
        dim.tag(2, ...on('front', 'bras_2', 0.62, 0.45)),
        dim.tag(3, ...on('front', 'bras_3', 0.62, 0.4)),
        dim.tag(4, ...on('front', 'bras_1', 0.45, 0.62)),
        dim.tag(6, ...on('front', 'socle', 0.85, 0.3), 'bottom'),
      ],
      left: [
        dim.below(P.box('left', 'socle')[0], P.box('left', 'socle')[2], 0),
        dim.below(P.box('left')[0], P.box('left')[2], 1),
        dim.right(0, P.box('left')[3], 0),
        dim.tag(5, ...on('left', 'bras_1', 0.62, 0.86)),
      ],
      top: [
        dim.below(P.box('top')[0], P.box('top')[2], 0),
        dim.right(P.box('top')[1], P.box('top')[3], 0),
        dim.tag(7, ...on('top', 'socle', 0.78, 0.62), 'bottom'),
        dim.tag(8, ...on('top', 'bras_2', 0.86, 0.5), 'bottom'),
      ],
    },
  }),
  paint: {
    views: ['front'],
    zones: [
      Z('P1', ['skin'], '#4a2340', '#1a0b1c', 'Peau des bras', 'Arm skin', t('violet profond, rose vers la face intérieure', 'deep violet, pink towards the inner face'), t('reste sombre, la silhouette se découpe', 'stays dark, the silhouette cuts out'), t('fond violet aubergine, dégradé rose au pistolet vers les ventouses, taches plus sombres, glacis brillant d\'aspect mouillé', 'aubergine violet base, pink airbrushed gradient towards the suckers, darker mottling, glossy wet-look glaze'), t('satiné brillant', 'satin gloss')),
      Z('P2', ['sucker'], '#e6c4d4', '#ff4fd8', 'Ventouses', 'Suckers', t('rose pâle, cœur violet foncé', 'pale pink, dark violet centre'), t('rose fluo vif, le cœur reste noir', 'bright fluorescent pink, the centre stays black'), t('rose fluo UV sur sous-couche blanche, cœur au violet foncé', 'fluorescent UV pink over a white undercoat, centre in dark violet'), t('satiné', 'satin')),
      Z('P3', ['sand'], '#cdb48a', '#0c0b09', 'Sable et bourrelets', 'Sand and ridges', t('sable blond, ombres brunes', 'blond sand, brown shadows'), t('disparaît dans le noir', 'disappears in the dark'), t('vrai sable collé sur résine, glacis ocre dans les creux', 'real sand bonded on resin, ochre glaze in the hollows'), t('mat', 'matt')),
      Z('P4', ['stone'], '#b5ab9c', '#121212', 'Galets et rochers', 'Pebbles and rocks', t('gris beige', 'beige grey'), t('ne fluoresce pas', 'does not glow'), t('gris beige, brossage clair sur les arêtes', 'beige grey, light dry-brush on the edges'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'tentacules/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; bras : « Octopus Tentacle », Daniel Gryningstjerna, Sketchfab', lic: 'CC BY 4.0 ; sable Poly Haven CC0' },
    more: [
      { src: FL + '65535/55197917053_49e13071d0_b.jpg', tag: 'R2', cap: t('Bombay Beach : le bras qui sort du sable', 'Bombay Beach: the arm rising from the sand'), credit: 'Flickr, leerentz', lic: 'référence de niveau' },
      { src: NW + '2020/08/Yeppoon-Keppel-Kraken-Sprayground-water-play-Featured-image-scaled-scaled-scaled.jpg', tag: 'R3', cap: t('Natureworks : tentacules du Keppel Kraken', 'Natureworks: Keppel Kraken tentacles'), credit: 'natureworks.com.au', lic: 'réalisation fabricant' },
      { src: FL + '65535/55566876797_5cb5393711_b.jpg', tag: 'R4', cap: t('SeaWorld Orlando : tentacules sur la rocaille', 'SeaWorld Orlando: tentacles on the rockwork'), credit: 'Flickr', lic: 'référence de niveau' },
    ],
    take: [
      t('Un vrai bras sculpté : deux rangées de ventouses, peau à plis (modèle « Octopus Tentacle », CC BY).', 'A real sculpted arm: two rows of suckers, folded skin ("Octopus Tentacle" model, CC BY).'),
      t('La silhouette franche du bras qui monte, s\'affine et s\'enroule en crosse (R2).', 'The clear silhouette of the arm that rises, tapers and curls into a crook (R2).'),
      t('Le bras qui sort du sol comme d\'une mer de sable (R2, R4).', 'The arm coming out of the floor as from a sea of sand (R2, R4).'),
    ],
    better: [
      t(`Trois bras de ${H1}, ${H2} et ${H3} qui sortent d'un même banc de sable : une seule bête sous la piste.`, `Three arms of ${H1}, ${H2} and ${H3} rising from one sand bank: a single beast under the lane.`),
      t('Les ventouses à l\'intérieur de la crosse, comme sur un vrai bras, du violet profond au rose.', 'Suckers inside the crook, as on a real arm, from deep violet to pink.'),
      t('Sous UV, les ventouses s\'allument en rose, les bras se découpent, le sable disparaît.', 'Under UV the suckers glow pink, the arms cut out, the sand disappears.'),
    ],
  },
};
