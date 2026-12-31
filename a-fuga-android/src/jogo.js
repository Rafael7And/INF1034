// ===================== O JOGO =====================
// J guarda tudo da fase atual. "passo(dt)" faz as contas; "desenhar()" põe cada coisa no lugar na tela.
// dt = tempo que passou, em segundos: assim o jogo tem a mesma velocidade em qualquer celular.
let S = null;                    // a cena do Phaser (serve para criar imagens)
let J = null;                    // o estado da fase
const PX = 0.72;                 // tamanho de 1 pixel das artes desenhadas (herói, Caju, objetos)
const PG = 1 / 1.8;              // tamanho de 1 pixel das folhas de inimigos e cenários
const PASSO = 1 / 120;
const limitar = (v, a, b) => Math.max(a, Math.min(b, v));
const sorteio = (a, b) => a + Math.random() * (b - a);
const bate = (a, b) => a.x1 < b.x2 && a.x2 > b.x1 && a.y1 < b.y2 && a.y2 > b.y1;
const caixaDe = (o, folga = 0) => ({ x1: o.x - o.l / 2 + folga, x2: o.x + o.l / 2 - folga, y1: o.y - o.a + folga, y2: o.y - folga });   // x = meio, y = pés

// ---------- imagens ----------
function por(chave, x, y, esc = PX, prof = 10, ox = 0.5, oy = 1) {
  return S.add.image(x, y, chave).setScale(esc).setOrigin(ox, oy).setDepth(prof);
}
function virar(sp, dir, ox) { sp.setFlipX(dir < 0); sp.setOrigin(dir < 0 ? 1 - ox : ox, sp.originY); }

