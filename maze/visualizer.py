import pygame
import time
import sys
from typing import Optional, Callable
from settings import (GRID_WIDTH, GRID_HEIGHT, CELL_SIZE, ANIMATION_DELAY, 
                      WALL, PATH, START, END, VISITED, BACKGROUND, YELLOW)
from grid import Grid, Cell
from maze_generator import generate_maze
from pathfinding import find_path
from export import export_maze

class MazeVisualizer:
    def __init__(self, width: int = GRID_WIDTH, height: int = GRID_HEIGHT):
        self.cell_size = CELL_SIZE
        self.width_px = width * self.cell_size
        self.height_px = height * self.cell_size
        pygame.init()
        self.screen = pygame.display.set_mode((self.width_px, self.height_px))
        pygame.display.set_caption("Maze Generator + Pathfinding Visualizer")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 24)
        self.grid = Grid(width, height)
        self.grid.set_start_end()
        self.running = True
        self.paused = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                if event.key == pygame.K_r:
                    self.regenerate_maze()
                if event.key == pygame.K_p:
                    self.animate_pathfinding('astar')
                if event.key == pygame.K_e:
                    export_maze(self.grid)
                if event.key == pygame.K_q:
                    self.running = False

    def cell_to_pos(self, cell: Cell) -> tuple[int, int]:
        x = cell.col * self.cell_size + self.cell_size // 2
        y = cell.row * self.cell_size + self.cell_size // 2
        return (x, y)

    def draw_walls(self):
        for r in range(self.grid.height):
            for c in range(self.grid.width):
                cell = self.grid.cells[r][c]
                x = c * self.cell_size
                y = r * self.cell_size
                
                # Top
                if cell.has_wall('N'):
                    pygame.draw.line(self.screen, WALL, (x, y), (x + self.cell_size, y), 2)
                # Bottom
                if cell.has_wall('S'):
                    pygame.draw.line(self.screen, WALL, (x, y + self.cell_size), (x + self.cell_size, y + self.cell_size), 2)
                # Left
                if cell.has_wall('W'):
                    pygame.draw.line(self.screen, WALL, (x, y), (x, y + self.cell_size), 2)
                # Right
                if cell.has_wall('E'):
                    pygame.draw.line(self.screen, WALL, (x + self.cell_size, y), (x + self.cell_size, y + self.cell_size), 2)

    def draw_cell(self, cell: Cell, color: tuple = VISITED):
        x = cell.col * self.cell_size + 1
        y = cell.row * self.cell_size + 1
        pygame.draw.rect(self.screen, color, (x, y, self.cell_size - 2, self.cell_size - 2))

    def draw_number(self, cell: Cell, num: int):
        """Draw exploration step number in cell center."""
        text_surf = self.font.render(str(num), True, YELLOW)
        tx = cell.col * self.cell_size + (self.cell_size - text_surf.get_width()) // 2
        ty = cell.row * self.cell_size + (self.cell_size - text_surf.get_height()) // 2
        self.screen.blit(text_surf, (tx, ty))

    def draw_maze(self):
        self.screen.fill(BACKGROUND)
        self.draw_walls()
        if self.grid.start:
            self.draw_cell(self.grid.start, START)
        if self.grid.end:
            self.draw_cell(self.grid.end, END)
        # Optionally draw visited cells with step numbers
        for row in self.grid.cells:
            for cell in row:
                if cell.visited and cell not in [self.grid.start, self.grid.end]:
                    self.draw_cell(cell, VISITED)
                    if cell.step_num > 0:
                        self.draw_number(cell, cell.step_num)
        pygame.display.flip()

    def wait_step(self):
        self.handle_events()
        time.sleep(ANIMATION_DELAY)
        while self.paused:
            self.handle_events()
            self.clock.tick(60)

    def animate_generation(self, algorithm: str = 'dfs'):
        def on_carve(c1: Cell, c2: Cell):
            # Draw the carve line (optional step highlight)
            p1 = self.cell_to_pos(c1)
            p2 = self.cell_to_pos(c2)
            pygame.draw.line(self.screen, YELLOW, p1, p2, 3)
            pygame.display.flip()
            self.wait_step()

        self.step_counter = 0  # Reset for this animation

        def on_visit(cell: Cell):
            self.step_counter += 1
            cell.step_num = self.step_counter
            self.draw_cell(cell, VISITED)
            self.draw_number(cell, cell.step_num)
            pygame.display.flip()
            self.wait_step()

        self.draw_maze()
        generate_maze(algorithm, self.grid, on_carve=on_carve, on_visit=on_visit)
        self.draw_maze()

    def animate_pathfinding(self, algorithm: str = 'bfs', heuristic: str = 'manhattan'):
        self.step_counter = 0  # Reset for this animation

        def on_visit(cell: Cell):
            self.step_counter += 1
            cell.step_num = self.step_counter
            color = VISITED if not cell.parent else PATH  # or different for frontier
            self.draw_cell(cell, color)
            self.draw_number(cell, cell.step_num)
            pygame.display.flip()
            self.wait_step()

        self.draw_maze()
        path = find_path(algorithm, self.grid, heuristic_name=heuristic, on_visit=on_visit)
        if path:
            for cell in path[1:-1]:  # skip start end already drawn
                self.draw_cell(cell, PATH)
                pygame.display.flip()
                self.wait_step()
        self.draw_maze()

    def regenerate_maze(self):
        self.grid = Grid(self.grid.width, self.grid.height)
        self.grid.set_start_end()
        self.animate_generation()


    def run(self):
        self.animate_generation()
        self.animate_pathfinding()
        while self.running:
            self.handle_events()
            self.draw_maze()
            self.clock.tick(60)
        pygame.quit()

if __name__ == "__main__":
    viz = MazeVisualizer()
    viz.run()

