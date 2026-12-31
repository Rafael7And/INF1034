# A FUGA para Android

O jogo novo, feito a partir da versão 2.0 em Python (que continua intacta em `g3 jogo/`).

- `index.html`: abre o jogo. Precisa de um servidor simples: `python3 -m http.server` nesta pasta.
- `src/config.js`: números fáceis de mudar (velocidade, vida, dificuldade, preço das cores, ordem das fases).
- `src/fases.js`: os pedaços de mapa, desenhados com letras.
- `src/jogo.js`: herói, Caju, inimigos, chefes e van.
- `src/telas.js` e `src/estilo.css`: menus e botões.
- `src/loja.js`: troca de moedas do jogo por itens e cores do Caju. As funções de anúncio e de compra com dinheiro existem, mas estão vazias e desligadas.
- `arte/`: imagens prontas. `ferramentas/` tem os programas que geram essas imagens.
- `npm run build`: copia o jogo para `dist/`, a pasta usada pelo aplicativo.
- `npm test`: confere se todo buraco dá para atravessar.
- `node testes/robo.js 0 h`: um robô joga a fase 1 a pé (`m` no lugar de `h` joga montado no Caju).

São 9 fases com chefe, o mapa da viagem entre elas e o modo infinito (`montarTrecho`, em `src/fases.js`, sorteia os pedaços). No robô, um número negativo joga o infinito (`-2 h` = trecho 2) e um `p` no fim joga a fase embaixo da terra.

Par ou ímpar: antes da luta, a pessoa escolhe par ou ímpar e um número de 0 a 10. O número do chefe é sorteado no começo da fase e fica escrito numa tabuinha no meio dela (`esconderPista`, em `src/jogo.js`). O prêmio muda em `PAR`, no `src/config.js`.

Teclado: setas andam, Espaço pula, Z ataca, X usa o poder, C chama o caramelo, 1 a 4 usam os itens, P pausa.
