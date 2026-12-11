#NAO FINALIZADO

# Atividade 10 - Histogramas no Pygame
# Três histogramas, cada um com uma lista e uma quantidade de faixas diferente:
import random
import pygame

pygame.init()

LARGURA, ALTURA = 850, 600
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Histogramas no Pygame")
relogio = pygame.time.Clock()
fonte = pygame.font.Font(None, 24)
fonte_titulo = pygame.font.Font(None, 32)

BRANCO = (255, 255, 255)
CINZA = (70, 70, 70)
VERMELHO = (255, 100, 100)


# ---------- funções de cálculo ----------

def contar_faixas(lista_nums, qnt_faixas):
    # essa é a função conta quantos números caem em cada faixa
    maior_num = max(lista_nums)
    menor_num = min(lista_nums)
    amplitude = maior_num - menor_num
    # aqui, mas sobrava um pedaço no final e
    # alguns números ficavam sem faixa. Com / (float) fecha certinho
    tam_faixa = amplitude / qnt_faixas

    lista_qnt_por_faixa = [0] * qnt_faixas

    for num in lista_nums:
        if num == maior_num:
            # o maior número é o limite de cima da última faixa e o "<" deixava ele
            # de fora, então eu coloco ele direto na última
            lista_qnt_por_faixa[-1] += 1
        else:
            for j in range(qnt_faixas):
                lim_inf = menor_num + tam_faixa * j
                lim_sup = lim_inf + tam_faixa
                if lim_inf <= num < lim_sup:
                    lista_qnt_por_faixa[j] += 1
                    break  # já achei a faixa, não precisa olhar as outras

    # guardo os limites pra escrever embaixo do gráfico (eixo x)
    limites = []
    for j in range(qnt_faixas + 1):
        limites.append(menor_num + tam_faixa * j)

    return lista_qnt_por_faixa, limites


def sortear_contagens(total, qnt_faixas):
    # sorteia quantos números vão em cada faixa, sem a soma passar do total
    contagens = []
    sobrou = total
    for i in range(qnt_faixas):
        qnt = random.randint(0, sobrou)  # não pode sortear mais do que sobrou
        contagens.append(qnt)
        sobrou = sobrou - qnt
    random.shuffle(contagens)  # embaralha pra primeira faixa não ficar sempre maior
    return contagens


def gerar_cores(qnt_faixas):
    # uma cor aleatória pra cada faixa. Começo do 60 pra não sair cor escura
    # que some no fundo preto
    cores = []
    for i in range(qnt_faixas):
        cor = (random.randint(60, 255), random.randint(60, 255), random.randint(60, 255))
        cores.append(cor)
    return cores


def formatar(valor):
    # se for inteiro mostra sem casa decimal (100 em vez de 100.0)
    if valor == int(valor):
        return str(int(valor))
    return str(round(valor, 1))


# ---------- funções de desenho ----------

def escrever(texto, x, y, cor=BRANCO, fonte_usada=fonte):
    # escreve o texto com o canto esquerdo em (x, y)
    img = fonte_usada.render(texto, True, cor)
    tela.blit(img, (x, y))

def escrever_centro(texto, x, y, cor=BRANCO, fonte_usada=fonte):
    # igual ao de cima, mas o x é o meio do texto
    img = fonte_usada.render(texto, True, cor)
    tela.blit(img, (x - img.get_width() / 2, y))

