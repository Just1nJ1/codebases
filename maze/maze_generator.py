import random
from typing import List, Tuple, Dict, Any, Optional, Callable
from grid import Grid, Cell
from settings import GRID_WIDTH, GRID_HEIGHT

from utils import get_unvisited_neighbors, remove_wall_between, UnionFind, cell_to_index



def generate_dfs(grid: Grid, on_carve: Optional[Callable[[Cell, Cell], None]] = None, on_visit: Optional[Callable[[Cell], None]] = None):
    """Generate maze using Depth-First Search (Recursive Backtracking)."""
    grid.reset_visited()
    if not grid.start:
        grid.set_start_end()
    stack = [grid.start]
    grid.start.visited = True
    while stack:
        current = stack[-1]
        unvisited_neigh = get_unvisited_neighbors(current, grid)
        if unvisited_neigh:
            next_cell, direction = random.choice(unvisited_neigh)
            remove_wall_between(current, next_cell)
            if on_carve:
                on_carve(current, next_cell)
            next_cell.visited = True
            if on_visit:
                on_visit(next_cell)
            stack.append(next_cell)
        else:
            stack.pop()

def generate_prim(grid: Grid, on_carve: Optional[Callable[[Cell, Cell], None]] = None, on_visit: Optional[Callable[[Cell], None]] = None):
    """Generate maze using Prim's algorithm (randomized)."""
    grid.reset_visited()
    if not grid.start:
        grid.set_start_end()
    active = {grid.start}
    grid.start.visited = True
    while active:
        current = random.choice(list(active))
        unvisited_neigh = get_unvisited_neighbors(current, grid)
        if unvisited_neigh:
            next_cell, _ = random.choice(unvisited_neigh)
            remove_wall_between(current, next_cell)
            if on_carve:
                on_carve(current, next_cell)
            next_cell.visited = True
            if on_visit:
                on_visit(next_cell)
            active.add(next_cell)
        else:
            active.discard(current)



def generate_kruskal(grid: Grid, on_carve: Optional[Callable[[Cell, Cell], None]] = None, on_visit: Optional[Callable[[Cell], None]] = None):
    """Generate maze using Kruskal's algorithm."""
    grid.reset_visited()
    if not grid.start:
        grid.set_start_end()
    
    # Collect all possible walls (edges)
    edges = []
    directions = [(-1, 0), (1, 0), (0, 1), (0, -1)]
    for r in range(grid.height):
        for c in range(grid.width):
            cell = grid.get_cell(r, c)
            for dr, dc in directions:
                if dr > 0 or (dr == 0 and dc > 0):  # Avoid duplicates
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < grid.height and 0 <= nc < grid.width:
                        neigh = grid.get_cell(nr, nc)
                        edges.append((cell, neigh))
    
    random.shuffle(edges)
    
    uf = UnionFind(grid.width * grid.height)
    
    for cell1, cell2 in edges:
        idx1 = cell_to_index(cell1, grid.width)
        idx2 = cell_to_index(cell2, grid.width)
        if uf.union(idx1, idx2):
            remove_wall_between(cell1, cell2)
            if on_carve:
                on_carve(cell1, cell2)
            cell1.visited = True
            if on_visit:
                on_visit(cell1)
            cell2.visited = True
            if on_visit:
                on_visit(cell2)  # Mark as connected

def generate_maze(algorithm: str, grid: Optional[Grid] = None, on_carve: Optional[Callable[[Cell, Cell], None]] = None, on_visit: Optional[Callable[[Cell], None]] = None) -> Grid:
    """Generate maze with specified algorithm."""
    if grid is None:
        grid = Grid()
    if algorithm == 'dfs':
        generate_dfs(grid, on_carve=on_carve, on_visit=on_visit)
    elif algorithm == 'prim':
        generate_prim(grid, on_carve=on_carve, on_visit=on_visit)
    elif algorithm == 'kruskal':
        generate_kruskal(grid, on_carve=on_carve, on_visit=on_visit)
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    
    # Ensure path from start to end exists? But algorithms guarantee spanning tree.
    # Open entrance and exit if needed
    if grid.start:
        grid.start.remove_wall('E') if grid.width > 1 else None  # Or something, but typically generation connects all
    return grid

