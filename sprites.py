import random
import math
import os
import pygame
from config import *


class Ship(pygame.sprite.Sprite):
    """Класс управляемого космического корабля на основе player.png."""

    def __init__(self):
        super().__init__()
        # Указываем путь к картинке внутри подпапки images
        img_path = os.path.join("images", "player.png")
        try:
            self.base_image = pygame.image.load(img_path).convert_alpha()
        except pygame.error:
            self.base_image = pygame.Surface((40, 40), pygame.SRCALPHA)
            pygame.draw.polygon(self.base_image, WHITE, [(40, 20), (0, 5), (5, 20), (0, 35)])

        self.base_image = pygame.transform.scale(self.base_image, (45, 45))

        # Создаем изображение со включенным двигателем (дорисовываем пламя сзади)
        self.thrust_image = pygame.Surface((65, 45), pygame.SRCALPHA)
        self.thrust_image.blit(self.base_image, (20, 0))

        self.image = self.base_image
        self.rect = self.image.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))

        self.x, self.y = float(self.rect.centerx), float(self.rect.centery)
        self.vx, self.vy = 0.0, 0.0
        self.angle = 0.0

    def update(self, keys):
        if keys[pygame.K_LEFT]:
            self.angle += SHIP_ROT_SPEED
        if keys[pygame.K_RIGHT]:
            self.angle -= SHIP_ROT_SPEED

        if keys[pygame.K_UP]:
            img_with_fire = self.thrust_image.copy()
            fire_color = random.choice([(255, 69, 0), (255, 140, 0), (255, 215, 0)])
            pygame.draw.polygon(img_with_fire, fire_color, [
                (20, 22),
                (0, 14 + random.randint(-2, 2)),
                (5, 22),
                (0, 30 + random.randint(-2, 2))
            ])
            current_base_img = img_with_fire

            rad = math.radians(self.angle)
            self.vx += math.cos(rad) * SHIP_THRUST
            self.vy -= math.sin(rad) * SHIP_THRUST
        else:
            current_base_img = self.base_image

        self.vx *= SHIP_FRICTION
        self.vy *= SHIP_FRICTION
        self.x += self.vx
        self.y += self.vy

        self.x %= SCREEN_WIDTH
        self.y %= SCREEN_HEIGHT

        rotated_image = pygame.transform.rotate(current_base_img, self.angle)
        self.rect = rotated_image.get_rect(center=(int(self.x), int(self.y)))
        self.image = rotated_image

    def reset(self):
        self.x, self.y = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
        self.vx, self.vy = 0.0, 0.0
        self.angle = 0.0


class Asteroid(pygame.sprite.Sprite):
    """Класс летящего астероида на основе stone.png."""

    def __init__(self):
        super().__init__()
        img_path = os.path.join("images", "stone.png")
        try:
            self.original_image = pygame.image.load(img_path).convert_alpha()
            size = random.randint(40, 75)
            self.original_image = pygame.transform.scale(self.original_image, (size, size))
        except pygame.error:
            radius = random.randint(20, 35)
            self.original_image = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(self.original_image, (128, 128, 128), (radius, radius), radius)

        self.image = self.original_image
        self.rect = self.image.get_rect(
            center=(random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT))
        )

        self.x, self.y = float(self.rect.centerx), float(self.rect.centery)
        self.vx = random.uniform(-2.2, 2.2)
        self.vy = random.uniform(-2.2, 2.2)
        self.angle = 0.0
        self.rot_speed = random.uniform(-2.5, 2.5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.angle += self.rot_speed

        self.x %= SCREEN_WIDTH
        self.y %= SCREEN_HEIGHT

        rotated_image = pygame.transform.rotate(self.original_image, self.angle)
        self.rect = rotated_image.get_rect(center=(int(self.x), int(self.y)))
        self.image = rotated_image


class Missile(pygame.sprite.Sprite):
    """Класс летящего снаряда на основе shot.png."""

    def __init__(self, x, y, angle):
        super().__init__()
        img_path = os.path.join("images", "shot.png")
        try:
            self.image = pygame.image.load(img_path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (14, 14))
        except pygame.error:
            self.image = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(self.image, (255, 0, 0), (4, 4), 4)

        self.rect = self.image.get_rect(center=(int(x), int(y)))
        self.x, self.y = float(x), float(y)

        rad = math.radians(angle)
        self.vx = math.cos(rad) * MISSILE_SPEED
        self.vy = -math.sin(rad) * MISSILE_SPEED
        self.lifetime = MISSILE_LIFETIME

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1

        if self.lifetime <= 0:
            self.kill()

        self.x %= SCREEN_WIDTH
        self.y %= SCREEN_HEIGHT
        self.rect.center = (int(self.x), int(self.y))


class Explosion(pygame.sprite.Sprite):
    """Класс тайловой покадровой анимации взрыва из текстуры bang.png."""

    def __init__(self, center):
        super().__init__()
        self.frames = []
        img_path = os.path.join("images", "bang.png")

        try:
            sheet = pygame.image.load(img_path).convert_alpha()
            sheet_width, sheet_height = sheet.get_size()
            frame_size = sheet_height

            for i in range(sheet_width // frame_size):
                sub_rect = pygame.Rect(i * frame_size, 0, frame_size, frame_size)
                frame = sheet.subsurface(sub_rect)
                frame = pygame.transform.scale(frame, (70, 70))
                self.frames.append(frame)
        except pygame.error:
            for i in range(1, 10):
                frame = pygame.Surface((60, 60), pygame.SRCALPHA)
                pygame.draw.circle(frame, (255, 150 - i * 15, 0), (30, 30), i * 3)
                self.frames.append(frame)

        if not self.frames:
            self.kill()
            return

        self.frame_index = 0
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect(center=center)
        self.animation_speed = 0.5
        self.current_frame = 0.0

    def update(self):
        self.current_frame += self.animation_speed
        if self.current_frame >= len(self.frames):
            self.kill()
        else:
            self.image = self.frames[int(self.current_frame)]
