
import pygame
import sys
import numpy as np
import time

class Match:
    def __init__(self, length=None, center_x=None, center_y=None, angle=None):
        self.center_x = center_x
        self.center_y = center_y
        self.angle = angle
        self.length = length # this should be fixed to the distance between board lines

    def get_random_drop(self, board_size):
        # Drops the match randomly onto the board, ensuring that the whole
        # match fits within the board boundaries.
        padding = self.length / 2 # to ensure the whole match fits within the board
        self.center_x = np.random.uniform(0 + padding, board_size - padding)
        self.center_y = np.random.uniform(0 + padding, board_size - padding)
        self.angle = np.random.uniform(0, np.pi) # angle in radians
        return self

    def get_endpoints(self):
        half_length = self.length / 2
        x1 = self.center_x - half_length * np.cos(self.angle)
        y1 = self.center_y - half_length * np.sin(self.angle)
        x2 = self.center_x + half_length * np.cos(self.angle)
        y2 = self.center_y + half_length * np.sin(self.angle)
        return (x1, y1), (x2, y2)

class Board:
    def __init__(self, pygame_window, num_lines, board_size):
        self.pygame_window = pygame_window
        self.num_lines = num_lines
        self.board_size = board_size
        self.match_length = board_size / num_lines
        assert self.match_length.is_integer(), "Board size must be divisible by number of lines"
        self.match_length = int(self.match_length) # convert to int for drawing
        self.line_x_positions = np.arange(0.0, board_size, self.match_length)[1:]  # exclude the left edge
        self.matches_list = []


    def drop_match(self, n=1, animate=False):
        for _ in range(n):
            match = Match(length=self.match_length).get_random_drop(board_size=self.board_size)
            self.matches_list.append(match) # store the match for later analysis
            self.draw_match(match)
            if animate:
                time.sleep(0.02) # pause for a brief moment to visualize the drop

    def draw_match(self, match):
        if self._check_if_match_crosses_line(match):
            match_color = (255, 102, 102) # red for crossing
        else:
            match_color = (102, 255, 102) # green for not crossing
        (x1, y1), (x2, y2) = match.get_endpoints()
        pygame.draw.line(self.pygame_window, match_color, (x1, y1), (x2, y2), 3)
        pygame.display.update()

    def estimate_pi(self):
        if not self.matches_list:
            return None
        num_crossing = sum(1 for match in self.matches_list if self._check_if_match_crosses_line(match))
        num_total = len(self.matches_list)
        if num_crossing == 0:
            return None
        pi_estimate = (2 * self.match_length * num_total) / (self.match_length * num_crossing)
        return pi_estimate

    def _check_if_match_crosses_line(self, match):
        (x1, y1), (x2, y2) = match.get_endpoints()
        for line_x in self.line_x_positions:
            if (x1 < line_x < x2) or (x2 < line_x < x1):
                return True
        return False

    def init_pygame_window(self):
        self.pygame_window.fill((255, 255, 255))
        # Draw vertical lines and matches
        for x in self.line_x_positions:
            pygame.draw.line(self.pygame_window, (0, 0, 0), (x, 0), (x, self.board_size), 3)
        pygame.display.flip()

def input(events):
    for event in events:
        if event.type == pygame.QUIT:
            sys.exit(0)
        else:
            print(event)

def display_image(buf, width, height):
    image = pygame.image.frombuffer(buf, (width, height), "BGRA")
    screen = pygame.display.get_surface()
    # Tranfer to Screen
    screen.blit(image, (0, 0))
    pygame.display.flip()
    # Add caption


def main():

    WIDTH, HEIGHT = 1000, 1000

    # initialize pygame
    pygame.init()
    pygame.display.set_caption("Dropping matches")
    window = pygame.display.set_mode((WIDTH, HEIGHT))

    # Fill the screen with white color and set up horizontal stripes
    board = Board(pygame_window=window, num_lines=10, board_size=WIDTH)
    board.init_pygame_window()

    # Game loop
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN:
                board.drop_match(n=10, animate=True)
            if event.type == pygame.QUIT:
                running = False

    # Quit Pygame
    pygame.quit()

if __name__ == "__main__":
    main()