from datetime import datetime, timedelta
from pathlib import Path

import mysql.connector


class LibraryDatabase:
    def __init__(self):
        # Change these values based on your MySQL setup.
        self.host = "localhost"
        self.port = 3306
        self.user = "root"
        self.password = "MYsql@0666"
        self.database_name = "library_management_system"

        self.sql_file = Path(__file__).resolve().parent / "database.sql"

        self.conn = mysql.connector.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
        )

        if not self.conn.is_connected():
            raise RuntimeError("MySQL is not connected.")

        self.cursor = self.conn.cursor(dictionary=True)
        self.cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{self.database_name}`")
        self.cursor.execute(f"USE `{self.database_name}`")

        self.queries = self.load_queries()
        self.create_tables()

    def load_queries(self):
        with open(self.sql_file, "r", encoding="utf-8") as file:
            text = file.read()

        sections = {}
        current_name = None
        current_lines = []

        for line in text.splitlines():
            if line.startswith("-- QUERY:"):
                if current_name:
                    sections[current_name] = "\n".join(current_lines).strip()
                current_name = line.replace("-- QUERY:", "").strip()
                current_lines = []
            else:
                current_lines.append(line)

        if current_name:
            sections[current_name] = "\n".join(current_lines).strip()

        return sections

    def run_sql(self, query_name, values=(), fetch="none"):
        query = self.queries[query_name]
        self.cursor.execute(query, values)

        if fetch == "one":
            return self.cursor.fetchone()
        if fetch == "all":
            return self.cursor.fetchall()

        self.conn.commit()
        return None

    def create_tables(self):
        script = self.queries["create_tables"]
        queries = script.split(";")

        for query in queries:
            query = query.strip()
            if query:
                self.cursor.execute(query)

        self.conn.commit()

    def add_book(self, title, author, total_copies):
        self.run_sql("add_book", (title, author, total_copies, total_copies))

    def update_book(self, book_id, title, author, total_copies):
        current = self.run_sql("get_book_totals_by_id", (book_id,), fetch="one")
        if not current:
            return False

        borrowed_count = current["total_copies"] - current["available_copies"]
        if total_copies < borrowed_count:
            return False

        new_available = total_copies - borrowed_count
        self.run_sql(
            "update_book",
            (title, author, total_copies, new_available, book_id),
        )
        return True

    def delete_book(self, book_id):
        active_issue = self.run_sql(
            "check_active_issue_by_book", (book_id,), fetch="one"
        )
        if active_issue:
            return False

        self.run_sql("delete_book", (book_id,))
        return True

    def get_books(self, keyword=""):
        if keyword.strip():
            key = f"%{keyword.strip()}%"
            return self.run_sql("search_books", (key, key, key), fetch="all")

        return self.run_sql("list_books", fetch="all")

    def add_member(self, name, phone, email):
        self.run_sql("add_member", (name, phone, email))

    def update_member(self, member_id, name, phone, email):
        self.run_sql("update_member", (name, phone, email, member_id))

    def delete_member(self, member_id):
        active_issue = self.run_sql(
            "check_active_issue_by_member", (member_id,), fetch="one"
        )
        if active_issue:
            return False

        self.run_sql("delete_member", (member_id,))
        return True

    def get_members(self, keyword=""):
        if keyword.strip():
            key = f"%{keyword.strip()}%"
            return self.run_sql("search_members", (key, key, key), fetch="all")

        return self.run_sql("list_members", fetch="all")

    def issue_book(self, book_id, member_id, due_days):
        book = self.run_sql("get_book_by_id", (book_id,), fetch="one")
        member = self.run_sql("get_member_by_id", (member_id,), fetch="one")

        if not book or not member:
            return False, "Book ID or Member ID not found."

        if book["available_copies"] <= 0:
            return False, "No available copies for this book."

        now = datetime.now()
        issue_date = str(now.date())
        issue_time = now.strftime("%H:%M:%S")
        due_date = str((now.date() + timedelta(days=due_days)))

        self.run_sql(
            "add_issue",
            (
                book_id,
                member_id,
                issue_date,
                issue_time,
                due_date,
                None,
                None,
                "Issued",
            ),
        )
        self.run_sql("decrease_available_copies", (book_id,))
        return True, "Book issued successfully."

    def return_book(self, issue_id):
        issue = self.run_sql("get_active_issue_by_id", (issue_id,), fetch="one")

        if not issue:
            return False, "Active issue record not found."

        now = datetime.now()
        return_date = str(now.date())
        return_time = now.strftime("%H:%M:%S")

        self.run_sql("mark_issue_returned", (return_date, return_time, issue_id))
        self.run_sql("increase_available_copies", (issue["book_id"],))
        return True, "Book returned successfully."

    def get_active_issues(self):
        return self.run_sql("list_active_issues", fetch="all")

    def get_all_issues(self):
        return self.run_sql("list_all_issues", fetch="all")
