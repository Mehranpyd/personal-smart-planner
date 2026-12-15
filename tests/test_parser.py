import unittest
from services.natural_language import NaturalLanguageParser

class ParserTests(unittest.TestCase):
    def setUp(self):
        self.parser = NaturalLanguageParser()

    def test_tomorrow_and_pm_time(self):
        result = self.parser.parse("Study Python tomorrow at 5 PM")
        self.assertEqual(result["title"], "Study Python")
        self.assertIsNotNone(result["due_date"])
        self.assertEqual(result["due_time"], "17:00")

    def test_24_hour_time(self):
        result = self.parser.parse("Submit report 18:30")
        self.assertEqual(result["title"], "Submit report")
        self.assertEqual(result["due_time"], "18:30")

    def test_empty_input(self):
        with self.assertRaises(ValueError):
            self.parser.parse("   ")

    def test_time_range(self):
        result = self.parser.parse("Study German tomorrow from 5 PM to 6 PM")
        self.assertEqual(result["start_time"], "17:00")
        self.assertEqual(result["end_time"], "18:00")
        self.assertEqual(result["title"], "Study German")


    def test_24_hour_time_range(self):
        result = self.parser.parse("Work shift 2026-12-20 from 09:00 to 13:00")
        self.assertEqual(result["due_date"], "2026-12-20")
        self.assertEqual(result["start_time"], "09:00")
        self.assertEqual(result["end_time"], "13:00")

    def test_range_without_from(self):
        result = self.parser.parse("Gym today 9:00 to 10:30 AM")
        self.assertEqual(result["start_time"], "09:00")
        self.assertEqual(result["end_time"], "10:30")

if __name__ == "__main__":
    unittest.main()
