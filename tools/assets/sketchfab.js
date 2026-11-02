// Télécharge des modèles Sketchfab téléchargeables (CC0, CC BY) au format glTF, chacun dans son dossier.
// Le jeton vient de l'environnement (SKETCHFAB_API_TOKEN, chargé depuis le keystore) et n'est jamais affiché.
//   source ~/brainOS/secrets/keystore.env && node tools/assets/sketchfab.js <uid|url> ...
// Données seulement : l'archive est dézippée dans son dossier, rien n'y est exécuté.
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const ROOT = path.join(__dirname, '..', '..', 'assets', 'downloads', 'sketchfab');
const TOKEN = process.env.SKETCHFAB_API_TOKEN;
const OK_LIC = /^(cc0|by|by-sa)$/;          // usage commercial permis ; pas de NC, pas de ND
const uidOf = (s) => (s.match(/([0-9a-f]{32})/) || [])[1];

async function api(p, auth) {
  const r = await fetch('https://api.sketchfab.com/v3' + p, { headers: auth ? { Authorization: `Token ${TOKEN}` } : {} });
  if (!r.ok) throw new Error(`${r.status} ${p}`);
  return r.json();
}

async function one(arg) {
  const uid = uidOf(arg);
  if (!uid) throw new Error('uid introuvable : ' + arg);
  const info = await api(`/models/${uid}`);
  const lic = (info.license && info.license.slug) || '?';
  if (!OK_LIC.test(lic)) throw new Error(`${uid} : licence ${lic} refusée`);
  if (!info.isDownloadable) throw new Error(`${uid} : non téléchargeable`);
  const dir = path.join(ROOT, uid);
  fs.mkdirSync(dir, { recursive: true });
  const src = { uid, name: info.name, author: info.user && (info.user.displayName || info.user.username), license: info.license && info.license.label,
    license_slug: lic, page: info.viewerUrl, faces: info.faceCount };
  fs.writeFileSync(path.join(dir, 'SOURCE.json'), JSON.stringify(src, null, 1));
  if (fs.readdirSync(dir).some((f) => /\.(gltf|glb)$/i.test(f))) { console.log(`${uid}  déjà là  ${src.name}`); return; }
  if (!TOKEN) throw new Error('SKETCHFAB_API_TOKEN absent : rien téléchargé');
  const dl = await api(`/models/${uid}/download`, true);
  const pick = dl.glb ? ['glb', dl.glb] : dl.gltf ? ['zip', dl.gltf] : null;
  if (!pick) throw new Error(`${uid} : ni glb ni gltf`);
  const buf = Buffer.from(await (await fetch(pick[1].url)).arrayBuffer());
  const file = path.join(dir, pick[0] === 'glb' ? 'model.glb' : 'model.zip');
  fs.writeFileSync(file, buf);
  if (pick[0] === 'zip') {
    // tar de Windows lit le zip ; on refuse les chemins qui sortent du dossier
    const list = execFileSync('tar', ['-tf', file], { encoding: 'utf8' }).split(/\r?\n/).filter(Boolean);
    if (list.some((n) => n.startsWith('/') || n.includes('..'))) throw new Error(`${uid} : chemins suspects dans l'archive`);
    execFileSync('tar', ['-xf', file, '-C', dir]);
  }
  console.log(`${uid}  ${(buf.length / 1048576).toFixed(1)} Mo  ${src.license}  ${src.author}  ${src.name}`);
}

(async () => {
  for (const a of process.argv.slice(2)) {
    try { await one(a); } catch (e) { console.log(`${a}  ÉCHEC ${e.message}`); }
  }
})();
