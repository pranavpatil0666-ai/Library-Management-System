# Library Management System

Simple desktop application built with Python Tkinter and MySQL.

## Project Files
- `library_management_system.py` -> main UI file
- `database.py` -> database connection and database functions
- `database.sql` -> all SQL queries in one file

## Features
- Add, update, delete books
- Add, update, delete members
- Issue books
- Return books
- View issue/return records with date and time

## Requirements
- Python 3
- MySQL Server running
- Python package: `mysql-connector-python`

Install package:
```bash
pip install mysql-connector-python
```

## MySQL Setup
Open `database.py` and check these values:
- `self.host`
- `self.port`
- `self.user`
- `self.password`
- `self.database_name`

Default values are set to localhost and root user.

## Run Project
```bash
python3 library_management_system.py
```

## Screenshots
### Books Tab
![Books Tab](screenshots/books-tab.png)

### Members Tab
![Members Tab](screenshots/members-tab.png)

### Issue / Return Tab
![Issue Return Tab](screenshots/issue-return-tab.png)

### Records Tab
![Records Tab](screenshots/records-tab.png)

## Notes
- This project is made in simple beginner style.
- All SQL is kept in one file: `database.sql`.
