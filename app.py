
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
import csv

# DATABASE CONNECTION
conn = sqlite3.connect("expense_tracker.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(expenses)")
columns = [col[1] for col in cursor.fetchall()]

required_columns = [
    "Expense_ID", "Date", "Category",
    "Description", "Amount", "Payment_Mode"
]

if not columns:
    cursor.execute("""
        CREATE TABLE expenses (
            Expense_ID INTEGER PRIMARY KEY,
            Date TEXT,
            Category TEXT,
            Description TEXT,
            Amount REAL,
            Payment_Mode TEXT
        )
    """)
elif not all(col in columns for col in required_columns):
    conn.close()
    raise SystemExit("Database columns do not match.")

conn.commit()


# ADD EXPENSE
def add_expense():
    category = category_box.get()
    description = description_entry.get().strip()
    amount = amount_entry.get().strip()
    payment = payment_box.get()

    if not category or not description or not amount or not payment:
        messagebox.showwarning("Warning", "Please fill all fields")
        return

    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Enter a valid positive amount")
        return

    cursor.execute(
        "SELECT COALESCE(MAX(Expense_ID), 0) + 1 FROM expenses"
    )
    new_id = cursor.fetchone()[0]

    cursor.execute("""
        INSERT INTO expenses
        (Expense_ID, Date, Category, Description, Amount, Payment_Mode)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        new_id, date.today().isoformat(),
        category, description, amount, payment
    ))

    conn.commit()
    description_entry.delete(0, tk.END)
    amount_entry.delete(0, tk.END)

    load_expenses()
    messagebox.showinfo("Success", "Expense added successfully!")


# LOAD ALL EXPENSES
def load_expenses():
    for item in expense_table.get_children():
        expense_table.delete(item)

    cursor.execute("""
        SELECT Expense_ID, Date, Category,
               Description, Amount, Payment_Mode
        FROM expenses
        ORDER BY Expense_ID DESC
    """)

    rows = cursor.fetchall()
    total = 0

    for row in rows:
        expense_table.insert("", tk.END, values=row)
        total += float(row[4] or 0)

    total_label.config(
        text=f"Total Spending: Rs. {total:,.2f}"
    )


# DELETE EXPENSE
def delete_expense():
    selected = expense_table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select an expense first")
        return

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this expense?"
    )

    if confirm:
        row = expense_table.item(selected[0])["values"]

        cursor.execute(
            "DELETE FROM expenses WHERE Expense_ID = ?",
            (row[0],)
        )

        conn.commit()
        load_expenses()
        messagebox.showinfo("Success", "Expense deleted successfully!")


# MONTHLY BUDGET
def check_budget():
    try:
        budget = float(budget_entry.get())

        if budget <= 0:
            raise ValueError

        cursor.execute("""
            SELECT COALESCE(SUM(Amount), 0)
            FROM expenses
            WHERE substr(Date, 1, 7) = ?
        """, (date.today().strftime("%Y-%m"),))

        monthly_total = cursor.fetchone()[0]

        if monthly_total > budget:
            messagebox.showwarning(
                "Budget Alert",
                f"Budget exceeded!\nMonthly spending: Rs. {monthly_total:.2f}"
            )
        else:
            messagebox.showinfo(
                "Budget Status",
                f"Monthly Budget: Rs. {budget:.2f}\n"
                f"Monthly Spending: Rs. {monthly_total:.2f}\n"
                f"Remaining Budget: Rs. {budget - monthly_total:.2f}"
            )

    except ValueError:
        messagebox.showerror("Error", "Enter a valid budget amount")


# SEARCH EXPENSES
def search_expenses():
    category = search_entry.get().strip()

    for item in expense_table.get_children():
        expense_table.delete(item)

    cursor.execute("""
        SELECT Expense_ID, Date, Category,
               Description, Amount, Payment_Mode
        FROM expenses
        WHERE Category LIKE ?
        ORDER BY Expense_ID DESC
    """, ('%' + category + '%',))

    rows = cursor.fetchall()
    total = 0

    for row in rows:
        expense_table.insert("", tk.END, values=row)
        total += float(row[4] or 0)

    total_label.config(
        text=f"Search Total: Rs. {total:,.2f}"
    )


# EXPORT CSV
def export_expenses():
    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")],
        title="Save Expenses"
    )

    if not file_path:
        return

    try:
        cursor.execute("""
            SELECT Expense_ID, Date, Category,
                   Description, Amount, Payment_Mode
            FROM expenses
            ORDER BY Expense_ID
        """)

        rows = cursor.fetchall()

        with open(file_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(required_columns)
            writer.writerows(rows)

        messagebox.showinfo(
            "Success",
            "Expenses exported to CSV successfully!"
        )

    except Exception as error:
        messagebox.showerror("Export Error", str(error))


# MAIN WINDOW
root = tk.Tk()
root.title("Personal Expense Tracker")
root.geometry("1100x850")
root.minsize(950, 700)
root.configure(bg="#f2f4f7")


# BUTTON HELPER: VISIBLE TEXT
def make_button(parent, text, command, color):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg="black",
        activebackground=color,
        activeforeground="black",
        font=("Arial", 10, "bold"),
        relief="raised",
        bd=2,
        padx=12,
        pady=7,
        highlightthickness=0
    )


# TITLE
tk.Label(
    root,
    text="PERSONAL EXPENSE TRACKER",
    font=("Arial", 22, "bold"),
    bg="#f2f4f7",
    fg="#1e3a8a"
).pack(pady=15)


# ADD EXPENSE FORM
form = tk.LabelFrame(
    root,
    text="ADD NEW EXPENSE",
    font=("Arial", 12, "bold"),
    bg="white",
    fg="black",
    padx=15,
    pady=15
)
form.pack(fill="x", padx=25, pady=10)

tk.Label(form, text="Category", bg="white", fg="black").grid(
    row=0, column=0, padx=10, pady=10
)

category_box = ttk.Combobox(
    form,
    values=["Food", "Travel", "Shopping", "Education", "Bills", "Other"],
    state="readonly"
)
category_box.grid(row=0, column=1, padx=10, pady=10)
category_box.set("Food")

tk.Label(form, text="Description", bg="white", fg="black").grid(
    row=0, column=2, padx=10, pady=10
)

description_entry = tk.Entry(form, width=22)
description_entry.grid(row=0, column=3, padx=10, pady=10)

tk.Label(form, text="Amount (Rs.)", bg="white", fg="black").grid(
    row=1, column=0, padx=10, pady=10
)

amount_entry = tk.Entry(form)
amount_entry.grid(row=1, column=1, padx=10, pady=10)

tk.Label(form, text="Payment Mode", bg="white", fg="black").grid(
    row=1, column=2, padx=10, pady=10
)

payment_box = ttk.Combobox(
    form,
    values=["Cash", "UPI", "Card", "Net Banking"],
    state="readonly"
)
payment_box.grid(row=1, column=3, padx=10, pady=10)
payment_box.set("UPI")


# ACTION BUTTONS
make_button(
    form, "Add Expense", add_expense, "#bfdbfe"
).grid(row=2, column=0, padx=10, pady=12)

make_button(
    form, "Delete Selected", delete_expense, "#fecaca"
).grid(row=2, column=1, padx=10, pady=12)

make_button(
    form, "Export Expenses to CSV", export_expenses, "#bbf7d0"
).grid(row=2, column=2, columnspan=2, padx=10, pady=12)


# MONTHLY BUDGET SECTION
budget_frame = tk.LabelFrame(
    root,
    text="MONTHLY BUDGET",
    font=("Arial", 12, "bold"),
    bg="white",
    fg="black",
    padx=15,
    pady=15
)
budget_frame.pack(fill="x", padx=25, pady=8)

tk.Label(
    budget_frame,
    text="Enter Monthly Budget (Rs.):",
    font=("Arial", 11, "bold"),
    bg="white",
    fg="black"
).pack(side="left", padx=10)

budget_entry = tk.Entry(budget_frame, width=20)
budget_entry.pack(side="left", padx=10)

make_button(
    budget_frame, "Check Budget", check_budget, "#bbf7d0"
).pack(side="left", padx=10)


# SEARCH SECTION
search_frame = tk.LabelFrame(
    root,
    text="SEARCH EXPENSES",
    font=("Arial", 12, "bold"),
    bg="white",
    fg="black",
    padx=15,
    pady=15
)
search_frame.pack(fill="x", padx=25, pady=8)

tk.Label(
    search_frame,
    text="Search Category:",
    font=("Arial", 11, "bold"),
    bg="white",
    fg="black"
).pack(side="left", padx=10)

search_entry = tk.Entry(search_frame, width=25)
search_entry.pack(side="left", padx=10)

make_button(
    search_frame, "Search", search_expenses, "#bfdbfe"
).pack(side="left", padx=10)

make_button(
    search_frame, "Show All", load_expenses, "#e2e8f0"
).pack(side="left", padx=10)


# EXPENSE TABLE
table_frame = tk.Frame(root)
table_frame.pack(fill="both", expand=True, padx=25, pady=10)

columns = (
    "Expense_ID", "Date", "Category",
    "Description", "Amount", "Payment_Mode"
)

expense_table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=12
)

headings = {
    "Expense_ID": "ID",
    "Date": "Date",
    "Category": "Category",
    "Description": "Description",
    "Amount": "Amount (Rs.)",
    "Payment_Mode": "Payment Mode"
}

for col in columns:
    expense_table.heading(col, text=headings[col])
    expense_table.column(col, width=150, anchor="center")

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=expense_table.yview
)
expense_table.configure(yscrollcommand=scrollbar.set)

expense_table.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")


# TOTAL SPENDING
total_label = tk.Label(
    root,
    text="Total Spending: Rs. 0.00",
    font=("Arial", 18, "bold"),
    bg="#f2f4f7",
    fg="#166534"
)
total_label.pack(pady=12)


# LOAD EXISTING RECORDS
load_expenses()


# CLOSE DATABASE SAFELY
def close_application():
    conn.close()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_application)
root.mainloop()
