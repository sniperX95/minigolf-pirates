// Les fiches des pièces (src/structures/NN-*.js), dans l'ordre, avec leurs références de src/refs.js.
// Une pièce dont la 3D n'est pas encore rendue ne casse pas le reste : elle est signalée et sautée.
const fs = require('fs');
const path = require('path');

function loadAll() {
  const dir = path.join(__dirname, 'structures');
  const refsFile = path.join(__dirname, 'refs.js');
  const REFS = fs.existsSync(refsFile) ? require(refsFile) : {};
  const out = [];
  for (const f of fs.readdirSync(dir).filter((x) => /^\d\d-.*\.js$/.test(x)).sort()) {
    try { out.push(require(path.join(dir, f))); } catch (e) { console.error(`!! ${f} SAUTÉE : ${e.message}`); }
  }
  return out.map((s) => (s.refs || !REFS[s.id] ? s : { ...s, refs: REFS[s.id] }));
}

module.exports = { loadAll };
