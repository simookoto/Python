
import pygame
import asyncio
import math

pygame.init()

# ==========================================
# CONFIGURAÇÕES
# ==========================================

LARGURA = 400
ALTURA = 600
ALTURA_VISAO = 440
FPS = 60

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("DOOM Classic 0.4")

relogio = pygame.time.Clock()

fonte = pygame.font.SysFont("Arial", 17, bold=True)
fonte_grande = pygame.font.SysFont("Arial", 28, bold=True)
fonte_pequena = pygame.font.SysFont("Arial", 12, bold=True)

# 0 = espaço livre
# 1 = parede

MAPA = [
    "111111111111",
    "100000000001",
    "101110110101",
    "100010000001",
    "101010111101",
    "100000100001",
    "101100100101",
    "100000000001",
    "111111111101",
    "111111111111",
]

# ==========================================
# SPRITE DO INIMIGO
# ==========================================

def criar_inimigo_sprite():
    sprite = pygame.Surface((64, 80), pygame.SRCALPHA)

    # Pernas
    pygame.draw.rect(sprite, (35, 40, 48), (12, 57, 15, 20))
    pygame.draw.rect(sprite, (35, 40, 48), (37, 57, 15, 20))

    # Corpo
    pygame.draw.rect(
        sprite, (75, 105, 115),
        (9, 28, 46, 36), border_radius=6
    )

    pygame.draw.rect(
        sprite, (35, 55, 65),
        (14, 34, 36, 23)
    )

    # Cabeça
    pygame.draw.rect(
        sprite, (90, 100, 110),
        (13, 5, 38, 29), border_radius=5
    )

    # Visor luminoso
    pygame.draw.rect(
        sprite, (255, 65, 35),
        (18, 14, 28, 9), border_radius=3
    )

    pygame.draw.circle(sprite, (255, 180, 70), (25, 18), 2)
    pygame.draw.circle(sprite, (255, 180, 70), (39, 18), 2)

    # Detalhes do corpo
    pygame.draw.rect(sprite, (30, 190, 210), (23, 40, 18, 7))

    # Braços
    pygame.draw.rect(sprite, (65, 80, 90), (2, 33, 10, 25))
    pygame.draw.rect(sprite, (65, 80, 90), (52, 33, 10, 25))

    return sprite


SPRITE_INIMIGO = criar_inimigo_sprite()


# ==========================================
# CLASSE DO INIMIGO
# ==========================================

class Inimigo:
    def __init__(self, x, y):
        self.x = x
        self.y = y

        self.vida = 100
        self.velocidade = 0.55

        self.tempo_ataque = 0
        self.vivo = True

    def atualizar(self, jogo, dt):
        if not self.vivo or jogo.game_over:
            return

        dx = jogo.x - self.x
        dy = jogo.y - self.y

        distancia = math.hypot(dx, dy)

        self.tempo_ataque = max(0, self.tempo_ataque - dt)

        if distancia > 0.75:
            passo_x = dx / max(distancia, 0.001)
            passo_y = dy / max(distancia, 0.001)

            movimento = self.velocidade * dt

            novo_x = self.x + passo_x * movimento
            novo_y = self.y + passo_y * movimento

            if not jogo.parede(novo_x, self.y):
                self.x = novo_x

            if not jogo.parede(self.x, novo_y):
                self.y = novo_y

        else:
            if self.tempo_ataque <= 0:
                jogo.receber_dano(10)
                self.tempo_ataque = 1.0


# ==========================================
# JOGO
# ==========================================

