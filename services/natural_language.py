"""Rule-based English task parser using regular expressions."""
import re
from datetime import date, datetime, timedelta

class NaturalLanguageParser:
    RANGE_PATTERN = re.compile(
        r"\b(?:from\s*)?(\d{1,2})(?::([0-5]\d))?\s*(am|pm)?\s+to\s+(\d{1,2})(?::([0-5]\d))?\s*(am|pm)?\b", re.I)
    TIME_PATTERNS = [
        re.compile(r"\b(?:at\s*)?(\d{1,2})(?::([0-5]\d))?\s*(am|pm)\b", re.I),
        re.compile(r"\b(?:at\s*)?([01]?\d|2[0-3]):([0-5]\d)\b", re.I),
    ]

    @staticmethod
    def _to_24(hour, minute, suffix=None):
        hour, minute = int(hour), int(minute or 0)
        if suffix:
            suffix = suffix.lower()
            if not 1 <= hour <= 12:
                raise ValueError("Invalid 12-hour time.")
            hour = hour % 12 + (12 if suffix == "pm" else 0)
        if hour > 23 or minute > 59:
            raise ValueError("Invalid time.")
        return f"{hour:02d}:{minute:02d}"

    def parse(self, text):
        if not text or not text.strip():
            raise ValueError("Please enter a task.")
        remaining = text.strip()
        due_date = due_time = start_time = end_time = None
        today = date.today()
        for pattern, parsed_date in [
            (r"\bday after tomorrow\b", today + timedelta(days=2)),
            (r"\btomorrow\b", today + timedelta(days=1)),
            (r"\btoday\b", today),
        ]:
            if re.search(pattern, remaining, re.I):
                due_date = parsed_date.isoformat()
                remaining = re.sub(pattern, "", remaining, flags=re.I)
                break
        explicit = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", remaining)
        if explicit:
            try:
                due_date = datetime.strptime(explicit.group(1), "%Y-%m-%d").date().isoformat()
            except ValueError as exc:
                raise ValueError("Invalid date. Use YYYY-MM-DD.") from exc
            remaining = remaining.replace(explicit.group(1), "")
        range_match = self.RANGE_PATTERN.search(remaining)
        if range_match:
            h1, m1, s1, h2, m2, s2 = range_match.groups()
            # If AM/PM is specified only at the end, infer the first half-day.
            if not s1 and s2:
                s1 = s2
                if s2.lower() == "pm" and int(h1) < 12:
                    h1 = str(int(h1) + 12)
                elif s2.lower() == "am" and int(h1) == 12:
                    h1 = "0"
            elif not s1 and not s2 and (m1 is None or m2 is None):
                raise ValueError("For time ranges without minutes, specify AM or PM.")
            start_time = self._to_24(h1, m1, s1)
            end_time = self._to_24(h2, m2, s2)
            if end_time <= start_time:
                raise ValueError("End time must be later than start time.")
            due_time = start_time
            remaining = remaining[:range_match.start()] + " " + remaining[range_match.end():]
        else:
            for pattern in self.TIME_PATTERNS:
                match = pattern.search(remaining)
                if match:
                    groups = match.groups()
                    due_time = self._to_24(*groups)
                    remaining = remaining[:match.start()] + " " + remaining[match.end():]
                    break
        title = re.sub(r"\s+", " ", remaining).strip(" ,.-")
        if not title:
            raise ValueError("Could not identify a task title.")
        return {"title": title, "due_date": due_date, "due_time": due_time,
                "start_time": start_time, "end_time": end_time}
