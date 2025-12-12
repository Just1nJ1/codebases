#!/usr/bin/env python3
"""Main entry point for Maze Generator and Pathfinding Visualizer."""

import sys
from settings import MAZE_GENERATORS, PATHFINDERS, HEURISTICS
from stats import measure_maze_generation, measure_pathfinding
from visualizer import MazeVisualizer
from export import export_maze
from maze_generator import generate_maze
from pathfinding import find_path

def print_stats():
    """Print performance statistics."""
    print("=== Maze Generation Stats ===")
    for algo in MAZE_GENERATORS:
        stats = measure_maze_generation(algo)
        print(f"{algo.capitalize()}: {stats['avg_time_sec']:.4f}s for {stats['cells']} cells")

    print("\n=== Pathfinding Stats (on DFS maze) ===")
    for pf_algo in PATHFINDERS:
        h = 'manhattan' if pf_algo == 'astar' else None
        stats = measure_pathfinding(pf_algo, 'dfs', h)
        h_str = f" (heuristic: {stats['heuristic']})" if h else ""
        print(f"{pf_algo.capitalize()}{h_str}: {stats['avg_time_sec']:.4f}s, path length: {stats['path_length']}, found: {stats['path_found']}")

def main():
    # Print stats
    print_stats()
    
    # Create visualizer
    viz = MazeVisualizer()
    
    # Run visualization
    viz.run()
    
    # Export the final maze
    print("\nExporting maze...")
    export_maze(viz.grid)
    
    print("Done! Controls in viz: Space=pause, R=regenerate, P=pathfind A*, E=export, Q=quit")

if __name__ == "__main__":
    main()

