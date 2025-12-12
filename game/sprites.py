import pygame
from config import *

class SpriteManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SpriteManager, cls).__new__(cls)
            cls._instance.images = {}
            cls._instance.create_placeholders()
        return cls._instance

    def create_placeholders(self):
        # Enemy Sprite (Red Circle)
        enemy_surf = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(enemy_surf, RED, (15, 15), 15)
        self.images['enemy'] = enemy_surf

        # Tower Sprite (Blue Square)
        tower_surf = pygame.Surface((40, 40), pygame.SRCALPHA)
        tower_surf.fill(BLUE)
        pygame.draw.rect(tower_surf, BLACK, (10, 10, 20, 20)) # turret
        self.images['tower'] = tower_surf

        # Projectile Sprite (Yellow small circle)
        proj_surf = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(proj_surf, YELLOW, (5, 5), 5)
        self.images['projectile'] = proj_surf
        
        # Base/End Sprite (Green House)
        base_surf = pygame.Surface((50, 50), pygame.SRCALPHA)
        base_surf.fill(GREEN)
        self.images['base'] = base_surf

    def get_image(self, name):
        return self.images.get(name)

# Global instance
sprite_manager = SpriteManager()

