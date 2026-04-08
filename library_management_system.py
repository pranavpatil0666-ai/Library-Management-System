import tkinter as tk
from tkinter import ttk, messagebox

from database import LibraryDatabase


class BooksTab(ttk.Frame):
    def __init__(self, parent, db, on_change=None):
        super().__init__(parent)
        self.db = db
        self.on_change = on_change

        self.selected_book_id = None
        self.book_title_var = tk.StringVar()
        self.book_author_var = tk.StringVar()
        self.book_copies_var = tk.StringVar()
        self.book_id_info_var = tk.StringVar(value="Auto Generated")
        self.book_search_var = tk.StringVar()

        self.build_ui()

    def build_ui(self):
        form = ttk.LabelFrame(self, text="Book Details")
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Title").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        ttk.Label(form, text="Author").grid(row=0, column=2, padx=8, pady=8, sticky="w")
        ttk.Label(form, text="Book ID").grid(row=1, column=0, padx=8, pady=8, sticky="w")
        ttk.Label(form, text="Total Copies").grid(row=1, column=2, padx=8, pady=8, sticky="w")

        ttk.Entry(form, textvariable=self.book_title_var, width=35).grid(
            row=0, column=1, padx=8, pady=8
        )
        ttk.Entry(form, textvariable=self.book_author_var, width=35).grid(
            row=0, column=3, padx=8, pady=8
        )
        ttk.Entry(
            form, textvariable=self.book_id_info_var, width=35, state="readonly"
        ).grid(row=1, column=1, padx=8, pady=8)
        ttk.Entry(form, textvariable=self.book_copies_var, width=35).grid(
            row=1, column=3, padx=8, pady=8
        )

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=10)

        ttk.Button(btn_frame, text="Add Book", command=self.add_book).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Update Book", command=self.update_book).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete Book", command=self.delete_book).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Clear", command=self.clear_form).pack(side="left", padx=5)

        search_frame = ttk.Frame(self)
        search_frame.pack(fill="x", padx=10)

        ttk.Entry(search_frame, textvariable=self.book_search_var, width=40).pack(
            side="left", padx=5
        )
        ttk.Button(search_frame, text="Search", command=self.refresh_books).pack(
            side="left", padx=5
        )
        ttk.Button(search_frame, text="Show All", command=self.show_all).pack(
            side="left", padx=5
        )

        columns = ("id", "title", "author", "total", "available")
        self.books_tree = ttk.Treeview(self, columns=columns, show="headings", height=16)

        self.books_tree.heading("id", text="ID")
        self.books_tree.heading("title", text="Title")
        self.books_tree.heading("author", text="Author")
        self.books_tree.heading("total", text="Total")
        self.books_tree.heading("available", text="Available")

        self.books_tree.column("id", width=60)
        self.books_tree.column("title", width=320)
        self.books_tree.column("author", width=200)
        self.books_tree.column("total", width=100)
        self.books_tree.column("available", width=100)

        self.books_tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.books_tree.bind("<<TreeviewSelect>>", self.on_book_select)

    def add_book(self):
        title = self.book_title_var.get().strip()
        author = self.book_author_var.get().strip()
        copies_text = self.book_copies_var.get().strip()

        if not title or not author or not copies_text:
            messagebox.showwarning("Input Error", "Please enter title, author and copies.")
            return

        try:
            total_copies = int(copies_text)
            if total_copies <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Input Error", "Total copies must be a positive number.")
            return

        self.db.add_book(title, author, total_copies)
        messagebox.showinfo("Success", "Book added successfully.")
        self.clear_form()
        self.refresh_books()
        if self.on_change:
            self.on_change()

    def update_book(self):
        if not self.selected_book_id:
            messagebox.showwarning("Selection Error", "Please select a book to update.")
            return

        title = self.book_title_var.get().strip()
        author = self.book_author_var.get().strip()
        copies_text = self.book_copies_var.get().strip()

        if not title or not author or not copies_text:
            messagebox.showwarning("Input Error", "Please enter title, author and copies.")
            return

        try:
            total_copies = int(copies_text)
            if total_copies <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Input Error", "Total copies must be a positive number.")
            return

        ok = self.db.update_book(self.selected_book_id, title, author, total_copies)
        if not ok:
            messagebox.showerror(
                "Update Error",
                "Cannot set total copies below currently borrowed copies.",
            )
            return

        messagebox.showinfo("Success", "Book updated successfully.")
        self.clear_form()
        self.refresh_books()
        if self.on_change:
            self.on_change()

    def delete_book(self):
        if not self.selected_book_id:
            messagebox.showwarning("Selection Error", "Please select a book to delete.")
            return

        if not messagebox.askyesno("Confirm", "Delete selected book?"):
            return

        ok = self.db.delete_book(self.selected_book_id)
        if not ok:
            messagebox.showerror(
                "Delete Error", "This book is currently issued, so it cannot be deleted."
            )
            return

        messagebox.showinfo("Success", "Book deleted successfully.")
        self.clear_form()
        self.refresh_books()
        if self.on_change:
            self.on_change()

    def refresh_books(self):
        for row in self.books_tree.get_children():
            self.books_tree.delete(row)

        rows = self.db.get_books(self.book_search_var.get())
        for row in rows:
            self.books_tree.insert(
                "",
                "end",
                values=(
                    row["book_id"],
                    row["title"],
                    row["author"],
                    row["total_copies"],
                    row["available_copies"],
                ),
            )

    def show_all(self):
        self.book_search_var.set("")
        self.refresh_books()

    def on_book_select(self, _event=None):
        selected = self.books_tree.focus()
        if not selected:
            return

        values = self.books_tree.item(selected, "values")
        if not values:
            return

        self.selected_book_id = int(values[0])
        self.book_title_var.set(values[1])
        self.book_author_var.set(values[2])
        self.book_id_info_var.set(str(values[0]))
        self.book_copies_var.set(values[3])

    def clear_form(self):
        self.selected_book_id = None
        self.book_title_var.set("")
        self.book_author_var.set("")
        self.book_id_info_var.set("Auto Generated")
        self.book_copies_var.set("")


