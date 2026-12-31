// ===================== SALVAR =====================
// Tudo que o jogo guarda no celular passa por aqui (moedas, fases abertas, estrelas, recordes).
const Salvar = {
  chave: "a-fuga-1",
  dados: { versao: 2, moedas: 0, fases: 1, estrelas: {}, recordes: {}, cor: "brasil", cores: ["brasil"], itens: {}, som: true, musica: true, botoes: true },
  // o jogo tinha 5 fases e passou a ter 9: leva estrelas, recordes e fases abertas para os lugares novos
  atualizar(d) {
    if (d.versao || !d.fases) return d;
    const novo = [0, 4, 5, 6, 8], muda = (o = {}) => Object.fromEntries(Object.entries(o).map(([k, v]) => [novo[k], v]));
    d.estrelas = muda(d.estrelas); d.recordes = muda(d.recordes); d.fases = novo[Math.min(d.fases, 5) - 1] + 1; d.versao = 2; return d;
  },
  ler() { try { Object.assign(this.dados, this.atualizar(JSON.parse(localStorage.getItem(this.chave) || "{}"))); } catch (e) { /* sem memória: joga sem salvar */ } },
  gravar() { try { localStorage.setItem(this.chave, JSON.stringify(this.dados)); } catch (e) { /* idem */ } },
};
Salvar.ler();
