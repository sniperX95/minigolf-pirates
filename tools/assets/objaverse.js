// Télécharge un modèle Sketchfab sans compte, par le miroir Objaverse 1.0 (Allen AI, Hugging Face) :
// les modèles Creative Commons publiés sur Sketchfab avant fin 2022, en GLB, sous la licence de leur auteur.
//   node tools/assets/objaverse.js <uid|url> ...
// La licence et l'auteur se relisent sur l'API publique Sketchfab ; NC et ND refusés. Même dossier et même
// SOURCE.json que tools/assets/sketchfab.js. Données seulement : rien n'est exécuté.
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const DL = path.join(__dirname, '..', '..', 'assets', 'downloads');
const ROOT = path.join(DL, 'sketchfab');
const HF = 'https://huggingface.co/datasets/allenai/objaverse/resolve/main/';
const INDEX = path.join(DL, 'objaverse', 'object-paths.json.gz');
const OK_LIC = /^(cc0|by|by-sa)$/;          // usage commercial permis ; pas de NC, pas de ND
const uidOf = (s) => (s.match(/([0-9a-f]{32})/) || [])[1];

async function get(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${r.status} ${url}`);
  return Buffer.from(await r.arrayBuffer());
}

async function index() {
  if (!fs.existsSync(INDEX)) {
    fs.mkdirSync(path.dirname(INDEX), { recursive: true });
    fs.writeFileSync(INDEX, await get(HF + 'object-paths.json.gz'));
  }
  return JSON.parse(zlib.gunzipSync(fs.readFileSync(INDEX)).toString('utf8'));
}

async function one(arg, idx) {
  const uid = uidOf(arg);
  if (!uid) throw new Error('uid introuvable : ' + arg);
  const info = JSON.parse((await get(`https://api.sketchfab.com/v3/models/${uid}`)).toString('utf8'));
  const lic = (info.license && info.license.slug) || '?';
  if (!OK_LIC.test(lic)) throw new Error(`${uid} : licence ${lic} refusée`);
  if (!idx[uid]) throw new Error(`${uid} : absent du miroir Objaverse (publié après 2022 ?)`);
  const dir = path.join(ROOT, uid);
  fs.mkdirSync(dir, { recursive: true });
  const src = { uid, name: info.name, author: info.user && (info.user.displayName || info.user.username), username: info.user && info.user.username,
    license: info.license && info.license.label, license_slug: lic, page: info.viewerUrl, faces: info.faceCount,
    via: 'Objaverse 1.0, huggingface.co/datasets/allenai/objaverse/' + idx[uid] };
  fs.writeFileSync(path.join(dir, 'SOURCE.json'), JSON.stringify(src, null, 1));
  const file = path.join(dir, 'model.glb');
  if (fs.existsSync(file)) { console.log(`${uid}  déjà là  ${src.name}`); return; }
  const buf = await get(HF + idx[uid]);
  if (buf.slice(0, 4).toString('latin1') !== 'glTF') throw new Error(`${uid} : le fichier reçu n'est pas un GLB`);
  fs.writeFileSync(file, buf);
  console.log(`${uid}  ${(buf.length / 1048576).toFixed(1)} Mo  ${src.license}  ${src.author}  ${src.name}`);
}

(async () => {
  const idx = await index();
  for (const a of process.argv.slice(2)) {
    try { await one(a, idx); } catch (e) { console.log(`${a}  ÉCHEC ${e.message}`); }
  }
})();
