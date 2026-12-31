// ===================== CONFIGURAÇÃO =====================
// Os números do jogo ficam aqui. Para deixar mais fácil ou mais difícil, mexa neste arquivo.
// As medidas são em "unidades": a tela tem sempre 600 de altura, em qualquer celular.
const ALTURA = 600;
const TAM = 48;                 // cada letra do mapa é um quadrado de 48
const CHAO = 528;               // altura do chão (11 linhas x 48)

const JOGADOR = {
  vel: 290, velMontado: 335, velTurbo: 470,
  pulo: 805, puloMontado: 850, gravidade: 2100,
  caldo: 8, velCaldo: 1.32,     // caldo de cana: quantos segundos dura e quanto aumenta a velocidade
  vidas: 3, invencivel: 1.6,    // segundos sem levar dano depois de apanhar
  soco: 0.3, alcanceSoco: 46,
  lingua: 0.17, alcanceLingua: 250,   // tempo de ida e distância da linguada
  tirosLaser: 8,
};
const CHEFE = {
  ritmo: 0.82,                  // velocidade dos ataques (1 = como era na primeira versão)
  bravo: 1.2,                   // quanto acelera quando perde metade da vida
  descanso: 1.5,                // segundos parado depois de atacar: a hora de bater nele
  ajuda: 0.12,                  // a cada vez que a pessoa é presa, ele começa com menos vida (até 3 vezes)
};
const PONTOS = { sapo: 30, burocrata: 10, cartazista: 20, panfleteiro: 20, drone: 30, patriota: 22, laser: 22, moeda: 5, chefe: 1000 };

// tamanho dos quadros de animação (sai do ferramentas/preparar_artes.py)
const FOLHAS = {
  sapo_toga: [266, 184], burocrata: [253, 196], cartazista: [322, 258], panfleteiro: [315, 204],
  patriota: [360, 249], megafone: [463, 309], fiscal: [483, 320], juiz: [372, 343],
};

// l/a = largura e altura da área de colisão
const TIPOS = {
  sapo:        { folha: "sapo_toga",   l: 54, a: 88,  vida: 1, vel: 55,  recarga: 2.5, falas: ["Objeção!", "Silêncio no tribunal!", "Está em sigilo!", "Data venia!", "Indeferido!", "Ordem na lagoa!", "Croac! Próximo caso!"] },
  burocrata:   { folha: "burocrata",   l: 44, a: 98,  vida: 1, vel: 90,  recarga: 2.6, falas: ["Cadê o protocolo?", "Falta um carimbo!", "Preencha o formulário!"] },
  cartazista:  { folha: "cartazista",  l: 48, a: 132, vida: 1, vel: 80,  recarga: 2.2, falas: ["Fora daqui!", "Acorda, Brasil!", "Vem pra rua!"] },
  panfleteiro: { folha: "panfleteiro", l: 46, a: 100, vida: 1, vel: 70,  recarga: 2.8, falas: ["Olha o panfleto!", "Leva dois!", "É de graça!"] },
  drone:       { l: 74, a: 44, vida: 1, vel: 95, recarga: 2.3, falas: [] },
  patriota:    { folha: "patriota",    l: 46, a: 110, vida: 1, vel: 200, falas: [] },
};

// o que vai escrito nas plaquinhas (o \n pula de linha) e onde fica a placa em cada quadro da folha: x, y, largura, altura, inclinação
const PLACAS = {
  patriota: { cor: "#0c6b34", frases: ["EU\nAUTORIZO!", "ANISTIA\nJÁ!", "VAI,\nCAJU!"],
    lugar: [[245, 53, 90, 57, 0.14], [250, 55, 90, 56, 0.14], [245, 54, 91, 56, 0.14], [205, 37, 82, 47, -0.31], [311, 120, 77, 56, 0.14], [249, 51, 92, 58, 0.15]] },
  cartazista: { cor: "#8a1c14", frases: ["GOLPE\nNÃO!", "SEM\nANISTIA!", "NÃO SÃO APENAS\n20 CENTAVOS!", "VEM PRA\nRUA!"],
    lugar: [[166, 40, 130, 52, 0], [171, 40, 130, 52, 0], [164, 40, 129, 52, 0], [102, 70, 103, 49, -0.5], [261, 94, 108, 53, 0], [166, 41, 128, 51, 0]] },
};

