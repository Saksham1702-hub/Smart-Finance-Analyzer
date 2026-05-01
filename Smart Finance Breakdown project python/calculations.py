import pandas as pd
import numpy as np

# Single source of truth for the default budget
DEFAULT_BUDGET = 10000


def get_total_income(df):
    if df.empty:
        return 0

    income_df = df[df["Type"].str.lower() == "income"]

    if income_df.empty:
        return 0

    # FIX: was only returning the last row's amount — now sums all income rows
    return income_df["Amount"].astype(float).sum()


def get_total_expense(df):
    if df.empty:
        return 0

    expense_df = df[df["Type"].str.lower() == "expense"]
    return expense_df["Amount"].astype(float).sum()


def get_savings(df):
    return get_total_income(df) - get_total_expense(df)


def get_monthly_spend(df):
    if df.empty:
        return 0

    expense_df = df[df["Type"].str.lower() == "expense"]

    if expense_df.empty:
        return 0

    return expense_df["Amount"].astype(float).sum()


def get_highest_category(df):
    if df.empty:
        return "None"

    expense_df = df[df["Type"].str.lower() == "expense"]

    if expense_df.empty:
        return "None"

    category_totals = expense_df.groupby("Category")["Amount"].sum()

    if category_totals.empty:
        return "None"

    return category_totals.idxmax()


def get_average_expense(df):
    if df.empty:
        return 0

    expense_df = df[df["Type"].str.lower() == "expense"]

    if expense_df.empty:
        return 0

    return np.mean(expense_df["Amount"].astype(float))


def get_budget_left(df, monthly_budget=DEFAULT_BUDGET):
    return monthly_budget - get_total_expense(df)


def get_budget_alert(df, monthly_budget=DEFAULT_BUDGET):
    total_expense = get_total_expense(df)

    if total_expense > monthly_budget:
        return "⚠ Budget crossed! Spending is too high."
    elif total_expense > monthly_budget * 0.8:
        return "⚠ You have used more than 80% of your budget."
    else:
        return "⚠ No budget alerts yet."


def get_anomaly_alert(df):
    if df.empty:
        return "🔍 No unusual spending detected."

    expense_df = df[df["Type"].str.lower() == "expense"].copy()

    if len(expense_df) < 3:
        return "🔍 Not enough data for anomaly detection."

    expense_df["Amount"] = expense_df["Amount"].astype(float)
    average = expense_df["Amount"].mean()
    highest = expense_df["Amount"].max()

    if highest > average * 2:
        return f"🔍 Unusual spending detected: ₹{int(highest)}"
    else:
        return "🔍 No unusual spending detected."


def get_subscription_alert(df):
    if df.empty:
        return "🔁 No subscriptions detected."

    expense_df = df[df["Type"].str.lower() == "expense"].copy()
    repeated = expense_df.groupby(["Category", "Amount"]).size()
    repeated = repeated[repeated >= 2]

    if not repeated.empty:
        category = repeated.index[0][0]
        amount = repeated.index[0][1]
        return f"🔁 Possible subscription: {category} ₹{amount}"
    else:
        return "🔁 No subscriptions detected."


def get_badge(df):
    savings = get_savings(df)

    if savings >= 5000:
        return "Smart Saver"
    elif savings >= 1000:
        return "Good Saver"
    elif savings >= 0:
        return "Beginner Tracker"
    else:
        return "Overspending Alert" 