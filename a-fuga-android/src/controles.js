// ===================== CONTROLES =====================
// Junta teclado e botões de toque. O jogo só pergunta: "está segurando?" ou "acabou de apertar?"
const Controles = {
  seguro: { esq: false, dir: false, baixo: false, pulo: false }, apertos: {}, dedos: new Map(), teclas: new Set(),
  mapa: { ArrowLeft: "esq", KeyA: "esq", ArrowRight: "dir", KeyD: "dir", ArrowDown: "baixo", KeyS: "baixo", Space: "pulo", ArrowUp: "pulo", KeyW: "pulo", KeyZ: "ataque", KeyJ: "ataque", KeyX: "poder", KeyK: "poder", KeyC: "caramelo", Digit1: "pastel", Numpad1: "pastel", Digit2: "caldo", Numpad2: "caldo", Digit3: "chinelo", Numpad3: "chinelo", Digit4: "brigadeiro", Numpad4: "brigadeiro" },
  apertar(a) { this.apertos[a] = 0.13; },          // o aperto vale por 0,13 s: perdoa quem aperta um pouco antes
  usar(a) { if (this.apertos[a] > 0) { this.apertos[a] = 0; return true; } return false; },
  passar(dt) { for (const a in this.apertos) this.apertos[a] -= dt; },
  soltarTudo() { this.teclas.clear(); this.dedos.clear(); this.apertos = {}; this.juntar(); },
  juntar() {
    const s = { esq: false, dir: false, baixo: false, pulo: false }, ativos = new Set([...this.teclas, ...this.dedos.values()]);
    for (const a of ativos) if (a in s) s[a] = true;
    this.seguro = s;
    document.querySelectorAll("#toque [data-acao]").forEach((b) => b.classList.toggle("apertado", [...this.dedos.values()].includes(b.dataset.acao)));
  },
  iniciar() {
    addEventListener("keydown", (e) => {
      if (e.code === "Escape" || e.code === "KeyP") { if (!e.repeat) { if (Telas.compra) Telas.loja(); else Telas.alternarPausa(); } return; }
      const a = this.mapa[e.code]; if (!a || !Jogo.jogando) return;
      e.preventDefault(); if (!e.repeat) { this.teclas.add(a); this.apertar(a); this.juntar(); }
    });
    addEventListener("keyup", (e) => { const a = this.mapa[e.code]; if (a) { this.teclas.delete(a); this.juntar(); } });
    // toque: procura o botão mais perto do dedo; o dedo pode escorregar de um botão para outro
    const qual = (e) => {
      let melhor = null, dist = 1e9;
      document.querySelectorAll("#toque [data-acao]").forEach((b) => {
        if (b.hidden) return;
        const r = b.getBoundingClientRect(), d = Math.hypot(e.clientX - (r.left + r.width / 2), e.clientY - (r.top + r.height / 2)) - r.width / 2;
        if (d < dist) { dist = d; melhor = b; }
      });
      return dist < 26 ? melhor.dataset.acao : null;
    };
    const area = document.getElementById("toque");
    const mudar = (e, novo) => {
      let a = qual(e); if (!novo && (a in ITENS_LOJA || a === "caramelo")) a = null;   // item só com toque de verdade, não escorregando o dedo
      const antes = this.dedos.get(e.pointerId);
      if (!novo && antes === undefined) return;
      if (a !== antes) { this.dedos.set(e.pointerId, a); if (a) { this.apertar(a); if (navigator.vibrate && novo) navigator.vibrate(8); } this.juntar(); }
    };
    area.addEventListener("pointerdown", (e) => { e.preventDefault(); Som.ligar(); mudar(e, true); });
    area.addEventListener("pointermove", (e) => mudar(e, false));
    for (const ev of ["pointerup", "pointercancel", "pointerleave"]) area.addEventListener(ev, (e) => { if (this.dedos.delete(e.pointerId)) this.juntar(); });
    addEventListener("contextmenu", (e) => e.preventDefault());
    addEventListener("pointerdown", (e) => { if (e.pointerType !== "mouse") document.body.classList.add("com-toque"); Som.ligar(); }, true);
    if (matchMedia("(pointer: coarse)").matches) document.body.classList.add("com-toque");
  },
};