const AVISO_MOTO = 1.6;          // segundos entre o "!" com a buzina e a chegada do motoqueiro

// o que o Caju ganha quando engole cada um
const PODER_DO = { sapo: "fogo", burocrata: "escudo", cartazista: "turbo", panfleteiro: "turbo", drone: "helice" };
const NOME_PODER = { fogo: "BOLA DE FOGO!", escudo: "ESCUDO!", turbo: "TURBO!", helice: "PULO NO AR!" };

// chefe.vida = quantos golpes ele aguenta (pisar na cabeça vale 2)
// dif = dificuldade: multiplica a velocidade e a pressa dos inimigos
const FASES = [
  { nome: "Calçadão de Copacabana", cidade: "Rio de Janeiro", obra: "BURACOS DO RIO", dif: 1, buraco: "rua", barra: "madeira", cai: "coco", clima: "mar", tom: 0,
    pedacos: ["inicio", "ovo", "primeiroSapo", "bandeira", "cocos", "buracos", "caixas", "guardaSol", "bandeira", "escada", "praia", "cocos2", "pontes", "bandeira", "feira", "guardaSol2", "corredor", "bandeira", "final"],
    chefe: { nome: "GENERAL RACHADINHA", folha: "megafone", altura: 170, l: 90, a: 150, vida: 6, tiro: "BLÁ!", ataques: ["tiro", "salto", "tiro", "investida"], falas: ["ATENÇÃO, POVO!", "EU FALO MAIS ALTO!", "ISSO É UM ABSURDO!"] } },
  { nome: "Ruas de São Paulo", cidade: "São Paulo", obra: "BURACOS DE SAMPA", dif: 1.12, buraco: "rua", barra: "concreto", cai: "vaso", clima: "sol", tom: 2,
    pedacos: ["inicio2", "motoqueiro", "vasos", "ovo", "bandeira", "telhado", "buracos2", "cartazes", "bandeira", "elevador", "motoqueiro2", "caixas2", "drones", "bandeira", "telhado2", "quebra", "vasos2", "passeata", "bandeira", "final"],
    chefe: { nome: "FISCAL DO PEDÁGIO", folha: "fiscal", altura: 176, l: 90, a: 156, vida: 11, tiro: "TAXA!", ataques: ["leque", "investida", "tiro", "chuva"], cai: "pedra", falas: ["Cadê o comprovante?", "Taxa extra!", "Volte amanhã."] } },
  { nome: "Madrugada na cidade", cidade: "São Paulo", obra: "BURACOS DE SAMPA", dif: 1.24, buraco: "rua_n", barra: "concreto", cai: "vaso", clima: "chuva", tom: -3,
    pedacos: ["inicio3", "drones", "quebra", "ovo", "bandeira", "motoqueiro2", "elevador2", "tribunal", "bandeira", "telhado2", "vasos2", "pontes2", "cartazes2", "bandeira", "ovo2", "quebra2", "motoqueiro3", "drones2", "passeata", "bandeira", "final"],
    chefe: { nome: "SAPO-MOR", folha: "sapo_toga", altura: 190, l: 110, a: 160, vida: 14, tiro: "CROAC!", ataques: ["salto", "salto", "leque", "chuva"], cai: "esfera", falas: ["EU ENGULO VOCÊ!", "CROAC! ORDEM!", "SESSÃO SECRETA!"] } },
  { nome: "Estrada do Paraná", cidade: "Paraná", obra: "BURACOS DO PARANÁ", dif: 1.36, buraco: "terra", barra: "tronco", cai: "pinha", clima: "folhas", tom: 5,
    pedacos: ["inicio2", "troncos", "pinhas", "ovo", "bandeira", "buracos3", "quebra2", "tribunal", "bandeira", "troncos2", "cartazes2", "elevador2", "drones2", "bandeira", "ovo2", "pontes2", "escada2", "quebra3", "passeata2", "bandeira", "final"],
    chefe: { nome: "REI DO PANFLETO", folha: "panfleteiro", altura: 176, l: 84, a: 154, vida: 17, tiro: "LEIA!", ataques: ["leque", "chuva", "investida", "leque"], cai: "pinha", falas: ["LEVA MIL!", "PAPEL NÃO FALTA!", "SÓ MAIS UM!"] } },
  { nome: "Fronteira da Argentina", cidade: "Foz do Iguaçu", obra: "BURACOS DA FRONTEIRA", dif: 1.5, buraco: "terra_n", barra: "pedra", cai: "pedra", clima: "vagalumes", tom: -5,
    pedacos: ["inicio3", "tribunal", "quebra2", "ovo", "bandeira", "troncos2", "drones2", "buracos3", "passeata", "bandeira", "elevador3", "cartazes2", "quebra3", "pontes2", "bandeira", "ovo2", "tribunal2", "troncos3", "drones3", "bandeira", "passeata2", "quebra4", "bandeira", "final"],
    chefe: { nome: "JUIZ DA TOGA CABEÇA DE OVO", folha: "juiz", altura: 180, l: 96, a: 156, vida: 21, tiro: "FAKE!", ataques: ["salto", "tiro", "chuva", "investida", "leque"], cai: "esfera", falas: ["FAKE NEWS!", "ESTADO DEMOCRÁTICO!", "JURISDIQUÊS!"] } },
];

