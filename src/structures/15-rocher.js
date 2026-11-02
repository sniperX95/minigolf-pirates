// Pièce 15, le rocher à tête de mort. Plan tiré de la 3D (tools/blender/scenes/rocher.py) : le crâne scanné « Human
// skull FREE » (Roxyjungle, Sketchfab, CC BY 4.0) mis à 1,95 m et refondu en grès, dans un îlot de sable et de blocs
// (Poly Haven, CC0) ; lueur rouge au fond des orbites, grotte éclairée derrière les dents, un fût échoué au pied.
const V = require('../view3d');

const P = V.load('rocher');
const { dim } = V;
const O = P.overall;
const fC = P.box('front', 'crane'), gC = P.box('left', 'crane'), fS = P.box('front', 'socle'), gS = P.box('left', 'socle');
const crane = { L: fC[2] - fC[0], W: gC[2] - gC[0], H: fC[3] };
const socle = { L: fS[2] - fS[0], W: gS[2] - gS[0], H: fS[3] };
const oeil = Math.round((P.box('front', 'oeil_g')[1] + P.box('front', 'oeil_g')[3]) / 2 / 10) * 10;
const bouche = Math.round(P.val('bouche') / 10) * 10;
const on = (key, name, fx = 0.5, fy = 0.5) => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fy]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const C = 'https://thumb.wikimedia.org/wikipedia/commons/thumb/';

