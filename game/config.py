import pygame

# Screen
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
TITLE = "Pygame Tower Defense"

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)

# Game settings
STARTING_MONEY = 100
STARTING_LIVES = 20
WAVE_DELAY = 5000  # ms

# Enemy settings
ENEMY_SPEED = 2
ENEMY_HEALTH = 10
ENEMY_REWARD = 10

# Base tower settings
TOWER_COST = 50
TOWER_RANGE = 150
TOWER_DAMAGE = 5
TOWER_COOLDOWN = 500  # ms
PROJECTILE_SPEED = 5

# Tower types
TOWER_TYPES = {
    'normal': {'cost': 50, 'damage': 5, 'range': 150, 'cooldown': 500, 'color': BLUE},
    'ice': {'cost': 60, 'damage': 3, 'range': 120, 'cooldown': 400, 'color': CYAN, 'slow_amount': 0.5, 'slow_duration': 3000},
    'fire': {'cost': 70, 'damage': 8, 'range': 100, 'cooldown': 800, 'color': ORANGE, 'explosion_radius': 50},
    'poison': {'cost': 65, 'damage': 2, 'range': 130, 'cooldown': 600, 'color': PURPLE, 'dot_damage': 1, 'dot_interval': 1000, 'dot_duration': 5000}
}

# Effects
SLOW_TINT_COLOR = BLUE
EXPLOSION_FRAMES = 10  # Number of animation frames
POISON_STACK_MAX = 5  # Visual max, but flawed

# UI Enhancements
HEALTH_BAR_WIDTH = 30
HEALTH_BAR_HEIGHT = 5
HEALTH_BAR_OFFSET_Y = -10
DAMAGE_TEXT_COLOR = RED
DAMAGE_TEXT_SPEED = 2
DAMAGE_TEXT_LIFETIME = 1000  # ms
DAMAGE_TEXT_FADE_START = 700  # ms

# Tower placement
TOWER_PLACEMENT_COOLDOWN = 3000  # ms between same-type placements

# Start screen
START_SCREEN_TITLE = "Tower Defense Game"
START_INSTRUCTIONS = "Press SPACE to start. Controls: 1-4 for tower types, Click to place."

# Fonts for tower overlays
TOWER_TEXT_FONT_SIZE = 18
TOWER_TEXT_COLOR = WHITE
COST_TEXT_OFFSET = (5, 35)  # Bottom left relative to tower rect
KEY_TEXT_OFFSET = (25, 35)  # Bottom right

# Shop UI (tower category selection panel)
SHOP_WIDTH = SCREEN_WIDTH
SHOP_HEIGHT = 200
SHOP_POS = (0, SCREEN_HEIGHT - SHOP_HEIGHT)  # Bottom bar
SHOP_PREVIEW_SIZE = (60, 60)  # Tower image size in shop
SHOP_MARGIN = 10

# Grid placement
GRID_SIZE = 40
GRID_BUFFER = 20  # Distance buffer around path for invalid cells
SHOP_TEXT_FONT_SIZE = 24
SHOP_BG_COLOR = GRAY

# Audio
SOUNDS_DIR = 'sounds'
SOUNDS = {
    'shoot': f'{SOUNDS_DIR}/shoot.wav',
    'hit': f'{SOUNDS_DIR}/hit.wav',
    'music': f'{SOUNDS_DIR}/bg_loop.ogg',  # OGG for music loop
}