// RANGÉE le 2026-10-29, non retenue : les 15 pièces étaient déjà données à Seb, le rocher à tête de mort reste en 15 (Movsar).
// Pièce 15, le requin. Plan tiré de la 3D (tools/blender/scenes/requin.py) : « White Pointer » (VFX Stevenz, Sketchfab,
// CC BY 4.0), un grand blanc rigué posé os par os (mâchoire ouverte, corps ondulé) et figé, mis à 3,20 m ; il jaillit
// d'une mer sculptée qui le tient. Le garni dit le pirate passé par-dessus bord : tricorne qui flotte (« Tricorn »,
// Benjamin Huguenin, CC BY 4.0), sabre qui coule (« Wooden Handle Saber », Poly Haven, CC0), lambeau de marinière pris
// aux dents. Remplace le rocher à tête de mort (src/structures-retirees/15-rocher.js), qui doublait l'entrée 16.
const V = require('../view3d');

const P = V.load('requin');
const { dim } = V;
const O = P.overall;
const LONG = P.val('longueur'), NIV = P.val('niveau');
const mer = P.size('mer'), req = P.size('requin');
const fM = P.box('front', 'mer'), gM = P.box('left', 'mer');
const t = (fr, en) => ({ fr, en });
const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const B = 'blender/';

