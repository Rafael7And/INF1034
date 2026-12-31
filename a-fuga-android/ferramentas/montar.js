// Copia só o que o jogo usa para a pasta dist/ (é ela que vai para dentro do aplicativo).
const fs = require("fs"), path = require("path");
const raiz = path.join(__dirname, ".."), saida = path.join(raiz, "dist");
fs.rmSync(saida, { recursive: true, force: true });
for (const item of ["index.html", "src", "lib", "arte"]) fs.cpSync(path.join(raiz, item), path.join(saida, item), { recursive: true });
console.log("Pronto: jogo copiado para dist/");
