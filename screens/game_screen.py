"""Main game screen with world rendering, player, and interaction."""

import pygame
import math
from settings import *


class Player:
    def __init__(self, x, y, character_data):
        self.x = float(x * SCALED_TILE)
        self.y = float(y * SCALED_TILE)
        self.vx = 0.0
        self.vy = 0.0
        self.width = PLAYER_WIDTH * 2
        self.height = PLAYER_HEIGHT * 2
        self.on_ground = False
        self.facing_right = True
        self.walk_time = 0.0
        self.character = character_data

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    def update(self, dt, world_tiles, world_w, world_h):
        keys = pygame.key.get_pressed()

        # Horizontal movement
        self.vx = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.vx = -PLAYER_SPEED
            self.facing_right = False
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.vx = PLAYER_SPEED
            self.facing_right = True

        # Jump
        if (keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE]) and self.on_ground:
            self.vy = -PLAYER_JUMP_SPEED
            self.on_ground = False

        # Gravity
        self.vy += GRAVITY * dt
        if self.vy > MAX_FALL_SPEED:
            self.vy = MAX_FALL_SPEED

        # Walking animation
        if abs(self.vx) > 0:
            self.walk_time += dt * 8
        else:
            self.walk_time = 0

        # Move horizontally
        self.x += self.vx * dt
        self._resolve_collisions_x(world_tiles, world_w, world_h)

        # Move vertically
        self.y += self.vy * dt
        self.on_ground = False
        self._resolve_collisions_y(world_tiles, world_w, world_h)

        # World bounds
        max_x = world_w * SCALED_TILE - self.width
        self.x = max(0, min(self.x, max_x))
        max_y = world_h * SCALED_TILE - self.height
        if self.y > max_y:
            self.y = max_y
            self.vy = 0
            self.on_ground = True

    def _get_tile_collisions(self, rect, world_tiles, world_w, world_h):
        """Get all solid tiles that overlap with the given rect."""
        collisions = []
        left = max(0, int(rect.left / SCALED_TILE))
        right = min(world_w - 1, int(rect.right / SCALED_TILE))
        top = max(0, int(rect.top / SCALED_TILE))
        bottom = min(world_h - 1, int(rect.bottom / SCALED_TILE))

        for ty in range(top, bottom + 1):
            for tx in range(left, right + 1):
                if world_tiles[ty][tx] != TILE_AIR and world_tiles[ty][tx] != TILE_WATER:
                    tile_rect = pygame.Rect(
                        tx * SCALED_TILE, ty * SCALED_TILE, SCALED_TILE, SCALED_TILE
                    )
                    if rect.colliderect(tile_rect):
                        collisions.append(tile_rect)
        return collisions

    def _resolve_collisions_x(self, world_tiles, world_w, world_h):
        rect = self.rect
        collisions = self._get_tile_collisions(rect, world_tiles, world_w, world_h)
        for tile_rect in collisions:
            if self.vx > 0:
                self.x = tile_rect.left - self.width
            elif self.vx < 0:
                self.x = tile_rect.right

    def _resolve_collisions_y(self, world_tiles, world_w, world_h):
        rect = self.rect
        collisions = self._get_tile_collisions(rect, world_tiles, world_w, world_h)
        for tile_rect in collisions:
            if self.vy > 0:
                self.y = tile_rect.top - self.height
                self.vy = 0
                self.on_ground = True
            elif self.vy < 0:
                self.y = tile_rect.bottom
                self.vy = 0

    def draw(self, screen, camera_x, camera_y):
        sx = int(self.x - camera_x)
        sy = int(self.y - camera_y)

        skin = self.character["skin_color"]
        hair_color = self.character["hair_color"]
        shirt = self.character["shirt_color"]
        pants = self.character["pants_color"]

        scale = 2
        # Walking bob
        bob = int(math.sin(self.walk_time) * 2) if abs(self.vx) > 0 else 0

        # Body proportions
        body_w = self.width
        body_h = 20 * scale
        head_size = 14 * scale
        leg_h = 16 * scale
        leg_w = self.width // 2

        body_y = sy + head_size - 4
        leg_y = body_y + body_h

        # Legs with walking animation
        leg_offset = int(math.sin(self.walk_time) * 4) if abs(self.vx) > 0 else 0
        pygame.draw.rect(screen, pants, (sx, leg_y + bob - leg_offset, leg_w, leg_h))
        pygame.draw.rect(screen, pants, (sx + leg_w, leg_y + bob + leg_offset, leg_w, leg_h))

        # Shoes
        shoe_color = tuple(max(0, c - 50) for c in pants)
        shoe_h = 4 * scale
        pygame.draw.rect(screen, shoe_color, (sx, leg_y + leg_h - shoe_h + bob - leg_offset, leg_w, shoe_h))
        pygame.draw.rect(screen, shoe_color, (sx + leg_w, leg_y + leg_h - shoe_h + bob + leg_offset, leg_w, shoe_h))

        # Body / shirt
        pygame.draw.rect(screen, shirt, (sx, body_y + bob, body_w, body_h))

        # Arms
        arm_w = 6 * scale
        arm_h = 18 * scale
        arm_swing = int(math.sin(self.walk_time) * 6) if abs(self.vx) > 0 else 0
        # Left arm
        pygame.draw.rect(screen, skin, (sx - arm_w + 2, body_y + 4 + bob - arm_swing, arm_w, arm_h))
        pygame.draw.rect(screen, shirt, (sx - arm_w + 2, body_y + 4 + bob - arm_swing, arm_w, 8 * scale))
        # Right arm
        pygame.draw.rect(screen, skin, (sx + body_w - 2, body_y + 4 + bob + arm_swing, arm_w, arm_h))
        pygame.draw.rect(screen, shirt, (sx + body_w - 2, body_y + 4 + bob + arm_swing, arm_w, 8 * scale))

        # Head
        head_x = sx + (body_w - head_size) // 2
        head_y = sy + bob
        pygame.draw.rect(screen, skin, (head_x, head_y, head_size, head_size))

        # Eyes
        eye_y = head_y + 5 * scale
        eye_w = 3 * scale
        eye_h = 3 * scale
        if self.facing_right:
            pygame.draw.rect(screen, WHITE, (head_x + 4 * scale, eye_y, eye_w, eye_h))
            pygame.draw.rect(screen, WHITE, (head_x + 9 * scale, eye_y, eye_w, eye_h))
            pygame.draw.rect(screen, (30, 30, 60), (head_x + 5 * scale, eye_y, 2 * scale, eye_h))
            pygame.draw.rect(screen, (30, 30, 60), (head_x + 10 * scale, eye_y, 2 * scale, eye_h))
        else:
            pygame.draw.rect(screen, WHITE, (head_x + 2 * scale, eye_y, eye_w, eye_h))
            pygame.draw.rect(screen, WHITE, (head_x + 7 * scale, eye_y, eye_w, eye_h))
            pygame.draw.rect(screen, (30, 30, 60), (head_x + 2 * scale, eye_y, 2 * scale, eye_h))
            pygame.draw.rect(screen, (30, 30, 60), (head_x + 7 * scale, eye_y, 2 * scale, eye_h))

        # Hair (simplified for gameplay)
        hair_style = self.character["hair_style"]
        self._draw_hair(screen, head_x, head_y, head_size, hair_color, hair_style, scale)

    def _draw_hair(self, screen, head_x, head_y, head_size, color, style, scale):
        if style == "bald":
            return
        top = head_y - scale
        w = head_size + 2 * scale
        x = head_x - scale
        if style == "short":
            pygame.draw.rect(screen, color, (x, top, w, 4 * scale))
        elif style == "medium":
            pygame.draw.rect(screen, color, (x, top, w, 4 * scale))
            pygame.draw.rect(screen, color, (x, top, 3 * scale, 8 * scale))
            pygame.draw.rect(screen, color, (x + w - 3 * scale, top, 3 * scale, 8 * scale))
        elif style == "long":
            pygame.draw.rect(screen, color, (x, top, w, 4 * scale))
            pygame.draw.rect(screen, color, (x, top, 3 * scale, head_size + 6 * scale))
            pygame.draw.rect(screen, color, (x + w - 3 * scale, top, 3 * scale, head_size + 6 * scale))
        elif style == "spiky":
            for i in range(4):
                sx = x + i * (w // 4)
                sh = 6 * scale if i % 2 == 0 else 4 * scale
                pygame.draw.rect(screen, color, (sx, top - sh + 4 * scale, w // 4, sh))
            pygame.draw.rect(screen, color, (x, top, w, 3 * scale))
        elif style == "mohawk":
            mw = 4 * scale
            mx = head_x + head_size // 2 - mw // 2
            pygame.draw.rect(screen, color, (mx, top - 4 * scale, mw, 7 * scale))


class GameScreen:
    def __init__(self, game, character_data, world_data):
        self.game = game
        self.world = world_data
        self.tiles = world_data["tiles"]
        self.world_w = world_data["width"]
        self.world_h = world_data["height"]

        # Player
        spawn_x, spawn_y = world_data["spawn"]
        self.player = Player(spawn_x, spawn_y, character_data)

        # Camera
        self.camera_x = 0.0
        self.camera_y = 0.0

        # Block interaction
        self.selected_tile = None  # (tx, ty) of highlighted tile
        self.reach_distance = 6  # in tiles

        # HUD
        self.font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 22)

        # Day/night cycle
        self.day_time = 0.3  # 0-1, 0.25=noon, 0.75=midnight

        # Tile names for HUD
        self.tile_names = {
            TILE_DIRT: "Dirt",
            TILE_STONE: "Stone",
            TILE_GRASS: "Grass",
            TILE_SAND: "Sand",
            TILE_COPPER: "Copper Ore",
            TILE_IRON: "Iron Ore",
            TILE_GOLD: "Gold Ore",
            TILE_WOOD: "Wood",
            TILE_LEAVES: "Leaves",
            TILE_BEDROCK: "Bedrock",
        }

        # Simple inventory
        self.inventory = {}
        self.placing_tile = TILE_DIRT

        # Tile cycle for placing
        self.placeable_tiles = [TILE_DIRT, TILE_STONE, TILE_WOOD, TILE_SAND]
        self.place_index = 0

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.game.switch_screen("title")
                elif event.key == pygame.K_q:
                    # Cycle placing tile
                    self.place_index = (self.place_index + 1) % len(self.placeable_tiles)
                    self.placing_tile = self.placeable_tiles[self.place_index]
                elif event.key == pygame.K_e:
                    self.place_index = (self.place_index - 1) % len(self.placeable_tiles)
                    self.placing_tile = self.placeable_tiles[self.place_index]

            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.selected_tile:
                    tx, ty = self.selected_tile
                    if event.button == 1:
                        self._break_block(tx, ty)
                    elif event.button == 3:
                        self._place_block(tx, ty)

    def _break_block(self, tx, ty):
        if 0 <= tx < self.world_w and 0 <= ty < self.world_h:
            tile = self.tiles[ty][tx]
            if tile != TILE_AIR and tile != TILE_BEDROCK:
                self.tiles[ty][tx] = TILE_AIR
                # Add to inventory
                self.inventory[tile] = self.inventory.get(tile, 0) + 1

    def _place_block(self, tx, ty):
        if 0 <= tx < self.world_w and 0 <= ty < self.world_h:
            if self.tiles[ty][tx] == TILE_AIR:
                # Check we have the block
                count = self.inventory.get(self.placing_tile, 0)
                if count > 0:
                    self.tiles[ty][tx] = self.placing_tile
                    self.inventory[self.placing_tile] -= 1
                    if self.inventory[self.placing_tile] <= 0:
                        del self.inventory[self.placing_tile]

    def update(self, dt):
        # Update player
        self.player.update(dt, self.tiles, self.world_w, self.world_h)

        # Update camera to follow player
        target_x = self.player.x - SCREEN_WIDTH // 2 + self.player.width // 2
        target_y = self.player.y - SCREEN_HEIGHT // 2 + self.player.height // 2
        # Smooth camera
        self.camera_x += (target_x - self.camera_x) * 8 * dt
        self.camera_y += (target_y - self.camera_y) * 8 * dt
        # Clamp camera
        max_cam_x = self.world_w * SCALED_TILE - SCREEN_WIDTH
        max_cam_y = self.world_h * SCALED_TILE - SCREEN_HEIGHT
        self.camera_x = max(0, min(self.camera_x, max_cam_x))
        self.camera_y = max(0, min(self.camera_y, max_cam_y))

        # Update selected tile (mouse cursor)
        mx, my = pygame.mouse.get_pos()
        world_mx = mx + self.camera_x
        world_my = my + self.camera_y
        tx = int(world_mx / SCALED_TILE)
        ty = int(world_my / SCALED_TILE)

        # Check reach
        player_tx = int((self.player.x + self.player.width / 2) / SCALED_TILE)
        player_ty = int((self.player.y + self.player.height / 2) / SCALED_TILE)
        dist = math.sqrt((tx - player_tx) ** 2 + (ty - player_ty) ** 2)

        if dist <= self.reach_distance and 0 <= tx < self.world_w and 0 <= ty < self.world_h:
            self.selected_tile = (tx, ty)
        else:
            self.selected_tile = None

        # Day cycle
        self.day_time = (self.day_time + dt * 0.01) % 1.0

    def draw(self, screen):
        # Sky
        self._draw_sky(screen)

        # Tiles
        self._draw_tiles(screen)

        # Player
        self.player.draw(screen, self.camera_x, self.camera_y)

        # Selected tile highlight
        if self.selected_tile:
            tx, ty = self.selected_tile
            sx = tx * SCALED_TILE - int(self.camera_x)
            sy = ty * SCALED_TILE - int(self.camera_y)
            highlight = pygame.Surface((SCALED_TILE, SCALED_TILE), pygame.SRCALPHA)
            highlight.fill((255, 255, 255, 60))
            screen.blit(highlight, (sx, sy))
            pygame.draw.rect(screen, (255, 255, 255, 180), (sx, sy, SCALED_TILE, SCALED_TILE), 1)

        # HUD
        self._draw_hud(screen)

    def _draw_sky(self, screen):
        # Day/night gradient
        t = self.day_time
        if t < 0.25:
            # Dawn
            factor = t / 0.25
            r = int(25 + 110 * factor)
            g = int(25 + 181 * factor)
            b = int(80 + 155 * factor)
        elif t < 0.5:
            # Day
            r, g, b = 135, 206, 235
        elif t < 0.75:
            # Dusk
            factor = (t - 0.5) / 0.25
            r = int(135 - 110 * factor)
            g = int(206 - 181 * factor)
            b = int(235 - 155 * factor)
        else:
            # Night
            r, g, b = 15, 15, 50

        # Gradient from sky to deeper
        for y in range(SCREEN_HEIGHT):
            yt = y / SCREEN_HEIGHT
            dr = max(0, min(255, int(r * (1 - yt * 0.3))))
            dg = max(0, min(255, int(g * (1 - yt * 0.3))))
            db = max(0, min(255, int(b * (1 - yt * 0.1))))
            pygame.draw.line(screen, (dr, dg, db), (0, y), (SCREEN_WIDTH, y))

    def _draw_tiles(self, screen):
        # Only draw visible tiles
        start_x = max(0, int(self.camera_x / SCALED_TILE))
        end_x = min(self.world_w, int((self.camera_x + SCREEN_WIDTH) / SCALED_TILE) + 1)
        start_y = max(0, int(self.camera_y / SCALED_TILE))
        end_y = min(self.world_h, int((self.camera_y + SCREEN_HEIGHT) / SCALED_TILE) + 1)

        cam_x = int(self.camera_x)
        cam_y = int(self.camera_y)

        for ty in range(start_y, end_y):
            for tx in range(start_x, end_x):
                tile = self.tiles[ty][tx]
                if tile == TILE_AIR:
                    continue

                color = TILE_COLORS.get(tile)
                if color is None:
                    continue

                sx = tx * SCALED_TILE - cam_x
                sy = ty * SCALED_TILE - cam_y

                pygame.draw.rect(screen, color, (sx, sy, SCALED_TILE, SCALED_TILE))

                # Simple shading - darker at edges for depth
                shade = pygame.Surface((SCALED_TILE, SCALED_TILE), pygame.SRCALPHA)
                # Top highlight
                pygame.draw.line(shade, (255, 255, 255, 20), (0, 0), (SCALED_TILE, 0))
                # Bottom shadow
                pygame.draw.line(shade, (0, 0, 0, 30), (0, SCALED_TILE - 1), (SCALED_TILE, SCALED_TILE - 1))
                screen.blit(shade, (sx, sy))

                # Tile border (subtle)
                if tile == TILE_GRASS:
                    # Grass has a brighter top
                    pygame.draw.line(screen, DARK_GREEN, (sx, sy), (sx + SCALED_TILE, sy), 2)

    def _draw_hud(self, screen):
        # Top-left: coordinates
        player_tx = int(self.player.x / SCALED_TILE)
        player_ty = int(self.player.y / SCALED_TILE)
        pos_text = self.font.render(f"Pos: {player_tx}, {player_ty}", True, WHITE)
        screen.blit(pos_text, (10, 10))

        # World name
        name_text = self.small_font.render(self.world["name"], True, LIGHT_GRAY)
        screen.blit(name_text, (10, 35))

        # Selected tile info
        if self.selected_tile:
            tx, ty = self.selected_tile
            tile = self.tiles[ty][tx]
            tile_name = self.tile_names.get(tile, "Air" if tile == TILE_AIR else "Unknown")
            info = self.font.render(f"[{tile_name}]", True, WHITE)
            screen.blit(info, (SCREEN_WIDTH - info.get_width() - 10, 10))

        # Inventory bar at bottom
        self._draw_inventory_bar(screen)

        # Controls hint
        hint = self.small_font.render(
            "WASD/Arrows: Move  |  L-Click: Break  |  R-Click: Place  |  Q/E: Cycle Block  |  ESC: Menu",
            True, (180, 180, 200),
        )
        screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 15)))

    def _draw_inventory_bar(self, screen):
        bar_w = 400
        bar_h = 50
        bar_x = (SCREEN_WIDTH - bar_w) // 2
        bar_y = SCREEN_HEIGHT - 70

        # Background
        bg = pygame.Surface((bar_w, bar_h), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 140))
        screen.blit(bg, (bar_x, bar_y))
        pygame.draw.rect(screen, (100, 100, 120), (bar_x, bar_y, bar_w, bar_h), 2, border_radius=4)

        # Show placeable tiles
        slot_w = bar_w // len(self.placeable_tiles)
        for i, tile_type in enumerate(self.placeable_tiles):
            slot_x = bar_x + i * slot_w
            color = TILE_COLORS.get(tile_type, GRAY)
            count = self.inventory.get(tile_type, 0)

            # Highlight selected
            if i == self.place_index:
                pygame.draw.rect(screen, (255, 255, 255, 60), (slot_x + 2, bar_y + 2, slot_w - 4, bar_h - 4), border_radius=3)
                pygame.draw.rect(screen, MENU_ACCENT, (slot_x + 2, bar_y + 2, slot_w - 4, bar_h - 4), 2, border_radius=3)

            # Tile preview
            preview_size = 24
            px = slot_x + (slot_w - preview_size) // 2
            py = bar_y + 5
            pygame.draw.rect(screen, color, (px, py, preview_size, preview_size))
            pygame.draw.rect(screen, WHITE, (px, py, preview_size, preview_size), 1)

            # Count
            count_text = self.small_font.render(str(count), True, WHITE)
            screen.blit(count_text, count_text.get_rect(center=(slot_x + slot_w // 2, bar_y + 40)))
