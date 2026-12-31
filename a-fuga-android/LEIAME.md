# A FUGA para Android

O jogo novo, feito a partir da versão 2.0 em Python (que continua intacta em `g3 jogo/`).

- `index.html`: abre o jogo. Precisa de um servidor simples: `python3 -m http.server` nesta pasta.
- `src/config.js`: números fáceis de mudar (velocidade, vida, dificuldade, preço das cores, ordem das fases).
- `src/fases.js`: os pedaços de mapa, desenhados com letras.
- `src/jogo.js`: herói, Caju, inimigos, chefes e van.
- `src/telas.js` e `src/estilo.css`: menus e botões.
- `src/loja.js`: troca de moedas do jogo por cores do Caju. As funções de anúncio e de compra com dinheiro existem, mas estão vazias e desligadas.
- `arte/`: imagens prontas. `ferramentas/` tem os programas que geram essas imagens.
- `npm run build`: copia o jogo para `dist/`, a pasta usada pelo aplicativo.
- `npm test`: confere se todo buraco dá para atravessar.
- `node testes/robo.js 0 h`: um robô joga a fase 1 a pé (`m` no lugar de `h` joga montado no Caju).

Teclado: setas andam, Espaço pula, Z ataca, X usa o poder, P pausa.
