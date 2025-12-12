import pygame
from config import *

class UI:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        
    def draw(self, player, wave, max_waves):
        # Background for UI bar
        # For simplicity, we just draw text on top left
        
        # Stats
        money_text = self.font.render(f"Money: ${player.money}", True, WHITE)
        lives_text = self.font.render(f"Lives: {player.lives}", True, WHITE)
        wave_text = self.font.render(f"Wave: {wave + 1}/{max_waves}", True, WHITE)
        
        self.screen.blit(money_text, (10, 10))
        self.screen.blit(lives_text, (150, 10))
        self.screen.blit(wave_text, (280, 10))

        # Instructions
        instr_text = self.font.render("Click to place Tower ($50)", True, YELLOW)
        self.screen.blit(instr_text, (SCREEN_WIDTH - 300, 10))

    def draw_game_over(self):
        text = self.font.render("GAME OVER", True, RED)
        rect = text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
        self.screen.blit(text, rect)

    def draw_victory(self):
        text = self.font.render("VICTORY!", True, GREEN)
        rect = text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
        self.screen.blit(text, rect)

