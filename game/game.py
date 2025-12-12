import pygame
import sys
from config import *
from player import Player
from levels import Level
from enemy import Enemy
from tower import Tower
from projectile import Projectile, Explosion
from ui import UI
from sprites import sprite_manager

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.player = Player()
        self.level = Level()
        self.ui = UI(self.screen)
        
        # Groups
        self.enemies = pygame.sprite.Group()
        self.towers = pygame.sprite.Group()
        self.projectiles = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        self.floating_damages = pygame.sprite.Group()
        
        # Tower selection
        self.selected_tower_type = 'normal'
        available_types = list(TOWER_TYPES.keys())
        
        # Wave management
        self.current_wave = 0
        self.enemies_spawned = 0
        self.last_spawn_time = 0
        self.wave_in_progress = False
        self.game_over = False
        self.victory = False

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.events()
            self.update()
            self.draw()
        pygame.quit()
        sys.exit()

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self.handle_key(event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not self.game_over and not self.victory:
                    self.handle_click(event.pos)

    def handle_key(self, key):
        types_map = {
            pygame.K_1: 'normal',
            pygame.K_2: 'ice',
            pygame.K_3: 'fire',
            pygame.K_4: 'poison'
        }
        if key in types_map:
            self.selected_tower_type = types_map[key]

    def handle_click(self, pos):
        ttype = self.selected_tower_type
        data = TOWER_TYPES[ttype]
        if self.player.can_afford(data['cost']):
            if self.is_valid_tower_pos(pos):
                tower = Tower(pos[0], pos[1], self.projectiles, ttype)
                tower.enemies_group = self.enemies
                tower.explosions_group = self.explosions
                self.towers.add(tower)
                self.player.spend_money(data['cost'])

    def is_valid_tower_pos(self, pos):
        # Basic check: not too close to path
        # In a real grid system, we'd check grid occupancy
        path = self.level.get_path()
        for i in range(len(path) - 1):
            p1 = pygame.math.Vector2(path[i])
            p2 = pygame.math.Vector2(path[i+1])
            p3 = pygame.math.Vector2(pos)
            
            # Distance from point to line segment
            line_len = p1.distance_to(p2)
            if line_len == 0: continue
            t = ((p3.x - p1.x) * (p2.x - p1.x) + (p3.y - p1.y) * (p2.y - p1.y)) / (line_len * line_len)
            t = max(0, min(1, t))
            projection = p1 + t * (p2 - p1)
            dist = p3.distance_to(projection)
            
            if dist < 30: # Too close to path
                return False
                
        # Check against other towers
        for tower in self.towers:
            if tower.rect.collidepoint(pos):
                return False
                
        return True

    def update(self):
        if self.game_over or self.victory:
            return

        self.spawn_enemies()
        
        self.enemies.update()
        self.towers.update(self.enemies.sprites())  # Pass list
        self.projectiles.update()
        self.explosions.update()
        self.floating_damages.update()
        
        self.check_wave_status()

    def spawn_enemies(self):
        wave_data = self.level.get_wave(self.current_wave)
        if not wave_data:
            return

        current_time = pygame.time.get_ticks()
        if self.enemies_spawned < wave_data['count']:
            if current_time - self.last_spawn_time > wave_data['interval']:
                enemy = Enemy(self.level.get_path())
                enemy.set_callbacks(self.on_enemy_death, self.on_enemy_finish)
                enemy.set_damage_group(self.floating_damages)
                self.enemies.add(enemy)
                self.enemies_spawned += 1
                self.last_spawn_time = current_time
                self.wave_in_progress = True

    def check_wave_status(self):
        wave_data = self.level.get_wave(self.current_wave)
        if not wave_data:
            if len(self.enemies) == 0:
                self.victory = True
            return

        if self.enemies_spawned >= wave_data['count'] and len(self.enemies) == 0:
            # Wave complete
            self.current_wave += 1
            self.enemies_spawned = 0
            # Optional: Add delay between waves logic here
            
    def on_enemy_death(self, enemy):
        self.player.earn_money(enemy.reward)
        self.player.add_score(enemy.reward)

    def on_enemy_finish(self, enemy):
        if self.player.lose_life():
            self.game_over = True

    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw path
        path = self.level.get_path()
        if len(path) >= 2:
            pygame.draw.lines(self.screen, GRAY, False, path, 40)

        self.enemies.draw(self.screen)
        
        # Draw health bars for enemies
        for enemy in self.enemies:
            enemy.draw_health_bar(self.screen)
        
        self.towers.draw(self.screen)
        self.projectiles.draw(self.screen)
        self.explosions.draw(self.screen)
        self.floating_damages.draw(self.screen)
        
        self.ui.draw(self.player, self.current_wave, len(self.level.waves), self.selected_tower_type)
        
        if self.game_over:
            self.ui.draw_game_over()
        elif self.victory:
            self.ui.draw_victory()
            
        pygame.display.flip()
