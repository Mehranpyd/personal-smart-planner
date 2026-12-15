import os
import tempfile
import unittest
from datetime import date, timedelta
from storage.file_handler import FileHandler
from models.task import Task
from services.task_manager import TaskManager

class TaskManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.manager = TaskManager(FileHandler(os.path.join(self.temp.name, "tasks.json")))

    def tearDown(self):
        self.temp.cleanup()

    def test_add_and_persist_new_fields(self):
        task = Task("Study", due_date="2026-12-20", start_time="10:00", end_time="11:00", category="My own category")
        self.manager.add_task(task)
        loaded = TaskManager(FileHandler(os.path.join(self.temp.name, "tasks.json")))
        self.assertEqual(loaded.all_tasks()[0].category, "My own category")
        self.assertEqual(loaded.all_tasks()[0].end_time, "11:00")

    def test_detect_overlap(self):
        self.manager.add_task(Task("Lecture", due_date="2026-12-20", start_time="10:00", end_time="11:00"))
        with self.assertRaisesRegex(ValueError, "Schedule conflict"):
            self.manager.add_task(Task("Appointment", due_date="2026-12-20", start_time="10:30", end_time="11:30"))

    def test_adjacent_events_do_not_conflict(self):
        self.manager.add_task(Task("Lecture", due_date="2026-12-20", start_time="10:00", end_time="11:00"))
        self.manager.add_task(Task("Study", due_date="2026-12-20", start_time="11:00", end_time="12:00"))
        self.assertEqual(len(self.manager.all_tasks()), 2)

    def test_dashboard_counts(self):
        today = date.today().isoformat()
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        self.manager.add_task(Task("Today", due_date=today))
        self.manager.add_task(Task("Late", due_date=yesterday))
        stats = self.manager.dashboard()
        self.assertEqual(len(stats["today"]), 1)
        self.assertEqual(len(stats["overdue"]), 1)

if __name__ == "__main__":
    unittest.main()
