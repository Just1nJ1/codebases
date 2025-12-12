import random
from typing import List, Tuple, Callable, Any
from grid import Grid, Cell

class UnionFind:
    """Union-Find data structure for Kruskal's algorithm."""
    def __init__(self, size: int):
        self.parent = list(range(size))
        self.rank = [0] * size

    def find(self, p: int) -> int:
        if self.parent[p] != p:
            self.parent[p] = self.find(self.parent[p])
        return self.parent[p]

    def union(self, p: int, q: int) -> bool:
        rootP = self.find(p)
        rootQ = self.find(q)
        if rootP == rootQ:
            return False
        if self.rank[rootP] < self.rank[rootQ]:
            self.parent[rootP] = rootQ
        elif self.rank[rootP] > self.rank[rootQ]:
            self.parent[rootQ] = rootP
        else:
            self.parent[rootQ] = rootP
            self.rank[rootP] += 1
        return True

def cell_to_index(cell: Cell, width: int) -> int:
    """Convert cell to 1D index for UnionFind."""
    return cell.row * width + cell.col

def get_potential_neighbors(cell: Cell, grid: Grid) -> List[Tuple[Cell, str]]:
    """Get potential neighboring cells (for maze generation)."""
    directions = [(-1, 0, 'N'), (1, 0, 'S'), (0, 1, 'E'), (0, -1, 'W')]
    neighbors = []
    for dr, dc, dir_self in directions:
        nr, nc = cell.row + dr, cell.col + dc
        neighbor = grid.get_cell(nr, nc)
        if neighbor:
            neighbors.append((neighbor, dir_self))
    return neighbors

def get_unvisited_neighbors(cell: Cell, grid: Grid) -> List[Tuple[Cell, str]]:
    """Get unvisited potential neighbors."""
    potential = get_potential_neighbors(cell, grid)
    return [(neigh, dirr) for neigh, dirr in potential if not neigh.visited]

def remove_wall_between(cell1: Cell, cell2: Cell):
    """Remove the wall between two adjacent cells."""
    dr = cell2.row - cell1.row
    dc = cell2.col - cell1.col
    if dr == -1:
        cell1.remove_wall('N')
        cell2.remove_wall('S')
    elif dr == 1:
        cell1.remove_wall('S')
        cell2.remove_wall('N')
    elif dc == 1:
        cell1.remove_wall('E')
        cell2.remove_wall('W')
    elif dc == -1:
        cell1.remove_wall('W')
        cell2.remove_wall('E')

def random_weighted_choice(choices: List[Tuple[Any, float]]) -> Any:
    """Choose randomly weighted by weights."""
    items, weights = zip(*choices)
    return random.choices(items, weights=weights, k=1)[0]

