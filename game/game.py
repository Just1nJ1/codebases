import pygame
import sys
import os
from config import *
from player import Player
from levels import Level
from enemy import Enemy, FloatingText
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
        self.preview_valid = None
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
        
        self.grid_occupied = set()
        
        # Audio init
        import os
        self.sounds = {}
        sounds_dir = SOUNDS_DIR
        try:
            pygame.mixer.init()
            for name, rel_path in SOUNDS.items():
                path = os.path.join(sounds_dir, os.path.basename(rel_path))
                if os.path.exists(path):
                    self.sounds[name] = pygame.mixer.Sound(path)
            if 'music' in self.sounds:
                pygame.mixer.music.load(self.sounds['music'])
                pygame.mixer.music.play(-1)
                pygame.mixer.music.set_volume(0.3)
            for sound in self.sounds.values():
                if hasattr(sound, 'set_volume'):
                    sound.set_volume(0.5)
        except Exception as e:
            print(f"Audio init failed: {e}")
        
        # Groups
        self.enemies = pygame.sprite.Group()
        self.towers = pygame.sprite.Group()
        self.projectiles = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        self.floating_damages = pygame.sprite.Group()

    def show_floating_text(self, x, y, text, color=YELLOW):
        """General floating text for upgrades, sells, etc."""
        ft = FloatingText(x, y, text, color)
        self.floating_damages.add(ft)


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
                if not self.game_over and not self.victory:
                    shop_type = self.ui.get_shop_clicked_type(event.pos)
                    if shop_type:
                        self.selected_tower_type = shop_type
                        self.preview_pos = None
                    elif event.button == 1:  # Left click: upgrade or place
                        upgraded = False
                        for tower in self.towers:
                            if tower.rect.collidepoint(event.pos):
                                cost = tower.get_upgrade_cost()
                                if self.player.can_afford(cost):
                                    self.player.spend_money(cost)
                                    tower.upgrade()
                                    self.show_floating_text(tower.rect.centerx, tower.rect.centery - 20, f"Upgrade L{tower.level}", YELLOW)
                                    upgraded = True
                                else:
                                    self.show_floating_text(tower.rect.centerx, tower.rect.centery - 20, "No $", RED)
                                break
                        if not upgraded:
                            self.handle_click(event.pos)
                    elif event.button == 3:  # Right click: sell
                        for tower in list(self.towers):
                            if tower.rect.collidepoint(event.pos):
                                refund = tower.get_sell_price()
                                self.player.earn_money(refund)
                                self.grid_occupied.discard((tower.grid_ix, tower.grid_iy))
                                self.show_floating_text(event.pos[0], event.pos[1], f"+${refund}", GREEN)
                                tower.kill()
                                break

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
        
        snapped = self.snap_to_grid(pos)
        if self.player.can_afford(data['cost']):
            if self.is_valid_tower_pos(snapped):
                tower = Tower(snapped[0], snapped[1], self.projectiles, ttype, game=self)
                tower.enemies_group = self.enemies
                tower.explosions_group = self.explosions
                tower.grid_ix = snapped[0] // GRID_SIZE
                tower.grid_iy = snapped[1] // GRID_SIZE
                self.towers.add(tower)
                self.grid_occupied.add((tower.grid_ix, tower.grid_iy))
                self.last_placement_times[ttype] = current_time
                self.player.spend_money(data['cost'])
                if self.sounds.get('shoot'):
                    self.sounds['shoot'].play()

    def snap_to_grid(self, pos):
        """Snap position to nearest grid center for placement"""
        size = GRID_SIZE
        gx = (int(pos[0]) // size) * size + size // 2
        gy = (int(pos[1]) // size) * size + size // 2
        return (gx, gy)

    def is_valid_tower_pos(self, pos):
        snapped = self.snap_to_grid(pos)
        ix = snapped[0] // GRID_SIZE
        iy = snapped[1] // GRID_SIZE
        if (ix, iy) in getattr(self, 'grid_occupied', set()):
            return False
        
        # Exclude shop area
        shop_rect = pygame.Rect(SHOP_POS[0], SHOP_POS[1], SHOP_WIDTH, SHOP_HEIGHT)
        if shop_rect.collidepoint(snapped):
            return False
        
        # Not too close to path
        path = self.level.get_path()
        p3 = pygame.math.Vector2(snapped)
        for i in range(len(path) - 1):
            p1 = pygame.math.Vector2(path[i])
            p2 = pygame.math.Vector2(path[i+1])
            
            line_len = p1.distance_to(p2)
            if line_len == 0: continue
            t = ((p3.x - p1.x) * (p2.x - p1.x) + (p3.y - p1.y) * (p2.y - p1.y)) / (line_len * line_len)
            t = max(0, min(1, t))
            projection = p1 + t * (p2 - p1)
            dist = p3.distance_to(projection)
            
            if dist < GRID_BUFFER:
                return False
                
        # Check against other towers (grid overlap)
        for tower in self.towers:
            if tower.grid_ix == ix and tower.grid_iy == iy:
                return False
                
        return True

    def update_preview(self):
        if self.game_state != 1 or self.game_over or self.victory:
            self.preview_pos = None
            self.preview_valid = False
            return
        mouse_pos = pygame.mouse.get_pos()
        snapped = self.snap_to_grid(mouse_pos)
        self.preview_pos = [float(snapped[0]), float(snapped[1])]  # Snap to grid
        self.preview_valid = self.is_valid_tower_pos(snapped)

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
            # Range circle: red if invalid position
            color = RED if not self.preview_valid else GREEN
            pygame.draw.circle(self.screen, color, pos, data['range'], 2)
            
            # Ghost tower semi-transparent (always show, or add logic for gray if invalid)
            ghost_img = sprite_manager.get_image(f'tower_placed_{ttype}')
            if ghost_img:
                ghost_surf = ghost_img.copy()
                ghost_surf.set_alpha(128)
                ghost_rect = ghost_surf.get_rect(center=pos)
                self.screen.blit(ghost_surf, ghost_rect)
        
        current_time = pygame.time.get_ticks()
        all_remaining = {}
        for ttype in TOWER_TYPES.keys():
            all_remaining[ttype] = max(0, TOWER_PLACEMENT_COOLDOWN - (current_time - self.last_placement_times[ttype])) / 1000.0
        remaining_cooldown = all_remaining[self.selected_tower_type]
        
        self.ui.draw(self.player, self.current_wave, len(self.level.waves), self.selected_tower_type, remaining_cooldown, all_remaining)
        
        if self.game_over:
            self.ui.draw_game_over()
        elif self.victory:
            self.ui.draw_victory()
            
        pygame.display.flip()
