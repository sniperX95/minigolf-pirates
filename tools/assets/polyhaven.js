// Télécharge des modèles Poly Haven (CC0) au format glTF, textures 2k, chacun dans son dossier.
// node tools/assets/polyhaven.js treasure_chest cannon_01 ...   [--res 2k]
// Données seulement : rien n'est exécuté. Chaque fichier est vérifié par son md5.
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const ROOT = path.join(__dirname, '..', '..', 'assets', 'downloads', 'polyhaven');
const args = process.argv.slice(2);
const res = (args.find((a) => a.startsWith('--res=')) || '--res=2k').slice(6);
const ids = args.filter((a) => !a.startsWith('--'));
const UA = { 'User-Agent': 'FunGalaxyFactory-decor/1.0' };

async function get(url) {
  const r = await fetch(url, { headers: UA });
  if (!r.ok) throw new Error(`${r.status} ${url}`);
  return Buffer.from(await r.arrayBuffer());
}

async function one(id) {
  const files = JSON.parse((await get(`https://api.polyhaven.com/files/${id}`)).toString());
  const info = JSON.parse((await get(`https://api.polyhaven.com/info/${id}`)).toString());   // type : 0 HDRI, 1 texture, 2 modèle
  // une texture : ses cartes en jpg ; un modèle : le .gltf et ses fichiers inclus ; un HDRI : le seul .hdr
  const dir = path.join(ROOT, id);
  fs.mkdirSync(dir, { recursive: true });
  let list;
  if (info.type === 1) {
    list = ['Diffuse', 'nor_gl', 'arm', 'Rough', 'Displacement'].filter((k) => files[k] && files[k][res])
      .map((k) => { const f = files[k][res].jpg; return [path.basename(new URL(f.url).pathname), f]; });
  } else {
    const g = files.gltf && (files.gltf[res] || files.gltf['2k'] || files.gltf['1k']);
    const h = files.hdri && (files.hdri[res] || files.hdri['2k']);
    if (!g && !h) throw new Error(`${id} : ni texture, ni glTF, ni HDRI`);
    const main = g ? g.gltf : h.hdr;
    list = [[path.basename(new URL(main.url).pathname), main], ...Object.entries(main.include || {})];
  }
  let total = 0;
  for (const [rel, f] of list) {
    const dest = path.join(dir, rel);
    if (!dest.startsWith(dir)) throw new Error('chemin refusé : ' + rel);
    if (fs.existsSync(dest) && crypto.createHash('md5').update(fs.readFileSync(dest)).digest('hex') === f.md5) { total += f.size; continue; }
    const buf = await get(f.url);
    const md5 = crypto.createHash('md5').update(buf).digest('hex');
    if (f.md5 && md5 !== f.md5) throw new Error(`${rel} : md5 différent`);
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.writeFileSync(dest, buf);
    total += buf.length;
  }
  fs.writeFileSync(path.join(dir, 'SOURCE.json'), JSON.stringify({ id, name: info.name, authors: info.authors, license: 'CC0 1.0', page: `https://polyhaven.com/a/${id}`, dimensions_mm: info.dimensions, res }, null, 1));
  console.log(`${id}  ${(total / 1048576).toFixed(1)} Mo  ${list.length} fichiers  ${dir}`);
}

(async () => {
  for (const id of ids) {
    try { await one(id); } catch (e) { console.log(`${id}  ÉCHEC ${e.message}`); }
  }
})();
