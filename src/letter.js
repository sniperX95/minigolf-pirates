// Lettre d'accompagnement du dossier, en Word, sobre : une page, signée Fun Galaxy Factory.
// node src/letter.js  -> out/Letter-to-factories-EN.docx et out/Lettre-aux-usines-FR.docx
const fs = require('fs');
const path = require('path');
const { Document, Packer, Paragraph, TextRun, AlignmentType, LevelFormat } = require('docx');

const OUT = path.join(__dirname, '..', 'out');

const TXT = {
  en: {
    file: 'Letter-to-factories-EN.docx',
    place: 'Belgium, 26 October 2026',
    subject: 'Request for quotation: 15 pirate decor pieces for an indoor blacklight mini golf',
    hello: 'Hello,',
    intro: [
      'We are building a pirate-themed indoor mini golf under blacklight for Fun Galaxy, a family leisure centre in Belgium. We need 15 decor pieces, from a rum barrel to a skull rock, to stand on and beside the lanes. They are props, not playable holes.',
      'The attached drawing set FG-PIR shows, for each piece, reference pictures of the quality we want and a dimensioned drawing of the shape and size. Materials and methods are your choice: tell us what you would use and why.',
    ],
    recoTitle: 'What matters most to us:',
    reco: [
      ['Paint for blacklight first.', ' The room is lit by 365 nm UV-A lamps. Please make one painted chip per colour and send us photos under UV and in daylight before you paint the pieces. Whites and varnish must not turn blue under UV.'],
      ['Children will touch and lean on everything.', ' Round every edge, leave no gap a finger can enter, and fix every piece taller than 600 mm to the floor. If a shape on our drawing is weak, tell us and propose a stronger one.'],
      ['Fire.', ' Please give us the EN 13501-1 class of the full assembly (base, coating, paint), with the test report if you have one.'],
      ['3D before moulds.', ' Send your 3D for approval before tooling starts. We adjust proportions at that stage, not after.'],
      ['Photos at each step:', ' the first finished piece, mid-production, and before packing.'],
      ['Packing:', ' ISPM 15 wooden crates with foam, one crate per piece or section, marked with the FG-PIR number.'],
    ],
    quote: [
      'For the quotation, one line per piece please: 3D, mould, production, painting, effects, packing, FOB price with the port, and sea freight to Antwerp. Add the lead time from our 3D approval. Chinese New Year falls on 6 February 2027, so we would like to place the order in early December 2026.',
      'If something in the drawings is unclear, or could be done better or cheaper another way, please say so before quoting. We prefer an honest suggestion to a silent change.',
      'Thank you, we look forward to your reply.',
    ],
    bye: 'Best regards,',
  },
  fr: {
    file: 'Lettre-aux-usines-FR.docx',
    place: 'Belgique, le 26 octobre 2026',
    subject: "Demande de prix : 15 pièces de décor pirate pour un minigolf intérieur en lumière noire",
    hello: 'Bonjour,',
    intro: [
      "Nous préparons pour Fun Galaxy, un centre de loisirs familial en Belgique, un minigolf intérieur sur le thème des pirates, sous lumière noire. Il nous faut 15 pièces de décor, du tonneau de rhum au rocher en tête de mort, posées sur et à côté des pistes. Ce sont des décors, pas des trous jouables.",
      "Le dossier FG-PIR joint montre, pour chaque pièce, des photos de référence du niveau que nous voulons et un plan coté de la forme et de la taille. Les matériaux et les procédés sont votre choix : dites-nous ce que vous utiliseriez, et pourquoi.",
    ],
    recoTitle: 'Ce qui compte le plus pour nous :',
    reco: [
      ['La peinture sous lumière noire d\'abord.', ' La salle est éclairée par des lampes UV-A de 365 nm. Faites une puce peinte par teinte et envoyez-nous des photos sous UV et à la lumière du jour avant de peindre les pièces. Les blancs et le vernis ne doivent pas bleuir sous UV.'],
      ['Les enfants toucheront et s\'appuieront partout.', " Arrondissez toutes les arêtes, ne laissez aucun jeu où un doigt peut entrer, et fixez au sol toute pièce de plus de 600 mm. Si une forme de notre plan est fragile, dites-le et proposez plus solide."],
      ['Le feu.', ' Donnez-nous la classe EN 13501-1 de l\'assemblage complet (support, revêtement, peinture), avec le rapport d\'essai si vous l\'avez.'],
      ['La 3D avant les moules.', ' Envoyez votre 3D pour approbation avant de lancer l\'outillage. Nous ajustons les proportions à ce moment-là, pas après.'],
      ['Des photos à chaque étape :', ' la première pièce finie, la mi-production et avant l\'emballage.'],
      ['L\'emballage :', ' caisses en bois ISPM 15 avec mousse, une caisse par pièce ou par tronçon, marquée du numéro FG-PIR.'],
    ],
    quote: [
      "Pour le devis, une ligne par pièce s'il vous plaît : 3D, moule, fabrication, peinture, effets, emballage, prix FOB avec le port, et fret maritime jusqu'à Anvers. Ajoutez le délai compté depuis notre approbation de la 3D. Le Nouvel An chinois tombe le 6 février 2027 : nous aimerions passer commande début décembre 2026.",
      "Si quelque chose n'est pas clair dans les plans, ou peut se faire mieux ou moins cher autrement, dites-le avant de chiffrer. Nous préférons une suggestion franche à un changement discret.",
      'Merci, nous attendons votre réponse avec plaisir.',
    ],
    bye: 'Bien cordialement,',
  },
};

const P = (text, o = {}) => new Paragraph({ spacing: { after: o.after == null ? 160 : o.after, line: 300 }, alignment: o.align, children: Array.isArray(text) ? text : [new TextRun({ text, bold: o.bold })] });

function build(lang) {
  const t = TXT[lang];
  const doc = new Document({
    styles: { default: { document: { run: { font: 'Calibri', size: 22 } } } },
    numbering: { config: [{ reference: 'reco', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 300 } } } }] }] },
    sections: [{
      properties: { page: { margin: { top: 1300, bottom: 1200, left: 1400, right: 1400 } } },
      children: [
        P('Fun Galaxy Factory', { bold: true, after: 0 }),
        P(t.place, { after: 360 }),
        P(t.subject, { bold: true, after: 280 }),
        P(t.hello),
        ...t.intro.map((x) => P(x)),
        P(t.recoTitle, { after: 100 }),
        ...t.reco.map(([b, r]) => new Paragraph({ numbering: { reference: 'reco', level: 0 }, spacing: { after: 100, line: 300 }, children: [new TextRun({ text: b, bold: true }), new TextRun(r)] })),
        P('', { after: 60 }),
        ...t.quote.map((x) => P(x)),
        P(t.bye, { after: 240 }),
        P('Fun Galaxy Factory', { bold: true, after: 0 }),
      ],
    }],
  });
  return Packer.toBuffer(doc).then((buf) => {
    const f = path.join(OUT, t.file);
    fs.writeFileSync(f, buf);
    console.log('docx', f);
  });
}

fs.mkdirSync(OUT, { recursive: true });
Promise.all(['en', 'fr'].map(build)).catch((e) => { console.error(e); process.exit(1); });
