# Atividade 10 - Histogramas no Pygame - versão 2.0
import random  # biblioteca para sortear números e cores
import pygame  # biblioteca que cria a janela e desenha os gráficos


def contar_por_faixa(lista_nums, qnt_faixas):  # Conta quantos números da lista caem em cada faixa
    menor_num = min(lista_nums)  # pega o menor e o maior número da lista
    maior_num = max(lista_nums)
    tam_faixa = (maior_num - menor_num) / qnt_faixas  # largura de cada faixa: diferença entre maior e menor, dividida pelas faixas

    lista_qnt_por_faixa = [0] * qnt_faixas  # começa com zero números em cada faixa

    for num in lista_nums:  # passa por todos os números, um de cada vez
        if num == maior_num:
            lista_qnt_por_faixa[-1] += 1  # o maior número entra sempre na última faixa
        else:
            for j in range(qnt_faixas):  # procura em qual faixa o número está; j é a posição da faixa (0 é a primeira)
                lim_inf = menor_num + tam_faixa * j  # onde a faixa começa
                lim_sup = lim_inf + tam_faixa  # onde a faixa termina
                if lim_inf <= num < lim_sup:  # se o número está dentro, soma 1 nela e para de procurar
                    lista_qnt_por_faixa[j] += 1
                    break

    return lista_qnt_por_faixa  # devolve a quantidade de números de cada faixa


def calcular_limites(lista_nums, qnt_faixas):  # Cria a lista com os limites das faixas (números que aparecem no eixo x)
    menor_num = min(lista_nums)
    maior_num = max(lista_nums)
    tam_faixa = (maior_num - menor_num) / qnt_faixas

    limites = []  # lista vazia que vai receber os limites
    for j in range(qnt_faixas + 1):  # tem um limite a mais que faixas (o começo e o fim)
        limites.append(round(menor_num + tam_faixa * j))

    return limites  # devolve os limites


def sortear_cores(qnt_faixas):  # Cria uma cor aleatória para cada faixa
    cores = []  # lista vazia que vai receber as cores
    for j in range(qnt_faixas):
        cor = (random.randint(50, 255), random.randint(50, 255), random.randint(50, 255))  # cor em RGB; começa em 50 para não sumir no fundo preto
        cores.append(cor)
    return cores  # devolve uma cor para cada faixa


def desenhar_histograma(tela, fonte, x, y, titulo, contagens, limites, cores):  # Desenha um histograma. x e y são o ponto onde os dois eixos se encontram
    largura = 400   # comprimento do eixo x
    altura = 350    # comprimento do eixo y
    branco = (255, 255, 255)

    qnt_faixas = len(contagens)  # quantidade de barras
    larg_barra = largura / qnt_faixas  # divide o eixo x igualmente entre as barras
    maior_qnt = max(contagens)  # a barra mais alta define a escala do eixo y
    if maior_qnt == 0:
        maior_qnt = 1  # evita divisão por zero

    texto = fonte.render(titulo, True, branco)  # escreve o título em cima do gráfico
    tela.blit(texto, (x, y - altura - 40))

    for j in range(qnt_faixas):  # um retângulo por faixa; no Pygame o y cresce para baixo, por isso y - altura
        altura_barra = contagens[j] * altura / maior_qnt
        pygame.draw.rect(tela, cores[j], (x + j * larg_barra, y - altura_barra, larg_barra, altura_barra))

    pygame.draw.line(tela, branco, (x, y), (x + largura, y), 2)  # eixo x (deitado)
    pygame.draw.line(tela, branco, (x, y), (x, y - altura), 2)  # eixo y (em pé)

    passo = maior_qnt // 10 + 1  # marcações do eixo y (quantidade); pula números se forem muitos
    for qnt in range(0, maior_qnt + 1, passo):
        pos_y = y - qnt * altura / maior_qnt  # altura na tela onde fica esse número
        pygame.draw.line(tela, branco, (x - 5, pos_y), (x, pos_y), 2)
        texto = fonte.render(str(qnt), True, branco)
        tela.blit(texto, (x - 30, pos_y - 8))

    for j in range(qnt_faixas + 1):  # marcações do eixo x (limites das faixas)
        pos_x = x + j * larg_barra  # posição na tela de cada divisão entre barras
        pygame.draw.line(tela, branco, (pos_x, y), (pos_x, y + 5), 2)
        texto = fonte.render(str(limites[j]), True, branco)
        tela.blit(texto, (pos_x - 10, y + 10))


