from datetime import datetime, date
from tasks import Task, Status, Priority
from habit import Habit, Frequency
from typing import Dict, Any

def task_statistics(tasks: list[Task]) -> Dict[str, Any]:
    """
    Generate statistics for tasks.
    """
    total_tasks = len(tasks)
    done_tasks = len([t for t in tasks if t.status == Status.DONE])
    todo_tasks = len([t for t in tasks if t.status == Status.TODO])
    in_progress_tasks = len([t for t in tasks if t.status == Status.IN_PROGRESS])
    
    now = datetime.now()
    overdue_tasks = len([
        t for t in tasks 
        if t.deadline and t.deadline < now and t.status != Status.DONE
    ])
    
    high_priority = len([t for t in tasks if t.priority == Priority.HIGH])
    
    completion_rate = (done_tasks / total_tasks * 100) if total_tasks > 0 else 0
    
    return {
        'total': total_tasks,
        'done': done_tasks,
        'todo': todo_tasks,
        'in_progress': in_progress_tasks,
        'overdue': overdue_tasks,
        'high_priority': high_priority,
        'completion_rate': round(completion_rate, 2)
    }

def habit_statistics(habits: list[Habit]) -> Dict[str, Any]:
    """
    Generate statistics for habits.
    Note: Accurate streak calculation requires completion history.
    This uses stored streak values.
    """
    total_habits = len(habits)
    total_streak = sum(h.streak for h in habits)
    daily_habits = len([h for h in habits if h.frequency == Frequency.DAILY])
    
    avg_streak = total_streak / total_habits if total_habits > 0 else 0
    
    return {
        'total': total_habits,
        'total_streak': total_streak,
        'daily_habits': daily_habits,
        'avg_streak': round(avg_streak, 2)
    }

def generate_report(tasks: list[Task], habits: list[Habit]) -> str:
    """
    Generate a text report of statistics.
    """
    task_stats = task_statistics(tasks)
    habit_stats = habit_statistics(habits)
    
    report = "=== Task and Habit Tracking Report ===\n\n"
    report += "TASKS:\n"
    for k, v in task_stats.items():
        report += f"  {k.replace('_', ' ').title()}: {v}\n"
    report += "\nHABITS:\n"
    for k, v in habit_stats.items():
        report += f"  {k.replace('_', ' ').title()}: {v}\n"
    
    return report

def update_habit_streak(habit: Habit, completed_today: bool, today: datetime) -> None:
    """
    Update habit streak based on completion today.
    This should be called when marking habit as completed.
    """
    if completed_today:
        if habit.last_completed and habit.last_completed.date() == today.date():
            habit.streak += 1
        else:
            habit.streak = 1
        habit.last_completed = today
    else:
        # Check if missed (simple: if last was yesterday for daily, etc.)
        # For now, reset if not completed today but last was previous days
        if habit.last_completed and (today - habit.last_completed).days > 1:
            if habit.frequency == Frequency.DAILY:
                habit.streak = 0
            # Add logic for weekly/monthly later

