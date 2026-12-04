import math
import random
import time

WIDTH = 50
HEIGHT = 16
MAX_HEAT = 60

FIRE_COLORS = [
    16,   # 0: Black (empty space)
    160,  # 1: Clean crimson tips
    196,  # 2: Pure bright red
    202,  # 3: Vibrant red-orange
    208,  # 4: Warm orange
    214,  # 5: Golden orange
    220,  # 6: Warm yellow heart
    214,  # 7: Golden orange
    202,  # 8: Vivid red-orange
    196,  # 9: Clean bright red base
]


def create_fire_grid(width, height):
    return [[0.0 for _ in range(width)] for _ in range(height)]


def update_fuel_bed(grid, width, max_heat, tick):
    """
    Combines slow drifting waves with random hot spots so the fire's overall
    silhouette morphs organically between wide bursts and narrow peaks.
    """
    for x in range(width):
        # Two slow overlapping waves create shifting hot zones along the base
        wave1 = math.sin(x * 0.14 + tick * 0.03)
        wave2 = math.cos(x * 0.07 - tick * 0.02)
        wave_boost = (wave1 + wave2) * 0.5  # Ranges from -1.0 to +1.0

        # Target fuel level shifts over time for each column
        base_target = max_heat * (0.62 + 0.30 * wave_boost)

        current = grid[-1][x]
        if current == 0:
            grid[-1][x] = float(random.randint(int(max_heat * 0.4), max_heat))
        else:
            # Blend smoothly toward the shifting wave target plus tiny random flicker
            jitter = random.choice([-1.5, -0.5, 0.0, 0.0, 0.5, 1.5])
            new_val = current + (base_target - current) * 0.08 + jitter
            grid[-1][x] = max(max_heat * 0.25, min(float(max_heat), new_val))


def spread_fire(grid, width, height, tick, rise_speed=0.35):
    """Propagates heat upward with a slow, subtle wind drift that bends flame shapes."""
    # Gentle breeze that slowly leans left, centers, then leans right
    wind = math.sin(tick * 0.025)

    for y in range(height - 1):
        # Higher rows catch slightly more breeze than the base
        height_factor = (height - y) / height
        drift = wind * height_factor

        # Bias horizontal sampling slightly in the direction of the current breeze
        if drift > 0.35:
            offsets = [-1] + [0] * 12 + [1, 1]
        elif drift < -0.35:
            offsets = [-1, -1] + [0] * 12 + [1]
        else:
            offsets = [-1] + [0] * 16 + [1]

        for x in range(width):
            offset = random.choice(offsets)
            src_x = (x + offset) % width

            # Vary cooling slightly across columns so some tongues stretch taller
            decay = random.choice([1.8, 2.2, 2.8, 3.4])
            target_heat = max(0.0, grid[y + 1][src_x] - decay)

            current_heat = grid[y][x]
            grid[y][x] = current_heat + (target_heat - current_heat) * rise_speed


def heat_to_bg_block(heat_value, max_heat, colors):
    if heat_value < 1.0:
        return "\033[0m "

    idx = int((heat_value / max_heat) * (len(colors) - 1))
    idx = max(0, min(len(colors) - 1, idx))
    color_code = colors[idx]

    return f"\033[48;5;{color_code}m "


def render_frame(grid, max_heat, colors):
    lines = []
    for row in grid:
        line = "".join(heat_to_bg_block(cell, max_heat, colors) for cell in row)
        lines.append(line + "\033[0m")
    return "\n".join(lines)


def run_simulation(width, height, fps=30):
    grid = create_fire_grid(width, height)
    tick = 0
    update_fuel_bed(grid, width, MAX_HEAT, tick)

    print("\033[2J\033[?25l", end="")
    try:
        while True:
            tick += 1
            update_fuel_bed(grid, width, MAX_HEAT, tick)
            spread_fire(grid, width, height, tick, rise_speed=0.35)
            frame = render_frame(grid, MAX_HEAT, FIRE_COLORS)
            print("\033[H" + frame, end="", flush=True)
            time.sleep(1 / fps)
    except KeyboardInterrupt:
        pass
    finally:
        print("\033[0m\033[?25h")


if __name__ == "__main__":
    run_simulation(WIDTH, HEIGHT)