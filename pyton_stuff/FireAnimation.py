#!/usr/bin/env python3
import random
import time

WIDTH = 60
HEIGHT = 22
PALETTE = " .:-=+*#%@"
MAX_HEAT = 60

# Bright, clean fire gradient (no muddy brown-reds):
# Cool tips -> warm orange-yellow heart -> clean vivid red-orange base
FIRE_COLORS = [
    160,  # ' ' (unused)
    160,  # '.' clean crimson tips
    196,  # ':' pure bright red
    202,  # '-' vibrant red-orange
    208,  # '=' warm orange
    214,  # '+' golden orange
    220,  # '*' warm yellow heart
    214,  # '#' golden orange
    202,  # '%' vivid red-orange
    196,  # '@' clean bright red base
]


def create_fire_grid(width, height):
    return [[0.0 for _ in range(width)] for _ in range(height)]


def update_fuel_bed(grid, width, max_heat):
    """Drifts the bottom ember bed slowly so spikes grow and shrink smoothly."""
    for x in range(width):
        current = grid[-1][x]
        if current == 0:
            grid[-1][x] = float(random.randint(int(max_heat * 0.4), max_heat))
        else:
            change = random.choice([-1, 0, 0, 0, 0, 0, 0, 0, 1])
            grid[-1][x] = max(max_heat * 0.35, min(float(max_heat), current + change))


def spread_fire(grid, width, height, rise_speed=0.35):
    """
    Uses floats and rise_speed (0.0 to 1.0) so heat rises slowly and smoothly
    across multiple frames instead of jumping 1 full row per frame.
    """
    for y in range(height - 1):
        for x in range(width):
            offset = random.choice([-1] + [0] * 16 + [1])
            src_x = (x + offset) % width

            decay = random.choice([2.0, 2.5, 3.0, 3.5])
            target_heat = max(0.0, grid[y + 1][src_x] - decay)

            # Blend current cell heat toward target_heat for slow, fluid motion
            current_heat = grid[y][x]
            grid[y][x] = current_heat + (target_heat - current_heat) * rise_speed


def heat_to_colored_ascii(heat_value, max_heat, palette, colors):
    if heat_value < 1.0:
        return " "

    idx = int((heat_value / max_heat) * (len(palette) - 1))
    idx = max(0, min(len(palette) - 1, idx))
    char = palette[idx]
    color_code = colors[idx]

    return f"\033[38;5;{color_code}m{char}"


def render_frame(grid, max_heat, palette, colors):
    lines = []
    for row in grid:
        line = "".join(
            heat_to_colored_ascii(cell, max_heat, palette, colors) for cell in row
        )
        lines.append(line + "\033[0m")
    return "\n".join(lines)


def run_simulation(width, height, fps=30):
    grid = create_fire_grid(width, height)
    update_fuel_bed(grid, width, MAX_HEAT)

    print("\033[2J\033[?25l", end="")  # Clear screen once and hide cursor
    try:
        while True:
            update_fuel_bed(grid, width, MAX_HEAT)
            spread_fire(grid, width, height, rise_speed=0.35)
            frame = render_frame(grid, MAX_HEAT, PALETTE, FIRE_COLORS)
            print("\033[H" + frame, end="", flush=True)
            time.sleep(1 / fps)
    except KeyboardInterrupt:
        pass
    finally:
        print("\033[0m\033[?25h")  # Reset colors and restore cursor


if __name__ == "__main__":
    run_simulation(WIDTH, HEIGHT)