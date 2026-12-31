// Confere no papel se todo buraco dá para atravessar A PÉ, sem o Caju. Rode: node testes/alcance.js
const fs = require("fs"), vm = require("vm"), dir = __dirname + "/../src/";
const c = {}; vm.createContext(c);
vm.runInContext(fs.readFileSync(dir + "config.js", "utf8") + fs.readFileSync(dir + "fases.js", "utf8") + ";this.X={FASES,montarMapa,TAM,CHAO,JOGADOR}", c);
const { FASES, montarMapa, TAM, CHAO, JOGADOR: P } = c.X; let ruins = 0;
FASES.forEach((f, n) => {
  const m = montarMapa(f), nos = []; let x = 0;
  for (const b of [...m.buracos, { x1: m.fim, x2: m.fim }]) { nos.push({ a: x, b: b.x1, y: CHAO, chao: 1 }); x = b.x2; }
  for (const o of m.coisas) {
    const l = { "=": o.tam * TAM, x: 62, "<": 118, "^": 118 }[o.letra]; if (!l) continue;
    const cx = o.letra === "=" ? o.x + l / 2 : o.x + TAM / 2, mx = o.letra === "<" ? 66 : 0, my = o.letra === "^" ? 62 : 0;
    nos.push({ a: cx - l / 2, b: cx + l / 2, y: o.y + 6, mx, my });
  }
  const alcance = (sobe) => { const h = P.pulo ** 2 / 2 / P.gravidade - sobe; return h < 12 ? -1 : P.vel * (P.pulo / P.gravidade + Math.sqrt((2 * h) / P.gravidade)) * 0.88; };
  const liga = (p, q) => { const sobe = p.y - q.y - (p.my || 0) * 0.8 - (q.my || 0) * 0.8, vao = Math.max(0, q.a - p.b - (p.mx || 0) * 0.8 - (q.mx || 0) * 0.8); return q.b > p.a && vao <= alcance(sobe) + 20; };
  const ok = new Set([nos[0]]), fila = [nos[0]];
  while (fila.length) { const p = fila.pop(); for (const q of nos) if (!ok.has(q) && liga(p, q)) { ok.add(q); fila.push(q); } }
  const chao = nos.filter((o) => o.chao && !ok.has(o)); const soltas = nos.filter((o) => !o.chao && !ok.has(o));
  const mola = (o) => m.coisas.some((t) => t.letra === "T" && Math.abs(t.x - o.a) < 700);   // essas se alcançam pelo guarda-sol
  for (const o of [...chao, ...soltas.filter((o) => !mola(o))]) { ruins++; console.log(`fase ${n + 1}: não alcança x=${o.a} (${[...m.marcos].reverse().find((k) => k.x <= o.a + 1).nome}) ${o.chao ? "CHÃO" : "plataforma"}`); }
  for (const o of m.coisas.filter((o) => "BVAGL".includes(o.letra))) if (m.buracos.some((b) => o.x + TAM > b.x1 && o.x < b.x2)) { ruins++; console.log(`fase ${n + 1}: caixa em cima de buraco x=${o.x}`); }
  for (const k of f.pedacos) { const p = c.X && vm.runInContext(`PEDACOS[${JSON.stringify(k)}]`, c); if (!p) throw Error("pedaço não existe: " + k); }
  console.log(`fase ${n + 1}: ${m.colunas} colunas, ${m.buracos.length} buracos, ${m.coisas.filter((o) => "SEMPd".includes(o.letra)).length} inimigos, ${m.coisas.filter((o) => o.letra === "C").length} moedas`);
});
process.exit(ruins ? 1 : 0);
