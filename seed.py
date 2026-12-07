from werkzeug.security import generate_password_hash
from app.db import employees

# clear previous
employees.delete_many({}) 

# seed database with dummy account
previous_emp_id = None
for role in ["admin", "manager", "team_lead", "developer", "intern"]:
    previous_emp_id = employees.insert_one({
        "name": role.title(), "email": f"{role}@example.com",
        "password_hash": generate_password_hash("Pass@123"),
        "role": role, "manager_id": str(previous_emp_id) if previous_emp_id else None,
        "is_deleted": False,
    }).inserted_id

print("Seeded")