import subprocess
from datetime import datetime, date
from config import NOTIFY_CMD, NOTIFY_TIMEOUT
from tasks import Task, Status
from habit import Habit

def check_due_tasks(tasks: list[Task]) -> list[Task]:
    """
    Check for tasks that are due or overdue and not done.
    """
    now = datetime.now()
    due_tasks = [
        t for t in tasks
        if t.deadline and t.deadline <= now and t.status != Status.DONE
    ]
    return due_tasks

def check_habits_today(habits: list[Habit]) -> list[Habit]:
    """
    Check for habits that should be completed today (simple: not completed today).
    Enhance for frequency later.
    """
    today = date.today()
    uncompleted_habits = [
        h for h in habits
        if not h.last_completed or h.last_completed.date() != today
    ]
    return uncompleted_habits

def send_notification(title: str, message: str) -> None:
    """
    Send desktop notification if possible, always print.
    """
    print(f"🚨 {title}: {message}")
    
    try:
        subprocess.run(
            [NOTIFY_CMD, title, message, f"--timeout={NOTIFY_TIMEOUT}"],
            check=False,
            capture_output=True
        )
    except FileNotFoundError:
        # notify-send not available, just print
        pass
    except Exception as e:
        print(f"Failed to send notification: {e}")

def check_and_notify(tasks: list[Task], habits: list[Habit]) -> None:
    """
    Check due items and send reminders.
    """
    due_tasks = check_due_tasks(tasks)
    for task in due_tasks:
        send_notification("Task Due/Overdue", f"'{task.name}' - Deadline: {task.deadline}")
    
    due_habits = check_habits_today(habits)
    for habit in due_habits:
        send_notification("Habit Reminder", f"Time to complete '{habit.name}'!")

