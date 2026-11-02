// Planche 1 de chaque pièce : les pièces réelles qui servent de modèle, ce qu'on en garde, ce qu'on fait mieux.
// Une image = { src, cap {fr,en}, credit, lic, marks: [{ n, x, y }], fit: 'cover', focus: [fx, fy] }.
// x, y : position de la pastille en fraction de l'image ; focus : point gardé au centre quand l'image est recadrée (fit cover).
// Les photos donnent le niveau et l'esprit, jamais les cotes (note T.refNote).

const C = 'https://thumb.wikimedia.org/wikipedia/commons/thumb/';
const FL = 'https://live.staticflickr.com/';
const NW = 'https://natureworks.com.au/wp-content/uploads/';

const img = (src, fr, en, credit, lic, o = {}) => ({ src, cap: { fr, en }, credit, lic, ...o });
const t = (fr, en) => ({ fr, en });

module.exports = {
  '01': {
    hero: img(FL + '65535/49068370192_1127cf51d6_b.jpg', 'Disneyland Paris, la Réserve du Capitaine', 'Disneyland Paris, the Captain\'s store', 'Flickr, about_pixels', 'référence de niveau', { marks: [{ n: 1, x: 0.5, y: 0.45 }] }),
    more: [
      img(FL + '2816/10646825033_ef112be05e_b.jpg', 'Magic Kingdom : douelles et bonde', 'Magic Kingdom: staves and bung', 'Flickr, day92783', 'référence de niveau', { marks: [{ n: 2, x: 0.3, y: 0.7 }, { n: 3, x: 0.55, y: 0.34 }] }),
      img(NW + '2023/08/Natureworks-barrel-furniture-Large-size-prop-82cm-230067-shown-with-pirate-in-hammock-Image-4-scaled.jpg', 'Natureworks : fût en stratifié de 82 cm', 'Natureworks: 82 cm fibreglass barrel', 'natureworks.com.au', 'catalogue fabricant'),
      img(C + '3/3b/Rum_Barrels_%283210040173%29.jpg/1920px-Rum_Barrels_%283210040173%29.jpg', 'Vrais fûts de rhum en chai', 'Real rum barrels in a cellar', 'Wikimedia Commons', 'CC'),
    ],
    take: [
      t('Une inscription peinte qui raconte une histoire, en grandes lettres usées.', 'A painted inscription that tells a story, in big worn letters.'),
      t('Des douelles bien marquées, au fil du bois creusé, aux arêtes adoucies par l\'usure.', 'Clearly marked staves with deep wood grain and edges softened by wear.'),
      t('Une bonde en relief et des cercles sombres qui découpent le bois.', 'A raised bung and dark hoops that cut the wood.'),
    ],
    better: [
      t('Couché sur son chantier, robinet de laiton sur le fond : il se pose au bord d\'une piste, seul ou par trois.', 'Lying on its stand, brass tap on the head: it sits beside a lane, alone or in threes.'),
      t('Sous UV, seuls le pochoir RHUM et le robinet s\'allument : le fût semble flotter dans le noir.', 'Under UV only the RHUM stencil and the tap glow: the barrel seems to float in the dark.'),
      t('Coque creuse en stratifié, assez solide pour qu\'un adulte s\'assoie sur le bouge (120 kg).', 'Hollow fibreglass shell, strong enough for an adult to sit on the bilge (120 kg).'),
    ],
  },
  '02': {
    hero: img(NW + '2025/09/Davy-Jones-Treasure-chest-NT0023-with-opening-lid-angle-view.jpg', 'Natureworks, coffre Davy Jones', 'Natureworks, Davy Jones chest', 'natureworks.com.au', 'catalogue fabricant', { marks: [{ n: 1, x: 0.34, y: 0.76 }, { n: 2, x: 0.81, y: 0.53 }, { n: 3, x: 0.13, y: 0.3 }, { n: 4, x: 0.62, y: 0.43 }] }),
    more: [
      img(FL + '3630/3502224233_b59ca0d395_b.jpg', 'Disneyland, Dead Man\'s Chest', 'Disneyland, Dead Man\'s Chest', 'Flickr, partyhare', 'référence de niveau'),
      img(C + '8/84/DLP_AdventureIsle.jpg/1920px-DLP_AdventureIsle.jpg', 'Disneyland Paris, trésor dans la grotte', 'Disneyland Paris, treasure in the cave', 'Wikimedia Commons', 'CC'),
      img(NW + '2021/07/Pirate-War-Treasure-Chest-with-girl_180199-Image-1-scaled-scaled.jpg', 'Natureworks : coffre ouvert, échelle enfant', 'Natureworks: open chest, child scale', 'natureworks.com.au', 'catalogue fabricant'),
    ],
    take: [
      t('Des panneaux sculptés en relief sur chaque face, jamais une planche lisse.', 'Carved relief panels on every face, never a plain board.'),
      t('Une ferrure de serrure à tête de mort, qui attire l\'œil.', 'A skull lock plate that catches the eye.'),
      t('Le vert-de-gris dans les creux, l\'or frotté sur les reliefs.', 'Verdigris in the recesses, rubbed gold on the high points.'),
      t('Le couvercle ouvert, retenu par une chaîne : on voit dedans.', 'The lid open, held by a chain: you see inside.'),
    ],
    better: [
      t('Le coffre déborde : pièces, lingots, calice, colliers de perles, coulés dans la masse et fixés.', 'The chest overflows: coins, ingots, chalice, pearl necklaces, cast in and fixed.'),
      t('Sous UV, le trésor et la marine du couvercle s\'allument ; le bois reste sombre, les reliefs brossés luisent en vert.', 'Under UV the treasure and the lid seascape glow; the wood stays dark, the dry-brushed reliefs glow green.'),
      t('Grandeur réelle d\'un coffre de marin (950 × 520 × 480), couvercle bloqué ouvert à 105°, rien qui pince.', 'A full-size sea chest (950 × 520 × 480), lid fixed open at 105°, nothing that pinches.'),
    ],
  },
  '03': {
    hero: img(FL + '3858/14282267938_8a2f22cf5c_b.jpg', 'Magic Kingdom, l\'armurerie de Pirates of the Caribbean', 'Magic Kingdom, the Pirates of the Caribbean armory', 'Flickr', 'référence de niveau', { marks: [{ n: 1, x: 0.36, y: 0.56 }, { n: 2, x: 0.43, y: 0.38 }, { n: 3, x: 0.9, y: 0.86 }] }),
    more: [
      img(FL + '2712/4130047028_532c8a47d8_b.jpg', 'Pirates of the Caribbean : barils et boulets', 'Pirates of the Caribbean: kegs and shot', 'Flickr, angiev', 'référence de niveau'),
      img(FL + '65535/48617065511_4ca55fa542_b.jpg', 'Magic Kingdom : canon et boulets', 'Magic Kingdom: cannon and shot', 'Flickr, jay_costello', 'référence de niveau'),
      img(C + 'a/ad/Cannonballs_stacked_in_the_St._Louis_Arsenal_yard_after_the_Civil_War.jpg/1920px-Cannonballs_stacked_in_the_St._Louis_Arsenal_yard_after_the_Civil_War.jpg', 'Arsenal de Saint-Louis : vraies pyramides', 'St. Louis Arsenal: real pyramids', 'Wikimedia Commons', 'domaine public'),
    ],
    take: [
      t('Des pyramides de boulets posées dans un cadre carré en bois, comme dans un vrai arsenal.', 'Shot pyramids set in a square wooden frame, as in a real arsenal.'),
      t('Des barils de poudre peints, lettrés, cerclés de bois.', 'Painted, lettered powder kegs with wooden hoops.'),
      t('Les accessoires autour : cordage lové, mèche lente.', 'The props around them: coiled rope, slow match.'),
    ],
    better: [
      t('Un seul bloc sur un fragment de pont, posé sur ou à côté d\'une piste, sans pièce détachable.', 'One block on a deck fragment, set on or beside a lane, with no loose part.'),
      t('Boulets de 24 livres au vrai diamètre (141 mm), collés entre eux : impossibles à arracher.', '24-pounder shot at true diameter (141 mm), bonded together: impossible to pull off.'),
      t('Sous UV, le lettrage POUDRE et la mèche s\'allument, les boulets gardent un reflet bleu.', 'Under UV the POUDRE lettering and the match glow, the shot keeps a blue highlight.'),
    ],
  },
  '04': {
    hero: img(C + '2/2d/Swivel_Gun_at_Castillo_de_San_Marcos_National_Monument_%282023%29.jpg/1920px-Swivel_Gun_at_Castillo_de_San_Marcos_National_Monument_%282023%29.jpg', 'Castillo de San Marcos, pièce de bronze', 'Castillo de San Marcos, bronze gun', 'Wikimedia Commons', 'CC', { marks: [{ n: 1, x: 0.6, y: 0.33 }, { n: 2, x: 0.54, y: 0.08 }, { n: 3, x: 0.6, y: 0.68 }] }),
    more: [
      img(C + 'c/c5/Lynx_swivel_gun.JPG/1920px-Lynx_swivel_gun.JPG', 'Goélette Lynx : pierrier sur la lisse', 'Lynx schooner: swivel gun on the rail', 'Wikimedia Commons', 'CC'),
      img(C + '1/1e/Cannons_and_Swivel_Gun_at_Castillo_de_San_Marcos_National_Monument_%282023%29.jpg/1920px-Cannons_and_Swivel_Gun_at_Castillo_de_San_Marcos_National_Monument_%282023%29.jpg', 'Castillo de San Marcos : bronzes en batterie', 'Castillo de San Marcos: bronzes in battery', 'Wikimedia Commons', 'CC'),
    ],
    take: [
      t('La patine de vert-de-gris du vrai bronze, plus claire sur les reliefs.', 'The verdigris patina of real bronze, lighter on the high points.'),
      t('Les anses et les moulures, qui font lire le bronze coulé.', 'The handles and mouldings that make it read as cast bronze.'),
      t('Les ferrures noires boulonnées sur le bois.', 'Black iron fittings bolted to the wood.'),
    ],
    better: [
      t('Il pivote à la main sur ±40°, freiné, sans pouvoir pincer : les enfants visent la piste.', 'It swings by hand over ±40°, braked, with nothing to pinch: children aim down the lane.'),
      t('Planté dans un poteau de bastingage, à hauteur d\'enfant (axe à 1050).', 'Set into a rail post at child height (axis at 1050).'),
      t('Sous UV, seules les moulures patinées s\'allument en vert : la forme se dessine dans le noir.', 'Under UV only the patinated mouldings glow green: the shape draws itself in the dark.'),
    ],
  },
  '05': {
    hero: img(NW + '2025/03/Scarlet-Macaw-showing-side-view-190159-100cm-wall-decor-V3.jpg', 'Natureworks, ara rouge en stratifié', 'Natureworks, fibreglass scarlet macaw', 'natureworks.com.au', 'catalogue fabricant', { marks: [{ n: 1, x: 0.5, y: 0.35 }, { n: 2, x: 0.52, y: 0.8 }] }),
    more: [
      img(C + 'a/a2/Scarlet_macaw_at_Cougar_Mountain_Zoological_Park.jpg/1920px-Scarlet_macaw_at_Cougar_Mountain_Zoological_Park.jpg', 'Vrai ara rouge sur son perchoir', 'Real scarlet macaw on its perch', 'Wikimedia Commons', 'CC0', { marks: [{ n: 3, x: 0.62, y: 0.55 }] }),
      img(FL + '2671/3761225399_12b6516a34_b.jpg', 'Pirates of the Caribbean : le perroquet', 'Pirates of the Caribbean: the parrot', 'Flickr', 'référence de niveau', { marks: [{ n: 4, x: 0.5, y: 0.12 }] }),
      img('https://image.made-in-china.com/2f0j00hEMegTLFCyrK/New-Design-Outdoor-Customized-Large-Size-Resin-Parrot-Statue-Fiberglass-Parrot-Sculpture-Animal-Wholesale.jpg', 'Usine Hebei Kingmiracle : perroquets en stratifié', 'Hebei Kingmiracle factory: fibreglass parrots', 'made-in-china.com', 'catalogue usine'),
    ],
    take: [
      t('Un plumage sculpté plume par plume, peint en aplats francs rouge, jaune, bleu.', 'Plumage sculpted feather by feather, painted in clean red, yellow and blue blocks.'),
      t('La longue queue, plus longue que le corps.', 'The long tail, longer than the body.'),
      t('Les vraies couleurs et la tête tournée de l\'ara vivant.', 'The true colours and the turned head of a living macaw.'),
      t('Le caractère pirate : un accessoire suffit (bandana ou tricorne).', 'The pirate character: one prop is enough (bandana or tricorn).'),
    ],
    better: [
      t('Grandeur réelle (840 mm de bec à queue), sur un perchoir en T de 1300 planté dans un tonnelet.', 'Life size (840 mm beak to tail), on a 1300 T-perch set in a small keg.'),
      t('Ara rouge vrai, pas un dessin animé : œil, bec et pattes sculptés juste.', 'A true scarlet macaw, not a cartoon: eye, beak and feet sculpted right.'),
      t('Sous UV, le rouge, le jaune et le bleu fluo font du perroquet la pièce la plus vive de la salle.', 'Under UV the fluorescent red, yellow and blue make the parrot the brightest piece in the room.'),
    ],
  },
  '06': {
    hero: img(C + '2/22/Treasure_Cove_Cannon.jpg/1920px-Treasure_Cove_Cannon.jpg', 'Shanghai Disneyland, canon du Hollandais volant', 'Shanghai Disneyland, Flying Dutchman cannon', 'Wikimedia Commons', 'CC', { marks: [{ n: 1, x: 0.76, y: 0.42 }, { n: 2, x: 0.08, y: 0.3 }, { n: 3, x: 0.58, y: 0.48 }] }),
    more: [
      img(C + '1/11/Canon_de_12_livres_-_20150802_14h13_%2810704%29.jpg/1920px-Canon_de_12_livres_-_20150802_14h13_%2810704%29.jpg', 'Disneyland Paris : canon de 12 sur son affût', 'Disneyland Paris: 12-pounder on its carriage', 'Wikimedia Commons', 'CC'),
      img(NW + '2020/10/Playground-Theming_Pirate-Play_Cannon-Cart_Set_Product-Image_4_1000px-x-1000px-scaled.jpg', 'Natureworks : canon en stratifié pour minigolf', 'Natureworks: fibreglass mini-golf cannon', 'natureworks.com.au', 'catalogue fabricant'),
      img(NW + '2021/08/Cannon-Carriage-_for-giant-Seville-cannon-reproduction-Image-1-scaled-scaled.jpg', 'Natureworks : son affût', 'Natureworks: its carriage', 'natureworks.com.au', 'catalogue fabricant'),
    ],
    take: [
      t('La croûte de balanes et de coquillages sur la culasse : le canon sort de la mer.', 'The crust of barnacles and shells on the breech: the gun has come out of the sea.'),
      t('La bouche restée nette, noire, qui contraste avec la croûte.', 'The muzzle left clean and black, against the crust.'),
      t('Une étoile de mer posée, un détail qu\'on découvre de près.', 'A starfish resting on it, a detail you find up close.'),
    ],
    better: [
      t('Sur un vrai affût à flasques et roues pleines, avec bragues et palan : il tient sur le pont, pas sur un rocher.', 'On a real carriage with stepped cheeks and solid trucks, breeching rope and tackle: it stands on the deck, not on a rock.'),
      t('Il « tire » : éclair LED dans la bouche, fumée et son, déclenchés par un détecteur de présence, en 24 V.', 'It "fires": LED flash in the muzzle, smoke and sound, triggered by a presence sensor, at 24 V.'),
      t('Sous UV, les balanes s\'allument en vert pâle et l\'affût rouge reste sombre.', 'Under UV the barnacles glow pale green and the red carriage stays dark.'),
    ],
  },
  '07': {
    hero: img(C + '7/7e/Royal_Naval_College%2C_Greenwich-_Anchor_1805_Admiralty_6446.JPG/1920px-Royal_Naval_College%2C_Greenwich-_Anchor_1805_Admiralty_6446.JPG', 'Greenwich, ancre de l\'Amirauté de 1805', 'Greenwich, 1805 Admiralty anchor', 'Wikimedia Commons', 'CC', { marks: [{ n: 1, x: 0.45, y: 0.63 }, { n: 2, x: 0.82, y: 0.22 }, { n: 3, x: 0.3, y: 0.42 }] }),
    more: [
      img(FL + '5552/14700534831_092a222d06_b.jpg', 'Mystic Seaport : grande ancre à jas', 'Mystic Seaport: large stocked anchor', 'Flickr, packofhuskies', 'référence de niveau'),
      img('https://www.eventprophire.com/wp-content/uploads/2018/06/20070201230801_Large-Anchor-Small.jpg', 'EPH Creative : ancre de décor de 1,85 m', 'EPH Creative: 1.85 m prop anchor', 'eventprophire.com', 'catalogue fabricant'),
      img(C + 'e/ea/British_Admiralty_Anchor_%28Linear_Park%2C_Fort_Lauderdale%29.jpg/1920px-British_Admiralty_Anchor_%28Linear_Park%2C_Fort_Lauderdale%29.jpg', 'Fort Lauderdale : ancre de l\'Amirauté', 'Fort Lauderdale: Admiralty anchor', 'Wikimedia Commons', 'CC'),
    ],
    take: [
      t('Le jas en bois cerclé de fer, usé, fendu, qui fait l\'ancre ancienne.', 'The iron-banded wooden stock, worn and split, that makes the anchor old.'),
      t('Les pattes larges au bout des bras, aux angles adoucis par la rouille.', 'Broad palms at the arm ends, corners softened by rust.'),
      t('La rouille vraie : sombre dans les creux, orangée sur les arêtes.', 'Real rust: dark in the recesses, orange on the edges.'),
    ],
    better: [
      t('Un câble de chanvre goudronné passé dans l\'organeau, pas une chaîne : avant 1808, les ancres tenaient au chanvre.', 'A tarred hemp cable through the ring, not a chain: before 1808 anchors were held by hemp.'),
      t('Posée à plat ou appuyée, ancrée au sol, aucune prise de pied pour grimper.', 'Laid flat or leaning, anchored to the floor, no foothold to climb.'),
      t('Sous UV, la rouille brossée s\'allume en orange et le câble en orange doux.', 'Under UV the dry-brushed rust glows orange and the cable soft orange.'),
    ],
  },
  '08': {
    hero: img(NW + '2020/08/undersea-pirate-wheel-minigolf.jpeg', 'Undersea Putt & Play : barre à roue sur un minigolf', 'Undersea Putt & Play: ship\'s wheel on a mini golf', 'natureworks.com.au', 'catalogue fabricant'),
    more: [
      img(FL + '6112/6336634157_07309990dc_b.jpg', 'Disneyland Paris : le timonier squelette (figurine)', 'Disneyland Paris: the skeleton helmsman (figurine)', 'Flickr, houseofsecrets', 'référence de niveau'),
      img(FL + '2864/9120015825_6548920954_b.jpg', 'Disneyland : « Hold fast, skeleton! »', 'Disneyland: "Hold fast, skeleton!"', 'Flickr, malimawolf', 'référence de niveau'),
    ],
    take: [
      t('Une roue à manetons tournés, moyeu de laiton, cercle épais : elle se lit de loin.', 'A wheel with turned spokes, brass hub and a thick rim: it reads from afar.'),
      t('Le bois sombre et usé là où les mains la tiennent.', 'Dark wood, worn where hands hold it.'),
      t('Dans la pénombre, la roue en silhouette suffit à raconter le navire.', 'In the half-dark, the wheel in silhouette is enough to tell the ship.'),
    ],
    better: [
      t('Une roue à taille réelle (Ø 1200) sur son pied, qui tourne à la main, freinée, sans rayon où coincer un doigt.', 'A full-size wheel (Ø 1200) on its stand, turning by hand, braked, with no spoke gap to trap a finger.'),
      t('Une vraie roue de navire de guerre, pas un panneau de décor plat.', 'A real man-of-war wheel, not a flat cut-out.'),
      t('Sous UV, le moyeu de laiton et les manetons usés s\'allument ; le reste découpe le noir.', 'Under UV the brass hub and the worn handles glow; the rest cuts the black.'),
    ],
  },
  '09': {
    hero: img(NW + '2024/12/Pirate-forever-skeleton-sitting-on-barrel-with-beer-C-360-Side-view-V3.jpg', 'Natureworks, squelette assis à la chope', 'Natureworks, seated skeleton with tankard', 'natureworks.com.au', 'catalogue fabricant', { marks: [{ n: 1, x: 0.45, y: 0.1 }, { n: 2, x: 0.56, y: 0.3 }, { n: 3, x: 0.34, y: 0.56 }, { n: 4, x: 0.6, y: 0.86 }] }),
    more: [
      img(NW + '2023/12/Pirate-Skeleton-Statue-Y.FJ_-scaled.jpg', 'Natureworks : squelette assis dans un coffre', 'Natureworks: skeleton seated in a chest', 'natureworks.com.au', 'catalogue fabricant'),
      img(C + '6/66/Treasure_Skeleton_%28Tokyo_Disneyland%29.jpg/1920px-Treasure_Skeleton_%28Tokyo_Disneyland%29.jpg', 'Tokyo Disneyland : le squelette au trésor', 'Tokyo Disneyland: the treasure skeleton', 'Wikimedia Commons', 'CC'),
      img('https://image.made-in-china.com/2f0j00BkKedqsPwWcz/FRP-Human-Skeleton-Skeleton-Anatomy-Science-and-Education-Sculpture-Model-Custom-Manufacturer.jpg', 'Usine Xinfangzhen : squelette anatomique en stratifié', 'Xinfangzhen factory: anatomical fibreglass skeleton', 'made-in-china.com', 'catalogue usine'),
    ],
    take: [
      t('Le tricorne et le bandeau sur l\'œil : le personnage se lit en une seconde.', 'The tricorn and the eye patch: the character reads in one second.'),
      t('Un geste qui raconte (la chope levée, la mousse qui déborde).', 'A gesture that tells a story (the raised tankard, the foam spilling over).'),
      t('Des vêtements en lambeaux, sculptés avec les os qui passent au travers.', 'Ragged clothes, sculpted with bones showing through.'),
      t('Assis sur un tonneau : la pose tient seule, sans socle.', 'Seated on a barrel: the pose stands on its own, with no plinth.'),
    ],
    better: [
      t('Un squelette d\'adulte aux vraies proportions, assis sur un coffre, pas une caricature.', 'An adult skeleton with true proportions, seated on a chest, not a caricature.'),
      t('Les os sont une seule pièce avec le siège : aucun doigt ni os démontable.', 'Bones are one piece with the seat: no removable finger or bone.'),
      t('Sous UV, les os s\'allument en blanc, le tricorne et le manteau restent sombres.', 'Under UV the bones glow white, the tricorn and coat stay dark.'),
    ],
  },
  '10': {
    hero: img(C + '8/85/SHDL_Treasure_Cove_Shipwreck.jpg/1920px-SHDL_Treasure_Cove_Shipwreck.jpg', 'Shanghai Disneyland, mât et voiles déchirées', 'Shanghai Disneyland, mast and torn sails', 'Wikimedia Commons', 'CC', { fit: 'cover', focus: [0.3, 0.3], marks: [{ n: 1, x: 0.3, y: 0.26 }, { n: 2, x: 0.42, y: 0.07 }, { n: 3, x: 0.5, y: 0.45 }] }),
    more: [
      img(FL + '6051/6223418884_939cb3b1df_b.jpg', 'Pavillon noir sur un vrai mât', 'Black flag on a real mast', 'Flickr, netfalls', 'référence de niveau'),
      img('https://www.eventprophire.com/wp-content/uploads/2024/11/SN14550-_Pirate-Galleon-with-Pirate-Sail_event_prop_hire_EPH_Creative_413-_optimised.jpg', 'EPH Creative : voile sombre et pavillon', 'EPH Creative: dark sail and flag', 'eventprophire.com', 'catalogue fabricant'),
    ],
    take: [
      t('Les voiles en lambeaux, déchirées en bandes qui pendent.', 'Sails in tatters, torn into hanging strips.'),
      t('Le mât cassé net, le bois éclaté au bout.', 'The mast snapped, the wood splintered at the break.'),
      t('Les cordages et les poulies qui tombent du mât.', 'Ropes and blocks hanging from the mast.'),
    ],
    better: [
      t('Un tronçon de mât brisé planté dans un bout de pont, pavillon noir figé dans le vent.', 'A broken mast section set in a piece of deck, black flag frozen in the wind.'),
      t('Pavillon et voiles en résine ou tôle sculptée, pas en tissu : rien ne se déchire ni ne s\'arrache.', 'Flag and sails in sculpted resin or sheet, not fabric: nothing tears or comes off.'),
      t('Sous UV, la tête de mort du pavillon s\'allume en blanc et le mât disparaît.', 'Under UV the skull on the flag glows white and the mast disappears.'),
    ],
  },
  '11': {
    hero: img(FL + '65535/55197917053_49e13071d0_b.jpg', 'Bombay Beach, tentacule sortant du sable', 'Bombay Beach, tentacle rising from the sand', 'Flickr, leerentz', 'référence de niveau', { marks: [{ n: 1, x: 0.4, y: 0.12 }, { n: 2, x: 0.49, y: 0.45 }, { n: 3, x: 0.45, y: 0.72 }] }),
    more: [
      img(NW + '2020/08/Yeppoon-Keppel-Kraken-Sprayground-water-play-Featured-image-scaled-scaled-scaled.jpg', 'Natureworks : tentacules du Keppel Kraken', 'Natureworks: Keppel Kraken tentacles', 'natureworks.com.au', 'réalisation fabricant'),
      img('https://www.gut-waldhof.de/uploads/3/2/1/1/32119905/krake-adventure-minigolf-hamburg_orig.jpg', 'Pirate\'s Island Hambourg : la pieuvre du minigolf', 'Pirate\'s Island Hamburg: the mini-golf octopus', 'gut-waldhof.de', 'référence de niveau'),
      img(FL + '65535/55566876797_5cb5393711_b.jpg', 'SeaWorld Orlando : tentacules sur la rocaille', 'SeaWorld Orlando: tentacles on the rockwork', 'Flickr', 'référence de niveau'),
    ],
    take: [
      t('Une silhouette franche : le bras monte, s\'affine et s\'enroule en crosse.', 'A clear silhouette: the arm rises, tapers and curls into a crook.'),
      t('Deux rangées de ventouses sur la face intérieure, de plus en plus petites vers la pointe.', 'Two rows of suckers on the inner face, smaller towards the tip.'),
      t('Le bras sort du sol, comme d\'une mer de sable.', 'The arm comes out of the floor, as from a sea of sand.'),
    ],
    better: [
      t('Trois bras de hauteurs différentes, posés au bord d\'une piste ou sur un terre-plein.', 'Three arms of different heights, set beside a lane or on a verge.'),
      t('Peau sculptée et peinte, du violet profond au rose sur le ventre, pas une couleur unie.', 'Sculpted, painted skin, from deep violet to pink on the belly, not one flat colour.'),
      t('Sous UV, les ventouses s\'allument en rose et les bras se découpent dans le noir.', 'Under UV the suckers glow pink and the arms cut out of the dark.'),
    ],
  },
  '12': {
    hero: img(FL + '5231/5830449798_6052b80e59_b.jpg', 'SeaWorld, le monstre du Kraken', 'SeaWorld, the Kraken monster', 'Flickr', 'référence de niveau', { marks: [{ n: 1, x: 0.27, y: 0.33 }, { n: 2, x: 0.33, y: 0.53 }, { n: 3, x: 0.68, y: 0.3 }] }),
    more: [
      img('https://precisionboard.com/wp-content/uploads/2018/07/4-kraken-sign-finished.png', 'Skallywag Bay : kraken en mousse sculptée et résine', 'Skallywag Bay: kraken in carved foam and resin', 'precisionboard.com', 'réalisation fabricant'),
      img(FL + '1847/30584007968_8c4df58d6a_b.jpg', 'Heide Park : dans la gueule du Krake', 'Heide Park: in the mouth of the Krake', 'Flickr, coastermadmatt', 'référence de niveau'),
    ],
    take: [
      t('Un œil énorme, qui suit le joueur.', 'A huge eye that follows the player.'),
      t('La gueule ouverte, les crocs bien dessinés.', 'The open mouth, well-drawn fangs.'),
      t('Une peau à motifs qui se lit de loin et qui est faite pour la lumière noire.', 'A patterned skin that reads from afar and is made for blacklight.'),
    ],
    better: [
      t('Une tête de pieuvre qui émerge du sol, bras repliés autour : elle sort de la mer au milieu du parcours.', 'An octopus head emerging from the floor, arms curled around: it rises from the sea in the middle of the course.'),
      t('Moins dessin animé : peau sculptée, plis et ventouses vrais, motif qui ne se révèle que sous UV.', 'Less cartoon: sculpted skin, true folds and suckers, a pattern revealed only under UV.'),
      t('Œil peint en fluo sur fond sombre : sous UV il s\'allume seul.', 'Eye painted fluorescent on a dark ground: under UV it lights up on its own.'),
    ],
  },
  '13': {
    hero: img(C + '6/6c/Boat_Wreck_-_Abersoch_Harbour_-_geograph.org.uk_-_3948476.jpg/1920px-Boat_Wreck_-_Abersoch_Harbour_-_geograph.org.uk_-_3948476.jpg', 'Abersoch, épave de canot', 'Abersoch, boat wreck', 'Wikimedia Commons, geograph.org.uk', 'CC BY-SA', { fit: 'cover', focus: [0.5, 0.7], marks: [{ n: 1, x: 0.22, y: 0.66 }, { n: 2, x: 0.55, y: 0.69 }, { n: 3, x: 0.82, y: 0.68 }] }),
    more: [
      img(C + '3/3d/Small_boat_wreck_in_Nea_Artaki_Euboea_Greece.jpg/1920px-Small_boat_wreck_in_Nea_Artaki_Euboea_Greece.jpg', 'Nea Artaki : épave dans l\'eau', 'Nea Artaki: wreck in the water', 'Wikimedia Commons', 'CC0'),
      img(C + '6/66/Shipwreck_Shore_%2829510847112%29.jpg/1920px-Shipwreck_Shore_%2829510847112%29.jpg', 'Shanghai Disneyland : Shipwreck Shore', 'Shanghai Disneyland: Shipwreck Shore', 'Wikimedia Commons', 'CC'),
    ],
    take: [
      t('La peinture écaillée en plaques, le bois gris dessous.', 'Paint peeling in patches, grey wood beneath.'),
      t('Des bordages arrachés qui montrent les membrures.', 'Torn-off planks that show the ribs.'),
      t('Le bateau couché, enfoncé dans le sol, de travers.', 'The boat lying over, sunk into the ground, askew.'),
    ],
    better: [
      t('Une chaloupe de navire du XVIIIe à clin, couchée et brisée en deux, au bord d\'une piste.', 'An 18th-century clinker-built ship\'s boat, lying over and broken in two, beside a lane.'),
      t('Bordages et membrures sculptés en un seul bloc : rien ne se décolle sous les pas ni les clubs.', 'Planks and ribs sculpted as one block: nothing comes loose under feet or clubs.'),
      t('Sous UV, le liseré peint du plat-bord s\'allume, le bois reste sombre.', 'Under UV the painted gunwale stripe glows, the wood stays dark.'),
    ],
  },
  '14': {
    hero: img(C + '8/85/SHDL_Treasure_Cove_Shipwreck.jpg/1920px-SHDL_Treasure_Cove_Shipwreck.jpg', 'Shanghai Disneyland, proue et figure de proue', 'Shanghai Disneyland, bow and figurehead', 'Wikimedia Commons', 'CC', { fit: 'cover', focus: [0.75, 0.45], marks: [{ n: 1, x: 0.86, y: 0.36 }, { n: 2, x: 0.7, y: 0.6 }, { n: 3, x: 0.6, y: 0.33 }] }),
    more: [
      img(NW + '2021/02/Undersea-facade01.jpg', 'Natureworks : façade de navire sur un minigolf', 'Natureworks: ship facade on a mini golf', 'natureworks.com.au', 'réalisation fabricant'),
      img('https://www.citygolf.com/media/1661/adventure-golf_hoebridge-golf-centre_england_city-golf-europe_pirate-ship.jpg', 'City Golf Europe : navire sur le parcours de Hoebridge', 'City Golf Europe: ship on the Hoebridge course', 'citygolf.com', 'réalisation fabricant'),
      img(C + 'a/ad/Piraten_in_Batavia_2020.jpg/1920px-Piraten_in_Batavia_2020.jpg', 'Europa-Park : Piraten in Batavia', 'Europa-Park: Piraten in Batavia', 'Wikimedia Commons', 'CC'),
    ],
    take: [
      t('Une figure de proue sculptée qui donne un visage au navire.', 'A carved figurehead that gives the ship a face.'),
      t('Le bordé usé, les couleurs passées, le bleu et l\'or écaillés.', 'Worn planking, faded colours, flaking blue and gold.'),
      t('Les volutes et les cordages de l\'étrave.', 'The scrolls and ropes of the stem.'),
    ],
    better: [
      t('Une proue qui sort du mur ou du sol en biais, à 2,5 m : un fragment, pas un navire entier.', 'A bow emerging from the wall or floor at an angle, 2.5 m high: a fragment, not a whole ship.'),
      t('La figure de proue au-dessus de 2,1 m, hors de portée des mains.', 'The figurehead above 2.1 m, out of reach of hands.'),
      t('Sous UV, l\'or des volutes et les yeux de la figure s\'allument.', 'Under UV the gold of the scrolls and the figure\'s eyes glow.'),
    ],
  },
  '15': {
    hero: img(C + '6/6c/Treasure_Cove_Skull_Rock.jpg/1920px-Treasure_Cove_Skull_Rock.jpg', 'Shanghai Disneyland, Skull Rock', 'Shanghai Disneyland, Skull Rock', 'Wikimedia Commons', 'CC', { marks: [{ n: 1, x: 0.35, y: 0.56 }, { n: 2, x: 0.82, y: 0.45 }, { n: 3, x: 0.54, y: 0.82 }] }),
    more: [
      img(C + '0/0d/Skull_Rock_in_Fantasyland_-_Disneyland_in_1978_01.jpg/1920px-Skull_Rock_in_Fantasyland_-_Disneyland_in_1978_01.jpg', 'Disneyland 1978 : le Skull Rock d\'origine', 'Disneyland 1978: the original Skull Rock', 'Wikimedia Commons', 'CC'),
      img('https://www.citygolf.com/media/2189/adventure-golf-legoland-guenzburg-scull2.jpg', 'City Golf Europe : crâne du minigolf de Legoland', 'City Golf Europe: Legoland mini-golf skull', 'citygolf.com', 'réalisation fabricant'),
      img('https://skullislandcapecod.com/wp-content/uploads/2025/07/skull.jpg', 'Skull Island, Cape Cod : le crâne du parcours', 'Skull Island, Cape Cod: the course skull', 'skullislandcapecod.com', 'référence de niveau'),
    ],
    take: [
      t('Une grotte éclairée de l\'intérieur, au fond de la bouche.', 'A cave lit from inside, deep in the mouth.'),
      t('Une vraie roche, strates et fissures, où le crâne se devine plus qu\'il ne se dessine.', 'Real rock, strata and cracks, where the skull is sensed more than drawn.'),
      t('Des caisses brisées et des épaves au pied, qui racontent les naufrages.', 'Broken crates and wreckage at the foot, telling of shipwrecks.'),
    ],
    better: [
      t('À l\'échelle du minigolf (2,5 m de haut), posé au bord d\'une piste : on regarde dans la bouche, on n\'y entre pas.', 'At mini-golf scale (2.5 m high), set beside a lane: you look into the mouth, you do not go in.'),
      t('Orbites profondes et peintes au noir, lueur rouge dans les yeux par LED 24 V.', 'Deep eye sockets painted black, a red glow in the eyes from 24 V LEDs.'),
      t('Sous UV, les bords des fissures s\'allument au pinceau sec ; la roche reste sombre.', 'Under UV the crack edges glow from the dry brush; the rock stays dark.'),
    ],
  },
};
