import pygame
from config import *

class SpriteManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SpriteManager, cls).__new__(cls)
            cls._instance.images = {}
            cls._instance.effects = {}
            cls._instance.font_cache = {}  # Cache fonts
            cls._instance.create_placeholders()
        return cls._instance
    
    def get_font(self, size):
        key = size
        if key not in self.font_cache:
            if not pygame.font.get_init():
                pygame.font.init()
            self.font_cache[key] = pygame.font.SysFont(None, size)  # Portable default
        return self.font_cache[key]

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

        # Create tower sprites for each type with overlays
        font = self.get_font(TOWER_TEXT_FONT_SIZE)
        for ttype, data in TOWER_TYPES.items():
            # Placed tower (no overlays, standard size)
            placed_surf = pygame.Surface((40, 40), pygame.SRCALPHA)
            pygame.draw.rect(placed_surf, data['color'], (5, 5, 30, 30))
            pygame.draw.rect(placed_surf, BLACK, (15, 15, 10, 10))  # Turret
            self.images[f'tower_placed_{ttype}'] = placed_surf
            
            # Shop preview (with overlays, larger for visibility)
            shop_surf = pygame.Surface((SHOP_PREVIEW_SIZE[0], SHOP_PREVIEW_SIZE[1] + 10), pygame.SRCALPHA)
            # Base (scaled up slightly)
            base_rect = pygame.Rect(5, 5, SHOP_PREVIEW_SIZE[0]-10, SHOP_PREVIEW_SIZE[1]-20)
            pygame.draw.rect(shop_surf, data['color'], base_rect)
            turret_rect = pygame.Rect(base_rect.centerx - 5, base_rect.centery - 5, 10, 10)
            pygame.draw.rect(shop_surf, BLACK, turret_rect)
            
            # Cost text bottom left
            cost_text = font.render(f"${data['cost']}", True, TOWER_TEXT_COLOR)
            shop_surf.blit(cost_text, (5, SHOP_PREVIEW_SIZE[1] - 15))
            
            # Key text bottom right
            key_map = {'normal': '1', 'ice': '2', 'fire': '3', 'poison': '4'}
            key_text = font.render(key_map.get(ttype, '?'), True, TOWER_TEXT_COLOR)
            shop_surf.blit(key_text, (SHOP_PREVIEW_SIZE[0] - 20, SHOP_PREVIEW_SIZE[1] - 15))
            
            self.images[f'tower_shop_{ttype}'] = shop_surf

        # Explosion animation frames (simple expanding circles)
        self.effects['explosion_frames'] = []
        for i in range(EXPLOSION_FRAMES):
            size = 10 + i * 5
            frame = pygame.Surface((size, size), pygame.SRCALPHA)
            alpha = max(255 - i * 25, 0)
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

    def get_scaled_tower_image(self, ttype, scale_size):
        """Helper for other previews if needed"""
        img = self.get_image(f'tower_placed_{ttype}')
        if img:
            scaled = pygame.transform.scale(img, scale_size)
            return scaled
        return None

# Global instance
sprite_manager = SpriteManager()
