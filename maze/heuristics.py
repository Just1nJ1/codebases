from typing import Callable
from grid import Cell

def manhattan(cell: Cell, goal: Cell) -> float:
    """Manhattan distance heuristic."""
    return abs(cell.row - goal.row) + abs(cell.col - goal.col)

def euclidean(cell: Cell, goal: Cell) -> float:
    """Euclidean distance heuristic."""
    dx = cell.row - goal.row
    dy = cell.col - goal.col
    return (dx**2 + dy**2)**0.5

def chebyshev(cell: Cell, goal: Cell) -> float:
    """Chebyshev distance heuristic (max(dx, dy))."""
    return max(abs(cell.row - goal.row), abs(cell.col - goal.col))

def get_heuristic(heuristic_name: str) -> Callable[[Cell, Cell], float]:
    """Get heuristic function by name."""
    heuristics = {
        'manhattan': manhattan,
        'euclidean': euclidean,
        'chebyshev': chebyshev,
    }
    if heuristic_name not in heuristics:
        raise ValueError(f"Unknown heuristic: {heuristic_name}")
    return heuristics[heuristic_name]

