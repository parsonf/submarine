"""
Submarine Game - A retro submarine shooting game
Recreation of a classic GW-BASIC game with modern Python/Pygame
"""

import pygame
import sys
import json
import random
import math
from pathlib import Path
from config import *

# Initialize Pygame
pygame.init()
pygame.mixer.init()


class GameState:
    """Enum for game states"""
    MENU = "menu"
    PLAYING = "playing"
    GAME_OVER = "game_over"
    HIGH_SCORE_ENTRY = "high_score_entry"


class GraphicsMode:
    """Enum for graphics modes"""
    CLASSIC = "classic"
    MODERN = "modern"


class Ship:
    """Represents a ship moving across the screen"""
    def __init__(self, speed_seconds, classic_mode=False):
        self.classic_mode = classic_mode
        if classic_mode:
            self.width = SHIP_WIDTH
            self.height = SHIP_HEIGHT
        else:
            self.width = MODERN_SHIP_WIDTH
            self.height = MODERN_SHIP_HEIGHT
        
        self.x = -self.width
        self.y = SHIP_Y_POSITION
        self.speed = SCREEN_WIDTH / speed_seconds  # pixels per second
        self.active = True
        self.grid_x = -self.width // BLOCK_SIZE  # Grid position for classic mode
        self.move_accumulator = 0  # Accumulate movement for grid snapping
        
    def update(self, dt):
        """Update ship position"""
        if self.classic_mode:
            # Grid-based movement - accumulate and move in block increments
            self.move_accumulator += self.speed * dt
            if self.move_accumulator >= BLOCK_SIZE:
                blocks_to_move = int(self.move_accumulator // BLOCK_SIZE)
                self.grid_x += blocks_to_move
                self.x = self.grid_x * BLOCK_SIZE
                self.move_accumulator -= blocks_to_move * BLOCK_SIZE
            if self.grid_x * BLOCK_SIZE > SCREEN_WIDTH:
                self.active = False
        else:
            # Smooth movement for modern mode
            self.x += self.speed * dt
            if self.x > SCREEN_WIDTH:
                self.active = False
            
    def get_rect(self):
        """Get collision rectangle"""
        return pygame.Rect(self.x, self.y, self.width, self.height)
        
    def get_center(self):
        """Get center position"""
        return (self.x + self.width // 2, self.y + self.height // 2)


class Missile:
    """Represents a missile fired from submarine"""
    def __init__(self, start_x, start_y, classic_mode=False):
        self.x = start_x
        self.y = start_y
        self.classic_mode = classic_mode
        
        if classic_mode:
            # Snap to grid
            self.grid_x = int(start_x // BLOCK_SIZE)
            self.grid_y = int(start_y // BLOCK_SIZE)
            self.x = self.grid_x * BLOCK_SIZE
            self.y = self.grid_y * BLOCK_SIZE
        
        # Calculate velocity to reach target point
        dx = MISSILE_TARGET_X - self.x
        dy = MISSILE_TARGET_Y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        self.vx = (dx / distance) * MISSILE_SPEED
        self.vy = (dy / distance) * MISSILE_SPEED
        self.active = True
        self.radius = MISSILE_RADIUS
        self.move_accumulator_x = 0
        self.move_accumulator_y = 0
        
    def update(self, dt):
        """Update missile position"""
        if self.classic_mode:
            # Grid-based movement
            self.move_accumulator_x += self.vx * dt
            self.move_accumulator_y += self.vy * dt
            
            if abs(self.move_accumulator_x) >= BLOCK_SIZE:
                blocks_x = int(self.move_accumulator_x // BLOCK_SIZE)
                self.grid_x += blocks_x
                self.x = self.grid_x * BLOCK_SIZE
                self.move_accumulator_x -= blocks_x * BLOCK_SIZE
                
            if abs(self.move_accumulator_y) >= BLOCK_SIZE:
                blocks_y = int(self.move_accumulator_y // BLOCK_SIZE)
                self.grid_y += blocks_y
                self.y = self.grid_y * BLOCK_SIZE
                self.move_accumulator_y -= blocks_y * BLOCK_SIZE
            
            # Deactivate if past target or off screen
            if self.y <= MISSILE_TARGET_Y or self.y < 0 or self.x < 0 or self.x > SCREEN_WIDTH:
                self.active = False
        else:
            # Smooth movement for modern mode
            self.x += self.vx * dt
            self.y += self.vy * dt
            
            # Deactivate if past target or off screen
            if self.y <= MISSILE_TARGET_Y or self.y < 0 or self.x < 0 or self.x > SCREEN_WIDTH:
                self.active = False
            
    def get_position(self):
        """Get missile position"""
        return (int(self.x), int(self.y))


class Explosion:
    """Represents an explosion animation"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.timer = EXPLOSION_DURATION
        self.active = True
        
    def update(self, dt):
        """Update explosion timer"""
        self.timer -= dt
        if self.timer <= 0:
            self.active = False


class Particle:
    """Represents a particle for visual effects"""
    def __init__(self, x, y, vx, vy, color, size, lifetime, particle_type="smoke"):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.active = True
        self.particle_type = particle_type
        self.bounce_count = 0  # For spark bouncing
        self.glow = particle_type in ["ember", "spark"]  # Glowing particles
        
    def update(self, dt):
        """Update particle position and lifetime"""
        self.x += self.vx * dt
        self.y += self.vy * dt
        
        # Apply gravity and physics based on type
        if self.particle_type == "debris":
            self.vy += 300 * dt  # Gravity
        elif self.particle_type == "smoke":
            self.vy -= 20 * dt  # Smoke rises slowly
            self.vx *= 0.98  # Air resistance
            # Wind effect
            self.vx += random.uniform(-10, 10) * dt
        elif self.particle_type == "splash":
            self.vy += 500 * dt  # Fast gravity for water
            self.vx *= 0.95  # Water resistance
        elif self.particle_type == "ember":
            self.vy -= 50 * dt  # Embers float up
            self.vx += random.uniform(-5, 5) * dt  # Drift
        elif self.particle_type == "spark":
            self.vy += 400 * dt  # Sparks fall with gravity
            # Bounce off water
            if self.y >= SHIP_Y_POSITION + 50 and self.vy > 0 and self.bounce_count < 2:
                self.vy *= -0.4  # Bounce with energy loss
                self.vx *= 0.7
                self.bounce_count += 1
            
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.active = False
            
    def get_alpha(self):
        """Get particle opacity based on lifetime"""
        return self.lifetime / self.max_lifetime


class ScorePopup:
    """Floating score text"""
    def __init__(self, x, y, score, text):
        self.x = x
        self.y = y
        self.score = score
        self.text = text
        self.timer = 1.5  # Display for 1.5 seconds
        self.active = True
        self.initial_y = y
        
    def update(self, dt):
        """Update popup position and timer"""
        self.timer -= dt
        # Float upward
        self.y = self.initial_y - (1.5 - self.timer) * 30
        if self.timer <= 0:
            self.active = False


class SubmarineGame:
    """Main game class"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption(WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.state = GameState.MENU
        self.graphics_mode = GraphicsMode.CLASSIC
        self.score = 0
        self.ships_launched = 0
        self.ships_hit = 0
        
        # Game objects
        self.current_ship = None
        self.missiles = []  # Now a list for dual firing
        self.explosions = []
        self.particles = []  # Particle effects
        self.score_popups = []  # Floating score text
        self.shot_fired = False  # Track if shot was fired for current ship
        self.miss_timer = 0  # Timer for auto-skip after miss
        self.end_game_timer = 0  # Timer to delay after last ship
        
        # Screen shake effect
        self.screen_shake_intensity = 0
        self.screen_shake_duration = 0
        
        # Water animation
        self.wave_offset = 0
        
        # Title animation
        self.title_ship_x = -150
        self.title_ship_direction = 1
        
        # High scores
        self.high_scores = self.load_high_scores()
        self.player_name = ""
        
        # Menu selection
        self.menu_selection = 0  # 0 = Classic, 1 = Modern
        
        # Countdown timer
        self.countdown_timer = 0
        self.countdown_value = 0
        
        # Combo system
        self.combo_count = 0
        self.combo_timer = 0
        
        # Fade transition
        self.fade_alpha = 0
        self.fade_direction = 0  # 0 = no fade, 1 = fade in, -1 = fade out
        
        # Load/generate sounds
        self.load_sounds()
        
        # Fonts
        self.font_large = pygame.font.Font(None, 74)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        

    

        
    def load_sounds(self):
        """Load or generate sound effects"""
        sounds_dir = Path("sounds")
        
        # For now, create silent sound objects
        # In production, these would load actual sound files
        try:
            # Try to load sounds if they exist
            self.sound_shoot = pygame.mixer.Sound(sounds_dir / "shoot.wav") if (sounds_dir / "shoot.wav").exists() else None
            self.sound_hit = pygame.mixer.Sound(sounds_dir / "hit.wav") if (sounds_dir / "hit.wav").exists() else None
            self.sound_miss = pygame.mixer.Sound(sounds_dir / "miss.wav") if (sounds_dir / "miss.wav").exists() else None
        except:
            self.sound_shoot = None
            self.sound_hit = None
            self.sound_miss = None
            
    def play_sound(self, sound):
        """Play a sound effect"""
        if sound:
            sound.play()
            
    def load_high_scores(self):
        """Load high scores from file"""
        try:
            with open(SCORES_FILE, 'r') as f:
                return json.load(f)
        except:
            return []
            
    def save_high_scores(self):
        """Save high scores to file"""
        try:
            with open(SCORES_FILE, 'w') as f:
                json.dump(self.high_scores, f, indent=2)
        except:
            pass
            
    def is_high_score(self, score):
        """Check if score qualifies for high score list"""
        if len(self.high_scores) < MAX_HIGH_SCORES:
            return True
        return score > self.high_scores[-1]['score']
        
    def add_high_score(self, name, score):
        """Add a new high score"""
        self.high_scores.append({'name': name, 'score': score})
        self.high_scores.sort(key=lambda x: x['score'], reverse=True)
        self.high_scores = self.high_scores[:MAX_HIGH_SCORES]
        self.save_high_scores()
        
    def start_game(self):
        """Start a new game"""
        self.state = GameState.PLAYING
        self.score = 0
        self.ships_launched = 0
        self.ships_hit = 0
        self.current_ship = None
        self.missiles = []
        self.explosions = []
        self.particles = []
        self.score_popups = []
        self.shot_fired = False
        self.miss_timer = 0
        self.end_game_timer = 0
        self.screen_shake_intensity = 0
        self.combo_count = 0
        self.combo_timer = 0
        # Start with countdown
        self.countdown_timer = 3.0
        self.countdown_value = 3
        self.spawn_ship()
        
    def spawn_ship(self):
        """Spawn a new ship"""
        if self.ships_launched < SHIPS_PER_GAME:
            speed = random.uniform(SHIP_MIN_SPEED, SHIP_MAX_SPEED)
            classic_mode = (self.graphics_mode == GraphicsMode.CLASSIC)
            self.current_ship = Ship(speed, classic_mode)
            self.ships_launched += 1
            self.shot_fired = False
            self.miss_timer = 0
            
    def fire_missile(self):
        """Fire missiles from both tubes simultaneously"""
        if not self.shot_fired and self.current_ship and self.current_ship.active:
            classic_mode = (self.graphics_mode == GraphicsMode.CLASSIC)
            # Fire from both tubes at once
            self.missiles.append(Missile(TUBE_LEFT_X, TUBE_Y, classic_mode))
            self.missiles.append(Missile(TUBE_RIGHT_X, TUBE_Y, classic_mode))
            self.shot_fired = True
            self.play_sound(self.sound_shoot)
            
            # Spawn launch smoke particles (modern mode only)
            if not classic_mode:
                for _ in range(10):
                    angle = random.uniform(-math.pi/4, math.pi/4)
                    speed = random.uniform(50, 100)
                    self.particles.append(Particle(
                        TUBE_LEFT_X, TUBE_Y - 60,
                        math.cos(angle) * speed, -abs(math.sin(angle)) * speed - 100,
                        (200, 200, 200), random.uniform(3, 6), random.uniform(0.5, 1.0), "smoke"
                    ))
                    self.particles.append(Particle(
                        TUBE_RIGHT_X, TUBE_Y - 60,
                        math.cos(angle) * speed, -abs(math.sin(angle)) * speed - 100,
                        (200, 200, 200), random.uniform(3, 6), random.uniform(0.5, 1.0), "smoke"
                    ))
            
    def check_collision(self):
        """Check for missile-ship collision"""
        if self.current_ship and self.current_ship.active:
            ship_center = self.current_ship.get_center()
            
            for missile in self.missiles:
                if missile.active:
                    missile_pos = missile.get_position()
                    
                    distance = math.sqrt(
                        (ship_center[0] - missile_pos[0])**2 + 
                        (ship_center[1] - missile_pos[1])**2
                    )
                    
                    if distance < HIT_DISTANCE_FAR:
                        # Hit!
                        self.ships_hit += 1
                        self.current_ship.active = False
                        # Deactivate all missiles
                        for m in self.missiles:
                            m.active = False
                        
                        # Score based on accuracy
                        if distance < HIT_DISTANCE_PERFECT:
                            points = SCORE_PERFECT
                            hit_text = "PERFECT!"
                        elif distance < HIT_DISTANCE_CLOSE:
                            points = SCORE_CLOSE
                            hit_text = "GREAT!"
                        else:
                            points = SCORE_HIT
                            hit_text = "HIT!"
                            
                        # Combo system
                        self.combo_count += 1
                        self.combo_timer = 5.0  # 5 seconds to get next hit for combo
                        
                        # Add combo bonus
                        if self.combo_count > 1:
                            combo_bonus = (self.combo_count - 1) * 25
                            points += combo_bonus
                            self.score_popups.append(ScorePopup(
                                ship_center[0], ship_center[1] - 60, combo_bonus, f"COMBO BONUS +{combo_bonus}!"
                            ))
                        
                        self.score += points
                        
                        # Create explosion
                        self.explosions.append(Explosion(ship_center[0], ship_center[1]))
                        
                        # Screen shake based on hit quality
                        self.screen_shake_intensity = 5 + (SCORE_PERFECT - distance) * 0.3
                        self.screen_shake_duration = 0.3
                        
                        # Explosion particles (debris and smoke)
                        for _ in range(30):
                            angle = random.uniform(0, 2 * math.pi)
                            speed = random.uniform(50, 200)
                            self.particles.append(Particle(
                                ship_center[0], ship_center[1],
                                math.cos(angle) * speed, math.sin(angle) * speed,
                                random.choice([(255, 150, 0), (255, 100, 0), (200, 50, 0)]),
                                random.uniform(2, 5), random.uniform(0.5, 1.0), "debris"
                            ))
                        
                        # Smoke particles
                        for _ in range(20):
                            angle = random.uniform(0, 2 * math.pi)
                            speed = random.uniform(20, 80)
                            self.particles.append(Particle(
                                ship_center[0], ship_center[1],
                                math.cos(angle) * speed, math.sin(angle) * speed - 50,
                                (100, 100, 100), random.uniform(4, 8), random.uniform(1.0, 2.0), "smoke"
                            ))
                        
                        # Glowing embers that float up
                        for _ in range(15):
                            angle = random.uniform(0, 2 * math.pi)
                            speed = random.uniform(30, 100)
                            self.particles.append(Particle(
                                ship_center[0], ship_center[1],
                                math.cos(angle) * speed, math.sin(angle) * speed - 80,
                                (255, 200, 0), random.uniform(2, 4), random.uniform(1.0, 2.5), "ember"
                            ))
                        
                        # Sparks that bounce
                        for _ in range(25):
                            angle = random.uniform(-math.pi/3, -2*math.pi/3)
                            speed = random.uniform(100, 250)
                            self.particles.append(Particle(
                                ship_center[0], ship_center[1],
                                math.cos(angle) * speed, math.sin(angle) * speed,
                                (255, 255, 100), random.uniform(1, 3), random.uniform(0.8, 1.5), "spark"
                            ))
                        
                        # Score popup
                        self.score_popups.append(ScorePopup(
                            ship_center[0], ship_center[1] - 30, points, f"+{points} {hit_text}"
                        ))
                        
                        self.play_sound(self.sound_hit)
                        return True
        return False
        
    def update(self, dt):
        """Update game state"""
        if self.state == GameState.MENU:
            self.update_menu(dt)
        elif self.state == GameState.PLAYING:
            self.update_playing(dt)
        elif self.state == GameState.GAME_OVER:
            self.update_game_over()
            
    def update_menu(self, dt):
        """Update menu state"""
        self.wave_offset += dt * 50
        self.title_ship_x += dt * 40  # Ship moves across screen
        
    def update_playing(self, dt):
        """Update playing state"""
        # Update wave animation
        self.wave_offset += dt * 50
        
        # Update countdown
        if self.countdown_timer > 0:
            old_value = self.countdown_value
            self.countdown_timer -= dt
            self.countdown_value = max(0, int(self.countdown_timer))
            if self.countdown_value != old_value and self.countdown_value > 0:
                self.play_sound(self.sound_shoot)  # Beep for countdown
            if self.countdown_timer <= 0:
                self.countdown_timer = 0
            return  # Don't update game while counting down
        
        # Update combo timer
        if self.combo_timer > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self.combo_count = 0
        
        # Update screen shake
        if self.screen_shake_duration > 0:
            self.screen_shake_duration -= dt
            if self.screen_shake_duration <= 0:
                self.screen_shake_intensity = 0
        
        # Update ship
        if self.current_ship:
            self.current_ship.update(dt)
            if not self.current_ship.active:
                # Spawn next ship or trigger end game delay
                if self.ships_launched < SHIPS_PER_GAME:
                    self.spawn_ship()
                else:
                    # Last ship - start delay timer
                    if self.end_game_timer == 0:
                        self.end_game_timer = 2.0  # 2 second delay
        
        # Handle end game delay
        if self.end_game_timer > 0:
            self.end_game_timer -= dt
            if self.end_game_timer <= 0:
                self.end_game()
                    
        # Update missiles and spawn smoke trail particles
        all_missiles_inactive = True
        for missile in self.missiles[:]:
            if missile.active:
                missile.update(dt)
                all_missiles_inactive = False
                
                # Spawn smoke trail particles in modern mode
                if self.graphics_mode == GraphicsMode.MODERN and random.random() < 0.3:
                    pos = missile.get_position()
                    self.particles.append(Particle(
                        pos[0], pos[1],
                        random.uniform(-20, 20), random.uniform(-20, 20),
                        (150, 150, 150), random.uniform(2, 4), random.uniform(0.3, 0.6), "smoke"
                    ))
                
        # Check collisions
        if not all_missiles_inactive:
            self.check_collision()
            
        # Auto-skip logic: if shot was fired and all missiles are inactive (miss)
        if self.shot_fired and all_missiles_inactive and self.current_ship and self.current_ship.active:
            self.miss_timer += dt
            if self.miss_timer >= 1.0:  # Wait 1 second after miss
                # Spawn splash particles where missiles would have hit water
                if self.graphics_mode == GraphicsMode.MODERN:
                    for _ in range(15):
                        angle = random.uniform(-math.pi/3, -2*math.pi/3)
                        speed = random.uniform(100, 200)
                        self.particles.append(Particle(
                            MISSILE_TARGET_X + random.uniform(-30, 30), MISSILE_TARGET_Y,
                            math.cos(angle) * speed, math.sin(angle) * speed,
                            (200, 230, 255), random.uniform(2, 4), random.uniform(0.3, 0.8), "splash"
                        ))
                
                self.play_sound(self.sound_miss)
                self.current_ship.active = False  # Force ship to disappear
                self.combo_count = 0  # Reset combo on miss
                
        # Clean up inactive missiles
        self.missiles = [m for m in self.missiles if m.active]
                
        # Update explosions
        for explosion in self.explosions[:]:
            explosion.update(dt)
            if not explosion.active:
                self.explosions.remove(explosion)
                
        # Update particles
        for particle in self.particles[:]:
            particle.update(dt)
            if not particle.active:
                self.particles.remove(particle)
                
        # Update score popups
        for popup in self.score_popups[:]:
            popup.update(dt)
            if not popup.active:
                self.score_popups.remove(popup)
                
    def update_game_over(self):
        """Update game over state"""
        pass
        
    def end_game(self):
        """End the current game"""
        if self.is_high_score(self.score):
            self.state = GameState.HIGH_SCORE_ENTRY
            self.player_name = ""
        else:
            self.state = GameState.GAME_OVER
            
    def handle_events(self):
        """Handle input events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    self.handle_menu_input(event)
                elif self.state == GameState.PLAYING:
                    self.handle_playing_input(event)
                elif self.state == GameState.HIGH_SCORE_ENTRY:
                    self.handle_name_entry(event)
                elif self.state == GameState.GAME_OVER:
                    self.handle_game_over_input(event)
                    
    def handle_menu_input(self, event):
        """Handle menu input"""
        if event.key == pygame.K_UP or event.key == pygame.K_DOWN:
            self.menu_selection = 1 - self.menu_selection
        elif event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
            self.graphics_mode = GraphicsMode.CLASSIC if self.menu_selection == 0 else GraphicsMode.MODERN
            self.start_game()
        elif event.key == pygame.K_ESCAPE:
            self.running = False
            
    def handle_playing_input(self, event):
        """Handle playing input"""
        if event.key == pygame.K_SPACE:
            self.fire_missile()
        elif event.key == pygame.K_ESCAPE:
            # Exit to menu without showing game over
            self.state = GameState.MENU
            
    def handle_name_entry(self, event):
        """Handle name entry input"""
        if event.key == pygame.K_RETURN:
            if self.player_name:
                self.add_high_score(self.player_name, self.score)
                self.state = GameState.GAME_OVER
        elif event.key == pygame.K_BACKSPACE:
            self.player_name = self.player_name[:-1]
        elif len(self.player_name) < NAME_MAX_LENGTH:
            if event.unicode.isalnum() or event.unicode == ' ':
                self.player_name += event.unicode.upper()
                
    def handle_game_over_input(self, event):
        """Handle game over input"""
        if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
            self.state = GameState.MENU
        elif event.key == pygame.K_ESCAPE:
            self.running = False
            
    def draw(self):
        """Draw current game state"""
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.PLAYING:
            self.draw_playing()
        elif self.state == GameState.HIGH_SCORE_ENTRY:
            self.draw_name_entry()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()
        
        # Apply fade effect if active
        if self.fade_alpha > 0:
            fade_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            fade_surface.fill(COLOR_BLACK)
            fade_surface.set_alpha(self.fade_alpha)
            self.screen.blit(fade_surface, (0, 0))
            
        pygame.display.flip()
        
    def draw_menu(self):
        """Draw menu screen"""
        self.screen.fill(COLOR_BLACK)
        
        # Animated water at bottom
        ocean_y = SCREEN_HEIGHT - 200
        for y in range(ocean_y, SCREEN_HEIGHT):
            wave_offset = int(3 * math.sin(y * 0.05 + self.wave_offset * 0.05))
            color = (0, int(105 + 20 * math.sin(y * 0.1)), 148)
            pygame.draw.line(self.screen, color, (wave_offset, y), (SCREEN_WIDTH + wave_offset, y))
        
        # Animated ship sailing across
        ship_y = ocean_y - 40
        if self.title_ship_x > SCREEN_WIDTH:
            self.title_ship_x = -150
        # Simple ship silhouette
        ship_color = (80, 50, 30)
        pygame.draw.polygon(self.screen, ship_color, [
            (self.title_ship_x, ship_y + 30),
            (self.title_ship_x + 80, ship_y + 30),
            (self.title_ship_x + 70, ship_y + 10),
            (self.title_ship_x + 10, ship_y + 10)
        ])
        # Mast and sail
        pygame.draw.line(self.screen, (60, 40, 20), 
                        (self.title_ship_x + 40, ship_y + 10), (self.title_ship_x + 40, ship_y - 20), 3)
        pygame.draw.polygon(self.screen, (240, 240, 240), [
            (self.title_ship_x + 40, ship_y - 18),
            (self.title_ship_x + 65, ship_y),
            (self.title_ship_x + 40, ship_y + 5)
        ])
        
        # Title with shadow
        title_shadow = self.font_large.render("SUBMARINE", True, (50, 50, 50))
        title = self.font_large.render("SUBMARINE", True, COLOR_WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 120))
        self.screen.blit(title_shadow, (title_rect.x + 3, title_rect.y + 3))
        self.screen.blit(title, title_rect)
        
        # High Score display
        if self.high_scores:
            best_score = self.high_scores[0]['score']
            hs_text = self.font_small.render(f"High Score: {best_score}", True, (255, 215, 0))
            hs_rect = hs_text.get_rect(center=(SCREEN_WIDTH // 2, 180))
            self.screen.blit(hs_text, hs_rect)
        
        # Mode options
        classic_color = COLOR_GREEN if self.menu_selection == 0 else COLOR_WHITE
        modern_color = COLOR_GREEN if self.menu_selection == 1 else COLOR_WHITE
        
        classic_text = self.font_medium.render("Classic Mode", True, classic_color)
        modern_text = self.font_medium.render("Modern Mode (Enhanced)", True, modern_color)
        
        classic_rect = classic_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
        modern_rect = modern_text.get_rect(center=(SCREEN_WIDTH // 2, 360))
        
        self.screen.blit(classic_text, classic_rect)
        self.screen.blit(modern_text, modern_rect)
        
        # How to Play section
        how_to_y = 450
        how_to_title = self.font_small.render("HOW TO PLAY:", True, (200, 200, 200))
        how_to_rect = how_to_title.get_rect(center=(SCREEN_WIDTH // 2, how_to_y))
        self.screen.blit(how_to_title, how_to_rect)
        
        instructions = [
            "Fire missiles with SPACEBAR to hit passing ships",
            "One shot per ship - timing is everything!",
            "Closer hits earn more points",
            "Hit consecutive ships for combo bonuses"
        ]
        
        font_tiny = pygame.font.Font(None, 24)
        for i, instruction in enumerate(instructions):
            inst_text = font_tiny.render(instruction, True, COLOR_GRAY)
            inst_rect = inst_text.get_rect(center=(SCREEN_WIDTH // 2, how_to_y + 35 + i * 25))
            self.screen.blit(inst_text, inst_rect)
        
        # Controls
        controls_y = 640
        controls = self.font_small.render("Use ARROW KEYS to select, SPACE to start", True, COLOR_GRAY)
        controls_rect = controls.get_rect(center=(SCREEN_WIDTH // 2, controls_y))
        self.screen.blit(controls, controls_rect)
        
        # ESC to quit
        esc_text = self.font_small.render("Press ESC to quit", True, COLOR_GRAY)
        esc_rect = esc_text.get_rect(center=(SCREEN_WIDTH // 2, 690))
        self.screen.blit(esc_text, esc_rect)
        
    def draw_playing(self):
        """Draw playing screen"""
        # Apply screen shake offset
        shake_x = 0
        shake_y = 0
        if self.screen_shake_intensity > 0 and self.graphics_mode == GraphicsMode.MODERN:
            shake_x = random.uniform(-self.screen_shake_intensity, self.screen_shake_intensity)
            shake_y = random.uniform(-self.screen_shake_intensity, self.screen_shake_intensity)
        
        # Create a temporary surface if shaking
        if shake_x != 0 or shake_y != 0:
            temp_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            original_screen = self.screen
            self.screen = temp_surface
        
        if self.graphics_mode == GraphicsMode.CLASSIC:
            self.draw_classic_mode()
        else:
            self.draw_modern_mode()
        
        # Restore screen and apply shake
        if shake_x != 0 or shake_y != 0:
            self.screen = original_screen
            self.screen.fill(COLOR_BLACK)
            self.screen.blit(temp_surface, (int(shake_x), int(shake_y)))
            
        # Draw score and stats
        score_text = self.font_small.render(f"Score: {self.score}", True, COLOR_WHITE)
        self.screen.blit(score_text, (10, 10))
        
        ships_text = self.font_small.render(f"Ships: {self.ships_launched}/{SHIPS_PER_GAME}", True, COLOR_WHITE)
        self.screen.blit(ships_text, (10, 50))
        
        hits_text = self.font_small.render(f"Hits: {self.ships_hit}", True, COLOR_WHITE)
        self.screen.blit(hits_text, (10, 90))
        
        # Shot status indicator
        if self.current_ship and self.current_ship.active:
            status_text = "FIRED!" if self.shot_fired else "READY"
            status_color = COLOR_RED if self.shot_fired else COLOR_GREEN
            status = self.font_medium.render(status_text, True, status_color)
            status_rect = status.get_rect(center=(SCREEN_WIDTH // 2, 50))
            # Draw with shadow
            shadow = self.font_medium.render(status_text, True, COLOR_BLACK)
            self.screen.blit(shadow, (status_rect.x + 2, status_rect.y + 2))
            self.screen.blit(status, status_rect)
        
        # Combo display
        if self.combo_count > 1:
            combo_text = f"COMBO x{self.combo_count}!"
            combo = self.font_medium.render(combo_text, True, (255, 215, 0))
            combo_rect = combo.get_rect(center=(SCREEN_WIDTH // 2, 100))
            # Pulsing effect
            pulse = 1.0 + 0.2 * math.sin(self.combo_timer * 10)
            combo_surface = pygame.Surface((combo_rect.width + 20, combo_rect.height + 20), pygame.SRCALPHA)
            pygame.draw.rect(combo_surface, (255, 215, 0, 100), combo_surface.get_rect(), border_radius=10)
            self.screen.blit(combo_surface, (combo_rect.x - 10, combo_rect.y - 10))
            self.screen.blit(combo, combo_rect)
        
        # Ship speed indicator
        if self.current_ship and self.current_ship.active:
            speed_seconds = SCREEN_WIDTH / self.current_ship.speed
            if speed_seconds < 5.0:
                speed_text = "FAST!"
                speed_color = (255, 100, 100)
            elif speed_seconds > 7.0:
                speed_text = "SLOW"
                speed_color = (100, 255, 100)
            else:
                speed_text = "MEDIUM"
                speed_color = (255, 255, 100)
            
            speed = self.font_small.render(speed_text, True, speed_color)
            self.screen.blit(speed, (SCREEN_WIDTH - 120, 10))
        
        # Countdown display (large and centered)
        if self.countdown_timer > 0:
            countdown_text = str(self.countdown_value)
            if self.countdown_value == 0:
                countdown_text = "GO!"
            countdown = self.font_large.render(countdown_text, True, COLOR_WHITE)
            countdown_rect = countdown.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            # Draw with glow effect
            glow_size = int(20 * (self.countdown_timer % 1.0))
            for i in range(glow_size, 0, -2):
                alpha = int(100 * (1 - i / glow_size))
                glow_surf = pygame.Surface((countdown_rect.width + i*2, countdown_rect.height + i*2), pygame.SRCALPHA)
                glow_text = self.font_large.render(countdown_text, True, (255, 255, 255, alpha))
                glow_rect = glow_text.get_rect(center=(glow_surf.get_width()//2, glow_surf.get_height()//2))
                glow_surf.blit(glow_text, glow_rect)
                self.screen.blit(glow_surf, (countdown_rect.x - i, countdown_rect.y - i))
            self.screen.blit(countdown, countdown_rect)
        
    def draw_block(self, grid_x, grid_y, color):
        """Draw a single ASCII-style character block"""
        pygame.draw.rect(self.screen, color, 
                        (grid_x * BLOCK_SIZE, grid_y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
    
    def draw_classic_ship(self, ship_rect):
        """Draw a ship with sails in ASCII block style"""
        # Convert pixel position to grid position
        grid_x = int(ship_rect.x // BLOCK_SIZE)
        grid_y = int(ship_rect.y // BLOCK_SIZE)
        
        # Larger ship pattern using ASCII blocks (roughly 10 blocks wide, 5 tall)
        # Hull (brown blocks) - larger base
        hull_color = (139, 69, 19)
        for i in range(10):
            self.draw_block(grid_x + i, grid_y + 4, hull_color)
        for i in range(1, 9):
            self.draw_block(grid_x + i, grid_y + 3, hull_color)
        for i in range(2, 8):
            self.draw_block(grid_x + i, grid_y + 2, hull_color)
            
        # Deck line (darker brown blocks)
        deck_color = (101, 67, 33)
        for i in range(2, 8):
            self.draw_block(grid_x + i, grid_y + 2, deck_color)
        
        # Masts (dark brown blocks) - two masts
        mast_color = (80, 50, 20)
        # Front mast
        self.draw_block(grid_x + 3, grid_y, mast_color)
        self.draw_block(grid_x + 3, grid_y + 1, mast_color)
        # Back mast
        self.draw_block(grid_x + 6, grid_y, mast_color)
        self.draw_block(grid_x + 6, grid_y + 1, mast_color)
        
        # Sails (white blocks) - larger sails on each mast
        sail_color = (255, 255, 255)
        # Front mast sails
        self.draw_block(grid_x + 2, grid_y + 1, sail_color)
        self.draw_block(grid_x + 4, grid_y + 1, sail_color)
        self.draw_block(grid_x + 1, grid_y + 2, sail_color)
        self.draw_block(grid_x + 2, grid_y + 2, sail_color)
        self.draw_block(grid_x + 4, grid_y + 2, sail_color)
        # Back mast sails
        self.draw_block(grid_x + 5, grid_y + 1, sail_color)
        self.draw_block(grid_x + 7, grid_y + 1, sail_color)
        self.draw_block(grid_x + 7, grid_y + 2, sail_color)
        self.draw_block(grid_x + 8, grid_y + 2, sail_color)
        
    def draw_modern_ship(self, ship_rect):
        """Draw a detailed realistic ship in modern mode"""
        x, y, w, h = ship_rect.x, ship_rect.y, ship_rect.width, ship_rect.height
        
        # Shadow
        shadow_rect = pygame.Rect(x + 4, y + 4, w, h)
        pygame.draw.polygon(self.screen, (50, 25, 10), [
            (shadow_rect.x + 8, shadow_rect.y + shadow_rect.height),
            (shadow_rect.x + shadow_rect.width - 8, shadow_rect.y + shadow_rect.height),
            (shadow_rect.x + shadow_rect.width - 15, shadow_rect.y + shadow_rect.height - 25),
            (shadow_rect.x + 15, shadow_rect.y + shadow_rect.height - 25)
        ])
        
        # Main hull (large brown boat body)
        hull_color = (120, 80, 40)
        hull_dark = (90, 60, 30)
        pygame.draw.polygon(self.screen, hull_dark, [
            (x + 10, y + h),
            (x + w - 10, y + h),
            (x + w - 18, y + h - 25),
            (x + 18, y + h - 25)
        ])
        
        # Hull highlight (lighter upper section)
        pygame.draw.polygon(self.screen, hull_color, [
            (x + 10, y + h),
            (x + w - 10, y + h),
            (x + w - 16, y + h - 10),
            (x + 16, y + h - 10)
        ])
        
        # Deck structures
        deck_color = (70, 45, 25)
        # Lower deck
        pygame.draw.rect(self.screen, deck_color, (x + 15, y + h - 25, w - 30, 5))
        # Upper deck (cabin)
        cabin_color = (140, 90, 50)
        cabin_x = x + w // 3
        cabin_w = w // 3
        pygame.draw.rect(self.screen, cabin_color, (cabin_x, y + h - 45, cabin_w, 20))
        # Cabin roof
        pygame.draw.polygon(self.screen, (160, 100, 60), [
            (cabin_x - 5, y + h - 45),
            (cabin_x + cabin_w + 5, y + h - 45),
            (cabin_x + cabin_w, y + h - 50),
            (cabin_x, y + h - 50)
        ])
        
        # Windows on cabin (small white rectangles)
        window_color = (200, 230, 255)
        window_dark = (100, 130, 150)
        for i in range(3):
            win_x = cabin_x + 8 + i * 12
            pygame.draw.rect(self.screen, window_dark, (win_x, y + h - 40, 8, 8))
            pygame.draw.rect(self.screen, window_color, (win_x, y + h - 40, 6, 6))
        
        # Smokestack
        stack_x = cabin_x + cabin_w + 10
        stack_color = (80, 40, 40)
        pygame.draw.rect(self.screen, stack_color, (stack_x, y + h - 55, 8, 15))
        pygame.draw.ellipse(self.screen, (100, 50, 50), (stack_x - 1, y + h - 57, 10, 6))
        # Smoke from stack
        smoke_y = y + h - 58
        for i in range(3):
            smoke_size = 3 + i
            smoke_alpha = 150 - i * 40
            pygame.draw.circle(self.screen, (smoke_alpha, smoke_alpha, smoke_alpha), 
                             (stack_x + 4, smoke_y - i * 6), smoke_size)
        
        # Masts (two tall poles)
        mast_color = (60, 40, 20)
        # Front mast
        mast1_x = x + w // 4
        pygame.draw.rect(self.screen, mast_color, (mast1_x - 2, y + h - 60, 4, 35))
        # Back mast
        mast2_x = x + 3 * w // 4
        pygame.draw.rect(self.screen, mast_color, (mast2_x - 2, y + h - 60, 4, 35))
        
        # Sails (large white triangular sails)
        sail_color = (255, 255, 255)
        sail_shadow = (220, 220, 230)
        
        # Front sail
        pygame.draw.polygon(self.screen, sail_shadow, [
            (mast1_x, y + h - 58),
            (mast1_x - 25, y + h - 40),
            (mast1_x, y + h - 28)
        ])
        pygame.draw.polygon(self.screen, sail_color, [
            (mast1_x, y + h - 58),
            (mast1_x + 25, y + h - 40),
            (mast1_x, y + h - 28)
        ])
        
        # Back sail
        pygame.draw.polygon(self.screen, sail_shadow, [
            (mast2_x, y + h - 58),
            (mast2_x - 25, y + h - 40),
            (mast2_x, y + h - 28)
        ])
        pygame.draw.polygon(self.screen, sail_color, [
            (mast2_x, y + h - 58),
            (mast2_x + 25, y + h - 40),
            (mast2_x, y + h - 28)
        ])
        
        # Sail details (horizontal lines for texture)
        sail_line_color = (200, 200, 210)
        for i in range(3):
            # Front sail lines
            y_line = y + h - 55 + i * 10
            pygame.draw.line(self.screen, sail_line_color, 
                           (mast1_x - 20 + i * 5, y_line), (mast1_x + 20 - i * 5, y_line), 1)
            # Back sail lines
            pygame.draw.line(self.screen, sail_line_color, 
                           (mast2_x - 20 + i * 5, y_line), (mast2_x + 20 - i * 5, y_line), 1)
        
        # Flags on top of masts
        flag_color = (200, 0, 0)
        pygame.draw.polygon(self.screen, flag_color, [
            (mast1_x, y + h - 60),
            (mast1_x + 12, y + h - 57),
            (mast1_x + 10, y + h - 54),
            (mast1_x, y + h - 56)
        ])
        pygame.draw.polygon(self.screen, flag_color, [
            (mast2_x, y + h - 60),
            (mast2_x + 12, y + h - 57),
            (mast2_x + 10, y + h - 54),
            (mast2_x, y + h - 56)
        ])
        
        # Railings (thin lines along deck)
        railing_color = (180, 140, 80)
        pygame.draw.line(self.screen, railing_color, 
                        (x + 18, y + h - 25), (x + w - 18, y + h - 25), 2)
        # Railing posts
        for i in range(8):
            post_x = x + 20 + i * ((w - 40) // 8)
            pygame.draw.line(self.screen, railing_color, 
                           (post_x, y + h - 25), (post_x, y + h - 22), 2)
        
    def draw_classic_mode(self):
        """Draw game in ASCII block style (Tandy 1000 / GW-BASIC aesthetic)"""
        # Fill entire screen with sky blocks
        sky_color = (135, 206, 235)
        
        # Water colors for animation (alternating shades)
        wave_phase = int(self.wave_offset / 10) % 2
        water_color1 = COLOR_OCEAN
        water_color2 = (0, 95, 138)  # Slightly darker blue
        
        for grid_y in range(GRID_HEIGHT):
            for grid_x in range(GRID_WIDTH):
                if grid_y < 50:  # Sky area
                    self.draw_block(grid_x, grid_y, sky_color)
                elif grid_y >= 50:  # Ocean area
                    # Animated water - create wave pattern with alternating colors
                    # Use checkerboard pattern that shifts
                    is_wave = ((grid_x + grid_y + wave_phase) % 4) < 2
                    color = water_color1 if is_wave else water_color2
                    self.draw_block(grid_x, grid_y, color)
        
        # Sun (yellow blocks in circular pattern)
        sun_grid_x = SUN_X // BLOCK_SIZE
        sun_grid_y = SUN_Y // BLOCK_SIZE
        sun_radius_blocks = SUN_RADIUS // BLOCK_SIZE
        for dy in range(-sun_radius_blocks, sun_radius_blocks + 1):
            for dx in range(-sun_radius_blocks, sun_radius_blocks + 1):
                if dx*dx + dy*dy <= sun_radius_blocks * sun_radius_blocks:
                    self.draw_block(sun_grid_x + dx, sun_grid_y + dy, COLOR_SUN)
        
        # Clouds (white block patterns) - larger clouds
        cloud_patterns = [
            [(0,0), (1,0), (2,0), (3,0), (4,0), (5,0), (6,0),
             (1,1), (2,1), (3,1), (4,1), (5,1),
             (2,2), (3,2), (4,2)],
            [(0,1), (1,0), (2,0), (3,0), (4,0), (5,0),
             (0,1), (1,1), (2,1), (3,1), (4,1), (5,1), (6,1),
             (1,2), (2,2), (3,2), (4,2), (5,2)],
            [(1,0), (2,0), (3,0), (4,0), (5,0),
             (0,1), (1,1), (2,1), (3,1), (4,1), (5,1), (6,1),
             (1,2), (2,2), (3,2), (4,2), (5,2)]
        ]
        cloud_positions = [(30, 10), (60, 15), (90, 12)]
        for i, (cx, cy) in enumerate(cloud_positions):
            pattern = cloud_patterns[i % len(cloud_patterns)]
            for dx, dy in pattern:
                self.draw_block(cx + dx, cy + dy, COLOR_CLOUD)
        
        # Launcher tubes (gray block structures)
        # Left tube - angular structure pointing toward center
        tube_color = (64, 64, 64)
        tube_dark = (40, 40, 40)
        left_tube_x = TUBE_LEFT_X // BLOCK_SIZE
        right_tube_x = TUBE_RIGHT_X // BLOCK_SIZE
        tube_base_y = (SCREEN_HEIGHT - 30) // BLOCK_SIZE
        
        # Left tube structure
        for i in range(8):
            width = 4 - (i // 2)
            for w in range(width):
                self.draw_block(left_tube_x - width//2 + w, tube_base_y - i, tube_color)
        # Tube opening (dark blocks)
        for w in range(2):
            self.draw_block(left_tube_x - 1 + w, tube_base_y - 8, tube_dark)
        
        # Right tube structure
        for i in range(8):
            width = 4 - (i // 2)
            for w in range(width):
                self.draw_block(right_tube_x - width//2 + w, tube_base_y - i, tube_color)
        # Tube opening (dark blocks)
        for w in range(2):
            self.draw_block(right_tube_x - 1 + w, tube_base_y - 8, tube_dark)
        
        # Ship
        if self.current_ship and self.current_ship.active:
            ship_rect = self.current_ship.get_rect()
            self.draw_classic_ship(ship_rect)
            
        # Missiles (red blocks)
        for missile in self.missiles:
            if missile.active:
                if missile.classic_mode:
                    # Draw as block
                    self.draw_block(missile.grid_x, missile.grid_y, COLOR_MISSILE)
                else:
                    pos = missile.get_position()
                    pygame.draw.circle(self.screen, COLOR_MISSILE, pos, missile.radius)
            
        # Explosions (orange/yellow block patterns)
        for explosion in self.explosions:
            progress = 1 - (explosion.timer / EXPLOSION_DURATION)
            grid_x = int(explosion.x // BLOCK_SIZE)
            grid_y = int(explosion.y // BLOCK_SIZE)
            
            # Expanding block pattern
            if progress < 0.33:
                # Initial explosion - bright center
                self.draw_block(grid_x, grid_y, (255, 255, 0))
                self.draw_block(grid_x-1, grid_y, (255, 200, 0))
                self.draw_block(grid_x+1, grid_y, (255, 200, 0))
                self.draw_block(grid_x, grid_y-1, (255, 200, 0))
                self.draw_block(grid_x, grid_y+1, (255, 200, 0))
            elif progress < 0.66:
                # Mid explosion - expanding
                colors = [(255, 200, 0), (255, 150, 0), COLOR_EXPLOSION]
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        if abs(dx) + abs(dy) <= 2:
                            dist = abs(dx) + abs(dy)
                            self.draw_block(grid_x + dx, grid_y + dy, colors[min(dist, 2)])
            else:
                # Late explosion - dissipating
                self.draw_block(grid_x, grid_y, COLOR_EXPLOSION)
                self.draw_block(grid_x-1, grid_y, (200, 100, 0))
                self.draw_block(grid_x+1, grid_y, (200, 100, 0))
            
    def draw_modern_mode(self):
        """Draw game in modern realistic style"""
        # Sky gradient (realistic with atmospheric perspective)
        for y in range(SHIP_Y_POSITION + 50):
            ratio = y / (SHIP_Y_POSITION + 50)
            # Lighter at horizon, darker at top
            color = (
                int(135 + (180 - 135) * ratio),
                int(206 + (220 - 206) * ratio),
                int(235 + (245 - 235) * ratio)
            )
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
            
        # Sun rays (god rays)
        ray_count = 12
        ray_length = 200
        for i in range(ray_count):
            angle = (i / ray_count) * 2 * math.pi + self.wave_offset * 0.01
            # Create tapered ray
            ray_width = 15
            for dist in range(0, ray_length, 10):
                fade = 1 - (dist / ray_length)
                alpha = int(30 * fade)
                ray_color = (255, 255, 200 + int(55 * fade))
                
                end_x = SUN_X + math.cos(angle) * dist
                end_y = SUN_Y + math.sin(angle) * dist
                
                # Draw ray segment with fade
                if alpha > 0 and end_y < SHIP_Y_POSITION + 50:
                    # Create a slightly transparent effect
                    for w in range(int(ray_width * fade)):
                        offset = w - (ray_width * fade) // 2
                        px = int(end_x + math.cos(angle + math.pi/2) * offset)
                        py = int(end_y + math.sin(angle + math.pi/2) * offset)
                        if 0 <= px < SCREEN_WIDTH and 0 <= py < SCREEN_HEIGHT:
                            # Blend with existing pixel
                            color = (min(255, ray_color[0]), min(255, ray_color[1]), min(255, ray_color[2]))
                            self.screen.set_at((px, py), color)
        
        # Sun with atmospheric glow
        for radius in range(SUN_RADIUS + 20, SUN_RADIUS - 1, -2):
            alpha_factor = (SUN_RADIUS + 20 - radius) / 20
            glow_color = (
                255,
                int(255 - 50 * alpha_factor),
                int(200 - 100 * alpha_factor)
            )
            pygame.draw.circle(self.screen, glow_color, (SUN_X, SUN_Y), radius)
        
        # Realistic clouds
        for i in range(CLOUD_COUNT):
            x = 300 + i * 250
            y = 120 + i * 30
            # Multiple overlapping ellipses for puffy clouds
            pygame.draw.ellipse(self.screen, (255, 255, 255), (x, y + 10, 60, 30))
            pygame.draw.ellipse(self.screen, (250, 250, 250), (x + 20, y, 50, 35))
            pygame.draw.ellipse(self.screen, (245, 245, 245), (x + 35, y + 8, 45, 28))
            # Shadows
            pygame.draw.ellipse(self.screen, (220, 220, 230), (x + 25, y + 25, 40, 15))
            
        # Ocean with enhanced wave effect and foam
        ocean_y = SHIP_Y_POSITION + 50
        for y in range(ocean_y, SCREEN_HEIGHT):
            ratio = (y - ocean_y) / (SCREEN_HEIGHT - ocean_y)
            # Multiple wave frequencies for more interesting pattern
            wave_amplitude = 2
            wave1 = wave_amplitude * math.sin((y - ocean_y) * 0.05 + self.wave_offset * 0.05)
            wave2 = wave_amplitude * math.sin((y - ocean_y) * 0.08 + self.wave_offset * 0.03)
            wave_x_offset = int(wave1 + wave2)
            
            # Color variation for wave effect
            wave_color_mod = int(10 * math.sin((y - ocean_y) * 0.1 + self.wave_offset * 0.05))
            
            # Detect wave crests for foam
            is_crest = wave_color_mod > 8
            
            if is_crest and y < ocean_y + 30:  # Foam near surface
                # White foam on wave crests
                foam_color = (200 + wave_color_mod * 5, 230 + wave_color_mod * 2, 255)
                color = foam_color
            else:
                color = (
                    int(0 + 30 * ratio),
                    int(105 - 30 * ratio + wave_color_mod),
                    int(148 + 50 * ratio)
                )
            # Draw with wave offset
            pygame.draw.line(self.screen, color, (wave_x_offset, y), (SCREEN_WIDTH + wave_x_offset, y))
        
        # Sun reflection in water
        sun_reflect_y = SHIP_Y_POSITION + 50 + (SHIP_Y_POSITION + 50 - SUN_Y)
        if sun_reflect_y < SCREEN_HEIGHT:
            for i in range(20):
                ripple_offset = int(15 * math.sin(i * 0.5 + self.wave_offset * 0.1))
                ripple_x = SUN_X + ripple_offset
                ripple_y = sun_reflect_y + i * 3
                if ripple_y < SCREEN_HEIGHT:
                    alpha = 1 - (i / 20)
                    size = int(10 * alpha)
                    color = (int(255 * alpha), int(240 * alpha), int(150 * alpha))
                    pygame.draw.circle(self.screen, color, (ripple_x, ripple_y), size)
        
        # Ocean surface with highlights
        pygame.draw.line(self.screen, (50, 150, 200), (0, SHIP_Y_POSITION + 40), 
                        (SCREEN_WIDTH, SHIP_Y_POSITION + 40), 4)
        pygame.draw.line(self.screen, (80, 180, 220), (0, SHIP_Y_POSITION + 42), 
                        (SCREEN_WIDTH, SHIP_Y_POSITION + 42), 2)
        
        # Modern launcher tubes (cylindrical with depth)
        tube_base_y = SCREEN_HEIGHT - 30
        
        # Left tube
        # Base cylinder
        pygame.draw.polygon(self.screen, (70, 70, 70), [
            (TUBE_LEFT_X - 18, tube_base_y),
            (TUBE_LEFT_X + 18, tube_base_y),
            (TUBE_LEFT_X + 10, tube_base_y - 65),
            (TUBE_LEFT_X - 10, tube_base_y - 65)
        ])
        # Highlight
        pygame.draw.polygon(self.screen, (100, 100, 100), [
            (TUBE_LEFT_X - 18, tube_base_y),
            (TUBE_LEFT_X - 10, tube_base_y),
            (TUBE_LEFT_X - 6, tube_base_y - 65),
            (TUBE_LEFT_X - 10, tube_base_y - 65)
        ])
        # Opening with depth
        pygame.draw.ellipse(self.screen, (30, 30, 30), 
                          (TUBE_LEFT_X - 10, tube_base_y - 70, 20, 12))
        pygame.draw.ellipse(self.screen, (50, 50, 50), 
                          (TUBE_LEFT_X - 8, tube_base_y - 68, 16, 8))
        
        # Right tube
        pygame.draw.polygon(self.screen, (70, 70, 70), [
            (TUBE_RIGHT_X - 18, tube_base_y),
            (TUBE_RIGHT_X + 18, tube_base_y),
            (TUBE_RIGHT_X + 10, tube_base_y - 65),
            (TUBE_RIGHT_X - 10, tube_base_y - 65)
        ])
        pygame.draw.polygon(self.screen, (100, 100, 100), [
            (TUBE_RIGHT_X + 10, tube_base_y),
            (TUBE_RIGHT_X + 18, tube_base_y),
            (TUBE_RIGHT_X + 10, tube_base_y - 65),
            (TUBE_RIGHT_X + 6, tube_base_y - 65)
        ])
        pygame.draw.ellipse(self.screen, (30, 30, 30), 
                          (TUBE_RIGHT_X - 10, tube_base_y - 70, 20, 12))
        pygame.draw.ellipse(self.screen, (50, 50, 50), 
                          (TUBE_RIGHT_X - 8, tube_base_y - 68, 16, 8))
        
        # Ship (realistic) with wake
        if self.current_ship and self.current_ship.active:
            ship_rect = self.current_ship.get_rect()
            
            # Atmospheric perspective - fade ship based on distance from center
            distance_from_center = abs(ship_rect.x + ship_rect.width/2 - SCREEN_WIDTH/2) / (SCREEN_WIDTH/2)
            fade_amount = distance_from_center * 0.3  # 30% max fade
            
            # Ship reflection in water (simplified)
            reflect_y = SHIP_Y_POSITION + 50 + 20
            if reflect_y < SCREEN_HEIGHT:
                # Create a darkened, wavy reflection
                for i in range(0, ship_rect.height // 2, 4):
                    wave_distort = int(3 * math.sin(i * 0.2 + self.wave_offset * 0.1))
                    reflect_alpha = 0.3 - (i / ship_rect.height)
                    if reflect_alpha > 0:
                        reflect_color = (int(60 * reflect_alpha), int(40 * reflect_alpha), int(20 * reflect_alpha))
                        pygame.draw.line(self.screen, reflect_color,
                                       (ship_rect.x + wave_distort, reflect_y + i),
                                       (ship_rect.x + ship_rect.width + wave_distort, reflect_y + i), 2)
            
            # Draw ship wake (foam trail) - adjusted for ship size
            if self.graphics_mode == GraphicsMode.MODERN:
                wake_length = 60
                wake_x = ship_rect.x - 10
                for i in range(wake_length):
                    wake_alpha = 1 - (i / wake_length)
                    wake_width = int(12 * wake_alpha)
                    wake_color_val = int(200 + 55 * wake_alpha)
                    wake_y = ship_rect.y + ship_rect.height + int(3 * math.sin(i * 0.3 + self.wave_offset * 0.1))
                    if wake_x - i * 2 > 0:
                        pygame.draw.circle(self.screen, (wake_color_val, wake_color_val, 255), 
                                         (wake_x - i * 2, wake_y), wake_width // 2)
            
            # Draw ship with atmospheric fade
            # Create temporary surface for fading if needed
            if fade_amount > 0.05:
                temp_surf = pygame.Surface((ship_rect.width + 100, ship_rect.height + 100), pygame.SRCALPHA)
                old_screen = self.screen
                self.screen = temp_surf
                temp_rect = pygame.Rect(50, 50, ship_rect.width, ship_rect.height)
                temp_rect.x = 50
                temp_rect.y = 50
                self.draw_modern_ship(temp_rect)
                self.screen = old_screen
                # Apply fade and blit
                temp_surf.set_alpha(int(255 * (1 - fade_amount)))
                old_screen.blit(temp_surf, (ship_rect.x - 50, ship_rect.y - 50))
            else:
                self.draw_modern_ship(ship_rect)
            
        # Missiles with trail effect
        for missile in self.missiles:
            if missile.active:
                pos = missile.get_position()
                # Trail
                pygame.draw.circle(self.screen, (255, 150, 50), pos, missile.radius + 4)
                pygame.draw.circle(self.screen, (255, 100, 0), pos, missile.radius + 2)
                pygame.draw.circle(self.screen, COLOR_MISSILE, pos, missile.radius)
                # Bright center
                pygame.draw.circle(self.screen, (255, 255, 100), pos, missile.radius - 2)
        
        # Render particles with glow effects
        for particle in self.particles:
            if particle.active:
                alpha = particle.get_alpha()
                size = max(1, int(particle.size * alpha))
                pos = (int(particle.x), int(particle.y))
                
                # Glowing particles (embers and sparks)
                if particle.glow and alpha > 0.3:
                    # Outer glow
                    glow_size = size + 4
                    glow_color = tuple(int(c * alpha * 0.3) for c in particle.color)
                    pygame.draw.circle(self.screen, glow_color, pos, glow_size)
                    # Mid glow
                    glow_size = size + 2
                    glow_color = tuple(int(c * alpha * 0.6) for c in particle.color)
                    pygame.draw.circle(self.screen, glow_color, pos, glow_size)
                
                # Main particle
                color = particle.color
                if alpha < 1.0:
                    color = tuple(int(c * alpha) for c in particle.color)
                pygame.draw.circle(self.screen, color, pos, size)
                
                # Bright center for glowing particles
                if particle.glow:
                    bright_color = (255, 255, 255)
                    pygame.draw.circle(self.screen, bright_color, pos, max(1, size // 2))
            
        # Explosions (more dramatic)
        for explosion in self.explosions:
            progress = 1 - (explosion.timer / EXPLOSION_DURATION)
            size = int(EXPLOSION_RADIUS * (1 + progress * 0.5))
            # Multiple expanding rings with varying opacity
            if progress < 0.3:
                pygame.draw.circle(self.screen, (255, 255, 200), (int(explosion.x), int(explosion.y)), int(size * 1.2))
            pygame.draw.circle(self.screen, (255, 255, 0), (int(explosion.x), int(explosion.y)), size)
            pygame.draw.circle(self.screen, (255, 150, 0), (int(explosion.x), int(explosion.y)), int(size * 0.8))
            pygame.draw.circle(self.screen, COLOR_EXPLOSION, (int(explosion.x), int(explosion.y)), int(size * 0.6))
            pygame.draw.circle(self.screen, COLOR_RED, (int(explosion.x), int(explosion.y)), int(size * 0.4))
            pygame.draw.circle(self.screen, (100, 0, 0), (int(explosion.x), int(explosion.y)), int(size * 0.2))
        
        # Draw score popups
        for popup in self.score_popups:
            if popup.active:
                alpha = popup.timer / 1.5
                # Determine color based on score
                if popup.score >= SCORE_PERFECT:
                    color = (255, 215, 0)  # Gold
                elif popup.score >= SCORE_CLOSE:
                    color = (255, 165, 0)  # Orange
                else:
                    color = (255, 255, 255)  # White
                
                # Draw with outline for readability
                text = self.font_small.render(popup.text, True, COLOR_BLACK)
                text_rect = text.get_rect(center=(int(popup.x), int(popup.y)))
                # Outline
                for offset in [(-2,-2), (-2,2), (2,-2), (2,2)]:
                    self.screen.blit(text, (text_rect.x + offset[0], text_rect.y + offset[1]))
                # Main text
                text = self.font_small.render(popup.text, True, color)
                self.screen.blit(text, text_rect)
            
    def draw_name_entry(self):
        """Draw name entry screen"""
        self.screen.fill(COLOR_BLACK)
        
        # Title
        title = self.font_large.render("HIGH SCORE!", True, COLOR_GREEN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(title, title_rect)
        
        # Score
        score_text = self.font_medium.render(f"Score: {self.score}", True, COLOR_WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 300))
        self.screen.blit(score_text, score_rect)
        
        # Prompt
        prompt = self.font_small.render("Enter your name:", True, COLOR_WHITE)
        prompt_rect = prompt.get_rect(center=(SCREEN_WIDTH // 2, 400))
        self.screen.blit(prompt, prompt_rect)
        
        # Name
        name_display = self.player_name + "_"
        name_text = self.font_medium.render(name_display, True, COLOR_GREEN)
        name_rect = name_text.get_rect(center=(SCREEN_WIDTH // 2, 480))
        self.screen.blit(name_text, name_rect)
        
        # Instructions
        inst = self.font_small.render("Press ENTER when done", True, COLOR_GRAY)
        inst_rect = inst.get_rect(center=(SCREEN_WIDTH // 2, 600))
        self.screen.blit(inst, inst_rect)
        
    def draw_game_over(self):
        """Draw game over screen"""
        self.screen.fill(COLOR_BLACK)
        
        # Title
        title = self.font_large.render("GAME OVER", True, COLOR_WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title, title_rect)
        
        # Final score
        score_text = self.font_medium.render(f"Final Score: {self.score}", True, COLOR_WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(score_text, score_rect)
        
        # Stats
        ships_text = self.font_small.render(f"Ships Hit: {self.ships_hit}/{SHIPS_PER_GAME}", True, COLOR_WHITE)
        ships_rect = ships_text.get_rect(center=(SCREEN_WIDTH // 2, 260))
        self.screen.blit(ships_text, ships_rect)
        
        # High scores title
        hs_title = self.font_medium.render("HIGH SCORES", True, COLOR_GREEN)
        hs_rect = hs_title.get_rect(center=(SCREEN_WIDTH // 2, 320))
        self.screen.blit(hs_title, hs_rect)
        
        # High scores in two columns (1-5 and 6-10)
        left_x = SCREEN_WIDTH // 2 - 200
        right_x = SCREEN_WIDTH // 2 + 50
        start_y = 380
        
        for i, score_entry in enumerate(self.high_scores[:MAX_HIGH_SCORES]):
            if i < 5:
                # Left column (1-5)
                x = left_x
                y = start_y + i * 40
            else:
                # Right column (6-10)
                x = right_x
                y = start_y + (i - 5) * 40
            
            text = f"{i+1}. {score_entry['name']:<10} {score_entry['score']:>6}"
            color = COLOR_GREEN if score_entry['score'] == self.score else COLOR_WHITE
            hs_text = self.font_small.render(text, True, color)
            self.screen.blit(hs_text, (x, y))
            
        # Instructions
        inst = self.font_small.render("Press SPACE to play again, ESC to quit", True, COLOR_GRAY)
        inst_rect = inst.get_rect(center=(SCREEN_WIDTH // 2, 680))
        self.screen.blit(inst, inst_rect)
        
    def run(self):
        """Main game loop"""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # Delta time in seconds
            
            self.handle_events()
            self.update(dt)
            self.draw()
            
        pygame.quit()
        sys.exit()


def main():
    """Entry point"""
    game = SubmarineGame()
    game.run()


if __name__ == "__main__":
    main()