module.exports = {
  id: '15', key: 'rocher', size: 'L',
  name: { fr: 'Rocher à tête de mort', en: 'Skull rock' },
  intro: {
    fr: "Un rocher de grès en forme de crâne, posé dans un îlot de sable au bord de la piste. Ce n'est pas un dessin : la forme vient du scan d'un vrai crâne, refondu en roche, avec ses strates et ses fissures. Au fond des orbites brille une lueur rouge ; entre les mâchoires s'ouvre une petite grotte éclairée. Des blocs de grès et un fût échoué racontent le naufrage. Sous la lumière noire, les arêtes des fissures s'allument, la roche reste sombre.",
    en: 'A sandstone rock in the shape of a skull, set in a sand island beside the lane. It is not a drawing: the form comes from the scan of a real skull, recast as rock, with its strata and cracks. Deep in the eye sockets glows a red light; between the jaws opens a small lit cave. Sandstone blocks and a stranded barrel tell of the shipwreck. Under blacklight the crack edges glow, the rock stays dark.',
  },
  overall: O,
  details: [
    t(`Crâne-rocher ${crane.L} × ${crane.W}, sommet à H ${crane.H} : grès à strates horizontales et fissures`, `Skull rock ${crane.L} × ${crane.W}, top at H ${crane.H}: sandstone with horizontal strata and cracks`),
    t(`Orbites profondes, fond peint au noir, lueur rouge au fond, centre à H ${oeil}`, `Deep eye sockets, back painted black, red glow at the back, centre at H ${oeil}`),
    t(`Bouche ouverte en grotte entre les mâchoires, lueur orangée au fond, à H ${bouche}`, `Mouth opened into a cave between the jaws, orange glow at the back, at H ${bouche}`),
    t('Dents et mâchoires pleines, arêtes arrondies : rien de fin à casser', 'Solid teeth and jaws, rounded edges: nothing thin to break'),
    t('Blocs de grès autour : le crâne sort de la roche', 'Sandstone blocks around: the skull rises from the rock'),
    t('Fût échoué au pied, à moitié dans le sable', 'Stranded barrel at the foot, half in the sand'),
    t(`Îlot de sable et galets ${socle.L} × ${socle.W} × ${socle.H}, bord en talus arrondi : le socle`, `Sand and pebble island ${socle.L} × ${socle.W} × ${socle.H}, rounded edge: the base`),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Crâne seul', 'Skull only'), v: `${crane.L} × ${crane.W} × ${crane.H}` },
    { k: t('Éléments', 'Parts'), v: t('Crâne en 2 coques sur âme acier, joint caché dans une strate ; blocs, fût et îlot à part', 'Skull in 2 shells on a steel core, joint hidden in a stratum; blocks, barrel and island separate') },
    { k: t('Poids visé', 'Target weight'), v: t('300 kg max au total', '300 kg max in total') },
    { k: t('Charge', 'Load'), v: t('100 kg appuyés n\'importe où ; un enfant suspendu (50 kg) aux arcades, aux mâchoires ou aux blocs', '100 kg leaning anywhere; a hanging child (50 kg) on the brow ridges, the jaws or the blocks') },
    { k: t('Fixation', 'Fixing'), v: t('Châssis acier sous l\'îlot, scellé à la dalle par 8 ancrages chimiques M12 ; âme acier dans le crâne ; dents et mâchoires pleines, sans pointe fine ; rien ne porte sur une pointe', 'Steel frame under the island, fixed to the slab with 8 M12 chemical anchors; steel core in the skull; solid teeth and jaws, no thin points; nothing bears on a point') },
    { k: t('Électricité', 'Electrics'), v: t('2 LED rouges 24 V au fond des orbites, 1 LED orangée 24 V dans la grotte, alimentation déportée hors de portée', '2 red 24 V LEDs deep in the sockets, 1 orange 24 V LED in the cave, power supply remote and out of reach') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèle 3D de départ : « Human skull FREE », Roxyjungle (Sketchfab), CC BY 4.0, adapté : mise à l\'échelle, refonte en roche (strates, fissures), bouche ouverte en grotte. Blocs de grès, fût et sable : Poly Haven, CC0.', 'Starting 3D model: "Human skull FREE", Roxyjungle (Sketchfab), CC BY 4.0, adapted: scaling, recast as rock (strata, cracks), mouth opened into a cave. Sandstone blocks, barrel and sand: Poly Haven, CC0.'),
    t('Chaque LED est derrière un diffuseur dépoli, au fond de l\'orbite ou de la grotte : on voit la lueur, jamais la LED.', 'Each LED sits behind a frosted diffuser, deep in the socket or the cave: you see the glow, never the LED.'),
    t('Strates, fissures et arêtes arrondies (R 3 mini) : la roche se lit, elle ne coupe pas.', 'Strata, cracks and edges rounded (R 3 minimum): the rock reads, it does not cut.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    // le cahier ne dessine que les cotes : une rangée par côté, la hauteur hors tout sur la vue de gauche
    pads: { front: { l: 14, r: 14, t: 6, b: 15 }, left: { l: 4, r: 14, t: 6, b: 15 }, top: { l: 14, r: 14, t: 4, b: 15 } },
    dims: {
      front: [
        dim.below(fS[0], fS[2], 0),
        dim.left(0, bouche, 0),                      // la grotte
        dim.right(0, oeil, 0),                       // les orbites
        dim.tag(1, ...on('front', 'crane', 0.5, 0.85)),
        dim.tag(2, ...on('front', 'oeil_d', 0.5, 0.5)),
        dim.tag(3, ...on('front', 'crane', 0.5, 0.22)),
        dim.tag(5, ...on('front', 'rochers', 0.1, 0.3)),
        dim.tag(7, ...on('front', 'socle', 0.85, 0.4), 'bottom'),
      ],
      left: [
        dim.below(gS[0], gS[2], 0),
        dim.right(0, P.box('left')[3], 0),
        dim.tag(4, ...on('left', 'crane', 0.2, 0.25)),
      ],
      top: [
        dim.below(P.box('top')[0], P.box('top')[2], 0),     // longueur hors tout
        dim.right(P.box('top')[1], P.box('top')[3], 0),     // largeur hors tout
        dim.tag(6, ...on('top', 'fut', 0.5, 0.5), 'bottom'),
      ],
    },
  }),
  paint: {
    views: ['front'],
    zones: [
      Z('P1', ['rock'], '#a8714c', '#121212', 'Roche du crâne', 'Skull rock', t('grès ocre rouge, strates plus claires', 'red ochre sandstone, paler strata'), t('arêtes des fissures en orange au pinceau sec, la roche reste sombre', 'crack edges in orange by dry brush, the rock stays dark'), t('fond ocre rouge au pistolet, strates éclaircies, fissures et creux au jus brun-noir', 'red ochre airbrushed base, strata lightened, cracks and hollows washed brown-black'), t('mat', 'matt')),
      Z('P2', ['sockets'], '#1a1311', '#0c0b09', 'Fond des orbites et de la grotte', 'Back of the sockets and the cave', t('noir brun, pour que la lueur ressorte', 'brown-black, so the glow stands out'), t('reste noir', 'stays black'), t('noir brun mat, dégradé vers l\'ocre au bord', 'matt brown-black, graded to ochre at the rim'), t('mat', 'matt')),
      Z('P3', ['blocks'], '#9c8470', '#121212', 'Blocs de grès', 'Sandstone blocks', t('grès gris-brun', 'grey-brown sandstone'), t('reste sombre', 'stays dark'), t('gris-brun, brossage clair sur les arêtes', 'grey-brown, light dry-brush on the edges'), t('mat', 'matt')),
      Z('P4', ['barrel'], '#79553c', '#121212', 'Fût : douelles et cercles', 'Barrel: staves and hoops', t('bois brun délavé, cercles fer gris', 'washed-out brown wood, grey iron hoops'), t('reste sombre', 'stays dark'), t('bois brun au pistolet, veinage brossé, cercles gris fer patinés', 'brown wood airbrushed, brushed grain, patinated iron-grey hoops'), t('satiné', 'satin')),
      Z('P5', ['sand'], '#cdb48a', '#0c0b09', 'Îlot de sable et galets', 'Sand and pebble island', t('sable blond, galets clairs', 'blond sand, pale pebbles'), t('disparaît dans le noir', 'disappears in the dark'), t('vrai sable collé sur résine, galets moulés, glacis ocre dans les creux', 'real sand bonded on resin, moulded pebbles, ochre glaze in the hollows'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'rocher/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; crâne : « Human skull FREE », Roxyjungle, Sketchfab', lic: 'CC BY 4.0 ; roches, fût et sable Poly Haven CC0' },
    more: [
      { src: C + '6/6c/Treasure_Cove_Skull_Rock.jpg/1920px-Treasure_Cove_Skull_Rock.jpg', tag: 'R2', cap: t('Shanghai Disneyland : Skull Rock', 'Shanghai Disneyland: Skull Rock'), credit: 'Wikimedia Commons', lic: 'CC' },
      { src: C + '0/0d/Skull_Rock_in_Fantasyland_-_Disneyland_in_1978_01.jpg/1920px-Skull_Rock_in_Fantasyland_-_Disneyland_in_1978_01.jpg', tag: 'R3', cap: t('Disneyland 1978 : le Skull Rock d\'origine', 'Disneyland 1978: the original Skull Rock'), credit: 'Wikimedia Commons', lic: 'CC' },
      { src: 'https://www.citygolf.com/media/2189/adventure-golf-legoland-guenzburg-scull2.jpg', tag: 'R4', cap: t('City Golf Europe : crâne du minigolf de Legoland', 'City Golf Europe: Legoland mini-golf skull'), credit: 'citygolf.com', lic: 'réalisation fabricant' },
    ],
    take: [
      t('Une grotte éclairée de l\'intérieur, au fond de la bouche (R2).', 'A cave lit from inside, deep in the mouth (R2).'),
      t('Une vraie roche, strates et fissures, où le crâne se devine (R2, R3).', 'Real rock, strata and cracks, where the skull is sensed (R2, R3).'),
      t('Un crâne à l\'échelle d\'un parcours, au bord d\'une piste (R4).', 'A skull at the scale of a course, beside a lane (R4).'),
    ],
    better: [
      t('La forme d\'un vrai crâne, refondue en grès : pas un crâne de dessin animé.', 'The form of a real skull, recast as sandstone: not a cartoon skull.'),
      t('Orbites profondes peintes au noir, lueur rouge par LED 24 V cachées : le regard suit le joueur.', 'Deep sockets painted black, red glow from hidden 24 V LEDs: the gaze follows the player.'),
      t('Sous UV, les arêtes des fissures s\'allument au pinceau sec ; la roche reste sombre.', 'Under UV the crack edges glow from the dry brush; the rock stays dark.'),
    ],
  },
};
