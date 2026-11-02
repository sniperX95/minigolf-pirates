// Pièce 16, l'entrée du minigolf : la porte double devient la bouche ouverte d'un crâne de roche. Plan tiré de la 3D
// (tools/blender/scenes/entree.py). Seb a refusé la porte de navire le 2026-10-28 et montré le rocher-crâne des Pirates
// Playmobil : « je préfère mon crâne de squelette comme ça, avec des dents », « un peu glauque », « une petite lumière sur
// une bougie », « là, je ne trouve pas assez sale », « waouh, j'ai envie de rentrer dedans » ; Movsar : « fais en fonction
// d'eux, un truc beaucoup, beaucoup plus quali », 1,50 m libres au-dessus des portes, les battants s'ouvrent normalement,
// « les dents un sticker sur la porte et tu fais la mâchoire tout autour ». La porte de navire est rangée dans
// src/structures-retirees/16-porte-navire.js.
const V = require('../view3d');

const P = V.load('entree');
const { dim } = V;
// la profondeur se compte depuis le mur : les battants, derrière lui, sont la porte de la salle, pas du décor
const O = { ...P.overall, W: P.val('profondeur') };
const [PLAF, BAIE, COTE, DEG, HAUT] = [P.val('plafond'), P.val('baie'), P.val('cote'), P.val('degagement'), P.val('haut')];
const [PROF, PRC, PRR, NB] = [P.val('profondeur'), P.val('prof_crane'), P.val('prof_roche'), P.val('bougies')];
const DH = P.box('front', 'battants')[3] + 12;                                   // le haut de la baie : les battants s'arrêtent 12 sous lui
if (O.H > PLAF) throw new Error(`entrée : ${O.H} de haut pour ${PLAF} au-dessus du sol`);
const CG = P.box('front', 'cote_g'), CD = P.box('front', 'cote_d');
if (CG[0] < -(BAIE / 2 + COTE) - 1 || CD[2] > BAIE / 2 + COTE + 1) throw new Error(`entrée : un côté sort de ses ${COTE}`);
if (CG[2] > -(BAIE / 2 + DEG) + 1 || CD[0] < BAIE / 2 + DEG - 1) throw new Error(`entrée : un côté entre dans les ${DEG} libres`);
const fC = P.box('front', 'crane'), fD = P.box('front', 'dents'), fR = P.box('front', 'roche');
if (fD[1] < DH) throw new Error(`entrée : les dents descendent à H ${fD[1]}, sous le haut de la baie (${DH})`);
const cra = { L: fC[2] - fC[0], z0: fC[1], H: fC[3] };
const dents = { L: fD[2] - fD[0], z0: fD[1] };
const oeil = Math.round((P.box('front', 'oeil_g')[1] + P.box('front', 'oeil_g')[3]) / 2 / 10) * 10;
const pc = P.size('petit_crane');
const on = (key, name, fx = 0.5, fy = 0.5) => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fy]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const X0 = BAIE / 2, X1 = BAIE / 2 + DEG, X2 = BAIE / 2 + COTE;   // le bord de la baie, la fin des 70 libres, le bout du côté

