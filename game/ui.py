import pygame
import math
from config import *

class UI:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont(None, 24)
        self.small_font = pygame.font.SysFont(None, 18)
        self.shop_font = pygame.font.SysFont(None, SHOP_TEXT_FONT_SIZE)
        self.shop_title_font = pygame.font.SysFont(None, 36)
        
        # Shop clickable areas (rects for each tower type)
        self.shop_rects = {}
        self.init_shop_rects()
        
    def init_shop_rects(self):
        """Calculate clickable rects for shop towers"""
        x, y = SHOP_POS
        num_types = len(TOWER_TYPES)
        item_width = 120
        item_height = SHOP_HEIGHT - 60
        margin = SHOP_MARGIN
        left_padding = (SHOP_WIDTH - num_types * item_width - (num_types - 1) * margin) // 2
        for i, ttype in enumerate(TOWER_TYPES.keys()):
            rect_x = x + left_padding + i * (item_width + margin)
            rect_y = y + 40  # Below title area
            self.shop_rects[ttype] = pygame.Rect(rect_x, rect_y, item_width, item_height)
        
    def draw(self, player, wave, max_waves, selected_type='normal', remaining_cooldown=0.0, all_remaining={}):
        # Stats
        money_text = self.font.render(f"Money: ${player.money}", True, WHITE)
        lives_text = self.font.render(f"Lives: {player.lives}", True, WHITE)
        wave_text = self.font.render(f"Wave: {wave + 1}/{max_waves}", True, WHITE)
        
        self.screen.blit(money_text, (10, 10))
        self.screen.blit(lives_text, (150, 10))
        self.screen.blit(wave_text, (280, 10))

        # Selected tower
        type_text = self.small_font.render(f"Selected: {selected_type} - ${TOWER_TYPES[selected_type]['cost']}", True, YELLOW)
        self.screen.blit(type_text, (10, 40))

        # Instructions
        instr_text = self.small_font.render("Click shop icons or 1-4 keys | Click map to place", True, YELLOW)
        self.screen.blit(instr_text, (10, 60))

        # Draw shop panel
        self.draw_shop(selected_type, remaining_cooldown, all_remaining)

    def draw_shop(self, selected_type, remaining_cooldown=0.0, all_remaining={}):
        # Shop background
        shop_rect = pygame.Rect(SHOP_POS[0], SHOP_POS[1], SHOP_WIDTH, SHOP_HEIGHT)
        pygame.draw.rect(self.screen, SHOP_BG_COLOR, shop_rect)
        pygame.draw.rect(self.screen, WHITE, shop_rect, 2)  # Border
        
        # Title centered top
        shop_title = self.shop_title_font.render("Tower Shop", True, WHITE)
        title_rect = shop_title.get_rect(center=(shop_rect.centerx, shop_rect.top + 20))
        self.screen.blit(shop_title, title_rect)
        
        # Tower categories (images with baked cost/key)
        from sprites import sprite_manager
        
        for i, ttype in enumerate(TOWER_TYPES.keys()):
            rect = self.shop_rects[ttype]
            data = TOWER_TYPES[ttype]
            
            # Highlight selected
            if ttype == selected_type:
                pygame.draw.rect(self.screen, YELLOW, rect, 3)
            
            # Preview image (shop version with overlays)
            preview = sprite_manager.get_image(f'tower_shop_{ttype}')
            if preview:
                preview_rect = preview.get_rect(center=rect.center)
                self.screen.blit(preview, preview_rect)
            
            # Cooldown indicator: running progress circle (per type, always if active)
            remaining = all_remaining.get(ttype, 0.0)
            if remaining > 0:
                total_cd_sec = TOWER_PLACEMENT_COOLDOWN / 1000.0
                progress = 1 - (remaining / total_cd_sec)  # 0=full CD, 1=ready
                
                center = rect.center
                radius = min(rect.width, rect.height) // 4  # Adjust size
                
                # Gray background circle outline
                pygame.draw.circle(self.screen, GRAY, center, radius, 5)
                
                # Green filling arc for progress (clockwise from top)
                if progress > 0:
                    start_angle = -math.pi / 2
                    end_angle = start_angle + progress * 2 * math.pi
                    arc_rect = pygame.Rect(center[0] - radius, center[1] - radius, radius * 2, radius * 2)
                    pygame.draw.arc(self.screen, GREEN, arc_rect, start_angle, end_angle, 5)
                
                # Optional gray overlay for emphasis (smaller during CD)
                overlay_alpha = 100 + int(50 * progress)  # Fade out as ready
                gray_surf = pygame.Surface((50, 50), pygame.SRCALPHA)
                pygame.draw.circle(gray_surf, (128, 128, 128, overlay_alpha), (25, 25), 25)
                self.screen.blit(gray_surf, (center[0] - 25, center[1] - 25))
            
            # Text only for selected
            if ttype == selected_type and remaining_cooldown > 0:
                timer_text = self.shop_font.render(f"CD: {remaining_cooldown:.1f}s", True, RED)
                timer_rect = timer_text.get_rect(center=rect.center, top=rect.bottom - 25)
                self.screen.blit(timer_text, timer_rect)

    def get_shop_clicked_type(self, pos):
        """Return tower type if clicked in shop rect"""
        for ttype, rect in self.shop_rects.items():
            if rect.collidepoint(pos):
                return ttype
        return None

    def draw_game_over(self):
        text = self.font.render("GAME OVER", True, RED)
        rect = text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
        self.screen.blit(text, rect)

    def draw_victory(self):
        text = self.font.render("VICTORY!", True, GREEN)
        rect = text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
        self.screen.blit(text, rect)
