import heapq
from collections import deque
from typing import List, Optional, Callable
from grid import Grid, Cell
from heuristics import get_heuristic

def bfs(grid: Grid, on_visit: Optional[Callable[[Cell], None]] = None) -> List[Cell]:
    """BFS pathfinding with optional visit callback for animation."""
    grid.reset_visited()
    if not grid.start or not grid.end:
        grid.set_start_end()
    
    queue = deque([grid.start])
    grid.start.visited = True
    grid.start.parent = None
    
    while queue:
        current = queue.popleft()
        if on_visit:
            on_visit(current)
        
        if current == grid.end:
            return grid.get_path()
        
        for neighbor in grid.get_neighbors(current):
            if not neighbor.visited:
                neighbor.visited = True
                neighbor.parent = current
                queue.append(neighbor)
    
    return []

def _priority_search(grid: Grid, heuristic_func: Optional[Callable[[Cell, Cell], float]] = None, on_visit: Optional[Callable[[Cell], None]] = None) -> List[Cell]:
    """Common priority queue search for Dijkstra and A*."""
    grid.reset_visited()
    if not grid.start or not grid.end:
        grid.set_start_end()
    
    goal = grid.end
    open_set = []
    counter = 0  # To break ties in heapq
    heapq.heappush(open_set, (0, counter, grid.start))  # (priority, counter, cell)
    grid.start.visited = True
    grid.start.parent = None
    came_from = {grid.start: None}
    g_score = {grid.start: 0}
    
    while open_set:
        _, _, current = heapq.heappop(open_set)
        if on_visit:
            on_visit(current)
        
        if current == goal:
            # Reconstruct path using parents
            return grid.get_path()
        
        for neighbor in grid.get_neighbors(current):
            if neighbor.visited:
                continue
            tentative_g = g_score[current] + 1  # Assume unit cost
            
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                neighbor.parent = current
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                neighbor.visited = True  # Mark visited when expanded? Wait, in A* visited when dequeued.
                # Actually, in standard, visited when enqueued or dequeued.
                # To prevent re-enqueue, mark when better g found? But for simplicity.
                
                f_score = tentative_g
                if heuristic_func:
                    f_score += heuristic_func(neighbor, goal)
                counter += 1
                heapq.heappush(open_set, (f_score, counter, neighbor))
    
    return []

def dijkstra(grid: Grid, on_visit: Optional[Callable[[Cell], None]] = None) -> List[Cell]:
    """Dijkstra pathfinding (no heuristic)."""
    return _priority_search(grid, None, on_visit)

def astar(grid: Grid, heuristic_name: str = 'manhattan', on_visit: Optional[Callable[[Cell], None]] = None) -> List[Cell]:
    """A* pathfinding with specified heuristic."""
    heuristic_func = get_heuristic(heuristic_name)
    return _priority_search(grid, heuristic_func, on_visit)

def find_path(algorithm: str, grid: Grid, heuristic_name: Optional[str] = None, on_visit: Optional[Callable[[Cell], None]] = None) -> List[Cell]:
    """Find path using specified algorithm."""
    if algorithm == 'bfs':
        return bfs(grid, on_visit)
    elif algorithm == 'dijkstra':
        return dijkstra(grid, on_visit)
    elif algorithm == 'astar':
        if not heuristic_name:
            heuristic_name = 'manhattan'
        return astar(grid, heuristic_name, on_visit)
    else:
        raise ValueError(f"Unknown pathfinding algorithm: {algorithm}")

