import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
db = MongoClient(os.getenv("MONGO_URI"))["emp_db"]
employees = db["employees"]

# rejects same email
employees.create_index("email", unique=True)