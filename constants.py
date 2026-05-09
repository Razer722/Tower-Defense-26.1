# Constants use all CAPS
ROWS = 30
COLS = 30
TILE_SIZE = 32
SIDE_PANEL = 300
SCREEN_WIDTH = TILE_SIZE * ROWS
SCREEN_HEIGHT = TILE_SIZE * COLS
FPS = 60
TOTAL_LEVELS = 1  # 15 levels

# Enemy constants
SPAWN_COOLDOWN = 400  # Change number for balance changes (higher for easier)

# Turret Constants
TURRET_LEVELS = 4
BUY_COST = 200
UPGRADE_COST = 100
KILL_REWARD = 10
LEVEL_COMPLETE_REWARD = 250
ANIMATION_STEPS = 8
ANIMATION_DELAY = 15
DAMAGE = 5
REFUND_TURRET_RATE = 0.75

# player data:
HEALTH = 35
MONEY = 1000
player_data = {
    "coins": 100,
    "tiles_owned": 3,
    "inventory": ["basic_turret", "cannon"], # What you have in your workshop
    "buildings": [
        {"type": "farm", "pos": (0,0)},
        {"type": "shelter", "pos": (1,0)},
        {"type": "workshop", "pos": (2,0)}
    ]
}

# City Data
COLS_CITY = 10
ROWS_CITY = 10
TILE_SPACING = 110