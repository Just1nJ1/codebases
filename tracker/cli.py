from datetime import datetime
import os
from tasks import Task, Priority, Status
from habit import Habit, Frequency
from analytics import generate_report, update_habit_streak
from notifications import check_and_notify
from exporter import export_to_csv, export_to_html

def parse_datetime_input(prompt: str) -> datetime | None:
    """
    Parse user input for datetime in format YYYY-MM-DD [HH:MM].
    Returns None if no deadline or invalid.
    """
    inp = input(prompt).strip()
    if not inp or inp.lower() == 'none':
        return None
    try:
        if ' ' in inp:
            return datetime.strptime(inp, '%Y-%m-%d %H:%M')
        else:
            return datetime.strptime(inp, '%Y-%m-%d')
    except ValueError:
        print("Invalid date format. Using no deadline.")
        return None

def add_task(tasks: list[Task]) -> None:
    name = input("Task name: ").strip()
    if not name:
        print("Name required.")
        return
    description = input("Description (optional): ").strip()
    deadline = parse_datetime_input("Deadline (YYYY-MM-DD [HH:MM] or none): ")
    print("Priority: 1-Low, 2-Medium, 3-High")
    prio_inp = input("Choose (2 default): ").strip()
    priority = Priority.MEDIUM
    if prio_inp == '1':
        priority = Priority.LOW
    elif prio_inp == '3':
        priority = Priority.HIGH
    task = Task(name=name, description=description, deadline=deadline, priority=priority)
    tasks.append(task)
    print(f"Added task: {name}")

def view_tasks(tasks: list[Task]) -> None:
    if not tasks:
        print("No tasks.")
        return
    print("\nTasks:")
    for t in tasks:
        status = t.status.value.replace('_', ' ').title()
        prio = t.priority.value.title()
        dead = t.deadline.strftime('%Y-%m-%d %H:%M') if t.deadline else 'No'
        print(f"ID: {t.task_id[:8]} | {t.name} | {status} | {prio} | Deadline: {dead} | {t.description[:50]}...")

def edit_task(tasks: list[Task]) -> None:
    view_tasks(tasks)
    if not tasks:
        return
    task_id = input("Enter task ID prefix to edit: ").strip()
    for t in tasks:
        if task_id in t.task_id:
            print("1. Change name 2. Description 3. Deadline 4. Priority 5. Status")
            choice = input("Choose or q to cancel: ").strip()
            if choice == '1':
                t.name = input("New name: ").strip()
            elif choice == '2':
                t.description = input("New desc: ").strip()
            elif choice == '3':
                t.deadline = parse_datetime_input("New deadline: ")
            elif choice == '4':
                prio_inp = input("1-Low 2-Med 3-High: ").strip()
                if prio_inp == '1': t.priority = Priority.LOW
                elif prio_inp == '3': t.priority = Priority.HIGH
                # else medium
            elif choice == '5':
                stat_inp = input("1-Todo 2-In Progress 3-Done: ").strip()
                if stat_inp == '1': t.status = Status.TODO
                elif stat_inp == '2': t.status = Status.IN_PROGRESS
                elif stat_inp == '3': t.status = Status.DONE
            print("Updated.")
            return
    print("Task not found.")

def delete_task(tasks: list[Task]) -> None:
    view_tasks(tasks)
    if not tasks:
        return
    task_id = input("Enter task ID prefix to delete: ").strip()
    for i, t in enumerate(tasks):
        if task_id in t.task_id:
            confirm = input(f"Delete '{t.name}'? (y/n): ")
            if confirm.lower() == 'y':
                del tasks[i]
                print("Deleted.")
            return
    print("Not found.")

def add_habit(habits: list[Habit]) -> None:
    name = input("Habit name: ").strip()
    if not name:
        return
    print("Frequency: 1-Daily 2-Weekly 3-Monthly")
    freq_inp = input("Choose (1 default): ").strip()
    frequency = Frequency.DAILY
    if freq_inp == '2': frequency = Frequency.WEEKLY
    elif freq_inp == '3': frequency = Frequency.MONTHLY
    habit = Habit(name=name, frequency=frequency)
    habits.append(habit)
    print(f"Added habit: {name}")

