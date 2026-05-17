"""
A* pathfinding for the grid-based maze.

The maze is stored as a list of strings (same as Maze.layout), where:
  '#' = wall (not walkable)
Any other character = walkable floor (including P, E, C, X, '.').

This module is standalone so the enemy can call it later without coupling to pygame.
"""

import heapq
from typing import List, Tuple

# Grid cells are (row, col) — row grows downward, col grows rightward.
GridPos = Tuple[int, int]


def manhattan_distance(a: GridPos, b: GridPos) -> int:
    """Heuristic: straight-line estimate on a 4-way grid (no diagonals)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def in_bounds(layout: List[str], row: int, col: int) -> bool:
    """Return True if (row, col) lies inside the grid."""
    rows = len(layout)
    if rows == 0:
        return False
    cols = len(layout[0])
    return 0 <= row < rows and 0 <= col < cols


def is_wall(layout: List[str], row: int, col: int) -> bool:
    """Wall tiles block movement."""
    if not in_bounds(layout, row, col):
        return True
    return layout[row][col] == "#"


def neighbors_four(layout: List[str], row: int, col: int) -> List[GridPos]:
    """Walkable neighbors: up, down, left, right (cost 1 each)."""
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    result: List[GridPos] = []
    for dr, dc in directions:
        nr, nc = row + dr, col + dc
        if not is_wall(layout, nr, nc):
            result.append((nr, nc))
    return result


def reconstruct_path(came_from: dict, current: GridPos) -> List[GridPos]:
    """
    Walk backwards from goal to start using parent pointers.
    came_from maps each cell to the cell we stepped from to reach it.
    """
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


def astar_path(
    layout: List[str],
    start: GridPos,
    goal: GridPos,
) -> List[GridPos]:
    """
    Find a shortest path from start to goal using A*.

    - Avoids '#' wall cells.
    - Uses Manhattan distance as the heuristic (admissible on this 4-way grid).
    - Returns a list of grid positions from start to goal (inclusive).
      If start == goal, returns [start].
      If no path exists, returns an empty list.

    Example (later, with enemy):
        path = astar_path(maze.layout, enemy_pos, player_pos)
    """
    if not in_bounds(layout, start[0], start[1]) or is_wall(layout, start[0], start[1]):
        return []
    if not in_bounds(layout, goal[0], goal[1]) or is_wall(layout, goal[0], goal[1]):
        return []

    if start == goal:
        return [start]

    # g_score[(r,c)] = cheapest known cost from start to (r,c)
    g_score: dict = {start: 0}
    # For path reconstruction: came_from[child] = parent
    came_from: dict = {}
    tie_break = 0
    # Priority queue: smallest f = g + h first. Second element breaks ties in heapq.
    open_heap: list = []
    heapq.heappush(
        open_heap,
        (manhattan_distance(start, goal), tie_break, start[0], start[1]),
    )
    tie_break += 1
    closed: set = set()

    while open_heap:
        _, _, row, col = heapq.heappop(open_heap)
        current: GridPos = (row, col)

        if current in closed:
            continue
        closed.add(current)

        if current == goal:
            return reconstruct_path(came_from, current)

        for next_cell in neighbors_four(layout, current[0], current[1]):
            tentative_g = g_score[current] + 1

            if tentative_g < g_score.get(next_cell, float("inf")):
                came_from[next_cell] = current
                g_score[next_cell] = tentative_g
                f = tentative_g + manhattan_distance(next_cell, goal)
                heapq.heappush(open_heap, (f, tie_break, next_cell[0], next_cell[1]))
                tie_break += 1

    # Open set emptied without reaching goal: no path
    return []
