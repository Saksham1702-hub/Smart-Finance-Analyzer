from pymongo import MongoClient
from pymongo.errors import ConnectionFailure


# ---------------- MONGODB CONFIG ----------------
MONGO_URI = "mongodb://localhost:27017/"
DATABASE_NAME = "smart_finance_analyzer"


# ---------------- CONNECTION ----------------
def get_client():
    """
    Creates MongoDB client connection.
    Local MongoDB must be running for this to work.
    """
    client = MongoClient(MONGO_URI)
    return client


def get_database():
    """
    Returns the project database.
    If database does not exist, MongoDB creates it automatically
    when data is inserted.
    """
    client = get_client()
    database = client[DATABASE_NAME]
    return database


# ---------------- COLLECTIONS ----------------
def get_users_collection():
    """
    Returns users collection.
    Used for signup and login.
    """
    db = get_database()
    return db["users"]


def get_transactions_collection():
    """
    Returns transactions collection.
    Used for storing user transactions.
    """
    db = get_database()
    return db["transactions"]


# ---------------- DATABASE SETUP ----------------
def setup_database():
    """
    Creates useful indexes for users and transactions.
    MongoDB collections are created automatically when data is inserted.
    """
    users = get_users_collection()
    transactions = get_transactions_collection()

    # Username and email should be unique
    users.create_index("username", unique=True)
    users.create_index("email", unique=True)

    # Helps load transactions for a specific user faster
    transactions.create_index("user_id")


# ---------------- CONNECTION TEST ----------------
def test_connection():
    """
    Checks whether MongoDB is connected properly.
    """
    try:
        client = get_client()
        client.admin.command("ping")
        print("MongoDB connected successfully.")
        return True

    except ConnectionFailure:
        print("MongoDB connection failed.")
        return False

    except Exception as e:
        print("MongoDB error:", e)
        return False