
import pandas as pd
import sqlite3

# Read CSV dataset
df = pd.read_csv("expenses.csv")

# Create database connection
connection = sqlite3.connect("expense_tracker.db")

# Store data in SQL table
df.to_sql("expenses", connection, if_exists="replace", index=False)

print("Database created successfully!")

# Total expenses query
query = """
SELECT SUM(Amount) AS Total_Spending
FROM expenses
"""

result = pd.read_sql_query(query, connection)

print("\nTotal Spending:")
print(result)

# Category wise spending
query = """
SELECT Category, SUM(Amount) AS Total
FROM expenses
GROUP BY Category
ORDER BY Total DESC
"""

result = pd.read_sql_query(query, connection)

print("\nCategory Wise Spending:")
print(result)

connection.close()

print("\nSQL Analysis Completed!")

