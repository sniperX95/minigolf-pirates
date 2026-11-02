// Pièce 12, l'île au trésor. Plan tiré de la 3D (tools/blender/scenes/ile.py) : un îlot de sable bas, fermé en talus, un
// palmier à noix de coco penché dessus (« Tropical Palm », Šimon Ustal, Sketchfab, CC BY 4.0), une croix de deux planches
// d'épave peintes en rouge, une pelle plantée à côté, des doublons à moitié enfouis, une noix de coco tombée et des galets.
// Garnie le 2026-10-27 : pas de bottes jusqu'à la croix, trois noix de coco, une pioche, une bouteille de rhum vide.
const V = require('../view3d');

const P = V.load('ile');
const { dim } = V;
const O = P.overall;
const ile = P.size('ile'), cou = P.size('frondes'), coco = P.size('coco');
const BAS = P.val('bas_frondes');                               // le bas des frondes, au-dessus du sol
const PELLE = P.box('front', 'pelle')[3];                       // le haut du manche
const lean = P.val('penche');
const [d0, d1, d2] = [P.val('tronc_d0'), P.val('tronc_d1'), P.val('tronc_d2')];
const [pl, pw, pe] = [P.val('planche_l'), P.val('planche_w'), P.val('planche_e')];
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';

module.exports = {
  id: '12', key: 'ile', size: 'L',
  name: { fr: 'L\'île au trésor', en: 'Treasure island' },
  intro: {
    fr: "Un îlot de sable au bord de la piste, un palmier à noix de coco penché dessus, et au pied du palmier une croix rouge faite de deux planches d'épave : c'est là que le trésor est enterré. Des pas de bottes viennent du bord jusqu'à la croix. Une pelle est plantée à côté, une pioche couchée près d'elle, une bouteille de rhum vide à moitié enfouie, quelques doublons d'or sortent du sable, trois noix de coco sont tombées au pied du palmier, des galets de grès parsèment la plage. Rien ne tient en équilibre : le palmier a une âme d'acier soudée à un châssis, la pelle est scellée, la croix est vissée. Sous la lumière noire, les frondes et la croix s'allument, les anneaux du tronc se dessinent, le sable disparaît dans le noir.",
    en: 'A sand island beside the lane, a coconut palm leaning over it, and at the foot of the palm a red cross made of two wreck planks: this is where the treasure is buried. Boot prints come from the edge up to the cross. A spade is planted next to it, a pickaxe lies beside it, an empty rum bottle is half buried, a few gold doubloons come out of the sand, three coconuts have fallen at the foot of the palm, sandstone pebbles dot the beach. Nothing balances: the palm has a steel core welded to a frame, the spade is sealed in, the cross is screwed down. Under blacklight the fronds and the cross glow, the trunk rings draw themselves, the sand disappears in the dark.',
  },
  overall: O,
  details: [
    t(`Îlot de sable ${ile.L} × ${ile.W}, jusqu'à H ${ile.H} sous le palmier, dunes douces, bord en talus arrondi : le socle`, `Sand island ${ile.L} × ${ile.W}, up to H ${ile.H} under the palm, soft dunes, rounded talus edge: the base`),
    t(`Palmier à noix de coco, haut ${O.H}, penché de ${lean}° vers l'intérieur de l'îlot, tronc Ø ${d0} au sable, Ø ${d1} à H 1000, Ø ${d2} à H 1800`, `Coconut palm, ${O.H} high, leaning ${lean}° towards the inside of the island, trunk Ø ${d0} at the sand, Ø ${d1} at H 1000, Ø ${d2} at H 1800`),
    t(`20 frondes, couronne ${cou.L} × ${cou.W}, de H ${BAS} à H ${O.H} : rien de plus bas, bords et pointes arrondis`, `20 fronds, crown ${cou.L} × ${cou.W}, from H ${BAS} to H ${O.H}: nothing lower, edges and tips rounded`),
    t(`3 noix de coco tombées au pied du palmier, ${coco.L} × ${coco.W} chacune, à moitié dans le sable`, `3 fallen coconuts at the foot of the palm, ${coco.L} × ${coco.W} each, half in the sand`),
    t(`Croix de deux planches d'épave ${pl} × ${pw} × ${pe}, croisées, peintes en rouge passé, enfoncées dans le sable, clous de fer aux bouts`, `Cross of two wreck planks ${pl} × ${pw} × ${pe}, crossed, painted faded red, sunk in the sand, iron nails at the ends`),
    t(`Pelle plantée à côté de la croix, manche à H ${PELLE}, lame enfoncée de ${P.val('pelle_prof')} : scellée au châssis`, `Spade planted next to the cross, handle at H ${PELLE}, blade sunk ${P.val('pelle_prof')}: sealed to the frame`),
    t(`7 doublons d'or Ø ${P.val('doublon_d')}, posés à plat, appuyés les uns aux autres ou à moitié debout, moulés dans le sable`, `7 gold doubloons Ø ${P.val('doublon_d')}, lying flat, leaning on each other or half upright, cast in the sand`),
    t('5 galets de grès de 60 à 120, à moitié enfouis, au pied du palmier', '5 sandstone pebbles from 60 to 120, half buried, at the foot of the palm'),
    t('5 pas de bottes moulés dans le sable, du bord jusqu\'à la croix : creux de 22, bourrelet autour, jus plus sombre au fond', '5 boot prints moulded in the sand, from the edge up to the cross: 22 deep, a lip around, darker wash at the bottom'),
    t('Pioche couchée près de la pelle, L 900, à moitié dans le sable', 'Pickaxe lying near the spade, L 900, half in the sand'),
    t('Bouteille de rhum vide, L 260, couchée et à moitié enfouie, bouchon de liège', 'Empty rum bottle, L 260, lying half buried, cork stopper'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Palmier', 'Palm'), v: t(`${O.H} de haut, frondes de H ${BAS} à H ${O.H} : au-dessus de la tête des joueurs`, `${O.H} high, fronds from H ${BAS} to H ${O.H}: above the players' heads`) },
    { k: t('Éléments', 'Parts'), v: t('Îlot en 2 parties ; palmier en 2 tronçons boulonnés, couronne à part ; croix, pelle, pioche, bouteille, doublons, noix de coco et galets fixés sur l\'îlot', 'Island in 2 parts; palm in 2 bolted sections, crown separate; cross, spade, pickaxe, bottle, doubloons, coconuts and pebbles fixed on the island') },
    { k: t('Poids visé', 'Target weight'), v: t('280 kg max au total', '280 kg max in total') },
    { k: t('Charge', 'Load'), v: t(`100 kg appuyés n'importe où ; un enfant suspendu (50 kg) au tronc, à la pelle ou à la croix ; frondes au-dessus de H ${BAS}, résine pleine, bords arrondis R 5 : aucune partie fine à portée`, `100 kg leaning anywhere; a hanging child (50 kg) on the trunk, the spade or the cross; fronds above H ${BAS}, solid resin, edges rounded R 5: no thin part within reach`) },
    { k: t('Fixation', 'Fixing'), v: t(`Châssis acier sous l'îlot, scellé à la dalle par 8 ancrages chimiques M12 ; âme acier dans le tronc, soudée au châssis ; frondes en résine sur nervures acier ; pelle scellée ; croix vissée ; pioche, bouteille, doublons, galets et noix de coco collés et goujonnés : rien ne se soulève`, 'Steel frame under the island, fixed to the slab with 8 M12 chemical anchors; steel core in the trunk, welded to the frame; fronds in resin on steel ribs; spade sealed in; cross screwed down; pickaxe, bottle, doubloons, pebbles and coconuts glued and dowelled: nothing lifts') },
    { k: t('Électricité', 'Electrics'), v: t('Aucune ; option : spot UV 24 V caché au pied du palmier, vers la croix', 'None; option: 24 V UV spot hidden at the foot of the palm, aimed at the cross') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèles 3D de départ : « Tropical Palm », Šimon Ustal (Sketchfab), CC BY 4.0, adapté : mise à l\'échelle, tronc épaissi, penché, frondes relevées ; « Coconut », matousekfoto (Sketchfab), CC BY 4.0, mise en place. Pelle « Rusted Spade 01 », pioche « Picke Dirty 01 », galets, sable et bois : Poly Haven, CC0. Doublons : photos de pièces du Smithsonian, domaine public. Pas de bottes et bouteille modelés pour la pièce.', 'Starting 3D models: "Tropical Palm", Šimon Ustal (Sketchfab), CC BY 4.0, adapted: scaling, thickened trunk, leaning, fronds raised; "Coconut", matousekfoto (Sketchfab), CC BY 4.0, placed. Spade "Rusted Spade 01", pickaxe "Picke Dirty 01", pebbles, sand and wood: Poly Haven, CC0. Doubloons: photos of coins from the Smithsonian, public domain. Boot prints and bottle modelled for the piece.'),
    t('Les frondes se moulent en résine pleine de 8 mini sur nervures d\'acier, bords et pointes arrondis (R 5 mini) : rien de fin à casser ni à piquer.', 'The fronds are moulded in solid resin 8 minimum on steel ribs, edges and tips rounded (R 5 minimum): nothing thin to break or to prick.'),
    t('Le pied du palmier est dans le sable, la lame de la pelle aussi, la croix est enfoncée, la pioche et la bouteille à moitié enfouies : rien ne flotte, rien ne tient en équilibre.', 'The foot of the palm is in the sand, so is the spade blade, the cross is sunk in, the pickaxe and the bottle are half buried: nothing floats, nothing balances.'),
    t('Les pointes de la pioche et le goulot de la bouteille sont pleins et arrondis R 8 : rien ne pique, rien ne casse.', 'The pickaxe points and the bottle neck are solid and rounded R 8: nothing pricks, nothing breaks.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    // le cahier ne dessine que les cotes : une rangée sous la face, deux sur la vue de gauche (largeur et hauteur hors tout)
    pads: { front: { l: 3, r: 3, t: 3, b: 11 }, left: { l: 3, r: 11, t: 3, b: 11 }, top: { l: 3, r: 3, t: 3, b: 3 } },
    dims: {
      front: [dim.below(P.box('front')[0], P.box('front')[2], 0)],
      left: [dim.below(P.box('left')[0], P.box('left')[2], 0), dim.right(0, P.box('left')[3], 0)],
      top: [],
    },
  }),
  paint: {
    views: ['front'],
    zones: [
      Z('P1', ['fronds'], '#4a6f2f', '#39ff5a', 'Frondes du palmier', 'Palm fronds', t('vert franc, dessous plus clair', 'strong green, paler underside'), t('vert fluo : le palmier s\'allume', 'fluorescent green: the palm lights up'), t('fond vert foncé au pistolet, folioles rehaussées d\'un vert clair au pinceau sec', 'dark green airbrushed base, leaflets picked out in light green by dry brush'), t('satiné', 'satin')),
      Z('P2', ['trunk'], '#a08c78', '#121212', 'Tronc du palmier', 'Palm trunk', t('gris-brun, anneaux plus sombres', 'grey-brown, darker rings'), t('arêtes des anneaux en orange au pinceau sec, le tronc reste sombre', 'ring edges in orange by dry brush, the trunk stays dark'), t('fond gris-brun au pistolet, anneaux brossés plus sombres, base salie par le sable', 'grey-brown airbrushed base, rings brushed darker, base soiled by the sand'), t('mat', 'matt')),
      Z('P3', ['cross'], '#a8372e', '#ff2a3a', 'Croix : planches', 'Cross: planks', t('rouge passé, bois gris là où la peinture a sauté', 'faded red, grey wood where the paint has flaked'), t('rouge fluo : la croix s\'allume, le bois gris reste sombre', 'fluorescent red: the cross lights up, the grey wood stays dark'), t('rouge passé au pistolet, éclats de peinture grattés à l\'éponge sur fond gris, clous noirs', 'faded red airbrushed, paint flakes sponged off over a grey base, black nails'), t('satiné', 'satin')),
      Z('P4', ['coins'], '#c9a24a', '#f2ff3a', 'Doublons d\'or', 'Gold doubloons', t('or vieilli, métallisé', 'aged gold, metallic'), t('jaune fluo : les doublons brillent dans le noir', 'fluorescent yellow: the doubloons glow in the dark'), t('or métallisé, patine brune dans les creux, reliefs polis', 'metallic gold, brown patina in the hollows, polished high points'), t('brillant', 'gloss')),
      Z('P5', ['sand'], '#cdb48a', '#0c0b09', 'Sable', 'Sand', t('sable blond, plaques plus brunes', 'blond sand, browner patches'), t('disparaît dans le noir', 'disappears in the dark'), t('vrai sable collé sur résine, rides de vent moulées, glacis ocre dans les creux et au fond des pas', 'real sand bonded on resin, moulded wind ripples, ochre glaze in the hollows and at the bottom of the prints'), t('mat', 'matt')),
      Z('P6', ['spade'], '#7c5a42', '#121212', 'Pelle et pioche : manches et fers', 'Spade and pickaxe: handles and irons', t('manches en bois gris-brun, fers rouillés', 'grey-brown wooden handles, rusted irons'), t('reste sombre', 'stays dark'), t('bois brun au pistolet, veinage brossé, lame gris fer patinée de rouille', 'brown wood airbrushed, brushed grain, iron-grey blade patinated with rust'), t('mat', 'matt')),
      Z('P7', ['coconut'], '#9a6c4e', '#121212', 'Noix de coco et galets', 'Coconuts and pebbles', t('brun fibreux, galets de grès ocre', 'fibrous brown, ochre sandstone pebbles'), t('reste sombre', 'stays dark'), t('brun au pistolet, fibres brossées, galets ocre éclaircis sur les arêtes', 'brown airbrushed, brushed fibres, ochre pebbles lightened on the edges'), t('mat', 'matt')),
      Z('P8', ['bottle'], '#1f4a2c', '#39ff6a', 'Bouteille de rhum', 'Rum bottle', t('verre vert sombre, bouchon de liège', 'dark green glass, cork stopper'), t('vert fluo', 'fluorescent green'), t('résine transparente teintée verte, glacis vert fluo UV ; bouchon brun mat', 'transparent resin tinted green, UV green glaze; matt brown cork'), t('brillant', 'gloss')),
    ],
  },
  refs: {
    hero: { src: B + 'ile/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; palmier : « Tropical Palm », Šimon Ustal, Sketchfab ; noix de coco : « Coconut », matousekfoto, Sketchfab', lic: 'CC BY 4.0 ; pelle, pioche, galets et sable Poly Haven CC0' },
    more: [],
    take: [
      t('Un décor qui se lit de loin : un palmier penché, une croix rouge, une pelle.', 'A set that reads from afar: a leaning palm, a red cross, a spade.'),
      t('Un vrai sable, des galets et une noix de coco scannée : la plage a des détails.', 'Real sand, pebbles and a scanned coconut: the beach has details.'),
    ],
    better: [
      t('Rien ne flotte : le palmier plonge dans le sable sur une âme d\'acier, la pelle est scellée, la croix est vissée.', 'Nothing floats: the palm plunges into the sand on a steel core, the spade is sealed in, the cross is screwed down.'),
      t('Sous UV, les frondes, la croix, les doublons et la bouteille s\'allument ; le sable et le tronc restent sombres.', 'Under UV the fronds, the cross, the doubloons and the bottle glow; the sand and the trunk stay dark.'),
      t('Des pas de bottes mènent à la croix ; la pioche et la bouteille vide racontent le pirate venu creuser.', 'Boot prints lead to the cross; the pickaxe and the empty bottle tell of the pirate who came to dig.'),
    ],
  },
};
