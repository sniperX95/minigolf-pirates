// Pièce 11, la pieuvre géante. Plan tiré de la 3D (tools/blender/scenes/pieuvre.py) : une pieuvre à anneaux entière
// (« Tinkle the Blue Ring Octopus », joshpurple, Sketchfab, CC BY 4.0) assise sur un gros rocher en dôme, six bras couchés
// sur la roche et le sable, bouts enroulés, deux bras levés en crosse, un bras agrippé à un bloc plus petit devant.
const V = require('../view3d');

const P = V.load('pieuvre');
const { dim } = V;
const O = P.overall;
const sable = P.size('sable'), roc = P.size('rocher'), bloc = P.size('dalle'), oct = P.size('pieuvre');
const MANT = P.box('front', 'manteau')[3];                      // le haut du manteau
const LEVE = P.box('front', 'bras_leves')[3];                   // le haut des bras levés
const [bl, bc, bd] = [P.val('bras_long'), P.val('bras_court'), P.val('bras_d')];
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';

module.exports = {
  id: '11', key: 'pieuvre', size: 'L',
  name: { fr: 'Pieuvre géante', en: 'Giant octopus' },
  intro: {
    fr: "Une pieuvre géante entière, assise sur un gros rocher au bord de la piste : le manteau dressé, les yeux sur les joueurs, six bras qui coulent sur la roche jusqu'au sable et s'enroulent au bout, un bras agrippé à un bloc de roche, deux bras levés en crosse au-dessus du rocher. Une pieuvre à anneaux : violette, couverte d'anneaux turquoise, ventouses claires sous les bras. Rien ne tient en équilibre : le corps est boulonné au rocher, chaque bras couché touche la roche ou le sable sur toute sa longueur, les deux bras levés sont sur âme d'acier soudée au châssis. Sous la lumière noire, la peau s'allume en violet, les anneaux en cyan, le sable disparaît dans le noir.",
    en: 'A complete giant octopus sitting on a large rock beside the lane: mantle raised, eyes on the players, six arms flowing over the rock down to the sand and curling at the tip, one arm gripping a smaller boulder, two arms raised in crooks above the rock. A ringed octopus: violet, covered in turquoise rings, pale suckers under the arms. Nothing balances: the body is bolted to the rock, every lying arm touches the rock or the sand along its whole length, the two raised arms are on a steel core welded to the frame. Under blacklight the skin glows violet, the rings cyan, the sand disappears in the dark.',
  },
  overall: O,
  details: [
    t(`Banc de sable ${sable.L} × ${sable.W}, H ${sable.H}, bord en talus arrondi : le socle`, `Sand bank ${sable.L} × ${sable.W}, H ${sable.H}, rounded talus edge: the base`),
    t(`Rocher en dôme large ${roc.L} × ${roc.W}, H ${roc.H} : le corps de la pieuvre est assis dessus`, `Wide dome rock ${roc.L} × ${roc.W}, H ${roc.H}: the octopus body sits on it`),
    t(`Pieuvre entière ${oct.L} × ${oct.W}, manteau dressé jusqu'à H ${MANT}, les yeux tournés vers la piste`, `Complete octopus ${oct.L} × ${oct.W}, mantle raised up to H ${MANT}, eyes turned towards the lane`),
    t(`Six bras couchés sur la roche et le sable, de ${bc} à ${bl} de long, Ø ${bd} à la base, bouts enroulés en crosse`, `Six arms lying on the rock and the sand, ${bc} to ${bl} long, Ø ${bd} at the base, tips curled into crooks`),
    t(`Deux bras levés en crosse, jusqu'à H ${LEVE}`, `Two arms raised in crooks, up to H ${LEVE}`),
    t(`Un bras agrippé à un bloc de roche ${bloc.L} × ${bloc.W}, H ${bloc.H}, devant à gauche`, `One arm gripping a boulder ${bloc.L} × ${bloc.W}, H ${bloc.H}, front left`),
    t('Peau violette couverte d\'anneaux turquoise cernés de sombre, ventouses claires sous les bras', 'Violet skin covered in turquoise rings outlined in dark, pale suckers under the arms'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Pieuvre', 'Octopus'), v: t(`${oct.L} × ${oct.W}, bras de ${bc} à ${bl}, manteau à H ${MANT}, bras levés à H ${LEVE}`, `${oct.L} × ${oct.W}, arms ${bc} to ${bl}, mantle at H ${MANT}, raised arms at H ${LEVE}`) },
    { k: t('Éléments', 'Parts'), v: t('Banc de sable en 2 parties ; rocher ; corps et bras couchés en une coque ; 2 bras levés à part, boulonnés ; bloc de roche', 'Sand bank in 2 parts; rock; body and lying arms in one shell; 2 raised arms separate, bolted; boulder') },
    { k: t('Poids visé', 'Target weight'), v: t('320 kg max au total', '320 kg max in total') },
    { k: t('Charge', 'Load'), v: t('100 kg appuyés n\'importe où, assis sur le rocher ou sur un bras couché ; un enfant suspendu (50 kg) à un bras levé ; bouts de bras arrondis R 10 : rien de fin à portée', '100 kg leaning anywhere, sitting on the rock or on a lying arm; a hanging child (50 kg) on a raised arm; arm tips rounded R 10: nothing thin within reach') },
    { k: t('Fixation', 'Fixing'), v: t('Châssis acier sous le banc de sable, scellé à la dalle par 8 ancrages chimiques M12 ; rocher et corps boulonnés au châssis ; âme acier dans chaque bras ; bras levés sur tube acier Ø 42 soudé au châssis, réduit en rond plein Ø 20 dans la crosse ; bouts de bras collés au sable : rien ne se soulève', 'Steel frame under the sand bank, fixed to the slab with 8 M12 chemical anchors; rock and body bolted to the frame; steel core in every arm; raised arms on a Ø 42 steel tube welded to the frame, reduced to a Ø 20 solid bar in the crook; arm tips glued to the sand: nothing lifts') },
    { k: t('Électricité', 'Electrics'), v: t('Aucune ; option : spot UV 24 V caché derrière le rocher, vers les anneaux', 'None; option: 24 V UV spot hidden behind the rock, aimed at the rings') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèles 3D de départ : « Tinkle the Blue Ring Octopus », joshpurple (Sketchfab), CC BY 4.0, adapté : mise à l\'échelle, reposée os par os sur le rocher, nom peint effacé, violet approfondi. Rochers « Namaqualand Boulder 04 » (aplati) et « Namaqualand Boulder 02 », sable : Poly Haven, CC0.', 'Starting 3D models: "Tinkle the Blue Ring Octopus", joshpurple (Sketchfab), CC BY 4.0, adapted: scaling, reposed bone by bone on the rock, painted name removed, deeper violet. Rocks "Namaqualand Boulder 04" (flattened) and "Namaqualand Boulder 02", sand: Poly Haven, CC0.'),
    t('Les bras se moulent en résine pleine sur âme d\'acier, bouts arrondis (R 10 mini) : rien de fin à casser ni à piquer.', 'The arms are moulded in solid resin on a steel core, tips rounded (R 10 minimum): nothing thin to break or to prick.'),
    t('Le corps est assis sur le rocher, chaque bras couché touche la roche ou le sable sur toute sa longueur : rien ne flotte, rien ne tient en équilibre.', 'The body sits on the rock, every lying arm touches the rock or the sand along its whole length: nothing floats, nothing balances.'),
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
      Z('P1', ['skin'], '#4c3caf', '#9b3dff', 'Peau', 'Skin', t('violet franc, plus clair sous les bras', 'strong violet, paler under the arms'), t('violet fluo : la pieuvre s\'allume', 'fluorescent violet: the octopus lights up'), t('fond violet au pistolet, marbrures plus sombres au pinceau, dessous des bras éclairci', 'violet airbrushed base, darker mottling by brush, arm undersides lightened'), t('satiné', 'satin'), { baseLabel: t('Violet vif, hors RAL Classic : sur échantillon', 'Vivid violet, outside RAL Classic: match to sample') }),
      Z('P2', ['rings'], '#36c3d9', '#2de6ff', 'Anneaux', 'Rings', t('turquoise, cerné de sombre, cœur ocre', 'turquoise, outlined in dark, ochre centre'), t('cyan fluo : les anneaux s\'allument', 'fluorescent cyan: the rings light up'), t('anneaux au pochoir souple, liseré sombre au pinceau', 'rings by soft stencil, dark rim by brush'), t('brillant', 'gloss'), { baseLabel: t('Turquoise vif, hors RAL Classic : sur échantillon', 'Vivid turquoise, outside RAL Classic: match to sample') }),
      Z('P3', ['suckers'], '#d7cdee', '#f4f6ff', 'Ventouses', 'Suckers', t('lavande pâle, sous les bras et dans les crosses', 'pale lavender, under the arms and in the crooks'), t('blanc fluo : les ventouses se dessinent', 'fluorescent white: the suckers draw themselves'), t('ventouses moulées, lavande pâle au pistolet, creux ombrés', 'moulded suckers, pale lavender airbrushed, shaded hollows'), t('satiné', 'satin'), { baseLabel: t('Lavande pâle, hors RAL Classic : sur échantillon', 'Pale lavender, outside RAL Classic: match to sample') }),
      Z('P4', ['rock'], '#8c8279', '#121212', 'Rochers', 'Rocks', t('granit gris-brun', 'grey-brown granite'), t('reste sombre', 'stays dark'), t('gris-brun au pistolet, glacis sombre dans les creux, arêtes éclaircies au pinceau sec', 'grey-brown airbrushed, dark glaze in the hollows, edges lightened by dry brush'), t('mat', 'matt')),
      Z('P5', ['sand'], '#cdb48a', '#0c0b09', 'Sable', 'Sand', t('sable blond, plaques plus brunes', 'blond sand, browner patches'), t('disparaît dans le noir', 'disappears in the dark'), t('vrai sable collé sur résine, glacis ocre dans les creux', 'real sand bonded on resin, ochre glaze in the hollows'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'pieuvre/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; pieuvre : « Tinkle the Blue Ring Octopus », joshpurple, Sketchfab', lic: 'CC BY 4.0 ; rochers et sable Poly Haven CC0' },
    more: [],
    take: [
      t('Une pieuvre entière qui se lit de loin : un corps sur un rocher, huit bras, deux levés.', 'A complete octopus that reads from afar: a body on a rock, eight arms, two raised.'),
      t('Des bras qui épousent la roche et le sable, des bouts enroulés : la bête a l\'air vivante.', 'Arms that hug the rock and the sand, curled tips: the creature looks alive.'),
    ],
    better: [
      t('Rien ne flotte : le corps est boulonné au rocher, les bras couchés touchent partout, les bras levés sont sur âme d\'acier.', 'Nothing floats: the body is bolted to the rock, the lying arms touch everywhere, the raised arms are on a steel core.'),
      t('Sous UV, la peau violette et les anneaux cyan s\'allument ; le sable et la roche restent sombres.', 'Under UV the violet skin and the cyan rings glow; the sand and the rock stay dark.'),
    ],
  },
};
