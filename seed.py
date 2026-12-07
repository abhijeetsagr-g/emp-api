from werkzeug.security import generate_password_hash
from app.db import employees

# clear previous on each launch
employees.delete_many({}) 

# dummy account
employees.insert_one({
  "name" : "Admin",
  "email": "admin@example.com",
  "password_hash": generate_password_hash("Pass@123"),  # never store the real password
  "role": "admin",
  "manager_id": None,
  "is_deleted": False,
})

print("Seeded")