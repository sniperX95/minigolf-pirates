// Pièce 09, le capitaine squelette (v2, 2026-10-27). Plan tiré de la 3D (tools/blender/scenes/squelette.py) : un vrai
// squelette d'anatomie (diegoluga, Sketchfab, CC BY) posé os par os, assis sur une caisse de bord, le coude sur un
// tonnelet et la bouteille de rhum en main, l'autre main à plat sur la caisse à côté de sa hanche ; veste galonnée,
// culotte déchirée, tricorne, bandeau ; coffre ouvert plein d'or à ses pieds. La v1 (le capitaine de jeu de ShadowCoffee)
// a été refusée par Movsar le 2026-10-27, « super buggée, mal faite, moche, j'aime pas la DA » ; sur la v2, le même jour,
// la caisse raccourcie (« trop d'espace vide sur son banc »), le pistolet et le sabre retirés.
const V = require('../view3d');

const P = V.load('squelette');
const { dim } = V;
const O = P.overall;
const caisse = P.size('caisse'), tonnelet = P.size('tonnelet'), coffre = P.size('coffre');
const CRANE = P.val('crane'), ASSISE = P.val('assise');
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const NW = 'https://natureworks.com.au/wp-content/uploads/';

module.exports = {
  id: '09', key: 'squelette', size: 'M',
  name: { fr: 'Capitaine squelette', en: 'Skeleton captain' },
  intro: {
    fr: `Un capitaine pirate réduit à ses os, assis sur sa caisse de bord : le coude droit sur un tonnelet, la main autour d'une bouteille de rhum, la main gauche à plat sur la caisse à côté de sa hanche, sa lanterne juste après. Il tourne la tête vers elle et rit, la mâchoire ouverte. Tricorne galonné d'or, bandeau sur l'œil, veste rouge sombre ouverte sur les côtes, galons et boutons d'or, culotte déchirée au genou, ceinture de cuir à boucle d'or. À ses pieds, un coffre ouvert plein d'or et des pièces tombées sur le pont. Taille d'homme assis, crâne à ${CRANE} du sol. Sous la lumière noire, les os s'allument en blanc, l'or et les galons en jaune, la bouteille en vert ; la veste reste sombre.`,
    en: `A pirate captain reduced to his bones, sitting on his sea chest: right elbow on a small keg, the hand round a rum bottle, the left hand flat on the chest beside his hip, his lantern just past it. He turns his head toward it and laughs, jaw open. Gold-braided tricorn, eyepatch, dark red coat open on the ribs, gold braid and buttons, breeches torn at the knee, leather belt with a gold buckle. At his feet an open chest full of gold and coins fallen on the deck. Man-size seated, skull ${CRANE} above the floor. Under blacklight the bones glow white, the gold and the braid yellow, the bottle green; the coat stays dark.`,
  },
  overall: O,
  details: [
    t(`Squelette d'homme aux proportions vraies, assis, crâne à ${CRANE} du sol, mâchoire ouverte, tête tournée vers sa lanterne`, `Man's skeleton with true proportions, seated, skull ${CRANE} above the floor, jaw open, head turned toward his lantern`),
    t('Tricorne noir galonné d\'or, bandeau de cuir noir sur l\'œil gauche', 'Black tricorn with gold braid, black leather eyepatch on the left eye'),
    t('Veste rouge sombre ouverte sur les côtes, galons et boutons d\'or devant, manches au coude, bas en lambeaux', 'Dark red coat open on the ribs, gold braid and buttons at the front, elbow-length sleeves, tattered hem'),
    t('Culotte sombre déchirée sous le genou, accrocs sur la cuisse et au genou ; tibias et pieds osseux à plat sur le pont', 'Dark breeches torn below the knee, rips on the thigh and the knee; bony shins and feet flat on the deck'),
    t('Ceinture de cuir à boucle dorée', 'Leather belt with a gold buckle'),
    t(`Coude droit sur un tonnelet H ${tonnelet.H}, main droite autour d'une bouteille de rhum posée sur le fond`, `Right elbow on a small keg H ${tonnelet.H}, right hand round a rum bottle standing on its head`),
    t(`Main gauche à plat sur la caisse à côté de sa hanche, assise à ${ASSISE}`, `Left hand flat on the chest beside his hip, seat at ${ASSISE}`),
    t(`Caisse de bord ${caisse.L} × ${caisse.W} × ${caisse.H}, coins de laiton, poignées de corde ; lanterne au bout, juste après sa main`, `Sea chest ${caisse.L} × ${caisse.W} × ${caisse.H}, brass corners, rope handles; lantern at the end, just past his hand`),
    t(`Coffre ouvert ${coffre.L} × ${coffre.W} plein de pièces d'or, pièces et piles tombées sur le pont`, `Open chest ${coffre.L} × ${coffre.W} full of gold coins, coins and stacks fallen on the deck`),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Éléments', 'Parts'), v: t('5 : capitaine d\'un bloc (os, habits, tricorne) ; caisse avec la lanterne ; tonnelet avec la bouteille ; coffre avec son or ; pont avec les pièces tombées', '5: captain in one block (bones, clothes, tricorn); sea chest with the lantern; keg with the bottle; treasure chest with its gold; deck with the fallen coins') },
    { k: t('Poids visé', 'Target weight'), v: t('140 kg max', '140 kg max') },
    { k: t('Charge', 'Load'), v: t('Un enfant de 50 kg assis sur son genou pour la photo ; 100 kg appuyés sur ses épaules, son crâne ou son tricorne ; un enfant de 50 kg suspendu à son bras ; 50 kg tirés sur la bouteille ou la lanterne', 'A 50 kg child sitting on his knee for the photo; 100 kg leaning on his shoulders, skull or tricorn; a 50 kg child hanging from his arm; 50 kg pulled on the bottle or the lantern') },
    { k: t('Fixation', 'Fixing'), v: t('Âme acier du bassin au pont à travers la caisse, prolongée dans les fémurs ; bras droit en appui sur le tonnelet et main gauche sur la caisse : aucun membre libre ; caisse, tonnelet et coffre boulonnés au pont ; bouteille goujonnée au tonnelet et prise dans la main ; pièces collées dans l\'or ; lanterne vissée sur la caisse ; pont chevillé dans la dalle, 6 chevilles chimiques M10', 'Steel core from the pelvis to the deck through the chest, carried on into the thigh bones; right arm resting on the keg and left hand on the chest: no free limb; sea chest, keg and treasure chest bolted to the deck; bottle dowelled to the keg and held in the hand; coins bonded into the gold; lantern screwed onto the chest; deck anchored into the slab, 6 M10 chemical anchors') },
    { k: t('Électricité', 'Electrics'), v: t('Option : flamme LED 24 V dans la lanterne ; LED rouge 24 V dans l\'orbite libre ; câble dans la caisse, alimentation déportée', 'Option: 24 V LED flame in the lantern; 24 V red LED in the free eye socket; cable through the chest, remote power supply') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèles 3D de départ : squelette « Skeleton », Diego Luján García (Sketchfab), CC BY 4.0, adapté : reposé os par os assis, mis à taille d\'homme, mâchoire ouverte, os repeints en os vieilli ; tricorne « Tricorn hat lowpoly », Aartee (Sketchfab), CC BY 4.0, adapté : épaissi, galon ajouté. Caisse « Wooden Crate 02 » (marquage repeint, raccourcie), tonnelet « Wine Barrel 01 », coffre « Treasure Chest », lanterne « Wooden Lantern 01 », bordages : Poly Haven, CC0. Doublons : photos de pièces du Smithsonian, domaine public. Habits, bouteille, bandeau et ceinture modelés pour la pièce.', 'Starting 3D models: skeleton "Skeleton", Diego Luján García (Sketchfab), CC BY 4.0, adapted: re-posed bone by bone seated, scaled to man size, jaw opened, bones repainted as aged bone; tricorn "Tricorn hat lowpoly", Aartee (Sketchfab), CC BY 4.0, adapted: thickened, braid added. Crate "Wooden Crate 02" (stencil painted out, shortened), keg "Wine Barrel 01", chest "Treasure Chest", lantern "Wooden Lantern 01", planking: Poly Haven, CC0. Doubloons: photos of Smithsonian coins, public domain. Clothes, bottle, eyepatch and belt modelled for the piece.'),
    t('Les os, les habits, les mains et le tricorne sont une seule pièce : aucun doigt, aucune côte ni aucun os démontable.', 'Bones, clothes, hands and tricorn are one piece: no finger, rib or bone can come off.'),
    t('Rien ne tient en équilibre : le capitaine porte sur la caisse, le coude sur le tonnelet, la main gauche sur la caisse ; la bouteille est prise dans la main et goujonnée au tonnelet.', 'Nothing balances: the captain bears on the chest, his elbow on the keg, his left hand on the chest; the bottle is held in the hand and dowelled to the keg.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 18, r: 3, t: 3, b: 11 }, left: { l: 3, r: 11, t: 3, b: 11 }, top: { l: 3, r: 3, t: 3, b: 3 } },
    dims: {
      front: [
        dim.below(P.box('front')[0], P.box('front')[2], 0),
        dim.left(0, ASSISE, 0),
        dim.left(0, CRANE, 1),
      ],
      left: [dim.below(P.box('left')[0], P.box('left')[2], 0), dim.right(0, P.box('left')[3], 0)],
      top: [],
    },
  }),
  paint: {
    views: ['front'],
    zones: [
      Z('P1', ['bone'], '#d9ccb0', '#f2f4ff', 'Os', 'Bones', t('os vieilli, ivoire', 'aged bone, ivory'), t('blanc lumineux', 'bright white'), t('blanc os au pistolet, jus brun dans les jointures, les orbites et les creux, blanc fluo UV au pinceau sec', 'bone white airbrushed, brown wash in the joints, sockets and hollows, UV white by dry brush'), t('satiné', 'satin')),
      Z('P2', ['coat'], '#4a1016', '#140708', 'Veste', 'Coat', t('rouge sombre, drap usé', 'dark red, worn cloth'), t('reste sombre', 'stays dark'), t('rouge sombre au pistolet, plis éclaircis, bords effilochés noircis', 'dark red airbrushed, lightened folds, darkened frayed edges'), t('mat', 'matt')),
      Z('P3', ['gold'], '#b08a35', '#f0ff3a', 'Galons, boutons, boucle, or', 'Braid, buttons, buckle, gold', t('or patiné : galons, boutons, boucle, pièces, coins de laiton de la caisse', 'weathered gold: braid, buttons, buckle, coins, brass corners of the chest'), t('jaune fluo', 'fluorescent yellow'), t('or métallisé, glacis jaune fluo UV transparent, creux brunis', 'metallic gold, transparent UV yellow glaze, darkened recesses'), t('satiné', 'satin')),
      Z('P4', ['pants'], '#1b1d26', '#08080c', 'Culotte', 'Breeches', t('bleu nuit presque noir, toile usée', 'near-black navy, worn canvas'), t('disparaît dans le noir', 'disappears in the dark'), t('bleu nuit au pistolet, plis éclaircis au gris', 'navy airbrushed, folds lightened in grey'), t('mat', 'matt')),
      Z('P5', ['black'], '#141210', '#060607', 'Tricorne, bandeau', 'Tricorn, eyepatch', t('noir usé ; bandeau en cuir noir', 'worn black; black leather eyepatch'), t('disparaît dans le noir', 'disappears in the dark'), t('noir mat, arêtes frottées au gris', 'matt black, edges rubbed grey'), t('mat', 'matt')),
      Z('P6', ['leather'], '#3a2414', '#0e0a08', 'Ceinture', 'Belt', t('cuir brun foncé', 'dark brown leather'), t('reste sombre', 'stays dark'), t('brun au pistolet, patine noire, arêtes éclaircies', 'brown airbrushed, black patina, lightened edges'), t('satiné', 'satin')),
      Z('P7', ['glass'], '#16301d', '#39ff6a', 'Bouteille', 'Bottle', t('verre vert bouteille, étiquette parchemin, bouchon liège', 'bottle-green glass, parchment label, cork stopper'), t('vert fluo : la bouteille luit', 'fluorescent green: the bottle glows'), t('vert transparent sur résine, glacis vert fluo UV, étiquette ocre pâle', 'transparent green on resin, UV green glaze, pale ochre label'), t('brillant', 'gloss')),
      Z('P8', ['wood'], '#7a5536', '#0f0c09', 'Bois', 'Wood', t('chêne miel patiné : caisse, tonnelet, coffre, lanterne', 'weathered honey oak: sea chest, keg, treasure chest, lantern'), t('reste sombre', 'stays dark'), t('teinte chêne au pistolet, veinage brossé, arêtes usées au clair', 'oak stain airbrushed, brushed grain, edges worn lighter'), t('satiné', 'satin')),
      Z('P9', ['iron'], '#55504a', '#101014', 'Fers', 'Ironwork', t('fer noirci : cercles du tonnelet, ferrures du coffre, anse de la lanterne', 'blackened iron: keg hoops, chest straps, lantern handle'), t('ne fluoresce pas', 'does not glow'), t('noir graphite, arêtes frottées à l\'acier', 'graphite black, edges rubbed to steel'), t('satiné', 'satin')),
      Z('P10', ['deck', 'pitch'], '#6e6558', '#100e0c', 'Pont', 'Deck', t('bordé gris vieilli, coutures au brai', 'aged grey planking, pitch seams'), t('ne fluoresce pas', 'does not glow'), t('lavis gris clair dans le fil, brai noir brillant', 'light grey wash in the grain, glossy black pitch'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'squelette/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; squelette : « Skeleton », Diego Luján García, Sketchfab', lic: t('CC BY 4.0 ; caisse, tonnelet, coffre et accessoires Poly Haven CC0', 'CC BY 4.0; crate, keg, chest and props Poly Haven CC0') },
    more: [
      { src: NW + '2024/12/Pirate-forever-skeleton-sitting-on-barrel-with-beer-C-360-Side-view-V3.jpg', tag: 'R2', cap: t('Natureworks : squelette pirate assis, le niveau visé', 'Natureworks: seated pirate skeleton, the level we aim at'), credit: 'natureworks.com.au', lic: 'catalogue fabricant' },
      { src: NW + '2023/12/Pirate-Skeleton-Statue-Y.FJ_-scaled.jpg', tag: 'R3', cap: t('Natureworks : squelette pirate habillé, bandeau et bouteille', 'Natureworks: dressed pirate skeleton, eyepatch and bottle'), credit: 'natureworks.com.au', lic: 'catalogue fabricant' },
    ],
    take: [
      t('Le squelette assis des parcs (R2, R3) : habillé, bandeau, bouteille en main.', 'The seated skeleton of theme parks (R2, R3): dressed, eyepatch, bottle in hand.'),
      t('Un vrai squelette d\'anatomie, pas un squelette de jeu : les côtes, les mains et le crâne se lisent de près.', 'A real anatomical skeleton, not a game one: the ribs, the hands and the skull read up close.'),
    ],
    better: [
      t('On se fait photographier à côté de lui ou assis sur son genou : la pièce devient le coin photo du parcours.', 'People pose next to him or sitting on his knee: the piece becomes the photo spot of the course.'),
      t('Rien en équilibre, aucun membre libre : on peut s\'appuyer partout.', 'Nothing balanced, no free limb: you can lean on it anywhere.'),
    ],
  },
};
