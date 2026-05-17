"""
Player module for Step 3.
Handles tile-by-tile movement and drawing.
"""

import pygame

from settings import TILE_SIZE


class Player:
    def __init__(self, start_row, start_col):
        self.row = start_row
        self.col = start_col

        # Movement delay helps movement feel controlled and readable.
        # Player moves one tile every few milliseconds while a key is held.
        self.move_delay_ms = 120
        self.last_move_time = 0

        # Simple visible color for now.
        self.color = (70, 170, 255)

    def update(self, keys, maze):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_move_time < self.move_delay_ms:
            return

        next_row = self.row
        next_col = self.col

        # Arrow keys and WASD both supported.
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            next_row -= 1
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            next_row += 1
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
            next_col -= 1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            next_col += 1
        else:
            return

        # Block walls.
        if maze.is_wall(next_row, next_col):
            self.last_move_time = current_time
            return

        # Block stepping onto the exit until every coin is collected (door locked).
        if maze.is_exit(next_row, next_col) and not maze.all_coins_collected():
            self.last_move_time = current_time
            return

        self.row = next_row
        self.col = next_col
        self.last_move_time = current_time

    def draw(self, surface):
        """
        Simple "human" look using only shapes (no image files).
        Position is still one grid cell — only the picture changed from a plain square.
        """
        px = self.col * TILE_SIZE
        py = self.row * TILE_SIZE
        cx = px + TILE_SIZE // 2

        # Head (soft skin tone)
        head_c = (240, 200, 175)
        pygame.draw.circle(surface, head_c, (cx, py + 11), 8)
        pygame.draw.circle(surface, (200, 150, 130), (cx, py + 11), 8, 1)

        # Shirt / body — keeps your existing accent color
        body = pygame.Rect(cx - 9, py + 18, 18, 13)
        pygame.draw.rect(surface, self.color, body, border_radius=4)
        pygame.draw.rect(surface, (40, 100, 180), body, 1, border_radius=4)

        # Arms (small rectangles to the sides)
        arm_y = py + 20
        pygame.draw.rect(surface, head_c, pygame.Rect(cx - 14, arm_y, 5, 7), border_radius=2)
        pygame.draw.rect(surface, head_c, pygame.Rect(cx + 9, arm_y, 5, 7), border_radius=2)

        # Legs / pants
        pygame.draw.rect(surface, (50, 60, 130), pygame.Rect(cx - 8, py + 30, 7, 8), border_radius=1)
        pygame.draw.rect(surface, (50, 60, 130), pygame.Rect(cx + 1, py + 30, 7, 8), border_radius=1)

        # Feet
        pygame.draw.rect(surface, (35, 35, 40), pygame.Rect(cx - 9, py + 35, 7, 4))
        pygame.draw.rect(surface, (35, 35, 40), pygame.Rect(cx + 2, py + 35, 7, 4))
