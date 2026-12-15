"""Safe JSON persistence for task records."""
import json
import os
from models.task import Task


class FileHandler:
    def __init__(self, filepath="data/tasks.json"):
        self.filepath = filepath

    def load_tasks(self):
        if not os.path.exists(self.filepath):
            return []
        try:
            with open(self.filepath, "r", encoding="utf-8") as file:
                raw = json.load(file)
            if not isinstance(raw, list):
                raise ValueError("The tasks file must contain a JSON list.")
            return [Task.from_dict(item) for item in raw]
        except (OSError, json.JSONDecodeError, TypeError, KeyError, ValueError) as exc:
            raise RuntimeError(f"Could not load tasks: {exc}") from exc

    def save_tasks(self, tasks):
        folder = os.path.dirname(self.filepath)
        if folder:
            os.makedirs(folder, exist_ok=True)
        temporary = self.filepath + ".tmp"
        try:
            with open(temporary, "w", encoding="utf-8") as file:
                json.dump([task.to_dict() for task in tasks], file,
                          ensure_ascii=False, indent=4)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, self.filepath)
        except OSError as exc:
            if os.path.exists(temporary):
                try:
                    os.remove(temporary)
                except OSError:
                    pass
            raise RuntimeError(f"Could not save tasks: {exc}") from exc
