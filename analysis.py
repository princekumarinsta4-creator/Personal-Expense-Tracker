
import pandas as pd

df = pd.read_csv("expenses.csv")

print("\n===== EXPENSE DATA ANALYSIS =====")

print("\nTotal Expenses:", len(df))

print("Total Spending: Rs.", df["Amount"].sum())

print("Average Expense: Rs.", round(df["Amount"].mean(), 2))

print("\n===== CATEGORY WISE SPENDING =====")
print(df.groupby("Category")["Amount"].sum().sort_values(ascending=False))

print("\n===== PAYMENT MODE ANALYSIS =====")
print(df.groupby("Payment_Mode")["Amount"].sum())

print("\n===== HIGHEST EXPENSE =====")
print(df.loc[df["Amount"].idxmax()])

print("\nAnalysis completed successfully!")
