import csv
from datetime import datetime
from config import EXPORT_DIR
from tasks import Task, Status, Priority
from habit import Habit, Frequency

def export_to_csv(tasks: list[Task], habits: list[Habit], filename: str = None) -> str:
    """
    Export tasks and habits to CSV file.
    Returns the path to the created file.
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = EXPORT_DIR / f"tasks_habits_{timestamp}.csv"
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Type', 'Name', 'Description/Frequency', 'Deadline/Streak', 'Priority/Last Completed', 'Status/Habit ID', 'Created At'])
        
        for task in tasks:
            deadline_str = task.deadline.isoformat() if task.deadline else ''
            created_str = task.created_at.isoformat()
            writer.writerow([
                'Task',
                task.name,
                task.description,
                deadline_str,
                task.priority.value,
                task.status.value,
                created_str
            ])
        
        for habit in habits:
            last_str = habit.last_completed.isoformat() if habit.last_completed else ''
            created_str = habit.created_at.isoformat()
            writer.writerow([
                'Habit',
                habit.name,
                habit.frequency.value,
                habit.streak,
                last_str,
                habit.habit_id,
                created_str
            ])
    
    print(f"Exported to CSV: {filename}")
    return str(filename)

def export_to_html(tasks: list[Task], habits: list[Habit], filename: str = None) -> str:
    """
    Export tasks and habits to basic HTML file.
    Returns the path to the created file.
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = EXPORT_DIR / f"tasks_habits_{timestamp}.html"
    
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Tasks and Habits Export</title>
    <style>
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
    </style>
</head>
<body>
    <h1>Tasks and Habits Report</h1>
    <table>
        <tr>
            <th>Type</th>
            <th>Name</th>
            <th>Description / Frequency</th>
            <th>Deadline / Streak</th>
            <th>Priority / Last Completed</th>
            <th>Status / ID</th>
            <th>Created At</th>
        </tr>"""
    
    for task in tasks:
        deadline_str = task.deadline.isoformat() if task.deadline else 'No deadline'
        created_str = task.created_at.strftime('%Y-%m-%d %H:%M')
        html += f"""
        <tr>
            <td>Task</td>
            <td>{task.name}</td>
            <td>{task.description}</td>
            <td>{deadline_str}</td>
            <td>{task.priority.value}</td>
            <td>{task.status.value}</td>
            <td>{created_str}</td>
        </tr>"""
    
    for habit in habits:
        last_str = habit.last_completed.strftime('%Y-%m-%d') if habit.last_completed else 'Never'
        created_str = habit.created_at.strftime('%Y-%m-%d %H:%M')
        html += f"""
        <tr>
            <td>Habit</td>
            <td>{habit.name}</td>
            <td>{habit.frequency.value}</td>
            <td>{habit.streak}</td>
            <td>{last_str}</td>
            <td>{habit.habit_id[:8]}...</td>
            <td>{created_str}</td>
        </tr>"""
    
    html += """
    </table>
</body>
</html>"""
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"Exported to HTML: {filename}")
    return str(filename)