// itens à venda na loja: ficam guardados e são usados na fase com um botão (no máximo 9 de cada)
const MAX_ITENS = 9;
const ITENS_LOJA = {
  pastel: { nome: "Pastel", preco: 40, efeito: "Recupera 2 vidas" },
  caldo: { nome: "Caldo de cana", preco: 25, efeito: `Corre mais por ${JOGADOR.caldo} segundos` },
};

// cores do Caju à venda na loja (com moedas do jogo): [corpo, sombra do corpo, crista], do escuro ao claro
const CORES_CAJU = {
  brasil: { nome: "Brasileiro", preco: 0, mostra: "#14a04e" },
  brasa: { nome: "Brasa", preco: 150, mostra: "#d8402c", mapa: [["#3c0a12", "#66121a", "#92201c", "#c43a26", "#ec6a3a", "#ffb482"], ["#2a060e", "#460c14", "#661616", "#8a281c", "#a83c26", "#c25434"], ["#7a4a08", "#a87010", "#d29a1c", "#f2c234", "#ffe066", "#fff4b0"]] },
  acai: { nome: "Açaí", preco: 300, mostra: "#7a44c8", mapa: [["#1e0c46", "#341a6e", "#50309a", "#7448c4", "#9c74e6", "#d6baff"], ["#140832", "#24124c", "#38226e", "#4c3288", "#6444a4", "#7a5abc"], ["#6e0c3c", "#a01654", "#cc2a70", "#ee4c90", "#ff86b6", "#ffc4dc"]] },
  ouro: { nome: "Ouro", preco: 600, mostra: "#eeb42c", mapa: [["#5a2c08", "#8a4a0c", "#bc7614", "#e8aa28", "#ffd45c", "#fff2b0"], ["#3c1c06", "#5e3008", "#844e0e", "#a86c18", "#c48826", "#dca23c"], ["#4c0c10", "#7c1418", "#ae2024", "#da3a34", "#f86c58", "#ffb09c"]] },
};
const RAMPAS_CAJU = [["#053a2a", "#07583a", "#0c7c46", "#14a04e", "#46c45e", "#a4ee8c"], ["#032a20", "#05402e", "#085a38", "#0c7440", "#148a48", "#249c50"], ["#0e1f66", "#163492", "#2050c4", "#3478ec", "#6aa8ff", "#bcdcff"]];
