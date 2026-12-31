// ===================== TELAS =====================
// Menu, escolha de fase, loja, placar, pausa e fim de fase. São feitas em HTML, por cima do jogo.
const $ = (id) => document.getElementById(id);
const Telas = {
  atual: null, pausado: false, faseEscolhida: 0,
  abrir(nome) {
    document.querySelectorAll(".tela").forEach((t) => (t.hidden = t.id !== "tela-" + nome)); this.atual = nome;
    $("placar").hidden = $("toque").hidden = nome !== null; Controles.soltarTudo();
    if (nome) $("dica").hidden = true;
    document.body.classList.toggle("no-menu", ["inicio", "fases", "loja", "mapa"].includes(nome));
    if (nome === "fases") this.fases(); if (nome === "loja") this.loja(); if (nome === "inicio") this.inicio();
    const b = nome && $("tela-" + nome).querySelector("button.forte"); if (b && !document.body.classList.contains("com-toque")) b.focus();
  },
  jogar(n, volta, vidas) {
    Som.ligar(); this.faseEscolhida = n; this.modo = "historia"; this.pausado = false; CajuCor.preparar(Salvar.dados.cor);
    return this.preparar(FASES[n].fundo, () => this.entrar(n, volta, vidas));
  },
  // carrega o cenário (com a barrinha) e só então começa
  preparar(fundo, pronto) {
    if (Jogo.fundo === fundo) { pronto(); return Promise.resolve(); }
    const vez = (this.vez = (this.vez || 0) + 1); Jogo.jogando = false; Jogo.limpar(); $("barra-carga").style.width = "0%"; $("aviso-carga").textContent = "Carregando…"; this.abrir("carga");
    return Jogo.abrirFundo(fundo, (v) => { $("barra-carga").style.width = v * 100 + "%"; }).then(() => { if (vez === this.vez) pronto(); });
  },
  entrar(n, volta, vidas) {
    this.abrir(null); Jogo.comecar(n, volta, vidas);
    if (!volta) { this.dica(`Fase ${n + 1}: ${FASES[n].nome}`, 2.4); if (n === 0 && !Salvar.dados.viuDica) { Salvar.dados.viuDica = true; Salvar.gravar(); setTimeout(() => this.dica(document.body.classList.contains("com-toque") ? "Soco quebra caixas. Encoste no ovo!" : "Setas andam, Espaço pula, Z ataca, X usa o poder", 4), 2700); } }
  },
  // modo infinito: sorteia um lugar e os pedaços do mapa; a cada trecho fica mais difícil
  infinito(a) {
    Som.ligar(); this.modo = "infinito"; this.pausado = false; CajuCor.preparar(Salvar.dados.cor);
    const inf = { n: 1, metros: 0, moedas: 0, ...a, fase: montarTrecho(a?.n || 1, a?.fundo) };
    return this.preparar(inf.fase.fundo, () => { this.abrir(null); Jogo.comecar(-1, inf.volta, 0, inf); this.dica(`Trecho ${inf.n}: ${inf.fase.nome}`, 2.2); });
  },
  mostrarFimInfinito(r) {
    $("texto-infinito").textContent = `Você fugiu por ${r.metros} metros`; $("recorde-infinito").textContent = r.recorde ? "Novo recorde!" : `Seu recorde: ${Salvar.dados.infinito} metros`;
    $("dados-infinito").textContent = `${r.trechos} ${r.trechos > 1 ? "trechos" : "trecho"}, ${r.pontos} pontos, ${r.moedas} moedas`; this.abrir("infinito");
  },
  inicio() { $("recorde-inicio").textContent = Salvar.dados.infinito ? `Recorde: ${Salvar.dados.infinito} metros` : "Vá o mais longe que puder"; },
  // mapa da viagem: a van sai de uma cidade e vai até a próxima
  mapa(de, para, vidas) {
    this.destino = para; this.vidasMapa = vidas; this.abrir("mapa");
    $("pontos-mapa").innerHTML = MAPA.map(([x, y], i) => `<button class="parada ${i < para ? "feita" : i === para ? "alvo" : ""}" style="left:${x}%;top:${y}%" data-parada="${i}" ${i < Salvar.dados.fases ? "" : "disabled"} aria-label="Fase ${i + 1}: ${FASES[i].nome}">${i + 1}</button>`).join("");
    const v = $("van-mapa"), [x1, y1] = MAPA[de], [x2, y2] = MAPA[para], pode = !matchMedia("(prefers-reduced-motion: reduce)").matches;
    v.style.left = x2 + "%"; v.style.top = y2 + "%"; v.classList.toggle("volta", x2 < x1); this.mostrarDestino(para);
    v.getAnimations?.().forEach((a) => a.cancel());
    if (de !== para && pode) { v.animate([{ left: x1 + "%", top: y1 + "%" }, { left: x2 + "%", top: y2 + "%" }], { duration: 1900, delay: 350, fill: "backwards", easing: "ease-in-out" }); Som.tocar("buzina"); }
  },
  mostrarDestino(i) {
    this.destino = i; const f = FASES[i]; $("titulo-mapa").textContent = `Fase ${i + 1}: ${f.nome}`; $("cidade-mapa").textContent = f.cidade;
    document.querySelectorAll("[data-parada]").forEach((b) => b.classList.toggle("alvo", +b.dataset.parada === i));
  },
  dica(t, s = 3) { if (this.atual) return; const d = $("dica"); d.textContent = t; d.classList.remove("sai"); d.hidden = false; clearTimeout(this.relogioDica); this.relogioDica = setTimeout(() => d.classList.add("sai"), s * 1000); },

  placar() {
    if (!J) return; const j = J.j, v = $("vidas"), n = Math.max(JOGADOR.vidas, j.vidas);
    if (v.children.length !== n) v.innerHTML = '<img src="arte/objetos/vida.png" alt="">'.repeat(n);
    [...v.children].forEach((c, i) => c.classList.toggle("vazio", i >= j.vidas)); v.setAttribute("aria-label", j.vidas + " vidas");
    $("moedas").textContent = `${J.moedasPegas}/${J.totalMoedas}` + (J.extra ? ` +${J.extra}` : ""); $("pontos").textContent = J.pontos;
    $("arma").hidden = !j.municao; $("municao").textContent = j.municao;
    const c = J.chefe; $("chefe").hidden = !c; if (c) { $("nome-chefe").textContent = c.nome; $("vida-chefe").style.width = (100 * c.vida) / c.vidaMax + "%"; }
    const bA = document.querySelector('[data-acao="ataque"]'), bP = document.querySelector('[data-acao="poder"]');
    bA.dataset.icone = j.montado ? "lingua" : "soco"; bA.setAttribute("aria-label", j.montado ? "Linguada" : "Soco");
    const fogo = j.montado && j.fogo > 0; bP.hidden = !fogo && !j.municao; bP.dataset.icone = fogo ? "fogo" : "laser"; bP.querySelector("b").textContent = fogo ? j.fogo : j.municao || "";
    for (const id in ITENS_LOJA) { const b = document.querySelector(`[data-acao="${id}"]`), n = Salvar.dados.itens[id] || 0; b.hidden = !n; b.querySelector("b").textContent = "x" + n; }
    this.osso();
  },
  osso() {                                              // botão do caramelo: mostra quantos segundos faltam
    if (!J) return; const b = document.querySelector('[data-acao="caramelo"]'), n = Math.ceil(J.osso); b.classList.toggle("espera", n > 0); b.querySelector("b").textContent = n || "";
  },

  // mostra o poder do Caju: bolas de fogo que sobram, ou quanto tempo falta para o poder acabar
  poder() {
    const j = J.j, d = $("poder"), qual = (j.montado && j.poder) || (j.doce > 0 ? "doce" : j.caldo > 0 ? "caldo" : null), k = qual === "fogo" ? qual + j.fogo : qual;
    if (d.dataset.k !== String(k)) {
      d.dataset.k = k; d.hidden = !qual;
      if (qual === "fogo") { d.innerHTML = [1, 2, 3].map((i) => `<img src="arte/objetos/fogo0.png" alt="" class="${i > j.fogo ? "vazio" : ""}">`).join(""); d.setAttribute("aria-label", j.fogo + " bolas de fogo"); }
      else if (qual) { d.innerHTML = `${qual === "caldo" || qual === "doce" ? `<img src="arte/objetos/${qual === "doce" ? "brigadeiro" : qual}.png" alt="">` : ""}<b>${{ escudo: "ESCUDO", turbo: "TURBO", helice: "PULO NO AR", caldo: "CALDO DE CANA", doce: "INVENCÍVEL" }[qual]}</b>${qual === "escudo" ? "" : '<span class="tubo"><i></i></span>'}`; d.removeAttribute("aria-label"); }
    }
    const barra = qual && d.querySelector("i"); if (barra) barra.style.width = (100 * (qual === "turbo" ? j.turbo / 5 : qual === "doce" ? j.doce / JOGADOR.doce : qual === "caldo" ? j.caldo / JOGADOR.caldo : j.helice / 12)).toFixed(0) + "%";
  },

  // par ou ímpar com o chefe, antes da luta: o jogo fica parado até a pessoa terminar
  parOuImpar() {
    this.par = {}; this.pausado = true; this.abrir("par"); $("par-nome").textContent = J.chefe.nome;
    $("par-escolha").hidden = false; $("par-fim").hidden = true; this.marcarPar();
  },
  marcarPar() {
    document.querySelectorAll("[data-lado]").forEach((b) => b.setAttribute("aria-pressed", this.par.lado === b.dataset.lado));
    document.querySelectorAll("[data-dedos]").forEach((b) => b.setAttribute("aria-pressed", this.par.n === +b.dataset.dedos));
    $("botao-par").disabled = !this.par.lado || this.par.n === undefined;
  },
  maos(n) { return `<span class="maos"><img src="arte/objetos/mao${Math.min(n, 5)}.png" alt=""><img class="vira" src="arte/objetos/mao${Math.max(0, n - 5)}.png" alt=""></span><b>${n}</b>`; },
  revelarPar() {
    const { lado, n } = this.par, r = Jogo.disputar(lado, n), nome = (l) => (l === "par" ? "PAR" : "ÍMPAR");
    $("par-eu").innerHTML = this.maos(n); $("par-ele").innerHTML = this.maos(J.par.num); $("par-soma").textContent = `${n} + ${J.par.num} = ${r.soma}. Deu ${nome(r.deu)}!`;
    $("par-titulo").textContent = r.ganhou ? "VOCÊ GANHOU!" : "O CHEFE GANHOU!"; $("par-titulo").className = r.ganhou ? "bom" : "ruim";
    $("par-texto").textContent = r.ganhou ? "Ele ficou tonto e perdeu um pouco de vida. Aproveite!" : "A luta começa normal. Dica: no meio da fase tem uma tabuinha com o número dele.";
    $("par-escolha").hidden = true; $("par-fim").hidden = false; Som.tocar(r.ganhou ? "vitoria" : "chefe"); if (!document.body.classList.contains("com-toque")) $("botao-lutar").focus();
  },
  lutar() { this.par = null; this.pausado = false; this.abrir(null); this.placar(); Som.pausar(false); Jogo.depoisDoPar(); },

  alternarPausa() {
    if (!Jogo.jogando || J?.fim || (this.atual && this.atual !== "pausa")) return;
    this.pausado = !this.pausado; this.abrir(this.pausado ? "pausa" : null); Som.pausar(this.pausado); if (!this.pausado) this.placar();
  },
  // Botão voltar do Android. Devolve "sair" quando é para fechar o aplicativo.
  voltar() {
    if (this.atual === "inicio" || this.atual === "carga" || !window.pronto) return "sair";
    if (this.atual === "loja" && this.compra) { this.loja(); return "ficou"; }   // só fecha a janela de confirmar a compra
    if (this.atual === "par") { if (!$("par-fim").hidden) this.lutar(); return "ficou"; }   // par ou ímpar: não perde a fase por causa do botão voltar
    if (this.atual === null || this.atual === "pausa") this.alternarPausa(); else this.sair("inicio");
    return "ficou";
  },
  sair(para) { this.pausado = false; Som.pausar(false); Jogo.jogando = false; Jogo.limpar(); Som.musica(null); this.abrir(para); },

  fases() {
    const d = Salvar.dados;
    $("botao-mapa").hidden = false;
    $("lista-fases").innerHTML = FASES.map((f, i) => { const aberta = i < d.fases, e = d.estrelas[i] || 0;
      return `<button class="fase" data-fase="${i}" ${aberta ? "" : "disabled"} style="background-image:url(arte/fundos/mini${f.fundo}.jpg)"><span class="num">${i + 1}</span><span class="info"><strong>${f.nome}</strong><small>${aberta ? (d.recordes[i] ? "Recorde: " + d.recordes[i] : f.cidade) : "Termine a fase " + i}</small><span class="estrelas" aria-label="${e} de 3 estrelas">${[0, 1, 2].map((k) => `<i class="${k < e ? "sim" : ""}"></i>`).join("")}</span></span></button>`; }).join("");
  },
  loja() {
    const d = Salvar.dados; $("cofre").textContent = d.moedas; $("confirmar").hidden = true; this.compra = null;
    $("lista-itens").innerHTML = Object.entries(ITENS_LOJA).map(([id, c]) => { const n = d.itens[id] || 0, cheio = n >= MAX_ITENS;
      return `<button class="cor item" data-item="${id}" ${cheio || d.moedas < c.preco ? "disabled" : ""}><img src="arte/objetos/${id}.png" alt=""><span><strong>${c.nome}</strong><small>${c.efeito}</small><small>${cheio ? "Cheio" : c.preco + " moedas"}, você tem ${n}</small></span></button>`; }).join("");
    $("lista-cores").innerHTML = Object.entries(CORES_CAJU).map(([id, c]) => { const tem = d.cores.includes(id), usa = d.cor === id;
      return `<button class="cor ${usa ? "usa" : ""}" data-cor="${id}" ${!tem && d.moedas < c.preco ? "disabled" : ""}><canvas width="236" height="190" data-pele="${id}"></canvas><strong>${c.nome}</strong><small>${usa ? "Em uso" : tem ? "Usar" : c.preco + " moedas"}</small></button>`; }).join("");
    document.querySelectorAll("[data-pele]").forEach((cv) => { const id = cv.dataset.pele; CajuCor.preparar(id); this.retrato(cv, id); });
  },
  retrato(cv, id) { const g = cv.getContext("2d"); g.clearRect(0, 0, cv.width, cv.height); g.imageSmoothingEnabled = false; g.drawImage(S.textures.get("c_parado" + (id === "brasil" ? "" : "@" + id)).getSourceImage(), 0, 0); },
  // tocar numa cor que ainda não é sua abre a pergunta; só o botão Confirmar gasta as moedas
  escolherCor(id) {
    const d = Salvar.dados, c = CORES_CAJU[id];
    if (d.cores.includes(id)) { Loja.comprarCor(id); return this.loja(); }
    if (d.moedas < c.preco) return;
    this.retrato($("foto-compra"), id); this.perguntar(id, c, `Comprar o Caju ${c.nome}?`, "");
  },
  escolherItem(id) {
    const c = ITENS_LOJA[id], cv = $("foto-compra"), g = cv.getContext("2d"), im = S.textures.get("o_" + id).getSourceImage(), k = Math.min(2.6, 170 / im.height);
    g.clearRect(0, 0, cv.width, cv.height); g.imageSmoothingEnabled = false; g.drawImage(im, (cv.width - im.width * k) / 2, (cv.height - im.height * k) / 2, im.width * k, im.height * k);
    this.perguntar(id, c, `Comprar ${c.nome.toLowerCase()}?`, id === "sombrinha" ? " Ela abre sozinha quando você cair num buraco." : c.rende ? ` Dá para jogar ${c.rende} vezes.` : " Na fase, aperte o botão dele para usar.");
  },
  perguntar(id, c, titulo, mais) {
    this.compra = { id, hora: performance.now() };
    $("titulo-compra").textContent = titulo; $("texto-compra").textContent = `Custa ${c.preco} moedas. Você fica com ${Salvar.dados.moedas - c.preco}.${mais}`;
    $("confirmar").hidden = false; $("botao-cancelar").focus({ preventScroll: true });
  },
  confirmarCompra() {
    if (!this.compra || performance.now() - this.compra.hora < 400) return;   // um clique duplo na cor não pode confirmar sem querer
    const id = this.compra.id; if (id in ITENS_LOJA) Loja.comprarItem(id); else Loja.comprarCor(id); this.loja();
  },
  mostrarPreso() { $("texto-preso").textContent = J.ponto ? "Seus corações acabaram. Você volta da última bandeira." : "Seus corações acabaram. Você volta do começo da fase."; this.abrir("preso"); },
  mostrarVitoria(r) {
    const ultima = r.n === FASES.length - 1; $("titulo-vitoria").textContent = ultima ? "VOCÊ ESCAPOU!" : "FASE CONCLUÍDA!";
    $("estrelas-vitoria").innerHTML = r.est.map((s, i) => `<i class="${s ? "sim" : ""}" style="animation-delay:${0.2 + i * 0.25}s"></i>`).join("");
    const m = Math.floor(r.tempo / 60), s = String(Math.floor(r.tempo % 60)).padStart(2, "0");
    $("dados-vitoria").innerHTML = [["Chegou na van", r.est[0]], [`Pegou 70% das moedas (${r.pegas} de ${r.total})`, r.est[1]], ["Não foi preso", r.est[2]]].map(([t, ok]) => `<li class="${ok ? "sim" : ""}">${t}</li>`).join("");
    $("pontos-vitoria").textContent = `${r.pontos} pontos${r.recorde ? " (recorde!)" : ""}, ${r.ganhou} moedas, tempo ${m}:${s}`;
    $("botao-proxima").hidden = ultima; this.abrir("vitoria");
  },
  opcoes() {
    const d = Salvar.dados, nomes = { som: ["Som: ligado", "Som: desligado"], musica: ["Música: ligada", "Música: desligada"], botoes: ["Botões: ligados", "Botões: desligados"] };
    for (const o in nomes) document.querySelectorAll(`[data-opcao=${o}]`).forEach((b) => { b.setAttribute("aria-pressed", d[o]); b.textContent = nomes[o][d[o] ? 0 : 1]; });
    document.body.classList.toggle("sem-botoes", !d.botoes);   // no computador dá para esconder os botões da tela
  },

  iniciar() {
    document.addEventListener("click", (e) => {
      const b = e.target.closest("button"); if (!b) return; Som.ligar(); Som.tocar("botao");
      if (b.dataset.vai) this.sair(b.dataset.vai);
      if (b.dataset.fase) this.jogar(+b.dataset.fase);
      if (b.dataset.parada) { const v = $("van-mapa"), i = +b.dataset.parada; v.getAnimations?.().forEach((a) => a.cancel()); v.style.left = MAPA[i][0] + "%"; v.style.top = MAPA[i][1] + "%"; this.mostrarDestino(i); }
      if (b.dataset.lado) { this.par.lado = b.dataset.lado; this.marcarPar(); }
      if (b.dataset.dedos) { this.par.n = +b.dataset.dedos; this.marcarPar(); }
      if (b.dataset.cor) this.escolherCor(b.dataset.cor);
      if (b.dataset.item) this.escolherItem(b.dataset.item);
      if (b.dataset.opcao) { const o = b.dataset.opcao; Salvar.dados[o] = !Salvar.dados[o]; Salvar.gravar(); this.opcoes(); }
      switch (b.id) {
        case "botao-jogar": this.jogar(Math.min(Salvar.dados.fases, FASES.length) - 1); break;
        case "botao-pausa": case "botao-continuar": this.alternarPausa(); break;
        case "botao-recomecar": if (this.modo === "infinito") this.infinito(); else this.jogar(this.faseEscolhida); break;
        case "botao-infinito": case "botao-infinito-de-novo": this.infinito(); break;
        case "botao-mapa": { const i = Math.min(Salvar.dados.fases, FASES.length) - 1; this.mapa(i, i); break; }
        case "botao-viajar": this.jogar(this.destino, null, this.vidasMapa); break;
        case "botao-tentar": this.jogar(this.faseEscolhida, Jogo.volta()); break;
        case "botao-proxima": Loja.mostrarAnuncio("entre-fases").finally(() => { const v = J?.j.vidas; Jogo.limpar(); this.mapa(this.faseEscolhida, this.faseEscolhida + 1, v); }); break;
        case "botao-par": this.revelarPar(); break;
        case "botao-lutar": this.lutar(); break;
        case "botao-confirmar": this.confirmarCompra(); break;
        case "botao-cancelar": this.loja(); break;
        case "botao-de-novo": this.jogar(this.faseEscolhida); break;
      }
    });
    document.addEventListener("visibilitychange", () => { if (document.hidden) { if (Jogo.jogando && !this.pausado && !this.atual) this.alternarPausa(); Som.pausar(true); } else if (!this.pausado) Som.pausar(false); });
    addEventListener("blur", () => Controles.soltarTudo()); this.opcoes();
  },
};

