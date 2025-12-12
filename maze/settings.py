"""Settings for the Maze Generator and Pathfinding Visualizer.

Grid settings:
- WIDTH: Number of cells horizontally
- HEIGHT: Number of cells vertically
- CELL_SIZE: Pixel size of each cell in visualization

Colors (RGB tuples):
- WALL: Color for walls
- PATH: Color for pathfinding path
- START: Start cell color
- END: End cell color
- VISITED: Color for visited cells during algorithm
- BACKGROUND: Background color

Algorithm choices:
- Generators: List of available maze generators
- Pathfinders: List of available pathfinders

Visualization:
- DELAY: Delay between animation steps in ms
- SAVE_IMAGES: Whether to save animation frames
"""

# Grid settings
GRID_WIDTH = 20
GRID_HEIGHT = 20
CELL_SIZE = 30

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
PURPLE = (255, 0, 255)

WALL = BLACK
PATH = GREEN
START = RED
END = BLUE
VISITED = GRAY
BACKGROUND = WHITE

# Algorithms
MAZE_GENERATORS = ['dfs', 'prim', 'kruskal']
PATHFINDERS = ['bfs', 'astar', 'dijkstra']

# Heuristics for A*
HEURISTICS = ['manhattan', 'euclidean']

# Visualization
ANIMATION_DELAY = 0.05  # seconds
SAVE_FRAMES = False

# Export
EXPORT_FORMAT = 'png'  # or 'txt'

