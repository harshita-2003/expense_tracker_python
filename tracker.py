import sqlite3
from datetime import datetime
from tabulate import tabulate
import os
import sys


# -----------------------------
# Database utility functions
# -----------------------------

def get_db_connection(db_path: str = "expenses.db") -> sqlite3.Connection:
    """
    Get a connection to the SQLite database.
    If the database or the expenses table does not exist, create them.
    """
    conn = sqlite3.connect(db_path)
    create_table_if_not_exists(conn)
    return conn


def create_table_if_not_exists(conn: sqlite3.Connection) -> None:
    """
    Create the expenses table if it does not already exist.
    """
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            amount REAL NOT NULL
        )
        """
    )
    conn.commit()


# -----------------------------
# Core expense operations
# -----------------------------

def add_expense(conn: sqlite3.Connection) -> None:
    """
    Prompt the user for expense details and insert a new record into the database.
    Uses input validation and helpful error messages.
    """
    print("\n=== Add Expense ===")
    # Date input with validation (default to today)
    date_str = input("Enter date (YYYY-MM-DD) [leave empty for today]: ").strip()
    if not date_str:
        date_str = datetime.today().strftime("%Y-%m-%d")

    try:
        # Validate date format
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        print("Invalid date format. Please use YYYY-MM-DD.")
        return

    category = input("Enter category (e.g., Food, Travel, Bills): ").strip()
    if not category:
        print("Category cannot be empty.")
        return

    description = input("Enter description (optional): ").strip()

    amount_str = input("Enter amount (₹): ").strip()
    try:
        amount = float(amount_str)
        if amount <= 0:
            print("Amount must be a positive number.")
            return
    except ValueError:
        print("Invalid amount. Please enter a numeric value.")
        return

    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO expenses (date, category, description, amount) VALUES (?, ?, ?, ?)",
            (date_str, category, description, amount),
        )
        conn.commit()
        print(f"Expense of ₹{amount:,.2f} added successfully.")
    except sqlite3.Error as e:
        print(f"Database error while adding expense: {e}")


def view_expenses(conn: sqlite3.Connection) -> None:
    """
    Fetch and display all expenses from the database in a pretty table using tabulate.
    """
    print("\n=== View Expenses ===")
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, date, category, description, amount FROM expenses ORDER BY date DESC, id DESC"
        )
        rows = cursor.fetchall()
    except sqlite3.Error as e:
        print(f"Database error while fetching expenses: {e}")
        return

    if not rows:
        print("No expenses found.")
        return

    # Format rows with ₹ symbol
    table_data = []
    for row in rows:
        row_id, date_str, category, description, amount = row
        amount_str = f"₹{amount:,.2f}"
        table_data.append([row_id, date_str, category, description, amount_str])

    headers = ["ID", "Date", "Category", "Description", "Amount (₹)"]
    print(tabulate(table_data, headers=headers, tablefmt="grid"))


def delete_expense(conn: sqlite3.Connection) -> None:
    """
    Allow the user to delete an expense by its ID, with validation and confirmation.
    """
    print("\n=== Delete Expense ===")
    # Show existing expenses first for convenience
    view_expenses(conn)

    expense_id_str = input("Enter the ID of the expense to delete (or press Enter to cancel): ").strip()
    if not expense_id_str:
        print("Delete cancelled.")
        return

    try:
        expense_id = int(expense_id_str)
        if expense_id <= 0:
            print("ID must be a positive integer.")
            return
    except ValueError:
        print("Invalid ID. Please enter a numeric value.")
        return

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, date, category, description, amount FROM expenses WHERE id = ?", (expense_id,))
        row = cursor.fetchone()
        if not row:
            print(f"No expense found with ID {expense_id}.")
            return

        # Show the expense to be deleted
        row_id, date_str, category, description, amount = row
        print("\nExpense to be deleted:")
        print(
            tabulate(
                [[row_id, date_str, category, description, f"₹{amount:,.2f}"]],
                headers=["ID", "Date", "Category", "Description", "Amount (₹)"],
                tablefmt="grid",
            )
        )

        confirm = input("Are you sure you want to delete this expense? (y/N): ").strip().lower()
        if confirm != "y":
            print("Delete cancelled.")
            return

        cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        conn.commit()
        print(f"Expense with ID {expense_id} deleted successfully.")
    except sqlite3.Error as e:
        print(f"Database error while deleting expense: {e}")


def get_summary(conn: sqlite3.Connection) -> None:
    """
    Show a high-level summary:
    - Total amount spent overall
    - Spending by category
    - Number of expenses
    Uses tabulate for nice formatting.
    """
    print("\n=== Expense Summary ===")
    cursor = conn.cursor()

    try:
        # Total amount and count
        cursor.execute("SELECT COUNT(*), COALESCE(SUM(amount), 0) FROM expenses")
        count, total_amount = cursor.fetchone()

        # By category
        cursor.execute(
            """
            SELECT category, COUNT(*) AS num_entries, COALESCE(SUM(amount), 0) AS total_amount
            FROM expenses
            GROUP BY category
            ORDER BY total_amount DESC
            """
        )
        category_rows = cursor.fetchall()
    except sqlite3.Error as e:
        print(f"Database error while computing summary: {e}")
        return

    if count == 0:
        print("No expenses recorded yet.")
        return

    print(f"Total number of expenses: {count}")
    print(f"Total amount spent: ₹{total_amount:,.2f}")

    if category_rows:
        table_data = []
        for category, num_entries, cat_total in category_rows:
            table_data.append(
                [
                    category,
                    num_entries,
                    f"₹{cat_total:,.2f}",
                    f"{(cat_total / total_amount * 100):.1f}%" if total_amount > 0 else "0.0%",
                ]
            )
        headers = ["Category", "Entries", "Total Spent (₹)", "Share of Total"]
        print("\nBy Category:")
        print(tabulate(table_data, headers=headers, tablefmt="grid"))


# -----------------------------
# CLI menu and main loop
# -----------------------------

def clear_screen() -> None:
    """
    Clear the terminal screen for a cleaner CLI experience.
    Works on Windows and Unix-like systems.
    """
    command = "cls" if os.name == "nt" else "clear"
    os.system(command)


def show_menu() -> None:
    """
    Display the main CLI menu options to the user.
    """
    print("\n======== Expense Tracker CLI ========")
    print("1. Add Expense")
    print("2. View Expenses")
    print("3. Delete Expense")
    print("4. Summary")
    print("5. Visualize (Dashboard)")
    print("6. Exit")


def handle_user_choice(conn: sqlite3.Connection) -> None:
    """
    Handle a single iteration of user choice in the menu.
    Includes robust input validation and graceful error handling.
    """
    choice = input("Enter your choice (1-6): ").strip()

    if choice == "1":
        add_expense(conn)
    elif choice == "2":
        view_expenses(conn)
    elif choice == "3":
        delete_expense(conn)
    elif choice == "4":
        get_summary(conn)
    elif choice == "5":
        # Lazy import to avoid circular dependencies
        try:
            import visualize  # type: ignore

            visualize.generate_expense_dashboard()
        except ImportError as e:
            print(f"Could not import visualization module: {e}")
        except Exception as e:  # Catch any runtime visualization issues
            print(f"Error while generating visualization: {e}")
    elif choice == "6":
        print("Goodbye! 👋")
        sys.exit(0)
    else:
        print("Invalid choice. Please enter a number between 1 and 6.")


def main() -> None:
    """
    Entry point for the Expense Tracker CLI application.
    Establishes a database connection and runs the menu loop until the user exits.
    """
    conn = get_db_connection()
    try:
        while True:
            show_menu()
            try:
                handle_user_choice(conn)
            except KeyboardInterrupt:
                # Allow user to exit with Ctrl+C gracefully
                print("\nKeyboard interrupt received. Exiting...")
                break
            except Exception as e:
                # Catch-all to prevent the app from crashing unexpectedly
                print(f"An unexpected error occurred: {e}")
    finally:
        conn.close()
        print("Database connection closed.")


if __name__ == "__main__":
    main()

