import pygame
from logic import Logic
from menu import Menu
import settings

# Inicializácia
pygame.init()
screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT+settings.GUI_H))
pygame.display.set_caption("Vanocni_sifra_game")
clock = pygame.time.Clock()
pygame.key.set_repeat(50, 50)
font = pygame.font.Font('freesansbold.ttf', int(settings.HEIGHT/10))

logic = Logic(clock, screen)
menu = Menu(screen, font)

should_run = True
game = False

while should_run:
    keys_pressed = pygame.key.get_pressed()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            should_run = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if menu.texts["start"][1].collidepoint(pygame.mouse.get_pos()):
                game = True
        if game: logic.evaluate_event(event)
    if game: 
        if(not logic.evaluate(keys_pressed)):
            logic.restart()
            game=False
            menu.lost()

    screen.fill((30, 30, 30))
    if game:logic.draw()
    else: menu.draw()

    pygame.display.flip()
    clock.tick(settings.FPS)
    if game: logic.ticks += 1
    if(logic.ticks>=16777216): logic.ticks = 0 #2^24 
# Ukončenie a upratanie programu
pygame.quit()