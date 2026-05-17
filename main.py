"""
AI Maze Escape — random mazes, 5-level campaign, HUD, end screens.
"""

import pygame

from enemy import Enemy
from maze import Maze
from player import Player
from settings import (
    ACCENT_CYAN,
    BG_COLOR,
    FINAL_LEVEL,
    FPS,
    HUD_COLOR,
    HUD_DIM,
    LOSE_COLOR,
    MENU_BG,
    OVERLAY_RGBA,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    TITLE_COLOR,
    WIN_COLOR,
)


def create_new_game(level):
    """
    New random maze for this level number, plus player and enemy with matching difficulty.
    """
    maze = Maze(level=level)

    player_start = maze.find_tile("P")
    if player_start is None:
        raise ValueError("Maze must contain a 'P' start tile.")

    enemy_start = maze.find_tile("E")
    if enemy_start is None:
        raise ValueError("Maze must contain an 'E' enemy start tile.")

    player = Player(start_row=player_start[0], start_col=player_start[1])
    enemy = Enemy(
        start_row=enemy_start[0],
        start_col=enemy_start[1],
        level=level,
    )
    return maze, player, enemy


def format_time_mm_ss(elapsed_ms):
    """Turn milliseconds into MM:SS for the HUD."""
    total_sec = max(0, int(elapsed_ms // 1000))
    minutes, seconds = divmod(total_sec, 60)
    return f"{minutes:02d}:{seconds:02d}"


def draw_menu(screen, title_font, subtitle_font):
    """Title screen before the maze loads."""
    screen.fill(MENU_BG)

    title = title_font.render("AI Maze Escape", True, TITLE_COLOR)
    title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
    screen.blit(title, title_rect)

    hint = subtitle_font.render("Press ENTER to Start", True, ACCENT_CYAN)
    hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
    screen.blit(hint, hint_rect)


def draw_hud(screen, small_font, collected, total_coins, level_label, elapsed_ms):
    """Coins, level, and timer while playing."""
    coin_surface = small_font.render(
        f"Coins: {collected}/{total_coins}",
        True,
        HUD_COLOR,
    )
    screen.blit(coin_surface, (12, 10))

    level_surface = small_font.render(level_label, True, HUD_DIM)
    level_rect = level_surface.get_rect(topright=(SCREEN_WIDTH - 12, 10))
    screen.blit(level_surface, level_rect)

    time_surface = small_font.render(
        f"Time: {format_time_mm_ss(elapsed_ms)}",
        True,
        HUD_COLOR,
    )
    time_rect = time_surface.get_rect(topright=(SCREEN_WIDTH - 12, 36))
    screen.blit(time_surface, time_rect)


def draw_end_overlay(screen, title_font, body_font, title_text, title_color):
    """
    Darken the scene and show a clear win/lose message.
    Game world is already drawn underneath — overlay sits on top.
    """
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill(OVERLAY_RGBA)
    screen.blit(overlay, (0, 0))

    title_surface = title_font.render(title_text, True, title_color)
    title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 18))
    screen.blit(title_surface, title_rect)

    hint_surface = body_font.render("Press R to restart", True, TITLE_COLOR)
    hint_rect = hint_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 36))
    screen.blit(hint_surface, hint_rect)


def draw_pause_overlay(screen, title_font, body_font):
    """Overlay shown while the game is paused."""
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill(OVERLAY_RGBA)
    screen.blit(overlay, (0, 0))

    title_surface = title_font.render("PAUSED", True, TITLE_COLOR)
    title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 18))
    screen.blit(title_surface, title_rect)

    hint_surface = body_font.render("Press SPACE to resume — Press ESC to exit", True, TITLE_COLOR)
    hint_rect = hint_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 36))
    screen.blit(hint_surface, hint_rect)


