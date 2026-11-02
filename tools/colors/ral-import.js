// Importe le nuancier RAL Classic (code, nom anglais, sRGB, CIELab) depuis le wikitexte de la page Wikipédia
// « List of RAL colours » (tableau détaillé : hex, R G B, TSL, puis L* a* b*). Écrit src/data/ral-classic.json.
//   curl -sL "https://en.wikipedia.org/w/index.php?title=List_of_RAL_colours&action=raw" -o ral-en.wiki
//   node tools/colors/ral-import.js ral-en.wiki
const fs = require('fs');
const path = require('path');

const src = process.argv[2];
if (!src) { console.error('usage : node tools/colors/ral-import.js <ral-en.wiki>'); process.exit(1); }
const num = (s) => Number(String(s).replace(/−/g, '-').replace(/[^0-9.\-]/g, ''));
const out = {};
for (const line of fs.readFileSync(src, 'utf8').split('\n')) {
  // |RAL 7021||style="text-align:left"|Black grey||{{...}} ||#2E3234||49.72||48||50||52||210°|| 4 ||19.61||20.639||−0.806||−1.325||...
  const m = line.match(/^\|RAL (\d{4})\|\|style="text-align:left"\|([^|]+)\|\|.*?\|\|#([0-9A-Fa-f]{6})\|\|(.*)$/);
  if (!m) continue;
  const f = m[4].split('||').map((x) => x.trim());
  const lab = [num(f[7]), num(f[8]), num(f[9])];
  if (lab.some((v) => Number.isNaN(v))) throw new Error(`RAL ${m[1]} : L*a*b* illisible (${f.slice(7, 10).join(' ')})`);
  // les noms portent parfois un lien wiki : [[Raspberry red]] ou [[Page|Nom]]
  const en = m[2].replace(/\[\[(?:[^\]|]*\|)?([^\]]*)\]\]/g, '$1').trim();
  out[m[1]] = { en, hex: '#' + m[3].toUpperCase(), lab };
}
const n = Object.keys(out).length;
if (n < 200) throw new Error(`seulement ${n} teintes lues : le tableau de la page a changé`);
const dst = path.join(__dirname, '..', '..', 'src', 'data', 'ral-classic.json');
fs.mkdirSync(path.dirname(dst), { recursive: true });
fs.writeFileSync(dst, JSON.stringify({ source: 'Wikipedia, List of RAL colours (en), tableau détaillé ; sRGB et CIELab indicatifs, le nuancier RAL physique fait foi', fetched: new Date().toISOString().slice(0, 10), colours: out }, null, 1));
console.log(n, 'teintes ->', dst);
