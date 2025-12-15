import pygame
import time
from config import *
from sprites import sprite_manager
from projectile import Projectile

class Tower(pygame.sprite.Sprite):
    def __init__(self, x, y, projectile_group, tower_type='normal'):
        super().__init__()
        self.tower_type = tower_type
        data = TOWER_TYPES[tower_type]
        self.image = sprite_manager.get_image(f'tower_placed_{tower_type}')
        self.rect = self.image.get_rect(center=(x, y))
        self.range = data['range']
        self.damage = data['damage']
        self.cooldown = data['cooldown']
        self.last_shot_time = 0
        self.projectile_group = projectile_group
        self.cost = data['cost']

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
                if dist < min_dist:
                    min_dist = dist
                    closest_enemy = enemy
        
        return closest_enemy

    def shoot(self, target):
        proj = Projectile(self.rect.centerx, self.rect.centery, target, self.tower_type, self.damage, self.enemies_group, self.explosions_group)
        self.projectile_group.add(proj)

    def draw_range(self, surface):
        # Optional: visualize range
        pass
