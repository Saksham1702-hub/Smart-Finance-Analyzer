import pandas as pd
from pymongo.errors import DuplicateKeyError

from database import (
    setup_database,
    get_users_collection,
    get_transactions_collection
)

COLUMNS = ["ID", "Date", "Type", "Category", "Amount", "Payment", "Note"]

# Run once at module load — no need to call inside every function
setup_database()


# ---------------- USER FUNCTIONS ----------------
def save_user(full_name, username, email, password):
    users = get_users_collection()

    user = {
        "full_name": full_name,
        "username": username,
        "email": email,
        "password": password
    }

    try:
        users.insert_one(user)
        return True
    except DuplicateKeyError:
        return False


def validate_user(username, password):
    users = get_users_collection()

    user = users.find_one({
        "username": username,
        "password": password
    })

    return user


def check_user_exists(username, email):
    users = get_users_collection()

    existing_user = users.find_one({
        "$or": [
            {"username": username},
            {"email": email}
        ]
    })

    return existing_user is not None


# ---------------- TRANSACTION FUNCTIONS ----------------
def load_transactions(user_id=None):
    transactions = get_transactions_collection()

    if user_id is None:
        data = list(transactions.find({}, {"_id": 0, "user_id": 0}))
    else:
        data = list(transactions.find(
            {"user_id": str(user_id)},
            {"_id": 0, "user_id": 0}
        ))

    if not data:
        return pd.DataFrame(columns=COLUMNS)

    df = pd.DataFrame(data)

    for col in COLUMNS:
        if col not in df.columns:
            df[col] = ""

    return df[COLUMNS]


def save_transaction(transaction, user_id=None):
    transactions = get_transactions_collection()

    transaction_data = {
        "ID": int(transaction["ID"]),
        "user_id": str(user_id),
        "Date": transaction["Date"],
        "Type": transaction["Type"],
        "Category": transaction["Category"],
        "Amount": float(transaction["Amount"]),
        "Payment": transaction["Payment"],
        "Note": transaction["Note"]
    }

    transactions.insert_one(transaction_data)


def get_next_id(user_id=None):
    transactions = get_transactions_collection()

    if user_id is None:
        last_transaction = transactions.find_one(sort=[("ID", -1)])
    else:
        last_transaction = transactions.find_one(
            {"user_id": str(user_id)},
            sort=[("ID", -1)]
        )

    if last_transaction is None:
        return 1

    return int(last_transaction["ID"]) + 1


def delete_transaction_by_id(transaction_id, user_id=None):
    transactions = get_transactions_collection()

    if user_id is None:
        transactions.delete_one({"ID": int(transaction_id)})
    else:
        transactions.delete_one({
            "ID": int(transaction_id),
            "user_id": str(user_id)
        })