
import pygame
import asyncio
import math

pygame.init()

# TELA
W, H = 400, 600
tela = pygame.display.set_mode((W, H))
pygame.display.set_caption("Retro 3D Explorer")

fonte = pygame.font.SysFont("arial", 19, bold=True)
pequena = pygame.font.SysFont("arial", 14, bold=True)
grande = pygame.font.SysFont("arial", 32, bold=True)

# MAPA: 1 = parede, 0 = caminho
MAPA = [
    "1111111111",
    "1000000001",
    "1011101001",
    "1000100001",
    "1000101101",
    "1000000001",
    "1011010001",
    "1000000001",
    "1111111111"
]

# CONFIGURACOES
RAIOS = 100
FOV = math.pi / 3

class Jogo:

    def __init__(self):
        self.x = 1.5
        self.y = 1.5
        self.angulo = 0

        self.velocidade = 2.2
        self.rotacao = 2.3

        self.vitoria = False
        self.touch = None
        self.tempo = 0

        self.btn_esq = pygame.Rect(15, 515, 75, 65)
        self.btn_frente = pygame.Rect(110, 515, 75, 65)
        self.btn_tras = pygame.Rect(205, 515, 75, 65)
        self.btn_dir = pygame.Rect(300, 515, 85, 65)

    def parede(self, x, y):
        mx = int(x)
        my = int(y)

        if my < 0 or my >= len(MAPA):
            return True

        if mx < 0 or mx >= len(MAPA[0]):
            return True

        return MAPA[my][mx] == "1"

    def mover(self, dx, dy):
        # Colisao independente em cada eixo
        if not self.parede(self.x + dx, self.y):
            self.x += dx

        if not self.parede(self.x, self.y + dy):
            self.y += dy

    def eventos(self):
        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                return False

            if evento.type == pygame.MOUSEBUTTONDOWN:
                self.touch = evento.pos

                if self.vitoria:
                    self.__init__()

            if evento.type == pygame.MOUSEBUTTONUP:
                self.touch = None

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return False

        return True

    def controles(self, dt):

        teclas = pygame.key.get_pressed()

        frente = (
            teclas[pygame.K_w]
            or teclas[pygame.K_UP]
        )

        tras = (
            teclas[pygame.K_s]
            or teclas[pygame.K_DOWN]
        )

        esquerda = (
            teclas[pygame.K_a]
            or teclas[pygame.K_LEFT]
        )

        direita = (
            teclas[pygame.K_d]
            or teclas[pygame.K_RIGHT]
        )

        # Controles por toque
        if self.touch is not None:
            pos = self.touch

            if self.btn_frente.collidepoint(pos):
                frente = True

            if self.btn_tras.collidepoint(pos):
                tras = True

            if self.btn_esq.collidepoint(pos):
                esquerda = True

            if self.btn_dir.collidepoint(pos):
                direita = True

        if esquerda:
            self.angulo -= self.rotacao * dt

        if direita:
            self.angulo += self.rotacao * dt

        distancia = 0

        if frente:
            distancia += self.velocidade * dt

        if tras:
            distancia -= self.velocidade * dt

        dx = math.cos(self.angulo) * distancia
        dy = math.sin(self.angulo) * distancia

        self.mover(dx, dy)

        # Objetivo: encontrar a saida
        if math.hypot(self.x - 8.5, self.y - 7.5) < 0.5:
            self.vitoria = True

    def renderizar_3d(self):

        # Ceu e chao
        tela.fill((0, 0, 0))

        pygame.draw.rect(
            tela, (65, 100, 145),
            (0, 0, W, H // 2)
        )

        pygame.draw.rect(
            tela, (55, 48, 43),
            (0, H // 2, W, H // 2)
        )

        largura = W / RAIOS

        # Raycasting
        for i in range(RAIOS):

            proporcao = i / RAIOS

            ang = (
                self.angulo
                - FOV / 2
                + proporcao * FOV
            )

            distancia = 0.02

            while distancia < 12:

                rx = self.x + math.cos(ang) * distancia
                ry = self.y + math.sin(ang) * distancia

                if self.parede(rx, ry):
                    break

                distancia += 0.025

            # Correcao da distorcao
            corrigida = distancia * math.cos(
                ang - self.angulo
            )

            corrigida = max(0.1, corrigida)

            altura = int(440 / corrigida)
            altura = min(H, altura)

            topo = H // 2 - altura // 2

            # Iluminacao por distancia
            luz = max(
                35,
                min(220, int(220 / (1 + corrigida * 0.22)))
            )

            cor = (luz // 2, luz * 3 // 4, luz)

            x = int(i * largura)

            pygame.draw.rect(
                tela,
                cor,
                (x, topo, int(largura) + 1, altura)
            )

            # Detalhe de iluminacao
            pygame.draw.line(
                tela,
                (
                    min(255, luz + 25),
                    min(255, luz + 25),
                    min(255, luz + 25)
                ),
                (x, topo),
                (x, topo + altura)
            )

        # Linha do horizonte
        pygame.draw.line(
            tela, (120, 115, 110),
            (0, H // 2), (W, H // 2), 1
        )

    def minimapa(self):

        escala = 9
        ox = 12
        oy = 12

        pygame.draw.rect(
            tela, (15, 20, 25),
            (ox - 4, oy - 4, 102, 94)
        )

        for y, linha in enumerate(MAPA):
            for x, bloco in enumerate(linha):

                cor = (
                    (110, 120, 140)
                    if bloco == "1"
                    else (35, 45, 55)
                )

                if x == 8 and y == 7:
                    cor = (0, 230, 100)

                pygame.draw.rect(
                    tela, cor,
                    (
                        ox + x * escala,
                        oy + y * escala,
                        escala - 1,
                        escala - 1
                    )
                )

        # Jogador
        px = int(ox + self.x * escala)
        py = int(oy + self.y * escala)

        pygame.draw.circle(
            tela, (255, 220, 0),
            (px, py), 3
        )

        pygame.draw.line(
            tela, (255, 220, 0),
            (px, py),
            (
                int(px + math.cos(self.angulo) * 9),
                int(py + math.sin(self.angulo) * 9)
            ), 2
        )

    def botoes(self):

        botoes = [
            (self.btn_esq, "<"),
            (self.btn_frente, "^"),
            (self.btn_tras, "v"),
            (self.btn_dir, ">")
        ]

        for rect, simbolo in botoes:

            pygame.draw.rect(
                tela, (30, 35, 45),
                rect, border_radius=8
            )

            pygame.draw.rect(
                tela, (120, 140, 155),
                rect, 2, border_radius=8
            )

            img = grande.render(
                simbolo, True, (255, 255, 255)
            )

            tela.blit(img, img.get_rect(center=rect.center))

    def interface(self):

        texto = pequena.render(
            "RETRO 3D  |  FIND THE EXIT",
            True, (255, 255, 255)
        )

        tela.blit(texto, (115, 18))

        self.minimapa()
        self.botoes()

    def tela_vitoria(self):

        painel = pygame.Surface((340, 180))
        painel.fill((15, 20, 30))

        tela.blit(painel, (30, 190))

        img = grande.render(
            "VOCE CONSEGUIU!",
            True, (0, 255, 120)
        )

        tela.blit(img, img.get_rect(center=(200, 240)))

        img = fonte.render(
            "Saida encontrada!",
            True, (255, 255, 255)
        )

        tela.blit(img, img.get_rect(center=(200, 290)))

        img = pequena.render(
            "Toque para jogar novamente",
            True, (255, 255, 255)
        )

        tela.blit(img, img.get_rect(center=(200, 335)))


async def main():

    jogo = Jogo()
    rodando = True

    while rodando:

        dt = 1 / 60

        rodando = jogo.eventos()

        if not jogo.vitoria:
            jogo.controles(dt)

        jogo.renderizar_3d()
        jogo.interface()

        if jogo.vitoria:
            jogo.tela_vitoria()

        pygame.display.flip()

        await asyncio.sleep(1 / 60)

    pygame.quit()


await main()
