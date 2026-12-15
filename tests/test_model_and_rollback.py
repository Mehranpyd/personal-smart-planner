import os
import tempfile
import unittest

from models.task import Task
from services.task_manager import TaskManager
from storage.file_handler import FileHandler


class FailingFileHandler:
    def load_tasks(self):
        return []

    def save_tasks(self, tasks):
        raise RuntimeError("simulated disk failure")


class TaskModelTests(unittest.TestCase):
    def test_rejects_empty_title(self):
        with self.assertRaises(ValueError):
            Task("   ")

    def test_rejects_incomplete_time_range(self):
        with self.assertRaisesRegex(ValueError, "Both start time"):
            Task("Study", due_date="2026-12-20", start_time="10:00")

    def test_rejects_end_before_start(self):
        with self.assertRaises(ValueError):
            Task("Study", due_date="2026-12-20", start_time="12:00", end_time="11:00")


class TransactionSafetyTests(unittest.TestCase):
    def test_add_rolls_back_memory_when_save_fails(self):
        manager = TaskManager(FailingFileHandler())
        with self.assertRaises(RuntimeError):
            manager.add_task(Task("Study"))
        self.assertEqual(manager.all_tasks(), [])

    def test_toggle_rolls_back_when_save_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            manager = TaskManager(FileHandler(os.path.join(folder, "tasks.json")))
            manager.add_task(Task("Study"))
            manager.file_handler = FailingFileHandler()
            with self.assertRaises(RuntimeError):
                manager.toggle_completed(0)
            self.assertFalse(manager.all_tasks()[0].completed)


if __name__ == "__main__":
    unittest.main()
