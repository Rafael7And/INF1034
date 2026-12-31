// ===================== PEDAÇOS DE MAPA =====================
// Cada fase é uma fila de pedaços (a lista "pedacos" no config.js). Para criar uma fase, é só mudar a fila.
// A ÚLTIMA linha de cada pedaço é o chão: "_" é buraco. As outras ficam em cima do chão, de cima para baixo.
//   B caixa vazia   V caixa com vida   A caixa com pastel   G caixa com caldo de cana   L caixa com laser   D ovo do Caju   C moeda   K bandeira (salva o lugar)
//   S sapo   E burocrata   M cartazista   P panfleteiro   d drone   W motoqueiro
//   = plataforma   < plataforma que vai e vem   ^ plataforma que sobe e desce   x pedra que cai quando pisa
//   Q bondinho que atravessa o buraco com você em cima   Z terra remexida (o caramelo cava)   Y saída da passagem secreta
//   embaixo da terra: R rato   N barata   J jacaré   y escada para subir
//   no rio: [ começo   ] fim   p pedra   t tronco   r rampa   b burocrata de barco   s sapo de barco
//   T guarda-sol que joga para cima   O coisa que cai do alto (coco, vaso, pinha)
const PEDACOS = {
  inicio: ["                      ", "          CCC         ", "          BBB         ", "                      ", "                   B  ", "                      "],
  inicio2: ["                      ", "         CCC          ", "         B=B          ", "                      ", "              E       ", "                      "],
  inicio3: ["                      ", "                 d    ", "         ===          ", "                      ", "           CC    E    ", "                      "],
  ovo: ["                    ", "            CCC     ", "                    ", "                    ", "      D             ", "                    "],
  ovo2: ["              CC    ", "                    ", "      ====          ", "                    ", "        D       P   ", "                    "],
  primeiroSapo: ["                      ", "       CCC            ", "       BLB            ", "                      ", "             S      E ", "                      "],
  cocos: ["    O    O    O     ", "                    ", "           V        ", "                    ", "   C C  C C  C C  E ", "                    "],
  cocos2: ["   O   O   O   O   O  ", "                      ", "             V        ", "                      ", "     C   S   C   C    ", "                      "],
  buracos: ["                       ", "        CC       CC    ", "                       ", "                       ", "   B          S        ", "        __       __    "],
  buracos2: ["                         ", "       CC      CC        ", "                         ", "            B            ", "            B       E    ", "       ___    __      __ "],
  buracos3: ["                           ", "      CC      C      CC    ", "             ===           ", "                           ", "   BB      P             S ", "      ___    ____    __    "],
  caixas: ["                      ", "     C    C           ", "          V           ", "     B    G    B      ", "     B  E B  S B      ", "                      "],
  caixas2: ["                        ", "       CC      CC       ", "       BB      L        ", "    B      G       B    ", "    B  M   B   E   B  P ", "                        "],
  guardaSol: ["         CCC          ", "         ===          ", "                      ", "                      ", "    T           S     ", "                 __   "],
  guardaSol2: ["      CC      CC        ", "      ==      ===       ", "                   V    ", "                        ", "  T       T         E   ", "    ____     ____       "],
  bandeira: ["            ", "            ", "            ", "            ", "     K      ", "            "],
  escada: ["              CCC     ", "            =====     ", "                      ", "        ===           ", "   E         S    E   ", "                      "],
  escada2: ["               CCC        ", "            ======  d     ", "                          ", "       ===                ", "    S       M      P      ", "           ____           "],
  praia: ["                        ", "    CCC        CCC      ", "   =====      =====     ", "                        ", "     S      E     S     ", "         __          __ "],
  pontes: ["                        ", "     C  C  C   C  C     ", "                        ", "      <     <           ", "                     E  ", "    ____________        "],
  pontes2: ["                              ", "     C   C    C   C    C      ", "                  ^           ", "      <     <          =      ", "                           S  ", "    _____________________     "],
  feira: ["                          ", "       A        CC         ", "      ===      ====       ", "                          ", "   P      S   E      M    ", "                          "],
  corredor: ["     O     O     O     ", "                       ", "                       ", "                       ", "   E    S    M    B    ", "      __    __         "],
  final: ["                  ", "      CCC         ", "      BVB         ", "                  ", "   L         B    ", "                  "],
  motoqueiro: ["                          ", "        CCC      CCC      ", "                          ", "                          ", "  W                    E  ", "                          "],
  motoqueiro2: ["                              ", "       CC       CC            ", "       ==       ==            ", "                              ", "  W         E         W    P  ", "                              "],
  motoqueiro3: ["                              ", "       CC       CC     d      ", "       xx       xx            ", "                              ", "  W    S     W     M   W      ", "                              "],
  vasos: ["     O   O   O      ", "                    ", "                    ", "                    ", "   E  C C C C   P   ", "                    "],
  vasos2: ["   O  O     O  O      ", "                      ", "                      ", "                      ", "    C  M   C   E  C   ", "         __           "],
  telhado: ["          CC    CCC      ", "         ====  ====      ", "                         ", "    ===                  ", "       E       S     E   ", "            ___          "],
  telhado2: ["         CC  d   CC       ", "        ===     ===       ", "                          ", "   ===     <        ===   ", "                        P ", "      ________________    "],
  cartazes: ["                       ", "     CC       CC       ", "     BG       L        ", "                       ", "        M        M     ", "                       "],
  cartazes2: ["                        ", "    CC     G     CC     ", "    ==    ===    ==     ", "                        ", "      M     P  M     S  ", "         __         __  "],
  elevador: ["          CC   CC      ", "                       ", "        ^    ^   ===   ", "                       ", "    B              E   ", "      __________       "],
  elevador2: ["         C   C   C  d    ", "                         ", "       ^    ^    ^       ", "                         ", "   S                  E  ", "     ______________      "],
  elevador3: ["         C   C   C  d       ", "                            ", "       ^    x    ^    x     ", "                            ", "   P                      M ", "     ____________________   "],
  drones: ["       d       d       ", "    C     C      C     ", "         ===           ", "                       ", "   B         E      B  ", "               __      "],
  drones2: ["     d     d      d      ", "    C    C    C    C     ", "        ===   ===        ", "                         ", "     E      S      P     ", "      __        __       "],
  drones3: ["     d    d    d     d     ", "    C    C    C    C   C   ", "       xx   xx   xx        ", "                           ", "    M                    S ", "     __________________    "],
  quebra: ["                       ", "      C C C C C        ", "                       ", "      x x x x x        ", "   E                S  ", "     ____________      "],
  quebra2: ["                          ", "      C  C  C  C  C       ", "         x     x          ", "      x     x     x       ", "   S                   M  ", "     _______________      "],
  quebra3: ["                 d            ", "      C  C  xxx  C  C         ", "         x        x      A    ", "      x              x        ", "    P                      S  ", "     __________________       "],
  quebra4: ["                             ", "      C   C   C   C   C      ", "          x       x          ", "      x       x       x      ", "   M                      P  ", "     ____________________    "],
  tribunal: ["                       ", "        CCC            ", "       =====           ", "                       ", "    S    S    S    E   ", "                       "],
  tribunal2: ["          G    d         ", "         ===             ", "     S         S         ", "    ===       ===        ", "   E    S   M   S    P   ", "       __         __     "],
  passeata: ["                            ", "      CC     A      CC      ", "     ====   ===    ====     ", "                            ", "    M    P    M    E    S   ", "                            "],
  passeata2: ["           d       d         ", "      CC        L      CC    ", "     ====      ===    ====   ", "                             ", "   M   S   P    M   E   S  P ", "        __         __        "],
  troncos: ["                         ", "       C   C   C         ", "                         ", "       <      <          ", "    E                 P  ", "     _____________       "],
  troncos2: ["                             ", "      C   C   C   C   C      ", "           ^       ^         ", "       <       <       <     ", "    S                       E", "     ______________________  "],
  troncos3: ["                    d          ", "      C   C   C   C   C    C   ", "           ^        x    ^     ", "      <       <  x             ", "   M                         S ", "     _______________________   "],
  pinhas: ["   O  O  O     O  O  O   ", "                         ", "                         ", "                         ", "   S   C C   M   C C   E ", "           __            "],
  // Lapa, Maracanã e Pão de Açúcar
  arcos: ["        CCC       CCC        ", "       =====     =====       ", "                             ", "   ===       ===       ===   ", "  E       S       P        E ", "          ___        __      "],
  arcos2: ["      CCC   d    CCC          ", "      ===        ===    ===   ", "                              ", "  ===      ====       ==      ", "    S         E     M       S ", "       ____       __          "],
  bolas: ["   O   O    O   O     ", "                      ", "                      ", "                      ", "  C C  E  C C   S C C ", "                      "],
  bolas2: ["   O  O  O     O  O   ", "                      ", "          ===         ", "                      ", "   C   S  M    C  C   ", "         ___          "],
  torcida: ["                        ", "     CCC      CCC       ", "     BGB      BLB       ", "                        ", "   M     E      M    P  ", "                        "],
  torcida2: ["          d              ", "    CCC       CCC        ", "    ====     ====        ", "                         ", "  M    P   M     S    M  ", "         __         __   "],
  bondinho: ["                                    ", "        C  C  C     C  C  C         ", "                                    ", "      Q                             ", "  B                              G  ", "    ____________________________    "],
  bondinho2: ["                                        ", "        C  C  C  d  C  C  C  C          ", "                                        ", "      Q                                 ", "  G                                  B  ", "    ________________________________    "],
  bondinho3: ["               d         d                 ", "        C  C  C   C  C   C  C  C  C        ", "                                           ", "      Q                                    ", "  B                                     A  ", "    ___________________________________    "],
  // passagem secreta
  toca: ["              ", "              ", "              ", "              ", "       Z      ", "              "],
  saida: ["            ", "            ", "            ", "            ", "     Y      ", "            "],
  eInicio: ["                  ", "         CCC      ", "         CCC      ", "                  ", "              R   ", "                  "],
  eFim: ["                  ", "     CCCCC        ", "     CCCCC        ", "                  ", "              y   ", "                  "],
  eRatos: ["                          ", "      CCC       CCC       ", "      ===       ===       ", "                          ", "    R   C C R C C   R     ", "                          "],
  eRatos2: ["                            ", "     CC    CCC    CC        ", "     ==    BVB    ==        ", "                            ", "   R    R   C   R   C   R   ", "              __            "],
  ePoco: ["                          ", "     C  C  C  C  C        ", "                          ", "       ==    ===          ", "                      N   ", "     ______________       "],
  ePoco2: ["                              ", "     C  C  C  C  C  C  C      ", "                  ==          ", "      <      <                ", "                           R  ", "     ____________________     "],
  eBaratas: ["                         ", "     CCC       CCC       ", "                         ", "         ====            ", "      N    C  C   N      ", "                         "],
  eBaratas2: ["                            ", "    CCC    CCC     CCC      ", "           ===              ", "    ===            ===      ", "      N  R       N      N   ", "             ___            "],
  eJacare: ["                          ", "        CCCC              ", "       ======    CC       ", "                 GB       ", "     C  C J C  C  B       ", "                          "],
  eJacare2: ["                                ", "      CCC       CCCC            ", "      ===      ======    CC     ", "                                ", "    C  C J C  C  C  J  C  C     ", "             __                 "],
  // o rio das Cataratas
  rioInicio: ["              ", "              ", "              ", "              ", "     [        ", "              "],
  rioFim: ["                  ", "                  ", "                  ", "                  ", "         ]        ", "                  "],
  rioPedras: ["                                      ", "         C            C           C   ", "        C C          C C         C C  ", "                                      ", "  C C    p     C C    p     C C   p   ", "                                      "],
  rioPedras2: ["                                          ", "         C           C            C       ", "        C C         C C          C C      ", "                                          ", "         p           p       p     p      ", "                                          "],
  rioTroncos: ["                                     ", "                                     ", "      C      C       C       C       ", "                                     ", "   C     t       t       t      C C  ", "                                     "],
  rioTroncos2: ["                                          ", "                                          ", "     C C       C C       C C       C      ", "                                          ", "         t     p     t        t     p     ", "                                          "],
  rioBarcos: ["                                 ", "                                 ", "      CCC          CCC           ", "                                 ", "   C        b            b   C   ", "                                 "],
  rioBarcos2: ["                                       ", "                                       ", "      CC         CC         CC         ", "                                       ", "          b          s          b      ", "                                       "],
  rioRampa: ["              CCCCC          ", "            CC     CC        ", "           C         C       ", "                             ", "         r       p       C C ", "                             "],
  rioRampa2: ["            CCCCC             CCCC       ", "          CC  d  CC         CC    CC     ", "         C         C       C             ", "                                         ", "       r      p          r       t       ", "                                         "],
  rioDrones: ["        d        d         d      ", "                                  ", "      C C      C C       C C      ", "                                  ", "           p         t        p   ", "                                  "],
  rioChuva: ["    O    O    O     O    O     ", "                               ", "      C    C    C     C        ", "                               ", "           p          t        ", "                               "],
  rioCaixas: ["                              ", "                              ", "      C          C            ", "                              ", "      B   V      G      L     ", "                              "],
  rioTudo: ["         d                  d        O     O    ", "                                                ", "      C C       C       C C        C            ", "                                                ", "          p        b         t        p     t   ", "                                                "],
};
const COLUNAS_CHEFE = 26;            // tamanho da arena do chefe

