# Gym Membership Management System

Python + MySQL project with **console menus** and a **web front end (Flask)**.
Two panels: **Staff** (all functions) and **Member** (limited access).

## Folder structure
```
gym_project/
|-- main.py                  console program (start screen, staff panel, member panel)
|-- app.py                   web front end (Flask)
|-- schema.sql               creates the database and tables
|-- requirements.txt         libraries needed
|-- database_/db.py          MySQL connection
|-- models/                  one class per table
|   |-- member.py  plan.py  trainer.py  payment.py
|-- services/                logic + SQL
|   |-- member_service.py  plan_service.py  trainer_service.py  payment_service.py   (console)
|   |-- auth_service.py  member_panel_service.py                                     (logins, member panel)
|   `-- web_services.py                                                              (web version)
|-- utils/
|   |-- validations.py       console validation (asks again until valid)
|   `-- web_validation.py    web form validation (returns error messages)
|-- templates/               HTML pages for the web front end
|-- static/style.css         web styling
`-- docs/                    project documentation (PDF)
```

## Setup (once)
1. Install and start MySQL.
2. In MySQL Workbench, open and run `schema.sql` (creates `gym_db` and 4 tables).
3. Open `database_/db.py` and set your MySQL password if it is not `root`.
4. In the terminal, inside this folder:  `pip install -r requirements.txt`

## Run
| Version | Command | Then |
|---|---|---|
| Console | `python main.py` | Use the menus |
| Web | `python app.py` | Open http://127.0.0.1:5000 (stop with Ctrl + C) |

## Logins
- Staff: username `admin`, password `admin123` (change in `services/auth_service.py`)
- Member: member id + registered mobile number

## Validation rules
- Age must be above 12 (13 to 80) - change `MIN_AGE` in `utils/validations.py`
- Mobile: 10 digits, starts with 6-9, must be unique
- Dates: real `YYYY-MM-DD` date, not in the future
- Plan: Monthly / Quarterly / Yearly; Paid by: GPay / PhonePe
- Email, names, ids, fees and duration are checked too
- Database errors are caught (try / except / finally) and shown as messages

## Common errors
| Error | Fix |
|---|---|
| `No module named flask` / `mysql` | `pip install -r requirements.txt` |
| `Access denied for user` | Wrong password in `database_/db.py` |
| `Unknown database 'gym_db'` | Run `schema.sql` first |
| `ModuleNotFoundError: services` | Run the command from the folder that contains `main.py` |
