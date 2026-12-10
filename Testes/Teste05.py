
import pygame
import asyncio
import random

pygame.init()

LARGURA = 400
ALTURA = 600

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Flappy Bird")

clock = pygame.time.Clock()

fonte = pygame.font.SysFont(None, 35)
fonte_pequena = pygame.font.SysFont(None, 27)
fonte_grande = pygame.font.SysFont(None, 55)

AZUL = (100, 190, 255)
VERDE = (30, 180, 60)
AMARELO = (255, 220, 0)
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
VERMELHO = (255, 0, 0)

passaro_x = 80
passaro_y = 250
velocidade = 0

gravidade = 0.4
pulo = -7

canos = []
pontuacao = 0

# Histórico das partidas
historico = []

def criar_cano():
    altura_cano = random.randint(100, 350)

    return {
        "x": LARGURA,
        "altura": altura_cano,
        "passou": False
    }

def reiniciar():
    global passaro_y, velocidade
    global canos, pontuacao

    passaro_y = 250
    velocidade = 0

    canos = [criar_cano()]
    pontuacao = 0

def desenhar():
    tela.fill(AZUL)

    # Passarinho
    pygame.draw.circle(
        tela, AMARELO,
        (passaro_x, int(passaro_y)), 15
    )

    # Olho
    pygame.draw.circle(
        tela, BRANCO,
        (passaro_x + 6, int(passaro_y) - 5), 4
    )

    # Canos
    for cano in canos:
        x = cano["x"]
        h = cano["altura"]

        pygame.draw.rect(
            tela, VERDE,
            (x, 0, 55, h)
        )

        pygame.draw.rect(
            tela, VERDE,
            (x, h + 150, 55, ALTURA)
        )

    # Pontuação preta
    texto = fonte_grande.render(
        str(pontuacao), True, PRETO
    )

    tela.blit(texto, (190, 25))

    pygame.display.flip()

def desenhar_game_over():
    # Fundo do placar
    pygame.draw.rect(
        tela, BRANCO,
        (35, 175, 330, 385)
    )

    pygame.draw.rect(
        tela, PRETO,
        (35, 175, 330, 385), 3
    )

    # GAME OVER vermelho
    texto = fonte_grande.render(
        "GAME OVER", True, VERMELHO
    )

    tela.blit(texto, (75, 190))

    # Pontuação final
    texto = fonte.render(
        f"Pontuação: {pontuacao}", True, PRETO
    )

    tela.blit(texto, (105, 260))

    # Tabela
    titulo = fonte.render(
        "ULTIMAS PARTIDAS", True, PRETO
    )

    tela.blit(titulo, (75, 310))

    pygame.draw.line(
        tela, PRETO,
        (55, 345), (345, 345), 2
    )

    # Cabeçalho
    tela.blit(
        fonte_pequena.render("Partida", True, PRETO),
        (65, 355)
    )

    tela.blit(
        fonte_pequena.render("Pontos", True, PRETO),
        (255, 355)
    )

    # Linhas da tabela
    for i, pontos in enumerate(historico[:5]):
        y = 390 + i * 30

        tela.blit(
            fonte_pequena.render(
                str(i + 1), True, PRETO
            ),
            (95, y)
        )

        tela.blit(
            fonte_pequena.render(
                str(pontos), True, PRETO
            ),
            (275, y)
        )

    # Reiniciar
    texto = fonte_pequena.render(
        "TOQUE PARA JOGAR NOVAMENTE",
        True, PRETO
    )

    tela.blit(texto, (45, 530))

    pygame.display.flip()

async def jogo():
    global passaro_y, velocidade
    global pontuacao, canos

    reiniciar()

    rodando = True
    game_over = False
    registrado = False

    while rodando:

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                rodando = False

            if evento.type == pygame.MOUSEBUTTONDOWN:

                if game_over:
                    reiniciar()
                    game_over = False
                    registrado = False

                else:
                    velocidade = pulo

            if evento.type == pygame.KEYDOWN:

                if evento.key == pygame.K_SPACE:

                    if game_over:
                        reiniciar()
                        game_over = False
                        registrado = False

                    else:
                        velocidade = pulo

        if not game_over:

            # Física do pássaro
            velocidade += gravidade
            passaro_y += velocidade

            # Movimentação dos canos
            for cano in canos:

                cano["x"] -= 3

                if (
                    not cano["passou"]
                    and cano["x"] < passaro_x
                ):
                    pontuacao += 1
                    cano["passou"] = True

                # Colisão
                passaro = pygame.Rect(
                    passaro_x - 12,
                    int(passaro_y) - 12,
                    24, 24
                )

                cano_cima = pygame.Rect(
                    cano["x"], 0,
                    55, cano["altura"]
                )

                cano_baixo = pygame.Rect(
                    cano["x"],
                    cano["altura"] + 150,
                    55, ALTURA
                )

                if (
                    passaro.colliderect(cano_cima)
                    or passaro.colliderect(cano_baixo)
                ):
                    game_over = True

            # Criar novos canos
            if canos[-1]["x"] < 220:
                canos.append(criar_cano())

            # Remover canos antigos
            canos = [
                c for c in canos
                if c["x"] > -60
            ]

            # Limites da tela
            if passaro_y > ALTURA or passaro_y < 0:
                game_over = True

        desenhar()

        if game_over:

            # Registrar pontuação apenas uma vez
            if not registrado:
                historico.insert(0, pontuacao)
                historico[:] = historico[:5]
                registrado = True

            desenhar_game_over()
        else:
           pygame.display.flip()

        await asyncio.sleep(1 / 60)

    pygame.quit()

await jogo()
