"""World creation screen with procedural terrain generation."""

import pygame
import random
import math
from settings import *


class WorldCreationScreen:
    def __init__(self, game):
        self.game = game
        self.time = 0.0

        # World options
        self.name = ""
        self.size_index = 0
        self.size_names = list(WORLD_SIZES.keys())
        self.seed = str(random.randint(100000, 999999))

        # UI
        self.active_field = 0  # 0=name, 1=size, 2=seed
        self.field_labels = ["World Name", "World Size", "Seed"]
        self.num_fields = len(self.field_labels)

        # Generation state
        self.generating = False
        self.gen_progress = 0.0
        self.gen_message = ""

        # Preview
        self.preview_surface = None
        self._generate_preview()

        # Fonts
        self.title_font = pygame.font.Font(None, 64)
        self.label_font = pygame.font.Font(None, 36)
        self.value_font = pygame.font.Font(None, 32)
        self.hint_font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 24)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if self.generating:
                    return

                if event.key == pygame.K_ESCAPE:
                    self.game.switch_screen("title")
                    return

                if event.key == pygame.K_UP and self.active_field > 0:
                    self.active_field -= 1
                elif event.key == pygame.K_DOWN and self.active_field < self.num_fields - 1:
                    self.active_field += 1

                if self.active_field == 0:
                    self._handle_name_input(event)
                elif self.active_field == 1:
                    if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                        d = 1 if event.key == pygame.K_RIGHT else -1
                        self.size_index = (self.size_index + d) % len(self.size_names)
                        self._generate_preview()
                elif self.active_field == 2:
                    self._handle_seed_input(event)

                if event.key == pygame.K_F1:
                    self.seed = str(random.randint(100000, 999999))
                    self._generate_preview()
                elif event.key == pygame.K_RETURN and self.active_field != 0:
                    self._start_generation()

    def _handle_name_input(self, event):
        if event.key == pygame.K_BACKSPACE:
            self.name = self.name[:-1]
        elif event.unicode and len(self.name) < 24 and event.unicode.isprintable():
            self.name += event.unicode

    def _handle_seed_input(self, event):
        if event.key == pygame.K_BACKSPACE:
            self.seed = self.seed[:-1]
        elif event.unicode and event.unicode.isdigit() and len(self.seed) < 10:
            self.seed += event.unicode
            self._generate_preview()

    def _generate_preview(self):
        """Generate a small preview of the world terrain."""
        preview_w = 400
        preview_h = 200
        self.preview_surface = pygame.Surface((preview_w, preview_h))

        seed = int(self.seed) if self.seed else 0
        rng = random.Random(seed)

        size_name = self.size_names[self.size_index]
        world_w, world_h = WORLD_SIZES[size_name]

        # Simple noise-based height map for preview
        scale_x = world_w / preview_w
        heights = []
        for x in range(preview_w):
            wx = x * scale_x
            h = 0
            h += math.sin(wx * 0.003 + seed * 0.1) * 30
            h += math.sin(wx * 0.008 + seed * 0.3) * 15
            h += math.sin(wx * 0.02 + seed * 0.7) * 8
            surface_y = preview_h * 0.35 + h * (preview_h / world_h * 5)
            heights.append(surface_y)

        # Draw sky gradient
        for y in range(preview_h):
            t = y / preview_h
            r = int(135 * (1 - t) + 25 * t)
            g = int(206 * (1 - t) + 25 * t)
            b = int(235 * (1 - t) + 80 * t)
            pygame.draw.line(self.preview_surface, (r, g, b), (0, y), (preview_w, y))

        # Draw terrain
        for x in range(preview_w):
            surface_y = int(heights[x])
            # Grass
            if surface_y < preview_h:
                pygame.draw.line(self.preview_surface, GREEN, (x, surface_y), (x, surface_y + 2))
            # Dirt
            dirt_end = min(surface_y + int(preview_h * 0.15), preview_h)
            if surface_y + 2 < preview_h:
                pygame.draw.line(self.preview_surface, DIRT_BROWN, (x, surface_y + 2), (x, dirt_end))
            # Stone
            if dirt_end < preview_h:
                pygame.draw.line(self.preview_surface, STONE_GRAY, (x, dirt_end), (x, preview_h))

            # Random ore spots
            if rng.random() < 0.02:
                ore_y = rng.randint(dirt_end, preview_h - 1) if dirt_end < preview_h - 1 else preview_h - 1
                ore_color = rng.choice([COPPER_ORANGE, IRON_GRAY, GOLD_YELLOW])
                self.preview_surface.set_at((x, ore_y), ore_color)

        # Trees
        for x in range(5, preview_w - 5, rng.randint(8, 20)):
            surface_y = int(heights[min(x, preview_w - 1)])
            trunk_h = rng.randint(8, 16)
            # Trunk
            pygame.draw.line(self.preview_surface, WOOD_BROWN, (x, surface_y - trunk_h), (x, surface_y), 2)
            # Canopy
            canopy_r = rng.randint(4, 8)
            pygame.draw.circle(self.preview_surface, LEAF_GREEN, (x, surface_y - trunk_h - canopy_r // 2), canopy_r)

    def _start_generation(self):
        if not self.name.strip():
            self.name = f"World {len(self.game.worlds) + 1}"

        self.generating = True
        self.gen_progress = 0.0
        self.gen_message = "Generating terrain..."

    def _generate_world(self):
        """Generate the full world data."""
        seed = int(self.seed) if self.seed else 0
        rng = random.Random(seed)
        size_name = self.size_names[self.size_index]
        world_w, world_h = WORLD_SIZES[size_name]

        # For playability, limit to a reasonable size
        actual_w = min(world_w, 800)
        actual_h = min(world_h, 400)

        tiles = [[TILE_AIR for _ in range(actual_w)] for _ in range(actual_h)]

        # Generate height map
        heights = []
        for x in range(actual_w):
            h = 0
            h += math.sin(x * 0.01 + seed * 0.1) * 20
            h += math.sin(x * 0.025 + seed * 0.3) * 10
            h += math.sin(x * 0.06 + seed * 0.7) * 5
            surface_y = int(actual_h * 0.3 + h)
            heights.append(max(5, min(actual_h - 20, surface_y)))

        self.gen_message = "Placing dirt and stone..."

        # Fill terrain
        for x in range(actual_w):
            surface_y = heights[x]
            dirt_depth = surface_y + rng.randint(8, 15)

            for y in range(actual_h):
                if y == surface_y:
                    tiles[y][x] = TILE_GRASS
                elif y > surface_y and y < dirt_depth:
                    tiles[y][x] = TILE_DIRT
                elif y >= dirt_depth and y < actual_h - 1:
                    tiles[y][x] = TILE_STONE
                elif y == actual_h - 1:
                    tiles[y][x] = TILE_BEDROCK

        self.gen_message = "Adding ores..."

        # Scatter ores
        for _ in range(actual_w * 3):
            ox = rng.randint(0, actual_w - 1)
            oy = rng.randint(int(actual_h * 0.4), actual_h - 2)
            if tiles[oy][ox] == TILE_STONE:
                ore = rng.choices(
                    [TILE_COPPER, TILE_IRON, TILE_GOLD],
                    weights=[50, 35, 15],
                )[0]
                # Ore vein
                vein_size = rng.randint(2, 6)
                for _ in range(vein_size):
                    vx = ox + rng.randint(-2, 2)
                    vy = oy + rng.randint(-2, 2)
                    if 0 <= vx < actual_w and 0 <= vy < actual_h - 1:
                        if tiles[vy][vx] == TILE_STONE:
                            tiles[vy][vx] = ore

        self.gen_message = "Growing trees..."

        # Place trees
        trees = []
        x = rng.randint(3, 8)
        while x < actual_w - 3:
            surface_y = heights[x]
            if tiles[surface_y][x] == TILE_GRASS:
                trunk_h = rng.randint(4, 8)
                # Trunk
                for ty in range(1, trunk_h + 1):
                    if surface_y - ty >= 0:
                        tiles[surface_y - ty][x] = TILE_WOOD
                # Canopy
                canopy_r = rng.randint(2, 4)
                top = surface_y - trunk_h
                for ly in range(-canopy_r, canopy_r + 1):
                    for lx in range(-canopy_r, canopy_r + 1):
                        if lx * lx + ly * ly <= canopy_r * canopy_r:
                            tx = x + lx
                            ty_pos = top + ly - 1
                            if 0 <= tx < actual_w and 0 <= ty_pos < actual_h:
                                if tiles[ty_pos][tx] == TILE_AIR:
                                    tiles[ty_pos][tx] = TILE_LEAVES
                trees.append(x)
            x += rng.randint(5, 15)

        self.gen_message = "Carving caves..."

        # Simple cave generation
        for _ in range(actual_w // 4):
            cx = rng.randint(10, actual_w - 10)
            cy = rng.randint(int(actual_h * 0.45), actual_h - 10)
            cave_len = rng.randint(10, 40)
            dx, dy = rng.choice([(1, 0), (0, 1), (1, 1), (-1, 1)])
            for _ in range(cave_len):
                r = rng.randint(1, 3)
                for oy in range(-r, r + 1):
                    for ox in range(-r, r + 1):
                        if ox * ox + oy * oy <= r * r:
                            tx = cx + ox
                            ty = cy + oy
                            if 0 <= tx < actual_w and 0 <= ty < actual_h - 1:
                                if tiles[ty][tx] not in (TILE_AIR, TILE_BEDROCK):
                                    tiles[ty][tx] = TILE_AIR
                cx += dx + rng.randint(-1, 1)
                cy += dy + rng.randint(-1, 1)
                cx = max(2, min(actual_w - 2, cx))
                cy = max(2, min(actual_h - 2, cy))

        # Find spawn point
        spawn_x = actual_w // 2
        spawn_y = 0
        for y in range(actual_h):
            if tiles[y][spawn_x] != TILE_AIR:
                spawn_y = y - 2
                break

        return {
            "name": self.name.strip(),
            "seed": seed,
            "size": size_name,
            "width": actual_w,
            "height": actual_h,
            "tiles": tiles,
            "spawn": (spawn_x, spawn_y),
            "heights": heights,
        }

    def update(self, dt):
        self.time += dt
        if self.generating:
            self.gen_progress += dt * 0.8
            if self.gen_progress >= 1.0:
                world = self._generate_world()
                self.game.worlds.append(world)
                self.game.selected_world = world
                self.generating = False
                self.game.switch_screen("title")

    def draw(self, screen):
        screen.fill(MENU_BG)

        # Title
        title = self.title_font.render("Create World", True, MENU_ACCENT)
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 50)))

        if self.generating:
            self._draw_generation(screen)
            return

        # Left panel - options
        panel_x = 80
        panel_y = 130

        for i, label in enumerate(self.field_labels):
            y = panel_y + i * 100
            is_active = i == self.active_field

            color = MENU_ACCENT if is_active else LIGHT_GRAY
            label_surf = self.label_font.render(label, True, color)
            screen.blit(label_surf, (panel_x, y))

            value_y = y + 40
            if i == 0:
                # Name input
                box = pygame.Rect(panel_x, value_y, 350, 36)
                border_color = MENU_ACCENT if is_active else GRAY
                pygame.draw.rect(screen, (20, 20, 40), box)
                pygame.draw.rect(screen, border_color, box, 2)
                display = self.name
                if is_active and int(self.time * 2) % 2:
                    display += "|"
                screen.blit(self.value_font.render(display, True, WHITE), (panel_x + 8, value_y + 6))
            elif i == 1:
                # Size selector
                size_name = self.size_names[self.size_index]
                w, h = WORLD_SIZES[size_name]
                text = f"{size_name} ({w} x {h})"
                if is_active:
                    screen.blit(self.value_font.render("<", True, MENU_ACCENT), (panel_x, value_y))
                screen.blit(self.value_font.render(text, True, WHITE), (panel_x + 30, value_y))
                if is_active:
                    tw = self.value_font.size(text)[0]
                    screen.blit(self.value_font.render(">", True, MENU_ACCENT), (panel_x + 45 + tw, value_y))
            elif i == 2:
                # Seed input
                box = pygame.Rect(panel_x, value_y, 200, 36)
                border_color = MENU_ACCENT if is_active else GRAY
                pygame.draw.rect(screen, (20, 20, 40), box)
                pygame.draw.rect(screen, border_color, box, 2)
                display = self.seed
                if is_active and int(self.time * 2) % 2:
                    display += "|"
                screen.blit(self.value_font.render(display, True, WHITE), (panel_x + 8, value_y + 6))

        # Right panel - preview
        preview_x = SCREEN_WIDTH - 480
        preview_y = 180
        box = pygame.Rect(preview_x - 20, preview_y - 40, 440, 300)
        pygame.draw.rect(screen, (20, 20, 50), box, border_radius=10)
        pygame.draw.rect(screen, MENU_ACCENT, box, 2, border_radius=10)

        label = self.label_font.render("World Preview", True, MENU_ACCENT)
        screen.blit(label, label.get_rect(center=(preview_x + 200, preview_y - 15)))

        if self.preview_surface:
            screen.blit(self.preview_surface, (preview_x, preview_y + 20))

        # Size description
        size_name = self.size_names[self.size_index]
        descriptions = {
            "Small": "A cozy world, perfect for starting out.",
            "Medium": "A balanced world with plenty to explore.",
            "Large": "A vast world for extended adventures.",
        }
        desc = self.small_font.render(descriptions[size_name], True, LIGHT_GRAY)
        screen.blit(desc, desc.get_rect(center=(preview_x + 200, preview_y + 240)))

        # Hints
        hints = [
            "UP/DOWN: Navigate  |  LEFT/RIGHT: Change size  |  F1: Random seed",
            "ENTER: Generate World  |  ESC: Back",
        ]
        for i, hint in enumerate(hints):
            h = self.hint_font.render(hint, True, (120, 120, 160))
            screen.blit(h, h.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60 + i * 25)))

    def _draw_generation(self, screen):
        # Progress bar
        bar_w = 500
        bar_h = 40
        bar_x = (SCREEN_WIDTH - bar_w) // 2
        bar_y = SCREEN_HEIGHT // 2 - 20

        # Message
        msg = self.title_font.render(self.gen_message, True, MENU_ACCENT)
        screen.blit(msg, msg.get_rect(center=(SCREEN_WIDTH // 2, bar_y - 60)))

        # Bar background
        pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_w, bar_h), border_radius=8)
        # Bar fill
        fill_w = int(bar_w * min(self.gen_progress, 1.0))
        if fill_w > 0:
            pygame.draw.rect(screen, MENU_ACCENT, (bar_x, bar_y, fill_w, bar_h), border_radius=8)
        # Bar border
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 2, border_radius=8)

        # Percentage
        pct = self.value_font.render(f"{int(self.gen_progress * 100)}%", True, WHITE)
        screen.blit(pct, pct.get_rect(center=(SCREEN_WIDTH // 2, bar_y + bar_h + 30)))
