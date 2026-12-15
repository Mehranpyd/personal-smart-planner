"""Validated task domain model."""
from dataclasses import dataclass, asdict
from datetime import date, datetime
from typing import Optional


@dataclass
class Task:
    title: str
    due_date: Optional[str] = None
    due_time: Optional[str] = None
    priority: str = "Medium"
    category: str = "General"
    completed: bool = False
    created_at: str = ""
    start_time: Optional[str] = None
    end_time: Optional[str] = None

    def __post_init__(self):
        if not isinstance(self.title, str):
            raise TypeError("Task title must be text.")
        self.title = self.title.strip()
        if not self.title:
            raise ValueError("Task title cannot be empty.")
        if self.priority not in {"Low", "Medium", "High"}:
            raise ValueError("Priority must be Low, Medium, or High.")
        if not isinstance(self.category, str):
            raise TypeError("Category must be text.")
        self.category = self.category.strip() or "General"
        if not isinstance(self.completed, bool):
            raise TypeError("Completed must be True or False.")
        if not self.created_at:
            self.created_at = datetime.now().isoformat(timespec="seconds")
        if self.due_date:
            date.fromisoformat(self.due_date)
        for field_name in ("due_time", "start_time", "end_time"):
            value = getattr(self, field_name)
            if value:
                datetime.strptime(value, "%H:%M")
        if bool(self.start_time) != bool(self.end_time):
            raise ValueError("Both start time and end time must be provided together.")
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValueError("End time must be later than start time.")
        if self.start_time and not self.due_time:
            self.due_time = self.start_time

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise TypeError("Each task record must be a JSON object.")
        allowed = cls.__dataclass_fields__.keys()
        return cls(**{key: value for key, value in data.items() if key in allowed})
