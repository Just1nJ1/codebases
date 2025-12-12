import pygame
from config import *
from sprites import sprite_manager

class Enemy(pygame.sprite.Sprite):
    def __init__(self, path):
        super().__init__()
        self.image = sprite_manager.get_image('enemy')
        self.rect = self.image.get_rect()
        self.path = path
        self.path_index = 0
        self.pos = pygame.math.Vector2(path[0])
        self.rect.center = self.pos
        
        self.speed = ENEMY_SPEED
        self.health = ENEMY_HEALTH
        self.max_health = ENEMY_HEALTH
        self.reward = ENEMY_REWARD
        self.on_death_callback = None
        self.on_finish_callback = None

    def update(self):
        if self.path_index < len(self.path) - 1:
            target = pygame.math.Vector2(self.path[self.path_index + 1])
            direction = target - self.pos
            
            if direction.length() < self.speed:
                self.pos = target
                self.path_index += 1
            else:
                self.pos += direction.normalize() * self.speed
            
            self.rect.center = self.pos
        else:
            # Reached the end
            if self.on_finish_callback:
                self.on_finish_callback(self)
            self.kill()

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            if self.on_death_callback:
                self.on_death_callback(self)
            self.kill()

    def set_callbacks(self, on_death, on_finish):
        self.on_death_callback = on_death
        self.on_finish_callback = on_finish

