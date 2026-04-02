"""
TerrariaTypeGame - A 2D sandbox adventure game inspired by Terraria.
Built with Python and Pygame.
"""

import pygame
import sys
from settings import *
from screens.title_screen import TitleScreen
from screens.character_creation import CharacterCreationScreen
from screens.world_creation import WorldCreationScreen
from screens.game_screen import GameScreen


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("TerrariaType")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        # Game data
        self.characters = []
        self.worlds = []
        self.selected_character = None
        self.selected_world = None

        # Screens
        self.title_screen = TitleScreen(self)
        self.character_creation_screen = CharacterCreationScreen(self)
        self.world_creation_screen = WorldCreationScreen(self)
        self.game_screen = None

        self.current_screen = self.title_screen

    def switch_screen(self, screen_name):
        if screen_name == "title":
            self.current_screen = self.title_screen
        elif screen_name == "character_creation":
            self.character_creation_screen = CharacterCreationScreen(self)
            self.current_screen = self.character_creation_screen
        elif screen_name == "world_creation":
            self.world_creation_screen = WorldCreationScreen(self)
            self.current_screen = self.world_creation_screen
        elif screen_name == "play":
            if self.selected_character and self.selected_world:
                self.game_screen = GameScreen(
                    self, self.selected_character, self.selected_world
                )
                self.current_screen = self.game_screen

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False

            self.current_screen.handle_events(events)
            self.current_screen.update(dt)
            self.current_screen.draw(self.screen)
            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