module.exports = {
  id: '16', key: 'entree', size: 'L',
  name: { fr: 'Entrée : le crâne de roche', en: 'Entrance: the rock skull' },
  intro: {
    fr: `L'entrée du minigolf : la porte double de ${BAIE} (deux battants de ${BAIE / 2}) devient la bouche ouverte d'un crâne géant taillé dans la roche. Le visage est au-dessus de la porte, dans les ${PLAF - DH} libres jusqu'à ${PLAF}, ses dents du haut pendues au-dessus du passage ; de chaque côté, dans les ${COTE}, la roche descend jusqu'au sol en deux piliers. Ce n'est pas un dessin : la forme du crâne vient d'un crâne sculpté, refondu en pierre grise rongée, celle de la roche du scan d'une vraie paroi, avec ses strates, ses fissures, sa mousse et son lichen. Sur les battants, un sticker imprime la gorge : la mâchoire du bas tombée au sol avec ses dents, les parois qui filent dans le noir, des bougies posées au sol de plus en plus loin. Des bougies LED brûlent au fond des orbites, sur les pommettes et dans les replats de la roche ; au pied de chaque pilier, un petit crâne porte la sienne. Tout tient sous les ${PLAF}, rien n'entre dans la baie sous ${DH} et les battants s'ouvrent librement vers le hall. Sous la lumière noire, les dents, la mousse et les petits crânes s'allument, la roche reste sombre.`,
    en: `The minigolf entrance: the ${BAIE} double door (two ${BAIE / 2} leaves) becomes the open mouth of a giant skull carved into the rock. The face sits above the door, in the ${PLAF - DH} free up to ${PLAF}, its upper teeth hanging over the passage; on each side, within the ${COTE}, the rock comes down to the floor as two pillars. It is not a drawing: the skull's form comes from a sculpted skull, recast as worn grey stone, the rock's from the scan of a real rock face, with its strata, cracks, moss and lichen. On the leaves, a sticker prints the throat: the lower jaw dropped to the floor with its teeth, the walls running off into the dark, candles set on the floor further and further in. LED candles burn deep in the eye sockets, on the cheekbones and on the ledges of the rock; at the foot of each pillar, a small skull carries its own. Everything stays below the ${PLAF}, nothing enters the opening below ${DH} and the leaves open freely towards the hall. Under blacklight the teeth, the moss and the small skulls glow, the rock stays dark.`,
  },
  overall: O,
  details: [
    t(`Crâne de roche ${cra.L} de large, de H ${cra.z0} à H ${cra.H}, ${PRC} devant le mur : pierre grise rongée, coulures noires sous les orbites et le nez, mousse sur les replats`, `Rock skull ${cra.L} wide, from H ${cra.z0} to H ${cra.H}, ${PRC} proud of the wall: worn grey stone, black streaks below the sockets and the nose, moss on the ledges`),
    t(`Dents du haut en rangée de ${dents.L}, la pointe à H ${dents.z0}, juste au-dessus du passage de ${DH} : pleines, arêtes arrondies, couleur d'os`, `Upper teeth in a ${dents.L} row, their tips at H ${dents.z0}, just above the ${DH} passage: solid, rounded edges, bone coloured`),
    t(`Deux orbites profondes, centre à H ${oeil}, fond peint au noir ; trois bougies LED au fond de chacune`, `Two deep eye sockets, centre at H ${oeil}, back painted black; three LED candles deep in each`),
    t(`Le massif de roche autour du crâne, en arche du sol à H ${fR[3]}, ${PRR} devant le mur au plus : strates, fissures, mousse et lichen ; il rentre dans le mur au bord de la porte et sur son pourtour`, `The rock mass around the skull, an arch from the floor to H ${fR[3]}, ${PRR} proud of the wall at most: strata, cracks, moss and lichen; it returns into the wall at the edge of the door and all around`),
    t(`De chaque côté, la roche descend jusqu'au sol dans les ${COTE} : ${DEG} laissés libres contre chaque battant, sur toute la hauteur de la baie`, `On each side the rock comes down to the floor within the ${COTE}: ${DEG} kept free next to each leaf, over the full height of the opening`),
    t(`${NB} bougies LED fondues, la cire coulée sur la pierre : trois dans chaque orbite, deux sur chaque pommette, les autres en grappes dans les replats des piliers`, `${NB} melted LED candles, the wax run over the stone: three in each socket, two on each cheekbone, the others in clusters on the ledges of the pillars`),
    t('Fougères dans les replats du haut et sous les pommettes', 'Ferns on the upper ledges and below the cheekbones'),
    t(`Au pied de chaque pilier, un petit crâne d'os jauni de H ${pc.H}, une bougie fondue dessus`, `At the foot of each pillar, a small yellowed bone skull, H ${pc.H}, a melted candle on top`),
    t('Sur les deux battants, un sticker vinyle mat : la gorge du crâne, la mâchoire du bas tombée au sol avec ses dents, des bougies posées de plus en plus loin dans le noir ; coupé au battement, il se lit d\'un tenant porte fermée', 'On both leaves, a matt vinyl sticker: the throat of the skull, the lower jaw dropped to the floor with its teeth, candles set further and further into the dark; split at the meeting edge, it reads in one piece with the door closed'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Hauteur', 'Height'), v: t(`${O.H} hors tout, sous les ${PLAF} libres ; les dents du haut à H ${dents.z0}, au-dessus de la baie de ${DH}`, `${O.H} overall, below the ${PLAF} available; the upper teeth at H ${dents.z0}, above the ${DH} opening`) },
    { k: t('Largeur', 'Width'), v: t(`baie ${BAIE} (2 battants de ${BAIE / 2}) et ${COTE} de décor de chaque côté : ${BAIE + 2 * COTE} au mur`, `opening ${BAIE} (2 leaves of ${BAIE / 2}) and ${COTE} of decor on each side: ${BAIE + 2 * COTE} along the wall`) },
    { k: t('Débattement', 'Door swing'), v: t(`${DEG} libres contre chaque battant sous ${DH} : ouverts à 90° vers le hall, ils passent ; s'ils s'ouvrent au-delà, butée au sol à 90°`, `${DEG} kept free next to each leaf below ${DH}: opened at 90° towards the hall, they clear it; if they open further, a floor stop at 90°`) },
    { k: t('Profondeur', 'Depth'), v: t(`${PROF} devant le mur au plus (les dents du crâne, au-dessus du passage) ; la roche des piliers ${PRR}`, `${PROF} in front of the wall at most (the skull's teeth, above the passage); the rock of the pillars ${PRR}`) },
    { k: t('Éléments', 'Parts'), v: t('Crâne en 3 coques (front et orbites, joues et nez, mâchoire du haut et dents) ; massif de roche en 5 panneaux (2 piliers, linteau, 2 épaules), joints cachés dans les fissures ; 2 petits crânes ; bougies LED ; fougères ; sticker des 2 battants', 'Skull in 3 shells (brow and sockets, cheeks and nose, upper jaw and teeth); rock mass in 5 panels (2 pillars, lintel, 2 shoulders), joints hidden in the cracks; 2 small skulls; LED candles; ferns; sticker for the 2 leaves') },
    { k: t('Poids visé', 'Target weight'), v: t('300 kg max au total, ossature comprise : crâne 110 kg, chaque pilier 45 kg', '300 kg max in total, frame included: skull 110 kg, each pillar 45 kg') },
    { k: t('Charge', 'Load'), v: t('100 kg appuyés sur un pilier ; un enfant (50 kg) pendu aux dents ou à une pommette ; battants claqués toute la journée : rien ne bouge, rien ne se décolle', '100 kg leaning on a pillar; a child (50 kg) hanging from the teeth or a cheekbone; leaves slammed all day: nothing moves, nothing comes loose') },
    { k: t('Fixation', 'Fixing'), v: t('Ossature acier boulonnée au mur par ancrages chimiques M12 (12 au moins), autour de la baie sans toucher le cadre de la porte ; le crâne pendu à l\'ossature ; piliers sur platine au sol (4 ancrages M10) et tenus au mur ; coques en mousse sculptée sous peau polyurée ou résine armée, vissées à l\'ossature ; rien ne porte sur les battants', 'Steel frame bolted to the wall with M12 chemical anchors (12 at least), around the opening without touching the door frame; the skull hung from the frame; pillars on a floor plate (4 M10 anchors) and tied to the wall; shells in carved foam under a polyurea skin or reinforced resin, screwed to the frame; nothing bears on the leaves') },
    { k: t('Électricité', 'Electrics'), v: t(`${NB} flammes LED 24 V vacillantes, câbles dans l'ossature, alimentation déportée hors de portée, sur l'éclairage du hall ; rien sur les battants`, `${NB} flickering 24 V LED flames, cables inside the frame, remote power supply out of reach, switched with the hall lighting; nothing on the leaves`) },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèles 3D de départ : crâne « Human Male Skull », Ruslan Gadzhiev (Sketchfab), CC BY 4.0, adapté : refondu en roche, le visage à ses proportions, le dôme tassé, la bouche élargie, les dents allongées ; roche « Rock Wall Scan », CommonSpence (Sketchfab), CC BY 4.0, recadrée et aplatie en bas-relief autour de la baie ; parois de la gorge du sticker « Rock wall scan in a waterfall environment », Nicholas Spidel (Sketchfab), CC BY 4.0 ; petits crânes « Alas, Poor Yorik », charles.woods (Sketchfab), CC BY 4.0 ; bougies « Melted Candles and Book Sculpt », POLYCOSM (Sketchfab), CC BY 4.0 ; fougères et textures de pierre, de mousse et de lichen : Poly Haven, CC0.', 'Starting 3D models: skull "Human Male Skull", Ruslan Gadzhiev (Sketchfab), CC BY 4.0, adapted: recast as rock, the face kept to its proportions, the dome lowered, the mouth widened, the teeth lengthened; rock "Rock Wall Scan", CommonSpence (Sketchfab), CC BY 4.0, cropped and flattened into low relief around the opening; throat walls of the sticker "Rock wall scan in a waterfall environment", Nicholas Spidel (Sketchfab), CC BY 4.0; small skulls "Alas, Poor Yorik", charles.woods (Sketchfab), CC BY 4.0; candles "Melted Candles and Book Sculpt", POLYCOSM (Sketchfab), CC BY 4.0; ferns and the stone, moss and lichen textures: Poly Haven, CC0.'),
    t(`Le sticker part en fichier d'impression (entree/sticker.png, ${BAIE} × ${DH}, un seul visuel coupé au battement) : vinyle mat imprimé et laminé, encre blanche fluorescente UV sur les dents ; à recaler aux battants réels, autour de la serrure et de la poignée, avant l'impression.`, `The sticker goes out as a print file (entree/sticker.png, ${BAIE} × ${DH}, one visual split at the meeting edge): printed and laminated matt vinyl, UV fluorescent white ink on the teeth; to be fitted to the real leaves, around the lock and the handle, before printing.`),
    t('Rien ne tient en équilibre : le crâne et la roche sont vissés à l\'ossature, chaque bougie vissée dans son replat, les petits crânes goujonnés au pied des piliers, les fougères piquées dans la roche et collées.', 'Nothing balances: the skull and the rock are screwed to the frame, each candle screwed into its ledge, the small skulls dowelled at the foot of the pillars, the ferns plugged into the rock and glued.'),
    t('Chaque flamme LED est dans une bougie en résine couleur cire : on voit la flamme, jamais la LED ; au fond des orbites, la lueur éclaire la pierre et laisse le fond noir.', 'Each LED flame sits in a wax-coloured resin candle: you see the flame, never the LED; deep in the sockets the glow lights the stone and leaves the back black.'),
    t(`Les ${DEG} libres contre chaque battant laissent passer un battant ouvert à 90° vers le hall : à la pose, la roche des piliers n'y entre pas, elle rentre dans le mur au bord de la baie.`, `The ${DEG} kept free next to each leaf let a leaf opened at 90° towards the hall pass: when fitting, the rock of the pillars stays out of it and returns into the wall at the edge of the opening.`),
    t('En option, les dents du bas peuvent se continuer au sol devant la porte, en peinture (idée de Seb) : non dessinées ici.', 'As an option, the lower teeth can continue onto the floor in front of the door, painted (Seb\'s idea): not drawn here.'),
    t(`Cotes données par Fun Galaxy : ${PLAF} au plus au-dessus du sol (1 500 libres au-dessus des portes), une baie de ${BAIE} à deux battants de ${BAIE / 2} qui s'ouvrent vers le hall, ${COTE} de décor de chaque côté.`, `Dimensions given by Fun Galaxy: ${PLAF} at most above the floor (1,500 free above the doors), a ${BAIE} opening with two ${BAIE / 2} leaves opening towards the hall, ${COTE} of decor on each side.`),
    t('À confirmer avant la fabrication : la matière et l\'épaisseur des battants, la place de la serrure, de la poignée et du ferme-porte, et si la porte est coupe-feu : le sticker doit alors garder son classement (avis du fabricant de la porte).', 'To confirm before production: the material and thickness of the leaves, where the lock, the handle and the door closer sit, and whether the door is a fire door: the sticker must then keep its rating (ask the door maker).'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    // face : la baie, ses deux côtés et la hauteur ; gauche : la profondeur ; dessus : les 70 libres contre les battants
    pads: { front: { l: 11, r: 11, t: 3, b: 11 }, left: { l: 3, r: 11, t: 3, b: 11 }, top: { l: 3, r: 3, t: 3, b: 18 } },
    dims: {
      front: [dim.below(-X2, -X0, 0), dim.below(-X0, X0, 0), dim.below(X0, X2, 0), dim.right(0, HAUT, 0), dim.left(0, DH, 0),
        dim.tag(1, ...on('front', 'crane', 0.5, 0.85)), dim.tag(2, ...on('front', 'dents', 0.5, 0.3)), dim.tag(3, ...on('front', 'oeil_g', 0.5, 0.5)),
        dim.tag(4, ...on('front', 'roche', 0.06, 0.82)), dim.tag(5, ...on('front', 'cote_d', 0.5, 0.45), 'bottom'), dim.tag(8, ...on('front', 'petit_crane', 0.5, 0.5), 'bottom'),
        dim.tag(9, ...on('front', 'battant_g', 0.35, 0.4), 'bottom')],
      left: [dim.below(0, PROF, 0), dim.right(0, P.box('left')[3], 0)],
      // les 70 libres sur un second rang : au premier, leur chiffre tombait sur la ligne de la baie
      top: [dim.below(-X2, -X1, 0), dim.below(-X0, X0, 0), dim.below(X1, X2, 0), dim.below(-X1, -X0, 1), dim.below(X0, X1, 1)],
    },
  }),
  paint: {
    views: ['front'],
    zones: [
      Z('P1', ['rock'], '#8f877a', '#121212', 'Roche et crâne', 'Rock and skull', t('pierre grise brune, strates et fissures : le massif et le crâne', 'grey-brown stone, strata and cracks: the rock mass and the skull'), t('reste sombre', 'stays dark'), t('fond gris brun au pistolet, jus brun noir dans les fissures et les creux, coulures noires sous les orbites et le nez, brossage à sec gris clair sur les arêtes', 'grey-brown base airbrushed, brown-black wash in the cracks and hollows, black streaks below the sockets and the nose, light grey dry brush on the edges'), t('mat', 'matt')),
      Z('P2', ['moss'], '#5d6b34', '#3dff6e', 'Mousse et lichen', 'Moss and lichen', t('mousse vert olive sur les replats, lichen gris vert en plaques', 'olive green moss on the ledges, grey-green lichen in patches'), t('vert fluo : la mousse s\'allume', 'fluorescent green: the moss lights up'), t('mousse synthétique ignifugée collée sur les replats, glacis vert olive, pointes de vert fluo UV au pinceau sec ; lichen au pochoir', 'flame-retardant synthetic moss bonded on the ledges, olive green glaze, touches of UV green by dry brush; lichen stencilled'), t('mat', 'matt')),
      Z('P3', ['teeth'], '#c9bc9e', '#f4f6ff', 'Dents', 'Teeth', t('os vieilli : les dents du haut et leur gencive de pierre', 'aged bone: the upper teeth and their stone gum'), t('blanc lumineux : les dents s\'allument', 'bright white: the teeth light up'), t('blanc os au pistolet, jus brun entre les dents et au collet, blanc fluo UV au pinceau sec', 'bone white airbrushed, brown wash between the teeth and at the neck, UV white by dry brush'), t('satiné', 'satin')),
      Z('P4', ['sockets'], '#14110f', '#0c0b09', 'Fond des orbites, du nez et de la bouche', 'Back of the sockets, the nose and the mouth', t('noir brun : le fond des orbites et du nez, le mur entre la roche et la porte, l\'embrasure', 'brown-black: the back of the sockets and the nose, the wall between the rock and the door, the reveal'), t('reste noir', 'stays black'), t('noir brun mat, dégradé vers le gris au bord', 'matt brown-black, graded to grey at the rim'), t('mat', 'matt')),
      Z('P5', ['wax'], '#d6c9a8', '#1a1712', 'Bougies', 'Candles', t('cire ivoire fondue, coulures sur la pierre ; flammes LED ambrées', 'melted ivory wax, runs over the stone; amber LED flames'), t('pas de peinture UV : la cire reste éteinte, seule la flamme brille', 'no UV paint: the wax stays dark, only the flame shines'), t('bougies LED en résine teintée cire dans la masse, coulures moulées avec elles', 'LED candles in resin tinted wax colour through, runs moulded with them'), t('satiné', 'satin')),
      Z('P6', ['fern'], '#3f6b2a', '#2bff5a', 'Fougères', 'Ferns', t('fougères vertes', 'green ferns'), t('vert fluo', 'fluorescent green'), t('fougères artificielles ignifugées, glacis vert sombre au cœur', 'flame-retardant artificial ferns, dark green glaze at the heart'), t('mat', 'matt')),
      Z('P7', ['bone'], '#cbbd98', '#f4f6ff', 'Petits crânes', 'Small skulls', t('os jauni, crasse au fond des orbites et des sutures', 'yellowed bone, grime deep in the sockets and the sutures'), t('blanc lumineux', 'bright white'), t('résine moulée, blanc os au pistolet, jus brun, blanc fluo UV au pinceau sec', 'moulded resin, bone white airbrushed, brown wash, UV white by dry brush'), t('mat', 'matt')),
      Z('P8', ['sticker'], '#2a1d16', '#f4f6ff', 'Sticker des battants', 'Leaf sticker', t('impression numérique : la gorge noire, ses parois de pierre, la mâchoire du bas et ses dents, les bougies du fond', 'digital print: the black throat, its stone walls, the lower jaw and its teeth, the candles further in'), t('les dents du bas, en blanc fluo, s\'allument', 'the lower teeth, in fluorescent white, light up'), t('vinyle mat imprimé, encre blanche fluorescente UV sur les dents, laminé anti-rayures', 'printed matt vinyl, UV fluorescent white ink on the teeth, anti-scratch laminate'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'entree/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes, le mur et sa baie pour la situer', 'Target: the piece rendered in 3D at our dimensions, with the wall and its opening to place it'), credit: 'Fun Galaxy Factory, Blender ; Sketchfab : Ruslan Gadzhiev, CommonSpence, Nicholas Spidel, charles.woods, POLYCOSM', lic: t('CC BY 4.0 ; fougères et textures Poly Haven CC0', 'CC BY 4.0; ferns and textures Poly Haven CC0') },
    more: [],
    take: [
      t('Le crâne de pierre posé dans la roche, sa bouche ouverte pour entrer, les dents du haut au-dessus du passage (le rocher-crâne montré par Seb).', 'The stone skull set in the rock, its mouth open to walk in, the upper teeth above the passage (the skull rock Seb showed).'),
      t('Des feux de chaque côté : ici des bougies, au fond des orbites et dans la roche.', 'Fires on each side: here candles, deep in the sockets and in the rock.'),
    ],
    better: [
      t('Une vraie roche, scannée, et un crâne sculpté refondu en pierre : pas un jouet en blocs.', 'Real, scanned rock and a sculpted skull recast in stone: not a block toy.'),
      t(`Tout tient dans ${COTE} de chaque côté et sous les ${PLAF} ; les battants s'ouvrent librement, la gorge est imprimée dessus.`, `Everything fits within ${COTE} on each side and below the ${PLAF}; the leaves open freely, the throat is printed on them.`),
      t('Sous UV, les dents, la mousse et les petits crânes s\'allument ; la roche reste sombre.', 'Under UV the teeth, the moss and the small skulls glow; the rock stays dark.'),
    ],
  },
};