def main():
    pygame.init()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("AI Maze Escape")

    clock = pygame.time.Clock()

    title_font = pygame.font.SysFont("arial", 52, bold=True)
    menu_font = pygame.font.SysFont("arial", 24)
    hud_font = pygame.font.SysFont("arial", 22)
    end_title_font = pygame.font.SysFont("arial", 44, bold=True)
    end_body_font = pygame.font.SysFont("arial", 26)

    # menu | playing — end states use flags on top of playing draw
    in_menu = True
    maze = None
    player = None
    enemy = None

    # Pause state: when True, game updates are suspended and a pause overlay is shown.
    paused = False
    pause_start_ticks = 0

    collected_coins = 0
    game_lost = False
    escaped_all_levels = False
    level_start_ticks = 0
    current_level = 1

    running = True
    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                # Start the run from the title screen.
                if in_menu and event.key == pygame.K_RETURN:
                    current_level = 1
                    maze, player, enemy = create_new_game(current_level)
                    collected_coins = 0
                    game_lost = False
                    escaped_all_levels = False
                    level_start_ticks = pygame.time.get_ticks()
                    in_menu = False

                elif not in_menu and event.key == pygame.K_r:
                    # Retry after lose, or full restart after beating all levels.
                    if game_lost:
                        maze, player, enemy = create_new_game(current_level)
                        collected_coins = 0
                        game_lost = False
                        level_start_ticks = pygame.time.get_ticks()
                    elif escaped_all_levels:
                        current_level = 1
                        maze, player, enemy = create_new_game(current_level)
                        collected_coins = 0
                        escaped_all_levels = False
                        level_start_ticks = pygame.time.get_ticks()

                # Toggle pause during play with SPACE. When paused, timer stops.
                elif not in_menu and event.key == pygame.K_SPACE:
                    # Only toggle if a level is active
                    if maze is not None and not game_lost and not escaped_all_levels:
                        if not paused:
                            paused = True
                            pause_start_ticks = pygame.time.get_ticks()
                        else:
                            # Unpausing: shift start time forward so elapsed excludes pause.
                            now = pygame.time.get_ticks()
                            level_start_ticks += now - pause_start_ticks
                            paused = False

                # Press ESC to immediately exit the game.
                elif event.key == pygame.K_ESCAPE:
                    running = False

        if not in_menu and maze is not None and not game_lost and not escaped_all_levels:
            # When paused, skip game updates (movement, enemy, coin checks).
            if not paused:
                keys = pygame.key.get_pressed()
                player.update(keys, maze)

                if maze.collect_coin(player.row, player.col):
                    collected_coins += 1

                enemy.update(maze, player.row, player.col)

                if (player.row, player.col) == (enemy.row, enemy.col):
                    game_lost = True
                elif maze.all_coins_collected() and maze.is_exit(player.row, player.col):
                    if current_level < FINAL_LEVEL:
                        # Next level: new maze, more difficulty.
                        current_level += 1
                        maze, player, enemy = create_new_game(current_level)
                        collected_coins = 0
                        level_start_ticks = pygame.time.get_ticks()
                    else:
                        escaped_all_levels = True

        # ----- Drawing -----
        if in_menu:
            draw_menu(screen, title_font, menu_font)
        else:
            screen.fill(BG_COLOR)
            maze.draw(screen)
            enemy.draw(screen)
            player.draw(screen)

            elapsed_ms = pygame.time.get_ticks() - level_start_ticks
            draw_hud(
                screen,
                hud_font,
                collected_coins,
                maze.total_coins,
                f"Level {current_level}/{FINAL_LEVEL}",
                elapsed_ms,
            )

            if game_lost:
                draw_end_overlay(
                    screen,
                    end_title_font,
                    end_body_font,
                    "YOU LOSE",
                    LOSE_COLOR,
                )
            elif escaped_all_levels:
                draw_end_overlay(
                    screen,
                    end_title_font,
                    end_body_font,
                    "YOU ESCAPED ALL LEVELS!",
                    WIN_COLOR,
                )

            # If paused, draw the pause overlay on top of the scene.
            if paused:
                draw_pause_overlay(screen, end_title_font, end_body_font)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
