// ===================== PEDAÇOS DE MAPA =====================
// Cada fase é uma fila de pedaços (a lista "pedacos" no config.js). Para criar uma fase, é só mudar a fila.
// A ÚLTIMA linha de cada pedaço é o chão: "_" é buraco. As outras ficam em cima do chão, de cima para baixo.
//   B caixa vazia   V caixa com vida   A caixa com pastel   G caixa com caldo de cana   L caixa com laser   D ovo do Caju   C moeda   K bandeira (salva o lugar)
//   S sapo   E burocrata   M cartazista   P panfleteiro   d drone   W motoqueiro
//   = plataforma   < plataforma que vai e vem   ^ plataforma que sobe e desce   x pedra que cai quando pisa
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
};
const COLUNAS_CHEFE = 26;            // tamanho da arena do chefe

function montarMapa(fase) {
  const m = { buracos: [], coisas: [], colunas: 0, marcos: [] };
  let col = 3;                                       // 3 quadrados livres no começo
  for (const nome of fase.pedacos) {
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
  }
  m.arena = col * TAM;
  m.colunas = col + COLUNAS_CHEFE;
  m.fim = m.colunas * TAM;
  return m;
}