// ---------- modo infinito: sorteia o lugar e os pedaços ----------
const SORTEIO = {
  facil: ["primeiroSapo", "cocos", "buracos", "caixas", "guardaSol", "escada", "praia", "cocos2", "feira", "vasos", "cartazes", "motoqueiro", "bolas"],
  medio: ["buracos2", "caixas2", "guardaSol2", "pontes", "corredor", "motoqueiro2", "vasos2", "telhado", "elevador", "drones", "quebra", "tribunal", "troncos", "pinhas", "arcos", "arcos2", "bolas2", "torcida", "bondinho"],
  dificil: ["buracos3", "escada2", "pontes2", "motoqueiro3", "telhado2", "cartazes2", "elevador2", "elevador3", "drones2", "drones3", "quebra2", "quebra3", "quebra4", "tribunal2", "passeata", "passeata2", "troncos2", "troncos3", "torcida2", "bondinho3"],
  rio: ["rioPedras", "rioPedras2", "rioTroncos", "rioTroncos2", "rioBarcos", "rioBarcos2", "rioRampa", "rioRampa2", "rioDrones", "rioChuva", "rioCaixas", "rioTudo"],
  porao: ["eRatos", "eRatos2", "ePoco", "ePoco2", "eBaratas", "eBaratas2", "eJacare", "eJacare2"],
};
function montarTrecho(n, anterior) {
  const tirar = (lista, q) => { const l = [...lista], r = []; while (r.length < q && l.length) r.push(l.splice(Math.floor(Math.random() * l.length), 1)[0]); return r; };
  const lugar = n === 1 ? FASES[0] : tirar(FASES.filter((f) => f.fundo !== anterior), 1)[0], rio = lugar.fundo === 7, chefe = n % 3 === 0;
  const misto = n <= 1 ? [5, 1, 0] : n <= 3 ? [3, 3, 0] : n <= 5 ? [1, 4, 2] : n <= 8 ? [0, 3, 4] : [0, 1, 7], meio = tirar([...tirar(SORTEIO.facil, misto[0]), ...tirar(SORTEIO.medio, misto[1]), ...tirar(SORTEIO.dificil, misto[2])], 9);
  let pedacos = ["inicio", ...meio], porao = null;
  if (rio) pedacos = ["inicio", "rioInicio", ...tirar(SORTEIO.rio, 6), "rioFim", ...meio.slice(0, 2)];
  else {
    if (n % 2 === 1) pedacos.splice(2, 0, "ovo");
    if (n === 2 || Math.random() < 0.35) { pedacos.splice(4, 0, "toca"); pedacos.splice(7, 0, "saida"); porao = ["eInicio", ...tirar(SORTEIO.porao, 3), "eFim"]; }
  }
  if (chefe) pedacos.push("final");
  return { ...lugar, pedacos, porao, dif: Math.min(1.9, 0.95 + n * 0.07), chefe: chefe ? { ...lugar.chefe, vida: Math.min(20, 6 + n) } : null, colunasFim: chefe ? COLUNAS_CHEFE : 16 };
}

