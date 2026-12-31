// ===================== SALVAR =====================
// Tudo que o jogo guarda no celular passa por aqui (moedas, fases abertas, estrelas, recordes).
const Salvar = {
  chave: "a-fuga-1",
  dados: { moedas: 0, fases: 1, estrelas: {}, recordes: {}, cor: "brasil", cores: ["brasil"], itens: {}, som: true, musica: true, botoes: true },
  ler() { try { Object.assign(this.dados, JSON.parse(localStorage.getItem(this.chave) || "{}")); } catch (e) { /* sem memória: joga sem salvar */ } },
  gravar() { try { localStorage.setItem(this.chave, JSON.stringify(this.dados)); } catch (e) { /* idem */ } },
};
Salvar.ler();
