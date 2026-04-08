-- QUERY: create_tables
CREATE TABLE IF NOT EXISTS books (
    book_id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(255) NOT NULL,
    author VARCHAR(255) NOT NULL,
    total_copies INT NOT NULL,
    available_copies INT NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS members (
    member_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(30),
    email VARCHAR(255)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS issues (
    issue_id INT PRIMARY KEY AUTO_INCREMENT,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    issue_date DATE NOT NULL,
    issue_time TIME,
    due_date DATE NOT NULL,
    return_date DATE,
    return_time TIME,
    status VARCHAR(20) NOT NULL,
    FOREIGN KEY (book_id) REFERENCES books(book_id),
    FOREIGN KEY (member_id) REFERENCES members(member_id)
) ENGINE=InnoDB;

-- QUERY: add_book
INSERT INTO books(title, author, total_copies, available_copies)
VALUES(%s,%s,%s,%s);

-- QUERY: add_issue
INSERT INTO issues(book_id, member_id, issue_date, issue_time, due_date, return_date, return_time, status)
VALUES(%s,%s,%s,%s,%s,%s,%s,%s);

-- QUERY: add_member
INSERT INTO members(name, phone, email)
VALUES(%s,%s,%s);

-- QUERY: check_active_issue_by_book
SELECT 1
FROM issues
WHERE book_id=%s AND status='Issued';

-- QUERY: check_active_issue_by_member
SELECT 1
FROM issues
WHERE member_id=%s AND status='Issued';

-- QUERY: decrease_available_copies
UPDATE books
SET available_copies=available_copies-1
WHERE book_id=%s;

-- QUERY: delete_book
DELETE FROM books
WHERE book_id=%s;

-- QUERY: delete_member
DELETE FROM members
WHERE member_id=%s;

-- QUERY: get_active_issue_by_id
SELECT *
FROM issues
WHERE issue_id=%s AND status='Issued';

-- QUERY: get_book_by_id
SELECT *
FROM books
WHERE book_id=%s;

-- QUERY: get_book_totals_by_id
SELECT total_copies, available_copies
FROM books
WHERE book_id=%s;

-- QUERY: get_member_by_id
SELECT *
FROM members
WHERE member_id=%s;

-- QUERY: increase_available_copies
UPDATE books
SET available_copies=available_copies+1
WHERE book_id=%s;

-- QUERY: list_active_issues
SELECT i.issue_id, i.book_id, b.title, i.member_id, m.name,
       i.issue_date, i.issue_time, i.due_date, i.status
FROM issues i
JOIN books b ON i.book_id = b.book_id
JOIN members m ON i.member_id = m.member_id
WHERE i.status='Issued'
ORDER BY i.issue_id DESC;

-- QUERY: list_all_issues
SELECT i.issue_id, b.title, m.name, i.issue_date, i.issue_time, i.due_date,
       i.return_date, i.return_time, i.status
FROM issues i
JOIN books b ON i.book_id = b.book_id
JOIN members m ON i.member_id = m.member_id
ORDER BY i.issue_id DESC;

-- QUERY: list_books
SELECT *
FROM books
ORDER BY book_id DESC;

-- QUERY: list_members
SELECT *
FROM members
ORDER BY member_id DESC;

-- QUERY: mark_issue_returned
UPDATE issues
SET return_date=%s, return_time=%s, status='Returned'
WHERE issue_id=%s;

-- QUERY: search_books
SELECT *
FROM books
WHERE CAST(book_id AS CHAR) LIKE %s OR title LIKE %s OR author LIKE %s
ORDER BY book_id DESC;

-- QUERY: search_members
SELECT *
FROM members
WHERE name LIKE %s OR phone LIKE %s OR email LIKE %s
ORDER BY member_id DESC;

-- QUERY: update_book
UPDATE books
SET title=%s, author=%s, total_copies=%s, available_copies=%s
WHERE book_id=%s;

-- QUERY: update_member
UPDATE members
SET name=%s, phone=%s, email=%s
WHERE member_id=%s;
