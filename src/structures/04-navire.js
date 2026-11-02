// Pièce 04, le navire pirate. Plan tiré de la 3D (tools/blender/scenes/navire.py) : la pinasse « Ship Pinnace »
// (Poly Haven, CC0) au 1:13, voiles noircies, pavillon noir en poupe (« Pirate Flag animated », SusanKing, Sketchfab,
// CC BY 4.0), coupée à la flottaison et posée dans une mer sculptée. Remplace le pierrier, qui doublait le canon 06.
const V = require('../view3d');

const P = V.load('navire');
const { dim } = V;
const O = P.overall;
const coque = P.size('coque');
const mer = P.size('mer');
const fM = P.box('front', 'mer'), gM = P.box('left', 'mer'), fC = P.box('front', 'coque');
const on = (key, name, fx = 0.5, fy = 0.5) => { const b = P.box(key, name); return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fy]; };
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';

module.exports = {
  id: '04', key: 'navire', size: 'L',
  name: { fr: 'Navire pirate', en: 'Pirate ship' },
  intro: {
    fr: "Un navire pirate à trois mâts, voiles noires carguées et pavillon à tête de mort en poupe, qui fend une mer sculptée aux crêtes d'écume. C'est la maquette au 1:13 d'une vraie pinasse du XVIIe siècle : poupe sculptée et dorée, fenêtres de la grande chambre, sabords, beaupré. La mer est le socle : elle porte la coque, rien n'est en équilibre. Sous la lumière noire, les voiles disparaissent, les dorures, les frises et l'écume s'allument : un vaisseau fantôme sur une mer qui brille.",
    en: 'A three-masted pirate ship, black sails furled and a skull flag at the stern, cutting through a sculpted sea with foam crests. It is a 1:13 model of a real 17th-century pinnace: carved and gilded stern, great cabin windows, gun ports, bowsprit. The sea is the base: it carries the hull, nothing is balanced. Under blacklight the sails vanish while the gilding, the friezes and the foam glow: a ghost ship on a glowing sea.',
  },
  overall: O,
  details: [
    t(`Coque de pinasse à franc-bord, ${coque.L} de long à la flottaison, préceintes et sabords fermés`, `Carvel-built pinnace hull, ${coque.L} long at the waterline, wales and closed gun ports`),
    t('Poupe sculptée et dorée : galerie, fenêtres de la grande chambre, fanaux', 'Carved and gilded stern: gallery, great cabin windows, lanterns'),
    t('Trois mâts et leurs hunes, vergues et voiles noires carguées', 'Three masts with their tops, yards and furled black sails'),
    t('Pavillon noir à tête de mort et sabres croisés, sur sa hampe de poupe', 'Black flag with skull and crossed cutlasses, on its stern staff'),
    t('Beaupré et figure de proue', 'Bowsprit and figurehead'),
    t('Gréement réduit aux haubans et aux étais : le reste des cordages du rendu ne se fabrique pas', 'Rigging reduced to shrouds and stays: the rest of the rendered lines is not built'),
    t(`Mer sculptée ${mer.L} × ${mer.W}, vagues croisées et crêtes d'écume, bord en talus : le socle`, `Sculpted sea ${mer.L} × ${mer.W}, crossing waves and foam crests, sloped edge: the base`),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Échelle', 'Scale'), v: t('Maquette au 1:13 : le navire réel mesure près de 40 m hors tout', '1:13 model: the real ship is almost 40 m overall') },
    { k: t('Éléments', 'Parts'), v: t('Coque d\'un bloc ; mâture en 3 mâts démontables ; mer en 2 parties', 'Hull in one block; rig in 3 removable masts; sea in 2 parts') },
    { k: t('Poids visé', 'Target weight'), v: t('180 kg max au total', '180 kg max in total') },
    { k: t('Charge', 'Load'), v: t('100 kg appuyés sur la coque ou la mer ; un enfant de 50 kg suspendu au beaupré ou à une vergue basse ; pas d\'escalade', '100 kg leaning on the hull or the sea; a 50 kg child hanging from the bowsprit or a lower yard; no climbing') },
    { k: t('Fixation', 'Fixing'), v: t('Châssis acier dans la coque, boulonné sur un cadre noyé dans la mer ; mer chevillée dans la dalle, 8 chevilles chimiques M12 ; mâts en tube acier, vergues en acier plein, voiles en stratifié rigide de 4 mm', 'Steel frame inside the hull, bolted to a frame cast into the sea; sea anchored into the slab, 8 M12 chemical anchors; masts in steel tube, yards in solid steel, sails in rigid 4 mm laminate') },
    { k: t('Électricité', 'Electrics'), v: t('Option : 3 fanaux de poupe à LED, 24 V', 'Option: 3 LED stern lanterns, 24 V') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèles 3D de départ : « Ship Pinnace », James Ray Cock, Rico Cilliers, Nicolò Zubbini et Yann Kervran (Poly Haven), CC0, adapté : mis au 1:13, coupé à la flottaison, voiles noircies ; pavillon « Pirate Flag animated », SusanKing (Sketchfab), CC BY 4.0, figé à une image de son animation.', 'Starting 3D models: "Ship Pinnace", James Ray Cock, Rico Cilliers, Nicolò Zubbini and Yann Kervran (Poly Haven), CC0, adapted: set to 1:13, cut at the waterline, sails darkened; flag "Pirate Flag animated", SusanKing (Sketchfab), CC BY 4.0, frozen on one frame of its animation.'),
    t('Haubans et étais en câble inox Ø 5 gainé, tendus ; bouts de vergues et beaupré arrondis R 10.', 'Shrouds and stays in sheathed Ø 5 stainless cable, tensioned; yard ends and bowsprit rounded R 10.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    pads: { front: { l: 14, r: 14, t: 6, b: 22 }, left: { l: 4, r: 14, t: 6, b: 14 }, top: { l: 6, r: 14, t: 4, b: 14 } },
    dims: {
      front: [
        dim.below(fM[0], fM[2], 0),
        dim.below(P.box('front')[0], P.box('front')[2], 1),
        dim.left(0, fC[3], 0),
        dim.right(0, P.box('front')[3], 0),
        dim.tag(1, ...on('front', 'coque', 0.45, 0.4)),
        dim.tag(3, ...on('front', 'voiles', 0.5, 0.6)),
        dim.tag(4, ...on('front', 'pavillon', 0.5, 0.8)),
        dim.tag(7, ...on('front', 'mer', 0.8, 0.5), 'bottom'),
      ],
      left: [
        dim.below(gM[0], gM[2], 0),
        dim.right(0, P.box('left')[3], 0),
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
      Z('P1', ['hull'], '#6b5845', '#0f0d0b', 'Bordé de la coque', 'Hull planking', t('bois brun patiné, coutures sombres', 'weathered brown wood, dark seams'), t('reste sombre', 'stays dark'), t('teinte brune, veinage brossé, coutures au glacis noir', 'brown stain, brushed grain, seams in black glaze'), t('satiné', 'satin')),
      Z('P2', ['frieze'], '#3d6150', '#39ff5a', 'Frises peintes de la poupe et du pavois', 'Painted friezes of the stern and bulwark', t('vert passé, filets rouges', 'faded green, red lines'), t('vert fluo', 'fluorescent green'), t('vert passé au pistolet, filets rouges au pinceau, usure à l\'éponge', 'faded green airbrushed, red lines by brush, sponge wear'), t('satiné', 'satin')),
      Z('P3', ['gilt'], '#b08a45', '#ffd84a', 'Dorures de la poupe et de la proue', 'Gilding of the stern and bow', t('or métallisé usé', 'worn metallic gold'), t('jaune fluo', 'fluorescent yellow'), t('or métallisé, usé sur les reliefs, glacis jaune fluo UV transparent', 'metallic gold, worn on the high points, transparent UV yellow glaze'), t('satiné', 'satin')),
      Z('P4', ['sails'], '#2b2927', '#0b0b0b', 'Voiles', 'Sails', t('noir charbon, plis éclaircis', 'charcoal black, folds lightened'), t('disparaissent dans le noir', 'disappear in the dark'), t('noir mat, plis éclaircis au gris au pistolet', 'matt black, folds lightened in grey by airbrush'), t('mat', 'matt')),
      Z('P5', ['spars'], '#4f3f2f', '#0d0b09', 'Mâts, vergues et beaupré', 'Masts, yards and bowsprit', t('bois sombre', 'dark wood'), t('reste sombre', 'stays dark'), t('teinte noyer, cercles noirs', 'walnut stain, black hoops'), t('satiné', 'satin')),
      Z('P6', ['flag'], '#141414', '#f4f6ff', 'Pavillon : tête de mort et sabres', 'Flag: skull and cutlasses', t('fond noir, motif blanc', 'black ground, white motif'), t('blanc lumineux', 'bright white'), t('fond noir mat, motif en blanc azuré UV', 'matt black ground, motif in UV optical white'), t('mat', 'matt'),
        { baseLabel: t('Noir et blanc', 'Black and white'), chips: ['#141414', '#eeeeea'], uvLabel: t('Blanc fluo UV sur le motif', 'UV white on the motif'), uvChips: ['#f4f6ff'] }),
      Z('P7', ['sea'], '#12384a', '#2de6ff', 'Mer', 'Sea', t('bleu profond, brillant', 'deep blue, glossy'), t('cyan fluo', 'fluorescent cyan'), t('bleu profond au pistolet, vernis brillant épais, reflets cyan fluo UV dans les creux', 'deep blue airbrushed, thick gloss varnish, UV cyan glints in the hollows'), t('brillant', 'gloss')),
      Z('P8', ['foam'], '#e6ecea', '#f4f6ff', 'Écume des crêtes', 'Foam on the crests', t('blanc cassé', 'off-white'), t('blanc lumineux', 'bright white'), t('blanc azuré UV au pinceau sec sur la pointe des crêtes', 'UV optical white by dry brush on the wave tips'), t('mat', 'matt')),
    ],
  },
  refs: {
    hero: { src: B + 'navire/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; navire : « Ship Pinnace », Poly Haven ; pavillon : SusanKing, Sketchfab', lic: 'CC0 ; CC BY 4.0' },
    more: [
      { src: 'https://www.citygolf.com/media/1661/adventure-golf_hoebridge-golf-centre_england_city-golf-europe_pirate-ship.jpg', tag: 'R2', cap: t('City Golf Europe : navire sur le parcours de Hoebridge', 'City Golf Europe: ship on the Hoebridge course'), credit: 'citygolf.com', lic: 'réalisation fabricant' },
      { src: 'https://www.eventprophire.com/wp-content/uploads/2024/11/SN14550-_Pirate-Galleon-with-Pirate-Sail_event_prop_hire_EPH_Creative_413-_optimised.jpg', tag: 'R3', cap: t('EPH Creative : galion à voile pirate', 'EPH Creative: galleon with a pirate sail'), credit: 'eventprophire.com', lic: 'réalisation fabricant' },
    ],
    take: [
      t('Un vrai navire du XVIIe, pas un bateau de dessin animé (modèle Poly Haven, CC0).', 'A real 17th-century ship, not a cartoon boat (Poly Haven model, CC0).'),
      t('Les voiles sombres et le pavillon qui disent « pirate » au premier regard (R3).', 'Dark sails and the flag that say "pirate" at first glance (R3).'),
    ],
    better: [
      t('Le navire entier, posé dans sa mer : il ne flotte pas, la mer le porte.', 'The whole ship, set in its sea: it does not float, the sea carries it.'),
      t('Sous UV, un vaisseau fantôme : les voiles s\'effacent, l\'or et l\'écume s\'allument.', 'Under UV, a ghost ship: the sails fade, the gold and the foam glow.'),
    ],
  },
};
