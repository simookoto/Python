
import pygame
import asyncio
import random
import math

pygame.init()

# CONFIGURACOES
W, H = 400, 600
tela = pygame.display.set_mode((W, H))
pygame.display.set_caption("Flappy Bird Ultra")

fonte = pygame.font.SysFont("arial", 25, bold=True)
pequena = pygame.font.SysFont("arial", 17, bold=True)
grande = pygame.font.SysFont("arial", 42, bold=True)

# CORES
PRETO = (15, 20, 25)
BRANCO = (255, 255, 255)
VERMELHO = (230, 25, 35)
AMARELO = (255, 210, 20)
VERDE = (35, 155, 45)

# ESTADO
passaro_x = 90
passaro_y = 280
velocidade = 0

gravidade = 0.42
forca_pulo = -7.5

canos = []
pontuacao = 0
recorde = 0
historico = []

estado = "inicio"
tempo = 0

# FUNCOES GRAFICAS

def texto(msg, fonte, cor, x, y, centro=True):
    img = fonte.render(msg, True, cor)
    rect = img.get_rect()

    if centro:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    tela.blit(img, rect)


def fundo():
    # Ceu em gradiente
    for y in range(H):
        t = y / H

        cor = (
            int(65 + 100 * t),
            int(155 + 55 * t),
            int(220 + 25 * t)
        )

        pygame.draw.line(tela, cor, (0, y), (W, y))

    # Sol
    pygame.draw.circle(tela, (255, 235, 145), (320, 95), 39)
    pygame.draw.circle(tela, (255, 245, 190), (320, 95), 29)

    # Nuvens
    for i in range(4):
        x = (i * 145 - int(tempo * 0.5)) % 520 - 60
        y = 100 + (i % 2) * 65

        pygame.draw.ellipse(
            tela, (235, 245, 250),
            (x, y, 75, 25)
        )

        pygame.draw.circle(
            tela, (245, 250, 255),
            (x + 20, y), 18
        )

        pygame.draw.circle(
            tela, (245, 250, 255),
            (x + 45, y - 8), 23
        )

    # Montanhas distantes
    pygame.draw.polygon(
        tela, (100, 155, 160),
        [(0, 380), (90, 230), (180, 380),
         (280, 245), (400, 380), (400, 500), (0, 500)]
    )

    # Montanhas proximas
    pygame.draw.polygon(
        tela, (65, 125, 100),
        [(0, 430), (110, 310), (220, 430),
         (320, 330), (400, 420), (400, 500), (0, 500)]
    )


def desenhar_chao():
    pygame.draw.rect(tela, (115, 75, 35), (0, 535, W, 65))
    pygame.draw.rect(tela, (75, 190, 55), (0, 535, W, 12))

    for x in range(0, W, 15):
        pygame.draw.line(
            tela, (40, 130, 35),
            (x, 537), (x + 5, 530), 2
        )

    pygame.draw.line(
        tela, (160, 110, 55),
        (0, 550), (W, 550), 2
    )


def desenhar_passaro():
    y = int(passaro_y)

    # Sombra
    pygame.draw.ellipse(
        tela, (55, 95, 115),
        (passaro_x - 19, y + 13, 42, 10)
    )

    # Cauda
    pygame.draw.polygon(
        tela, (220, 155, 0),
        [(passaro_x - 14, y),
         (passaro_x - 29, y - 8),
         (passaro_x - 25, y + 8)]
    )

    # Corpo
    pygame.draw.ellipse(
        tela, (220, 150, 0),
        (passaro_x - 18, y - 14, 39, 33)
    )

    pygame.draw.ellipse(
        tela, AMARELO,
        (passaro_x - 17, y - 17, 37, 31)
    )

    # Barriga
    pygame.draw.ellipse(
        tela, (255, 240, 160),
        (passaro_x - 10, y - 3, 25, 17)
    )

    # Asa animada
    movimento = math.sin(tempo * 0.25) * 5

    pygame.draw.ellipse(
        tela, (210, 140, 0),
        (passaro_x - 15, y - 5 + movimento, 22, 15)
    )

    pygame.draw.ellipse(
        tela, (255, 185, 0),
        (passaro_x - 14, y - 8 + movimento, 20, 13)
    )

    # Olho
    pygame.draw.circle(
        tela, BRANCO,
        (passaro_x + 10, y - 8), 7
    )

    pygame.draw.circle(
        tela, PRETO,
        (passaro_x + 12, y - 8), 3
    )

    # Bico
    pygame.draw.polygon(
        tela, (255, 110, 15),
        [(passaro_x + 17, y - 1),
         (passaro_x + 33, y + 3),
         (passaro_x + 17, y + 8)]
    )


