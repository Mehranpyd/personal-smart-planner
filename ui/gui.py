"""Tkinter interface for the Personal Smart Planner."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from models.task import Task
from services.task_manager import TaskManager
from storage.file_handler import FileHandler
from services.natural_language import NaturalLanguageParser
from services.holiday_api import HolidayAPI

class ToDoApp:
    SUGGESTED_CATEGORIES = ["University", "German Learning", "Work", "Fitness", "Personal", "Travel", "General"]

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Personal Smart Planner — Berlin Student Life")
        self.root.geometry("1100x720")
        self.root.minsize(900, 620)
        try:
            self.manager = TaskManager(FileHandler())
        except RuntimeError as exc:
            messagebox.showerror("File error", str(exc))
            self.manager = TaskManager(FileHandler("data/recovered_tasks.json"))
        self.parser = NaturalLanguageParser()
        self.holiday_api = HolidayAPI()
        self._build_ui()
        self.refresh_tasks()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=14)
        main.pack(fill="both", expand=True)
        ttk.Label(main, text="Personal Smart Planner", font=("Arial", 20, "bold")).pack(anchor="w")
        ttk.Label(main, text="A simple planner for student life in Berlin. Enter tasks in English.").pack(anchor="w", pady=(2, 10))

        dashboard = ttk.LabelFrame(main, text="Dashboard", padding=8)
        dashboard.pack(fill="x", pady=(0, 10))
        self.dashboard_label = ttk.Label(dashboard, text="")
        self.dashboard_label.pack(anchor="w")
        self.dashboard_details = ttk.Label(dashboard, text="", justify="left")
        self.dashboard_details.pack(anchor="w", pady=(4, 0))

        entry_frame = ttk.LabelFrame(main, text="Add a task", padding=8)
        entry_frame.pack(fill="x")
        ttk.Label(entry_frame, text="Task (examples: Study German tomorrow from 5 PM to 6 PM | Submit assignment 2026-12-20 at 17:30)").pack(anchor="w")
        self.task_entry = ttk.Entry(entry_frame)
        self.task_entry.pack(fill="x", pady=5)
        self.task_entry.bind("<Return>", lambda _event: self.add_task())

        mode_row = ttk.Frame(entry_frame)
        mode_row.pack(fill="x", pady=(2, 5))
        ttk.Label(mode_row, text="Scheduling method:").pack(side="left")
        self.input_mode_var = tk.StringVar(value="Natural Language")
        self.mode_box = ttk.Combobox(
            mode_row, textvariable=self.input_mode_var,
            values=["Natural Language", "Manual Date & Time"],
            state="readonly", width=22
        )
        self.mode_box.pack(side="left", padx=6)
        self.mode_box.bind("<<ComboboxSelected>>", self._update_input_mode)

        self.manual_frame = ttk.LabelFrame(entry_frame, text="Manual scheduling", padding=6)
        date_row = ttk.Frame(self.manual_frame)
        date_row.pack(fill="x", pady=2)
        ttk.Label(date_row, text="Date:").pack(side="left")
        today = date.today()
        self.year_var = tk.StringVar()
        self.month_var = tk.StringVar()
        self.day_var = tk.StringVar()
        self.year_box = ttk.Combobox(date_row, textvariable=self.year_var,
            values=[str(year) for year in range(today.year, today.year + 6)],
            state="readonly", width=7)
        self.month_box = ttk.Combobox(date_row, textvariable=self.month_var,
            values=[f"{month:02d}" for month in range(1, 13)],
            state="readonly", width=5)
        self.day_box = ttk.Combobox(date_row, textvariable=self.day_var,
            values=[f"{day:02d}" for day in range(1, 32)],
            state="readonly", width=5)
        self.year_box.pack(side="left", padx=(8, 3))
        self.month_box.pack(side="left", padx=3)
        self.day_box.pack(side="left", padx=3)
        ttk.Label(date_row, text="(YYYY / MM / DD)").pack(side="left", padx=5)

        time_row = ttk.Frame(self.manual_frame)
        time_row.pack(fill="x", pady=2)
        time_values = [f"{hour:02d}:{minute:02d}"
                       for hour in range(24) for minute in (0, 15, 30, 45)]
        ttk.Label(time_row, text="Start:").pack(side="left")
        self.start_var = tk.StringVar()
        self.start_box = ttk.Combobox(time_row, textvariable=self.start_var,
            values=time_values, state="readonly", width=9)
        self.start_box.pack(side="left", padx=(8, 12))
        ttk.Label(time_row, text="End:").pack(side="left")
        self.end_var = tk.StringVar()
        self.end_box = ttk.Combobox(time_row, textvariable=self.end_var,
            values=time_values, state="readonly", width=9)
        self.end_box.pack(side="left", padx=8)
        self.manual_frame.pack_forget()

        controls = ttk.Frame(entry_frame)
        controls.pack(fill="x")
        ttk.Label(controls, text="Priority:").pack(side="left")
        self.priority_var = tk.StringVar(value="Medium")
        ttk.Combobox(controls, textvariable=self.priority_var, values=["Low", "Medium", "High"], state="readonly", width=10).pack(side="left", padx=5)
        ttk.Label(controls, text="Category:").pack(side="left", padx=(12, 0))
        self.category_var = tk.StringVar(value="University")
        self.category_box = ttk.Combobox(controls, textvariable=self.category_var, values=self.SUGGESTED_CATEGORIES, state="normal", width=20)
        self.category_box.pack(side="left", padx=5)
        ttk.Label(controls, text="(choose or type your own)").pack(side="left")
        ttk.Button(controls, text="Add task", command=self.add_task).pack(side="right")

        filters = ttk.Frame(main)
        filters.pack(fill="x", pady=8)
        ttk.Label(filters, text="View:").pack(side="left")
        self.filter_var = tk.StringVar(value="All")
        self.filter_box = ttk.Combobox(filters, textvariable=self.filter_var,
            values=["All", "Today", "Overdue", "Upcoming 7 days", "Pending", "Completed"],
            state="readonly", width=18)
        self.filter_box.pack(side="left", padx=5)
        self.filter_box.bind("<<ComboboxSelected>>", lambda _e: self.refresh_tasks())
        ttk.Button(filters, text="Complete / Undo", command=self.toggle_selected).pack(side="right", padx=4)
        ttk.Button(filters, text="Delete", command=self.delete_selected).pack(side="right", padx=4)

        columns = ("title", "date", "start", "end", "priority", "category", "status")
        self.tree = ttk.Treeview(main, columns=columns, show="headings", selectmode="browse")
        headings = {"title":"Task", "date":"Date", "start":"Start", "end":"End",
                    "priority":"Priority", "category":"Category", "status":"Status"}
        widths = {"title":300, "date":100, "start":65, "end":65, "priority":80, "category":150, "status":90}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="w")
        self.tree.pack(fill="both", expand=True)

        bottom = ttk.Frame(main)
        bottom.pack(fill="x", pady=(8, 0))
        ttk.Button(bottom, text="German public holidays", command=self.show_holidays).pack(side="right")
        ttk.Label(bottom, text="Tip: time ranges are checked for overlapping schedules.").pack(side="left")

    def _update_input_mode(self, _event=None):
        if self.input_mode_var.get() == "Manual Date & Time":
            self.manual_frame.pack(fill="x", pady=(2, 5), before=self.manual_frame.master.winfo_children()[-1])
        else:
            self.manual_frame.pack_forget()

    def add_task(self):
        try:
            if self.input_mode_var.get() == "Manual Date & Time":
                title = self.task_entry.get().strip()
                if not title:
                    raise ValueError("Please enter a task title.")
                if not all((self.year_var.get(), self.month_var.get(), self.day_var.get(),
                            self.start_var.get(), self.end_var.get())):
                    raise ValueError("Please select a date, start time, and end time.")
                due_date = date(int(self.year_var.get()), int(self.month_var.get()),
                                int(self.day_var.get())).isoformat()
                parsed = {
                    "title": title,
                    "due_date": due_date,
                    "due_time": self.start_var.get(),
                    "start_time": self.start_var.get(),
                    "end_time": self.end_var.get(),
                }
            else:
                parsed = self.parser.parse(self.task_entry.get())

            task = Task(title=parsed["title"], due_date=parsed["due_date"],
                        due_time=parsed["due_time"], start_time=parsed["start_time"],
                        end_time=parsed["end_time"], priority=self.priority_var.get(),
                        category=self.category_var.get().strip() or "General")
            self.manager.add_task(task)
            self.task_entry.delete(0, tk.END)
            self.refresh_tasks()
        except (ValueError, TypeError, RuntimeError) as exc:
            messagebox.showerror("Could not add task", str(exc))

    def _selected_index(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select a task", "Please select a task first.")
            return None
        return int(selected[0])

    def delete_selected(self):
        index = self._selected_index()
        if index is None:
            return
        if messagebox.askyesno("Confirm deletion", "Delete the selected task?"):
            try:
                self.manager.delete_task(index)
                self.refresh_tasks()
            except (IndexError, RuntimeError) as exc:
                messagebox.showerror("Error", str(exc))

    def toggle_selected(self):
        index = self._selected_index()
        if index is None:
            return
        try:
            self.manager.toggle_completed(index)
            self.refresh_tasks()
        except (IndexError, RuntimeError) as exc:
            messagebox.showerror("Error", str(exc))

    def refresh_tasks(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        tasks = self.manager.all_tasks()
        view = self.filter_var.get()
        today = date.today().isoformat()
        for index, task in enumerate(tasks):
            if view == "Today" and task.due_date != today: continue
            if view == "Overdue" and not (task.due_date and task.due_date < today and not task.completed): continue
            if view == "Upcoming 7 days" and not (task.due_date and today < task.due_date <= (date.today().fromordinal(date.today().toordinal()+7)).isoformat() and not task.completed): continue
            if view == "Pending" and task.completed: continue
            if view == "Completed" and not task.completed: continue
            self.tree.insert("", "end", iid=str(index), values=(
                task.title, task.due_date or "—", task.start_time or task.due_time or "—",
                task.end_time or "—", task.priority, task.category,
                "Completed" if task.completed else "Pending"))
        stats = self.manager.dashboard()
        self.dashboard_label.config(text=f"Total: {stats['total']}   |   Pending: {stats['pending']}   |   Completed: {stats['completed']}   |   Completed (due this week): {stats['week_completed']}")
        self.dashboard_details.config(text=f"Today: {len(stats['today'])} pending   |   Overdue: {len(stats['overdue'])}   |   Upcoming 7 days: {len(stats['upcoming'])}")

    def show_holidays(self):
        year = date.today().year
        try:
            holidays = self.holiday_api.get_public_holidays(year, "DE")
            berlin = [item for item in holidays if item.get("global") is True or "DE-BE" in (item.get("counties") or [])]
            lines = [f'{item.get("date", "")} — {item.get("localName", item.get("name", "Holiday"))}' for item in berlin]
            messagebox.showinfo(f"Berlin public holidays — {year}", "\n".join(lines) or "No Berlin holidays returned.")
        except (ValueError, RuntimeError) as exc:
            messagebox.showerror("API error", str(exc))

    def run(self):
        self.root.mainloop()
