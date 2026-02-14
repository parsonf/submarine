"""
Configuration file for Submarine game constants
"""

# Display settings
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60
WINDOW_TITLE = "Submarine"

# Classic mode grid settings (ASCII character simulation)
BLOCK_SIZE = 8  # Each "character" is 8x8 pixels
GRID_WIDTH = SCREEN_WIDTH // BLOCK_SIZE  # 128 blocks wide
GRID_HEIGHT = SCREEN_HEIGHT // BLOCK_SIZE  # 96 blocks tall

# Colors - Classic mode
COLOR_SKY = (135, 206, 235)  # Light blue
COLOR_SUN = (255, 255, 0)  # Yellow
COLOR_CLOUD = (255, 255, 255)  # White
COLOR_OCEAN = (0, 105, 148)  # Deep blue
COLOR_OCEAN_LINE = (0, 0, 139)  # Dark blue
COLOR_SHIP = (139, 69, 19)  # Brown
COLOR_TUBE = (64, 64, 64)  # Dark gray
COLOR_MISSILE = (255, 0, 0)  # Red
COLOR_EXPLOSION = (255, 165, 0)  # Orange

# UI Colors
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_GRAY = (128, 128, 128)
COLOR_GREEN = (0, 255, 0)
COLOR_RED = (255, 0, 0)

# Game settings
SHIPS_PER_GAME = 10
SHIP_MIN_SPEED = 4.0  # seconds to cross screen
SHIP_MAX_SPEED = 8.0  # seconds to cross screen
SHIP_Y_POSITION = 380  # Y coordinate for horizon/ship line (adjusted to sit on water)

# Ship dimensions
SHIP_WIDTH = 80  # Larger for classic mode
SHIP_HEIGHT = 40  # Taller for classic mode
MODERN_SHIP_WIDTH = 120  # Larger for modern mode
MODERN_SHIP_HEIGHT = 60  # Taller for modern mode

# Missile settings
MISSILE_SPEED = 400  # pixels per second
MISSILE_RADIUS = 5
MISSILE_TARGET_X = SCREEN_WIDTH // 2  # Center of screen
MISSILE_TARGET_Y = SHIP_Y_POSITION  # Where ships travel

# Launcher tube settings
TUBE_LEFT_X = 150
TUBE_RIGHT_X = SCREEN_WIDTH - 150
TUBE_Y = SCREEN_HEIGHT - 50
TUBE_WIDTH = 20
TUBE_HEIGHT = 80

# Scoring
SCORE_PERFECT = 100  # Direct hit
SCORE_CLOSE = 50  # Within 20 pixels
SCORE_HIT = 25  # Within 40 pixels
HIT_DISTANCE_PERFECT = 15
HIT_DISTANCE_CLOSE = 30
HIT_DISTANCE_FAR = 50

# High scores
MAX_HIGH_SCORES = 10
NAME_MAX_LENGTH = 10
SCORES_FILE = "high_scores.json"

# Sun settings
SUN_RADIUS = 40
SUN_X = 150
SUN_Y = 100

# Cloud settings
CLOUD_COUNT = 3
CLOUD_WIDTH = 80
CLOUD_HEIGHT = 40

# Explosion settings
EXPLOSION_DURATION = 0.5  # seconds
EXPLOSION_RADIUS = 40
