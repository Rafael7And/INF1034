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

## Gerar o aplicativo Android

Precisa de Java 21 e do Android SDK (`platforms;android-36` e `build-tools;36.0.0`), com `ANDROID_HOME` apontando para ele.

1. `npm install` (só na primeira vez).
2. `npm run android`: refaz o `dist/` e copia para o projeto Android. Rode sempre que o jogo mudar.
3. `cd android && ./gradlew assembleDebug`: gera o app de teste em `app/build/outputs/apk/debug/`.

- A cada envio para a Google Play, aumente o `versionCode` em `android/app/build.gradle`.
- `CHAVE_TESTE` indica o arquivo da chave dos apps de teste, para um app novo instalar por cima do antigo. Nenhuma chave deve ir para o repositório.
- `python3 ferramentas/fazer_icone.py` refaz o ícone e a tela de abertura.