class MembersTab(ttk.Frame):
    def __init__(self, parent, db, on_change=None):
        super().__init__(parent)
        self.db = db
        self.on_change = on_change

        self.selected_member_id = None
        self.member_name_var = tk.StringVar()
        self.member_phone_var = tk.StringVar()
        self.member_email_var = tk.StringVar()
        self.member_search_var = tk.StringVar()

        self.build_ui()

    def build_ui(self):
        form = ttk.LabelFrame(self, text="Member Details")
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Name").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        ttk.Label(form, text="Phone").grid(row=0, column=2, padx=8, pady=8, sticky="w")
        ttk.Label(form, text="Email").grid(row=1, column=0, padx=8, pady=8, sticky="w")

        ttk.Entry(form, textvariable=self.member_name_var, width=35).grid(
            row=0, column=1, padx=8, pady=8
        )
        ttk.Entry(form, textvariable=self.member_phone_var, width=35).grid(
            row=0, column=3, padx=8, pady=8
        )
        ttk.Entry(form, textvariable=self.member_email_var, width=35).grid(
            row=1, column=1, padx=8, pady=8
        )

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=10)

        ttk.Button(btn_frame, text="Add Member", command=self.add_member).pack(
            side="left", padx=5
        )
        ttk.Button(btn_frame, text="Update Member", command=self.update_member).pack(
            side="left", padx=5
        )
        ttk.Button(btn_frame, text="Delete Member", command=self.delete_member).pack(
            side="left", padx=5
        )
        ttk.Button(btn_frame, text="Clear", command=self.clear_form).pack(side="left", padx=5)

        search_frame = ttk.Frame(self)
        search_frame.pack(fill="x", padx=10)

        ttk.Entry(search_frame, textvariable=self.member_search_var, width=40).pack(
            side="left", padx=5
        )
        ttk.Button(search_frame, text="Search", command=self.refresh_members).pack(
            side="left", padx=5
        )
        ttk.Button(search_frame, text="Show All", command=self.show_all).pack(
            side="left", padx=5
        )

        columns = ("id", "name", "phone", "email")
        self.members_tree = ttk.Treeview(self, columns=columns, show="headings", height=16)

        self.members_tree.heading("id", text="ID")
        self.members_tree.heading("name", text="Name")
        self.members_tree.heading("phone", text="Phone")
        self.members_tree.heading("email", text="Email")

        self.members_tree.column("id", width=70)
        self.members_tree.column("name", width=250)
        self.members_tree.column("phone", width=180)
        self.members_tree.column("email", width=280)

        self.members_tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.members_tree.bind("<<TreeviewSelect>>", self.on_member_select)

    def add_member(self):
        name = self.member_name_var.get().strip()
        phone = self.member_phone_var.get().strip()
        email = self.member_email_var.get().strip()

        if not name:
            messagebox.showwarning("Input Error", "Please enter member name.")
            return

        self.db.add_member(name, phone, email)
        messagebox.showinfo("Success", "Member added successfully.")
        self.clear_form()
        self.refresh_members()
        if self.on_change:
            self.on_change()

    def update_member(self):
        if not self.selected_member_id:
            messagebox.showwarning("Selection Error", "Please select a member to update.")
            return

        name = self.member_name_var.get().strip()
        phone = self.member_phone_var.get().strip()
        email = self.member_email_var.get().strip()

        if not name:
            messagebox.showwarning("Input Error", "Please enter member name.")
            return

        self.db.update_member(self.selected_member_id, name, phone, email)
        messagebox.showinfo("Success", "Member updated successfully.")
        self.clear_form()
        self.refresh_members()
        if self.on_change:
            self.on_change()

    def delete_member(self):
        if not self.selected_member_id:
            messagebox.showwarning("Selection Error", "Please select a member to delete.")
            return

        if not messagebox.askyesno("Confirm", "Delete selected member?"):
            return

        ok = self.db.delete_member(self.selected_member_id)
        if not ok:
            messagebox.showerror(
                "Delete Error", "Member has issued books and cannot be deleted."
            )
            return

        messagebox.showinfo("Success", "Member deleted successfully.")
        self.clear_form()
        self.refresh_members()
        if self.on_change:
            self.on_change()

    def refresh_members(self):
        for row in self.members_tree.get_children():
            self.members_tree.delete(row)

        rows = self.db.get_members(self.member_search_var.get())
        for row in rows:
            self.members_tree.insert(
                "",
                "end",
                values=(row["member_id"], row["name"], row["phone"], row["email"]),
            )

    def show_all(self):
        self.member_search_var.set("")
        self.refresh_members()

    def on_member_select(self, _event=None):
        selected = self.members_tree.focus()
        if not selected:
            return

        values = self.members_tree.item(selected, "values")
        if not values:
            return

        self.selected_member_id = int(values[0])
        self.member_name_var.set(values[1])
        self.member_phone_var.set(values[2])
        self.member_email_var.set(values[3])

    def clear_form(self):
        self.selected_member_id = None
        self.member_name_var.set("")
        self.member_phone_var.set("")
        self.member_email_var.set("")


