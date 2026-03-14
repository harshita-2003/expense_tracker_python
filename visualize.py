import sqlite3
from typing import Optional

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


# -----------------------------
# Data loading helpers
# -----------------------------

def get_connection(db_path: str = "expenses.db") -> sqlite3.Connection:
    """
    Create and return a connection to the SQLite database.
    The database is expected to already contain an 'expenses' table.
    """
    return sqlite3.connect(db_path)


def load_expenses_dataframe(conn: sqlite3.Connection) -> pd.DataFrame:
    """
    Load all expenses from the database into a pandas DataFrame.
    Ensures that the 'date' column is converted to datetime objects.
    """
    query = "SELECT id, date, category, description, amount FROM expenses"
    df = pd.read_sql_query(query, conn)

    if not df.empty:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        # Drop rows with invalid dates to avoid plotting issues
        df = df.dropna(subset=["date"])
    return df


# -----------------------------
# Plotting helpers
# -----------------------------

def _rupee_formatter(x: float, pos: Optional[int] = None) -> str:
    """
    Format a numeric value as an Indian Rupee amount for axis labels.
    """
    return f"₹{x:,.0f}"


def _style_figure(fig: plt.Figure) -> None:
    """
    Apply a clean, consistent style to the entire matplotlib figure.
    Uses a light background and subtle grid lines.
    """
    # Set overall figure background
    fig.patch.set_facecolor("#F0F4F8")
    plt.rcParams["axes.facecolor"] = "#F0F4F8"
    plt.rcParams["axes.grid"] = True
    plt.rcParams["grid.color"] = "#D0D7DE"
    plt.rcParams["grid.linestyle"] = "--"
    plt.rcParams["grid.alpha"] = 0.7


def generate_expense_dashboard(db_path: str = "expenses.db") -> None:
    """
    Generate a 2x2 expense dashboard with:
      1. Pie chart — spending by category
      2. Bar chart — category totals with ₹ labels on bars
      3. Line chart — daily spending trend with fill_between
      4. Horizontal bar chart — top 7 individual expenses

    The dashboard is saved to 'expense_report.png' and also displayed with plt.show().
    """
    try:
        conn = get_connection(db_path)
    except sqlite3.Error as e:
        print(f"Unable to connect to database '{db_path}': {e}")
        return

    try:
        df = load_expenses_dataframe(conn)
    except Exception as e:
        print(f"Error while loading expenses: {e}")
        conn.close()
        return

    if df.empty:
        print("No expenses found in the database. Add some expenses before visualizing.")
        conn.close()
        return

    # Prepare derived data
    by_category = df.groupby("category", as_index=False)["amount"].sum().sort_values(
        "amount", ascending=False
    )
    by_date = df.groupby("date", as_index=False)["amount"].sum().sort_values("date")
    top_expenses = df.sort_values("amount", ascending=False).head(7)

    # Define a pleasant color palette
    color_palette = [
        "#2E86AB",
        "#F6C85F",
        "#6F4E7C",
        "#9FD356",
        "#FF6F59",
        "#4A6FA5",
        "#FF9F1C",
        "#5C4B51",
    ]

    # Create 2x2 dashboard
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    _style_figure(fig)

    # -----------------------------
    # 1. Pie chart — spending by category
    # -----------------------------
    ax_pie = axes[0, 0]
    ax_pie.set_title("Spending by Category", fontsize=12, fontweight="bold")

    if not by_category.empty:
        ax_pie.pie(
            by_category["amount"],
            labels=by_category["category"],
            autopct=lambda pct: f"{pct:.1f}%",
            startangle=140,
            colors=color_palette[: len(by_category)],
            wedgeprops={"edgecolor": "white"},
        )
        ax_pie.axis("equal")
    else:
        ax_pie.text(0.5, 0.5, "No data", ha="center", va="center", fontsize=11)

    # -----------------------------
    # 2. Bar chart — category totals with ₹ labels on bars
    # -----------------------------
    ax_bar = axes[0, 1]
    ax_bar.set_title("Category Totals (₹)", fontsize=12, fontweight="bold")

    if not by_category.empty:
        bars = ax_bar.bar(
            by_category["category"],
            by_category["amount"],
            color=color_palette[: len(by_category)],
        )
        ax_bar.yaxis.set_major_formatter(FuncFormatter(_rupee_formatter))
        ax_bar.set_xticklabels(by_category["category"], rotation=30, ha="right")

        # Add ₹ labels on top of each bar
        for bar, amount in zip(bars, by_category["amount"]):
            height = bar.get_height()
            ax_bar.text(
                bar.get_x() + bar.get_width() / 2,
                height,
                f"₹{amount:,.0f}",
                ha="center",
                va="bottom",
                fontsize=9,
            )
    else:
        ax_bar.text(0.5, 0.5, "No data", ha="center", va="center", fontsize=11)

    # -----------------------------
    # 3. Line chart — daily spending trend with fill_between
    # -----------------------------
    ax_line = axes[1, 0]
    ax_line.set_title("Daily Spending Trend", fontsize=12, fontweight="bold")

    if not by_date.empty:
        ax_line.plot(
            by_date["date"],
            by_date["amount"],
            color="#2E86AB",
            linewidth=2,
            marker="o",
        )
        ax_line.fill_between(
            by_date["date"],
            by_date["amount"],
            color="#2E86AB",
            alpha=0.2,
        )
        ax_line.yaxis.set_major_formatter(FuncFormatter(_rupee_formatter))
        ax_line.set_xlabel("Date")
        ax_line.set_ylabel("Amount (₹)")
    else:
        ax_line.text(0.5, 0.5, "No data", ha="center", va="center", fontsize=11)

    # -----------------------------
    # 4. Horizontal bar chart — top 7 individual expenses
    # -----------------------------
    ax_hbar = axes[1, 1]
    ax_hbar.set_title("Top 7 Individual Expenses", fontsize=12, fontweight="bold")

    if not top_expenses.empty:
        labels = top_expenses.apply(
            lambda row: f"{row['category']} - {row['description'] or 'No description'}",
            axis=1,
        )
        y_positions = range(len(top_expenses))
        bars = ax_hbar.barh(
            y_positions,
            top_expenses["amount"],
            color=color_palette[: len(top_expenses)],
        )
        ax_hbar.set_yticks(list(y_positions))
        ax_hbar.set_yticklabels(labels)
        ax_hbar.xaxis.set_major_formatter(FuncFormatter(_rupee_formatter))
        ax_hbar.invert_yaxis()  # Highest expense at top

        # Add ₹ labels at the end of each bar
        for bar, amount in zip(bars, top_expenses["amount"]):
            width = bar.get_width()
            ax_hbar.text(
                width,
                bar.get_y() + bar.get_height() / 2,
                f" ₹{amount:,.0f}",
                va="center",
                ha="left",
                fontsize=9,
            )
    else:
        ax_hbar.text(0.5, 0.5, "No data", ha="center", va="center", fontsize=11)

    plt.tight_layout()

    # Save and display the dashboard
    output_file = "expense_report.png"
    try:
        fig.savefig(output_file, dpi=150, bbox_inches="tight")
        print(f"Dashboard saved as '{output_file}'.")
    except Exception as e:
        print(f"Failed to save dashboard image: {e}")

    plt.show()
    conn.close()


def main() -> None:
    """
    Allow this module to be executed as a standalone script.
    When run directly, it connects to 'expenses.db' in the current directory
    and generates the expense dashboard.
    """
    print("Generating expense dashboard from 'expenses.db'...")
    generate_expense_dashboard()


if __name__ == "__main__":
    main()

