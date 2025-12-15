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
        
        self.game_state = 0  # 0: start screen, 1: playing
        self.player = None
        self.level = None
        self.ui = None
        
        # Groups (init on start)
        self.enemies = None
        self.towers = None
        self.projectiles = None
        self.explosions = None
        self.floating_damages = None
        
        # Tower selection
        self.selected_tower_type = 'normal'
        self.last_placement_times = {k: 0 for k in TOWER_TYPES.keys()}
        self.preview_pos = None
        self.last_mouse_pos = None
        available_types = list(TOWER_TYPES.keys())
        
        # Wave management
        self.current_wave = 0
        self.enemies_spawned = 0
        self.last_spawn_time = 0
        self.wave_in_progress = False
        self.game_over = False
        self.victory = False

    def init_game(self):
        """Initialize playing state"""
        self.player = Player()
        self.level = Level()
        self.ui = UI(self.screen)
        
        # Groups
        self.enemies = pygame.sprite.Group()
        self.towers = pygame.sprite.Group()
        self.projectiles = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        self.floating_damages = pygame.sprite.Group()


    def run(self):
        while self.running:
            self.clock.tick(FPS)
            if self.game_state == 0:  # Start screen
                self.draw_start_screen()
                self.handle_start_events()
            else:  # Playing
                self.events()
                self.update()
                self.draw()
        pygame.quit()
        sys.exit()

    def draw_start_screen(self):
        self.screen.fill(BLACK)
        
        font_large = pygame.font.SysFont(None, 48)
        font_small = pygame.font.SysFont(None, 24)
        
        # Title
        title = font_large.render(START_SCREEN_TITLE, True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 100))
        self.screen.blit(title, title_rect)
        
        # Instructions
        instr1 = font_small.render(START_INSTRUCTIONS, True, WHITE)
        instr1_rect = instr1.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.screen.blit(instr1, instr1_rect)
        
        # Prompt
        prompt = font_small.render("Press SPACE or CLICK to start", True, YELLOW)
        prompt_rect = prompt.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 50))
        self.screen.blit(prompt, prompt_rect)
        
        pygame.display.flip()

    def handle_start_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.game_state = 1
                self.init_game()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self.game_state = 1
                self.init_game()


    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self.handle_key(event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not self.game_over and not self.victory:
                    # Check shop click first
                    shop_type = self.ui.get_shop_clicked_type(event.pos)
                    if shop_type:
                        self.selected_tower_type = shop_type
                        self.preview_pos = None
                    else:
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
            self.preview_pos = None

    def handle_click(self, pos):
        ttype = self.selected_tower_type
        data = TOWER_TYPES[ttype]
        current_time = pygame.time.get_ticks()
        
        # Cooldown check per type
        if current_time - self.last_placement_times[ttype] < TOWER_PLACEMENT_COOLDOWN:
            return  # Too soon, no place
        
        if self.player.can_afford(data['cost']):
            if self.is_valid_tower_pos(pos):
                tower = Tower(pos[0], pos[1], self.projectiles, ttype)
                tower.enemies_group = self.enemies
                tower.explosions_group = self.explosions
                self.towers.add(tower)
            self.player.spend_money(data['cost'])
            self.last_placement_times[ttype] = current_time  # Update per type

    def is_valid_tower_pos(self, pos):
        # Exclude shop area from valid placement
        shop_rect = pygame.Rect(SHOP_POS[0], SHOP_POS[1], SHOP_WIDTH, SHOP_HEIGHT)
        if shop_rect.collidepoint(pos):
            return False
        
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

    def update_preview(self):
        mouse_pos = pygame.mouse.get_pos()
        if self.game_state != 1 or self.game_over or self.victory:
            return
        if self.last_mouse_pos is None:
            self.last_mouse_pos = mouse_pos
            return
        delta_x = mouse_pos[0] - self.last_mouse_pos[0]
        delta_y = mouse_pos[1] - self.last_mouse_pos[1]
        self.last_mouse_pos = mouse_pos
        valid = self.is_valid_tower_pos(mouse_pos)
        if valid:
            ttype = self.selected_tower_type
            if self.preview_pos is None:
                self.preview_pos = [float(mouse_pos[0]), float(mouse_pos[1])]
            else:
                self.preview_pos[0] += delta_x
                self.preview_pos[1] += delta_y
        # Freeze when invalid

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
        self.update_preview()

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
        
        # Preview tower and range
        if self.preview_pos is not None:
            ttype = self.selected_tower_type
            data = TOWER_TYPES[ttype]
            pos = (int(self.preview_pos[0]), int(self.preview_pos[1]))
            # Range circle
            pygame.draw.circle(self.screen, GREEN, pos, data['range'], 2)
            
            # Ghost tower semi-transparent
            ghost_img = sprite_manager.get_image(f'tower_placed_{ttype}')
            if ghost_img:
                ghost_surf = ghost_img.copy()
                ghost_surf.set_alpha(128)
                ghost_rect = ghost_surf.get_rect(center=pos)
                self.screen.blit(ghost_surf, ghost_rect)
        
        current_time = pygame.time.get_ticks()
        remaining_cooldown = max(0, TOWER_PLACEMENT_COOLDOWN - (current_time - self.last_placement_times[self.selected_tower_type])) / 1000.0
        
        self.ui.draw(self.player, self.current_wave, len(self.level.waves), self.selected_tower_type, remaining_cooldown)
        
        if self.game_over:
            self.ui.draw_game_over()
        elif self.victory:
            self.ui.draw_victory()
            
        pygame.display.flip()
