"""
Game settings for AI Maze Escape (Step 1).
Keeping constants here makes the main file cleaner and easier to edit.
"""

# Screen settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Grid / tile setting (used later when we build the maze)
TILE_SIZE = 40

# Basic colors (R, G, B)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 120, 220)
BG_COLOR = (30, 30, 30)
FLOOR_COLOR = (60, 60, 60)
WALL_COLOR = (140, 140, 140)

# Simple UI polish (Step 7) — high contrast, readable on screen
MENU_BG = (22, 26, 36)
TITLE_COLOR = (235, 238, 245)
ACCENT_CYAN = (110, 200, 255)
WIN_COLOR = (130, 220, 160)
LOSE_COLOR = (255, 130, 130)
OVERLAY_RGBA = (12, 16, 28, 210)
HUD_COLOR = (220, 224, 232)
HUD_DIM = (150, 155, 170)

# Maze grid must fit the window (used by random generation).
MAZE_COLS_MAX = SCREEN_WIDTH // TILE_SIZE
MAZE_ROWS_MAX = SCREEN_HEIGHT // TILE_SIZE
FINAL_LEVEL = 5

# Enemy waits this long after each level loads before chasing (milliseconds).
ENEMY_START_DELAY_MS = 2000
