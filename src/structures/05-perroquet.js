// Pièce 05, le perroquet. Plan tiré de la 3D (tools/blender/scenes/perroquet.py) : l'ara rouge « Parrot » de
// SDPM Esare (Sketchfab, CC BY 4.0) à sa taille réelle, sur un perchoir en T (branche sèche Poly Haven, CC0,
// poteau tourné, ligature de chanvre) planté dans une souche aux racines étalées (Poly Haven, CC0). Garnie le 2026-10-27
// de ce que l'ara garde pour son capitaine : tricorne posé sur la souche, collier de perles volé, longue-vue, tas d'or,
// deux plumes tombées.
const V = require('../view3d');

const P = V.load('perroquet');
const { dim } = V;
const O = P.overall;
const barre = P.size('barre');
const poteau = P.size('poteau');
const souche = P.size('souche');
const virole = P.size('virole');
const at = (name, fx = 0.5, fz = 0.5, key = 'front') => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fz]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';
const AXB = P.val('axe_barre');
const TOP = AXB + 31;                    // dessus de la barre : axe + rayon au milieu (Ø 62)
const HAUT = P.box('front', 'ara')[3];

module.exports = {
  id: '05', key: 'perroquet', size: 'M',
  name: { fr: 'Perroquet sur perchoir', en: 'Parrot on a perch' },
  intro: {
    fr: "Un ara rouge grandeur réelle, 840 mm du bec au bout de la queue, sculpté plume par plume, posé sur un perchoir en T : une vraie branche sèche ligaturée au chanvre sur un poteau tourné, planté dans une souche aux racines étalées. Il garde les affaires de son capitaine : le tricorne posé de travers sur la souche contre le poteau, un collier de perles volé pendu au bout de la barre, une longue-vue à moitié tirée couchée au pied, son petit tas de pièces d'or et deux plumes tombées. Il se pose au départ d'un trou ou au bord d'une piste, à hauteur des yeux d'un enfant. Sous la lumière noire, le rouge, le jaune et le bleu fluo en font la pièce la plus vive de la salle ; les perles s'allument en blanc, l'or en jaune.",
    en: 'A life-size scarlet macaw, 840 mm from beak to tail tip, sculpted feather by feather, sitting on a T-perch: a real dry branch lashed with hemp onto a turned post, set in a tree stump with spreading roots. It guards its captain\'s things: the tricorn set askew on the stump against the post, a stolen pearl necklace hanging from the bar end, a half-drawn spyglass lying at the foot, its little heap of gold coins and two fallen feathers. It stands at a hole start or beside a lane, at a child\'s eye level. Under blacklight the fluorescent red, yellow and blue make it the brightest piece in the room; the pearls glow white, the gold yellow.',
  },
  overall: O,
  details: [
    t(`Ara rouge (Ara macao) grandeur réelle : 840 du bec au bout de la queue, tête à ${HAUT} du sol`, `Scarlet macaw (Ara macao), life size: 840 beak to tail tip, head ${HAUT} above the floor`),
    t('Longue queue rouge et bleue, plus longue que le corps, qui pend derrière la barre', 'Long red and blue tail, longer than the body, hanging behind the bar'),
    t('Bec crème et noir, joue blanche nue, œil et doigts sculptés juste', 'Cream and black beak, bare white cheek, eye and toes sculpted true'),
    t(`Barre en branche sèche, L ${barre.W}, Ø 62 au milieu, axe à ${AXB}, dessus à ${TOP}`, `Dry branch bar, L ${barre.W}, Ø 62 at mid-length, axis at ${AXB}, top at ${TOP}`),
    t('Ligature croisée et surliure de ligne de chanvre au T', 'Cross lashing and hemp-line whipping at the T'),
    t(`Poteau tourné Ø ${poteau.L}, bois grisé`, `Turned post Ø ${poteau.L}, greyed wood`),
    t(`Virole de bois Ø ${virole.L} au pied du poteau`, `Ø ${virole.L} wooden collar at the post foot`),
    t(`Souche de bois flotté ${souche.L} × ${souche.W} × ${souche.H}, racines au sol, lestée`, `Driftwood stump ${souche.L} × ${souche.W} × ${souche.H}, roots on the floor, ballasted`),
    t('Tricorne du capitaine, 400 de large, posé de travers sur la souche contre le poteau', 'The captain\'s tricorn, 400 wide, set askew on the stump against the post'),
    t('Collier de perles volé, perles Ø 11, passé au bout de la barre : une boucle de 120 qui pend', 'Stolen pearl necklace, Ø 11 pearls, over the bar end: a 120 loop hanging down'),
    t('Longue-vue à moitié tirée, L 320, Ø 52, couchée au pied de la souche', 'Half-drawn spyglass, L 320, Ø 52, lying at the foot of the stump'),
    t('Sur la souche : tas de pièces d\'or 270 × 210, H 60, une pile de 6 pièces, deux plumes tombées (rouge L 170, bleue L 130)', 'On the stump: heap of gold coins 270 × 210, H 60, a stack of 6 coins, two fallen feathers (red L 170, blue L 130)'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Éléments', 'Parts'), v: t('3 : ara, perchoir (barre et poteau), souche ; tricorne, longue-vue, tas d\'or, pile et plumes moulés avec la souche ; collier de perles figé sur la barre', '3: macaw, perch (bar and post), stump; tricorn, spyglass, gold heap, stack and feathers moulded with the stump; pearl necklace fixed on the bar') },
    { k: t('Poids visé', 'Target weight'), v: t('45 kg max, dont 20 kg de lest dans la souche', '45 kg max, including 20 kg ballast in the stump') },
    { k: t('Charge', 'Load'), v: t('Un enfant de 50 kg suspendu à la barre du perchoir ; 100 kg appuyés sur la souche ; perroquet goujonné sur la barre ; tricorne, longue-vue et tas en résine pleine : rien de fin à casser ; collier tiré à 30 kg sans s\'arracher', 'A 50 kg child hanging from the perch bar; 100 kg leaning on the stump; parrot dowelled onto the bar; tricorn, spyglass and heap in solid resin: nothing thin to break; necklace pulled at 30 kg without tearing off') },
    { k: t('Fixation', 'Fixing'), v: t('Poteau en tube acier Ø 60 soudé sur une platine 500 × 500 × 12 noyée sous la souche lestée, 4 chevilles chimiques M12 dans la dalle ; tricorne, longue-vue et tas moulés avec la souche ; collier sur câble inox rigide noyé dans la barre', 'Post in Ø 60 steel tube welded to a 500 × 500 × 12 plate buried under the ballasted stump, 4 M12 chemical anchors into the slab; tricorn, spyglass and heap moulded with the stump; necklace on a rigid stainless cable cast into the bar') },
    { k: t('Électricité', 'Electrics'), v: t('Aucune', 'None') },
    { k: t('Quantité', 'Quantity'), v: t('1, chiffrer aussi 2', '1, also quote 2') },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèles 3D de départ : « Parrot », SDPM Esare (Sketchfab), CC BY 4.0, mis à l\'échelle et posé sur le perchoir ; tricorne « Tricorn hat lowpoly », Aartee (Sketchfab), CC BY 4.0, épaissi. Branche « Dry Branches Medium 01 » et souche « Tree Stump 01 », Poly Haven, CC0. Doublons : photos de pièces du Smithsonian, domaine public. Collier, longue-vue et plumes modelés pour la pièce.', 'Starting 3D models: "Parrot", SDPM Esare (Sketchfab), CC BY 4.0, scaled and set on the perch; tricorn "Tricorn hat lowpoly", Aartee (Sketchfab), CC BY 4.0, thickened. "Dry Branches Medium 01" branch and "Tree Stump 01" stump, Poly Haven, CC0. Doubloons: photos of Smithsonian coins, public domain. Necklace, spyglass and feathers modelled for the piece.'),
    t('Âme acier : tube Ø 60 de la platine au haut du poteau, tube 25 × 25 dans la barre ; l\'ara tient par 2 tiges M8 noyées dans les pattes, il ne s\'arrache pas.', 'Steel core: Ø 60 tube from the plate to the post top, 25 × 25 tube in the bar; the macaw is held by 2 M8 rods cast into the legs and cannot be pulled off.'),
    t('Bec, griffes et bouts de plumes arrondis R 3 au moins : rien de pointu à hauteur d\'yeux.', 'Beak, claws and feather tips rounded R 3 at least: nothing sharp at eye level.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 24, r: 24, t: 14, b: 25 }, left: { l: 10, r: 20, t: 14, b: 25 }, top: { l: 12, r: 20, t: 8, b: 18 } },
    dims: {
      front: [
        dim.below(P.box('front', 'souche')[0], P.box('front', 'souche')[2], 0),
        dim.above(P.box('front', 'ara')[0], P.box('front', 'ara')[2], 0),
        dim.left(0, AXB, 0),
        dim.left(0, souche.H, 1),
        dim.right(0, P.box('front')[3], 0),
        dim.tag(1, ...at('ara', 0.62, 0.62)),
        dim.tag(2, ...at('ara', 0.12, 0.15)),
        dim.tag(3, ...at('ara', 0.93, 0.86)),
        dim.tag(4, ...at('barre', 0.75, 0.6)),
        dim.tag(6, ...at('poteau', 0.5, 0.45), 'bottom'),
        dim.tag(8, ...at('souche', 0.8, 0.4), 'bottom'),
        dim.tag(9, ...at('tricorne', 0.3, 0.6)),
        dim.tag(11, ...at('longue_vue', 0.5, 0.5), 'bottom'),
        dim.tag(12, ...at('tas', 0.6, 0.6), 'bottom'),
      ],
      left: [
        dim.above(P.box('left', 'barre')[0], P.box('left', 'barre')[2], 0),
        dim.below(P.box('left', 'souche')[0], P.box('left', 'souche')[2], 0),
        dim.tag(5, ...at('ligature', 0.5, 0.2, 'left'), 'bottom'),
        dim.tag(7, ...at('virole', 0.6, 0.5, 'left'), 'bottom'),
        dim.tag(10, ...at('collier', 0.5, 0.3, 'left'), 'bottom'),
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
      Z('P1', ['red'], '#c8202a', '#ff2a3a', 'Plumage rouge : tête, poitrine, dos ; plume tombée', 'Red plumage: head, breast, back; fallen feather', t('rouge vif d\'ara', 'scarlet macaw red'), t('rouge fluo', 'fluorescent red'), t('rouge fluo UV sur sous-couche blanche, chaque plume ombrée au glacis carmin', 'UV red over a white base coat, each feather shaded with a crimson glaze'), t('satiné', 'satin')),
      Z('P2', ['yellow'], '#f2b822', '#ffe94a', 'Couvertures des ailes', 'Wing coverts', t('jaune d\'or, pointes vertes', 'golden yellow, green tips'), t('jaune fluo', 'fluorescent yellow'), t('jaune fluo UV, pointes au vert transparent', 'UV yellow, tips in transparent green'), t('satiné', 'satin')),
      Z('P3', ['blue'], '#1f5fbf', '#3a8cff', 'Rémiges et queue ; plume tombée', 'Flight feathers and tail; fallen feather', t('bleu outremer', 'ultramarine blue'), t('bleu fluo', 'fluorescent blue'), t('bleu fluo UV sur sous-couche blanche, rachis plus foncés', 'UV blue over a white base coat, darker shafts'), t('satiné', 'satin')),
      Z('P4', ['cheek'], '#efe6dc', '#f4f4ff', 'Joue nue', 'Bare cheek', t('blanc rosé', 'pinkish white'), t('blanc lumineux', 'bright white'), t('blanc azuré UV, fines rides de plumes au gris', 'UV optical white, fine feather lines in grey'), t('mat', 'matt')),
      Z('P5', ['beak'], '#d9cbb0', '#120f0c', 'Bec et pattes', 'Beak and feet', t('bec corne et noir, pattes gris foncé', 'horn and black beak, dark grey feet'), t('ne fluoresce pas', 'no fluorescence'), t('corne au glacis, mandibule inférieure noire, pattes écailleuses au gris', 'glazed horn, black lower mandible, scaly feet in grey'), t('satiné', 'satin')),
      Z('P6', ['wood', 'stump'], '#7a6a58', '#0c0b0a', 'Barre, poteau et souche', 'Bar, post and stump', t('bois sec grisé ; souche en bois flotté gris brun', 'grey dry wood; grey-brown driftwood stump'), t('reste sombre', 'stays dark'), t('glacis gris brun dans le fil, gerces marquées ; mousse sèche vert olive dans les creux de la souche', 'grey-brown glaze in the grain, marked checks; dry olive-green moss in the stump hollows'), t('mat', 'matt')),
      Z('P7', ['hat'], '#141210', '#060607', 'Tricorne', 'Tricorn', t('noir usé', 'worn black'), t('disparaît dans le noir', 'disappears in the dark'), t('noir mat, arêtes frottées au gris', 'matt black, edges rubbed grey'), t('mat', 'matt')),
      Z('P8', ['pearl'], '#ece6da', '#f4f4ff', 'Perles', 'Pearls', t('blanc nacré', 'pearly white'), t('blanc lumineux', 'bright white'), t('blanc nacré UV, reflets irisés au glacis', 'UV pearly white, iridescent glaze highlights'), t('brillant', 'gloss')),
      Z('P9', ['gold'], '#c9a13b', '#f0ff3a', 'Pièces d\'or', 'Gold coins', t('or métallisé, creux brunis', 'metallic gold, darkened hollows'), t('jaune fluo', 'fluorescent yellow'), t('or métallisé, glacis jaune fluo UV', 'metallic gold, UV yellow glaze'), t('satiné', 'satin')),
      Z('P10', ['brass'], '#b8893a', '#0f0d0b', 'Longue-vue', 'Spyglass', t('tubes de laiton, corps gainé de cuir brun', 'brass tubes, body sheathed in brown leather'), t('reste sombre', 'stays dark'), t('laiton métallisé vieilli, cuir brun mat', 'aged metallic brass, matt brown leather'), t('satiné', 'satin')),
    ],
  },
  refs: {
    hero: { src: B + 'perroquet/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; ara « Parrot » : SDPM Esare, Sketchfab ; tricorne : Aartee, Sketchfab', lic: 'CC BY 4.0' },
    more: [
      { src: B + 'perroquet/gros-plan-blanc.png', tag: 'R2', cap: t('Gros plan : plumage, bec et prise des doigts', 'Close-up: plumage, beak and toe grip'), credit: 'Fun Galaxy Factory, Blender ; ara : SDPM Esare', lic: 'CC BY 4.0' },
      { src: 'https://natureworks.com.au/wp-content/uploads/2025/03/Scarlet-Macaw-showing-side-view-190159-100cm-wall-decor-V3.jpg', tag: 'R3', cap: t('Natureworks : ara rouge en stratifié, le niveau visé', 'Natureworks: fibreglass scarlet macaw, the level we aim at'), credit: 'natureworks.com.au', lic: 'catalogue fabricant' },
      { src: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a2/Scarlet_macaw_at_Cougar_Mountain_Zoological_Park.jpg/1920px-Scarlet_macaw_at_Cougar_Mountain_Zoological_Park.jpg', tag: 'R4', cap: t('Vrai ara rouge sur son perchoir', 'Real scarlet macaw on its perch'), credit: 'Wikimedia Commons', lic: 'CC0' },
    ],
    take: [
      t('Un vrai ara rouge, plumage sculpté plume par plume (modèle de SDPM Esare, CC BY).', 'A real scarlet macaw, plumage sculpted feather by feather (SDPM Esare model, CC BY).'),
      t('La longue queue, plus longue que le corps, et les couleurs vraies de l\'ara vivant (R4).', 'The long tail, longer than the body, and the true colours of the living bird (R4).'),
      t('Les aplats francs rouge, jaune, bleu d\'une pièce de fabricant (R3).', 'The clean red, yellow and blue fields of a manufacturer\'s piece (R3).'),
    ],
    better: [
      t(`Grandeur réelle (840 du bec à la queue), sur un perchoir en T de ${TOP} planté dans une souche.`, `Life size (840 beak to tail), on a ${TOP} T-perch set in a stump.`),
      t('Un ara vrai, pas un dessin animé : œil, bec et doigts justes ; la barre est une vraie branche.', 'A true macaw, not a cartoon: correct eye, beak and toes; the bar is a real branch.'),
      t('Sous UV, le rouge, le jaune et le bleu fluo en font la pièce la plus vive de la salle ; les perles et l\'or s\'allument autour.', 'Under UV the fluorescent red, yellow and blue make it the brightest piece in the room; the pearls and the gold glow around it.'),
      t('L\'ara garde les affaires de son capitaine : tricorne, collier volé, longue-vue et tas d\'or racontent l\'histoire à hauteur d\'enfant.', 'The macaw guards its captain\'s things: tricorn, stolen necklace, spyglass and gold heap tell the story at child height.'),
    ],
  },
};
