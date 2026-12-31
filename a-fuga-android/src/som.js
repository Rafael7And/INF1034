// ===================== SOM =====================
// Efeitos e músicas são feitos na hora pelo aparelho (sem arquivos). As músicas são originais do jogo.
const Som = {
  ctx: null, saida: null, relogio: null, passo: 0, proxima: 0, faixa: null,
  ligar() {                                        // o navegador só deixa tocar depois do primeiro toque
    if (!this.ctx) {
      const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
      this.ctx = new C();
      this.saida = this.ctx.createDynamicsCompressor(); this.saida.connect(this.ctx.destination);
      this.volMusica = this.ctx.createGain(); this.volMusica.gain.value = 0.3; this.volMusica.connect(this.saida);
      const b = this.ctx.createBuffer(1, this.ctx.sampleRate / 2, this.ctx.sampleRate), d = b.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      this.ruido = b;
    }
    if (this.ctx.state === "suspended" && !document.hidden) this.ctx.resume().catch(() => {});
  },
  nota(f1, f2, dur, tipo = "square", vol = 0.12, quando = 0, destino) {
    const c = this.ctx, t = c.currentTime + quando, o = c.createOscillator(), g = c.createGain();
    o.type = tipo; o.frequency.setValueAtTime(f1, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f2), t + dur);
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
    o.connect(g); g.connect(destino || this.saida); o.start(t); o.stop(t + dur + 0.02);
  },
  chiado(dur, freq, vol = 0.2, quando = 0, destino, tipo = "bandpass") {
    const c = this.ctx, t = c.currentTime + quando, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = this.ruido; f.type = tipo; f.frequency.value = freq; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
    s.connect(f); f.connect(g); g.connect(destino || this.saida); s.start(t); s.stop(t + dur);
  },
  tocar(nome) {
    if (!this.ctx || !Salvar.dados.som || this.ctx.state !== "running") return;
    const n = (...a) => this.nota(...a), r = (...a) => this.chiado(...a);
    ({
      pulo: () => n(260, 620, 0.16, "square", 0.07), puloCaju: () => { n(170, 480, 0.2, "sawtooth", 0.08); r(0.1, 700, 0.1); },
      soco: () => r(0.09, 1400, 0.25), acerto: () => { r(0.12, 500, 0.4); n(220, 70, 0.14, "square", 0.12); },
      moeda: () => { n(988, 988, 0.07, "square", 0.06); n(1319, 1319, 0.22, "square", 0.06, 0.07); },
      lingua: () => n(300, 900, 0.14, "sawtooth", 0.08), engolir: () => { n(500, 110, 0.18, "sine", 0.3); n(140, 260, 0.12, "sine", 0.25, 0.17); },
      caixa: () => { r(0.16, 900, 0.4); r(0.1, 300, 0.4, 0.03); }, dano: () => n(420, 90, 0.35, "sawtooth", 0.14),
      fogo: () => { r(0.3, 600, 0.35); n(300, 90, 0.25, "sawtooth", 0.06); }, laser: () => n(1500, 220, 0.16, "square", 0.08),
      ovo: () => [523, 659, 784].forEach((f, i) => n(f, f, 0.12, "triangle", 0.2, i * 0.08)), montar: () => { n(200, 520, 0.14, "sawtooth", 0.1); n(300, 760, 0.2, "sawtooth", 0.1, 0.12); },
      item: () => [659, 784, 1047].forEach((f, i) => n(f, f, 0.1, "square", 0.07, i * 0.06)), bandeira: () => [523, 784, 1047].forEach((f, i) => n(f, f, 0.18, "square", 0.07, i * 0.1)),
      mola: () => n(180, 900, 0.28, "triangle", 0.25), buzina: () => { n(440, 440, 0.16, "square", 0.09); n(440, 440, 0.3, "square", 0.09, 0.22); },
      pancada: () => { r(0.35, 120, 0.9, 0, null, "lowpass"); n(110, 35, 0.35, "sine", 0.5); }, chefe: () => [147, 139, 131, 98].forEach((f, i) => n(f, f, 0.24, "sawtooth", 0.13, i * 0.2)),
      vitoria: () => [523, 659, 784, 1047, 784, 1047].forEach((f, i) => n(f, f, 0.2, "square", 0.09, i * 0.13)), preso: () => [392, 330, 262, 196].forEach((f, i) => n(f, f * 0.97, 0.3, "triangle", 0.25, i * 0.22)),
      latido: () => [0, 0.17].forEach((q) => { n(520, 190, 0.1, "sawtooth", 0.13, q); r(0.07, 900, 0.2, q); }), botao: () => n(660, 880, 0.07, "square", 0.05),
    })[nome]?.();
  },
  // ---------- música: baixo + acordes no contratempo + melodia + batida ----------
  musica(tipo, tom = 0) {                          // tipo: "fase", "chefe" ou null (parar)
    this.faixa = tipo && {
      bpm: tipo === "chefe" ? 156 : 122 + Math.abs(tom), tom,
      acordes: tipo === "chefe" ? [[45, 0], [46, 1], [45, 0], [43, 1]] : tom < 0 ? [[45, 0], [41, 1], [38, 0], [40, 1]] : [[48, 1], [45, 0], [50, 0], [43, 1]],
      mel: tipo === "chefe" ? [0, , 0, 3, , 0, 6, , 7, , 6, 3, , 0, , -2] : tom < 0 ? [12, , , 7, , , 3, , 5, , 7, , , , 3, ,] : [12, , 7, , 4, , 7, 9, , 7, , 4, 2, , 4, ,],
      mel2: tipo === "chefe" ? [12, 11, 12, , 7, , 6, , 3, , 0, , 6, , 7, ,] : [16, , 14, 12, , 9, , 7, , , 9, 12, , , , ,], tipo,
    };
    this.passo = 0; if (this.ctx) this.proxima = this.ctx.currentTime + 0.1;
    if (!this.relogio) this.relogio = setInterval(() => this.agendar(), 60);
  },
  agendar() {
    const F = this.faixa; if (!F || !this.ctx || !Salvar.dados.musica || this.ctx.state !== "running") return;
    if (this.proxima < this.ctx.currentTime - 0.3) this.proxima = this.ctx.currentTime + 0.05;
    const hz = (m) => 440 * 2 ** ((m + F.tom - 69) / 12), dur = 15 / F.bpm;
    while (this.proxima < this.ctx.currentTime + 0.2) {
      const q = this.proxima - this.ctx.currentTime, p = this.passo % 16, comp = Math.floor(this.passo / 16), [raiz, maior] = F.acordes[comp % 4], V = this.volMusica;
      if ([0, 3, 6, 8, 11, 14].includes(p)) this.nota(hz(raiz - 12 + (p === 6 || p === 14 ? 7 : 0)), hz(raiz - 12 + (p === 6 || p === 14 ? 7 : 0)), dur * 2, "triangle", 0.5, q, V);
      if ([2, 5, 10, 13].includes(p)) for (const i of [12, maior ? 16 : 15, 19]) this.nota(hz(raiz + i), hz(raiz + i), dur * 1.4, "square", 0.06, q, V);
      const m = (Math.floor(comp / 4) % 2 ? F.mel2 : F.mel)[p];
      if (m !== undefined && comp % 8 !== 7) { const s = raiz + 12 + (!maior && m % 12 === 4 ? m - 1 : m); this.nota(hz(s), hz(s), dur * 2.2, "square", 0.1, q, V); }
      if (p % 4 === 0) this.nota(130, 45, 0.12, "sine", 0.7, q, V);
      if (p === 4 || p === 12) this.chiado(0.12, 1900, 0.35, q, V);
      this.chiado(0.03, 8000, p % 4 === 2 ? 0.25 : 0.11, q, V, "highpass");
      this.passo++; this.proxima += dur * (p % 2 ? 0.92 : 1.08);   // um balanço de samba
    }
  },
  pausar(sim) { if (!this.ctx) return; if (sim) this.ctx.suspend().catch(() => {}); else this.ligar(); },
};
