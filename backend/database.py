import sys
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from config import Config
import logging

logger = logging.getLogger(__name__)

db = None
history_collection = None
is_mongo_connected = False

# In-memory storage fallback if MongoDB is unreachable
in_memory_history = []

try:
    client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=2000)
    # Check server connection
    client.admin.command('ping')
    db = client.get_database()
    history_collection = db["analyses"]
    is_mongo_connected = True
    print("Successfully connected to MongoDB:", Config.MONGO_URI)
except (ConnectionFailure, ServerSelectionTimeoutError, Exception) as e:
    print(f"MongoDB connection warning ({e}). Using in-memory store fallback.")
    is_mongo_connected = False

def get_history_collection():
    return history_collection, is_mongo_connected, in_memory_history