const Jogo = {
  jogando: false, escala: 1, larg: 1067,

  carregar(c) {
    c.load.setPath("arte/");
    for (const n of ["parado", "pular", "agachar"]) c.load.image("h_" + n, `heroi/${n}.png`);
    for (let i = 1; i <= 6; i++) c.load.image("h_andar" + i, `heroi/andar_${i}.png`);
    for (let i = 1; i <= 4; i++) c.load.image("h_soco" + i, `heroi/soco_${i}.png`);
    for (const n of NOMES_CAJU) c.load.image("c_" + n, `caju/${n}.png`);
    for (const n in FOLHAS) c.load.spritesheet("g_" + n, `gente/${n}.png`, { frameWidth: FOLHAS[n][0], frameHeight: FOLHAS[n][1] });
    for (const n of ["moeda0", "moeda1", "moeda2", "moeda3", "ovo", "ovo_racha", "lingua_ponta", "lingua_meio", "coco", "vaso", "pinha", "pedra", "van", "fogo0", "fogo1", "papel0", "papel1", "drone0", "drone1",
      "bandeira", "bandeira_ok0", "bandeira_ok1", "bandeira_ok2", "bandeira_ok3", "trampolim", "trampolim_baixo", "barra_madeira", "barra_concreto", "barra_tronco", "barra_pedra", "cone", "placa", "pa", "moto", "vida", "pastel", "caldo", "laser", "caixa", "esfera", "osso", "caramelo", "caramelo0", "caramelo1", "caramelo2", "caramelo3", "caramelo4", "caramelo5", "caramelo_cava0", "caramelo_cava1", "toca0", "toca1", "bueiro", "escada", "barco", "barco_b", "tronco_rio", "pedra_rio", "rampa", "cais", "bonde", "bondinho", "bondinho_g", "bola"]) c.load.image("o_" + n, `objetos/${n}.png`);
    for (const n of ["chinelo", "brigadeiro", "sombrinha", "pista"]) c.load.image("o_" + n, `objetos/${n}.png`);
    for (const t of ["rua", "rua_n", "terra", "terra_n"]) for (const n of [2, 3, 4]) c.load.image(`o_buraco_${t}${n}`, `objetos/buraco_${t}${n}.png`);
    for (const t in TIPOS) for (let q = 0; q < (TIPOS[t].arte || 0); q++) c.load.image("b_" + t + q, `gente/${t}${q}.png`);
    c.load.image("f0_0", "fundos/f0_0.jpg");
  },
  // o cenário é pesado: só o da fase atual fica na memória do celular
  pedacosFundo: (f) => (f <= 5 ? 8 : 4),
  abrirFundo(f, andou) {
    if (this.fundo === f) return Promise.resolve();
    return new Promise((pronto) => {
      for (let i = 0; i < 8; i++) if (this.fundo && S.textures.exists(`f${this.fundo}_${i}`)) S.textures.remove(`f${this.fundo}_${i}`);
      for (let i = 0; i < this.pedacosFundo(f); i++) { S.load.setPath("arte/"); S.load.image(`f${f}_${i}`, `fundos/f${f}_${i}.jpg`); }
      this.fundo = f; if (andou) S.load.on("progress", andou); S.load.once("complete", () => { S.load.off("progress", andou); pronto(); }); S.load.start();
    });
  },

  // texturas simples feitas na hora: ponto, sombra, brilho, raios de sol e borda escura
  texturas(c) {
    const nova = (n, w, h, f) => { if (c.textures.exists(n)) return; const t = c.textures.createCanvas(n, w, h); f(t.getContext()); t.refresh(); };
    nova("ponto", 8, 8, (x) => { x.fillStyle = "#fff"; x.fillRect(0, 0, 8, 8); });
    nova("pilar", 14, 64, (x) => { for (const [cor, a, l] of [["#1a1022", 0, 14], ["#fff", 2, 10], ["#ddd", 4, 8], ["#a9a9b4", 8, 4]]) { x.fillStyle = cor; x.fillRect(a, 0, l, 64); } });
    nova("seta", 44, 50, (x) => { for (const [cor, e] of [["#1a1022", 9], ["#ffd84a", 3]]) { x.strokeStyle = x.fillStyle = cor; x.lineWidth = e; x.lineJoin = "round"; x.beginPath(); for (const [a, b] of [[22, 6], [38, 24], [29, 24], [29, 43], [15, 43], [15, 24], [6, 24]]) x.lineTo(a, b); x.closePath(); x.stroke(); x.fill(); } });
    nova("sombra", 128, 32, (x) => { x.scale(1, 0.25); const g = x.createRadialGradient(64, 64, 8, 64, 64, 62); g.addColorStop(0, "rgba(14,8,34,.55)"); g.addColorStop(0.6, "rgba(14,8,34,.4)"); g.addColorStop(1, "rgba(14,8,34,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
    nova("brilho", 128, 128, (x) => { const g = x.createRadialGradient(64, 64, 2, 64, 64, 62); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.35, "rgba(255,255,255,.35)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
    // água do rio: fundo com brilhos e a onda que passa na frente do barco
    const agua = (x, w, h, cores, topo) => { for (let y = 0; y < h; y += 4) for (let a = 0; a < w; a += 4) { const k = Math.sin((a / w) * 6.283 * 2 + y * 0.35) + Math.sin((a / w) * 6.283 * 5 - y * 0.21), crista = topo && y < 8 + 4 * Math.round(1 + Math.sin((a / w) * 6.283 * 3)); if (crista && y < 4 * Math.round(1 + Math.sin((a / w) * 6.283 * 3))) continue; x.fillStyle = crista ? "#eefcff" : cores[k > 1.35 ? 2 : k > 0.1 ? 1 : 0]; x.fillRect(a, y, 4, 4); } };
    nova("agua", 256, 136, (x) => { agua(x, 256, 136, ["#1f7fd0", "#2f98e6", "#9fe0fb"], false); const g = x.createLinearGradient(0, 0, 0, 136); g.addColorStop(0, "rgba(180,236,255,.35)"); g.addColorStop(0.4, "rgba(20,80,170,0)"); g.addColorStop(1, "rgba(10,40,120,.45)"); x.fillStyle = g; x.fillRect(0, 0, 256, 136); });
    nova("agua_frente", 256, 88, (x) => { x.globalAlpha = 0.9; agua(x, 256, 88, ["#1b74c4", "#2c90de", "#c8f0ff"], true); });
    // bolha do escudo: vidro azul com borda grossa e reflexo; o anel de traços gira em volta
    nova("bolha", 200, 200, (x) => {
      const g = x.createRadialGradient(100, 100, 30, 100, 100, 92); g.addColorStop(0, "rgba(120,225,255,.10)"); g.addColorStop(0.7, "rgba(90,200,255,.26)"); g.addColorStop(1, "rgba(60,170,255,.62)");
      x.fillStyle = g; x.beginPath(); x.arc(100, 100, 90, 0, 7); x.fill();
      for (const [cor, l] of [["#0c2a5c", 11], ["#7fe8ff", 6], ["#ffffff", 2]]) { x.strokeStyle = cor; x.lineWidth = l; x.beginPath(); x.arc(100, 100, 90, 0, 7); x.stroke(); }
      x.lineCap = "round"; x.strokeStyle = "rgba(255,255,255,.9)"; x.lineWidth = 9; x.beginPath(); x.arc(100, 100, 74, 3.5, 4.4); x.stroke(); x.beginPath(); x.arc(100, 100, 74, 4.62, 4.72); x.stroke();
    });
    nova("bolha_anel", 240, 240, (x) => { x.lineCap = "round"; for (let i = 0; i < 6; i++) for (const [cor, l] of [["#0c2a5c", 13], ["#ffe27a", 7]]) { x.strokeStyle = cor; x.lineWidth = l; x.beginPath(); x.arc(120, 120, 109, i * 1.047, i * 1.047 + 0.42); x.stroke(); } });
    nova("caco", 28, 28, (x) => { x.fillStyle = "#e8fbff"; x.strokeStyle = "#2f8fd8"; x.lineWidth = 3; x.beginPath(); x.moveTo(4, 6); x.lineTo(24, 10); x.lineTo(12, 25); x.closePath(); x.fill(); x.stroke(); });
    nova("poeira", 32, 32, (x) => { x.fillStyle = "#fff"; for (const [a, b, r] of [[10, 18, 8], [20, 14, 9], [23, 21, 7], [15, 23, 7]]) { x.beginPath(); x.arc(a, b, r, 0, 7); x.fill(); } });
    nova("impacto", 128, 128, (x) => { x.translate(64, 64); x.fillStyle = "#fff"; for (let i = 0; i < 10; i++) { x.rotate(Math.PI / 5); x.beginPath(); x.moveTo(-7, -14); x.lineTo(0, i % 2 ? -62 : -42); x.lineTo(7, -14); x.fill(); } x.beginPath(); x.arc(0, 0, 18, 0, 7); x.fill(); });
    nova("raios", 512, 300, (x) => { x.filter = "blur(5px)"; for (let i = 0; i < 9; i++) { const a = 0.35 + i * 0.15, g = x.createLinearGradient(512, 0, 512 - 520 * Math.cos(a), 520 * Math.sin(a)); g.addColorStop(0, "rgba(255,236,170,.34)"); g.addColorStop(1, "rgba(255,236,170,0)"); x.fillStyle = g; x.beginPath(); x.moveTo(520, -20); x.lineTo(520 - 640 * Math.cos(a), 640 * Math.sin(a)); x.lineTo(520 - 640 * Math.cos(a + 0.07), 640 * Math.sin(a + 0.07)); x.fill(); } });
    nova("borda", 256, 144, (x) => { const g = x.createRadialGradient(128, 66, 70, 128, 72, 165); g.addColorStop(0, "rgba(10,6,30,0)"); g.addColorStop(1, "rgba(10,6,30,.55)"); x.fillStyle = g; x.fillRect(0, 0, 256, 144); });
  },

  // ---------- começar uma fase (ou voltar da bandeira) ----------
  comecar(numero, volta, vidas = 0, inf = null) {   // vidas: corações trazidos da fase anterior; inf: dados do modo infinito
    this.limpar();
    const fase = inf ? inf.fase : FASES[numero], mapa = montarMapa(fase);
    J = {
      numero, fase, mapa, inf, sala: null, barco: false, cao: null, osso: 0, pedras: [], rampas: [], tocas: [], enfeite: null, extra: volta?.extra || 0, tempo: volta?.tempo || 0, cam: 0, treme: 0, para: 0, fim: null,
      caixas: [], barras: [], inimigos: [], tiros: [], itens: [], moedas: [], caindo: [], molas: [], bandeiras: [], motos: [], efeitos: [], textos: [], ondas: [],
      ovos: [], cajuSolto: null, chefe: null, van: null, moedasPegas: volta?.moedas || 0, totalMoedas: 0, pontos: volta?.pontos || 0, prisoes: volta?.prisoes || 0,
      pegas: new Set(volta?.pegas || []), ponto: volta?.ponto || null, salvo: volta?.ponto ? { ...volta } : null, enfeites: [], obras: [], proxFala: 0, par: volta?.par || { num: Math.floor(Math.random() * 11) },
    };
    const x0 = J.ponto ? J.ponto.x : 110;
    J.j = { x: x0, y: CHAO, l: 30, a: 82, vx: 0, vy: 0, dir: 1, chao: true, chaoTempo: 0.1, baixo: false, vidas: Math.max(JOGADOR.vidas, volta?.vidas || vidas), inv: 0, soco: 0, bateu: new Set(), anim: 0, seguro: x0,
      montado: !!volta?.montado, lingua: null, cheio: 0, poder: null, fogo: 0, escudo: false, turbo: 0, helice: 0, caldo: 0, doce: 0, flutua: false, noAr: 0, municao: volta?.municao || 0, esticar: 0, passoT: 0, empurra: 0 };
    J.cam = limitar(x0 - this.larg * 0.35, 0, mapa.fim - this.larg);
    this.cenario();
    mapa.coisas.forEach((c, i) => this.criar(c, i)); if (fase.chefe) this.esconderPista();
    J.j.sp = por("h_parado", 0, 0, PX, 30); J.j.sombra = por("sombra", 0, 0, 0.7, 9, 0.5, 0.5); J.j.canoa = por("o_barco", 0, 0, PX, 31, 0.5, 0.42).setVisible(false); J.j.sombrinha = por("o_sombrinha", 0, 0, 1, 32, 0.5, 0.94).setVisible(false);
    J.j.bolha = por("bolha", 0, 0, 1, 31, 0.5, 0.5).setVisible(false); J.j.anel = por("bolha_anel", 0, 0, 1, 31, 0.5, 0.5).setVisible(false); J.j.aura = por("brilho", 0, 0, 2.2, 29, 0.5, 0.5).setBlendMode("ADD").setTint(0x4ac8ff).setVisible(false);
    J.j.linguaM = por("o_lingua_meio", 0, 0, PX, 32, 0, 0.5).setVisible(false); J.j.linguaP = por("o_lingua_ponta", 0, 0, PX, 33, 0.1, 0.5).setVisible(false);
    if (volta?.comCaju) this.soltarCaju(x0 + 90, CHAO, false);
    this.jogando = true; Som.musica("fase", fase.tom); this.desenhar(0); Telas.placar();
  },
  esconderPista() {                                         // o número do chefe no par ou ímpar, riscado numa tabuinha no meio da fase
    const m = J.mapa, R = m.rio, agua = (x) => R && x > R.x1 + 60 && x < R.x2 - 60, coisas = [...J.caixas, ...J.molas, ...J.bandeiras, ...J.ovos, ...J.tocas];
    const livre = (x) => (agua(x) || [-34, 0, 34].every((k) => this.temChao(x + k, x + k))) && !m.buracos.some((b) => x > b.x1 - 170 && x < b.x2 + 170) && !coisas.some((c) => Math.abs(c.x - x) < 80);
    let x = m.arena / 2; for (let d = 0; d < m.arena * 0.3; d += TAM / 2) { const q = [x + d, x - d].find(livre); if (q) { x = q; break; } }
    const f = J.fase, cor = f.noite || ["chuva", "vagalumes"].includes(f.clima) ? 0x8a90b8 : 0xd8d0c0, y = agua(x) ? CHAO + 26 : CHAO - 4;
    J.pista = por("o_pista", x, y, 1, 6).setTint(cor);
    S.add.text(x + 13, y - 50, J.par.num, { fontFamily: "Jersey, sans-serif", fontSize: 26, color: "#decea8" }).setOrigin(0.5).setDepth(6.1).setRotation(-0.08).setTint(cor === 0xd8d0c0 ? cor : 0xe0e0ff);
  },
  // resultado do par ou ímpar: "lado" é "par" ou "impar", "n" é o número que a pessoa colocou
  disputar(lado, n) { const soma = n + J.par.num, deu = soma % 2 ? "impar" : "par"; J.par.jogou = true; J.par.ganhou = lado === deu; return { soma, deu, ganhou: J.par.ganhou }; },
  depoisDoPar() {
    const c = J?.chefe; if (!c || !J.par.ganhou) return;
    c.vida = Math.max(1, c.vida - Math.max(1, Math.round(c.vidaMax * PAR.tira))); c.tonto = PAR.tonto; this.descansar(c, PAR.tonto * CHEFE.ritmo * Math.sqrt(J.fase.dif)); this.texto(c.x, c.y - 180, "TONTO!", "#ffe27a", 34); Telas.placar();
  },
  limpar() { if (S) { S.children.removeAll(true); S.cameras.main.resetFX(); } J = null; },

  cenario() {
    const { mapa, fase } = J, f = fase.fundo;
    J.fundos = [];
    const qtdF = this.pedacosFundo(f);
    for (let i = 0; i * 960 < mapa.fim + 960; i++) {        // cenários de 1 a 5 têm 8 pedaços e voltam espelhados; os outros têm 4 e se repetem
      const volta = qtdF === 8 ? Math.floor(i / 8) : 0, k = i % qtdF, n = volta % 2 ? 7 - k : k;
      J.fundos.push(S.add.image(i * 960, 0, `f${f}_${n}`).setOrigin(0, 0).setDepth(0).setDisplaySize(961, ALTURA).setFlipX(volta % 2 === 1));
    }
    if (mapa.porao) for (let x = mapa.porao.x1; x < mapa.porao.x2; x += 960) J.fundos.push(S.add.image(x, 0, "f0_0").setOrigin(0, 0).setDepth(0).setDisplaySize(961, ALTURA));
    this.montarEnfeite();
    for (const b of mapa.buracos) {                          // buracos: junta peças de 2, 3 e 4 quadrados
      let n = Math.round((b.x2 - b.x1) / TAM), x = b.x1; const partes = [];
      while (n > 0) { const p = n > 5 || n === 4 ? 4 : n === 5 ? 3 : Math.max(2, Math.min(n, 4)); partes.push(p); n -= p; }
      const total = b.x2 - b.x1, tipoB = b.porao ? "rua_n" : fase.buraco;
      if (partes.length === 1) por(`o_buraco_${tipoB}${partes[0]}`, x + total / 2, 497, PX, 2, 0.5, 0);
      else {                                                 // buraco comprido: estica o miolo e recorta as beiradas
        const ch = `o_buraco_${tipoB}4`, w = S.textures.get(ch).getSourceImage().width, h = S.textures.get(ch).getSourceImage().height, m = 120;
        const esq = por(ch, x - 14, 497, PX, 2, 0, 0); esq.setCrop(0, 0, m, h);
        const di = por(ch, b.x2 + 14, 497, PX, 2, 1, 0); di.setCrop(w - m, 0, m, h);
        const ini = x - 14 + m * PX, fimx = b.x2 + 14 - m * PX, parte = (w - 2 * m) * PX;
        for (let q = ini; q < fimx - 0.5; q += parte) { const im = por(ch, q - m * PX, 497, PX, 2, 0, 0); im.setCrop(m, 0, Math.min(w - 2 * m, (fimx - q) / PX), h); }
      }
    }
    // obra em volta dos buracos: é só desenho, ninguém bate nela
    const avisos = ["EM MANUTENÇÃO", "ESTAMOS EM OBRAS", "DESCULPE O TRANSTORNO", "OBRA SEM PRAZO"], noite = fase.noite || fase.clima === "chuva" || fase.clima === "vagalumes", escuro = noite ? 0xa8b0e0 : 0xffffff;
    mapa.buracos.forEach((b, i) => {
      if (b.porao) return;
      for (const x of [b.x1 - 24, b.x2 + 24]) if (this.temChao(x - 14, x + 14) && this.temChao(x, x)) por("o_cone", x, CHAO - 5, PX * 0.85, 7).setTint(escuro);
      const x = [b.x1 - 98, b.x2 + 98].find((q) => [-60, 0, 60].every((k) => this.temChao(q + k, q + k))); if (x === undefined) return;
      const o = { x, meio: (b.x1 + b.x2) / 2, l: b.x2 - b.x1, i, luz: [], jogou: false };
      por("o_placa", x, CHAO - 7, PX, 6).setTint(escuro);
      [[fase.obra, 63, 16, "#8a1c14"], [avisos[i % avisos.length], 50, 9, "#1a1022"]].forEach(([frase, y, alt, cor]) => {
        const tx = S.add.text(x, CHAO - y, frase, { fontFamily: "Jersey, sans-serif", fontSize: 44, color: cor }).setOrigin(0.5).setDepth(6);
        tx.setScale(Math.min(alt / 26, 110 / tx.width));
      });
      for (const k of [-1, 1]) o.luz.push(por("brilho", x + k * 47.5, CHAO - 88, 0.5, 7, 0.5, 0.5).setBlendMode("ADD").setTint(0xffa030));
      o.pa = por("o_pa", o.meio, 0, PX, 3, 0.5, 0).setTint(escuro); J.obras.push(o);
    });
    const fixo = (im, sf = 0) => im.setScrollFactor(sf), laranja = fase.fundo === 4 || fase.fundo === 9;
    J.laranja = laranja; J.raios = noite || fase.semRaios ? null : fixo(S.add.image(0, 0, "raios").setOrigin(1, 0).setDepth(44).setBlendMode("ADD").setAlpha(laranja ? 0.8 : 0.55).setTint(laranja ? 0xffb070 : 0xffffff));
    J.borda = fixo(S.add.image(0, 0, "borda").setOrigin(0, 0).setDepth(46).setAlpha(noite ? 0.95 : 0.45));
    J.luz = noite ? por("brilho", 0, 0, 4.4, 8, 0.5, 0.5).setBlendMode("ADD").setAlpha(0.2).setTint(0x9fb4ff) : null;
    J.clima = [];
    const qtd = { mar: 26, sol: 16, chuva: 80, folhas: 18, vagalumes: 26, festa: 34, nevoa: 12 }[fase.clima];
    for (let i = 0; i < qtd; i++) {
      const p = { x: Math.random(), y: Math.random(), f: Math.random() * 7, v: sorteio(0.6, 1.3) };
      p.sp = fixo(S.add.image(0, 0, fase.clima === "vagalumes" ? "brilho" : "ponto").setDepth(fase.clima === "mar" ? 3 : 43));
      if (fase.clima === "chuva") p.sp.setDisplaySize(1.6, 24).setAlpha(0.32).setTint(0xbcd0ff).setRotation(0.16);
      if (fase.clima === "folhas") p.sp.setDisplaySize(9, 6).setTint([0xe8a03c, 0xd46a34, 0x9cbc48][i % 3]);
      if (fase.clima === "festa") p.sp.setDisplaySize(8, 5).setTint([0xffd84a, 0x46c45e, 0x4a8cff, 0xffffff, 0xff6a8a][i % 5]);
      if (fase.clima === "nevoa") p.sp.setTexture("brilho").setScale(4.5 * p.v, 2.2).setAlpha(0.2).setTint(0xf2fcff);
      if (fase.clima === "sol") p.sp.setDisplaySize(3, 3).setAlpha(0.35).setTint(0xfff3c4);
      if (fase.clima === "vagalumes") p.sp.setScale(0.16).setTint(0xe8ff7a).setBlendMode("ADD");
      if (fase.clima === "mar") p.sp.setBlendMode("ADD").setTint(0xfff6d0).setScrollFactor(1);
      J.clima.push(p);
    }
  },

  criar(c, i) {
    const x = c.x + TAM / 2, base = c.y + TAM, { fase } = J, atras = J.ponto && c.x < J.ponto.x - 40;
    switch (c.letra) {
      case "B": case "V": case "A": case "G": case "L": { if (J.pegas.has("k" + i)) break; const k = { i, x, y: base, l: TAM, a: TAM, tem: c.letra, bal: 0 }; k.sp = por("o_caixa", x, base, 48 / 87, 12); J.caixas.push(k); break; }
      case "C": { const porao = c.x > J.mapa.fim; if (!porao) J.totalMoedas++; if (!J.pegas.has("m" + i)) J.moedas.push({ i, porao, x, y: c.y + 24, sp: por("o_moeda0", x, c.y + 24, 0.8, 14, 0.5, 0.5) }); break; }
      case "D": if (!atras) J.ovos.push({ x, y: base, l: 46, a: 58, racha: 0, sp: por("o_ovo", x, base, PX, 13), sb: por("sombra", x, base, 0.45, 9, 0.5, 0.5) }); break;
      case "K": { const b = { x, y: base, ok: J.ponto && x <= J.ponto.x + 1, t: 0 }; b.sp = por(b.ok ? "o_bandeira_ok0" : "o_bandeira", x, base, PX, 11, 0.12, 1); J.bandeiras.push(b); if (this.noRio(x)) por("o_barco_b", x + 20, base + 24, PX * 0.9, 12); break; }
      case "R": this.inimigo("rato", x, base, false); break;
      case "N": this.inimigo("barata", x, base, false); break;
      case "J": this.inimigo("jacare", x, base, false); break;
      case "b": case "s": this.inimigo(c.letra === "b" ? "burocrata" : "sapo", x, base, atras, { canoa: por("o_barco_b", x, base, PX * 0.95, 21, 0.5, 0.42) }); break;
      case "p": J.pedras.push({ x, y: base, l: 50, a: 38, sp: por("o_pedra_rio", x, base + 22, PX, 12) }); break;
      case "t": J.pedras.push({ x, y: base, l: 88, a: 18, tronco: true, sp: por("o_tronco_rio", x, base + 14, PX, 12) }); break;
      case "r": J.rampas.push({ x, sp: por("o_rampa", x, base + 12, PX, 12) }); break;
      case "Z": J.tocas.push({ x, aberta: J.pegas.has("z" + i), i, sp: por("o_toca" + (J.pegas.has("z" + i) ? 1 : 0), x, base + 10, PX, 8), seta: por("seta", x, base - 96, 0.8, 13).setFlipY(true).setVisible(false) }); break;
      case "Y": J.saida = x; por("o_bueiro", x, base + 9, PX, 8); break;
      case "y": J.escada = x; por("o_escada", x, base + 4, 1.28, 9); por("brilho", x, 40, 4, 8, 0.5, 0.5).setBlendMode("ADD").setTint(0xfff0c0).setAlpha(0.7); break;
      case "Q": {
        const u = J.mapa.buracos.find((q) => x > q.x1 && x < q.x2), b = { tipo: "Q", x: u.x1 + 95, x1: u.x1 + 95, x2: u.x2 - 95, y: c.y + 6, y0: c.y + 6, l: 166, dx: 0, dy: 0, t: 0, cai: 0, solto: 9, partes: [] };
        b.x0 = b.x; b.partes.push([por("o_bondinho_g", 0, 0, PX, 11, 0.5, 0.35), 0]); this.cabo(u, b.y); J.barras.push(b); break;
      }
      case "S": this.inimigo("sapo", x, base, atras); break;
      case "E": this.inimigo("burocrata", x, base, atras); break;
      case "M": this.inimigo("cartazista", x, base, atras); break;
      case "P": this.inimigo("panfleteiro", x, base, atras); break;
      case "d": this.inimigo("drone", x, c.y + 20, atras); break;
      case "W": if (!atras) J.motos.push({ gatilho: x, estado: "espera", t: 0, x: 0 }); break;
      case "T": J.molas.push({ x, y: base, l: 92, topo: base - 66, t: 0, sp: por("o_trampolim", x, base, PX * 0.95, 12),
        luz: por("brilho", x, base - 42, 1.3, 10, 0.5, 0.5).setBlendMode("ADD").setTint(0xffe070), seta: por("seta", x, base - 84, 0.8, 13) }); break;
      case "O": J.caindo.push({ x, y: c.y + 30, y0: c.y + 30, vy: 0, estado: "preso", t: 0, sp: por("o_" + fase.cai, x, c.y + 30, PX * 1.05, 16, 0.5, 0.6) }); break;
      case "=": case "x": case "<": case "^": {
        const l = c.letra === "=" ? c.tam * TAM : c.letra === "x" ? 62 : 118, cx = c.letra === "=" ? c.x + l / 2 : x;
        const b = { tipo: c.letra, x: cx, x0: cx, y: c.y + 6, y0: c.y + 6, l, dx: 0, dy: 0, t: c.x * 0.01, cai: 0, partes: [] };
        if (fase.bondinho && c.letra === "<") {              // no Pão de Açúcar a plataforma que vai e vem é um bondinho
          b.partes.push([por("o_bondinho", 0, 0, PX, 11, 0.5, 0.35), 0]); const u = J.mapa.buracos.find((q) => x > q.x1 && x < q.x2) || { x1: x - 200, x2: x + 200 }; this.cabo(u, b.y); J.barras.push(b); break;
        }
        const ch = "o_barra_" + (c.letra === "x" ? "pedra" : fase.barra), w = S.textures.get(ch).getSourceImage().width * PX;
        if (l > w) { const n = Math.ceil(l / w); for (let q = 0; q < n; q++) { const s = por(ch, 0, 0, PX, 11, 0, 0.12); s.setDisplaySize(l / n, 34 * PX); b.partes.push([s, (l / n) * q - l / 2]); } }
        else { const s = por(ch, 0, 0, PX, 11, 0, 0.12); if (fase.barra === "madeira" && c.letra !== "x") { const n = Math.max(1, Math.round(l / (42 * PX))); s.setCrop(0, 0, n * 42 + 3, 34).setScale(l / (n * 42), PX); } else s.setDisplaySize(l, 34 * PX); b.partes.push([s, -l / 2]); }
        if (c.letra === "=") {                               // pés da plataforma, para ela não parecer solta no ar (não tem pé em cima de buraco)
          const n = l > 230 ? 3 : l < 70 ? 1 : 2, cor = { madeira: 0x9a5c30, concreto: 0x98a0b4, tronco: 0x8a5228, pedra: 0x5c648c }[fase.barra];
          for (let q = 0; q < n; q++) {
            const px = n === 1 ? cx : cx - l / 2 + 16 + ((l - 32) / (n - 1)) * q; if (!this.temChao(px - 10, px + 10) || !this.temChao(px, px)) continue;
            por("pilar", px, CHAO - 4, 1, 5).setDisplaySize(11, CHAO - 4 - b.y - 6).setTint(cor); por("sombra", px, CHAO - 4, 0.3, 4, 0.5, 0.5);
          }
        }
        J.barras.push(b);
      }
    }
  },
  noRio(x) { const r = J.mapa.rio; return !!r && x > r.x1 && x < r.x2; },
  cabo(u, y) {                                               // cabo de aço entre dois postes
    const chave = u.x1 + "," + y; J.cabos = J.cabos || new Set(); if (J.cabos.has(chave)) return; J.cabos.add(chave);
    por("ponto", u.x1 - 14, y - 27, 1, 5, 0, 0.5).setDisplaySize(u.x2 - u.x1 + 28, 4).setTint(0x2a2438);
    for (const x of [u.x1 - 18, u.x2 + 18]) por("pilar", x, CHAO - 4, 1, 5).setDisplaySize(14, CHAO - y + 30).setTint(0xc85048);
  },
  inimigo(tipo, x, y, fora, extra = {}) {
    if (fora) return null;
    const T = TIPOS[tipo], e = { tipo, x, y, y0: y, x0: x, l: T.l, a: T.a, vx: 0, vy: 0, dir: -1, vida: T.vida, estado: "anda", t: sorteio(0, 1), anim: sorteio(0, 4), pisca: 0, esticar: 0, giro: 0, ...extra };
    e.sp = tipo === "drone" ? por("o_drone0", x, y, PX * 1.05, 20, 0.5, 0.75) : T.arte ? por("b_" + tipo + 0, x, y, PX, 20) : S.add.image(x, y, "g_" + T.folha, 0).setScale(PG).setOrigin(0.5, 1).setDepth(20);
    e.sombra = por("sombra", x, y, 0.6, 9, 0.5, 0.5);
    const P = PLACAS[tipo]; if (P) this.escrever(e, P, P.frases[J.nPlaca = ((J.nPlaca || 0) + 1) % P.frases.length]);
    J.inimigos.push(e); return e;
  },
  escrever(e, P, frase) { e.escrita = S.add.text(e.x, e.y, frase, { fontFamily: "Jersey, sans-serif", fontSize: 44, color: P.cor, align: "center", lineSpacing: -9 }).setOrigin(0.5).setDepth(e === J.chefe ? 22 : 20).setScale(0); },

  // ===================== ENFEITES: textos, poeira, faíscas =====================
  texto(x, y, t, cor = "#ffffff", tam = 24) {
    const s = S.add.text(x, y, t, { fontFamily: "Jersey, sans-serif", fontSize: tam * 2, color: cor, stroke: "#1a1022", strokeThickness: 10 }).setOrigin(0.5).setScale(0.5).setDepth(50);
    J.textos.push({ s, vy: -60, t: 0.9, dura: 0.9 });
  },
  falar(dono, t, tempo = 1.5) {
    if (dono.balao) dono.balao.c.destroy();
    const tx = S.add.text(0, 0, t, { fontFamily: "Jersey, sans-serif", fontSize: 38, color: "#15101f" }).setOrigin(0.5).setScale(0.5), w = tx.width / 2 + 26, h = tx.height / 2 + 12;
    const g = S.add.graphics();
    g.fillStyle(0x15101f).fillRoundedRect(-w / 2 - 3, -h / 2 - 3, w + 6, h + 6, 9).fillTriangle(-11, h / 2, 11, h / 2, 0, h / 2 + 16);
    g.fillStyle(0xffffff).fillRoundedRect(-w / 2, -h / 2, w, h, 7).fillTriangle(-7, h / 2 - 1, 7, h / 2 - 1, 0, h / 2 + 10);
    dono.balao = { c: S.add.container(dono.x, 0, [g, tx]).setDepth(49), t: tempo, dura: tempo, w };
  },
  voar(chave, x, y, o = {}) {
    if (J.efeitos.length > 160) return;
    const s = S.add.image(x, y, chave).setDepth(o.prof ?? 35).setScale(o.esc ?? 0.5).setTint(o.cor ?? 0xffffff);
    if (o.quadro !== undefined) s.setFrame(o.quadro); if (o.soma) s.setBlendMode("ADD");
    J.efeitos.push({ s, vx: 0, vy: 0, g: 0, giro: 0, t: 0.5, cresce: 0, esc: o.esc ?? 0.5, ...o, dura: o.t ?? 0.5 });
  },
  poeira(x, y, n = 4, cor = 0xfff0d8) { for (let i = 0; i < n; i++) this.voar("poeira", x + sorteio(-14, 14), y - 5, { esc: sorteio(0.3, 0.6), vx: sorteio(-70, 70), vy: sorteio(-50, -10), t: sorteio(0.3, 0.5), cresce: 0.7, cor, prof: 19 }); },
  faiscas(x, y, n = 8, cor = 0xffe27a, v = 260) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28; this.voar("ponto", x, y, { esc: sorteio(0.4, 1), vx: Math.cos(a) * v * sorteio(0.4, 1), vy: Math.sin(a) * v * sorteio(0.4, 1) - 80, g: 700, giro: 9, t: sorteio(0.3, 0.6), cor }); } },
  impacto(x, y, cor = 0xfff0a8, esc = 0.7) { this.voar("impacto", x, y, { esc, t: 0.16, cresce: 3, cor, prof: 36, soma: true }); this.voar("brilho", x, y, { esc: esc * 1.2, t: 0.2, cor, soma: true, prof: 36 }); },
  tremer(q) { J.treme = Math.max(J.treme, q); },

  // ===================== CONTAS DO MUNDO =====================
  temChao(x1, x2) { for (const b of J.mapa.buracos) if (x1 > b.x1 && x2 < b.x2) return false; return true; },
  // move quem anda no chão: bate nas caixas dos lados, pousa no chão, nas caixas e nas plataformas
  mover(o, dt, atravessa = false) {
    const m = o.l / 2;
    o.x += o.vx * dt; o.bateuLado = 0;
    for (const k of J.caixas) if (Math.abs(k.x - o.x) < 90 && o.y > k.y - k.a + 4 && o.y - o.a < k.y - 2 && Math.abs(k.x - o.x) < m + 24) {
      const lado = o.x < k.x ? -1 : 1; o.x = k.x + lado * (m + 24); o.bateuLado = -lado;
    }
    const antes = o.y; o.y += o.vy * dt; o.chao = false; o.sobre = null;
    if (o.vy >= 0) {
      if (antes <= CHAO + 1 && o.y >= CHAO && this.temChao(o.x - m + 6, o.x + m - 6)) { o.y = CHAO; o.chao = true; }
      for (const k of J.caixas) { const t = k.y - k.a; if (Math.abs(k.x - o.x) < m + 22 && antes <= t + 4 && o.y >= t) { o.y = t; o.chao = true; o.sobre = k; } }
      if (!atravessa) for (const b of J.barras) if (b.cai < 1 && Math.abs(b.x - o.x) < b.l / 2 + m - 6 && antes <= b.y + 5 + Math.max(0, b.dy) && o.y >= b.y - Math.max(0, -b.dy)) { o.y = b.y; o.chao = true; o.sobre = b; }
      if (o.chao) o.vy = 0;
    } else for (const k of J.caixas) if (Math.abs(k.x - o.x) < m + 20 && antes - o.a >= k.y - 2 && o.y - o.a < k.y) { o.y = k.y + o.a; o.vy = 0; o.cabeca = k; }
  },

  passo(dt) {
    J.t = (J.t || 0) + dt; Controles.passar(dt);
    if (J.para > 0) { J.para -= dt; return; }         // "congela" um instante quando acerta: dá peso ao golpe
    if (!J.fim) J.tempo += dt;
    this.passoBarras(dt); this.passoJogador(dt); if (!J) return; this.passoRio(dt); if (!J) return; this.passoCaramelo(dt); if (!J) return;
    this.passoInimigos(dt); this.passoCoisas(dt); this.passoTiros(dt); this.passoChefe(dt); if (!J) return;
    this.passoVan(dt); if (J) this.passoCaju(dt);
  },

  passoBarras(dt) {
    for (const b of J.barras) {
      const x = b.x, y = b.y; b.t += dt;
      if (b.tipo === "<") b.x = b.x0 + Math.sin(b.t * 1.25 * Math.sqrt(J.fase.dif)) * 66;
      if (b.tipo === "Q") {                                  // o bondinho leva quem está em cima e volta sozinho para buscar
        b.solto = J.j.sobre === b ? 0 : b.solto + dt; b.x = !b.solto ? Math.min(b.x2, b.x + 210 * dt) : b.solto > 2.4 ? Math.max(b.x1, b.x - 330 * dt) : b.x;
      }
      if (b.tipo === "^") b.y = b.y0 + Math.sin(b.t * 1.35 * Math.sqrt(J.fase.dif)) * 62;
      if (b.tipo === "x") {
        if (b.pisou && b.cai < 1) { b.cai += dt / 0.55; if (b.cai >= 1) { b.vy = 0; Som.tocar("caixa"); } }
        if (b.cai >= 1) { b.vy += 1500 * dt; b.y += b.vy * dt; b.some = (b.some || 0) + dt; if (b.some > 2.6) { b.cai = 0; b.pisou = false; b.some = 0; b.y = b.y0; } }
      }
      b.dx = b.x - x; b.dy = b.tipo === "^" ? b.y - y : 0;
    }
  },

  // ===================== JOGADOR =====================
  passoJogador(dt) {
    const j = J.j, C = Controles, s = C.seguro, livre = !J.fim;
    for (const k of ["inv", "soco", "cheio", "turbo", "helice", "caldo", "doce", "empurra"]) j[k] = Math.max(0, j[k] - dt);
    if (j.poder === "turbo" && !j.turbo) j.poder = null; if (j.poder === "helice" && !j.helice) j.poder = null;
    const anda = livre && !j.empurra ? (s.dir ? 1 : 0) - (s.esq ? 1 : 0) : 0;
    j.baixo = livre && s.baixo && j.chao;
    j.a = j.montado ? (j.baixo ? 74 : 108) : j.baixo ? 48 : 82; j.l = j.montado ? 46 : 30;
    const vel = j.turbo ? JOGADOR.velTurbo : (j.montado ? JOGADOR.velMontado : JOGADOR.vel) * (j.caldo ? JOGADOR.velCaldo : 1);
    const alvo = J.barco ? (s.dir ? BARCO.rapido : s.esq ? BARCO.devagar : BARCO.vel) : j.baixo ? 0 : anda * vel;
    if (!j.empurra) j.vx += limitar(alvo - j.vx, -(j.chao ? 2600 : 1900) * dt, (j.chao ? 2600 : 1900) * dt);
    if (J.barco) j.dir = 1; else if (anda && !(j.lingua) && !j.soco) j.dir = anda;
    // pulo: vale um instante depois de sair da beirada e fica mais alto se segurar o botão
    j.chaoTempo = j.chao ? 0.09 : j.chaoTempo - dt;
    if (livre && C.apertos.pulo > 0) {
      if (s.baixo && j.sobre && J.barras.includes(j.sobre)) { C.usar("pulo"); j.y += 8; j.chao = false; j.chaoTempo = 0; j.desce = 0.18; }
      else if (j.chaoTempo > 0) { C.usar("pulo"); j.vy = -(j.montado ? JOGADOR.puloMontado : JOGADOR.pulo); j.chaoTempo = 0; j.noAr = 0; j.esticar = 1; Som.tocar(j.montado ? "puloCaju" : "pulo"); this.poeira(j.x, j.y, 3); }
      else if (j.helice > 0 && j.noAr < 3) { C.usar("pulo"); j.vy = -690; j.noAr++; j.esticar = 1; Som.tocar("puloCaju"); this.faiscas(j.x, j.y, 8, 0xbfe8ff, 200); }
    }
    j.desce = Math.max(0, (j.desce || 0) - dt);
    j.vy = Math.min(j.vy + JOGADOR.gravidade * (j.vy < 0 && !s.pulo && !j.impulso ? 2.1 : 1) * dt, 1000); if (j.vy >= 0) j.impulso = false;
    if (j.sobre && j.sobre.dx !== undefined) { j.x += j.sobre.dx; j.y += j.sobre.dy; }
    const noChao = j.chao, caindo = j.vy; j.cabeca = null;
    if (J.pulando) return;
    if (j.flutua) j.vy = Math.min(j.vy, 110);
    this.mover(j, dt, j.desce > 0); if (j.flutua && j.chao) { j.flutua = false; this.voar("o_sombrinha", j.x, j.y - 100, { esc: 0.9, vx: -160, vy: -380, g: 500, giro: -5, t: 0.9 }); }
    if (j.cabeca) this.quebrarCaixa(j.cabeca);
    if (j.chao && !noChao && caindo > 260) { j.esticar = -1; this.poeira(j.x, j.y, 4); if (j.montado && caindo > 700) this.tremer(2); }
    if (j.sobre?.tipo === "x") j.sobre.pisou = true;
    const R = J.mapa.rio, inicio = J.sala ? J.sala.x1 + 24 : J.chefe ? Math.max(J.mapa.arena + 20, J.arenaX + 20) : J.barco ? Math.max(R.x1, J.cam + 80) : R && j.x > R.x2 ? R.x2 + 2 : 20;
    j.x = limitar(j.x, inicio, J.sala ? J.sala.x2 - 24 : J.chefe && !J.van ? J.mapa.fim - 30 : J.mapa.fim - 10);
    if (j.chao && !j.sobre && !J.mapa.buracos.some((b) => j.x > b.x1 - 110 && j.x < b.x2 + 70)) j.seguro = j.x;
    if (j.y > ALTURA + 130) this.caiuNoBuraco();
    if (!J) return;
    // passos
    if (J.barco) { j.anim = 0; if (j.chao && Math.random() < dt * 26) this.voar("poeira", j.x - 62, CHAO + 4, { esc: 0.35, vx: -90, vy: -30, t: 0.4, cresce: 0.8, prof: 32 }); } else if (j.chao && Math.abs(j.vx) > 40) { j.anim += Math.abs(j.vx) * dt; j.passoT -= Math.abs(j.vx) * dt; if (j.passoT < 0) { j.passoT = j.montado ? 85 : 100; this.poeira(j.x - j.dir * 14, j.y, j.turbo || j.caldo ? 3 : 1); } } else if (j.chao) j.anim = 0;
    if (j.caldo && !j.turbo && Math.abs(j.vx) > 200 && Math.random() < dt * 26) this.voar(j.sp.texture.key, j.x, j.y, { esc: PX, t: 0.18, cor: 0xb8e04a, prof: 28, origem: j.sp });
    if (j.turbo && Math.random() < dt * 40) this.voar(j.sp.texture.key, j.x, j.y, { esc: PX, t: 0.22, cor: 0xff9a3c, prof: 28, origem: j.sp });
    if (livre) {
      if (C.usar("ataque")) { if (j.montado) { if (!j.lingua) { for (const k of [...J.caixas]) if ((k.x - j.x) * j.dir > 0 && Math.abs(k.x - j.x) < 100 && k.y > j.y - j.a + 10 && k.y - k.a < j.y - 4) this.quebrarCaixa(k); j.lingua = { t: 0, vai: true, comp: 0, preso: null }; Som.tocar("lingua"); } } else if (!j.soco) { j.soco = JOGADOR.soco; j.bateu.clear(); Som.tocar("soco"); if (j.chao) j.vx += j.dir * 60; } }
      if (C.usar("poder")) this.usarPoder(j);
      for (const id in ITENS_LOJA) if (C.usar(id)) this.usarItem(id);
      if (C.usar("caramelo")) this.chamarCaramelo();
    }
    if (j.soco > 0.06 && j.soco < 0.24) this.golpe(j);
    if (j.lingua) this.passoLingua(j, dt);
    // encostou em inimigo: pisar em cima derruba; de lado leva dano
    const eu = caixaDe(j, 4);
    for (const e of J.inimigos) {
      if (e.estado === "voa" || e.preso || e.tipo === "patriota") continue;
      const c = caixaDe(e, 7); if (!bate(eu, c)) continue;
      if (j.vy > 60 && j.y - j.vy * dt * 2 < c.y1 + 26 && (j.montado || e.tipo !== "cartazista")) {
        j.vy = Controles.seguro.pulo ? -720 : -480; j.impulso = true; j.esticar = 1; j.noAr = 0; this.ferir(e, j.montado ? 2 : 1, j.dir, "pisão");
      } else if (j.turbo) this.ferir(e, 9, j.dir, "turbo");
      else this.dano(e.x);
      break;
    }
  },
  golpe(j) {
    const p = { x1: j.dir > 0 ? j.x : j.x - JOGADOR.alcanceSoco - 12, x2: j.dir > 0 ? j.x + JOGADOR.alcanceSoco + 12 : j.x, y1: j.y - j.a + 8, y2: j.y - 8 };
    for (const e of J.inimigos) if (!j.bateu.has(e) && e.tipo !== "patriota" && bate(p, caixaDe(e))) { j.bateu.add(e); this.ferir(e, 1, j.dir, "soco"); }
    for (const k of [...J.caixas]) if (bate(p, caixaDe(k, 4))) this.quebrarCaixa(k);
    for (const o of J.pedras) if (o.tronco && !o.fora && bate(p, caixaDe(o))) this.quebrarTronco(o);
    for (const t of J.tiros) if (t.mau && t.tipo === "papel" && bate(p, caixaDe(t))) { t.morto = true; this.faiscas(t.x, t.y, 4, 0xffffff); }
    for (const o of J.ovos) if (!o.racha && bate(p, caixaDe(o))) o.racha = 0.01;
    if (J.chefe && !j.bateu.has(J.chefe) && bate(p, caixaDe(J.chefe))) { j.bateu.add(J.chefe); this.ferirChefe(1, j.dir); }
  },
  passoLingua(j, dt) {
    const L = j.lingua; L.t += dt;
    if (L.vai) { L.comp = JOGADOR.alcanceLingua * Math.sin(Math.min(1, L.t / JOGADOR.lingua) * 1.57); if (L.t >= JOGADOR.lingua) { L.vai = false; L.t = 0; L.max = L.comp; } }
    else { L.comp = (L.max ?? L.comp) * (1 - L.t / JOGADOR.lingua); if (L.comp <= 4) { if (L.preso) this.engolir(j, L.preso); j.lingua = null; return; } }
    const p = this.pontaLingua(j), c = { x1: p.x - 24, x2: p.x + 24, y1: p.y - 24, y2: p.y + 26 };
    if (L.preso) { L.preso.x = p.x; L.preso.y = p.y + (L.preso.a || 30) / 2; return; }
    for (const m of J.moedas) if (Math.abs(m.x - p.x) < 34 && Math.abs(m.y - p.y) < 40) m.pega = true;
    for (const i of J.itens) if (Math.abs(i.x - p.x) < 40 && Math.abs(i.y - 20 - p.y) < 50) { i.x = j.x; i.y = j.y - 20; }
    if (!L.vai) return;
    const pegar = (o) => { L.preso = o; o.preso = true; L.vai = false; L.t = 0; L.max = L.comp; this.impacto(p.x, p.y); Som.tocar("acerto"); J.para = 0.05; };
    for (const e of J.inimigos) if (e.estado !== "voa" && e.tipo !== "patriota" && bate(c, caixaDe(e))) return pegar(e);
    for (const t of J.tiros) if (t.mau && bate(c, caixaDe(t))) { t.preso = true; t.l = t.a = 24; return pegar(t); }
    for (const o of J.caindo) if (o.estado === "cai" && Math.abs(o.x - p.x) < 34 && Math.abs(o.y - p.y) < 40) { o.a = 20; return pegar(o); }
    for (const k of J.caixas) if (bate(c, caixaDe(k, 4))) { this.quebrarCaixa(k); L.vai = false; L.t = 0; L.max = L.comp; return; }
    if (J.chefe && bate(c, caixaDe(J.chefe))) { this.ferirChefe(1, j.dir); L.vai = false; L.t = 0; L.max = L.comp; }
  },
  bocaCaju(j) { return { x: j.x + 56 * j.dir, y: j.y - (j.baixo ? 58 : 75) }; },
  pontaLingua(j) { const b = this.bocaCaju(j), c = j.lingua.comp; return { x: b.x + c * 0.99 * j.dir, y: b.y + c * 0.1 }; },
  engolir(j, o) {
    Som.tocar("engolir"); j.cheio = 0.45; j.esticar = -1;
    if (o.mau !== undefined) { o.morto = true; J.pontos += 5; return; }
    if (o.estado === "cai" && !o.tipo) { o.estado = "fora"; o.sp.setVisible(false); J.pontos += 5; return; }
    this.tirarInimigo(o); J.pontos += PONTOS[o.tipo]; this.texto(j.x, j.y - 130, o.tipo === "sapo" ? "ENGOLIU SAPO!" : "NHAC!", "#b8ff6a", 24);
    const p = PODER_DO[o.tipo]; j.poder = p; j.turbo = p === "turbo" ? 5 : 0; j.helice = p === "helice" ? 12 : 0; j.fogo = p === "fogo" ? 3 : 0; j.escudo = p === "escudo"; if (j.escudo) { j.escudoT = 0; this.impacto(j.x, j.y - 60, 0x9fe8ff, 1.4); this.faiscas(j.x, j.y - 60, 16, 0x9fe8ff, 380); }
    setTimeout(() => J && J.j === j && this.texto(j.x, j.y - 165, NOME_PODER[p], "#ffd84a", 26), 260);
    Telas.placar();
  },
  usarPoder(j) {
    if (j.montado && j.fogo > 0) {
      const b = this.bocaCaju(j); j.fogo--; if (!j.fogo) j.poder = null; j.cuspe = 0.25; Som.tocar("fogo");
      this.tiro({ tipo: "fogo", x: b.x + 14 * j.dir, y: b.y + 12, l: 40, a: 28, vx: 560 * j.dir, vy: 40, forca: 2 }); this.faiscas(b.x, b.y, 8, 0xffa040);
    } else if (j.municao > 0) {
      j.municao--; Som.tocar("laser"); const y = j.y - (j.baixo ? 24 : j.montado ? 78 : 44);
      this.tiro({ tipo: "laser", x: j.x + 34 * j.dir, y, l: 44, a: 8, vx: 900 * j.dir, vy: 0, forca: 1 }); this.voar("brilho", j.x + 30 * j.dir, y, { esc: 0.5, t: 0.12, cor: 0x6fe8ff, soma: true });
    } else if (j.montado) this.texto(j.x, j.y - 150, "Engula um sapo!", "#ffffff", 18);
    Telas.placar();
  },
  dano(deX, sempre = false) {
    const j = J.j; if ((j.inv > 0 || j.turbo > 0 || j.doce > 0) && !sempre || J.fim) return;
    const lado = j.x < deX ? -1 : 1; j.lingua = this.soltarPreso(j);
    this.tremer(7); J.para = 0.07; this.impacto(j.x, j.y - j.a / 2, 0xff8a7a, 0.9);
    if (j.escudo) { j.escudo = false; j.poder = null; j.inv = 1.2; this.texto(j.x, j.y - 140, "ESCUDO QUEBROU", "#9fe8ff", 28); Som.tocar("caixa"); this.quebrarEscudo(j); Telas.placar(); return; }
    j.inv = JOGADOR.invencivel; j.vx = lado * 230; j.vy = -330; j.empurra = 0.28; Som.tocar("dano");
    if (j.montado) { j.montado = false; j.poder = null; j.fogo = j.turbo = j.helice = 0; this.soltarCaju(j.x, j.y, true, -lado); this.texto(j.x, j.y - 130, "PEGUE O CAJU!", "#ffd84a"); }
    else { j.vidas--; if (j.vidas <= 0) return this.preso(); }
    Telas.placar();
  },
  quebrarEscudo(j) {                                        // a bolha estoura em cacos
    const y = j.y - 62; this.impacto(j.x, y, 0x9fe8ff, 1.6);
    for (let i = 0; i < 18; i++) { const a = (i / 18) * 6.28; this.voar("caco", j.x + Math.cos(a) * 62, y + Math.sin(a) * 62, { esc: sorteio(0.6, 1.1), vx: Math.cos(a) * sorteio(140, 330), vy: Math.sin(a) * sorteio(140, 330) - 120, g: 900, giro: sorteio(-12, 12), t: sorteio(0.6, 0.95), prof: 36 }); }
  },
  soltarPreso(j) { const p = j.lingua?.preso; if (p) { p.preso = false; if (p.tipo && p.mau === undefined && p.tipo !== "drone") { p.vy = 0; p.estado = "anda"; } } return null; },
  caiuNoBuraco() {
    const j = J.j; if (J.fim) return;
    if (Salvar.dados.itens.sombrinha > 0) return this.abrirSombrinha(j);
    if (j.montado) { j.montado = false; j.poder = null; j.fogo = j.turbo = j.helice = 0; j.escudo = false; j.lingua = this.soltarPreso(j); this.soltarCaju(j.seguro + 70, CHAO - 250, false); }
    j.vidas--; Som.tocar("dano"); this.tremer(6);
    if (j.vidas <= 0) return this.preso();
    j.x = j.seguro; j.y = CHAO - 200; j.vx = 0; j.vy = 0; j.inv = 2; j.empurra = 0.55; Telas.placar();
  },
  abrirSombrinha(j) {                                       // salva de uma queda: não perde vida nem o Caju, e a sombrinha é gasta
    Salvar.dados.itens.sombrinha--; Salvar.gravar(); j.lingua = this.soltarPreso(j);
    j.x = j.seguro; j.y = CHAO - 230; j.vx = 0; j.vy = 60; j.chao = false; j.flutua = true; j.inv = Math.max(j.inv, 2.6); j.empurra = 0.25;
    this.texto(j.x, j.y - 170, "SALVO PELO FREVO!", "#ffd84a", 28); this.faiscas(j.x, j.y - 90, 20, 0xff6a8a, 360); this.faiscas(j.x, j.y - 90, 14, 0x6ab8ff, 320); Som.tocar("montar"); Telas.placar();
  },
  preso() {
    const j = J.j; J.fim = "preso"; J.prisoes++; j.vidas = 0; j.vy = -620; j.vx = 0; J.pulando = false; Som.musica(null); Som.tocar("preso"); Telas.placar();
    setTimeout(() => { if (J && J.fim === "preso") { if (J.inf) this.fimInfinito(); else Telas.mostrarPreso(); } }, 900);
  },
  volta() { return { ponto: J.ponto, moedas: J.salvo?.moedas ?? 0, extra: J.salvo?.extra ?? 0, pontos: J.salvo?.pontos ?? 0, pegas: J.salvo?.pegas ?? [], prisoes: J.prisoes, par: J.par, tempo: J.tempo, comCaju: J.salvo?.comCaju, vidas: J.salvo?.vidas, municao: J.salvo?.municao ?? 0 }; },

  // ===================== CAJU SOLTO E OVOS =====================
  soltarCaju(x, y, assustado, dir = 1) {
    if (J.cajuSolto) J.cajuSolto.sp.destroy(), J.cajuSolto.sombra.destroy();
    const c = { x, y, l: 40, a: 90, vx: assustado ? 260 * dir : 0, vy: assustado ? -420 : 0, dir, foge: assustado ? 6.5 : 0, espera: assustado ? 0.7 : 0.25, anim: 0, t: 0 };
    c.sp = por("c_parado", x, y, PX, 26, 100 / 236, 184 / 190); c.sombra = por("sombra", x, y, 0.95, 9, 0.5, 0.5); J.cajuSolto = c;
  },
  passoCaju(dt) {
    const j = J.j;
    for (const o of J.ovos) {
      if (!o.racha && bate(caixaDe(j, -6), caixaDe(o))) { o.racha = 0.01; Som.tocar("caixa"); }
      if (o.racha) { o.racha += dt; if (o.racha > 0.7) { o.fora = true; o.sp.destroy(); o.sb.destroy(); Som.tocar("ovo"); this.faiscas(o.x, o.y - 30, 16, 0xffe8c0, 320); this.impacto(o.x, o.y - 30, 0xffffff, 1); if (!j.montado) this.soltarCaju(o.x, o.y, false); else { J.pontos += 50; this.moedinhas(o.x, o.y - 30, 6); } } }
    }
    J.ovos = J.ovos.filter((o) => !o.fora);
    const c = J.cajuSolto; if (!c) return;
    c.t += dt; c.espera -= dt; c.vy = Math.min(c.vy + 2000 * dt, 900);
    if (c.foge) {
      c.foge -= dt; c.anim += Math.abs(c.vx) * dt; c.vx = 250 * c.dir;
      const a = c.x + c.dir * 50; if (c.chao && !this.temChao(a - 5, a + 5)) c.dir *= -1; if (c.bateuLado) c.dir *= -1;
      if (Math.abs(c.x - J.cam - this.larg / 2) > this.larg / 2 - 60) c.dir = c.x < J.cam + this.larg / 2 ? 1 : -1;
    }
    this.mover(c, dt);
    if (c.y > ALTURA + 150 || c.foge < 0) { this.poeira(c.x, c.y - 30, 8); c.sp.destroy(); c.sombra.destroy(); J.cajuSolto = null; return; }
    if (c.espera <= 0 && !j.montado && !J.fim && bate(caixaDe(j), caixaDe(c))) {
      j.montado = true; j.x = c.x; j.y = Math.min(j.y, c.y); j.dir = c.dir; j.soco = 0; j.vy = -260; j.esticar = 1; j.inv = Math.max(j.inv, 0.4); c.sp.destroy(); c.sombra.destroy(); J.cajuSolto = null; Som.tocar("montar"); this.poeira(j.x, j.y, 6);
      if (!Salvar.dados.viuCaju) { Salvar.dados.viuCaju = true; Salvar.gravar(); Telas.dica("Você montou no Caju! O botão de ataque agora dá LINGUADA."); }
      Telas.placar();
    }
  },

  // ===================== INIMIGOS =====================
  passoInimigos(dt) {
    const j = J.j, dif = J.fase.dif;
    for (const e of J.inimigos) {
      const T = TIPOS[e.tipo], d = j.x - e.x, longe = Math.abs(d);
      if (e.estado === "voa") { e.vy += 1700 * dt; e.x += e.vx * dt; e.y += e.vy * dt; e.giro += e.vx * dt * 0.02; if (e.y > ALTURA + 200) e.fora = true; continue; }
      if (e.preso || longe > this.larg) continue;
      e.pisca = Math.max(0, e.pisca - dt); e.t += dt; e.esticar *= 1 - 6 * dt;
      if (e.tipo === "drone") {                       // voa, persegue de leve e solta papel quando passa por cima
        e.vx += limitar(limitar(d, -1, 1) * T.vel * dif - e.vx, -160 * dt, 160 * dt); if (longe < 520) e.x += e.vx * dt; e.x = limitar(e.x, e.x0 - 260, e.x0 + 260);
        e.y = e.y0 + Math.sin(J.t * 2.4 + e.x0) * 16; e.dir = d > 0 ? 1 : -1;
        if (e.t > T.recarga / dif && longe < 90) { e.t = 0; e.esticar = 0.6; this.tiro({ tipo: "papel", mau: true, x: e.x, y: e.y + 12, l: 24, a: 22, vx: e.vx * 0.5, vy: 60, g: 500 }); Som.tocar("soco"); }
        continue;
      }
      e.vy = Math.min(e.vy + 2100 * dt, 900);
      if (e.tipo === "patriota") { e.vx = T.vel * e.dir; e.anim += dt * 10; this.mover(e, dt); if (e.bateuLado) { e.vy = -560; } if (longe > this.larg * 0.9 || e.y > ALTURA + 100) e.fora = true; continue; }
      if (e.canoa) { e.vx = 0; if (e.estado === "anda") { e.dir = d > 0 ? 1 : -1; if (longe < 760) e.x -= 55 * dt; } }
      if (e.tipo === "rato" || e.tipo === "barata") { this.passoBicho(e, T, d, longe, dt); continue; }
      const mesmoAndar = Math.abs(j.y - e.y) < 110, perto = longe < 470 && mesmoAndar;
      if (perto && T.falas.length && !e.falou && J.proxFala < J.t && e.estado === "anda") {   // cada um fala quando o jogador chega perto
        e.falou = true; J.proxFala = J.t + 0.9; this.falar(e, T.falas[J.nFala = ((J.nFala ?? -1) + 1) % T.falas.length], 2.2);
      }
      if (e.estado === "anda") {
        e.vx = e.canoa ? 0 : T.vel * dif * e.dir; e.anim += dt * (5 + T.vel * 0.035) * dif;
        if (e.tipo === "sapo" && !e.canoa && e.chao && Math.sin(e.anim * 0.8) > 0.98) { e.vy = -330; e.esticar = 0.7; }
        const f = e.x + e.dir * (e.l / 2 + 8);
        const beira = e.chao && (e.sobre ? f < e.sobre.x - e.sobre.l / 2 || f > e.sobre.x + e.sobre.l / 2 : !this.temChao(f - 2, f + 2));
        if (!e.canoa && (beira || e.bateuLado || Math.abs(e.x - e.x0) > 170 && (e.x - e.x0) * e.dir > 0)) { e.dir *= -1; e.x += e.dir * 2; e.virou = 0.12; }
        if (e.t > T.recarga / dif && perto && e.chao && longe > 50) { e.estado = "prepara"; e.t = 0; e.dir = d > 0 ? 1 : -1; e.vx = 0; if (T.falas.length && J.proxFala < J.t) { J.proxFala = J.t + 1.6; this.falar(e, T.falas[Math.floor(Math.random() * T.falas.length)]); } }
      } else if (e.estado === "prepara") {            // avisa que vai atacar: dá tempo de reagir
        e.vx = 0; if (e.t > (T.investe ? 0.45 : 0.4)) { e.estado = "ataca"; e.t = 0; this.atacar(e, d); }
      } else if (e.estado === "ataca") {
        if (T.investe) { e.vx = 330 * dif * e.dir; e.anim += dt * 16; const f = e.x + e.dir * 34; if (e.chao && !e.sobre && !this.temChao(f - 2, f + 2) || e.sobre && (f < e.sobre.x - e.sobre.l / 2 || f > e.sobre.x + e.sobre.l / 2)) e.t = 9; if (Math.random() < dt * 14) this.poeira(e.x, e.y, 1); if (e.bateuLado) { this.poeira(e.x, e.y - 40, 4); e.t = 9; } }
        else e.vx = 0;
        if (e.t > (T.investe ? 0.75 : 0.45)) { e.estado = "anda"; e.t = 0; e.vx = 0; }
      }
      this.mover(e, dt); if (e.y > ALTURA + 120) e.fora = true;
    }
    for (const e of J.inimigos) if (e.fora) this.tirarInimigo(e, false);
    J.inimigos = J.inimigos.filter((e) => !e.morto);
  },
  // rato: corre atrás do jogador e dá pulinhos. barata: anda e, de repente, levanta voo na direção dele
  passoBicho(e, T, d, longe, dt) {
    const dif = J.fase.dif, viu = longe < 420, beira = e.chao && !e.sobre && !this.temChao(e.x + e.dir * 40 - 3, e.x + e.dir * 40 + 3);
    if (e.voando > 0) {
      e.voando -= dt; e.anim += dt * 22; const j = J.j, k = 1 - e.voando / 1.7; e.vx = 235 * dif * e.dir; e.vy = 0; e.x += e.vx * dt; e.y = e.yVoo - Math.sin(k * Math.PI) * 120 + Math.sin(k * 25) * 8;
      if (e.voando <= 0) { e.t = 0; e.vy = 0; e.chao = false; if (Math.abs(j.x - e.x) > 30) e.dir = j.x > e.x ? 1 : -1; } return;
    }
    if (viu && e.chao && longe > 40 && Math.random() < dt * 3) e.dir = d > 0 ? 1 : -1;
    if (beira || e.bateuLado || !viu && Math.abs(e.x - e.x0) > 150 && (e.x - e.x0) * e.dir > 0) { e.dir *= -1; e.x += e.dir * 3; }
    e.vx = T.vel * dif * e.dir * (viu && e.tipo === "rato" ? 1.75 : 1); e.anim += dt * (viu ? 14 : 8);
    if (e.t > T.recarga / dif && viu && e.chao && !beira) {
      e.t = sorteio(0, 0.5); e.dir = d > 0 ? 1 : -1; e.esticar = 0.8;
      if (e.tipo === "rato") e.vy = -430; else { e.voando = 1.7; e.yVoo = e.y; Som.tocar("lingua"); }
    }
    this.mover(e, dt); if (e.y > ALTURA + 120) e.fora = true;
  },
  atacar(e, d) {
    const dir = e.dir, dif = J.fase.dif, x = e.x + dir * 34; e.esticar = -0.6;
    if (e.tipo === "sapo") { this.tiro({ tipo: "esfera", mau: true, x, y: e.y - 40, l: 26, a: 26, vx: 270 * dif * dir, vy: 0 }); if (J.fase.dif >= 1.3) this.tiro({ tipo: "esfera", mau: true, x, y: e.y - 92, l: 26, a: 26, vx: 270 * dif * dir, vy: 0, espera: 0.45 }); Som.tocar("lingua"); }
    if (e.tipo === "burocrata") this.tiro({ tipo: "papel", mau: true, x, y: e.y - 70, l: 24, a: 22, vx: limitar(Math.abs(d) * 1.05, 160, 420) * dir, vy: -430, g: 1000 });
    if (e.tipo === "panfleteiro") for (const v of [-90, 0, 90]) this.tiro({ tipo: "papel", mau: true, x, y: e.y - 66, l: 24, a: 22, vx: 250 * dif * dir, vy: v, g: 60 });
    if (e.tipo !== "sapo") Som.tocar(e.tipo === "jacare" ? "pancada" : "soco");
  },
  ferir(e, forca, dir, jeito) {
    if (e.estado === "voa" || e.preso) return;
    e.vida -= forca; e.pisca = 0.2; J.para = 0.05; this.tremer(3); this.impacto(e.x - dir * 10, e.y - e.a * 0.55); this.faiscas(e.x, e.y - e.a * 0.55, 7); Som.tocar("acerto");
    if (e.vida > 0) { e.x += dir * 14; e.estado = "prepara"; e.t = 0; e.esticar = -1; e.dir = -dir; return; }
    J.pontos += PONTOS[e.tipo]; this.texto(e.x, e.y - e.a - 10, "+" + PONTOS[e.tipo], "#ffffff", 22);
    e.estado = "voa"; e.vx = dir * sorteio(190, 300); e.vy = jeito === "pisão" ? -200 : -560; if (Math.random() < 0.45) this.moedinhas(e.x, e.y - 40, 1);
    if (e.balao) { e.balao.c.destroy(); e.balao = null; } Telas.placar();
  },
  virarPatriota(e) {                                    // o laser faz burocrata e cartazista mudarem de lado
    J.pontos += PONTOS.patriota; this.texto(e.x, e.y - e.a - 10, "MUDOU DE LADO!", "#8dff8a", 22); this.impacto(e.x, e.y - 50, 0x9dff9a, 1.1); Som.tocar("item");
    this.inimigo("patriota", e.x, e.y, false, { dir: e.x > J.j.x ? 1 : -1 }); this.tirarInimigo(e);
  },
  tirarInimigo(e) { e.morto = true; e.sp.destroy(); e.canoa?.destroy(); e.escrita?.destroy(); e.sombra?.destroy(); e.balao?.c.destroy(); e.balao = null; J.inimigos = J.inimigos.filter((i) => i !== e); },

  // ===================== CAIXAS, MOEDAS, ITENS, COISAS QUE CAEM, MOTOS =====================
  quebrarCaixa(k) {
    if (k.fora) return; k.fora = true; J.pegas.add("k" + k.i); J.caixas = J.caixas.filter((o) => o !== k); k.sp.destroy(); Som.tocar("caixa"); this.tremer(2);
    for (let i = 0; i < 9; i++) this.voar("ponto", k.x + sorteio(-18, 18), k.y - sorteio(6, 42), { esc: sorteio(1, 2.6), vx: sorteio(-230, 230), vy: sorteio(-420, -80), g: 1300, giro: sorteio(-12, 12), t: 0.7, cor: [0xb06a34, 0x8a4c24, 0xd89a58][i % 3] });
    this.poeira(k.x, k.y - 10, 3);
    if (k.tem === "B") { if (Math.random() < 0.35) this.moedinhas(k.x, k.y - 20, 1); } else { const i = { tipo: { V: "vida", A: "pastel", G: "caldo", L: "laser" }[k.tem], x: k.x, y: k.y - 10, l: 34, a: 34, vx: 0, vy: -380, t: 0 }; i.sp = por("o_" + i.tipo, i.x, i.y, { pastel: 0.78, caldo: 0.72 }[i.tipo] || 0.52, 15); J.itens.push(i); }
  },
  puxar(o, alto, dt) {                                       // faz a moeda ou o item voar até o jogador
    const j = J.j; o.puxa = (o.puxa || 0) + dt;
    const dx = j.x - o.x, dy = j.y - alto - o.y, d = Math.hypot(dx, dy) || 1, v = Math.min(d, (300 + 500 * o.puxa) * dt); o.x += (dx / d) * v; o.y += (dy / d) * v;
  },
  sumiuNoBuraco(o) { return o.puxa || (o.y > CHAO - 30 && o.vy > 0 && !this.temChao(o.x - 11, o.x + 11)); },   // nada se perde no buraco: volta para o jogador
  consumir(id) {                                            // efeito do pastel e do caldo de cana
    const j = J.j, alto = j.y - (j.montado ? 160 : 130);
    if (id === "brigadeiro") { j.doce = JOGADOR.doce; this.texto(j.x, alto, "INVENCÍVEL!", "#ffb0d0", 30); this.faiscas(j.x, j.y - 60, 18, 0xffb0d0, 380); }
    else if (id === "caldo") { j.caldo = JOGADOR.caldo; this.texto(j.x, alto, "CALDO DE CANA!", "#d8f06a", 26); }
    else { const g = Math.min(2, 5 - j.vidas); j.vidas += g; this.texto(j.x, alto, `PASTEL! +${g} VIDA${g > 1 ? "S" : ""}`, "#ffd27a", 26); }
  },
  usarItem(id) {                                            // item comprado na loja: só gasta se for servir para alguma coisa
    const j = J.j, d = Salvar.dados; if (!d.itens[id]) return;
    if (id === "chinelo") {
      if (J.tiros.some((t) => t.tipo === "chinelo")) return; d.itens[id]--; Salvar.gravar(); Som.tocar("soco"); const y = j.y - (j.baixo ? 26 : j.montado ? 84 : 52);
      this.tiro({ tipo: "chinelo", x: j.x + 26 * j.dir, y, l: 50, a: 40, vx: 640 * j.dir, bateu: new Set() }); return Telas.placar();
    }
    const nao = id === "sombrinha" ? "ABRE SOZINHA SE VOCÊ CAIR" : id === "brigadeiro" ? j.doce > 0 && "JÁ ESTÁ INVENCÍVEL" : id === "pastel" ? j.vidas >= 5 && "VIDAS CHEIAS" : j.caldo > 0 && "JÁ ESTÁ CORRENDO";
    if (nao) return this.texto(j.x, j.y - (j.montado ? 160 : 130), nao, "#ffffff", 22);
    d.itens[id]--; Salvar.gravar(); this.consumir(id); Som.tocar("item"); this.impacto(j.x, j.y - 50, 0xffffff, 0.6); Telas.placar();
  },
  todasAsMoedas() {                                         // pegou todas as moedas da fase: ganha uma vida
    const j = J.j, cheio = j.vidas >= 5; if (cheio) J.pontos += 500; else j.vidas++;
    this.texto(j.x, j.y - 175, "TODAS AS MOEDAS!", "#ffd84a", 30); this.texto(j.x, j.y - 140, cheio ? "+500 PONTOS" : "+1 VIDA!", "#ff8a9a", 28);
    this.faiscas(j.x, j.y - 60, 24, 0xffe27a, 420); Som.tocar("item");
  },
  moedinhas(x, y, n) { for (let i = 0; i < n; i++) J.moedas.push({ i: -1, solta: true, x, y, vx: sorteio(-120, 120), vy: sorteio(-420, -260), t: 0, sp: por("o_moeda0", x, y, 0.8, 14, 0.5, 0.5) }); },
  passoCoisas(dt) {
    const j = J.j, eu = caixaDe(j);
    for (const m of J.moedas) {
      if (m.solta && ((J.venceu && m.t > 1) || this.sumiuNoBuraco(m))) {   // as moedas do chefe também voam até o jogador
        m.t += dt; this.puxar(m, 45, dt);
      } else if (m.solta) { m.t += dt; m.vy += 1300 * dt; m.x += m.vx * dt; m.y += m.vy * dt; if (m.y > CHAO - 18 && m.vy > 0 && this.temChao(m.x - 4, m.x + 4)) { m.y = CHAO - 18; m.vy *= -0.5; m.vx *= 0.6; } if (m.t > 7 || m.y > 800) { m.sp.destroy(); m.fora = true; continue; } if (m.t < 0.3) continue; }
      if (m.pega || (m.x > eu.x1 - 20 && m.x < eu.x2 + 20 && m.y > eu.y1 - 18 && m.y < eu.y2 + 16)) {
        m.fora = true; m.sp.destroy(); if (m.i >= 0) { J.pegas.add("m" + m.i); if (!m.porao) { J.moedasPegas++; if (J.moedasPegas === J.totalMoedas) this.todasAsMoedas(); } } J.extra = (J.extra || 0) + (m.i < 0 || m.porao ? 1 : 0); J.pontos += PONTOS.moeda; Som.tocar("moeda"); this.voar("brilho", m.x, m.y, { esc: 0.45, t: 0.25, cor: 0xffe27a, soma: true, cresce: 1.5 });
        J.total100 = (J.total100 || 0) + 1; if (J.total100 % 40 === 0 && j.vidas < 5) { j.vidas++; this.texto(j.x, j.y - 140, "+1 VIDA!", "#ff8a9a", 26); Som.tocar("item"); }
        Telas.placar();
      }
    }
    J.moedas = J.moedas.filter((m) => !m.fora);
    for (const i of J.itens) {
      i.t += dt; if (this.sumiuNoBuraco(i)) this.puxar(i, 25, dt); else { i.vy = Math.min(i.vy + 1300 * dt, 700); this.mover(i, dt); }
      if (i.t > 0.3 && bate(eu, caixaDe(i))) {
        i.fora = true; i.sp.destroy(); Som.tocar("item"); this.impacto(i.x, i.y - 18, 0xffffff, 0.5);
        if (i.tipo === "laser") { j.municao += JOGADOR.tirosLaser; J.pontos += PONTOS.laser; this.texto(j.x, j.y - 130, "LASER!", "#7fe8ff", 26); }
        else if (i.tipo in ITENS_LOJA) { if (i.tipo === "pastel" && j.vidas >= 5) { J.pontos += 50; this.texto(j.x, j.y - 130, "PASTEL! +50", "#ffd27a", 26); } else this.consumir(i.tipo); }
        else if (j.vidas < 5) { j.vidas++; this.texto(j.x, j.y - 130, "+1 VIDA!", "#ff8a9a", 26); } else J.pontos += 50;
        Telas.placar();
      } else if (i.y > 800) { i.fora = true; i.sp.destroy(); }
    }
    J.itens = J.itens.filter((i) => !i.fora);
    for (const o of J.caindo) {                       // coco, vaso e pinha: balançam, caem e quebram
      if (o.preso) continue; o.t += dt;
      if (o.estado === "preso" && Math.abs(j.x + j.vx * 0.35 - o.x) < 70) { o.estado = "treme"; o.t = 0; }
      if (o.estado === "treme" && o.t > 0.38 / J.fase.dif + 0.08) o.estado = "cai";
      if (o.estado === "cai") {
        o.vy += 1500 * dt; o.y += o.vy * dt;
        if (Math.abs(o.x - j.x) < j.l / 2 + 13 && o.y > j.y - j.a - 6 && o.y < j.y + 6) { this.dano(o.x); if (!J || J.fim) return; o.estado = "fora"; }
        else if (o.y > CHAO - 8 && this.temChao(o.x - 4, o.x + 4) || o.y > 720) o.estado = "fora";
        if (o.estado === "fora") { o.t = 0; o.sp.setVisible(false); if (o.y < 700) { this.faiscas(o.x, o.y, 9, { coco: 0x8cc850, vaso: 0xd0784a, pinha: 0xb07840, bola: 0xffffff, pedra: 0x9aa0c0 }[J.fase.cai], 240); this.poeira(o.x, o.y, 3); Som.tocar("caixa"); } }
      }
      if (o.estado === "fora" && o.t > 3.2 && Math.abs(o.x - j.x) > 260) { o.estado = "preso"; o.vy = 0; o.y = o.y0; o.sp.setVisible(true); }
    }
    for (const m of J.molas) {
      m.t = Math.max(0, m.t - dt);
      if (j.vy > 0 && Math.abs(j.x - m.x) < m.l / 2 + 8 && j.y >= m.topo && j.y < m.topo + 34) { j.y = m.topo; j.vy = -1130; j.impulso = true; j.noAr = 0; j.esticar = 1; m.t = 0.2; Som.tocar("mola"); this.poeira(m.x, m.topo, 4); }
    }
    for (const b of J.bandeiras) if (!b.ok && !J.sala && j.x > b.x - 10 && !J.fim) {
      b.ok = true; J.ponto = { x: b.x }; J.salvo = { moedas: J.moedasPegas, extra: J.extra, pontos: J.pontos, pegas: [...J.pegas], comCaju: j.montado || !!J.cajuSolto, municao: j.municao };
      Som.tocar("bandeira"); this.texto(b.x + 20, b.y - 150, "LUGAR SALVO!", "#8dff8a", 24); this.faiscas(b.x + 20, b.y - 100, 14, 0x8dff8a);
      if (j.vidas < JOGADOR.vidas) { j.vidas++; this.texto(b.x + 20, b.y - 185, "+1 CORAÇÃO", "#ff9a9a", 22); Telas.placar(); }
      J.salvo.vidas = j.vidas;
    }
    for (const m of J.motos) {
      m.t += dt;
      if (m.estado === "espera" && !J.sala && j.x > m.gatilho) { m.estado = "aviso"; m.t = 0; Som.tocar("buzina"); m.aviso = S.add.text(0, 0, "!", { fontFamily: "Jersey, sans-serif", fontSize: 110, color: "#ff4a3c", stroke: "#fff", strokeThickness: 14 }).setOrigin(0.5).setScale(0.8).setScrollFactor(0).setDepth(51); }
      if (m.estado === "aviso") { if (m.t > 0.8 && !m.buzinou) { m.buzinou = true; Som.tocar("buzina"); } m.aviso.setPosition(this.larg - 46, CHAO - 130 + Math.sin(m.t * 20) * 5).setVisible(m.t % 0.24 < 0.17); if (m.t > AVISO_MOTO) { m.aviso.destroy(); m.estado = "vem"; m.x = J.cam + this.larg + 120; m.y = CHAO; m.sp = por("o_moto", m.x, m.y, PX * 0.86, 24).setFlipX(true); m.sb = por("sombra", m.x, m.y, 1.2, 9, 0.5, 0.5); } }
      if (m.estado === "vem") {
        m.x -= 560 * Math.sqrt(J.fase.dif) * dt; if (Math.random() < dt * 26) this.poeira(m.x + 60, CHAO, 1, 0xc8c0d0);
        for (const k of [...J.caixas]) if (Math.abs(k.x - m.x) < 70 && k.y > CHAO - 60) this.quebrarCaixa(k);
        for (const e of [...J.inimigos]) if (e.tipo !== "drone" && e.estado !== "voa" && !e.preso && Math.abs(e.x - m.x) < 56 && e.y > CHAO - 60) this.ferir(e, 9, -1, "moto");
        if (bate(caixaDe(j, 5), { x1: m.x - 56, x2: m.x + 56, y1: CHAO - 88, y2: CHAO })) { this.dano(m.x); if (!J || J.fim) return; }
        if (m.x < J.cam - 200) { m.estado = "foi"; m.sp.destroy(); m.sb.destroy(); }
      }
    }
  },

  // ===================== TIROS =====================
  tiro(t) {
    t = { vx: 0, vy: 0, g: 0, t: 0, mau: false, espera: 0, ...t };
    const ch = { esfera: "o_esfera", papel: "o_papel0", fogo: "o_fogo0", laser: "ponto", chinelo: "o_chinelo", palavra: null, coisa: "o_" + (t.arte || "pedra") }[t.tipo];
    if (t.tipo === "palavra") {
      const tx = S.add.text(0, 0, t.texto, { fontFamily: "Jersey, sans-serif", fontSize: 48, color: "#2a1020" }).setOrigin(0.5).setScale(0.5), w = tx.width / 2 + 22, g = S.add.graphics();
      g.fillStyle(0x1a1022).fillRoundedRect(-w / 2 - 3, -19, w + 6, 38, 8).fillStyle(0xffd84a).fillRoundedRect(-w / 2, -16, w, 32, 6).fillStyle(0xfff3b0).fillRoundedRect(-w / 2 + 3, -14, w - 6, 8, 4);
      t.sp = S.add.container(t.x, t.y, [g, tx]).setDepth(34); t.l = w - 6; t.a = 28;
    } else { t.sp = S.add.image(t.x, t.y, ch).setDepth(34); if (t.tipo === "laser") t.sp.setTint(0x9ff4ff).setDisplaySize(t.l, 6); else t.sp.setScale(t.tipo === "esfera" ? 0.55 : PX * (t.tipo === "fogo" ? 1.1 : 0.95)); }
    if (t.tipo === "esfera" || t.tipo === "fogo" || t.tipo === "laser") t.brilho = por("brilho", t.x, t.y, t.tipo === "laser" ? 0.7 : 0.6, 33, 0.5, 0.5).setBlendMode("ADD").setAlpha(0.6).setTint({ esfera: 0xffd060, fogo: 0xff8030, laser: 0x40d0ff }[t.tipo]);
    J.tiros.push(t); return t;
  },
  passoChinelo(t, dt) {                                     // bumerangue: vai, para no ar e volta para a mão, batendo nos dois caminhos
    const j = J.j, antes = t.volta; t.t += dt;
    if (!t.volta) { t.vx -= Math.sign(t.vx) * 900 * dt; if (Math.abs(t.vx) < 90 || t.t > 0.75) { t.volta = true; t.t = 0; t.bateu.clear(); } }
    if (t.volta) { const dx = j.x - t.x, dy = j.y - j.a * 0.55 - t.y, d = Math.hypot(dx, dy) || 1, v = 260 + 900 * t.t; t.vx = (dx / d) * v; t.vy = (dy / d) * v; if (antes && d < 34 || t.t > 3) { t.morto = true; Som.tocar("moeda"); this.faiscas(t.x, t.y, 5, 0x9fd0ff, 160); return; } }
    t.x += t.vx * dt; t.y += t.vy * dt; const c = { x1: t.x - t.l / 2, x2: t.x + t.l / 2, y1: t.y - t.a / 2, y2: t.y + t.a / 2 }, lado = Math.sign(t.vx) || 1;
    for (const e of [...J.inimigos]) if (!t.bateu.has(e) && e.estado !== "voa" && !e.preso && e.tipo !== "patriota" && bate(c, caixaDe(e))) { t.bateu.add(e); this.ferir(e, 1, lado, "chinelo"); }
    for (const k of [...J.caixas]) if (bate(c, caixaDe(k))) this.quebrarCaixa(k);
    for (const o of J.pedras) if (o.tronco && !o.fora && bate(c, caixaDe(o))) this.quebrarTronco(o);
    if (J.chefe && !t.bateu.has(J.chefe) && bate(c, caixaDe(J.chefe))) { t.bateu.add(J.chefe); this.ferirChefe(1, lado); }
  },
  passoTiros(dt) {
    const j = J.j, eu = caixaDe(j, 5);
    for (const t of J.tiros) {
      if (t.preso || t.morto) continue; if (t.tipo === "chinelo") { this.passoChinelo(t, dt); continue; } if (t.espera > 0) { t.espera -= dt; continue; }
      t.t += dt; t.vy += t.g * dt; t.x += t.vx * dt; t.y += t.vy * dt;
      // x,y do tiro é o meio dele
      const c = { x1: t.x - t.l / 2, x2: t.x + t.l / 2, y1: t.y - t.a / 2, y2: t.y + t.a / 2 };
      if (t.x < J.cam - 260 || t.x > J.cam + this.larg + 260 || t.y > 760) t.morto = true;
      if (t.tipo === "fogo") { if (c.y2 > CHAO && this.temChao(t.x - 4, t.x + 4)) { t.y = CHAO - t.a / 2; t.vy = -260; } t.vy += 900 * dt; }
      else if (t.g && c.y2 > CHAO && this.temChao(t.x - 4, t.x + 4)) { t.morto = true; this.poeira(t.x, CHAO, 2); if (t.tipo === "coisa") { this.faiscas(t.x, CHAO - 8, 7, 0xd8d0e8); Som.tocar("caixa"); } }
      if (t.morto) continue;
      if (t.mau) {
        if (bate(eu, c)) { t.morto = true; this.dano(t.x - t.vx); if (!J || J.fim) return; continue; }
        if (t.tipo !== "coisa") for (const k of J.caixas) if (bate(c, caixaDe(k))) { t.morto = true; this.faiscas(t.x, t.y, 4); }
      } else {
        for (const e of [...J.inimigos]) if (e.estado !== "voa" && !e.preso && e.tipo !== "patriota" && bate(c, caixaDe(e))) { t.morto = true; if (t.tipo === "laser" && (e.tipo === "burocrata" || e.tipo === "cartazista")) this.virarPatriota(e); else this.ferir(e, t.forca, Math.sign(t.vx), t.tipo); break; }
        if (!t.morto) for (const k of [...J.caixas]) if (bate(c, caixaDe(k))) { t.morto = true; this.quebrarCaixa(k); break; }
        if (!t.morto && J.chefe && bate(c, caixaDe(J.chefe))) { t.morto = true; this.ferirChefe(t.forca, Math.sign(t.vx)); if (!J) return; }
      }
    }
    for (const t of J.tiros) if (t.morto) { t.sp.destroy(); t.brilho?.destroy(); }
    J.tiros = J.tiros.filter((t) => !t.morto);
  },

  // ===================== CHEFES =====================
  passoChefe(dt) {
    const j = J.j, D = J.fase.chefe;
    if (!D) { if (!J.venceu && !J.sala && j.x > J.mapa.arena) { J.venceu = true; J.tVitoria = 0.5; J.arenaX = J.mapa.arena; } }   // modo infinito: trecho sem chefe
    else if (!J.chefe && !J.van && !J.venceu && !J.sala && j.x > J.mapa.arena + 90) {
      J.arenaX = Math.max(J.mapa.arena, J.mapa.fim - this.larg - 60);
      const c = J.chefe = { ...D, x: J.mapa.fim - 150, y: -40, vx: 0, vy: 0, dir: -1, estado: "entra", t: 0, qual: 0, inv: 0, esticar: 0, anim: 0, chao: false };
      c.vida = c.vidaMax = Math.max(4, Math.round(D.vida * (1 - CHEFE.ajuda * Math.min(3, J.prisoes)))); c.sp = S.add.image(c.x, c.y, "g_" + D.folha, 0).setOrigin(0.5, 1).setDepth(22); c.esc = D.altura / { sapo_toga: 100, panfleteiro: 112, burocrata: 108, cartazista: 142, quati: 143 }[D.folha] * PG || PG; c.sombra = por("sombra", 0, 0, 1.5, 9, 0.5, 0.5); if (D.placa) this.escrever(c, PLACAS[D.placa], D.frase);
      Som.musica("chefe", J.fase.tom); Som.tocar("chefe"); Telas.placar(); Telas.dica(D.nome, 2.2);
    }
    // ondas do pulo do chefe e avisos no chão
    for (const o of J.ondas) {
      o.t += dt; if (o.tipo === "onda") { o.x += o.vx * dt; if (Math.random() < dt * 50) this.voar("poeira", o.x, CHAO - 10, { esc: 0.7, vy: -90, t: 0.3, cor: 0xffe0a0, cresce: 1 }); if (Math.abs(j.x - o.x) < 26 && j.y > CHAO - 34) { this.dano(o.x); if (!J || J.fim) return; } if (o.t > 1.7) o.fora = true; }
      else if (o.t > o.dura) { o.fora = true; this.tiro({ tipo: "coisa", arte: o.arte, mau: true, x: o.x, y: -30, l: 28, a: 28, vy: 500, g: 900 }); }
      if (o.fora) o.sp.destroy();
    }
    J.ondas = J.ondas.filter((o) => !o.fora);
    const c = J.chefe; if (!c) return;
    const d = j.x - c.x, bravo = c.vida <= c.vidaMax / 2, ritmo = CHEFE.ritmo * (bravo ? CHEFE.bravo : 1) * Math.sqrt(J.fase.dif), a1 = J.arenaX + 80, a2 = J.mapa.fim - 80;
    c.t += dt; c.inv = Math.max(0, c.inv - dt); c.esticar *= 1 - 6 * dt; c.vy += 2100 * dt;
    const voando = !c.chao; c.x = limitar(c.x + c.vx * dt, a1, a2); c.y += c.vy * dt; if (c.y >= CHAO) { c.y = CHAO; c.vy = 0; c.chao = true; } else c.chao = false;
    if (c.estado === "cai") { c.vx = 0; return this.fimDoChefe(c, dt); }
    if (voando && c.chao) { this.tremer(12); this.poeira(c.x, CHAO, 12); Som.tocar("pancada"); c.esticar = -1.3; c.vx = 0; if (c.estado === "entra") { if (J.par.jogou) { c.estado = "anda"; c.t = 0; return this.depoisDoPar(); } Telas.parOuImpar(); } if (c.estado === "salto") { for (const v of [-1, 1]) J.ondas.push({ tipo: "onda", x: c.x + v * 50, vx: v * 340 * ritmo, t: 0, sp: por("brilho", 0, 0, 0.8, 21, 0.5, 0.5).setTint(0xffc860).setBlendMode("ADD") }); } c.estado = "anda"; c.t = 0; }
    if (c.tonto > 0) { c.tonto -= dt; if (Math.random() < dt * 9) this.voar("ponto", c.x + Math.cos(c.t * 7) * 46, c.y - c.a - 14 + Math.sin(c.t * 7) * 9, { esc: 1.3, t: 0.6, cor: 0xffe27a, soma: true }); }
    const dirigir = () => { c.dir = d > 0 ? 1 : -1; };
    if (c.estado === "anda") {
      dirigir(); c.vx = Math.abs(d) > 220 ? 70 * ritmo * c.dir : -30 * c.dir; c.anim += dt * 7;
      if (c.t > 1.15 / ritmo) { c.ataque = D.ataques[c.qual++ % D.ataques.length]; c.estado = "prepara"; c.t = 0; c.vx = 0; this.falar(c, D.falas[c.qual % D.falas.length], 1.3); }
    } else if (c.estado === "prepara") {
      dirigir(); if (c.t > 0.55 / ritmo + 0.1) { c.estado = c.ataque === "salto" ? "salto" : "ataca"; c.t = 0; c.feito = 0; if (c.ataque === "salto") { c.vy = -1000; c.chao = false; c.vx = limitar(d / 0.95, -640, 640); c.esticar = 1.2; Som.tocar("mola"); } }
    } else if (c.estado === "ataca") {
      const vez = (n, cada) => { while (c.feito < n && c.t > c.feito * cada) { c.feito++; return true; } return false; };
      if (c.ataque === "tiro") {                       // palavras: a baixa se pula, a alta se abaixa
        const n = bravo ? 3 : 2; if (vez(n, 0.65 / ritmo)) { c.esticar = -0.7; Som.tocar("lingua"); this.tiro({ tipo: "palavra", texto: D.tiro, mau: true, x: c.x + c.dir * 70, y: CHAO - (c.feito % 2 ? 26 : 86), vx: 380 * ritmo * c.dir, vy: 0 }); } if (c.feito >= n && c.t > n * 0.65 / ritmo) this.descansar(c);
      } else if (c.ataque === "leque") {
        const n = bravo ? 2 : 1; if (vez(n, 0.8)) { c.esticar = -0.7; Som.tocar("soco"); for (let i = 0; i < 6; i++) this.tiro({ tipo: "papel", mau: true, x: c.x + c.dir * 50, y: c.y - 110, l: 26, a: 24, vx: c.dir * (120 + i * 92 + c.feito * 30), vy: -520 + i * 25, g: 900 }); } if (c.feito >= n && c.t > n * 0.8) this.descansar(c);
      } else if (c.ataque === "chuva") {               // a sombra no chão mostra onde vai cair
        const n = bravo ? 9 : 6; if (vez(n, 0.2)) { const x = c.feito % 3 === 1 ? j.x : sorteio(a1, a2); J.ondas.push({ tipo: "aviso", x, t: 0, dura: 0.75, arte: D.cai || "pedra", sp: por("sombra", x, CHAO, 0.6, 10, 0.5, 0.5) }); this.tremer(2); } if (c.feito >= n && c.t > n * 0.2 + 0.8) this.descansar(c);
      } else if (c.ataque === "investida") {
        c.vx = 620 * ritmo * c.dir; c.anim += dt * 18; if (Math.random() < dt * 30) this.poeira(c.x, CHAO, 1); if (c.x <= a1 + 2 && c.dir < 0 || c.x >= a2 - 2 && c.dir > 0) { this.tremer(9); Som.tocar("pancada"); this.descansar(c, CHEFE.descanso + 0.5); } else if (c.t > 1.6) this.descansar(c);
      }
    } else if (c.estado === "cansado") { c.vx = 0; if (c.t > (c.pausa || 0.9) / ritmo) { c.estado = "anda"; c.t = 0; } }
    // encostar no chefe machuca; pisar na cabeça dele tira vida
    if (!J.fim && bate(caixaDe(j, 5), caixaDe(c, 12))) {
      if (j.vy > 80 && j.y < c.y - c.a + 50) { j.vy = -760; j.impulso = true; j.vx = -c.dir * -200; j.noAr = 0; this.ferirChefe(2, j.dir); } else if (c.estado !== "cansado") this.dano(c.x);
    }
  },
  descansar(c, pausa = CHEFE.descanso) { c.estado = "cansado"; c.t = 0; c.pausa = pausa; c.vx = 0; },
  ferirChefe(forca, dir) {
    const c = J.chefe; if (!c || c.inv > 0 || c.estado === "cai" || c.estado === "entra") return;
    c.vida = Math.max(0, c.vida - forca); c.inv = 0.32; c.pisca = 0.18; c.esticar = -0.8; J.para = 0.06; this.tremer(5); this.impacto(c.x - dir * 24, c.y - c.a * 0.6, 0xfff0a8, 1); this.faiscas(c.x, c.y - c.a * 0.6, 10); Som.tocar("acerto"); Telas.placar();
    if (!c.deuVida && c.vida > 0 && c.vida <= c.vidaMax / 2) {   // na metade da luta cai um coração
      c.deuVida = true; const i = { tipo: "vida", x: (J.arenaX + J.mapa.fim) / 2, y: 120, l: 34, a: 34, vx: 0, vy: 0, t: 0 }; i.sp = por("o_vida", i.x, i.y, 0.52, 15); J.itens.push(i);
    }
    if (c.vida <= 0) { c.estado = "cai"; c.t = 0; c.vy = -520; c.chao = false; J.ondas.forEach((o) => o.sp.destroy()); J.ondas = []; J.tiros.forEach((t) => { if (t.mau) t.morto = true; }); J.para = 0.25; this.tremer(16); Som.musica(null); c.balao?.c.destroy(); c.balao = null; }
  },
  fimDoChefe(c, dt) {
    c.boom = (c.boom || 0) - dt; if (c.boom <= 0 && c.t < 1.5) { c.boom = 0.16; this.impacto(c.x + sorteio(-60, 60), c.y - sorteio(20, 150), 0xffd070, 1.1); Som.tocar("caixa"); this.tremer(5); }
    if (c.t > 1.6) { this.moedinhas(c.x, c.y - 60, 15); this.faiscas(c.x, c.y - 80, 30, 0xffe27a, 480); const p = PONTOS.chefe * (J.inf ? 1 : J.numero + 1); J.pontos += p; this.texto(c.x, c.y - 170, "+" + p, "#ffd84a", 36); c.sp.destroy(); c.escrita?.destroy(); c.sombra.destroy(); c.balao?.c.destroy(); J.chefe = null; J.venceu = true; J.tVitoria = 0; Som.tocar("vitoria"); Telas.placar(); }
  },
  chamarVan() {
    J.van = { x: J.mapa.fim + 220, y: CHAO, estado: "chega", t: 0, sp: por("o_van", 0, 0, PX * 1.12, 23).setFlipX(true), sb: por("sombra", 0, 0, 2.3, 9, 0.5, 0.5) }; Som.tocar("buzina"); Telas.dica("Corra para a van!", 2);
  },
  passoVan(dt) {
    const v = J.van, j = J.j;
    if (!v) {                                                // a van só chega depois que as moedas do chefe foram pegas
      if (J.venceu && !J.fim) { J.tVitoria += dt; if (J.tVitoria > 0.8 && !J.moedas.some((m) => m.solta) || J.tVitoria > 6) this.chamarVan(); }
      return;
    }
    v.t += dt;
    if (v.estado === "chega") { const alvo = J.mapa.fim - 200; v.x += (alvo - v.x) * Math.min(1, 2.4 * dt); if (Math.random() < dt * 14 && v.x > alvo + 14) this.poeira(v.x + 100, CHAO, 1, 0xd8d0d8); if (j.x > v.x - 100 && v.x < alvo + 60) { v.estado = "entrou"; v.t = 0; J.fim = "van"; j.vx = 0; Som.tocar("montar"); this.poeira(j.x, j.y, 8); } }
    else if (v.t > 0.7) { v.estado = "sai"; v.sp.setFlipX(false); v.vx = (v.vx || 0) + 900 * dt; v.x += v.vx * dt; if (Math.random() < dt * 30) this.poeira(v.x - 110, CHAO, 1, 0xd8d0d8); if (v.t > 2.1 && !J.acabou) { J.acabou = true; this.vencer(); } }
  },
  vencer() {
    if (J.inf) return this.proximoTrecho();
    const d = Salvar.dados, n = J.numero, ganhou = J.moedasPegas + (J.extra || 0);
    const est = [true, J.moedasPegas >= J.totalMoedas * 0.7, J.prisoes === 0], q = est.filter(Boolean).length;
    d.moedas += ganhou; d.fases = Math.max(d.fases, Math.min(FASES.length, n + 2)); d.estrelas[n] = Math.max(d.estrelas[n] || 0, q);
    const recorde = J.pontos > (d.recordes[n] || 0); if (recorde) d.recordes[n] = J.pontos; Salvar.gravar(); this.jogando = false; Som.musica(null); Som.tocar("vitoria");
    Telas.mostrarVitoria({ n, ganhou, est, pontos: J.pontos, recorde, tempo: J.tempo, pegas: J.moedasPegas, total: J.totalMoedas });
  },

  // ===================== MODO INFINITO =====================
  // o mapa se monta sozinho, trecho por trecho: cada van leva a um lugar sorteado, mais difícil que o anterior
  metros() { return Math.max(0, Math.round(((J.sala ? J.sala.de : J.j.x) - 110) / TAM)); },
  proximoTrecho() {
    const j = J.j, a = J.inf; this.jogando = false;
    Telas.infinito({ n: a.n + 1, metros: a.metros + J.mapa.colunas, pontos: J.pontos, moedas: a.moedas + J.moedasPegas + (J.extra || 0), fundo: J.fase.fundo, volta: { pontos: J.pontos, vidas: j.vidas, municao: j.municao, comCaju: j.montado || !!J.cajuSolto } });
  },
  fimInfinito() {
    const a = J.inf, d = Salvar.dados, r = { metros: a.metros + this.metros(), moedas: a.moedas + J.moedasPegas + (J.extra || 0), pontos: J.pontos, trechos: a.n };
    r.recorde = r.metros > (d.infinito || 0); if (r.recorde) d.infinito = r.metros; d.moedas += r.moedas; Salvar.gravar(); this.jogando = false; Telas.mostrarFimInfinito(r);
  },

  // ===================== RIO: BARCO, PEDRAS E TRONCOS =====================
  passoRio(dt) {
    const r = J.mapa.rio, j = J.j; if (!r || J.sala || J.fim) return;
    if (!J.barco && j.x > r.x1 && j.x < r.x2) { J.barco = true; j.vy = Math.min(j.vy, -260); Som.tocar("montar"); if (!J.viuBarco) { J.viuBarco = true; Telas.dica("Pule as pedras! Direita acelera, esquerda freia", 3); } }
    if (J.barco && j.x >= r.x2) { J.barco = false; j.vy = -430; j.vx = 200; j.sp.setVisible(true); Som.tocar("mola"); Telas.dica("Terra firme!", 1.6); }
    if (!J.barco) return;
    if (j.chao && !J.agua0) this.respingo(j.x, 9); J.agua0 = j.chao;
    for (const k of [...J.caixas]) if (k.x > j.x && k.x - j.x < 74 && k.y > j.y - 40 && k.y - k.a < j.y) this.quebrarCaixa(k);
    const casco = { x1: j.x - 40, x2: j.x + 44, y1: j.y - 16, y2: j.y };
    for (const o of J.pedras) {
      if (o.fora) continue; if (o.tronco && o.x - j.x < this.larg && o.x > J.cam - 200) o.x -= 70 * dt;
      if (bate(casco, caixaDe(o))) { if (o.tronco) this.quebrarTronco(o); this.dano(o.x); if (!J || J.fim) return; }
    }
    for (const o of J.rampas) if (j.chao && Math.abs(j.x - o.x) < 34) { j.vy = -1130; j.impulso = true; j.chao = false; j.esticar = 1; Som.tocar("mola"); this.respingo(j.x, 14); }
  },
  respingo(x, n) { for (let i = 0; i < n; i++) this.voar("ponto", x + sorteio(-60, 60), CHAO + 2, { esc: sorteio(0.6, 1.3), vx: sorteio(-160, 160), vy: sorteio(-330, -120), g: 1000, t: 0.55, cor: [0xffffff, 0xbfeaff, 0x6fc4f4][i % 3], prof: 34 }); },
  quebrarTronco(o) { o.fora = true; o.sp.destroy(); Som.tocar("caixa"); this.respingo(o.x, 8); J.pontos += 5; for (let i = 0; i < 8; i++) this.voar("ponto", o.x + sorteio(-40, 40), o.y - 10, { esc: sorteio(1, 2.4), vx: sorteio(-200, 240), vy: sorteio(-420, -150), g: 1200, giro: 9, t: 0.7, cor: [0x9a5c30, 0x6e3c1c, 0xd8a068][i % 3] }); },

  // ===================== CARAMELO, O CACHORRO =====================
  chamarCaramelo() {
    const j = J.j; if (J.cao) return; const avisa = (t) => this.texto(j.x, j.y - (j.montado ? 160 : 130), t, "#ffffff", 22);
    if (J.barco) return avisa("AQUI NÃO DÁ PÉ!"); if (J.osso > 0) return avisa(`CARAMELO DESCANSA: ${Math.ceil(J.osso)}s`);
    J.osso = CARAMELO.recarga; Som.tocar("latido");
    this.voar("o_osso", j.x + 20 * j.dir, j.y - 70, { esc: PX, vx: 620 * j.dir, vy: -330, g: 900, giro: 14 * j.dir, t: 0.8, prof: 34 });
    J.cao = { x: j.dir > 0 ? J.cam - 70 : J.cam + this.larg + 70, y: CHAO, dir: j.dir, pulo: null, anim: 0, bateu: new Set(), sp: por("o_caramelo0", -999, CHAO, PX, 25), sb: por("sombra", -999, CHAO, 0.6, 9, 0.5, 0.5) }; Telas.placar();
  },
  passoCaramelo(dt) {
    const j = J.j, antes = Math.ceil(J.osso); J.osso = Math.max(0, J.osso - dt); if (Math.ceil(J.osso) !== antes) Telas.osso();
    for (const o of J.tocas) {
      const d = Math.abs(j.x - o.x);
      if (!J.sala && !J.fim && d < 300 && !o.avisou && !o.aberta) { o.avisou = true; Telas.dica(document.body.classList.contains("com-toque") ? "Terra mexida! Jogue o osso para o caramelo cavar" : "Terra mexida! Aperte C: o caramelo cava aqui", 3.5); }
      if (o.aberta && !J.sala && !J.fim && d < 52 && j.chao && Controles.seguro.baixo) return this.entrarPorao(o);
    }
    if (J.sala && !J.fim && Math.abs(j.x - J.escada) < 34) return this.sairPorao();
    const c = J.cao; if (!c) return;
    if (c.cava > 0) {                                        // cavando: voa terra para todo lado
      c.cava -= dt; c.anim += dt; if (Math.random() < dt * 60) this.voar("ponto", c.x + 24 * c.dir, CHAO - 4, { esc: sorteio(0.8, 1.9), vx: -c.dir * sorteio(40, 330), vy: sorteio(-460, -160), g: 1100, giro: 8, t: 0.7, cor: [0x8a4a28, 0xaa6a3c, 0x5c2e18][Math.floor(Math.random() * 3)] });
      if (c.cava <= 0) { const o = c.toca; o.aberta = true; J.pegas.add("z" + o.i); o.sp.setTexture("o_toca1"); this.tremer(6); this.poeira(o.x, CHAO, 10, 0xc89a6c); Som.tocar("ovo"); this.texto(o.x, CHAO - 150, "PASSAGEM SECRETA!", "#ffd84a", 30); Telas.dica("Fique em cima do buraco e aperte para baixo", 3.5); }
      return;
    }
    const ini = c.x; c.x += CARAMELO.vel * c.dir * dt; c.anim += CARAMELO.vel * dt;
    if (!c.pulo) { const b = J.mapa.buracos.find((b) => c.dir > 0 ? b.x1 - c.x > 0 && b.x1 - c.x < 40 : c.x - b.x2 > 0 && c.x - b.x2 < 40); if (b) { const w = b.x2 - b.x1 + 80; c.pulo = { de: c.x, w, alto: Math.min(210, 50 + w * 0.3) }; } }
    if (c.pulo) { const k = Math.abs(c.x - c.pulo.de) / c.pulo.w; if (k >= 1) { c.pulo = null; c.y = CHAO; this.poeira(c.x, CHAO, 3); } else c.y = CHAO - Math.sin(k * Math.PI) * c.pulo.alto; }
    else if (Math.random() < dt * 22) this.poeira(c.x - 30 * c.dir, CHAO, 1);
    const eu = { x1: c.x - 46, x2: c.x + 46, y1: c.y - 130, y2: c.y };
    for (const e of [...J.inimigos]) if (e.estado !== "voa" && !e.preso && e.tipo !== "patriota" && bate(eu, caixaDe(e))) this.ferir(e, 9, c.dir, "cão");
    for (const k of [...J.caixas]) if (bate(eu, caixaDe(k, 4))) this.quebrarCaixa(k);
    for (const t of J.tiros) if (t.mau && t.tipo !== "coisa" && bate(eu, caixaDe(t))) t.morto = true;
    if (J.chefe && !c.bateu.has(J.chefe) && bate(eu, caixaDe(J.chefe))) { c.bateu.add(J.chefe); this.ferirChefe(CARAMELO.forcaChefe, c.dir); }
    const o = J.tocas.find((o) => !o.aberta && !J.sala && !c.pulo && (o.x - ini) * c.dir > 0 && (o.x - c.x) * c.dir <= 0); if (o) { c.x = o.x - 20 * c.dir; c.cava = 1.2; c.toca = o; c.y = CHAO; Som.tocar("latido"); }
    if (c.dir > 0 ? c.x > J.cam + this.larg + 90 : c.x < J.cam - 90) this.tirarCaramelo();
  },
  tirarCaramelo() { const c = J.cao; if (c) { c.sp.destroy(); c.sb.destroy(); J.cao = null; } },
  // ===================== EMBAIXO DA TERRA =====================
  pularPara(x, sala) {                                       // leva o jogador para longe com um clarão escuro
    const j = J.j; this.tirarCaramelo(); j.lingua = this.soltarPreso(j); for (const t of J.tiros) t.morto = true;
    J.sala = sala; j.x = j.seguro = x; j.vx = 0; j.sobre = null; j.inv = Math.max(j.inv, 1.2); if (J.cajuSolto) { J.cajuSolto.sp.destroy(); J.cajuSolto.sombra.destroy(); J.cajuSolto = null; }
    J.olha = 0; J.cam = sala ? sala.x1 : limitar(x - this.larg * 0.42, 0, J.mapa.fim - this.larg); S.cameras.main.fadeIn(420, 8, 5, 18); Som.tocar("engolir");
  },
  entrarPorao(o) {
    const p = J.mapa.porao, j = J.j; this.pularPara(p.x1 + 130, { ...p, de: o.x }); j.y = CHAO - 330; j.vy = 0; j.chao = false; j.baixo = false;
    Som.musica("fase", -7); Telas.dica("Embaixo da terra! Ache a escada", 2.6);
  },
  sairPorao() {
    const j = J.j, x = J.saida; this.pularPara(x, null); j.y = CHAO - 6; j.vy = -700; j.impulso = true; j.chao = false; j.dir = 1; J.pontos += 200; this.texto(x, CHAO - 220, "+200", "#ffd84a", 30); this.poeira(x, CHAO, 10);
    for (const m of J.motos) if (m.gatilho < x + 40 && m.estado === "espera") m.estado = "foi";
    Som.musica("fase", J.fase.tom); Telas.placar();
  },

  // ===================== ENFEITES DE CADA LUGAR =====================
  montarEnfeite() {
    const q = J.fase.enfeite, E = J.enfeite = { q }, r = J.mapa.rio;
    if (q === "bonde") E.sp = por("o_bonde", -900, 147, PX, 1);
    if (q === "bondinhos") {                                 // o cabo de verdade, entre o morro da Urca e o Pão de Açúcar
      E.carros = []; const W = 3840;
      for (let v = 0; v * W < J.mapa.fim; v++) for (const [a, b] of [[825, 642], [1330 + 908 - 765, 1330 + 908 - 582], [2600 + 765, 2600 + 582]]) {
        const x1 = v * W + a, x2 = v * W + b, y1 = 146, y2 = 52;
        const g = por("ponto", x1, y1, 1, 1, 0, 0.5).setDisplaySize(Math.hypot(x2 - x1, y2 - y1), 2).setTint(0x3a2c48).setRotation(Math.atan2(y2 - y1, x2 - x1));
        E.carros.push({ x1, x2, y1, y2, f: Math.random() * 6, g, sp: por("o_bondinho", x1, y1, 0.17, 1, 0.5, 0.05) });
      }
    }
    if (r) {
      E.a = S.add.tileSprite(0, 464, 100, 136, "agua").setOrigin(0, 0).setDepth(2); E.b = S.add.tileSprite(0, 545, 100, 88, "agua_frente").setOrigin(0, 0).setDepth(33);
      E.x1 = r.x1 - 170; E.x2 = r.x2 + 170; por("o_cais", r.x1 + 34, CHAO - 8, PX, 11, 1, 0); por("o_cais", r.x2 - 34, CHAO - 8, PX, 11, 0, 0);
      for (const [x, k] of [[E.x1, 1.1], [E.x1 - 40, 0.7], [E.x2, 1.1], [E.x2 + 40, 0.75]]) por("o_pedra_rio", x, 612, k, 34);
    }
  },
  desenharEnfeite(dt) {
    const E = J.enfeite, t = J.t || 0, cam = J.cam, L = this.larg; if (!E) return;
    if (E.q === "bonde") { E.x = (E.x ?? cam + L * 0.2) + 95 * dt; if (E.x < cam - 700 || E.x > cam + L + 700) E.x = cam - 200; E.sp.setPosition(E.x, 147 + Math.sin(t * 16) * 0.7).setVisible(!J.sala); }
    if (E.carros) for (const c of E.carros) { const k = (1 - Math.cos(t * 0.35 + c.f)) / 2; c.sp.setPosition(c.x1 + (c.x2 - c.x1) * k, c.y1 + (c.y2 - c.y1) * k); }
    if (E.q === "flashes" && !J.sala && Math.random() < dt * 9) this.voar("brilho", cam + Math.random() * L, Math.random() < 0.5 ? sorteio(155, 240) : sorteio(290, 380), { esc: 0.32, t: 0.16, soma: true, prof: 1 });
    if (E.a) {
      const x = Math.max(E.x1, cam - 20), w = Math.min(E.x2, cam + L + 20) - x; E.a.setVisible(w > 4); E.b.setVisible(w > 4);
      if (w > 4) { E.a.setPosition(x, 464).setSize(w, 136).setTilePosition(x + t * 26, 0); E.b.setPosition(x, 545 + Math.sin(t * 2.4) * 2).setSize(w, 88).setTilePosition(x + t * 85, 0); }
    }
    const j = J.j, noBarco = J.barco && J.fim !== "van"; j.canoa.setVisible(noBarco); if (noBarco) { j.sombra.setVisible(false); j.canoa.setPosition(j.x + 4, j.y + (j.chao ? Math.sin(t * 4) * 2 : 0)).setRotation(j.chao ? Math.sin(t * 3) * 0.03 : limitar(j.vy / 2600, -0.28, 0.28)); }
    for (const o of J.pedras) if (o.tronco && !o.fora) o.sp.setPosition(o.x, o.y + 14 + Math.sin(t * 3 + o.x * 0.01) * 2);
    for (const e of J.inimigos) if (e.canoa) { e.canoa.setPosition(e.estado === "voa" ? e.canoa.x : e.x, CHAO + 2 + Math.sin(t * 3 + e.x0) * 2).setFlipX(e.dir < 0); }
    for (const o of J.tocas) if (o.aberta) { const p = Math.abs(Math.sin(t * 5)); o.seta.setVisible(true).setY(CHAO - 88 - p * 12); }
    const c = J.cao; if (c) { c.sp.setTexture(c.cava > 0 ? "o_caramelo_cava" + (Math.floor(c.anim * 14) % 2) : "o_caramelo" + Math.floor(c.anim / 38) % 6).setPosition(c.x, c.y + 3).setFlipX(c.dir < 0); c.sb.setPosition(c.x, CHAO + 1).setVisible(!c.pulo); }
  },

  // ===================== DESENHAR =====================
  desenhar(dt) {
    if (!J) return; const j = J.j, L = this.larg, cam = S.cameras.main, m = J.mapa;
    // câmera: segue de leve e olha para a frente
    J.olha = (J.olha || 0) + ((j.dir * 70) - (J.olha || 0)) * Math.min(1, 1.6 * dt);
    let alvo = limitar(j.x - L * (J.barco ? 0.27 : 0.42) + J.olha, J.sala ? J.sala.x1 : 0, (J.sala ? J.sala.x2 : m.fim) - L); if (!J.sala && (J.chefe || J.venceu)) alvo = Math.max(alvo, J.arenaX ?? 0, m.fim - L - 60); if (J.van) alvo = m.fim - L;
    J.cam += (alvo - J.cam) * Math.min(1, dt ? 7 * dt : 1);
    J.treme = Math.max(0, J.treme - 34 * dt); const tx = sorteio(-J.treme, J.treme), ty = sorteio(-J.treme, J.treme) * 0.6;
    cam.setScroll(J.cam + tx, ty);
    for (const f of J.fundos) f.setVisible(f.x < J.cam + L + 40 && f.x + 961 > J.cam - 40);
    // jogador
    let ch, sp = j.sp; const andando = !J.barco && j.chao && Math.abs(j.vx) > 40, mont = j.montado;
    if (J.fim === "van") { sp.setVisible(false); j.sombra.setVisible(false); this.desenharEscudo(false, dt); }
    else {
      if (mont) {
        const q = Math.floor(j.anim / 24) % 8, aberta = j.lingua || (j.cuspe = Math.max(0, (j.cuspe || 0) - dt)) > 0, suf = aberta ? "b" : j.cheio > 0 ? "c" : "";
        ch = "c_m_" + (j.baixo && !aberta ? "agachar" : andando ? `andar${suf}${q}` : suf === "b" ? "boca" : suf === "c" ? "cheio" : !j.chao ? (j.vy < 0 ? "pular" : "cair") : Math.sin(J.t * 5) > 0 ? "parado" : "parado2");
        sp.setTexture(CajuCor.chave(ch)); sp.originY = 184 / 190; virar(sp, j.dir, 100 / 236);
      } else {
        if (J.fim === "preso") ch = "h_pular"; else if (j.soco > 0) ch = "h_soco" + (1 + Math.min(3, Math.floor((1 - j.soco / JOGADOR.soco) * 4))); else if (j.baixo) ch = "h_agachar"; else if (!j.chao) ch = "h_pular"; else if (andando) ch = "h_andar" + (1 + Math.floor(j.anim / 26) % 6); else ch = "h_parado";
        sp.setTexture(ch); const w = sp.width; sp.originY = 1; virar(sp, j.dir, j.soco > 0 ? 35 / w : 0.5);
      }
      j.esticar *= 1 - Math.min(1, 9 * dt); const resp = j.chao && !andando ? Math.sin(J.t * 4) * 0.012 : 0, e = j.esticar * 0.16 + resp;
      sp.setScale(PX * (1 - e), PX * (1 + e)).setPosition(j.x, j.y + 2).setRotation(J.fim === "preso" ? J.t * 6 : mont || !andando ? 0 : j.vx * 0.00016);
      if (sp.updateDisplayOrigin) sp.updateDisplayOrigin();
      sp.setAlpha(j.inv > 0 && !(j.doce > 0) && !J.fim && Math.floor(J.t * 14) % 2 ? 0.35 : 1); sp.setTint(j.doce > 0 ? [0xffffff, 0xff9ad0, 0xffe27a, 0x9affc0, 0x9ad0ff][Math.floor(J.t * (j.doce < 1.5 ? 6 : 14)) % 5] : j.turbo > 0 ? (Math.floor(J.t * 20) % 2 ? 0xffc080 : 0xffffff) : 0xffffff);
      this.sombraDe(j.sombra, j, mont ? 1.15 : 0.62); this.desenharEscudo(j.escudo, dt);
    }
    j.sombrinha.setVisible(j.flutua && !J.fim); if (j.flutua) j.sombrinha.setPosition(j.x + 14 * j.dir, j.y - (mont ? 92 : 44)).setRotation(Math.sin(J.t * 5) * 0.12);
    if (j.doce > 0 && Math.random() < dt * 24) this.voar("ponto", j.x + sorteio(-34, 34), j.y - sorteio(10, 110), { esc: sorteio(0.5, 1.1), vy: -60, t: 0.5, cor: [0xffb0d0, 0xffe27a, 0x9ad0ff][Math.floor(Math.random() * 3)], soma: true, giro: 5 });
    const G = j.lingua, vis = !!G && G.comp > 6 && mont; j.linguaM.setVisible(vis); j.linguaP.setVisible(vis);
    if (vis) { const b = this.bocaCaju(j), p = this.pontaLingua(j), a = Math.atan2(p.y - b.y, p.x - b.x), c = Math.hypot(p.x - b.x, p.y - b.y); j.linguaM.setPosition(b.x, b.y).setDisplaySize(c, 18 * PX * 1.1).setRotation(a); j.linguaP.setPosition(p.x, p.y).setRotation(a).setScale(PX * 1.15); }
    if (J.luz) J.luz.setPosition(j.x, j.y - 60);
    // caju solto e ovos
    const c = J.cajuSolto; if (c) { ch = c.foge ? (Math.floor(J.t * 8) % 5 ? "c_andar" + Math.floor(c.anim / 24) % 8 : "c_susto") : Math.sin(c.t * 5) > 0 ? "c_parado" : "c_parado2"; c.sp.setTexture(CajuCor.chave(ch)).setPosition(c.x, c.y + 2); c.sp.originY = 184 / 190; virar(c.sp, c.dir, 100 / 236); c.sp.setAlpha(c.foge && c.foge < 2 && Math.floor(J.t * 10) % 2 ? 0.4 : 1); this.sombraDe(c.sombra, c, 1.1); }
    for (const o of J.ovos) { o.sp.setTexture(o.racha > 0.25 ? "o_ovo_racha" : "o_ovo").setRotation(o.racha ? Math.sin(J.t * 45) * 0.12 : Math.max(0, Math.sin(J.t * 2.2) - 0.8) * Math.sin(J.t * 40) * 0.5); }
    this.desenharInimigos(dt); this.desenharCoisas(dt); this.desenharClima(dt); this.desenharEnfeite(dt);
  },
  desenharEscudo(sim, dt) {                                 // aparece crescendo com um pulinho, pulsa, gira e solta brilhos
    const j = J.j; for (const s of [j.bolha, j.anel, j.aura]) s.setVisible(!!sim); if (!sim) return;
    j.escudoT = (j.escudoT || 0) + dt; const k = Math.min(1, j.escudoT / 0.35), nasce = k < 1 ? k * (1.9 - 0.9 * k) : 1, p = Math.sin(J.t * 5), x = j.x + 6 * j.dir, y = j.y - 62 + (j.baixo ? 14 : 0);
    j.bolha.setPosition(x, y).setScale(nasce * (0.86 + p * 0.025), nasce * (0.86 - p * 0.025)).setAlpha(0.95);
    j.anel.setPosition(x, y).setScale(nasce * 0.8).setRotation(J.t * 2.2); j.aura.setPosition(x, y).setScale(nasce * (2 + p * 0.2)).setAlpha(0.55 + p * 0.15);
    if (Math.random() < dt * 9) { const a = Math.random() * 6.28; this.voar("ponto", x + Math.cos(a) * 80, y + Math.sin(a) * 80, { esc: 0.7, vy: -40, t: 0.45, cor: 0xd8f8ff, soma: true, giro: 5 }); }
  },
  sombraDe(s, o, tam) {
    let chao = this.temChao(o.x - 8, o.x + 8) ? CHAO : 9999;
    for (const k of J.caixas) if (Math.abs(k.x - o.x) < 28 && k.y - k.a >= o.y - 6) chao = Math.min(chao, k.y - k.a);
    for (const b of J.barras) if (Math.abs(b.x - o.x) < b.l / 2 && b.y >= o.y - 8) chao = Math.min(chao, b.y);
    const alt = chao - o.y; s.setVisible(chao < 9000 && alt > -12).setPosition(o.x, chao + 1).setScale(tam * limitar(1 - alt / 420, 0.35, 1), 0.7 * limitar(1 - alt / 420, 0.35, 1)).setAlpha(limitar(1 - alt / 380, 0.15, 1));
  },
  // vida nos inimigos: respiram, balançam ao andar, encolhem antes de atacar, esticam no golpe e giram ao cair
  desenharInimigos(dt) {
    const todos = J.chefe ? [...J.inimigos, J.chefe] : J.inimigos, t = J.t;
    for (const e of todos) {
      const sp = e.sp, chefe = e === J.chefe, perto = Math.abs(e.x - J.cam - this.larg / 2) < this.larg / 2 + 260;
      sp.setVisible(perto); if (e.escrita) e.escrita.setVisible(perto); if (e.sombra) e.sombra.setVisible(perto); if (!perto && !e.balao) continue;
      if (chefe) e.pisca = Math.max(0, (e.pisca || 0) - dt);
      let ex = 1, ey = 1, rot = 0, oy = 0; const est = e.esticar * 0.15;
      if (e.tipo === "drone") {
        sp.setTexture("o_drone" + (Math.floor(t * 18) % 2)); rot = e.estado === "voa" ? e.giro : e.vx * 0.0018; sp.setFlipX(e.dir < 0).setScale(PX * 1.05 * (1 + est), PX * 1.05 * (1 - est));
      } else if (TIPOS[e.tipo]?.arte) {                    // rato, barata e jacaré
        const solto = e.estado === "voa" || e.preso, passo = Math.floor(e.anim); let q = e.tipo === "rato" ? passo % 4 : e.tipo === "barata" ? (e.voando > 0 ? 2 : 0) + passo % 2 : e.estado === "prepara" || e.estado === "ataca" ? 2 : passo % 2;
        rot = solto ? (e.preso ? Math.sin(t * 40) * 0.14 : e.giro) : e.tipo === "rato" && !e.chao ? -0.25 * e.dir : 0; oy = e.tipo === "barata" ? 9 : 5; const k = e.estado === "prepara" ? 1 - 0.1 * Math.min(1, e.t / 0.3) : 1; e.trem = Math.sin(t * 60) * 1.6;
        sp.setTexture("b_" + e.tipo + q).setFlipX(e.dir < 0).setScale(PX * (1 - est) * (2 - k), PX * (1 + est) * k).setOrigin(0.5, solto ? 0.55 : 1); if (sp.updateDisplayOrigin) sp.updateDisplayOrigin();
      } else {
        let q; const fala = e.balao ? 1 : 0;
        if (e.estado === "voa" || e.preso) { q = 3; rot = e.preso ? Math.sin(t * 40) * 0.14 : e.giro; if (e.preso) { ex = 1.12; ey = 0.88; } }
        else if (e.estado === "prepara") { q = 3; const k = Math.min(1, e.t / 0.3); ey = 1 - 0.11 * k; ex = 1 + 0.09 * k; oy = 0; rot = -e.dir * 0.05 * k; sp.x = e.x; e.trem = Math.sin(t * 60) * 1.6 * k; }
        else if (e.estado === "ataca") { q = e.tipo === "cartazista" || e.ataque === "investida" ? (Math.floor(e.anim) % 2 ? 4 : 3) : 4; const k = Math.max(0, 1 - e.t / 0.25); ex = 1 + 0.12 * k; ey = 1 - 0.05 * k; rot = e.dir * (e.ataque === "investida" || e.tipo === "cartazista" ? 0.12 : 0.06 * k); }
        else if (e.estado === "salto" || !e.chao) { q = e.vy < 0 ? 4 : 3; ey = 1 + limitar(Math.abs(e.vy) / 5000, 0, 0.12); ex = 2 - ey; }
        else if (e.estado === "cansado") { q = 5; ey = 1 + Math.sin(t * 9) * 0.03; ex = 1 - Math.sin(t * 9) * 0.02; rot = Math.sin(t * 5) * 0.05; if (Math.random() < dt * 7) this.voar("ponto", e.x + sorteio(-40, 40), e.y - e.a - 14, { esc: 0.8, vy: -30, t: 0.5, giro: 6, cor: 0xffe27a }); }
        else { const f = Math.floor(e.anim) % 4; q = Math.abs(e.vx) > 5 ? [1, 0, 2, 0][f] : 5; const o = e.anim % 1; oy = -Math.sin(o * Math.PI) * (chefe ? 4 : 3); rot = Math.sin(e.anim * Math.PI / 2) * 0.035; ey = 1 + Math.cos(o * 2 * Math.PI) * -0.018; ex = 2 - ey; if (fala) ey += Math.sin(t * 22) * 0.015; }
        if (e.virou > 0) { e.virou -= dt; ex *= Math.max(0.25, 1 - e.virou * 6); }
        const k = chefe ? e.esc : PG; sp.setFrame(q).setFlipX(e.dir < 0).setScale(k * ex * (1 - est), k * ey * (1 + est));
        sp.setOrigin(0.5, e.estado === "voa" || e.preso ? 0.55 : 1);
      }
      const troca = e.estado === "voa" || e.preso ? e.a * 0.45 : -2;
      sp.setPosition(e.x + (e.estado === "prepara" ? e.trem || 0 : 0), e.y + oy - (e.tipo === "drone" ? 0 : troca)).setRotation(rot);
      if (e.pisca > 0) { sp.setTintFill ? sp.setTintFill(0xffffff) : sp.setTint(0xffffff); } else if (chefe && e.vida <= e.vidaMax / 2 && Math.sin(t * 10) > 0.3) sp.setTint(0xffa8a0); else if (chefe && e.tinta) sp.setTint(e.tinta); else sp.clearTint();
      if (e.escrita) {                                     // a frase acompanha a plaquinha e nunca fica ao contrário
        const [cx, cy, pl, pa, inc] = PLACAS[e.placa || e.tipo].lugar[+sp.frame.name] || PLACAS[e.placa || e.tipo].lugar[0], v = sp.flipX ? -1 : 1, w = e.escrita;
        const dx = (cx - sp.width / 2) * v * sp.scaleX, dy = (cy - sp.height * sp.originY) * sp.scaleY, c = Math.cos(sp.rotation), s = Math.sin(sp.rotation);
        w.setPosition(sp.x + dx * c - dy * s, sp.y + dx * s + dy * c).setRotation(sp.rotation + inc * v).setScale(Math.min((pl - 10) / w.width, (pa + 4) / w.height, chefe ? 9 : 1) * (chefe ? e.esc : PG));
      }
      if (chefe && e.estado === "cai") sp.setAlpha(Math.floor(t * 20) % 2 ? 0.4 : 1);
      if (e.sombra) { if (e.preso || e.estado === "voa") e.sombra.setVisible(false); else this.sombraDe(e.sombra, chefe ? { x: e.x, y: Math.min(CHAO, e.y) } : e.tipo === "drone" ? { x: e.x, y: e.y } : e, chefe ? 1.5 : e.canoa ? 0.01 : e.tipo === "jacare" ? 1.3 : 0.72); }
      if (e.balao) { e.balao.t -= dt; const w = e.balao.w / 2 + 8; e.balao.c.setPosition(limitar(e.x, J.cam + w, J.cam + this.larg - w), Math.max(40, e.y - e.a - 34 + Math.sin(t * 5) * 2)).setScale(Math.min(1, ((e.balao.dura ?? 1.5) - e.balao.t) * 9 + 0.3)); if (e.balao.t <= 0) { e.balao.c.destroy(); e.balao = null; } }
    }
  },
  desenharCoisas(dt) {
    Telas.poder();
    const t = J.t, cam = J.cam, L = this.larg, ve = (x) => x > cam - 120 && x < cam + L + 120;
    const q = Math.floor(t * 9) % 4; for (const m of J.moedas) { const v = ve(m.x); m.sp.setVisible(v); if (v) m.sp.setTexture("o_moeda" + q).setPosition(m.x, m.y + (m.solta ? 0 : Math.sin(t * 3 + m.x * 0.02) * 4)).setAlpha(m.solta && m.t > 5.5 && Math.floor(t * 10) % 2 ? 0.3 : 1); }
    for (const i of J.itens) i.sp.setPosition(i.x, i.y - 4 + Math.sin(t * 5) * 4);
    for (const b of J.barras) { const v = Math.abs(b.x - cam - L / 2) < L / 2 + b.l && b.y < 700, tr = b.tipo === "x" && b.pisou && b.cai < 1 ? Math.sin(t * 70) * 2 : 0; for (const [s, dx] of b.partes) { s.setVisible(v); s.setPosition(b.x + dx + tr, b.y); } }
    for (const o of J.caindo) if (o.sp.visible && !o.preso) o.sp.setPosition(o.x + (o.estado === "treme" ? Math.sin(t * 60) * 3 : 0), o.y).setRotation(o.estado === "cai" ? o.y * 0.02 : Math.sin(t * 2 + o.x) * 0.06); else if (o.preso) o.sp.setPosition(o.x, o.y - 10);
    for (const o of J.obras) {                               // luzes piscam e uma pá joga terra para fora do buraco
      if (Math.abs(o.meio - cam - L / 2) > L / 2 + 260) continue;
      const lado = Math.floor(t * 2.6 + o.i) % 2; o.luz.forEach((l, k) => l.setAlpha(k === lado ? 1 : 0.08));
      const f = (t * 0.55 + o.i * 0.37) % 1, sobe = Math.sin(Math.min(1, f * 2) * Math.PI);
      o.pa.setPosition(o.meio + Math.sin(o.i * 5) * o.l * 0.2, 590 - sobe * 62).setRotation(f < 0.25 ? 0 : -sobe * 0.5);
      if (f < 0.25) o.jogou = false; else if (!o.jogou) { o.jogou = true; for (let k = 0; k < 6; k++) this.voar("ponto", o.pa.x, 534, { esc: sorteio(0.4, 0.9), vx: sorteio(-90, -10), vy: sorteio(-230, -120), g: 800, giro: 6, t: 0.6, cor: [0x8a5a34, 0x6e4426, 0xa8794a][k % 3], prof: 4 }); }
    }
    for (const m of J.molas) {                               // brilho e seta avisam que dá para pular em cima
      const p = Math.sin(t * 5); m.sp.setTexture(m.t > 0.08 ? "o_trampolim_baixo" : "o_trampolim");
      m.luz.setAlpha(0.72 + p * 0.25).setScale(1.6 + p * 0.12); m.seta.setY(m.y - 82 - Math.abs(p) * 12).setVisible(m.t <= 0);
    }
    for (const b of J.bandeiras) if (b.ok) b.sp.setTexture("o_bandeira_ok" + (Math.floor(t * 7) % 4));
    for (const m of J.motos) if (m.estado === "vem") { m.sp.setPosition(m.x, m.y + 2 + Math.sin(t * 40) * 1.4).setRotation(0.02 * Math.sin(t * 17)); m.sb.setPosition(m.x, CHAO + 1); }
    for (const s of J.tiros) {
      if (s.espera > 0) { s.sp.setVisible(false); s.brilho?.setVisible(false); continue; } s.sp.setVisible(true).setPosition(s.x, s.y - (s.preso ? 12 : 0));
      if (s.tipo === "fogo") s.sp.setTexture("o_fogo" + (Math.floor(t * 14) % 2)).setFlipX(s.vx < 0); if (s.tipo === "papel") s.sp.setTexture("o_papel" + (Math.floor(t * 10) % 2)).setRotation(t * 5); if (s.tipo === "esfera") s.sp.setRotation(t * 6); if (s.tipo === "chinelo") s.sp.setRotation(t * 19 * (s.vx < 0 ? -1 : 1)); if (s.tipo === "coisa") s.sp.setRotation(t * 4); if (s.tipo === "palavra") s.sp.setScale(1 + Math.sin(t * 20) * 0.05);
      if (s.tipo === "fogo" && Math.random() < dt * 40) this.voar("ponto", s.x, s.y, { esc: sorteio(0.6, 1.2), vy: -40, t: 0.3, cor: 0xff9a3c, soma: true });
      s.brilho?.setVisible(true).setPosition(s.x, s.y);
    }
    for (const o of J.ondas) { if (o.tipo === "onda") o.sp.setPosition(o.x, CHAO - 14).setScale(0.7 + Math.sin(t * 40) * 0.1, 0.9); else o.sp.setScale(0.35 + o.t * 0.7, 0.5).setAlpha(0.5 + 0.5 * Math.sin(t * 30)); }
    if (J.van) { const v = J.van; v.sp.setPosition(v.x, v.y + 6 + Math.sin(t * 30) * 0.8); v.sb.setPosition(v.x, CHAO + 4); }
    for (const e of J.efeitos) {
      e.t -= dt; e.vy += e.g * dt; e.s.x += e.vx * dt; e.s.y += e.vy * dt; e.s.rotation += e.giro * dt; e.esc += e.cresce * dt * (e.cresce > 2 ? 0.8 : 1);
      if (e.origem) { e.s.setOrigin(e.origem.originX, e.origem.originY).setFlipX(e.origem.flipX); e.origem = null; }
      e.s.setScale(e.esc).setAlpha(Math.max(0, e.t / e.dura) * (e.esc === PX ? 0.5 : 1)); if (e.t <= 0) e.s.destroy();
    }
    J.efeitos = J.efeitos.filter((e) => e.t > 0);
    for (const x of J.textos) { x.t -= dt; x.s.y += x.vy * dt; x.vy *= 1 - 2.5 * dt; x.s.setAlpha(Math.min(1, x.t * 3)).setScale(0.5 * Math.min(1, (x.dura - x.t) * 9 + 0.5)); if (x.t <= 0) x.s.destroy(); }
    J.textos = J.textos.filter((x) => x.t > 0);
  },
  desenharClima(dt) {
    const L = this.larg, t = J.t, cam = J.cam, k = J.fase.clima;
    J.raios?.setPosition(L + 10, 0).setDisplaySize(L * 0.95, 540).setAlpha((J.laranja ? 0.75 : 0.5) + Math.sin(t * 0.6) * 0.08);
    J.borda.setDisplaySize(L + 2, ALTURA + 2).setAlpha(J.sala ? 1 : J.fase.noite || k === "chuva" || k === "vagalumes" ? 0.95 : 0.45); J.raios?.setVisible(!J.sala);
    if (!!J.sala !== !!J.semClima) { J.semClima = !!J.sala; for (const p of J.clima) p.sp.setVisible(!J.sala); } if (J.sala) return;
    for (const p of J.clima) {
      if (k === "chuva") { p.y = (p.y + dt * 1.5 * p.v) % 1; p.x = (p.x - dt * 0.13 + 1) % 1; p.sp.setPosition(((p.x * L * 1.2 - cam * 0.4) % (L + 40) + L + 40) % (L + 40) - 20, p.y * 640 - 20); if (p.y > 0.86 && Math.random() < dt * 2) this.voar("ponto", cam + p.sp.x, CHAO + sorteio(-14, 40), { esc: 0.35, vy: -50, g: 300, t: 0.2, cor: 0xbcd0ff, prof: 8 }); }
      if (k === "folhas") { p.y = (p.y + dt * 0.09 * p.v) % 1; p.sp.setPosition(((p.x * L - cam * 0.7 - t * 34 * p.v) % (L + 40) + L + 40) % (L + 40) - 20, p.y * 560 + Math.sin(t * 2 + p.f) * 16).setRotation(t * 2 + p.f); }
      if (k === "festa") { p.y = (p.y + dt * 0.07 * p.v) % 1; p.sp.setPosition(((p.x * L - cam * 0.6 + Math.sin(t + p.f) * 24) % (L + 40) + L + 40) % (L + 40) - 20, p.y * 600 - 10).setRotation(t * 3 * p.v + p.f).setScale(p.sp.scaleX, 0.62 * Math.sin(t * 5 * p.v + p.f)); }
      if (k === "nevoa") p.sp.setPosition(((p.x * (L + 700) - cam * 0.8 - t * 26 * p.v) % (L + 700) + L + 700) % (L + 700) - 350, 400 + p.y * 110).setAlpha(0.13 + 0.09 * Math.sin(t * 0.8 + p.f));
      if (k === "sol") p.sp.setPosition(((p.x * L - cam * 0.6 + t * 9) % (L + 20) + L + 20) % (L + 20) - 10, p.y * 480 + Math.sin(t + p.f) * 18);
      if (k === "vagalumes") p.sp.setPosition(((p.x * L - cam * 0.8 + Math.sin(t * 0.7 + p.f) * 60) % (L + 60) + L + 60) % (L + 60) - 30, 300 + p.y * 230 + Math.sin(t * 1.1 + p.f * 2) * 24).setAlpha(0.4 + 0.5 * Math.sin(t * 2.4 + p.f * 3));
      if (k === "mar") { const b = Math.floor((cam + L) / 400), x = p.x * 400 + (b - Math.floor(p.f)) * 400; p.sp.setPosition(x, 262 + p.y * 70).setDisplaySize(8 + 8 * p.v, 1.8).setAlpha(Math.max(0, Math.sin(t * 2 * p.v + p.f * 5)) * 0.65); }
    }
  },
};

// ---------- nomes das imagens do Caju e troca de cor (loja) ----------
const NOMES_CAJU = (() => {
  const n = ["parado", "parado2", "pular", "cair", "agachar", "boca", "cheio", "susto"]; for (let i = 0; i < 8; i++) n.push("andar" + i);
  const m = n.map((x) => "m_" + x); for (let i = 0; i < 8; i++) m.push("m_andarb" + i, "m_andarc" + i);
  return [...n, ...m];
})();
const CajuCor = {
  prontas: new Set(["brasil"]),
  chave(ch) { const c = Salvar.dados.cor; return c === "brasil" || !this.prontas.has(c) ? ch : ch + "@" + c; },
  preparar(cor) {                                    // troca as cores pixel por pixel, uma vez só
    if (this.prontas.has(cor)) return; const n = (h) => parseInt(h.slice(1), 16), troca = new Map();
    RAMPAS_CAJU.forEach((r, i) => r.forEach((h, k) => troca.set(n(h), n(CORES_CAJU[cor].mapa[i][k]))));
    for (const nome of NOMES_CAJU) {
      const ch = "c_" + nome, im = S.textures.get(ch).getSourceImage(), t = S.textures.createCanvas(ch + "@" + cor, im.width, im.height), x = t.getContext(); x.drawImage(im, 0, 0);
      const d = x.getImageData(0, 0, im.width, im.height), a = d.data;
      for (let i = 0; i < a.length; i += 4) if (a[i + 3]) { const v = troca.get((a[i] << 16) | (a[i + 1] << 8) | a[i + 2]); if (v !== undefined) { a[i] = v >> 16; a[i + 1] = (v >> 8) & 255; a[i + 2] = v & 255; } }
      x.putImageData(d, 0, 0); t.refresh();
    }
    this.prontas.add(cor);
  },
};