function montarMapa(fase) {
  const m = { buracos: [], coisas: [], colunas: 0, marcos: [] };
  let col = 3;                                       // 3 quadrados livres no começo
  const colocar = (lista) => { for (const nome of lista) {
    const linhas = PEDACOS[nome], larg = Math.max(...linhas.map((l) => l.length));
    const chao = linhas[linhas.length - 1], n = linhas.length - 1;
    for (let c = 0; c < larg; c++) {
      if (chao[c] === "_" && chao[c - 1] !== "_") {
        let f = c; while (chao[f] === "_") f++;
        m.buracos.push({ x1: (col + c) * TAM, x2: (col + f) * TAM });
      }
      for (let l = 0; l < n; l++) {
        const letra = linhas[l][c] || " ", lin = 11 - n + l;
        if (letra === " " || (letra === "=" && linhas[l][c - 1] === "=")) continue;
        let tam = 1; if (letra === "=") while (linhas[l][c + tam] === "=") tam++;
        m.coisas.push({ letra, x: (col + c) * TAM, y: lin * TAM, tam });
      }
    }
    m.marcos.push({ nome, x: col * TAM });
    col += larg;
  } };
  colocar(fase.pedacos);
  m.arena = col * TAM;
  m.colunas = col + (fase.colunasFim || COLUNAS_CHEFE);
  m.fim = m.colunas * TAM;
  const acha = (l) => m.coisas.find((o) => o.letra === l);
  if (acha("[")) m.rio = { x1: acha("[").x, x2: acha("]").x };
  if (fase.porao) {                                  // a fase embaixo da terra fica bem longe, depois do fim, e só se chega nela pelo buraco
    col = m.colunas + 60; const x1 = col * TAM, antes = m.buracos.length; colocar(fase.porao);
    m.buracos.slice(antes).forEach((b) => (b.porao = true)); m.porao = { x1, x2: col * TAM };
  }
  return m;
}
