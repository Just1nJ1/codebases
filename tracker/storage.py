import json
from config import DATA_FILE
from tasks import Task
from habit import Habit

def load_data() -> tuple[list[Task], list[Habit]]:
    """
    Load tasks and habits from JSON file.
    Returns empty lists if file doesn't exist.
    """
    if not DATA_FILE.exists():
        return [], []
    
    try:
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
        
        tasks_data = data.get('tasks', [])
        habits_data = data.get('habits', [])
        
        tasks = [Task.from_dict(t) for t in tasks_data]
        habits = [Habit.from_dict(h) for h in habits_data]
        
        return tasks, habits
    except (json.JSONDecodeError, KeyError, ValueError) as e:
        print(f"Error loading data: {e}")
        return [], []

def save_data(tasks: list[Task], habits: list[Habit]) -> bool:
    """
    Save tasks and habits to JSON file.
    Returns True if successful.
    """
    try:
        data = {
            'tasks': [t.to_dict() for t in tasks],
            'habits': [h.to_dict() for h in habits]
        }
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving data: {e}")
        return False

