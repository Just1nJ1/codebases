import pygame
import math
from config import *
from sprites import sprite_manager

class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, target):
        super().__init__()
        self.image = sprite_manager.get_image('projectile')
        self.rect = self.image.get_rect(center=(x, y))
        self.target = target
        self.speed = PROJECTILE_SPEED
        self.damage = TOWER_DAMAGE
        
        self.pos = pygame.math.Vector2(x, y)
        
        # Calculate fixed direction for straight-line trajectory
        target_pos = pygame.math.Vector2(target.rect.center)
        diff = target_pos - self.pos
        if diff.length() > 0:
            self.direction = diff.normalize()
        else:
            self.direction = pygame.math.Vector2(0, 0)

    def update(self):
        if not self.target.alive():
            self.kill()
            return

        self.pos += self.direction * self.speed
        self.rect.center = self.pos

        # Check collision
        if self.rect.colliderect(self.target.rect):
            self.target.take_damage(self.damage)
            self.kill()

