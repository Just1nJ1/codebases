import pygame
from config import *

class UI:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.small_font = pygame.font.SysFont("Arial", 18)
        
    def draw(self, player, wave, max_waves, selected_type='normal'):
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
        instr_text = self.font.render("1:Normal 2:Ice 3:Fire 4:Poison | Click to place", True, YELLOW)
        self.screen.blit(instr_text, (SCREEN_WIDTH - 400, 10))

    def draw_game_over(self):
        text = self.font.render("GAME OVER", True, RED)
        rect = text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
        self.screen.blit(text, rect)

    def draw_victory(self):
        text = self.font.render("VICTORY!", True, GREEN)
        rect = text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
        self.screen.blit(text, rect)
