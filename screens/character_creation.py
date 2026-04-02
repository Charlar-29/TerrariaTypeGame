"""Character creation screen with live preview."""

import pygame
from settings import *


class CharacterCreationScreen:
    def __init__(self, game):
        self.game = game
        self.time = 0.0

        # Character properties
        self.name = ""
        self.hair_style_index = 0
        self.hair_color_index = 0
        self.skin_color_index = 0
        self.shirt_color_index = 0
        self.pants_color_index = 2

        # UI state
        self.active_field = 0  # 0=name, 1=hair style, 2=hair color, 3=skin, 4=shirt, 5=pants
        self.field_labels = [
            "Name",
            "Hair Style",
            "Hair Color",
            "Skin Color",
            "Shirt Color",
            "Pants Color",
        ]
        self.num_fields = len(self.field_labels)
        self.name_active = False

        # Fonts
        self.title_font = pygame.font.Font(None, 64)
        self.label_font = pygame.font.Font(None, 36)
        self.value_font = pygame.font.Font(None, 32)
        self.hint_font = pygame.font.Font(None, 28)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.game.switch_screen("title")
                    return

                if self.active_field == 0:
                    self._handle_name_input(event)
                else:
                    self._handle_option_input(event)

                if event.key == pygame.K_UP and self.active_field > 0:
                    self.active_field -= 1
                elif event.key == pygame.K_DOWN and self.active_field < self.num_fields - 1:
                    self.active_field += 1
                elif event.key == pygame.K_F1:
                    self._randomize()
                elif event.key == pygame.K_RETURN and self.active_field != 0:
                    self._create_character()

    def _handle_name_input(self, event):
        if event.key == pygame.K_BACKSPACE:
            self.name = self.name[:-1]
        elif event.key == pygame.K_TAB or event.key == pygame.K_DOWN:
            pass  # handled by main handler
        elif event.unicode and len(self.name) < 20 and event.unicode.isprintable():
            self.name += event.unicode

    def _handle_option_input(self, event):
        if event.key == pygame.K_LEFT:
            self._change_option(-1)
        elif event.key == pygame.K_RIGHT:
            self._change_option(1)

    def _change_option(self, direction):
        if self.active_field == 1:
            self.hair_style_index = (self.hair_style_index + direction) % len(HAIR_STYLES)
        elif self.active_field == 2:
            self.hair_color_index = (self.hair_color_index + direction) % len(HAIR_COLORS)
        elif self.active_field == 3:
            self.skin_color_index = (self.skin_color_index + direction) % len(SKIN_COLORS)
        elif self.active_field == 4:
            self.shirt_color_index = (self.shirt_color_index + direction) % len(CLOTHING_COLORS)
        elif self.active_field == 5:
            self.pants_color_index = (self.pants_color_index + direction) % len(CLOTHING_COLORS)

    def _randomize(self):
        import random
        self.hair_style_index = random.randint(0, len(HAIR_STYLES) - 1)
        self.hair_color_index = random.randint(0, len(HAIR_COLORS) - 1)
        self.skin_color_index = random.randint(0, len(SKIN_COLORS) - 1)
        self.shirt_color_index = random.randint(0, len(CLOTHING_COLORS) - 1)
        self.pants_color_index = random.randint(0, len(CLOTHING_COLORS) - 1)
        if not self.name:
            names = ["Alex", "Steve", "Luna", "Ember", "Oak", "Pixel", "Nova", "Sage"]
            self.name = random.choice(names)

    def _create_character(self):
        if not self.name.strip():
            self.name = "Player"
        character = {
            "name": self.name.strip(),
            "hair_style": HAIR_STYLES[self.hair_style_index],
            "hair_color": HAIR_COLORS[self.hair_color_index],
            "skin_color": SKIN_COLORS[self.skin_color_index],
            "shirt_color": CLOTHING_COLORS[self.shirt_color_index],
            "pants_color": CLOTHING_COLORS[self.pants_color_index],
        }
        self.game.characters.append(character)
        self.game.selected_character = character
        self.game.switch_screen("title")

    def update(self, dt):
        self.time += dt

    def draw(self, screen):
        screen.fill(MENU_BG)

        # Title
        title = self.title_font.render("Create Character", True, MENU_ACCENT)
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 50)))

        # Left panel - options
        panel_x = 80
        panel_y = 120

        for i, label in enumerate(self.field_labels):
            y = panel_y + i * 80
            is_active = i == self.active_field

            # Label
            color = MENU_ACCENT if is_active else LIGHT_GRAY
            label_surf = self.label_font.render(label, True, color)
            screen.blit(label_surf, (panel_x, y))

            # Value
            value_y = y + 35
            if i == 0:
                # Name input field
                box = pygame.Rect(panel_x, value_y, 350, 32)
                border_color = MENU_ACCENT if is_active else GRAY
                pygame.draw.rect(screen, (20, 20, 40), box)
                pygame.draw.rect(screen, border_color, box, 2)
                display_name = self.name
                if is_active and int(self.time * 2) % 2:
                    display_name += "|"
                name_surf = self.value_font.render(display_name, True, WHITE)
                screen.blit(name_surf, (panel_x + 8, value_y + 5))
            else:
                # Option selector with arrows
                value_text, swatch_color = self._get_option_display(i)

                if is_active:
                    # Left arrow
                    arrow_l = self.value_font.render("<", True, MENU_ACCENT)
                    screen.blit(arrow_l, (panel_x, value_y))

                value_surf = self.value_font.render(value_text, True, WHITE)
                screen.blit(value_surf, (panel_x + 30, value_y))

                if is_active:
                    # Right arrow
                    arrow_r = self.value_font.render(">", True, MENU_ACCENT)
                    screen.blit(arrow_r, (panel_x + 30 + value_surf.get_width() + 15, value_y))

                # Color swatch
                if swatch_color:
                    swatch_rect = pygame.Rect(panel_x + 250, value_y + 2, 28, 24)
                    pygame.draw.rect(screen, swatch_color, swatch_rect, border_radius=4)
                    pygame.draw.rect(screen, WHITE, swatch_rect, 1, border_radius=4)

        # Right panel - character preview
        preview_x = SCREEN_WIDTH - 400
        preview_y = 140
        self._draw_character_preview(screen, preview_x, preview_y)

        # Bottom hints
        hints = [
            "UP/DOWN: Navigate fields  |  LEFT/RIGHT: Change option",
            "F1: Randomize  |  ENTER: Create  |  ESC: Back",
        ]
        for i, hint in enumerate(hints):
            h = self.hint_font.render(hint, True, (120, 120, 160))
            screen.blit(h, h.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60 + i * 25)))

    def _get_option_display(self, field_index):
        if field_index == 1:
            return HAIR_STYLES[self.hair_style_index].capitalize(), None
        elif field_index == 2:
            return f"Color {self.hair_color_index + 1}", HAIR_COLORS[self.hair_color_index]
        elif field_index == 3:
            return f"Tone {self.skin_color_index + 1}", SKIN_COLORS[self.skin_color_index]
        elif field_index == 4:
            return f"Color {self.shirt_color_index + 1}", CLOTHING_COLORS[self.shirt_color_index]
        elif field_index == 5:
            return f"Color {self.pants_color_index + 1}", CLOTHING_COLORS[self.pants_color_index]
        return "", None

    def _draw_character_preview(self, screen, cx, cy):
        # Preview box
        box = pygame.Rect(cx - 20, cy - 20, 320, 460)
        pygame.draw.rect(screen, (20, 20, 50), box, border_radius=10)
        pygame.draw.rect(screen, MENU_ACCENT, box, 2, border_radius=10)

        label = self.label_font.render("Preview", True, MENU_ACCENT)
        screen.blit(label, label.get_rect(center=(cx + 140, cy)))

        # Draw character (scaled up for preview)
        scale = 6
        char_cx = cx + 140
        char_cy = cy + 230

        skin = SKIN_COLORS[self.skin_color_index]
        hair_color = HAIR_COLORS[self.hair_color_index]
        shirt = CLOTHING_COLORS[self.shirt_color_index]
        pants = CLOTHING_COLORS[self.pants_color_index]

        # Legs
        leg_w = 5 * scale
        leg_h = 12 * scale
        leg_y = char_cy + 10 * scale
        pygame.draw.rect(screen, pants, (char_cx - 5 * scale, leg_y, leg_w, leg_h))
        pygame.draw.rect(screen, pants, (char_cx, leg_y, leg_w, leg_h))
        # Shoes
        shoe_color = tuple(max(0, c - 40) for c in pants)
        pygame.draw.rect(screen, shoe_color, (char_cx - 5 * scale, leg_y + leg_h - 3 * scale, leg_w, 3 * scale))
        pygame.draw.rect(screen, shoe_color, (char_cx, leg_y + leg_h - 3 * scale, leg_w, 3 * scale))

        # Body / shirt
        body_w = 10 * scale
        body_h = 10 * scale
        body_y = char_cy
        pygame.draw.rect(screen, shirt, (char_cx - 5 * scale, body_y, body_w, body_h))
        # Shirt detail
        detail_color = tuple(max(0, c - 30) for c in shirt)
        pygame.draw.line(screen, detail_color, (char_cx, body_y + 2 * scale), (char_cx, body_y + body_h), 2)

        # Arms
        arm_w = 3 * scale
        arm_h = 12 * scale
        pygame.draw.rect(screen, skin, (char_cx - 5 * scale - arm_w, body_y + scale, arm_w, arm_h))
        pygame.draw.rect(screen, skin, (char_cx + 5 * scale, body_y + scale, arm_w, arm_h))
        # Sleeves
        pygame.draw.rect(screen, shirt, (char_cx - 5 * scale - arm_w, body_y + scale, arm_w, 4 * scale))
        pygame.draw.rect(screen, shirt, (char_cx + 5 * scale, body_y + scale, arm_w, 4 * scale))

        # Head
        head_size = 10 * scale
        head_x = char_cx - head_size // 2
        head_y = body_y - head_size + scale
        pygame.draw.rect(screen, skin, (head_x, head_y, head_size, head_size))

        # Eyes
        eye_y = head_y + 4 * scale
        eye_size = max(2, int(1.5 * scale))
        pygame.draw.rect(screen, WHITE, (head_x + 2 * scale, eye_y, eye_size + 2, eye_size))
        pygame.draw.rect(screen, WHITE, (head_x + 6 * scale, eye_y, eye_size + 2, eye_size))
        # Pupils
        pupil_size = max(1, scale)
        pygame.draw.rect(screen, (40, 40, 80), (head_x + 2 * scale + 2, eye_y, pupil_size, eye_size))
        pygame.draw.rect(screen, (40, 40, 80), (head_x + 6 * scale + 2, eye_y, pupil_size, eye_size))

        # Hair
        self._draw_hair(screen, head_x, head_y, head_size, hair_color, scale)

        # Name below preview
        if self.name:
            name_surf = self.label_font.render(self.name, True, WHITE)
            screen.blit(name_surf, name_surf.get_rect(center=(char_cx, char_cy + 28 * scale)))

    def _draw_hair(self, screen, head_x, head_y, head_size, color, scale):
        style = HAIR_STYLES[self.hair_style_index]
        if style == "bald":
            return

        hair_top = head_y - 2 * scale
        hair_w = head_size + 2 * scale
        hair_x = head_x - scale

        if style == "short":
            pygame.draw.rect(screen, color, (hair_x, hair_top, hair_w, 5 * scale))
            # Side fringe
            pygame.draw.rect(screen, color, (hair_x, hair_top, 3 * scale, 7 * scale))
        elif style == "medium":
            pygame.draw.rect(screen, color, (hair_x, hair_top, hair_w, 5 * scale))
            pygame.draw.rect(screen, color, (hair_x, hair_top, 3 * scale, 10 * scale))
            pygame.draw.rect(screen, color, (hair_x + hair_w - 3 * scale, hair_top, 3 * scale, 10 * scale))
        elif style == "long":
            pygame.draw.rect(screen, color, (hair_x, hair_top, hair_w, 5 * scale))
            pygame.draw.rect(screen, color, (hair_x, hair_top, 3 * scale, head_size + 8 * scale))
            pygame.draw.rect(screen, color, (hair_x + hair_w - 3 * scale, hair_top, 3 * scale, head_size + 8 * scale))
        elif style == "spiky":
            for i in range(5):
                spike_x = hair_x + i * (hair_w // 5)
                spike_w = hair_w // 5
                spike_h = 7 * scale if i % 2 == 0 else 5 * scale
                pygame.draw.rect(screen, color, (spike_x, hair_top - spike_h + 5 * scale, spike_w, spike_h))
            pygame.draw.rect(screen, color, (hair_x, hair_top, hair_w, 4 * scale))
        elif style == "mohawk":
            mohawk_w = 4 * scale
            mohawk_x = head_x + head_size // 2 - mohawk_w // 2
            pygame.draw.rect(screen, color, (mohawk_x, hair_top - 4 * scale, mohawk_w, 8 * scale))
            pygame.draw.rect(screen, color, (hair_x, hair_top + 2 * scale, hair_w, 3 * scale))
