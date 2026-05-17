"""
Maze module: drawing helpers + random maze generation (Step 9).
"""

import random
from collections import deque

import pygame

from pathfinding import astar_path, is_wall, manhattan_distance
from settings import FLOOR_COLOR, MAZE_COLS_MAX, MAZE_ROWS_MAX, TILE_SIZE

# Directions for neighbor / BFS checks (same as pathfinding grid moves).
_ADJ = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def draw_brick_wall_tile(surface, rect):
    """
    Visual-only: one wall cell drawn as staggered brick/stone (gameplay still uses '#' only).
    """
    mortar = (68, 72, 78)
    brick_a = (118, 72, 56)
    brick_b = (138, 86, 68)

    surface.fill(mortar, rect)

    cols = 2
    rows = 3
    bw = max(1, rect.width // cols)
    bh = max(1, rect.height // rows)
    half = bw // 2

    for r in range(rows):
        y0 = rect.y + r * bh
        h = bh if r < rows - 1 else rect.bottom - y0
        row_offset = half if (r % 2 == 1) else 0
        x = rect.x - row_offset
        col_i = 0
        while x < rect.right:
            brick = pygame.Rect(x, y0, bw, h).clip(rect)
            if brick.width > 0 and brick.height > 0:
                shade = brick_a if (r + col_i) % 2 == 0 else brick_b
                pygame.draw.rect(surface, shade, brick)
                pygame.draw.rect(surface, (92, 95, 102), brick, 1)
            col_i += 1
            x += bw

    pygame.draw.rect(surface, (52, 55, 62), rect, 1)


def draw_exit_tile(surface, rect, is_open):
    """
    Visual-only exit door. Locked = dark + lock until all coins are collected; open = bright.
    Game logic uses is_open from maze.all_coins_collected().
    """
    if not is_open:
        # ----- Locked: darker door + simple lock symbol -----
        frame_color = (38, 48, 42)
        door_color = (42, 72, 52)
        pygame.draw.rect(surface, frame_color, rect, border_radius=4)
        inner = rect.inflate(-10, -10)
        pygame.draw.rect(surface, door_color, inner, border_radius=3)
        mid_x = inner.centerx
        pygame.draw.line(
            surface,
            (28, 55, 36),
            (mid_x, inner.top + 3),
            (mid_x, inner.bottom - 3),
            2,
        )

        # Small padlock (gold) in the center — shackle + body
        lc_x = inner.centerx
        lc_y = inner.centery + 1
        gold = (210, 175, 55)
        pygame.draw.lines(
            surface,
            gold,
            False,
            [
                (lc_x - 5, lc_y - 1),
                (lc_x - 5, lc_y - 7),
                (lc_x + 5, lc_y - 7),
                (lc_x + 5, lc_y - 1),
            ],
            2,
        )
        pygame.draw.rect(
            surface,
            gold,
            pygame.Rect(lc_x - 5, lc_y - 1, 10, 10),
            border_radius=2,
        )
        pygame.draw.circle(surface, (28, 32, 30), (lc_x, lc_y + 4), 2)

    else:
        # ----- Open: brighter green/yellow so it reads "you can go through" -----
        frame_color = (55, 130, 80)
        pygame.draw.rect(surface, frame_color, rect, border_radius=4)
        inner = rect.inflate(-8, -8)
        pygame.draw.rect(surface, (90, 230, 130), inner, border_radius=3)
        # Warm "light" from inside
        glow = inner.inflate(-6, -6)
        pygame.draw.rect(surface, (255, 245, 110), glow, border_radius=2)

        mid_x = inner.centerx
        pygame.draw.line(
            surface,
            (40, 160, 80),
            (mid_x, inner.top + 2),
            (mid_x, inner.bottom - 2),
            2,
        )
        # Suggest door panels pushed aside
        pygame.draw.rect(surface, (55, 190, 100), pygame.Rect(inner.left + 2, inner.top + 4, 7, inner.height - 8))
        pygame.draw.rect(
            surface,
            (55, 190, 100),
            pygame.Rect(inner.right - 9, inner.top + 4, 7, inner.height - 8),
        )


def draw_coin_icon(surface, center_x, center_y, radius):
    """Larger, clearer coin: gold ring + bright center (cosmetic only)."""
    gold = (255, 210, 55)
    gold_dark = (200, 150, 30)
    # Outer ring
    pygame.draw.circle(surface, gold_dark, (center_x, center_y), radius + 1)
    pygame.draw.circle(surface, gold, (center_x, center_y), radius)
    pygame.draw.circle(surface, (255, 245, 160), (center_x, center_y), radius - 2)
    pygame.draw.circle(surface, gold_dark, (center_x, center_y), radius, 1)
    # Small glint
    pygame.draw.circle(surface, (255, 255, 220), (center_x - radius // 3, center_y - radius // 3), 2)


def _cell_dimensions_for_level(level):
    """
    Bigger levels use more cells (capped so the tile grid fits the window).
    max cell count in each axis: (MAZE_DIM - 1) // 2
    """
    max_cell_w = (MAZE_COLS_MAX - 1) // 2
    max_cell_h = (MAZE_ROWS_MAX - 1) // 2
    # Level 1 is smaller; level 5 uses the largest playable size.
    cell_w = min(max_cell_w, 5 + level)
    cell_h = min(max_cell_h, 4 + level)
    return cell_w, cell_h


def _carve_perfect_maze(cell_w, cell_h):
    """
    Recursive backtracker: every floor cell is connected (valid for P, E, coins, exit).
    Returns grid: True = wall '#', False = walkable floor.
    Size: (2*cell_h + 1) rows x (2*cell_w + 1) cols.
    """
    rows = 2 * cell_h + 1
    cols = 2 * cell_w + 1
    grid = [[True] * cols for _ in range(rows)]

    def carve(r, c):
        grid[r][c] = False
        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        random.shuffle(directions)
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 < nr < rows - 1 and 0 < nc < cols - 1 and grid[nr][nc]:
                grid[r + dr // 2][c + dc // 2] = False
                carve(nr, nc)

    carve(1, 1)
    return grid


def _punch_extra_passages(grid):
    """
    Turn a tree-like maze into one with loops: open random thin walls between
    two floor tiles. Gives alternate routes so the player can dodge the enemy.
    Mutates grid in place.
    """
    rows = len(grid)
    cols = len(grid[0])
    candidates = []
    for r in range(1, rows - 1):
        for c in range(1, cols - 1):
            if not grid[r][c]:
                continue
            # Wall tile with floor on left+right OR up+down → extra doorway
            if (not grid[r][c - 1] and not grid[r][c + 1]) or (
                not grid[r - 1][c] and not grid[r + 1][c]
            ):
                candidates.append((r, c))
    candidates = list(dict.fromkeys(candidates))
    random.shuffle(candidates)
    # Enough openings to create shortcuts; scale with maze size
    n_open = max(6, len(candidates) // 7)
    for i in range(min(n_open, len(candidates))):
        r, c = candidates[i]
        grid[r][c] = False


def _floor_cells_from_grid(grid):
    """All passable tiles (after carve), as (row, col)."""
    floors = []
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if not grid[r][c]:
                floors.append((r, c))
    return floors


def _layout_strings_from_grid(grid):
    rows = []
    for r in range(len(grid)):
        line = []
        for c in range(len(grid[0])):
            line.append("#" if grid[r][c] else ".")
        rows.append("".join(line))
    return rows


def _coin_count_for_level(level):
    """More coins on higher levels; tuned so small mazes still work."""
    return 2 + level


def _walkable_open_neighbor_count(layout, row, col):
    """How many N/E/S/W neighbors are walkable (not '#'). Used to require 2+ escape directions."""
    n = 0
    for dr, dc in _ADJ:
        if not is_wall(layout, row + dr, col + dc):
            n += 1
    return n


def _bfs_reachable(layout, start):
    """All floor tiles reachable from start (same walk rules as the game)."""
    seen = {start}
    q = deque([start])
    while q:
        r, c = q.popleft()
        for dr, dc in _ADJ:
            nr, nc = r + dr, c + dc
            if (nr, nc) in seen:
                continue
            if not is_wall(layout, nr, nc):
                seen.add((nr, nc))
                q.append((nr, nc))
    return seen


def _bfs_reachable_blocking(layout, start, blocked):
    """
    Like BFS, but tiles in `blocked` cannot be entered.
    Used to model the locked exit: you must collect coins without stepping on X.
    """
    seen = {start}
    q = deque([start])
    while q:
        r, c = q.popleft()
        for dr, dc in _ADJ:
            nr, nc = r + dr, c + dc
            if (nr, nc) in seen or (nr, nc) in blocked:
                continue
            if not is_wall(layout, nr, nc):
                seen.add((nr, nc))
                q.append((nr, nc))
    return seen


def _junctions_within_steps(layout, start, max_steps):
    """How many tiles with 3+ open neighbors within BFS distance `max_steps` of start."""
    seen = {start: 0}
    q = deque([start])
    count = 0
    while q:
        r, c = q.popleft()
        dist = seen[(r, c)]
        if _walkable_open_neighbor_count(layout, r, c) >= 3:
            count += 1
        if dist >= max_steps:
            continue
        for dr, dc in _ADJ:
            nr, nc = r + dr, c + dc
            if (nr, nc) in seen:
                continue
            if not is_wall(layout, nr, nc):
                seen[(nr, nc)] = dist + 1
                q.append((nr, nc))
    return count


def _max_corridor_run_on_path_cells(layout, path_cells):
    """
    Longest streak of 'pipe' tiles (≤2 neighbors) on a path — pure one-wide tunnels.
    """
    if len(path_cells) < 3:
        return 0
    best = 0
    run = 0
    for r, c in path_cells[1:-1]:
        if _walkable_open_neighbor_count(layout, r, c) <= 2:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


def _shortest_path_steps(layout, a, b):
    """Grid steps along a shortest path (0 if same cell or no path)."""
    path = astar_path(layout, a, b)
    if len(path) < 2:
        return 0
    return len(path) - 1


def _min_fair_enemy_path(tile_rows, tile_cols):
    """
    Require a long-ish shortest path from enemy to player at level start.
    Scales a bit with maze size so large mazes aren't trivially short.
    """
    return max(10, (tile_rows + tile_cols) // 3)


def _generate_fair_layout_once(level):
    """
    One attempt: carve maze (with extra loops), then place P, E, X, coins fairly.
    Raises ValueError if this carved map cannot host a fair layout.
    """
    cell_w, cell_h = _cell_dimensions_for_level(level)
    num_coins = _coin_count_for_level(level)

    grid = _carve_perfect_maze(cell_w, cell_h)
    # Add loops / shortcuts so there are multiple routes, not one long snake.
    _punch_extra_passages(grid)
    layout_lines = _layout_strings_from_grid(grid)
    rows = len(layout_lines)
    cols = len(layout_lines[0])
    min_path_steps = _min_fair_enemy_path(rows, cols)

    floors = _floor_cells_from_grid(grid)
    if len(floors) < 3 + num_coins:
        raise ValueError("too_small")

    # 1) Prefer spawn with 3 open directions (a real hub); else at least 2.
    hub3 = [
        f
        for f in floors
        if _walkable_open_neighbor_count(layout_lines, f[0], f[1]) >= 3
    ]
    hub2 = [
        f
        for f in floors
        if _walkable_open_neighbor_count(layout_lines, f[0], f[1]) >= 2
    ]
    player_ok = hub3 if hub3 else hub2
    if not player_ok:
        raise ValueError("no_player_hub")

    # Need a real branch/junction near spawn (loops above help this exist).
    player_ok = [
        f
        for f in player_ok
        if _junctions_within_steps(layout_lines, f, 9) >= 1
    ]
    if not player_ok:
        raise ValueError("no_branch_near_spawn")

    random.shuffle(player_ok)

    manhattan_min = 5
    # Reject if enemy↔player shortest path is one endless thin corridor.
    max_allowed_pipe_streak = 11

    for p in player_ok[:120]:
        enemy_candidates = []
        for e in floors:
            if e == p:
                continue
            if manhattan_distance(p, e) < manhattan_min:
                continue
            steps = _shortest_path_steps(layout_lines, e, p)
            if steps < min_path_steps:
                continue
            ep_path = astar_path(layout_lines, e, p)
            if _max_corridor_run_on_path_cells(layout_lines, ep_path) > max_allowed_pipe_streak:
                continue
            enemy_candidates.append(e)

        random.shuffle(enemy_candidates)

        for e in enemy_candidates[:80]:
            used_spots = {p, e}
            pool = [t for t in floors if t not in used_spots]
            if len(pool) < 1 + num_coins:
                continue
            random.shuffle(pool)
            exit_pos = pool[0]
            coin_cells = pool[1 : 1 + num_coins]
            if len(coin_cells) < num_coins:
                continue

            layout_rows = [list(row) for row in layout_lines]
            layout_rows[p[0]][p[1]] = "P"
            layout_rows[e[0]][e[1]] = "E"
            layout_rows[exit_pos[0]][exit_pos[1]] = "X"
            for r, c in coin_cells:
                layout_rows[r][c] = "C"
            final_layout = ["".join(r) for r in layout_rows]

            # Fully connected maze (with exit walkable when unlocked).
            targets = set(coin_cells) | {exit_pos}
            reachable = _bfs_reachable(final_layout, p)
            if not targets.issubset(reachable):
                continue

            # Locked exit cannot be stepped on — all coins reachable WITHOUT visiting X.
            reach_without_exit = _bfs_reachable_blocking(final_layout, p, {exit_pos})
            if not set(coin_cells).issubset(reach_without_exit):
                continue

            if _shortest_path_steps(final_layout, e, p) < min_path_steps:
                continue

            ep_path_final = astar_path(final_layout, e, p)
            if _max_corridor_run_on_path_cells(final_layout, ep_path_final) > max_allowed_pipe_streak:
                continue

            if _walkable_open_neighbor_count(final_layout, p[0], p[1]) < 2:
                continue

            if _junctions_within_steps(final_layout, p, 9) < 1:
                continue

            return final_layout

    raise ValueError("placement_failed")


def generate_level_layout(level):
    """
    Random maze + fair spawns. Regenerates until rules pass (or raises after many tries).
    """
    for _ in range(600):
        try:
            return _generate_fair_layout_once(level)
        except ValueError:
            continue

    raise RuntimeError("Could not generate a fair maze — try relaxing limits.")


class Maze:
    def __init__(self, level=1):
        """
        # = wall, . = floor, P / E / C / X = spawns and items (same as before).
        layout is randomly generated per level (Step 9).
        """
        self.level = level
        self.layout = generate_level_layout(level)

        # Useful dimensions for drawing and future logic.
        self.rows = len(self.layout)
        self.cols = len(self.layout[0])

        # Store gameplay objects from map symbols.
        self.coin_positions = set()
        self.exit_position = None
        for row in range(self.rows):
            for col in range(self.cols):
                tile = self.layout[row][col]
                if tile == "C":
                    self.coin_positions.add((row, col))
                elif tile == "X":
                    self.exit_position = (row, col)

        self.total_coins = len(self.coin_positions)

    def find_tile(self, symbol):
        """
        Return the (row, col) of the first tile matching symbol.
        Example: symbol 'P' gives the player start position.
        """
        for row in range(self.rows):
            for col in range(self.cols):
                if self.layout[row][col] == symbol:
                    return row, col
        return None

    def is_wall(self, row, col):
        # Out of bounds counts as blocked so player cannot leave the map.
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            return True
        return self.layout[row][col] == "#"

    def collect_coin(self, row, col):
        """
        Remove a coin from this tile if it exists.
        Returns True if a coin was collected.
        """
        position = (row, col)
        if position in self.coin_positions:
            self.coin_positions.remove(position)
            return True
        return False

    def all_coins_collected(self):
        return len(self.coin_positions) == 0

    def is_exit(self, row, col):
        return self.exit_position == (row, col)

    def draw(self, surface):
        # Draw every tile so floor and walls are clearly visible.
        for row in range(self.rows):
            for col in range(self.cols):
                tile = self.layout[row][col]

                tile_rect = pygame.Rect(
                    col * TILE_SIZE,
                    row * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE,
                )

                # Draw floor first as the base layer.
                pygame.draw.rect(surface, FLOOR_COLOR, tile_rect)

                # Walls: brick/stone style (still the same '#' cells for gameplay).
                if tile == "#":
                    draw_brick_wall_tile(surface, tile_rect)

                # Exit tile: locked look until all coins collected, then open.
                if tile == "X":
                    draw_exit_tile(
                        surface,
                        tile_rect.inflate(-6, -6),
                        self.all_coins_collected(),
                    )

        # Draw remaining coins on top of floor so they stay easy to see.
        for row, col in self.coin_positions:
            center_x = col * TILE_SIZE + TILE_SIZE // 2
            center_y = row * TILE_SIZE + TILE_SIZE // 2
            draw_coin_icon(surface, center_x, center_y, TILE_SIZE // 5)
