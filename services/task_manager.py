"""Application service: task operations, scheduling, and dashboard summaries."""
from datetime import date, timedelta
from models.task import Task


class TaskManager:
    def __init__(self, file_handler):
        self.file_handler = file_handler
        self.tasks = self.file_handler.load_tasks()

    def add_task(self, task):
        if not isinstance(task, Task):
            raise TypeError("Expected a Task object.")
        conflicts = self.find_conflicts(task)
        if conflicts:
            raise ValueError("Schedule conflict with: " + ", ".join(t.title for t in conflicts))
        self.tasks.append(task)
        try:
            self._save()
        except RuntimeError:
            self.tasks.pop()
            raise

    def delete_task(self, index):
        removed = self.tasks.pop(index)
        try:
            self._save()
        except RuntimeError:
            self.tasks.insert(index, removed)
            raise

    def update_task(self, index, **changes):
        current = self.tasks[index].to_dict()
        current.update(changes)
        updated = Task.from_dict(current)
        conflicts = self.find_conflicts(updated, exclude_index=index)
        if conflicts:
            raise ValueError("Schedule conflict with: " + ", ".join(t.title for t in conflicts))
        previous = self.tasks[index]
        self.tasks[index] = updated
        try:
            self._save()
        except RuntimeError:
            self.tasks[index] = previous
            raise

    def toggle_completed(self, index):
        self.tasks[index].completed = not self.tasks[index].completed
        try:
            self._save()
        except RuntimeError:
            self.tasks[index].completed = not self.tasks[index].completed
            raise

    def all_tasks(self):
        return list(self.tasks)

    def find_conflicts(self, candidate, exclude_index=None):
        """Return pending tasks whose same-day time intervals overlap candidate."""
        if not candidate.due_date or not candidate.start_time or not candidate.end_time:
            return []
        return [
            other for index, other in enumerate(self.tasks)
            if index != exclude_index and not other.completed
            and other.due_date == candidate.due_date
            and other.start_time and other.end_time
            and candidate.start_time < other.end_time
            and other.start_time < candidate.end_time
        ]

    def dashboard(self, today=None):
        today = today or date.today()
        today_text = today.isoformat()
        week_start = (today - timedelta(days=today.weekday())).isoformat()
        week_end = (today + timedelta(days=7)).isoformat()
        pending = [task for task in self.tasks if not task.completed]
        return {
            "total": len(self.tasks),
            "completed": len(self.tasks) - len(pending),
            "pending": len(pending),
            "today": [t for t in pending if t.due_date == today_text],
            "overdue": [t for t in pending if t.due_date and t.due_date < today_text],
            "upcoming": [t for t in pending if t.due_date and today_text < t.due_date <= week_end],
            "week_completed": sum(
                1 for t in self.tasks if t.completed and t.due_date
                and week_start <= t.due_date <= today_text
            ),
        }

    def _save(self):
        self.file_handler.save_tasks(self.tasks)
