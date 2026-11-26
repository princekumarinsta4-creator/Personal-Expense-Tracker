
import pandas as pd
import matplotlib.pyplot as plt

# Load expense data
df = pd.read_csv("expenses.csv")

# Category wise spending
category_data = df.groupby("Category")["Amount"].sum()

plt.figure(figsize=(9, 5))
category_data.sort_values().plot(kind="bar")

plt.title("Category Wise Expenses")
plt.xlabel("Category")
plt.ylabel("Amount (Rs.)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig("category_chart.png")
plt.show()

# Payment mode analysis
payment_data = df.groupby("Payment_Mode")["Amount"].sum()

plt.figure(figsize=(7, 7))
payment_data.plot(kind="pie", autopct="%1.1f%%")

plt.title("Payment Mode Distribution")
plt.ylabel("")

plt.savefig("payment_chart.png")
plt.show()

print("Charts created successfully!")
