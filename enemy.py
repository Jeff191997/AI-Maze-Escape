"""
Enemy AI — chases the player using A* on the maze grid.
"""

import pygame

from pathfinding import astar_path
from settings import ENEMY_START_DELAY_MS, TILE_SIZE


def enemy_delay_for_level(level):
    """
    Shorter delay = faster enemy. Must stay slower than the player's step (~120 ms).
    Level 1 is extra slow for a fair start; later levels ramp up.
    """
    delays = {1: 420, 2: 300, 3: 270, 4: 235, 5: 200}
    return delays.get(level, max(165, 200 - (level - 5) * 20))


class Enemy:
    def __init__(self, start_row, start_col, level=1):
        self.row = start_row
        self.col = start_col

        # Slower than the player so the game is fair (see Player.move_delay_ms).
        self.move_delay_ms = enemy_delay_for_level(level)
        self.last_move_time = 0

        # No chasing until this time — gives the player a safe moment at level start.
        self._chase_start_ms = pygame.time.get_ticks() + ENEMY_START_DELAY_MS

        self.color = (220, 60, 60)

    def update(self, maze, player_row, player_col):
        """
        Plan a shortest path to the player with A* and move one tile along it.
        Called every frame; actual movement only happens every move_delay_ms.
        """
        current_time = pygame.time.get_ticks()
        if current_time < self._chase_start_ms:
            return
        if current_time - self.last_move_time < self.move_delay_ms:
            return

        # Shortest path through walkable cells (walls are '#' in layout).
        path = astar_path(
            maze.layout,
            (self.row, self.col),
            (player_row, player_col),
        )

        # No path or already on the player — either stay still or we're about to "catch".
        if len(path) < 2:
            self.last_move_time = current_time
            return

        # path[0] is current cell; path[1] is the next step toward the player.
        self.row, self.col = path[1]

        self.last_move_time = current_time

    def draw(self, surface):
        """
        Simple "monster" made from shapes only (no assets, no logic changes).
        """
        px = self.col * TILE_SIZE
        py = self.row * TILE_SIZE
        cx = px + TILE_SIZE // 2
        cy = py + TILE_SIZE // 2

        body_rect = pygame.Rect(px + 5, py + 10, TILE_SIZE - 10, TILE_SIZE - 14)
        # Main body — slightly darker outline reads better on the floor
        pygame.draw.ellipse(surface, self.color, body_rect)
        pygame.draw.ellipse(surface, (140, 35, 35), body_rect, 2)

        # Simple horns
        horn_color = (90, 25, 25)
        pygame.draw.polygon(
            surface,
            horn_color,
            [(cx - 12, py + 14), (cx - 16, py + 2), (cx - 6, py + 10)],
        )
        pygame.draw.polygon(
            surface,
            horn_color,
            [(cx + 12, py + 14), (cx + 16, py + 2), (cx + 6, py + 10)],
        )

        # Eyes (big and cartoony)
        eye_white = (245, 245, 250)
        pygame.draw.circle(surface, eye_white, (cx - 7, cy - 2), 6)
        pygame.draw.circle(surface, eye_white, (cx + 7, cy - 2), 6)
        pygame.draw.circle(surface, (20, 20, 25), (cx - 7, cy - 2), 3)
        pygame.draw.circle(surface, (20, 20, 25), (cx + 7, cy - 2), 3)
        pygame.draw.circle(surface, (255, 255, 255), (cx - 9, cy - 4), 2)

        # Little teeth
        for i in range(3):
            tx = cx - 6 + i * 6
            pygame.draw.rect(surface, (240, 240, 245), pygame.Rect(tx, cy + 10, 4, 5))