class Jogo:

    def __init__(self):
        self.reiniciar()

        self.teclas_touch = set()

        self.botoes = {
            "ESQ": pygame.Rect(15, 535, 55, 48),
            "DIR": pygame.Rect(75, 535, 55, 48),
            "FRENTE": pygame.Rect(135, 535, 55, 48),
            "TRAS": pygame.Rect(195, 535, 55, 48),
            "RECARREGAR": pygame.Rect(260, 535, 50, 48),
            "TIRO": pygame.Rect(315, 510, 70, 70),
        }

    def reiniciar(self):
        self.x = 1.5
        self.y = 1.5
        self.angulo = 0

        self.velocidade = 2.2
        self.rotacao = 2.3

        self.vida = 100
        self.armadura = 25

        self.municao = 12
        self.reserva = 48

        self.pontuacao = 0

        self.tempo_tiro = 0
        self.tempo_muzzle = 0
        self.tempo_recarga = 0
        self.recarregando = False

        self.game_over = False
        self.vitoria = False

        self.inimigos = [
            Inimigo(8.5, 1.5),
            Inimigo(4.5, 5.5),
            Inimigo(9.5, 7.5),
        ]

    # ======================================
    # COLISÃO
    # ======================================

    def parede(self, x, y):
        mx = int(x)
        my = int(y)

        if my < 0 or my >= len(MAPA):
            return True

        if mx < 0 or mx >= len(MAPA[0]):
            return True

        return MAPA[my][mx] != "0"

    def mover(self, dx, dy):
        margem = 0.18

        if not self.parede(self.x + dx + margem, self.y):
            if not self.parede(self.x + dx - margem, self.y):
                self.x += dx

        if not self.parede(self.x, self.y + dy + margem):
            if not self.parede(self.x, self.y + dy - margem):
                self.y += dy

    # ======================================
    # MOVIMENTAÇÃO DO JOGADOR
    # ======================================

    def atualizar_movimento(self, dt):
        teclas = pygame.key.get_pressed()

        frente = (
            teclas[pygame.K_w]
            or teclas[pygame.K_UP]
            or "FRENTE" in self.teclas_touch
        )

        tras = (
            teclas[pygame.K_s]
            or teclas[pygame.K_DOWN]
            or "TRAS" in self.teclas_touch
        )

        esquerda = (
            teclas[pygame.K_a]
            or "ESQ" in self.teclas_touch
        )

        direita = (
            teclas[pygame.K_d]
            or "DIR" in self.teclas_touch
        )

        if esquerda:
            self.angulo -= self.rotacao * dt

        if direita:
            self.angulo += self.rotacao * dt

        dx = math.cos(self.angulo)
        dy = math.sin(self.angulo)

        if frente:
            self.mover(
                dx * self.velocidade * dt,
                dy * self.velocidade * dt
            )

        if tras:
            self.mover(
                -dx * self.velocidade * dt,
                -dy * self.velocidade * dt
            )

    # ======================================
    # RAYCASTING DAS PAREDES
    # ======================================

    def lancar_raio(self, angulo):
        raio_x = math.cos(angulo)
        raio_y = math.sin(angulo)

        mapa_x = int(self.x)
        mapa_y = int(self.y)

        delta_x = abs(1 / raio_x) if raio_x != 0 else 999999
        delta_y = abs(1 / raio_y) if raio_y != 0 else 999999

        if raio_x < 0:
            passo_x = -1
            lado_x = (self.x - mapa_x) * delta_x
        else:
            passo_x = 1
            lado_x = (mapa_x + 1 - self.x) * delta_x

        if raio_y < 0:
            passo_y = -1
            lado_y = (self.y - mapa_y) * delta_y
        else:
            passo_y = 1
            lado_y = (mapa_y + 1 - self.y) * delta_y

        lado = 0

        for _ in range(50):
            if lado_x < lado_y:
                lado_x += delta_x
                mapa_x += passo_x
                lado = 0
            else:
                lado_y += delta_y
                mapa_y += passo_y
                lado = 1

            if self.parede(mapa_x, mapa_y):
                break

        if lado == 0:
            distancia = lado_x - delta_x
            parede_x = self.y + distancia * raio_y
        else:
            distancia = lado_y - delta_y
            parede_x = self.x + distancia * raio_x

        parede_x -= math.floor(parede_x)

        return max(0.1, distancia), parede_x, lado

    # ======================================
    # DESENHAR CENÁRIO E GUARDAR PROFUNDIDADE
    # ======================================

    def desenhar_mundo(self):
        pygame.draw.rect(
            tela, (35, 35, 48),
            (0, 0, LARGURA, ALTURA_VISAO // 2)
        )

        pygame.draw.rect(
            tela, (48, 42, 38),
            (0, ALTURA_VISAO // 2, LARGURA, ALTURA_VISAO // 2)
        )

        self.profundidade = [999999] * (LARGURA // 2)

        for coluna in range(0, LARGURA, 2):
            camera = 2 * coluna / LARGURA - 1

            angulo_raio = (
                self.angulo + math.atan(camera * 0.72)
            )

            distancia, textura_x, lado = self.lancar_raio(
                angulo_raio
            )

            distancia *= math.cos(angulo_raio - self.angulo)
            distancia = max(0.1, distancia)

            self.profundidade[coluna // 2] = distancia

            altura_parede = int(ALTURA_VISAO / distancia)
            topo = ALTURA_VISAO // 2 - altura_parede // 2
            base = topo + altura_parede

            brilho = max(25, 190 - int(distancia * 22))

            if lado == 1:
                brilho = int(brilho * 0.72)

            cor = (
                brilho,
                int(brilho * 0.48),
                int(brilho * 0.32)
            )

            pygame.draw.rect(
                tela, cor,
                (coluna, topo, 2, altura_parede)
            )

            passo = max(8, altura_parede // 8)

            for linha in range(topo, base, passo):
                pygame.draw.line(
                    tela,
                    (max(0, brilho - 35), 35, 25),
                    (coluna, linha),
                    (coluna + 1, linha)
                )

            if textura_x < 0.04 or textura_x > 0.96:
                pygame.draw.line(
                    tela, (35, 20, 18),
                    (coluna, topo),
                    (coluna, base)
                )

    # ======================================
    # DESENHAR INIMIGOS
    # ======================================

    def desenhar_inimigos(self):
        inimigos_visiveis = []

        for inimigo in self.inimigos:
            if not inimigo.vivo:
                continue

            dx = inimigo.x - self.x
            dy = inimigo.y - self.y

            distancia = math.hypot(dx, dy)

            angulo_inimigo = math.atan2(dy, dx)

            diferenca = (
                angulo_inimigo - self.angulo + math.pi
            ) % (2 * math.pi) - math.pi

            if abs(diferenca) > 0.9:
                continue

            if distancia < 0.2:
                continue

            inimigos_visiveis.append(
                (distancia, diferenca, inimigo)
            )

        # Desenhar os mais distantes primeiro
        inimigos_visiveis.sort(
            key=lambda item: item[0],
            reverse=True
        )

        for distancia, diferenca, inimigo in inimigos_visiveis:

            distancia_corrigida = distancia * math.cos(diferenca)

            if distancia_corrigida <= 0:
                continue

            centro_x = int(
                LARGURA / 2 + math.tan(diferenca) * (LARGURA / 1.44)
            )

            altura = min(
                220,
                int(ALTURA_VISAO / distancia_corrigida * 0.65)
            )

            largura = max(8, int(altura * 0.8))

            esquerda = centro_x - largura // 2

            indice = max(
                0,
                min(LARGURA // 2 - 1, centro_x // 2)
            )

            # Não desenhar se estiver atrás de uma parede
            if distancia_corrigida >= self.profundidade[indice]:
                continue

            topo = ALTURA_VISAO // 2 - altura // 2 + int(altura * 0.15)

            sprite = pygame.transform.scale(
                SPRITE_INIMIGO,
                (largura, altura)
            )

            tela.blit(sprite, (esquerda, topo))

            # Barra de vida
            barra_y = topo - 9

            pygame.draw.rect(
                tela, (50, 10, 10),
                (esquerda, barra_y, largura, 5)
            )

            pygame.draw.rect(
                tela, (40, 220, 70),
                (
                    esquerda,
                    barra_y,
                    int(largura * inimigo.vida / 100),
                    5
                )
            )

    # ======================================
    # DISPARO
    # ======================================

    def disparar(self):
        if self.game_over or self.vitoria:
            return

        if self.tempo_tiro > 0 or self.recarregando:
            return

        if self.municao <= 0:
            return

        self.municao -= 1
        self.tempo_tiro = 0.28
        self.tempo_muzzle = 0.10

        alvo = None
        menor_distancia = 999999

        for inimigo in self.inimigos:
            if not inimigo.vivo:
                continue

            dx = inimigo.x - self.x
            dy = inimigo.y - self.y

            distancia = math.hypot(dx, dy)
            angulo_alvo = math.atan2(dy, dx)

            diferenca = (
                angulo_alvo - self.angulo + math.pi
            ) % (2 * math.pi) - math.pi

            # Precisão do disparo
            if abs(diferenca) > 0.12:
                continue

            # Verificar se a parede está na frente do inimigo
            distancia_parede, _, _ = self.lancar_raio(
                angulo_alvo
            )

            if distancia_parede < distancia - 0.25:
                continue

            if distancia < menor_distancia:
                menor_distancia = distancia
                alvo = inimigo

        if alvo:
            alvo.vida -= 50

            if alvo.vida <= 0:
                alvo.vivo = False
                self.pontuacao += 100

                if not any(i.vivo for i in self.inimigos):
                    self.vitoria = True

    # ======================================
    # RECARGA
    # ======================================

    def recarregar(self):
        if self.game_over or self.vitoria:
            return

        if self.recarregando:
            return

        if self.municao >= 12 or self.reserva <= 0:
            return

        self.recarregando = True
        self.tempo_recarga = 1.1

    # ======================================
    # DANO AO JOGADOR
    # ======================================

    def receber_dano(self, quantidade):
        if self.game_over:
            return

        absorvido = min(self.armadura, quantidade // 2)

        self.armadura -= absorvido
        self.vida -= quantidade - absorvido

        self.vida = max(0, self.vida)

        if self.vida <= 0:
            self.game_over = True

    # ======================================
    # TEMPORIZADORES
    # ======================================

    def atualizar_tempos(self, dt):
        self.tempo_tiro = max(0, self.tempo_tiro - dt)
        self.tempo_muzzle = max(0, self.tempo_muzzle - dt)

        if self.recarregando:
            self.tempo_recarga -= dt

            if self.tempo_recarga <= 0:
                necessario = 12 - self.municao
                quantidade = min(necessario, self.reserva)

                self.municao += quantidade
                self.reserva -= quantidade

                self.recarregando = False

    # ======================================
    # ARMA
    # ======================================

    def desenhar_arma(self):
        deslocamento = 5 if self.tempo_muzzle > 0 else 0
        base_y = 438 + deslocamento

        pygame.draw.ellipse(
            tela, (10, 10, 10),
            (125, base_y - 15, 150, 35)
        )

        pygame.draw.polygon(
            tela, (65, 70, 78),
            [
                (145, base_y),
                (255, base_y),
                (240, 360),
                (160, 360)
            ]
        )

        pygame.draw.polygon(
            tela, (105, 112, 120),
            [
                (160, 360),
                (240, 360),
                (225, 325),
                (175, 325)
            ]
        )

        pygame.draw.rect(
            tela, (35, 40, 48),
            (180, 300, 40, 45)
        )

        pygame.draw.rect(
            tela, (130, 140, 150),
            (187, 305, 26, 30)
        )

        pygame.draw.rect(
            tela, (20, 22, 25),
            (155, 380, 90, 15)
        )

        pygame.draw.rect(
            tela, (40, 180, 220),
            (185, 370, 30, 6)
        )

        if self.tempo_muzzle > 0:
            pygame.draw.polygon(
                tela, (255, 220, 80),
                [
                    (180, 305),
                    (200, 245),
                    (220, 305),
                    (200, 290)
                ]
            )

            pygame.draw.circle(
                tela, (255, 245, 180),
                (200, 290), 13
            )

    # ======================================
    # HUD
    # ======================================

    def desenhar_hud(self):
        pygame.draw.rect(
            tela, (15, 15, 18),
            (0, ALTURA_VISAO, LARGURA, ALTURA - ALTURA_VISAO)
        )

        pygame.draw.line(
            tela, (110, 110, 110),
            (0, ALTURA_VISAO),
            (LARGURA, ALTURA_VISAO), 2
        )

        # Vida
        pygame.draw.rect(
            tela, (75, 15, 15), (12, 455, 110, 18)
        )

        pygame.draw.rect(
            tela, (220, 35, 35),
            (12, 455, int(110 * self.vida / 100), 18)
        )

        tela.blit(
            fonte.render(f"VIDA {self.vida}", True, (255, 255, 255)),
            (12, 476)
        )

        # Armadura
        pygame.draw.rect(
            tela, (15, 35, 75), (145, 455, 110, 18)
        )

        pygame.draw.rect(
            tela, (40, 120, 240),
            (145, 455, int(110 * self.armadura / 100), 18)
        )

        tela.blit(
            fonte.render(f"ARM {self.armadura}", True, (255, 255, 255)),
            (145, 476)
        )

        # Munição
        tela.blit(
            fonte_grande.render(
                f"{self.municao:02d}/{self.reserva:02d}",
                True, (255, 220, 80)
            ),
            (285, 458)
        )

        # Pontuação
        tela.blit(
            fonte_pequena.render(
                f"PONTOS: {self.pontuacao}",
                True, (255, 255, 255)
            ),
            (12, 495)
        )

        if self.recarregando:
            tela.blit(
                fonte_pequena.render(
                    "RECARREGANDO...",
                    True, (255, 220, 80)
                ),
                (270, 490)
            )

        # Botões mobile
        for nome, rect in self.botoes.items():
            ativo = nome in self.teclas_touch

            cor = (30, 130, 160) if ativo else (80, 85, 95)

            pygame.draw.rect(
                tela, cor, rect, border_radius=8
            )

            pygame.draw.rect(
                tela, (180, 190, 200),
                rect, 2, border_radius=8
            )

            simbolos = {
                "ESQ": "<",
                "DIR": ">",
                "FRENTE": "^",
                "TRAS": "v",
                "TIRO": "TIRO",
                "RECARREGAR": "R"
            }

            texto = fonte_pequena.render(
                simbolos[nome], True, (255, 255, 255)
            )

            tela.blit(
                texto,
                texto.get_rect(center=rect.center)
            )

    # ======================================
    # TELAS FINAIS
    # ======================================

    def desenhar_final(self):
        if not self.game_over and not self.vitoria:
            return

        fundo = pygame.Surface(
            (LARGURA, ALTURA_VISAO),
            pygame.SRCALPHA
        )

        fundo.fill((0, 0, 0, 190))
        tela.blit(fundo, (0, 0))

        if self.game_over:
            titulo = "GAME OVER"
            cor = (255, 40, 40)
        else:
            titulo = "AREA LIMPA!"
            cor = (70, 255, 100)

        texto = fonte_grande.render(titulo, True, cor)

        tela.blit(
            texto,
            texto.get_rect(center=(LARGURA // 2, 185))
        )

        pontos = fonte.render(
            f"PONTUACAO: {self.pontuacao}",
            True, (255, 255, 255)
        )


        tela.blit(
            pontos,
            pontos.get_rect(center=(LARGURA // 2, 230))
        )

        reiniciar = fonte.render(
            "APERTE ENTER PARA REINICIAR",
            True, (255, 220, 80)
        )

        tela.blit(
            reiniciar,
            reiniciar.get_rect(center=(LARGURA // 2, 280))
        )

    # ======================================
    # ATUALIZAÇÃO
    # ======================================

    def atualizar(self, dt):
        if self.game_over or self.vitoria:
            return

        self.atualizar_movimento(dt)
        self.atualizar_tempos(dt)

        teclas = pygame.key.get_pressed()

        if teclas[pygame.K_SPACE] or "TIRO" in self.teclas_touch:
            self.disparar()

        for inimigo in self.inimigos:
            inimigo.atualizar(self, dt)

    # ======================================
    # DESENHO
    # ======================================

    def desenhar(self):
        self.desenhar_mundo()
        self.desenhar_inimigos()
        self.desenhar_arma()
        self.desenhar_hud()
        self.desenhar_final()


# ==========================================
# CONTROLES
# ==========================================

def identificar_botao(posicao, jogo):
    for nome, rect in jogo.botoes.items():
        if rect.collidepoint(posicao):
            return nome

    return None


# ==========================================
# LOOP PRINCIPAL
# ==========================================

async def main():
    jogo = Jogo()
    rodando = True

    while rodando:
        dt = min(relogio.tick(FPS) / 1000, 0.05)

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                rodando = False

            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    rodando = False

                if evento.key == pygame.K_r:
                    jogo.recarregar()

                if evento.key == pygame.K_RETURN:
                    if jogo.game_over or jogo.vitoria:
                        jogo.reiniciar()

            elif evento.type == pygame.MOUSEBUTTONDOWN:
                botao = identificar_botao(evento.pos, jogo)

                if botao:
                    jogo.teclas_touch.add(botao)

                    if botao == "RECARREGAR":
                        jogo.recarregar()

            elif evento.type == pygame.MOUSEBUTTONUP:
                jogo.teclas_touch.clear()

            elif evento.type == pygame.FINGERDOWN:
                pos = (
                    int(evento.x * LARGURA),
                    int(evento.y * ALTURA)
                )

                botao = identificar_botao(pos, jogo)

                if botao:
                    jogo.teclas_touch.add(botao)

                    if botao == "RECARREGAR":
                        jogo.recarregar()

            elif evento.type == pygame.FINGERUP:
                jogo.teclas_touch.clear()

        jogo.atualizar(dt)
        jogo.desenhar()

        pygame.display.flip()

        await asyncio.sleep(1 / FPS)

    pygame.quit()


asyncio.run(main())