def desenhar_histograma(titulo, contagens, limites, cores):
    # onde ficam os eixos: (ox, oy) é o cantinho de baixo à esquerda
    ox = 90
    oy = 480
    larg_graf = 760
    alt_graf = 340

    qnt_faixas = len(contagens)
    maior = max(contagens)
    if maior == 0:
        maior = 1  # evita dividir por zero se todas as contagens forem 0
    larg_barra = larg_graf / qnt_faixas

    escrever_centro(titulo, LARGURA / 2, 25, BRANCO, fonte_titulo)

    # eixo y: linha de grade + número. O passo é pra não encher de número
    # quando a contagem é grande (dá no máximo uns 8 números)
    passo = maior // 8 + 1
    for v in range(0, maior + 1, passo):
        y = oy - v / maior * alt_graf
        pygame.draw.line(tela, CINZA, (ox, y), (ox + larg_graf, y), 1)
        pygame.draw.line(tela, BRANCO, (ox - 5, y), (ox, y), 1)
        escrever(str(v), ox - 25, y - 8)

    # barras, uma por faixa e uma do lado da outra (sem espaço, que é o que
    # diferencia histograma de gráfico de barras)
    for j in range(qnt_faixas):
        altura = contagens[j] / maior * alt_graf
        x = ox + j * larg_barra
        pygame.draw.rect(tela, cores[j], (x, oy - altura, larg_barra, altura))
        pygame.draw.rect(tela, (0, 0, 0), (x, oy - altura, larg_barra, altura), 1)
        escrever_centro(str(contagens[j]), x + larg_barra / 2, oy - altura - 18)

    # eixo x: uma marquinha em cada limite de faixa. Se tiver faixa demais
    # eu pulo algumas pra não escrever um número em cima do outro
    pulo = len(limites) // 10 + 1
    for k in range(0, len(limites), pulo):
        x = ox + k * larg_barra
        pygame.draw.line(tela, BRANCO, (x, oy), (x, oy + 5), 1)
        escrever_centro(formatar(limites[k]), x, oy + 10)

    # os dois eixos (desenho por último pra ficarem por cima das barras)
    pygame.draw.line(tela, BRANCO, (ox, oy), (ox + larg_graf, oy), 2)
    pygame.draw.line(tela, BRANCO, (ox, oy), (ox, oy - alt_graf), 2)

    escrever_centro("valores", ox + larg_graf / 2, oy + 35)
    escrever("quantidade", 10, oy - alt_graf - 25)


# ---------- dados dos histogramas 1 e 2 ----------

# Histograma 1: 60 números aleatórios (pedia pelo menos 50), 6 faixas
FAIXAS_1 = 6
lista1 = []
for i in range(60):
    lista1.append(random.randint(0, 200))
cont1, lim1 = contar_faixas(lista1, FAIXAS_1)
cores1 = gerar_cores(FAIXAS_1)

# Histograma 2: lista estática da sala, 5 faixas.
# Os limites eu tiro da lista, mas a contagem é sorteada (soma <= 15)
FAIXAS_2 = 5
lista2 = [100, 120, 130, 120, 150, 100, 160, 200, 190, 110, 115, 125, 135, 170, 130]
lixo, lim2 = contar_faixas(lista2, FAIXAS_2)  # só quero os limites, a contagem eu não uso
cont2 = sortear_contagens(len(lista2), FAIXAS_2)
cores2 = gerar_cores(FAIXAS_2)

# Histograma 3: ainda não existe, depende do que o usuário digitar
cont3 = []
lim3 = []
cores3 = []
faixas3 = 0
nums_digitados = []


# ---------- programa principal ----------

tela_atual = 0      # 0, 1 ou 2: qual histograma está na tela
etapa = "numeros"   # no histograma 3: "numeros" -> "faixas" -> "pronto"
texto = ""          # o que o usuário está digitando
mensagem = ""       # mensagem de erro

