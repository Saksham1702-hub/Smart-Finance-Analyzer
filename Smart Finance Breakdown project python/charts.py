import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

matplotlib.use("TkAgg")


def show_message(title, message):
    try:
        from tkinter import messagebox
        messagebox.showinfo(title, message)
    except Exception:
        print(message)


# ---------------- PIE CHART ----------------
def show_category_pie_chart(df):
    if df.empty:
        show_message("No Data", "No data available for pie chart.")
        return

    df = df.copy()
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    df = df.dropna(subset=["Amount"])

    expense_df = df[df["Type"].astype(str).str.lower() == "expense"].copy()

    if expense_df.empty:
        show_message("No Expense Data", "Add Expense transactions first to view pie chart.")
        return

    data = expense_df.groupby("Category")["Amount"].sum()

    if data.empty:
        show_message("No Data", "No category data available.")
        return

    plt.figure(figsize=(6, 6))
    plt.pie(data, labels=data.index, autopct="%1.1f%%", startangle=90)
    plt.title("Spending by Category")
    plt.tight_layout()
    plt.show(block=False)


# ---------------- MONTHLY TREND ----------------
def show_monthly_trend(df):
    if df.empty:
        show_message("No Data", "No data available for monthly trend.")
        return

    df = df.copy()
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    df["Date"] = pd.to_datetime(df["Date"], format="%d-%m-%Y", errors="coerce")
    df = df.dropna(subset=["Date", "Amount"])

    expense_df = df[df["Type"].astype(str).str.lower() == "expense"].copy()

    if expense_df.empty:
        show_message("No Expense Data", "Add Expense transactions first to view monthly trend.")
        return

    expense_df["Month"] = expense_df["Date"].dt.month
    monthly = expense_df.groupby("Month")["Amount"].sum()

    if monthly.empty:
        show_message("No Data", "No monthly data available.")
        return

    plt.figure(figsize=(7, 5))
    plt.plot(monthly.index, monthly.values, marker="o")
    plt.title("Monthly Spending Trend")
    plt.xlabel("Month")
    plt.ylabel("Amount")
    plt.grid(True)
    plt.tight_layout()
    plt.show(block=False)


# ---------------- HEATMAP ----------------
def show_expense_heatmap(df):
    if df.empty:
        show_message("No Data", "No data available for heatmap.")
        return

    df = df.copy()
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    df["Date"] = pd.to_datetime(df["Date"], format="%d-%m-%Y", errors="coerce")
    df = df.dropna(subset=["Date", "Amount"])

    expense_df = df[df["Type"].astype(str).str.lower() == "expense"].copy()

    if expense_df.empty:
        show_message("No Expense Data", "Add Expense transactions first to view heatmap.")
        return

    expense_df["Day"] = expense_df["Date"].dt.day
    expense_df["Month"] = expense_df["Date"].dt.month

    pivot = expense_df.pivot_table(
        values="Amount",
        index="Day",
        columns="Month",
        aggfunc="sum",
        fill_value=0
    )

    if pivot.empty:
        show_message("No Data", "No heatmap data available.")
        return

    plt.figure(figsize=(7, 5))
    plt.imshow(pivot, aspect="auto")
    plt.title("Expense Heatmap")
    plt.xlabel("Month")
    plt.ylabel("Day")
    plt.xticks(range(len(pivot.columns)), pivot.columns)
    plt.yticks(range(len(pivot.index)), pivot.index)
    plt.colorbar(label="Amount")
    plt.tight_layout()
    plt.show(block=False)


# ---------------- CORRELATION ----------------
def show_correlation_chart(df):
    if df.empty:
        show_message("No Data", "No data available for correlation chart.")
        return

    df = df.copy()
    df["ID"] = pd.to_numeric(df["ID"], errors="coerce")
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")

    numeric_df = df[["ID", "Amount"]].dropna()

    if len(numeric_df) < 2:
        show_message("Not Enough Data", "Add at least 2 transactions to view correlation chart.")
        return

    corr = numeric_df.corr()

    plt.figure(figsize=(5, 4))
    plt.imshow(corr)
    plt.xticks(range(len(corr.columns)), corr.columns)
    plt.yticks(range(len(corr.columns)), corr.columns)
    plt.title("Correlation Matrix")
    plt.colorbar()
    plt.tight_layout()
    plt.show(block=False)