class IssueReturnTab(ttk.Frame):
    def __init__(self, parent, db, refresh_books_callback, refresh_records_callback):
        super().__init__(parent)
        self.db = db
        self.refresh_books_callback = refresh_books_callback
        self.refresh_records_callback = refresh_records_callback

        self.issue_book_id_var = tk.StringVar()
        self.issue_member_id_var = tk.StringVar()
        self.issue_due_days_var = tk.StringVar(value="14")
        self.return_issue_id_var = tk.StringVar()

        self.build_ui()

    def build_ui(self):
        top = ttk.Frame(self)
        top.pack(fill="x", padx=10, pady=10)

        issue_box = ttk.LabelFrame(top, text="Issue Book")
        issue_box.pack(side="left", fill="both", expand=True, padx=5)

        ttk.Label(issue_box, text="Book ID").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        ttk.Label(issue_box, text="Member ID").grid(row=1, column=0, padx=8, pady=8, sticky="w")
        ttk.Label(issue_box, text="Due Days").grid(row=2, column=0, padx=8, pady=8, sticky="w")

        ttk.Entry(issue_box, textvariable=self.issue_book_id_var, width=20).grid(
            row=0, column=1, padx=8, pady=8
        )
        ttk.Entry(issue_box, textvariable=self.issue_member_id_var, width=20).grid(
            row=1, column=1, padx=8, pady=8
        )
        ttk.Entry(issue_box, textvariable=self.issue_due_days_var, width=20).grid(
            row=2, column=1, padx=8, pady=8
        )
        ttk.Button(issue_box, text="Issue Book", command=self.issue_book).grid(
            row=3, column=0, columnspan=2, pady=10
        )

        return_box = ttk.LabelFrame(top, text="Return Book")
        return_box.pack(side="left", fill="both", expand=True, padx=5)

        ttk.Label(return_box, text="Issue ID").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        ttk.Entry(return_box, textvariable=self.return_issue_id_var, width=20).grid(
            row=0, column=1, padx=8, pady=8
        )
        ttk.Button(return_box, text="Return Book", command=self.return_book).grid(
            row=1, column=0, columnspan=2, pady=10
        )

        tip = ttk.Label(
            return_box,
            text="Tip: click an issue row below to auto-fill Issue ID",
            foreground="gray",
        )
        tip.grid(row=2, column=0, columnspan=2, padx=8, pady=6)

        columns = (
            "issue_id",
            "book_id",
            "title",
            "member_id",
            "member",
            "issue_date",
            "issue_time",
            "due_date",
            "status",
        )
        self.active_issues_tree = ttk.Treeview(self, columns=columns, show="headings", height=16)

        self.active_issues_tree.heading("issue_id", text="Issue ID")
        self.active_issues_tree.heading("book_id", text="Book ID")
        self.active_issues_tree.heading("title", text="Book Title")
        self.active_issues_tree.heading("member_id", text="Member ID")
        self.active_issues_tree.heading("member", text="Member Name")
        self.active_issues_tree.heading("issue_date", text="Issue Date")
        self.active_issues_tree.heading("issue_time", text="Issue Time")
        self.active_issues_tree.heading("due_date", text="Due Date")
        self.active_issues_tree.heading("status", text="Status")

        self.active_issues_tree.column("issue_id", width=80)
        self.active_issues_tree.column("book_id", width=70)
        self.active_issues_tree.column("title", width=210)
        self.active_issues_tree.column("member_id", width=85)
        self.active_issues_tree.column("member", width=180)
        self.active_issues_tree.column("issue_date", width=100)
        self.active_issues_tree.column("issue_time", width=95)
        self.active_issues_tree.column("due_date", width=100)
        self.active_issues_tree.column("status", width=80)

        self.active_issues_tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.active_issues_tree.bind("<<TreeviewSelect>>", self.on_active_issue_select)

    def issue_book(self):
        book_id_text = self.issue_book_id_var.get().strip()
        member_id_text = self.issue_member_id_var.get().strip()
        due_days_text = self.issue_due_days_var.get().strip()

        try:
            book_id = int(book_id_text)
            member_id = int(member_id_text)
            due_days = int(due_days_text)
            if due_days <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Input Error",
                "Book ID, Member ID and Due Days must be valid positive numbers.",
            )
            return

        ok, msg = self.db.issue_book(book_id, member_id, due_days)
        if ok:
            messagebox.showinfo("Success", msg)
            self.issue_book_id_var.set("")
            self.issue_member_id_var.set("")
            self.issue_due_days_var.set("14")
            self.refresh_books_callback()
            self.refresh_active_issues()
            self.refresh_records_callback()
        else:
            messagebox.showerror("Issue Error", msg)

    def return_book(self):
        issue_id_text = self.return_issue_id_var.get().strip()

        try:
            issue_id = int(issue_id_text)
        except ValueError:
            messagebox.showwarning("Input Error", "Issue ID must be a valid number.")
            return

        ok, msg = self.db.return_book(issue_id)
        if ok:
            messagebox.showinfo("Success", msg)
            self.return_issue_id_var.set("")
            self.refresh_books_callback()
            self.refresh_active_issues()
            self.refresh_records_callback()
        else:
            messagebox.showerror("Return Error", msg)

    def refresh_active_issues(self):
        for row in self.active_issues_tree.get_children():
            self.active_issues_tree.delete(row)

        rows = self.db.get_active_issues()
        for row in rows:
            self.active_issues_tree.insert(
                "",
                "end",
                values=(
                    row["issue_id"],
                    row["book_id"],
                    row["title"],
                    row["member_id"],
                    row["name"],
                    row["issue_date"],
                    row["issue_time"],
                    row["due_date"],
                    row["status"],
                ),
            )

    def on_active_issue_select(self, _event=None):
        selected = self.active_issues_tree.focus()
        if not selected:
            return

        values = self.active_issues_tree.item(selected, "values")
        if values:
            self.return_issue_id_var.set(values[0])


