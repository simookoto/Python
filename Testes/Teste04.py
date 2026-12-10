'''import pygame

pygame.init()

print("Pygame funcionando!")
print(pygame.version.ver)

pygame.quit()'''
import pygame
import asyncio

pygame.init()

tela = pygame.display.set_mode((600, 400))
pygame.display.set_caption("Meu primeiro jogo")

async def jogo():
    rodando = True

    while rodando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

        tela.fill((128, 0, 128))

        pygame.display.flip()

        await asyncio.sleep(1 / 60)

    pygame.quit()

await jogo()