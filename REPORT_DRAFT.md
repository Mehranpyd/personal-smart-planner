# Personal Smart Planner — Report Draft

*Before submission, add your own screenshots, course details, and a short reflection in your own words. Keep the final report within the assignment's five-page limit.*

## 1. Problem and Objective
The Personal Smart Planner is a Python desktop application designed to help an international student in Berlin organise university work, German learning, employment, fitness, and personal activities. Users can enter tasks in short English sentences, select a priority, and choose a suggested or custom category.

## 2. Design and Object-Oriented Structure
The application separates responsibilities into packages:
- `models.Task` represents and validates an individual task.
- `services.TaskManager` manages task operations, dashboard summaries, and schedule-conflict detection.
- `services.NaturalLanguageParser` uses regular expressions to extract supported dates and times.
- `services.HolidayAPI` communicates with the external Nager.Date service.
- `storage.FileHandler` reads and writes JSON data safely.
- `ui.ToDoApp` presents the Tkinter graphical interface.

This separation keeps the data model, business rules, persistence, external service, and user interface independent.

## 3. Main Features
The parser recognises `today`, `tomorrow`, `day after tomorrow`, ISO dates, 12-hour times, 24-hour times, and supported time ranges. Users can create custom categories, set task priorities, mark tasks complete, undo completion, and delete tasks.

For tasks with a date, start time, and end time, the manager checks for overlapping pending intervals on the same date. An interval ending exactly when another begins is allowed. The dashboard summarises pending, completed, today's, overdue, and upcoming tasks.

The API client requests German public-holiday data from Nager.Date. The interface filters nationwide and Berlin-specific entries using the response's `global` and `counties` fields.

## 4. File Handling, Error Handling, and Testing
Tasks are stored in JSON. The file handler writes to a temporary file and then replaces the target file, reducing the risk of partially written data. The task model validates titles, dates, times, priorities, categories, and completion state. The task manager restores its in-memory state if saving fails.

The automated tests cover parser formats, task validation, JSON persistence, compatibility with older task records, dashboard summaries, schedule conflicts, save-failure rollback, and mocked API success/error behavior. The final test output and screenshots from the student's computer should be added before submission.

## 5. Conclusion and Limitations
The project demonstrates Python classes, modular design, regular expressions, Tkinter, JSON file handling, exception handling, an external API, and automated testing. The parser uses a documented set of English patterns rather than unrestricted natural-language understanding. The application is a local desktop planner and does not synchronise tasks between devices.

## References
- Python documentation: https://docs.python.org/3/
- Tkinter documentation: https://docs.python.org/3/library/tkinter.html
- Requests documentation: https://requests.readthedocs.io/
- Nager.Date: https://date.nager.at/