class RecordsTab(ttk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.build_ui()

    def build_ui(self):
        top = ttk.Frame(self)
        top.pack(fill="x", padx=10, pady=10)

        ttk.Button(top, text="Refresh Records", command=self.refresh_records).pack(side="left")

        columns = (
            "issue_id",
            "title",
            "member",
            "issue_date",
            "issue_time",
            "due_date",
            "return_date",
            "return_time",
            "status",
        )
        self.records_tree = ttk.Treeview(self, columns=columns, show="headings", height=20)

        self.records_tree.heading("issue_id", text="Issue ID")
        self.records_tree.heading("title", text="Book Title")
        self.records_tree.heading("member", text="Member Name")
        self.records_tree.heading("issue_date", text="Issue Date")
        self.records_tree.heading("issue_time", text="Issue Time")
        self.records_tree.heading("due_date", text="Due Date")
        self.records_tree.heading("return_date", text="Return Date")
        self.records_tree.heading("return_time", text="Return Time")
        self.records_tree.heading("status", text="Status")

        self.records_tree.column("issue_id", width=80)
        self.records_tree.column("title", width=260)
        self.records_tree.column("member", width=220)
        self.records_tree.column("issue_date", width=100)
        self.records_tree.column("issue_time", width=90)
        self.records_tree.column("due_date", width=100)
        self.records_tree.column("return_date", width=100)
        self.records_tree.column("return_time", width=90)
        self.records_tree.column("status", width=90)

        self.records_tree.pack(fill="both", expand=True, padx=10, pady=10)

    def refresh_records(self):
        for row in self.records_tree.get_children():
            self.records_tree.delete(row)

        rows = self.db.get_all_issues()
        for row in rows:
            self.records_tree.insert(
                "",
                "end",
                values=(
                    row["issue_id"],
                    row["title"],
                    row["name"],
                    row["issue_date"],
                    row["issue_time"],
                    row["due_date"],
                    row["return_date"] if row["return_date"] else "-",
                    row["return_time"] if row["return_time"] else "-",
                    row["status"],
                ),
            )


class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("1100x700")

        self.db = LibraryDatabase()
        self.build_ui()
        self.load_initial_data()

    def build_ui(self):
        title = tk.Label(
            self.root,
            text="Library Management System",
            font=("Arial", 20, "bold"),
            pady=10,
        )
        title.pack()

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.books_tab = BooksTab(notebook, self.db, on_change=self.refresh_transaction_views)
        self.members_tab = MembersTab(notebook, self.db, on_change=self.refresh_transaction_views)
        self.records_tab = RecordsTab(notebook, self.db)
        self.issue_tab = IssueReturnTab(
            notebook,
            self.db,
            refresh_books_callback=self.books_tab.refresh_books,
            refresh_records_callback=self.records_tab.refresh_records,
        )

        notebook.add(self.books_tab, text="Books")
        notebook.add(self.members_tab, text="Members")
        notebook.add(self.issue_tab, text="Issue / Return")
        notebook.add(self.records_tab, text="Records")

    def load_initial_data(self):
        self.books_tab.refresh_books()
        self.members_tab.refresh_members()
        self.issue_tab.refresh_active_issues()
        self.records_tab.refresh_records()

    def refresh_transaction_views(self):
        self.issue_tab.refresh_active_issues()
        self.records_tab.refresh_records()


if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()
