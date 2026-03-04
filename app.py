from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)

# ================= DATABASE INITIALIZATION =================

def init_db():
    conn = sqlite3.connect("library.db")
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            quantity INTEGER NOT NULL
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll TEXT NOT NULL,
            department TEXT NOT NULL
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS issued_books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER,
            student_id INTEGER,
            issue_date TEXT,
            due_date TEXT,
            return_date TEXT,
            fine INTEGER DEFAULT 0
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# ================= DASHBOARD =================

@app.route("/")
def dashboard():
    conn = sqlite3.connect("library.db")
    c = conn.cursor()

    total_books = c.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    total_students = c.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    issued_books = c.execute(
        "SELECT COUNT(*) FROM issued_books WHERE return_date IS NULL"
    ).fetchone()[0]

    conn.close()

    return render_template("dashboard.html",
                           total_books=total_books,
                           total_students=total_students,
                           issued=issued_books)

# ================= BOOKS =================

@app.route("/books")
def books():
    conn = sqlite3.connect("library.db")
    c = conn.cursor()
    books = c.execute("SELECT * FROM books").fetchall()
    conn.close()
    return render_template("books.html", books=books)

@app.route("/add_book", methods=["POST"])
def add_book():
    title = request.form["title"]
    author = request.form["author"]
    quantity = int(request.form["quantity"])

    conn = sqlite3.connect("library.db")
    c = conn.cursor()
    c.execute("INSERT INTO books (title, author, quantity) VALUES (?, ?, ?)",
              (title, author, quantity))
    conn.commit()
    conn.close()
    return redirect("/books")

@app.route("/delete_book/<int:id>")
def delete_book(id):
    conn = sqlite3.connect("library.db")
    c = conn.cursor()
    c.execute("DELETE FROM books WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/books")

# ================= STUDENTS =================

@app.route("/students")
def students():
    conn = sqlite3.connect("library.db")
    c = conn.cursor()

    students = c.execute("SELECT * FROM students").fetchall()
    books = c.execute("SELECT * FROM books WHERE quantity > 0").fetchall()

    issued = c.execute("""
        SELECT issued_books.id, books.title, students.name,
               issued_books.issue_date, issued_books.due_date,
               issued_books.return_date, issued_books.fine
        FROM issued_books
        JOIN books ON issued_books.book_id = books.id
        JOIN students ON issued_books.student_id = students.id
        ORDER BY issued_books.return_date IS NULL DESC
    """).fetchall()

    conn.close()

    return render_template("students.html",
                           students=students,
                           books=books,
                           issued=issued)

@app.route("/add_student", methods=["POST"])
def add_student():
    name = request.form["name"]
    roll = request.form["roll"]
    department = request.form["department"]

    conn = sqlite3.connect("library.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO students (name, roll, department) VALUES (?, ?, ?)",
        (name, roll, department)
    )
    conn.commit()
    conn.close()
    return redirect("/students")

# ================= ISSUE BOOK =================

@app.route("/issue_book", methods=["POST"])
def issue_book():
    book_id = request.form["book_id"]
    student_id = request.form["student_id"]

    conn = sqlite3.connect("library.db")
    c = conn.cursor()

    book = c.execute("SELECT quantity FROM books WHERE id=?", (book_id,)).fetchone()

    if book and book[0] > 0:
        issue_date = datetime.now()
        due_date = issue_date + timedelta(days=15)

        # Format date as DD-MM-YYYY
        issue_date_str = issue_date.strftime("%d-%m-%Y")
        due_date_str = due_date.strftime("%d-%m-%Y")

        c.execute("""
            INSERT INTO issued_books (book_id, student_id, issue_date, due_date)
            VALUES (?, ?, ?, ?)
        """, (book_id, student_id, issue_date_str, due_date_str))

        c.execute("UPDATE books SET quantity = quantity - 1 WHERE id=?", (book_id,))
        conn.commit()

    conn.close()
    return redirect("/students")

# ================= RETURN BOOK =================

@app.route("/return_book/<int:id>")
def return_book(id):
    conn = sqlite3.connect("library.db")
    c = conn.cursor()

    issued = c.execute("""
        SELECT book_id, issue_date, due_date
        FROM issued_books WHERE id=?
    """, (id,)).fetchone()

    if issued:
        book_id, issue_date_str, due_date_str = issued

        return_date = datetime.now()
        return_date_str = return_date.strftime("%d-%m-%Y")

        # Convert due date back to datetime
        due_date = datetime.strptime(due_date_str, "%d-%m-%Y")

        fine = 0
        if return_date > due_date:
            delay_days = (return_date - due_date).days
            fine = delay_days * 20

        c.execute("""
            UPDATE issued_books
            SET return_date=?, fine=?
            WHERE id=?
        """, (return_date_str, fine, id))

        c.execute("UPDATE books SET quantity = quantity + 1 WHERE id=?", (book_id,))
        conn.commit()

    conn.close()
    return redirect("/students")

if __name__ == "__main__":
    app.run(debug=True)