def view_habits(habits: list[Habit]) -> None:
    if not habits:
        print("No habits.")
        return
    print("\nHabits:")
    for h in habits:
        last = h.last_completed.strftime('%Y-%m-%d') if h.last_completed else 'Never'
        print(f"ID: {h.habit_id[:8]} | {h.name} | {h.frequency.value.title()} | Streak: {h.streak} | Last: {last}")

def complete_habit(habits: list[Habit]) -> None:
    view_habits(habits)
    if not habits:
        return
    habit_id = input("Enter habit ID prefix to mark complete: ").strip()
    today = datetime.now()
    for h in habits:
        if habit_id in h.habit_id:
            update_habit_streak(h, True, today)
            print(f"Marked {h.name} complete. Streak: {h.streak}")
            return
    print("Not found.")

def edit_habit(habits: list[Habit]) -> None:
    # Similar to edit_task
    view_habits(habits)
    if not habits:
        return
    habit_id = input("Enter habit ID prefix to edit: ").strip()
    for h in habits:
        if habit_id in h.habit_id:
            print("1. Change name 2. Frequency")
            choice = input("Choose or q: ").strip()
            if choice == '1':
                h.name = input("New name: ").strip()
            elif choice == '2':
                freq_inp = input("1-Daily 2-Weekly 3-Monthly: ").strip()
                if freq_inp == '2': h.frequency = Frequency.WEEKLY
                elif freq_inp == '3': h.frequency = Frequency.MONTHLY
                # else daily
            print("Updated.")
            return
    print("Not found.")

def delete_habit(habits: list[Habit]) -> None:
    # Similar
    view_habits(habits)
    if not habits:
        return
    habit_id = input("Enter habit ID prefix to delete: ").strip()
    for i, h in enumerate(habits):
        if habit_id in h.habit_id:
            confirm = input(f"Delete '{h.name}'? (y/n): ")
            if confirm.lower() == 'y':
                del habits[i]
                print("Deleted.")
            return
    print("Not found.")

def view_statistics(tasks: list[Task], habits: list[Habit]) -> None:
    print(generate_report(tasks, habits))

def export_data(tasks: list[Task], habits: list[Habit]) -> None:
    print("1. CSV 2. HTML")
    choice = input("Choose (1): ").strip()
    if choice == '2':
        export_to_html(tasks, habits)
    else:
        export_to_csv(tasks, habits)

def main_ui_loop(tasks: list[Task], habits: list[Habit]) -> None:
    """
    Main CLI loop for the app.
    """
    check_and_notify(tasks, habits)
    
    while True:
        print("\n=== Task & Habit Tracker ===")
        print("1. Add Task")
        print("2. View Tasks")
        print("3. Edit Task")
        print("4. Delete Task")
        print("5. Add Habit")
        print("6. View Habits")
        print("7. Complete Habit")
        print("8. Edit Habit")
        print("9. Delete Habit")
        print("10. View Statistics")
        print("11. Export Data")
        print("0. Exit")
        
        choice = input("Choose: ").strip()
        
        if choice == '1':
            add_task(tasks)
        elif choice == '2':
            view_tasks(tasks)
        elif choice == '3':
            edit_task(tasks)
        elif choice == '4':
            delete_task(tasks)
        elif choice == '5':
            add_habit(habits)
        elif choice == '6':
            view_habits(habits)
        elif choice == '7':
            complete_habit(habits)
        elif choice == '8':
            edit_habit(habits)
        elif choice == '9':
            delete_habit(habits)
        elif choice == '10':
            view_statistics(tasks, habits)
        elif choice == '11':
            export_data(tasks, habits)
        elif choice == '0':
            break
        else:
            print("Invalid choice.")
        
        # Notify after actions? Or periodic.
        if input("Save and check notifications? (y/n): ").lower() == 'y':
            check_and_notify(tasks, habits)