module.exports = {
  id: '15', key: 'requin', size: 'L',
  name: { fr: 'Grand requin blanc', en: 'Great white shark' },
  intro: {
    fr: `Un grand requin blanc de ${LONG} jaillit de la mer, gueule grande ouverte. Ce n'est pas un dessin : la forme vient d'un vrai modèle de grand blanc, posé os par os (la mâchoire ouverte, le corps qui ondule), à la taille d'un jeune grand blanc. L'avant sort de l'eau, l'arrière reste couché dans la mer et la caudale ressort derrière : on voit le requin entier. La mer sculptée est le socle : l'eau qu'il soulève monte en gerbe d'écume autour de son corps et le tient, rien n'est en équilibre. Un pirate est passé par-dessus bord : son tricorne flotte, son sabre coule, et un lambeau de sa marinière pend aux dents du requin, qui l'a raté de peu. Sous la lumière noire, l'écume, les dents, le ventre, la gueule et les rayures de la marinière s'allument, le dos gris et le fond de la mer disparaissent.`,
    en: `A ${LONG} great white shark bursts out of the sea, jaws wide open. It is not a drawing: the form comes from a real great white model, posed bone by bone (the jaw opened, the body undulating), at the size of a young great white. The front leaves the water, the rear stays lying in the sea and the tail fin breaks the surface behind: you see the whole shark. The sculpted sea is the base: the water it lifts rises in a crown of foam around its body and holds it, nothing is balanced. A pirate went overboard: his tricorn floats, his sabre sinks, and a scrap of his striped shirt hangs from the shark's teeth, which only just missed him. Under blacklight the foam, the teeth, the belly, the mouth and the shirt stripes glow, the grey back and the depths of the sea disappear.`,
  },
  overall: O,
  details: [
    t(`Grand requin blanc de ${LONG}, museau à caudale : l'avant hors de l'eau, gueule ouverte, le haut du museau à H ${O.H}`, `${LONG} great white shark, snout to tail fin: the front out of the water, jaws open, the top of the snout at H ${O.H}`),
    t('Gueule ouverte : deux rangées de dents en résine pleine, pointes arrondies, gencives et palais roses', 'Open jaws: two rows of solid resin teeth with rounded tips, pink gums and palate'),
    t('Le dos et la caudale couchés dans la mer : la caudale ressort derrière', 'The back and the tail lying in the sea: the tail fin breaks the surface behind'),
    t(`Gerbe d'écume autour du corps, jusqu'à H ${P.val('gerbe_h')} : langues pleines et gouttes soudées, elle tient le requin`, `Crown of foam around the body, up to H ${P.val('gerbe_h')}: solid tongues and welded drops, it holds the shark`),
    t(`Mer sculptée ${mer.L} × ${mer.W}, gonflée à H ${NIV} contre le corps, vagues en anneaux, crêtes d'écume, bord en talus : le socle`, `Sculpted sea ${mer.L} × ${mer.W}, swelling to H ${NIV} against the body, ring waves, foam crests, sloped edge: the base`),
    t('Le tricorne du pirate qui flotte, et son sabre d\'abordage qui coule, la garde hors de l\'eau', 'The pirate\'s tricorn floating, and his boarding sabre sinking, the guard out of the water'),
    t('Un lambeau de sa marinière rayée pris aux dents du bas', 'A scrap of his striped shirt caught on the lower teeth'),
  ].map((d, i) => ({ n: i + 1, ...d })),
  data: [
    { k: t('Encombrement', 'Overall size'), v: `${O.L} × ${O.W} × ${O.H}` },
    { k: t('Requin seul', 'Shark only'), v: `${req.L} × ${req.W} × ${req.H}` },
    { k: t('Éléments', 'Parts'), v: t('Requin en 3 coques (tête et gueule, corps, nageoires pectorales) sur âme acier ; mer, gerbe et écume en 2 parties ; tricorne, sabre et lambeau de marinière à part', 'Shark in 3 shells (head and jaws, body, pectoral fins) on a steel core; sea, foam crown and foam in 2 parts; tricorn, sabre and shirt scrap separate') },
    { k: t('Poids visé', 'Target weight'), v: t('260 kg max au total', '260 kg max in total') },
    { k: t('Charge', 'Load'), v: t('100 kg appuyés n\'importe où ; un enfant de 50 kg suspendu à une nageoire pectorale ou à la gerbe ; pas d\'escalade', '100 kg leaning anywhere; a 50 kg child hanging from a pectoral fin or the foam crown; no climbing') },
    { k: t('Fixation', 'Fixing'), v: t('Châssis acier noyé dans la mer, scellé à la dalle par 8 chevilles chimiques M12 ; l\'âme acier du requin part du châssis, traverse la gerbe et monte jusqu\'à la tête ; dents, gerbe et gouttes pleines, rien de fin à casser', 'Steel frame cast into the sea, fixed to the slab with 8 M12 chemical anchors; the shark\'s steel core starts from the frame, runs through the foam crown and up to the head; teeth, crown and drops solid, nothing thin to break') },
    { k: t('Électricité', 'Electrics'), v: t('Aucune', 'None') },
    { k: t('Quantité', 'Quantity'), v: '1' },
  ],
  notes: [
    t('Le rendu et les vues viennent d\'une 3D de bibliothèque mise à nos cotes. L\'usine refait sa 3D de fabrication et la fait valider avant le moule.', 'The render and the views come from a library 3D model set to our dimensions. The factory makes its own production 3D and has it approved before the mould.'),
    t('Modèles 3D de départ : requin « White Pointer », VFX Stevenz (Sketchfab), CC BY 4.0, adapté : posé os par os (mâchoire ouverte, corps ondulé), mis à 3,20 m ; tricorne « Tricorn », Benjamin Huguenin (Sketchfab), CC BY 4.0 ; sabre « Wooden Handle Saber » (Poly Haven), CC0. Mer, gerbe, écume et marinière : modelées pour la pièce.', 'Starting 3D models: shark "White Pointer", VFX Stevenz (Sketchfab), CC BY 4.0, adapted: posed bone by bone (jaw opened, body undulating), set to 3.20 m; tricorn "Tricorn", Benjamin Huguenin (Sketchfab), CC BY 4.0; sabre "Wooden Handle Saber" (Poly Haven), CC0. Sea, foam crown, foam and shirt: modelled for the piece.'),
    t('Dents, pointe et fil du sabre arrondis ; le lambeau de marinière est en stratifié rigide moulé sur une vraie toile, pas en tissu.', 'Teeth, sabre point and edge rounded; the shirt scrap is rigid laminate moulded on real cloth, not fabric.'),
  ],
  fab: { front: 'front', left: 'left', top: 'top' },
  views: V.views(P, {
    titles: { front: t('Vue de face', 'Front view'), left: t('Vue de gauche', 'Left view'), top: t('Vue de dessus', 'Top view') },
    // le cahier ne dessine que les cotes : la longueur de la mer et hors tout, le niveau de l'eau contre le corps, la hauteur
    pads: { front: { l: 14, r: 14, t: 6, b: 22 }, left: { l: 4, r: 14, t: 6, b: 15 }, top: { l: 6, r: 14, t: 4, b: 14 } },
    dims: {
      front: [
        dim.below(fM[0], fM[2], 0),
        dim.below(P.box('front')[0], P.box('front')[2], 1),
        dim.left(0, NIV, 0),
        dim.right(0, P.box('front')[3], 0),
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
      Z('P1', ['back'], '#7d8790', '#0d0d0f', 'Dos et flancs du requin', 'Shark back and flanks', t('gris ardoise, fondu dans le blanc du ventre', 'slate grey, blended into the white belly'), t('reste sombre', 'stays dark'), t('gris au pistolet, fondu dans le blanc du ventre, cicatrices claires au pinceau sec', 'grey airbrushed, blended into the white belly, pale scars by dry brush'), t('satiné', 'satin')),
      Z('P2', ['belly'], '#e8e6df', '#f4f6ff', 'Ventre et gorge', 'Belly and throat', t('blanc cassé', 'off-white'), t('blanc lumineux', 'bright white'), t('blanc cassé, glacis blanc azuré UV', 'off-white, UV optical white glaze'), t('satiné', 'satin')),
      Z('P3', ['mouth'], '#d98a8f', '#ff3fb4', 'Gueule : gencives et palais', 'Mouth: gums and palate', t('rose chair, fond de gorge assombri', 'flesh pink, back of the throat darkened'), t('rose fluo', 'fluorescent pink'), t('rose au pistolet, fond de gorge au jus brun-rouge, glacis rose fluo UV sur les gencives', 'pink airbrushed, back of the throat washed red-brown, UV pink glaze on the gums'), t('satiné', 'satin')),
      Z('P4', ['teeth'], '#efe9d8', '#f4f6ff', 'Dents', 'Teeth', t('ivoire', 'ivory'), t('blanc lumineux', 'bright white'), t('ivoire, pointes en blanc azuré UV', 'ivory, tips in UV optical white'), t('brillant', 'gloss')),
      Z('P5', ['eyes'], '#0d0d0d', '#0b0b0b', 'Yeux', 'Eyes', t('noir', 'black'), t('reste noir', 'stays black'), t('noir, vernis épais', 'black, thick varnish'), t('brillant', 'gloss')),
      Z('P6', ['sea'], '#0e5f7d', '#2de6ff', 'Mer', 'Sea', t('bleu nuit au pied, turquoise sur les crêtes', 'night blue at the foot, turquoise on the crests'), t('cyan fluo sur les crêtes', 'fluorescent cyan on the crests'), t('dégradé au pistolet du bleu nuit au turquoise, stries claires le long des crêtes, vernis léger, cyan fluo UV sur les crêtes', 'airbrushed gradient from night blue to turquoise, light streaks along the crests, light varnish, UV cyan on the crests'), t('satiné', 'satin'),
        { baseLabel: t('RAL 5003, 5009 et 6027, en dégradé', 'RAL 5003, 5009 and 6027, graded'), chips: ['#2A3756', '#2E5978', '#81C0BB'], uvLabel: t('Cyan fluo UV sur les crêtes', 'UV fluorescent cyan on the crests'), uvChips: ['#2de6ff'] }),
      Z('P7', ['foam'], '#eef3f2', '#f4f6ff', 'Gerbe et écume', 'Foam crown and foam', t('blanc cassé, gris bleu entre les bulles', 'off-white, blue-grey between the bubbles'), t('blanc lumineux', 'bright white'), t('blanc cassé, jus gris bleu dans les creux, blanc azuré UV au pinceau sec', 'off-white, blue-grey wash in the hollows, UV optical white by dry brush'), t('mat', 'matt')),
      Z('P8', ['hat'], '#7a5232', '#0f0c0a', 'Tricorne', 'Tricorn', t('cuir brun patiné', 'weathered brown leather'), t('reste sombre', 'stays dark'), t('brun au pistolet, coutures et usure éclaircies au pinceau sec', 'brown airbrushed, seams and wear lightened by dry brush'), t('satiné', 'satin')),
      Z('P9', ['sabre'], '#857e72', '#0d0d0d', 'Sabre : lame, garde et poignée', 'Sabre: blade, guard and grip', t('acier métallisé vieilli, poignée bois', 'aged metallic steel, wooden grip'), t('reste sombre', 'stays dark'), t('acier métallisé vieilli, poignée teinte noyer', 'aged metallic steel, walnut-stained grip'), t('satiné', 'satin')),
      Z('P10', ['shirt'], '#1d2a4a', '#f4f6ff', 'Lambeau de marinière', 'Shirt scrap', t('rayures bleu marine et blanc cassé', 'navy and off-white stripes'), t('rayures blanches lumineuses', 'white stripes bright'), t('rayures peintes au pochoir, bords effilochés éclaircis', 'stripes painted by stencil, frayed edges lightened'), t('mat', 'matt'),
        { baseLabel: t('RAL 5022 et RAL 9001, en rayures', 'RAL 5022 and RAL 9001, striped'), chips: ['#2F2A5A', '#EFEBDC'], uvLabel: t('Blanc fluo UV sur les rayures claires', 'UV white on the pale stripes'), uvChips: ['#f4f6ff'] }),
    ],
  },
  refs: {
    hero: { src: B + 'requin/hero-blanc.png', tag: 'R1', cap: t('Cible : la pièce rendue en 3D à nos cotes', 'Target: the piece rendered in 3D at our dimensions'), credit: 'Fun Galaxy Factory, Blender ; requin : « White Pointer », VFX Stevenz, Sketchfab ; tricorne : Benjamin Huguenin, Sketchfab ; sabre : Poly Haven', lic: 'CC BY 4.0 ; CC0' },
  },
};
