# Personal Smart Planner — Berlin Student Life

A Python desktop planner for organising university, German learning, work, fitness, and personal activities.

## Features
- English natural-language task entry using regular expressions.
- Relative dates (`today`, `tomorrow`, `day after tomorrow`) and ISO dates (`YYYY-MM-DD`).
- 12-hour and 24-hour times, including time ranges.
- Suggested categories and user-defined categories.
- Priority levels, completion/undo, deletion, and JSON persistence.
- Same-day overlapping interval detection; adjacent intervals are permitted.
- Dashboard and filters for today, overdue, upcoming, pending, and completed tasks.
- German public-holiday lookup through the Nager.Date API, filtered to nationwide and Berlin holidays using the API's `global` and `counties` fields.

## Project structure
```text
models/       Domain model (Task)
services/     Business logic, natural-language parser, API client
storage/      JSON persistence
ui/           Tkinter graphical interface
tests/        Automated unit tests
data/         Local task data
main.py       Application entry point
```

## Requirements and run
- Python 3.9+
- `requests`
- Tkinter (usually included with standard Python installations)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

## Run tests
```bash
python3 -m unittest discover -s tests -v
```

Tests use temporary files and mocked HTTP responses; the suite does not require a live API connection.

## Example inputs
- `Study German tomorrow from 5 PM to 6 PM`
- `Work shift 2026-12-20 from 09:00 to 13:00`
- `Submit assignment today at 17:30`
- `Buy groceries tomorrow`

For interval-conflict detection, a task needs a date and both a start and end time. Single-time tasks are still supported but do not reserve a time interval. The parser is rule-based and supports the documented English patterns; it is not a general-purpose AI language model.

## Data compatibility
Task records are stored in `data/tasks.json`. Optional start/end fields are backward-compatible with older records. Back up this file before moving or deleting a project copy.

## External API
Nager.Date public holidays:
`https://date.nager.at/api/v3/PublicHolidays/{year}/{countryCode}`

The application requests country code `DE` and filters the response for nationwide holidays and Berlin (`DE-BE`) holidays when those fields are supplied by the API.

## GitHub
Create a repository in your own GitHub account, then run:
```bash
git init
git add .
git commit -m "Build Personal Smart Planner"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```
Replace the placeholder with your own repository URL. Do not push changes after the assignment deadline.


## Task scheduling methods

The task form supports two input methods:

- **Natural Language**: enter a supported sentence containing a task, date and time.
- **Manual Date & Time**: enter a task title and select the year, month, day, start time and end time from the dropdown controls.

Manual scheduling validates the selected calendar date and time range through the same `Task` model and `TaskManager` used by natural-language tasks. Both methods use the same overlap checks and JSON persistence.