// ===================== LIGAR TUDO =====================
(async () => {
  try { await document.fonts.load("40px Jersey"); } catch (e) { /* usa a letra do aparelho */ }
  Controles.iniciar(); Telas.iniciar();
  const medir = () => { const w = innerWidth, h = innerHeight, larg = limitar((ALTURA * w) / h, 800, 1400), nit = Math.min(devicePixelRatio || 1, 3), alt = Math.min(h, (w * ALTURA) / larg) * nit; Jogo.larg = larg; Jogo.escala = limitar(alt, 540, 1080) / ALTURA; };
  medir(); let sobra = 0;
  const cena = {
    key: "jogo",
    preload() { S = this; this.load.on("progress", (v) => { $("barra-carga").style.width = v * 100 + "%"; }); this.load.on("loaderror", (f) => { $("aviso-carga").textContent = "Não consegui abrir " + f.key; }); Jogo.carregar(this); },
    create() { S = this; Jogo.texturas(this); const ajustar = () => { medir(); game.scale.setGameSize(Math.round(Jogo.larg * Jogo.escala), Math.round(ALTURA * Jogo.escala)); this.cameras.main.setOrigin(0, 0).setZoom(Jogo.escala); if (J) Jogo.desenhar(0); }; ajustar(); addEventListener("resize", ajustar); window.pronto = true; Telas.abrir("inicio"); },
    update(t, ms) {
      if (!J || Telas.pausado || window.semRelogio) return; const dt = Math.min(ms / 1000, 0.05); sobra += dt;
      while (sobra >= PASSO && J && !Telas.pausado) { sobra -= PASSO; Jogo.passo(PASSO); } if (J) Jogo.desenhar(dt);
    },
  };
  const game = new Phaser.Game({ type: Phaser.AUTO, parent: "tela", width: Math.round(Jogo.larg * Jogo.escala), height: Math.round(ALTURA * Jogo.escala), backgroundColor: "#0d0a1a", banner: false, audio: { noAudio: true }, input: { mouse: false, touch: false, keyboard: false, gamepad: false }, render: { antialias: true, powerPreference: "high-performance" }, scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH }, scene: cena });
  window.game = game;
})();
