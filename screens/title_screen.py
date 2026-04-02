"""Title screen with animated background and menu."""

import pygame
import math
import random
from settings import *


class Star:
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT // 2)
        self.size = random.uniform(1, 3)
        self.twinkle_speed = random.uniform(1, 4)
        self.twinkle_offset = random.uniform(0, math.pi * 2)


class TitleScreen:
    def __init__(self, game):
        self.game = game
        self.time = 0.0

        # Stars for background
        self.stars = [Star() for _ in range(100)]

        # Menu options
        self.menu_items = [
            "Single Player",
            "Create Character",
            "Create World",
            "Exit",
        ]
        self.selected_index = 0

        # Fonts
        self.title_font = pygame.font.Font(None, 96)
        self.subtitle_font = pygame.font.Font(None, 36)
        self.menu_font = pygame.font.Font(None, 48)

        # Character/world selection for single player
        self.show_selection = False
        self.selection_mode = None  # "character" or "world"
        self.selection_index = 0

        # Background mountains (procedural)
        self.mountains = self._generate_mountains()

    def _generate_mountains(self):
        layers = []
        for i in range(3):
            points = [(0, SCREEN_HEIGHT)]
            height_base = SCREEN_HEIGHT - 150 - i * 80
            x = 0
            while x <= SCREEN_WIDTH:
                y = height_base + math.sin(x * 0.005 + i * 2) * 60 + math.sin(x * 0.013 + i) * 30
                points.append((x, y))
                x += 4
            points.append((SCREEN_WIDTH, SCREEN_HEIGHT))
            shade = 20 + i * 15
            color = (shade, shade + 5, shade + 20)
            layers.append((color, points))
        return layers

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if self.show_selection:
                    self._handle_selection_events(event)
                else:
                    self._handle_menu_events(event)

    def _handle_menu_events(self, event):
        if event.key == pygame.K_UP:
            self.selected_index = (self.selected_index - 1) % len(self.menu_items)
        elif event.key == pygame.K_DOWN:
            self.selected_index = (self.selected_index + 1) % len(self.menu_items)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self._select_menu_item()

    def _handle_selection_events(self, event):
        if event.key == pygame.K_ESCAPE:
            self.show_selection = False
            return

        items = (
            self.game.characters
            if self.selection_mode == "character"
            else self.game.worlds
        )
        if not items:
            self.show_selection = False
            return

        if event.key == pygame.K_UP:
            self.selection_index = (self.selection_index - 1) % len(items)
        elif event.key == pygame.K_DOWN:
            self.selection_index = (self.selection_index + 1) % len(items)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.selection_mode == "character":
                self.game.selected_character = items[self.selection_index]
                self.selection_mode = "world"
                self.selection_index = 0
                if not self.game.worlds:
                    self.show_selection = False
            else:
                self.game.selected_world = items[self.selection_index]
                self.show_selection = False
                self.game.switch_screen("play")

    def _select_menu_item(self):
        item = self.menu_items[self.selected_index]
        if item == "Single Player":
            if not self.game.characters:
                self.game.switch_screen("character_creation")
            elif not self.game.worlds:
                self.game.selected_character = self.game.characters[0]
                self.game.switch_screen("world_creation")
            else:
                self.show_selection = True
                self.selection_mode = "character"
                self.selection_index = 0
        elif item == "Create Character":
            self.game.switch_screen("character_creation")
        elif item == "Create World":
            self.game.switch_screen("world_creation")
        elif item == "Exit":
            self.game.running = False

    def update(self, dt):
        self.time += dt

    def draw(self, screen):
        # Sky gradient
        for y in range(SCREEN_HEIGHT):
            t = y / SCREEN_HEIGHT
            r = int(10 * (1 - t) + 30 * t)
            g = int(10 * (1 - t) + 30 * t)
            b = int(40 * (1 - t) + 60 * t)
            pygame.draw.line(screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        # Stars
        for star in self.stars:
            alpha = (math.sin(self.time * star.twinkle_speed + star.twinkle_offset) + 1) / 2
            brightness = int(100 + 155 * alpha)
            color = (brightness, brightness, brightness)
            pygame.draw.circle(screen, color, (int(star.x), int(star.y)), int(star.size))

        # Moon
        moon_x = SCREEN_WIDTH - 200
        moon_y = 100
        pygame.draw.circle(screen, (240, 240, 220), (moon_x, moon_y), 50)
        pygame.draw.circle(screen, (10, 10, 40), (moon_x + 15, moon_y - 10), 45)

        # Mountains
        for color, points in self.mountains:
            pygame.draw.polygon(screen, color, points)

        # Ground
        pygame.draw.rect(
            screen, (30, 60, 30),
            (0, SCREEN_HEIGHT - 100, SCREEN_WIDTH, 100)
        )
        # Grass line
        pygame.draw.rect(
            screen, (40, 120, 40),
            (0, SCREEN_HEIGHT - 100, SCREEN_WIDTH, 6)
        )

        # Title with glow effect
        glow_offset = math.sin(self.time * 2) * 3
        title_text = "TerrariaType"

        # Shadow
        shadow = self.title_font.render(title_text, True, (0, 0, 0))
        shadow_rect = shadow.get_rect(center=(SCREEN_WIDTH // 2 + 3, 140 + 3))
        screen.blit(shadow, shadow_rect)

        # Main title with color cycling
        hue_shift = (self.time * 30) % 360
        r = int(128 + 127 * math.sin(math.radians(hue_shift)))
        g = int(128 + 127 * math.sin(math.radians(hue_shift + 120)))
        b = int(128 + 127 * math.sin(math.radians(hue_shift + 240)))
        title = self.title_font.render(title_text, True, (r, g, b))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 140 + glow_offset))
        screen.blit(title, title_rect)

        # Subtitle
        subtitle = self.subtitle_font.render(
            "A 2D Sandbox Adventure", True, (180, 180, 200)
        )
        sub_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 200))
        screen.blit(subtitle, sub_rect)

        if self.show_selection:
            self._draw_selection(screen)
        else:
            self._draw_menu(screen)

    def _draw_menu(self, screen):
        menu_y_start = 320
        for i, item in enumerate(self.menu_items):
            y = menu_y_start + i * 70
            selected = i == self.selected_index

            # Background box
            box_width = 400
            box_x = (SCREEN_WIDTH - box_width) // 2
            box_rect = pygame.Rect(box_x, y - 5, box_width, 55)

            if selected:
                pygame.draw.rect(screen, MENU_HIGHLIGHT, box_rect, border_radius=8)
                pygame.draw.rect(screen, MENU_ACCENT, box_rect, 2, border_radius=8)
                color = MENU_ACCENT
            else:
                pygame.draw.rect(screen, (*MENU_BG, 150), box_rect, border_radius=8)
                color = MENU_TEXT

            text = self.menu_font.render(item, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y + 22))
            screen.blit(text, text_rect)

        # Navigation hint
        hint_font = pygame.font.Font(None, 28)
        hint = hint_font.render(
            "Use UP/DOWN arrows and ENTER to select", True, (120, 120, 160)
        )
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40))
        screen.blit(hint, hint_rect)

    def _draw_selection(self, screen):
        # Overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        label = "Select Character" if self.selection_mode == "character" else "Select World"
        title = self.menu_font.render(label, True, MENU_ACCENT)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 200))
        screen.blit(title, title_rect)

        items = (
            self.game.characters
            if self.selection_mode == "character"
            else self.game.worlds
        )

        if not items:
            no_items = self.subtitle_font.render(
                "No items found. Create one first!", True, WHITE
            )
            screen.blit(
                no_items,
                no_items.get_rect(center=(SCREEN_WIDTH // 2, 350)),
            )
            return

        for i, item in enumerate(items):
            y = 280 + i * 60
            selected = i == self.selection_index
            name = item.get("name", "Unknown")
            color = MENU_ACCENT if selected else WHITE

            if selected:
                box = pygame.Rect(
                    SCREEN_WIDTH // 2 - 200, y - 5, 400, 50
                )
                pygame.draw.rect(screen, MENU_HIGHLIGHT, box, border_radius=6)
                pygame.draw.rect(screen, MENU_ACCENT, box, 2, border_radius=6)

            text = self.subtitle_font.render(name, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y + 18))
            screen.blit(text, text_rect)

        hint_font = pygame.font.Font(None, 28)
        hint = hint_font.render("ESC to go back", True, (120, 120, 160))
        screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40)))
