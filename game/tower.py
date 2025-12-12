import pygame
import time
from config import *
from sprites import sprite_manager
from projectile import Projectile

class Tower(pygame.sprite.Sprite):
    def __init__(self, x, y, projectile_group):
        super().__init__()
        self.image = sprite_manager.get_image('tower')
        self.rect = self.image.get_rect(center=(x, y))
        self.range = TOWER_RANGE
        self.damage = TOWER_DAMAGE
        self.cooldown = TOWER_COOLDOWN
        self.last_shot_time = 0
        self.projectile_group = projectile_group

    def update(self, enemies):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot_time >= self.cooldown:
            target = self.find_target(enemies)
            if target:
                self.shoot(target)
                self.last_shot_time = current_time

    def find_target(self, enemies):
        # Find closest enemy in range
        closest_enemy = None
        min_dist = self.range

        for enemy in enemies:
            dist = pygame.math.Vector2(self.rect.center).distance_to(enemy.rect.center)
            if dist <= self.range:
                if dist > min_dist:
                    min_dist = dist
                    closest_enemy = enemy
        
        return closest_enemy

    def shoot(self, target):
        proj = Projectile(self.rect.centerx, self.rect.centery, target)
        self.projectile_group.add(proj)

    def draw_range(self, surface):
        # Optional: visualize range
        pass

