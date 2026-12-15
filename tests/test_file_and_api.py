import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import requests
from services.holiday_api import HolidayAPI
from storage.file_handler import FileHandler
from models.task import Task


class FileHandlerTests(unittest.TestCase):
    def test_round_trip_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "tasks.json")
            handler = FileHandler(path)
            original = Task("Read", due_date="2026-12-20", start_time="10:00",
                            end_time="11:00", category="Custom")
            handler.save_tasks([original])
            loaded = handler.load_tasks()
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].category, "Custom")
            self.assertEqual(loaded[0].start_time, "10:00")

    def test_load_legacy_json_without_new_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "tasks.json")
            with open(path, "w", encoding="utf-8") as file:
                json.dump([{"title": "Old task", "priority": "Medium",
                            "category": "General", "completed": False}], file)
            loaded = FileHandler(path).load_tasks()
            self.assertEqual(loaded[0].title, "Old task")
            self.assertIsNone(loaded[0].start_time)


class HolidayAPITests(unittest.TestCase):
    @patch("services.holiday_api.requests.get")
    def test_successful_request(self, mock_get):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = [{"date": "2026-01-01", "global": True}]
        mock_get.return_value = response
        result = HolidayAPI().get_public_holidays(2026, "DE")
        self.assertEqual(result[0]["date"], "2026-01-01")
        mock_get.assert_called_once()

    @patch("services.holiday_api.requests.get", side_effect=requests.Timeout("timeout"))
    def test_network_error_is_reported(self, _mock_get):
        with self.assertRaisesRegex(RuntimeError, "Holiday service is unavailable"):
            HolidayAPI().get_public_holidays(2026, "DE")

    def test_invalid_year_is_rejected(self):
        with self.assertRaises(ValueError):
            HolidayAPI().get_public_holidays(1800, "DE")


if __name__ == "__main__":
    unittest.main()
