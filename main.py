import sys
import random
import math
import pygame
from config import *
from sprites import Ship, Asteroid, Missile, Explosion


def create_static_background():
    """Создает неподвижный фон космоса со случайными далекими звездами."""
    bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    bg.fill((10, 8, 22))

    # Рисуем 150 маленьких неподвижных звезд разной яркости
    for _ in range(150):
        x = random.randint(0, SCREEN_WIDTH - 1)
        y = random.randint(0, SCREEN_HEIGHT - 1)
        brightness = random.randint(100, 255)
        pygame.draw.circle(bg, (brightness, brightness, brightness), (x, y), 1)
    return bg


def create_dynamic_background():
    """Создает движущийся полупрозрачный слой с астероидами на заднем плане."""
    bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)

    # Генерируем крупные полупрозрачные размытые астероиды на фоне
    for _ in range(8):
        x = random.randint(100, SCREEN_WIDTH - 100)
        y = random.randint(50, SCREEN_HEIGHT - 50)
        radius = random.randint(40, 80)

        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        # Полупрозрачный цвет (RGBA, где альфа = 60 из 255)
        pygame.draw.circle(surf, (80, 50, 70, 60), (radius, radius), radius)
        pygame.draw.circle(surf, (100, 70, 90, 40), (radius, radius), radius - 10)

        bg.blit(surf, (x - radius, y - radius))
    return bg


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Asteroids")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 26, bold=True)

    # Игровые показатели
    score = 0
    lives = 3
    is_playing = False

    # Спрайт-группы
    all_sprites = pygame.sprite.Group()
    asteroids = pygame.sprite.Group()
    missiles = pygame.sprite.Group()
    explosions = pygame.sprite.Group()

    player = Ship()

    # Заставка
    splash_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 75, 300, 150)

    # Создаем поверхности фонов
    static_bg = create_static_background()
    dynamic_bg = create_dynamic_background()
    bg_offset_x = 0.0  # Координата смещения динамического слоя

    # Таймер генерации астероидов
    SPAWN_EVENT = pygame.USEREVENT + 1
    pygame.time.set_timer(SPAWN_EVENT, ASTEROID_SPAWN_DELAY)

    # Главный цикл приложения
    while True:
        clock.tick(FRAME_RATE)
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN and not is_playing:
                # Старт игры только при клике строго внутри области заставки
                if splash_rect.collidepoint(event.pos):
                    is_playing = True
                    score = 0
                    lives = 3
                    all_sprites.empty()
                    asteroids.empty()
                    missiles.empty()
                    explosions.empty()
                    all_sprites.add(player)
                    player.reset()

            elif event.type == pygame.KEYDOWN and is_playing:
                if event.key == pygame.K_SPACE:
                    # Выстрел ракетой из носовой части корабля
                    rad = math.radians(player.angle)
                    nose_x = player.x + math.cos(rad) * 20
                    nose_y = player.y - math.sin(rad) * 20
                    missile = Missile(nose_x, nose_y, player.angle)
                    all_sprites.add(missile)
                    missiles.add(missile)

            elif event.type == SPAWN_EVENT and is_playing:
                if len(asteroids) < MAX_ASTEROIDS:
                    asteroid = Asteroid()
                    # Исключаем появление астероида прямо на игроке
                    if math.hypot(asteroid.x - player.x, asteroid.y - player.y) > 100:
                        all_sprites.add(asteroid)
                        asteroids.add(asteroid)

        if is_playing:
            player.update(keys)
            asteroids.update()
            missiles.update()
            explosions.update()

            # Обработка столкновений: Ракеты и Астероиды
            for missile in missiles:
                hit_asteroids = pygame.sprite.spritecollide(missile, asteroids, True)
                if hit_asteroids:
                    missile.kill()
                    for ast in hit_asteroids:
                        score += 1
                        expl = Explosion(ast.rect.center)
                        all_sprites.add(expl)
                        explosions.add(expl)

            # Обработка столкновений: Корабль и Астероиды
            hit_player = pygame.sprite.spritecollide(player, asteroids, True)
            if hit_player:
                for ast in hit_player:
                    expl = Explosion(player.rect.center)
                    all_sprites.add(expl)
                    explosions.add(expl)

                lives -= 1
                if lives <= 0:
                    is_playing = False  # Конец игры, возврат к заставке
                else:
                    player.reset()

        screen.blit(static_bg, (0, 0))

        bg_offset_x -= BG_DYNAMIC_SPEED
        if bg_offset_x <= -SCREEN_WIDTH:
            bg_offset_x = 0.0

        screen.blit(dynamic_bg, (int(bg_offset_x), 0))
        screen.blit(dynamic_bg, (int(bg_offset_x) + SCREEN_WIDTH, 0))

        if is_playing:
            all_sprites.draw(screen)
        else:
            pygame.draw.rect(screen, (40, 45, 90), splash_rect, border_radius=10)
            pygame.draw.rect(screen, WHITE, splash_rect, 2, border_radius=10)
            splash_text = font.render("CLICK TO START", True, WHITE)
            screen.blit(splash_text, splash_text.get_rect(center=splash_rect.center))

        # Отрисовка интерфейса (Жизни и Очки)
        lives_text = font.render(f"Lives: {lives}", True, GREEN)
        score_text = font.render(f"Score: {score}", True, GREEN)
        screen.blit(lives_text, (40, 20))
        screen.blit(score_text, (SCREEN_WIDTH - 150, 20))

        pygame.display.flip()


if __name__ == "__main__":
    main()
