## 💰 Python Expense Tracker CLI with Visualization

A simple yet powerful command-line Expense Tracker built with Python, SQLite, and Matplotlib.  
Track your daily spending, see summaries by category, and generate a clean 2x2 visual dashboard.

### Features
- **SQLite-backed storage**: Automatically creates `expenses.db` on first run with an `expenses` table.
- **CRUD operations**: Add, view, and delete individual expenses from a simple CLI menu.
- **Pretty tables**: Uses `tabulate` to display expenses and summaries in clean formatted tables.
- **Indian Rupee support**: All monetary values are shown with the ₹ symbol and proper formatting.
- **Summary view**: See total amount spent, number of expenses, and category-wise breakdown with share of total.
- **Visualization dashboard**:
  - Pie chart: **Spending by category**
  - Bar chart: **Category totals with ₹ labels on bars**
  - Line chart: **Daily spending trend with filled area**
  - Horizontal bar chart: **Top 7 individual expenses**
- **Standalone visualization**: `visualize.py` can be run directly to generate the dashboard.

### Tech Stack
- **Language**: Python 3.9+ (works on Windows, macOS, Linux)
- **Database**: SQLite (`expenses.db`)
- **Libraries**:
  - `matplotlib`
  - `pandas`
  - `tabulate`

### Project Structure
- **`tracker.py`**: Main CLI application (menu, add/view/delete, summary, visualize option).
- **`visualize.py`**: Generates a 2x2 matplotlib dashboard from `expenses.db`.
- **`requirements.txt`**: Python dependencies for the project.
- **`README.md`**: Project documentation.
- **`.gitignore`**: Ignores virtual environment, database file, cache, and generated report image.

### Setup & Run Instructions

1. **Clone or download the project folder**
   - Ensure all files are in a single folder, e.g., `D:/expense_tracker`.

2. **Install dependencies**

   ```bash
   pip install matplotlib pandas tabulate
   ```

3. **Run the CLI Expense Tracker**

   ```bash
   python tracker.py
   ```

   - Use the menu to:
     - **Add** new expenses
     - **View** existing entries
     - **Delete** by ID
     - See **Summary**
     - Open the **Visualize** dashboard (generates and shows `expense_report.png`)

5. **Run the visualization directly (optional)**

   ```bash
   python visualize.py
   ```

   - This will read from `expenses.db`, create a 2x2 matplotlib dashboard, save it as `expense_report.png`, and display it.

---

### 📸 FLOW

#### 1. Add Expense — Option 1
> Enter category, description, and amount to log a new expense.

![Add Expense](images/1.png)

---

#### 2. View All Expenses — Option 2
> Displays all recorded expenses in a formatted table with ID, date, category, description, and amount.

![View Expenses](images/2.png)

---

#### 3. Summary by Category — Option 4
> Shows total spending per category and each category's share of total spend.

![Summary](images/4.png)

---

#### 4. Visualization Dashboard — Option 5
> Generates a 2x2 matplotlib chart dashboard saved as `expense_report.png`.

![Dashboard (part 1)](images/5.png)

![Dashboard (part 2)](images/5_image.png)

---

#### 5. Delete Expense — Option 3
> Enter an expense ID to permanently remove it from the database.

![Delete Expense](images/3.png)

---
