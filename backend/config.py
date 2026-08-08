import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    AI_API_KEY = os.getenv("AI_API_KEY", "")
    AI_MODEL = os.getenv("AI_MODEL", "gemini-2.5-flash")
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/resumematch_db")
    PORT = int(os.getenv("PORT", 5000))
