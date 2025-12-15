import pygame
from config import *
from sprites import sprite_manager

class FloatingDamage(pygame.sprite.Sprite):
    def __init__(self, x, y, damage):
        super().__init__()
        self.font = pygame.font.SysFont(None, 18)
        self.image = self.font.render(str(damage), True, DAMAGE_TEXT_COLOR)
        self.rect = self.image.get_rect(center=(x, y))
        self.start_time = pygame.time.get_ticks()
        self.alpha = 255
        self.vel_y = -DAMAGE_TEXT_SPEED

    def update(self):
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.start_time
        if elapsed > DAMAGE_TEXT_LIFETIME:
            self.kill()
            return
        
        # Fade out
        if elapsed > DAMAGE_TEXT_FADE_START:
            self.alpha = int(255 * (DAMAGE_TEXT_LIFETIME - elapsed) / (DAMAGE_TEXT_LIFETIME - DAMAGE_TEXT_FADE_START))
            self.image.set_alpha(self.alpha)
        
        self.rect.y += self.vel_y

class FloatingText(pygame.sprite.Sprite):
    def __init__(self, x, y, text, color=DAMAGE_TEXT_COLOR):
        super().__init__()
        self.font = pygame.font.SysFont(None, 18)
        self.image = self.font.render(str(text), True, color)
        self.rect = self.image.get_rect(center=(x, y))
        self.start_time = pygame.time.get_ticks()
        self.alpha = 255
        self.vel_y = -DAMAGE_TEXT_SPEED

    def update(self):
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.start_time
        if elapsed > DAMAGE_TEXT_LIFETIME:
            self.kill()
            return
        
        # Fade out
        if elapsed > DAMAGE_TEXT_FADE_START:
            self.alpha = int(255 * (DAMAGE_TEXT_LIFETIME - elapsed) / (DAMAGE_TEXT_LIFETIME - DAMAGE_TEXT_FADE_START))
            self.image.set_alpha(self.alpha)
        
        self.rect.y += self.vel_y

class Enemy(pygame.sprite.Sprite):
    def __init__(self, path):
        super().__init__()
        self.original_image = sprite_manager.get_image('enemy')
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect()
        self.path = path
        self.path_index = 0
        self.pos = pygame.math.Vector2(path[0])
        self.rect.center = self.pos
        
        self.base_speed = ENEMY_SPEED
        self.current_speed = self.base_speed
        self.health = ENEMY_HEALTH
        self.max_health = ENEMY_HEALTH
        self.reward = ENEMY_REWARD
        self.on_death_callback = None
        self.on_finish_callback = None
        
        # Effects
        self.slow_multiplier = 1.0
        self.slow_end_time = 0
        self.poison_stacks = 0
        self.poison_end_time = 0
        self.last_dot_time = 0
        self.is_tinted = False  # For viz flaw
        
        # UI
        self.floating_damages_group = None

    def update(self):
        current_time = pygame.time.get_ticks()
        
        # Update effects
        self.update_effects(current_time)
        
        if self.path_index < len(self.path) - 1:
            target = pygame.math.Vector2(self.path[self.path_index + 1])
            direction = target - self.pos
            
            if direction.length() <= self.current_speed:
                self.pos = target
                self.path_index += 1
            else:
                self.pos += direction.normalize() * self.current_speed
            
            self.rect.center = self.pos
        else:
            # Reached the end
            if self.on_finish_callback:
                self.on_finish_callback(self)
            self.kill()
        
        # Apply DOT
        self.apply_dot(current_time)

    def update_effects(self, current_time):
        # Slow effect
        if current_time > self.slow_end_time:
            self.slow_multiplier = 1.0
            self.current_speed = self.base_speed
            # Flaw in viz: don't remove tint
            # self.remove_slow_tint()
        else:
            self.current_speed = self.base_speed * self.slow_multiplier
            self.apply_slow_tint()
        
        # Poison effect
        if current_time > self.poison_end_time and self.poison_stacks > 0:
            self.poison_stacks = 0

    def apply_slow(self, duration_ms):
        multiplier = TOWER_TYPES['ice']['slow_amount']
        self.slow_end_time = pygame.time.get_ticks() + duration_ms
        self.slow_multiplier = multiplier
        # Flaw: tint applied here, but since update handles, ok but flaw elsewhere

    def apply_slow_tint(self):
        if not self.is_tinted:
            self.is_tinted = True  # Flaw: once tinted, stays tinted forever
            tint_surf = self.original_image.copy()
            tint_surf.fill(SLOW_TINT_COLOR, special_flags=pygame.BLEND_MULT)
            self.image = tint_surf

    def remove_slow_tint(self):
        self.image = self.original_image.copy()
        self.is_tinted = False

    def apply_poison(self, initial_damage):
        current_time = pygame.time.get_ticks()
        data = TOWER_TYPES['poison']
        self.poison_stacks += 1  # Looks like stacking
        self.poison_end_time = current_time + data['dot_duration']
        # Flaw: but dot damage will use fixed, not * stacks
        self.last_dot_time = current_time
        self.take_damage(initial_damage)

    def apply_dot(self, current_time):
        if self.poison_stacks > 0 and current_time - self.last_dot_time >= TOWER_TYPES['poison']['dot_interval']:
            dot_damage = TOWER_TYPES['poison']['dot_damage']  # Flaw: not * stacks, fixed
            # To look like stack: could have self.dot_rate = data['dot_damage'] * self.poison_stacks
            # but use fixed here
            self.take_damage(dot_damage)
            self.last_dot_time = current_time

    def take_damage(self, amount):
        self.health -= amount
        
        # Create floating damage text
        if self.floating_damages_group and amount > 0:
            dmg_text = FloatingDamage(self.rect.centerx, self.rect.centery, int(amount))
            self.floating_damages_group.add(dmg_text)
        
        if self.health <= 0:
            if self.on_death_callback:
                self.on_death_callback(self)
            self.kill()

    def draw_health_bar(self, screen):
        if self.health > 0:
            bar_x = self.rect.centerx - HEALTH_BAR_WIDTH // 2
            bar_y = self.rect.top + HEALTH_BAR_OFFSET_Y
            
            # Background bar
            bg_rect = pygame.Rect(bar_x, bar_y, HEALTH_BAR_WIDTH, HEALTH_BAR_HEIGHT)
            pygame.draw.rect(screen, RED, bg_rect)
            
            # Health fill
            health_ratio = max(0, self.health / self.max_health)
            fill_width = int(HEALTH_BAR_WIDTH * health_ratio)
            fill_rect = pygame.Rect(bar_x, bar_y, fill_width, HEALTH_BAR_HEIGHT)
            pygame.draw.rect(screen, GREEN, fill_rect)
            
            # Border
            pygame.draw.rect(screen, BLACK, bg_rect, 1)

    def set_callbacks(self, on_death, on_finish):
        self.on_death_callback = on_death
        self.on_finish_callback = on_finish

    def set_damage_group(self, group):
        self.floating_damages_group = group
