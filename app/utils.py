from functools import wraps
from bson import ObjectId
from flask_smorest import abort
from flask_jwt_extended import jwt_required, current_user
from .db import employees


ROLES = {  # name: (level, base salary, allowance)
  "intern": (1, 15_000, 0.00),
  "developer": (2, 50_000, 0.10),
  "team_lead": (3, 75_000, 0.15),
  "manager": (4, 1_10_000, 0.20),
  "hr": (4, 30_000, 0.15),
  "admin": (5, 1_50_000, 0.25),
}

# Reuable to authorize allowed employee's action
def roles_required(*allowed):
  def decorator(fn):
      @wraps(fn)
      @jwt_required()
      def wrapper(*args, **kwargs):
          if current_user["role"] not in allowed:   # then: right role?
            abort(403, message="Not allowed")
          return fn(*args, **kwargs)          
      return wrapper

  return decorator

# check if employee exist
def validate_employee(id):
  emp = ObjectId.is_valid(id) and employees.find_one({
    "_id" : ObjectId(id),
    "is_deleted": False
    })

  if not emp:
    abort(404, message="Employee Not Found")

  return emp