# ---------- Lista 1: aleatória, com 50 números ----------
lista1 = []  # sorteia 50 números de 0 a 200
for i in range(50):
    lista1.append(random.randint(0, 200))
faixas1 = 7  # cada gráfico usa uma quantidade de faixas diferente

contagens1 = contar_por_faixa(lista1, faixas1)  # conta os números e calcula os limites usando as funções de cima
limites1 = calcular_limites(lista1, faixas1)

# ---------- Lista 2: estática, com quantidades sorteadas ----------
lista2 = [100, 120, 130, 120, 150, 100, 160, 200, 190, 110, 115, 125, 135, 170, 130]
faixas2 = 5

limites2 = calcular_limites(lista2, faixas2)

contagens2 = []  # sorteia quantos ficam em cada faixa, sem passar do total da lista
restante = len(lista2)  # quantos ainda podem ser distribuídos (começa com o total, 15)
for j in range(faixas2):
    qnt = random.randint(0, restante)  # sorteia sem passar do que sobrou
    contagens2.append(qnt)
    restante -= qnt  # desconta o que já foi usado
random.shuffle(contagens2)  # embaralha para a primeira faixa não ser sempre a maior

# ---------- Lista 3: digitada pelo usuário ----------
lista3 = []  # repete até o usuário digitar pelo menos 2 números
while len(lista3) < 2:
    texto_digitado = input("Digite pelo menos 2 números inteiros separados por espaço: ")
    lista3 = []
    for pedaco in texto_digitado.split():  # split separa o texto nos espaços; int transforma em número
        lista3.append(int(pedaco))

faixas3 = int(input("Quantas faixas? (diferente de 5 e 7): "))  # pede a quantidade de faixas até ser válida
while faixas3 < 1 or faixas3 == faixas1 or faixas3 == faixas2:
    faixas3 = int(input("Escolha outro número de faixas: "))

contagens3 = contar_por_faixa(lista3, faixas3)
limites3 = calcular_limites(lista3, faixas3)

# ---------- Cores ----------
cores1 = sortear_cores(faixas1)  # sorteia as cores uma vez só, para não ficarem piscando
cores2 = sortear_cores(faixas2)
cores3 = sortear_cores(faixas3)

# ---------- Janela do Pygame ----------
pygame.init()  # liga o Pygame
tela = pygame.display.set_mode((1400, 500))  # cria a janela (largura, altura)
pygame.display.set_caption("Histogramas 2.0")
fonte = pygame.font.SysFont("arial", 14)  # fonte usada nos textos

rodando = True
while rodando:  # laço principal: redesenha a tela até fechar a janela
    for evento in pygame.event.get():  # fecha o programa quando clicar no X
        if evento.type == pygame.QUIT:
            rodando = False

    tela.fill((0, 0, 0))  # fundo preto

    desenhar_histograma(tela, fonte, 40, 430, "Lista aleatória", contagens1, limites1, cores1)  # desenha os três gráficos lado a lado (muda só a posição x)
    desenhar_histograma(tela, fonte, 500, 430, "Lista estática", contagens2, limites2, cores2)
    desenhar_histograma(tela, fonte, 960, 430, "Lista digitada", contagens3, limites3, cores3)

    pygame.display.flip()  # mostra na janela tudo que foi desenhado

pygame.quit()  # encerra o Pygame
