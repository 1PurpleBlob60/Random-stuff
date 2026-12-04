import random
import time

WIDTH = 60
HEIGHT = 36  # Virtual pixel height (renders as 18 terminal rows using half-blocks)
MAX_HEAT = 60

# Smooth pixel fire gradient (0 = black background, up to bright yellow-white core)
FIRE_COLORS = [
    16,   # 0: Pure black (empty space)
    52,   # 1: Very dark red
    88,   # 2: Deep red
    124,  # 3: Red
    160,  # 4: Crimson
    196,  # 5: Pure bright red
    202,  # 6: Vibrant red-orange
    208,  # 7: Orange
    214,  # 8: Golden orange
    220,  # 9: Warm yellow
    226,  # 10: Bright yellow
    229,  # 11: Pale yellow-white core
]


def create_fire_grid(width, height):
    return [[0.0 for _ in range(width)] for _ in range(height)]


def update_fuel_bed(grid, width, max_heat):
    """Drifts the bottom ember bed slowly so flame spikes grow and shrink smoothly."""
    for x in range(width):
        current = grid[-1][x]
        if current == 0:
            grid[-1][x] = float(random.randint(int(max_heat * 0.45), max_heat))
        else:
            change = random.choice([-1, 0, 0, 0, 0, 0, 0, 0, 1])
            grid[-1][x] = max(max_heat * 0.35, min(float(max_heat), current + change))


def spread_fire(grid, width, height, rise_speed=0.35):
    """Smoothly propagates heat upward across the high-resolution pixel grid."""
    for y in range(height - 1):
        for x in range(width):
            offset = random.choice([-1] + [0] * 14 + [1])
            src_x = (x + offset) % width

            # Slightly smaller decay per pixel since vertical resolution is doubled
            decay = random.choice([1.0, 1.5, 2.0, 2.5])
            target_heat = max(0.0, grid[y + 1][src_x] - decay)

            current_heat = grid[y][x]
            grid[y][x] = current_heat + (target_heat - current_heat) * rise_speed


def heat_to_color(heat_value, max_heat, colors):
    if heat_value < 1.0:
        return colors[0]  # Black background

    idx = int((heat_value / max_heat) * (len(colors) - 1))
    idx = max(0, min(len(colors) - 1, idx))
    return colors[idx]


def render_halfblock_frame(grid, max_heat, colors):
    """
    Packs 2 vertical rows of the heat grid into 1 row of terminal characters
    using the upper half-block '▀' (foreground = top pixel, background = bottom pixel).
    """
    lines = []
    height = len(grid)
    width = len(grid[0])

    for y in range(0, height - 1, 2):
        row_chars = []
        for x in range(width):
            top_color = heat_to_color(grid[y][x], max_heat, colors)
            bottom_color = heat_to_color(grid[y + 1][x], max_heat, colors)

            if top_color == 16 and bottom_color == 16:
                row_chars.append("\033[0m ")
            else:
                # 38;5 = foreground (top half of '▀'), 48;5 = background (bottom half)
                row_chars.append(f"\033[38;5;{top_color};48;5;{bottom_color}m▀")

        lines.append("".join(row_chars) + "\033[0m")

    return "\n".join(lines)


def run_simulation(width, height, fps=30):
    grid = create_fire_grid(width, height)
    update_fuel_bed(grid, width, MAX_HEAT)

    print("\033[2J\033[?25l", end="")  # Clear screen once and hide cursor
    try:
        while True:
            update_fuel_bed(grid, width, MAX_HEAT)
            spread_fire(grid, width, height, rise_speed=0.35)
            frame = render_halfblock_frame(grid, MAX_HEAT, FIRE_COLORS)
            print("\033[H" + frame, end="", flush=True)
            time.sleep(1 / fps)
    except KeyboardInterrupt:
        pass
    finally:
        print("\033[0m\033[?25h")  # Reset colors and restore cursor


if __name__ == "__main__":
    run_simulation(WIDTH, HEIGHT)