def desenhar_cano(cano):
    x = int(cano["x"])
    h = cano["altura"]

    # Cano superior
    pygame.draw.rect(
        tela, (20, 105, 30),
        (x, 0, 58, h)
    )

    pygame.draw.rect(
        tela, (35, 175, 50),
        (x + 5, 0, 43, h)
    )

    pygame.draw.rect(
        tela, (90, 220, 80),
        (x + 9, 0, 8, h)
    )

    # Borda inferior superior
    pygame.draw.rect(
        tela, (15, 100, 25),
        (x - 5, h - 23, 68, 23)
    )

    pygame.draw.rect(
        tela, (40, 185, 55),
        (x, h - 20, 58, 17)
    )

    # Cano inferior
    inicio = h + 165

    pygame.draw.rect(
        tela, (20, 105, 30),
        (x, inicio, 58, H - inicio)
    )

    pygame.draw.rect(
        tela, (35, 175, 50),
        (x + 5, inicio, 43, H - inicio)
    )

    pygame.draw.rect(
        tela, (90, 220, 80),
        (x + 9, inicio, 8, H - inicio)
    )

    # Borda superior inferior
    pygame.draw.rect(
        tela, (15, 100, 25),
        (x - 5, inicio, 68, 23)
    )

    pygame.draw.rect(
        tela, (40, 185, 55),
        (x, inicio + 3, 58, 17)
    )


def criar_cano():
    return {
        "x": W,
        "altura": random.randint(110, 320),
        "passou": False
    }


def reiniciar():
    global passaro_y, velocidade
    global canos, pontuacao

    passaro_y = 280
    velocidade = 0
    pontuacao = 0
    canos = [criar_cano()]


def desenhar_jogo():
    fundo()

    for cano in canos:
        desenhar_cano(cano)

    desenhar_chao()
    desenhar_passaro()

    # Pontuacao preta com sombra
    texto(str(pontuacao), grande, BRANCO, 202, 48)
    texto(str(pontuacao), grande, PRETO, 200, 46)


def game_over():
    # Painel
    pygame.draw.rect(
        tela, (245, 245, 235),
        (25, 155, 350, 410),
        border_radius=18
    )

    pygame.draw.rect(
        tela, PRETO,
        (25, 155, 350, 410),
        3, border_radius=18
    )

    texto("GAME OVER", grande, VERMELHO, 200, 195)

    texto(
        "Pontuacao: " + str(pontuacao),
        fonte, PRETO, 200, 245
    )

    texto("RECORDES DA SESSAO", fonte, PRETO, 200, 305)

    pygame.draw.line(
        tela, PRETO,
        (55, 330), (345, 330), 2
    )

    texto("PARTIDA", pequena, PRETO, 115, 350)
    texto("PONTOS", pequena, PRETO, 285, 350)

    for i, pontos in enumerate(historico[:5]):
        y = 380 + i * 27

        texto(str(i + 1), pequena, PRETO, 115, y)
        texto(str(pontos), pequena, PRETO, 285, y)

    texto("MELHOR: " + str(recorde), pequena, VERDE, 200, 520)

    texto("TOQUE PARA REINICIAR", pequena, PRETO, 200, 545)


async def jogo():
    global passaro_y, velocidade
    global pontuacao, recorde
    global estado, tempo
    global canos, historico
    reiniciar()

    rodando = True

    while rodando:
        tempo += 1

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                rodando = False

            if evento.type == pygame.MOUSEBUTTONDOWN:

                if estado == "gameover":
                    reiniciar()
                    estado = "jogando"

                elif estado == "inicio":
                    estado = "jogando"
                    velocidade = forca_pulo

                else:
                    velocidade = forca_pulo

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:

                    if estado == "gameover":
                        reiniciar()
                        estado = "jogando"

                    elif estado == "inicio":
                        estado = "jogando"
                        velocidade = forca_pulo

                    else:
                        velocidade = forca_pulo

        # Atualizacao do jogo
        if estado == "jogando":

            velocidade += gravidade
            passaro_y += velocidade

            for cano in canos:
                cano["x"] -= 3

                if (
                    not cano["passou"]
                    and cano["x"] + 58 < passaro_x
                ):
                    pontuacao += 1
                    cano["passou"] = True

            if canos[-1]["x"] < 215:
                canos.append(criar_cano())

            canos = [
                c for c in canos if c["x"] > -70
            ]

            # Colisao
            jogador = pygame.Rect(
                passaro_x - 15,
                int(passaro_y) - 14,
                30, 28
            )

            if passaro_y < 10 or passaro_y > 520:
                estado = "gameover"

            for cano in canos:
                x = int(cano["x"])
                h = cano["altura"]

                cima = pygame.Rect(x, 0, 58, h - 20)
                baixo = pygame.Rect(
                    x, h + 165, 58, H
                )

                if jogador.colliderect(cima) or jogador.colliderect(baixo):
                    estado = "gameover"

            if estado == "gameover":
                historico.insert(0, pontuacao)
                historico[:] = historico[:5]

                recorde = max(recorde, pontuacao)

        # DESENHO
        desenhar_jogo()

        if estado == "inicio":
            pygame.draw.rect(
                tela, BRANCO,
                (35, 205, 330, 125),
                border_radius=15
            )

            texto("FLAPPY BIRD", grande, VERDE, 200, 245)
            texto("TOQUE PARA COMECAR", pequena, PRETO, 200, 295)

        elif estado == "gameover":
            game_over()

        # Apenas uma atualizacao por quadro
        pygame.display.flip()

        await asyncio.sleep(1 / 60)

    pygame.quit()


await jogo()
