#!/usr/bin/env python3
"""
Task and Habit Tracking App
CLI or GUI application to manage tasks and habits, with stats and reminders.
Run: python3 main.py
Choose mode after login.
"""

import sys
from auth import login
from storage import load_data, save_data
from cli import main_ui_loop
from gui import TrackerGUI

def main():
    print("Welcome to Task & Habit Tracker!")
    
    # Authentication
    if not login():
        print("Authentication failed. Exiting.")
        sys.exit(1)
    
    # Mode selection (default GUI)
    print("\nSelect mode:")
    print("1. CLI (text-based)")
    print("2. GUI (graphical interface with Tkinter) - default")
    mode_input = input("Enter choice (1 or 2, default 2): ").strip()
    if mode_input == '1':
        use_cli = True
    else:
        use_cli = False
    
    try:
        if use_cli:
            # CLI mode
            tasks, habits = load_data()
            print(f"Loaded {len(tasks)} tasks and {len(habits)} habits.")
            main_ui_loop(tasks, habits)
        else:
            # GUI mode
            print("Launching GUI...")
            app = TrackerGUI()
            app.run()
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if use_cli:
            # Save only for CLI
            if save_data(tasks, habits):
                print("Data saved successfully.")
            else:
                print("Warning: Failed to save data.")

if __name__ == "__main__":
    main()
