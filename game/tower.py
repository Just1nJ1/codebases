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
        proj = Projectile(self.rect.centerx, self.rect.centery, target, self.tower_type, self.damage, self.enemies_group, self.explosions_group, game=self.game)
        self.projectile_group.add(proj)
        if self.game and 'shoot' in self.game.sounds:
            self.game.sounds['shoot'].play()

    def draw_range(self, surface):
        # Optional: visualize range
        pass

    def __init__(self, x, y, projectile_group, tower_type='normal', game=None):
        super().__init__()
        self.game = game
        self.tower_type = tower_type
        data = TOWER_TYPES[tower_type]
        self.base_cost = data['cost']
        self.level = 1
        self.upgrade_level_max = 3
        self.image = sprite_manager.get_image(f'tower_placed_{tower_type}')
        self.rect = self.image.get_rect(center=(x, y))
        self.grid_ix = x // GRID_SIZE
        self.grid_iy = y // GRID_SIZE
        self.range = data['range']
        self.damage = data['damage']
        self.cooldown = data['cooldown']
        self.last_shot_time = 0
        self.projectile_group = projectile_group
        self.cost = self.base_cost  # Current cost for sell/UI

    def get_upgrade_cost(self):
        return self.base_cost * (1.5 ** (self.level - 1))

    def get_sell_price(self):
        return self.base_cost * 0.7 * self.level

    def upgrade(self):
        if self.level < self.upgrade_level_max:
            self.level += 1
            self.damage = int(self.damage * 1.3)
            self.range += 15
            self.cooldown = max(100, int(self.cooldown * 0.85))
            # Visual upgrade: scale slightly larger
            scale_factor = 1 + 0.1 * self.level
            old_center = self.rect.center
            self.image = pygame.transform.scale(self.image, (int(40 * scale_factor), int(40 * scale_factor)))
            self.rect = self.image.get_rect(center=old_center)
            print(f"Tower upgraded to level {self.level}")  # Temp log

    def sell(self, game):
        refund = self.get_sell_price()
        game.player.earn_money(refund)
        game.grid_occupied.discard((self.grid_ix, self.grid_iy))  # Safe remove
        self.kill()
