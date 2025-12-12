import time
from typing import Dict, Any, Tuple
from settings import GRID_WIDTH, GRID_HEIGHT, MAZE_GENERATORS, PATHFINDERS, HEURISTICS
from grid import Grid
from maze_generator import generate_maze
from pathfinding import find_path

def time_algorithm(func, *args, runs: int = 5, **kwargs) -> Tuple[float, Any]:
    """Time a function over multiple runs and return average time and last result."""
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        times.append(end - start)
    avg_time = sum(times) / len(times)
    return avg_time, result

def measure_maze_generation(algo: str) -> Dict[str, Any]:
    """Measure time for maze generation."""
    if algo not in MAZE_GENERATORS:
        raise ValueError(f"Unknown generator: {algo}")
    
    def gen():
        grid = Grid(GRID_WIDTH, GRID_HEIGHT)
        generate_maze(algo, grid)
        return grid
    
    avg_time, grid = time_algorithm(gen)
    return {
        'algorithm': algo,
        'avg_time_sec': avg_time,
        'grid_size': (GRID_WIDTH, GRID_HEIGHT),
        'cells': GRID_WIDTH * GRID_HEIGHT
    }

def measure_pathfinding(algo: str, maze_algo: str, heuristic: str = None, runs: int = 5) -> Dict[str, Any]:
    """Measure time and path length for pathfinding on generated maze."""
    if algo not in PATHFINDERS:
        raise ValueError(f"Unknown pathfinder: {algo}")
    
    # Generate maze once
    grid = Grid(GRID_WIDTH, GRID_HEIGHT)
    generate_maze(maze_algo, grid)
    
    def find():
        return find_path(algo, grid, heuristic_name=heuristic)
    
    avg_time, last_path = time_algorithm(find, runs=runs)
    length = len(last_path) - 1 if last_path else 0
    found = bool(last_path)
    
    return {
        'pathfinding_algo': algo,
        'maze_algo': maze_algo,
        'heuristic': heuristic,
        'avg_time_sec': avg_time,
        'path_length': length,
        'path_found': found
    }

# Example usage in main or tests
if __name__ == "__main__":
    print("Maze Generation Stats:")
    for algo in MAZE_GENERATORS:
        stats = measure_maze_generation(algo)
        print(f"{algo}: {stats['avg_time_sec']:.4f}s")
    
    print("\nPathfinding Stats (on DFS maze):")
    for pf in PATHFINDERS:
        h = 'manhattan' if pf == 'astar' else None
        stats = measure_pathfinding(pf, 'dfs', h)
        print(f"{pf}: time={stats['avg_time_sec']:.4f}s, length={stats['path_length']}")

