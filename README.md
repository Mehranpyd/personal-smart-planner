# Personal Smart Planner --- Berlin Student Life

Personal Smart Planner is a Python desktop application for organising
university work, German learning, work shifts, fitness, and other
personal activities.

## Features

-   Add tasks by entering short English sentences.
-   Recognise relative dates such as `today`, `tomorrow`, and
    `day after tomorrow`, as well as dates in `YYYY-MM-DD` format.
-   Enter times in 12-hour or 24-hour format, including start and end
    times.
-   Choose from suggested categories or create your own.
-   Set task priorities, mark tasks as completed, undo completion, and
    delete tasks.
-   Detect overlapping tasks scheduled for the same day. Tasks that
    start exactly when another task ends are allowed.
-   View dashboard summaries and filter tasks by today, overdue,
    upcoming, pending, or completed status.
-   Retrieve German public holidays through the Nager.Date API and
    display nationwide and Berlin-specific holidays when the API
    provides the relevant `global` and `counties` fields.

## Project structure

``` text
models/       Task data model and validation
services/     Task management, date/time parser, and holiday API client
storage/      JSON file storage
ui/           Tkinter graphical interface
tests/        Automated tests
data/         Local task data
main.py       Application entry point
```

## Requirements

-   Python 3.9 or later
-   `requests`
-   Tkinter (usually included with standard Python installations)

## Installation and running

Create and activate a virtual environment:

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required package and start the application:

``` bash
pip install -r requirements.txt
python3 main.py
```

## Running the tests

Run the test suite from the project directory:

``` bash
python3 -m unittest discover -s tests -v
```

The tests use temporary files and mocked HTTP responses, so they do not
need a live connection to the holiday API.

## Example task entries

``` text
Study German tomorrow from 5 PM to 6 PM
Work shift 2026-12-20 from 09:00 to 13:00
Submit assignment today at 17:30
Buy groceries tomorrow
```

The text parser supports the English date and time formats listed above.
For schedule-conflict detection, a task must have a date, a start time,
and an end time. Tasks with only one due time are also supported, but
they do not reserve a time interval.

## Task scheduling methods

The task form provides two ways to enter a schedule:

-   **Natural Language:** enter a supported English sentence containing
    the task, date, and time.
-   **Manual Date & Time:** enter a task title and choose the year,
    month, day, start time, and end time from the dropdown controls.

Both methods use the same `Task` model and `TaskManager` for validation,
overlap checks, and saving data to JSON.

## Data storage

Task records are saved in `data/tasks.json`. The optional start and end
time fields are compatible with older task records that do not contain
them.

It is a good idea to make a backup of this file before moving or
deleting a project copy.

## External API

The application uses the Nager.Date public-holiday API:

<https://date.nager.at/api/v3/PublicHolidays/%7Byear%7D/%7BcountryCode%7D>

It requests data with the country code `DE`. When the API includes the
relevant fields, the application filters the results for nationwide
holidays and holidays in Berlin (`DE-BE`).

## GitHub

To create a repository for the project in your GitHub account, open a
terminal in the project directory and run:

``` bash
git init
git add .
git commit -m "Build Personal Smart Planner"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with the URL of your own
repository. Check the assignment instructions before pushing or updating
the repository after the submission deadline.
