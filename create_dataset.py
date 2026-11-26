
import pandas as pd
import random
from datetime import date, timedelta

categories = {
    "Food": ["Restaurant", "Groceries", "Snacks"],
    "Transport": ["Bus", "Metro", "Cab"],
    "Shopping": ["Clothes", "Shoes", "Accessories"],
    "Bills": ["Electricity", "Internet", "Mobile Recharge"],
    "Entertainment": ["Movies", "Games", "Subscription"],
    "Health": ["Medicine", "Doctor", "Fitness"],
    "Education": ["Books", "Courses", "Stationery"]
}

payment_modes = ["Cash", "UPI", "Debit Card", "Credit Card"]

random.seed(42)

expenses = []
start_date = date(2026, 1, 1)

for i in range(1, 101):
    category = random.choice(list(categories.keys()))
    description = random.choice(categories[category])
    amount = random.randint(100, 3000)
    expense_date = start_date + timedelta(days=random.randint(0, 180))

    expenses.append({
        "Expense_ID": i,
        "Date": expense_date,
        "Category": category,
        "Description": description,
        "Amount": amount,
        "Payment_Mode": random.choice(payment_modes)
    })

df = pd.DataFrame(expenses)
df.to_csv("expenses.csv", index=False)

print("Dataset created successfully!")
print("Total Records:", len(df))
print(df.head())
