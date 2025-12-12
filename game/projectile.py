import pygame
import math
from config import *
from sprites import sprite_manager

class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, target, proj_type='normal', damage=TOWER_DAMAGE, enemies_group=None, explosions_group=None):
        super().__init__()
        self.type = proj_type
        self.damage = damage
        self.enemies_group = enemies_group
        self.explosions_group = explosions_group
        data = TOWER_TYPES.get(proj_type, TOWER_TYPES['normal'])
        
        # Type specific image
        self.base_image = sprite_manager.get_image('projectile_base')
        self.image = self.base_image.copy()
        color = data['color']
        self.image.fill(color, special_flags=pygame.BLEND_MULT)
        
        self.rect = self.image.get_rect(center=(x, y))
        self.target = target
        self.speed = PROJECTILE_SPEED
        self.pos = pygame.math.Vector2(x, y)
        
        # Fire specific
        self.exploded = False

    def update(self):
        if not self.target.alive():
            self.kill()
            return

        target_pos = pygame.math.Vector2(self.target.rect.center)
        direction = target_pos - self.pos
        if direction.length() > 0:
            direction = direction.normalize()
        
        self.pos += direction * self.speed
        self.rect.center = self.pos

        # Check collision
        if self.rect.colliderect(self.target.rect):
            self.hit_effect()
            self.kill()

    def hit_effect(self):
        if self.type == 'ice':
            duration = TOWER_TYPES['ice']['slow_duration']
            self.target.apply_slow(duration)
            # Small damage
            self.target.take_damage(self.damage)
        elif self.type == 'fire':
            # Damage target
            self.target.take_damage(self.damage)
            self.explode_nearby()
        elif self.type == 'poison':
            self.target.apply_poison(self.damage)
        else:  # normal
            self.target.take_damage(self.damage)

    def explode_nearby(self):
        if not self.enemies_group or not self.explosions_group:
            return
        # Create explosion animation
        explosion = Explosion(self.pos.x, self.pos.y)
        self.explosions_group.add(explosion)
        
        # Area damage
        radius = TOWER_TYPES['fire']['explosion_radius']
        for enemy in self.enemies_group:
            if enemy.alive():
                enemy_pos = pygame.math.Vector2(enemy.rect.center)
                dist = self.pos.distance_to(enemy_pos)
                if dist <= radius:
                    damage = self.damage * (1 - dist / radius)  # Falloff
                    enemy.take_damage(damage)

class Explosion(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.pos = pygame.math.Vector2(x, y)
        self.frame = 0
        self.max_frames = EXPLOSION_FRAMES
        self.image = sprite_manager.get_explosion_frame(0)
        self.rect = self.image.get_rect(center=self.pos)
        self.update_image()

    def update(self):
        self.frame += 1
        # Flaw: loops instead of one-time explosion
        if self.frame >= self.max_frames:
            self.frame = 0  # Restart animation instead of kill
        self.update_image()

    def update_image(self):
        frame_surf = sprite_manager.get_explosion_frame(self.frame)
        if frame_surf:
            self.image = frame_surf
            self.rect = self.image.get_rect(center=self.pos)
