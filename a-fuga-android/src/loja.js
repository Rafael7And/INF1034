// ===================== LOJA =====================
// Aqui ficam as compras com MOEDAS DO JOGO e as funções vazias que depois serão ligadas ao Google Play.
const Loja = {
  comprarCor(id) {
    const c = CORES_CAJU[id], d = Salvar.dados;
    if (!d.cores.includes(id)) {
      if (d.moedas < c.preco) return false;
      d.moedas -= c.preco; d.cores.push(id);
    }
    d.cor = id; Salvar.gravar(); return true;
  },
  // --- para ligar ao Google Play depois (hoje não fazem nada) ---
  mostrarAnuncio(quando) { return Promise.resolve(false); },
  comprarComDinheiro(produto) { return Promise.resolve(false); },
};
