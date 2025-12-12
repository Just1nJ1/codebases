import pygame
from typing import Optional
from settings import CELL_SIZE, WALL, START, END, BACKGROUND, EXPORT_FORMAT
from grid import Grid, Cell

def draw_maze_surface(grid: Grid) -> pygame.Surface:
    """Create Pygame surface with drawn maze."""
    pygame.init()
    width = grid.width * CELL_SIZE
    height = grid.height * CELL_SIZE
    surface = pygame.Surface((width, height))
    surface.fill(BACKGROUND)
    
    # Draw walls
    for r in range(grid.height):
        for c in range(grid.width):
            cell = grid.cells[r][c]
            x = c * CELL_SIZE
            y = r * CELL_SIZE
            
            # Top wall (N)
            if cell.has_wall('N'):
                pygame.draw.line(surface, WALL, (x, y), (x + CELL_SIZE, y), 2)
            
            # Bottom wall (S)
            if cell.has_wall('S'):
                pygame.draw.line(surface, WALL, (x, y + CELL_SIZE), (x + CELL_SIZE, y + CELL_SIZE), 2)
            
            # Left wall (W)
            if cell.has_wall('W'):
                pygame.draw.line(surface, WALL, (x, y), (x, y + CELL_SIZE), 2)
            
            # Right wall (E)
            if cell.has_wall('E'):
                pygame.draw.line(surface, WALL, (x + CELL_SIZE, y), (x + CELL_SIZE, y + CELL_SIZE), 2)
    
    # Draw start and end
    if grid.start:
        sx = grid.start.col * CELL_SIZE + 1
        sy = grid.start.row * CELL_SIZE + 1
        pygame.draw.rect(surface, START, (sx, sy, CELL_SIZE - 2, CELL_SIZE - 2))
    
    if grid.end:
        ex = grid.end.col * CELL_SIZE + 1
        ey = grid.end.row * CELL_SIZE + 1
        pygame.draw.rect(surface, END, (ex, ey, CELL_SIZE - 2, CELL_SIZE - 2))
    
    return surface

def export_png(grid: Grid, filename: str):
    """Export maze as PNG image."""
    surface = draw_maze_surface(grid)
    pygame.image.save(surface, filename)
    pygame.quit()

def export_txt(grid: Grid, filename: str):
    """Export maze as simple text representation."""
    with open(filename, 'w') as f:
        f.write(f"Maze grid {grid.width} x {grid.height}\n")
        f.write("0 = open path, 1 = wall present (simplified)\n\n")
        for r in range(grid.height):
            row_str = []
            for c in range(grid.width):
                cell = grid.cells[r][c]
                # Simplified: count walls or something
                wall_count = sum(1 for d in ['N','S','E','W'] if cell.has_wall(d))
                char = 'S' if cell == grid.start else 'E' if cell == grid.end else str(wall_count)
                row_str.append(char)
            f.write(' '.join(row_str) + '\n')

def export_maze(grid: Grid, filename: Optional[str] = None, fmt: str = EXPORT_FORMAT) -> str:
    """Export maze in specified format. Returns filename used."""
    if filename is None:
        base = f"maze_{grid.width}x{grid.height}"
        filename = f"{base}.{fmt}"
    
    if fmt == 'png':
        export_png(grid, filename)
    elif fmt == 'txt':
        export_txt(grid, filename)
    else:
        raise ValueError(f"Unsupported format: {fmt}")
    
    print(f"Maze exported to {filename}")
    return filename

