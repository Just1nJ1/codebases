import pygame
from config import *

class SpriteManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SpriteManager, cls).__new__(cls)
            cls._instance.images = {}
            cls._instance.effects = {}
            cls._instance.create_placeholders()
        return cls._instance

    def create_placeholders(self):
        # Enemy Sprite (Red Circle)
        enemy_surf = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(enemy_surf, RED, (15, 15), 15)
        self.images['enemy'] = enemy_surf

        # Base/End Sprite (Green House)
        base_surf = pygame.Surface((50, 50), pygame.SRCALPHA)
        base_surf.fill(GREEN)
        self.images['base'] = base_surf

        # Projectile Sprite base (Yellow small circle)
        proj_surf = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(proj_surf, YELLOW, (5, 5), 5)
        self.images['projectile_base'] = proj_surf

        # Create tower sprites for each type
        for ttype, data in TOWER_TYPES.items():
            tower_surf = pygame.Surface((40, 40), pygame.SRCALPHA)
            # Base
            pygame.draw.rect(tower_surf, data['color'], (5, 5, 30, 30))
            # Turret
            pygame.draw.rect(tower_surf, BLACK, (15, 15, 10, 10))
            self.images[f'tower_{ttype}'] = tower_surf

        # Explosion animation frames (simple expanding circles)
        self.effects['explosion_frames'] = []
        for i in range(EXPLOSION_FRAMES):
            size = 10 + i * 5
            frame = pygame.Surface((size, size), pygame.SRCALPHA)
            alpha = max(255 - i * 25, 0)
            color = (*ORANGE, alpha)
            pygame.draw.circle(frame, ORANGE, (size//2, size//2), size//2)
            frame.set_alpha(alpha)
            self.effects['explosion_frames'].append(frame)

    def get_image(self, name):
        return self.images.get(name)

    def get_explosion_frame(self, frame_idx):
        frames = self.effects.get('explosion_frames', [])
        if 0 <= frame_idx < len(frames):
            return frames[frame_idx]
        return None

# Global instance
sprite_manager = SpriteManager()
