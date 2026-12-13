import sqlite3

DB_NAME = "expenses.db"


def connect_db():
    """Connect to the SQLite database."""
    return sqlite3.connect(DB_NAME)


def create_table():
    """Create the expenses table if it does not exist."""
    conn = connect_db()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT
            )
        """)

        conn.commit()

    finally:
        conn.close()


def add_expense(date, category, amount, description):
    """Add a new expense."""
    conn = connect_db()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO expenses
            (date, category, amount, description)
            VALUES (?, ?, ?, ?)
        """, (date, category, amount, description))

        conn.commit()

    finally:
        conn.close()


def get_expenses():
    """Fetch all expenses."""
    conn = connect_db()

    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM expenses ORDER BY date DESC"
        )

        return cursor.fetchall()

    finally:
        conn.close()


def delete_expense(expense_id):
    """Delete an expense using its ID."""
    conn = connect_db()

    try:
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM expenses WHERE id = ?",
            (expense_id,)
        )

        conn.commit()

    finally:
        conn.close()