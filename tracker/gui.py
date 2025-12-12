import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
from tasks import Task, Priority, Status
from habit import Habit, Frequency
from storage import load_data, save_data
from analytics import generate_report, update_habit_streak
from notifications import check_and_notify, check_due_tasks, check_habits_today
from exporter import export_to_csv, export_to_html
from config import EXPORT_DIR

def parse_datetime_gui(input_str):
    if not input_str or input_str.lower() == 'none':
        return None
    try:
        if ' ' in input_str:
            return datetime.strptime(input_str, '%Y-%m-%d %H:%M')
        return datetime.strptime(input_str, '%Y-%m-%d')
    except ValueError:
        return None

class TrackerGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Task & Habit Tracker - GUI")
        self.root.geometry("900x700")
        
        self.tasks = []
        self.habits = []
        
        self.load_data()
        
        self.setup_ui()
        
        # Periodic notifications check every 60 seconds
        self.check_notifications()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.root.mainloop()
    
    def load_data(self):
        self.tasks, self.habits = load_data()
    
    def save_data(self):
        if save_data(self.tasks, self.habits):
            messagebox.showinfo("Save", "Data saved successfully!")
    
    def setup_ui(self):
        # Notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tasks tab
        self.tasks_frame = ttk.Frame(notebook)
        notebook.add(self.tasks_frame, text="Tasks")
        
        # Tasks treeview
        columns = ("ID", "Name", "Status", "Priority", "Deadline", "Description", "Created")
        self.tasks_tree = ttk.Treeview(self.tasks_frame, columns=columns, show="headings", height=15)
        for col in columns:
            self.tasks_tree.heading(col, text=col)
            self.tasks_tree.column(col, width=100)
        self.tasks_tree.pack(fill=tk.BOTH, expand=True)
        
        # Bind double click to edit
        self.tasks_tree.bind("<Double-1>", self.on_task_double_click)
        
        # Tasks buttons
        tasks_btn_frame = ttk.Frame(self.tasks_frame)
        tasks_btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(tasks_btn_frame, text="Add Task", command=self.add_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(tasks_btn_frame, text="Edit Selected", command=self.edit_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(tasks_btn_frame, text="Delete Selected", command=self.delete_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(tasks_btn_frame, text="Refresh", command=self.refresh_tasks).pack(side=tk.RIGHT, padx=5)
        
        # Habits tab
        self.habits_frame = ttk.Frame(notebook)
        notebook.add(self.habits_frame, text="Habits")
        
        h_columns = ("ID", "Name", "Frequency", "Streak", "Last Completed", "Created")
        self.habits_tree = ttk.Treeview(self.habits_frame, columns=h_columns, show="headings", height=15)
        for col in h_columns:
            self.habits_tree.heading(col, text=col)
            self.habits_tree.column(col, width=100)
        self.habits_tree.pack(fill=tk.BOTH, expand=True)
        
        self.habits_tree.bind("<Double-1>", self.on_habit_double_click)
        
        habits_btn_frame = ttk.Frame(self.habits_frame)
        habits_btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(habits_btn_frame, text="Add Habit", command=self.add_habit).pack(side=tk.LEFT, padx=5)
        ttk.Button(habits_btn_frame, text="Complete Selected", command=self.complete_habit).pack(side=tk.LEFT, padx=5)
        ttk.Button(habits_btn_frame, text="Edit Selected", command=self.edit_habit).pack(side=tk.LEFT, padx=5)
        ttk.Button(habits_btn_frame, text="Delete Selected", command=self.delete_habit).pack(side=tk.LEFT, padx=5)
        ttk.Button(habits_btn_frame, text="Refresh", command=self.refresh_habits).pack(side=tk.RIGHT, padx=5)
        
        # Statistics tab
        stats_frame = ttk.Frame(notebook)
        notebook.add(stats_frame, text="Statistics")
        
        self.stats_text = tk.Text(stats_frame, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(stats_frame, orient=tk.VERTICAL, command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=scrollbar.set)
        self.stats_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        stats_btn_frame = ttk.Frame(stats_frame)
        stats_btn_frame.pack(fill=tk.X)
        ttk.Button(stats_btn_frame, text="Refresh Stats", command=self.refresh_stats).pack(side=tk.LEFT)
        ttk.Button(stats_btn_frame, text="Save Data", command=self.save_data).pack(side=tk.LEFT)
        
        # Export tab
        export_frame = ttk.Frame(notebook)
        notebook.add(export_frame, text="Export")
        
        ttk.Label(export_frame, text="Export options:", font=("Arial", 12)).pack(pady=20)
        ttk.Button(export_frame, text="Export to CSV", command=lambda: self.export_data('csv')).pack(pady=10)
        ttk.Button(export_frame, text="Export to HTML", command=lambda: self.export_data('html')).pack(pady=10)
        ttk.Label(export_frame, text="Files saved to exports/ directory").pack(pady=20)
        
        # Menu bar
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Save", command=self.save_data)
        file_menu.add_command(label="Load", command=self.load_data)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.about)
        
        self.refresh_all()
    
    def refresh_all(self):
        self.refresh_tasks()
        self.refresh_habits()
        self.refresh_stats()
    
    def refresh_tasks(self):
        self.tasks_tree.delete(*self.tasks_tree.get_children())
        for task in self.tasks:
            deadline_str = task.deadline.strftime('%Y-%m-%d %H:%M') if task.deadline else 'No deadline'
            created_str = task.created_at.strftime('%Y-%m-%d')
            self.tasks_tree.insert('', tk.END, values=(
                task.task_id[:8],
                task.name,
                task.status.value.replace('_', ' ').title(),
                task.priority.value.title(),
                deadline_str,
                task.description[:30] + '...' if len(task.description) > 30 else task.description,
                created_str
            ))
    
    def refresh_habits(self):
        self.habits_tree.delete(*self.habits_tree.get_children())
        for habit in self.habits:
            last_str = habit.last_completed.strftime('%Y-%m-%d') if habit.last_completed else 'Never'
            created_str = habit.created_at.strftime('%Y-%m-%d')
            self.habits_tree.insert('', tk.END, values=(
                habit.habit_id[:8],
                habit.name,
                habit.frequency.value.title(),
                habit.streak,
                last_str,
                created_str
            ))
    
    def refresh_stats(self):
        report = generate_report(self.tasks, self.habits)
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, report)
    
    # Dialogs for add/edit - simple for now using simpledialog
    def add_task(self):
        name = simpledialog.askstring("Add Task", "Task Name:")
        if not name:
            return
        description = simpledialog.askstring("Description", "Description (optional):", initialvalue="")
        deadline_str = simpledialog.askstring("Deadline", "Deadline (YYYY-MM-DD HH:MM or empty):")
        deadline = parse_datetime_gui(deadline_str)
        
        prio_str = simpledialog.askstring("Priority", "low/medium/high (default medium):", initialvalue="medium").lower()
        priority = Priority.MEDIUM
        if prio_str == 'low':
            priority = Priority.LOW
        elif prio_str == 'high':
            priority = Priority.HIGH
        
        task = Task(name=name, description=description or "", deadline=deadline, priority=priority)
        self.tasks.append(task)
        self.refresh_tasks()
        self.save_data()
        messagebox.showinfo("Success", "Task added!")
    
    def edit_task(self):
        selected = self.tasks_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a task to edit.")
            return
        item = self.tasks_tree.item(selected[0])
        task_id_short = item['values'][0]
        task = next((t for t in self.tasks if t.task_id.startswith(task_id_short)), None)
        if not task:
            return
        
        # Simple edit - update name for demo, extend as needed
        new_name = simpledialog.askstring("Edit Task", "New Name:", initialvalue=task.name)
        if new_name:
            task.name = new_name
            self.refresh_tasks()
            self.save_data()
            messagebox.showinfo("Success", "Task updated!")
    
    def delete_task(self):
        selected = self.tasks_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a task to delete.")
            return
        item = self.tasks_tree.item(selected[0])
        task_id_short = item['values'][0]
        task = next((t for t in self.tasks if t.task_id.startswith(task_id_short)), None)
        if task and messagebox.askyesno("Confirm", f"Delete '{task.name}'?"):
            self.tasks.remove(task)
            self.refresh_tasks()
            self.save_data()
            messagebox.showinfo("Success", "Task deleted!")
    
    def on_task_double_click(self, event):
        self.edit_task()
    
    # Similar methods for habits
    def add_habit(self):
        name = simpledialog.askstring("Add Habit", "Habit Name:")
        if not name:
            return
        freq_str = simpledialog.askstring("Frequency", "daily/weekly/monthly (default daily):", initialvalue="daily").lower()
        frequency = Frequency.DAILY
        if freq_str == 'weekly':
            frequency = Frequency.WEEKLY
        elif freq_str == 'monthly':
            frequency = Frequency.MONTHLY
        
        habit = Habit(name=name, frequency=frequency)
        self.habits.append(habit)
        self.refresh_habits()
        self.save_data()
        messagebox.showinfo("Success", "Habit added!")
    
    def complete_habit(self):
        selected = self.habits_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a habit to complete.")
            return
        item = self.habits_tree.item(selected[0])
        habit_id_short = item['values'][0]
        habit = next((h for h in self.habits if h.habit_id.startswith(habit_id_short)), None)
        if habit:
            today = datetime.now()
            update_habit_streak(habit, True, today)
            self.refresh_habits()
            self.save_data()
            messagebox.showinfo("Success", f"Habit '{habit.name}' completed! Streak: {habit.streak}")
    
    def edit_habit(self):
        selected = self.habits_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a habit to edit.")
            return
        item = self.habits_tree.item(selected[0])
        habit_id_short = item['values'][0]
        habit = next((h for h in self.habits if h.habit_id.startswith(habit_id_short)), None)
        if not habit:
            return
        
        new_name = simpledialog.askstring("Edit Habit", "New Name:", initialvalue=habit.name)
        if new_name:
            habit.name = new_name
            self.refresh_habits()
            self.save_data()
            messagebox.showinfo("Success", "Habit updated!")
    
    def delete_habit(self):
        selected = self.habits_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a habit to delete.")
            return
        item = self.habits_tree.item(selected[0])
        habit_id_short = item['values'][0]
        habit = next((h for h in self.habits if h.habit_id.startswith(habit_id_short)), None)
        if habit and messagebox.askyesno("Confirm", f"Delete '{habit.name}'?"):
            self.habits.remove(habit)
            self.refresh_habits()
            self.save_data()
            messagebox.showinfo("Success", "Habit deleted!")
    
    def on_habit_double_click(self, event):
        self.edit_habit()
    
    def export_data(self, fmt):
        try:
            if fmt == 'csv':
                path = export_to_csv(self.tasks, self.habits)
            else:
                path = export_to_html(self.tasks, self.habits)
            messagebox.showinfo("Export Success", f"Exported to {path}")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))
    
    def check_notifications(self):
        due_tasks = check_due_tasks(self.tasks)
        due_habits = check_habits_today(self.habits)
        
        if due_tasks:
            messagebox.showwarning("Due Tasks", f"{len(due_tasks)} tasks are due/overdue!")
        if due_habits:
            messagebox.showwarning("Habit Reminders", f"{len(due_habits)} habits need attention today!")
        
        # Also console notify
        check_and_notify(self.tasks, self.habits)
        
        # Schedule next check
        self.root.after(60000, self.check_notifications)  # 1 min
    
    def about(self):
        messagebox.showinfo("About", "Task & Habit Tracker GUI\nVersion 1.0\nBuilt with Tkinter")
    
    def on_closing(self):
        if messagebox.askokcancel("Quit", "Save data and quit?"):
            self.save_data()
            self.root.destroy()
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = TrackerGUI()
    app.run()

