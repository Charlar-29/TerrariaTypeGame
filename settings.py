"""Game settings and constants."""

# Display
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# Tile settings
TILE_SIZE = 16
RENDER_SCALE = 2
SCALED_TILE = TILE_SIZE * RENDER_SCALE

# World sizes (in tiles)
WORLD_SIZES = {
    "Small": (4200, 1200),
    "Medium": (6400, 1800),
    "Large": (8400, 2400),
}

# Colors
SKY_BLUE = (135, 206, 235)
DEEP_SKY = (25, 25, 112)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
BROWN = (139, 90, 43)
DARK_BROWN = (101, 67, 33)
GREEN = (34, 139, 34)
DARK_GREEN = (0, 100, 0)
STONE_GRAY = (136, 140, 141)
DIRT_BROWN = (155, 118, 83)
SAND_YELLOW = (237, 201, 175)
WATER_BLUE = (64, 164, 223)
COPPER_ORANGE = (184, 115, 51)
IRON_GRAY = (161, 157, 148)
GOLD_YELLOW = (255, 215, 0)
WOOD_BROWN = (160, 120, 60)
LEAF_GREEN = (50, 160, 50)
MENU_BG = (30, 30, 60)
MENU_HIGHLIGHT = (60, 60, 120)
MENU_TEXT = (255, 255, 255)
MENU_ACCENT = (100, 200, 255)

# Tile types
TILE_AIR = 0
TILE_DIRT = 1
TILE_STONE = 2
TILE_GRASS = 3
TILE_SAND = 4
TILE_WATER = 5
TILE_COPPER = 6
TILE_IRON = 7
TILE_GOLD = 8
TILE_WOOD = 9
TILE_LEAVES = 10
TILE_BEDROCK = 11

TILE_COLORS = {
    TILE_AIR: None,
    TILE_DIRT: DIRT_BROWN,
    TILE_STONE: STONE_GRAY,
    TILE_GRASS: GREEN,
    TILE_SAND: SAND_YELLOW,
    TILE_WATER: WATER_BLUE,
    TILE_COPPER: COPPER_ORANGE,
    TILE_IRON: IRON_GRAY,
    TILE_GOLD: GOLD_YELLOW,
    TILE_WOOD: WOOD_BROWN,
    TILE_LEAVES: LEAF_GREEN,
    TILE_BEDROCK: DARK_GRAY,
}

# Player settings
PLAYER_SPEED = 200
PLAYER_JUMP_SPEED = 350
GRAVITY = 800
MAX_FALL_SPEED = 600
PLAYER_WIDTH = 20
PLAYER_HEIGHT = 42

# Skin color options
SKIN_COLORS = [
    (255, 224, 189),
    (255, 205, 148),
    (234, 192, 134),
    (255, 173, 96),
    (198, 134, 66),
    (141, 85, 36),
    (100, 60, 30),
    (60, 46, 40),
]

# Hair color options
HAIR_COLORS = [
    (40, 30, 20),
    (80, 50, 30),
    (160, 80, 30),
    (200, 170, 50),
    (220, 220, 220),
    (180, 50, 50),
    (50, 50, 180),
    (50, 150, 50),
    (180, 50, 180),
    (50, 180, 180),
]

# Clothing color options
CLOTHING_COLORS = [
    (200, 50, 50),
    (50, 50, 200),
    (50, 200, 50),
    (200, 200, 50),
    (200, 100, 50),
    (150, 50, 200),
    (50, 200, 200),
    (200, 200, 200),
    (100, 100, 100),
    (40, 40, 40),
]

# Hair styles (defined as simple polygon offsets from head position)
HAIR_STYLES = [
    "short",
    "medium",
    "long",
    "spiky",
    "mohawk",
    "bald",
]
