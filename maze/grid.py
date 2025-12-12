from settings import GRID_WIDTH, GRID_HEIGHT
from typing import List, Tuple, Dict, Optional

class Cell:
    def __init__(self, row: int, col: int):
        self.row = row
        self.col = col
        # Walls: N, S, E, W
        self.walls = {'N': True, 'S': True, 'E': True, 'W': True}
        self.visited = False
        self.step_num: int = 0  # Order of exploration for visualization
        self.parent: Optional['Cell'] = None  # For pathfinding

    def remove_wall(self, direction: str):
        if direction in self.walls:
            self.walls[direction] = False

    def has_wall(self, direction: str) -> bool:
        return self.walls.get(direction, True)

    def __repr__(self):
        return f"Cell({self.row}, {self.col})"

class Grid:
    def __init__(self, width: int = GRID_WIDTH, height: int = GRID_HEIGHT):
        self.width = width
        self.height = height
        self.cells: List[List[Cell]] = []
        self.start: Optional[Cell] = None
        self.end: Optional[Cell] = None
        self._init_cells()

    def _init_cells(self):
        for r in range(self.height):
            row = []
            for c in range(self.width):
                row.append(Cell(r, c))
            self.cells.append(row)

    def get_cell(self, row: int, col: int) -> Optional[Cell]:
        if 0 <= row < self.height and 0 <= col < self.width:
            return self.cells[row][col]
        return None

    def get_neighbors(self, cell: Cell) -> List[Cell]:
        neighbors = []
        directions = [(-1, 0, 'N', 'S'), (1, 0, 'S', 'N'), (0, 1, 'E', 'W'), (0, -1, 'W', 'E')]
        for dr, dc, dir_self, dir_neigh in directions:
            nr, nc = cell.row + dr, cell.col + dc
            neigh = self.get_cell(nr, nc)
            if neigh and not cell.has_wall(dir_self) and not neigh.has_wall(dir_neigh):
                neighbors.append(neigh)
        return neighbors

    def set_start_end(self):
        # Set start at (0,0), end at (height-1, width-1)
        self.start = self.get_cell(0, 0)
        self.end = self.get_cell(self.height - 1, self.width - 1)
        if self.start:
            self.start.remove_wall('N')  # Open north entrance
            self.start.remove_wall('W')  # Open west entrance
        if self.end:
            self.end.remove_wall('S')  # Open south exit
            self.end.remove_wall('E')  # Open east exit

    def reset_visited(self):
        for row in self.cells:
            for cell in row:
                cell.visited = False
                cell.step_num = 0
                cell.parent = None

    def get_path(self) -> List[Cell]:
        if not self.end or not self.end.parent:
            return []
        path = []
        current = self.end
        while current:
            path.append(current)
            current = current.parent
        return path[::-1]  # Reverse to start from start

    def __repr__(self):
        return f"Grid({self.width}x{self.height})"