rodando = True
while rodando:

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

        if evento.type == pygame.KEYDOWN:

            # setas trocam de histograma. O % 3 faz voltar pro primeiro
            if evento.key == pygame.K_RIGHT:
                tela_atual = (tela_atual + 1) % 3
            elif evento.key == pygame.K_LEFT:
                tela_atual = (tela_atual - 1) % 3

            # a parte de digitar só vale na tela 3 e antes do gráfico ficar pronto
            elif tela_atual == 2 and etapa != "pronto":

                if evento.key == pygame.K_BACKSPACE:
                    texto = texto[:-1]  # tira a última letra

                elif evento.key == pygame.K_RETURN:
                    mensagem = ""

                    if etapa == "numeros":
                        # transforma o texto numa lista de números (aceita vírgula também)
                        nums_digitados = []
                        for pedaco in texto.split():
                            try:
                                nums_digitados.append(float(pedaco.replace(",", ".")))
                            except ValueError:
                                mensagem = "Digite só números separados por espaço."
                        if mensagem == "" and max(nums_digitados, default=0) == min(nums_digitados, default=0):
                            mensagem = "Digite pelo menos 2 números diferentes."
                        if mensagem == "":
                            etapa = "faixas"
                            texto = ""

                    else:  # etapa == "faixas"
                        try:
                            faixas3 = int(texto)
                        except ValueError:
                            faixas3 = 0
                        if faixas3 < 1:
                            mensagem = "Digite um número inteiro maior que 0."
                        elif faixas3 == FAIXAS_1 or faixas3 == FAIXAS_2:
                            mensagem = "Tem que ser diferente de " + str(FAIXAS_1) + " e " + str(FAIXAS_2) + "."
                        else:
                            cont3, lim3 = contar_faixas(nums_digitados, faixas3)
                            cores3 = gerar_cores(faixas3)
                            etapa = "pronto"

                else:
                    # evento.unicode é o caractere da tecla. Só deixo passar o que faz sentido
                    if evento.unicode != "" and evento.unicode in "0123456789.,- ":
                        texto = texto + evento.unicode

    # desenho
    tela.fill((20, 20, 30))

    if tela_atual == 0:
        desenhar_histograma("1) Aleatória (" + str(len(lista1)) + " números, " + str(FAIXAS_1) + " faixas)",
                            cont1, lim1, cores1)
    elif tela_atual == 1:
        desenhar_histograma("2) Estática com contagem sorteada (" + str(sum(cont2)) + " de " + str(len(lista2)) +
                            ", " + str(FAIXAS_2) + " faixas)", cont2, lim2, cores2)
    else:
        if etapa == "pronto":
            desenhar_histograma("3) Digitada (" + str(len(nums_digitados)) + " números, " + str(faixas3) + " faixas)",
                                cont3, lim3, cores3)
        else:
            escrever_centro("3) Histograma digitado por você", LARGURA / 2, 120, BRANCO, fonte_titulo)
            if etapa == "numeros":
                escrever("Digite os números separados por espaço e aperte ENTER:", 100, 220)
            else:
                escrever("Quantas faixas? (diferente de " + str(FAIXAS_1) + " e " + str(FAIXAS_2) + ") ENTER:", 100, 220)
            pygame.draw.rect(tela, BRANCO, (100, 260, 700, 40), 2)  # caixinha de texto
            escrever(texto, 110, 271)
            escrever(mensagem, 100, 320, VERMELHO)

    escrever_centro("setas esquerda/direita trocam de histograma", LARGURA / 2, 565)

    pygame.display.flip()
    relogio.tick(30)

pygame.quit()


# 
# lista_nums = [
#     100, 120, 130, 120, 150, 100, 160, 200,
#     190, 110, 115, 125, 135, 170, 130
# ]

# maior_num = max(lista_nums)
# menor_num = min(lista_nums)

# qnt_faixas = 5
# amplitude = maior_num - menor_num
# tam_faixa = amplitude // qnt_faixas

# print(maior_num, menor_num, amplitude, tam_faixa)

# lista_qnt_por_faixa = [0] * qnt_faixas

# for i in range(len(lista_nums)):
#     for j in range(len(lista_qnt_por_faixa)):
#         lim_inf = menor_num + tam_faixa * j
#         lim_sup = lim_inf + tam_faixa

#         if lim_inf <= lista_nums[i] < lim_sup:
#             lista_qnt_por_faixa[j] += 1
#             break

# print(lista_qnt_por_faixa)
# 
