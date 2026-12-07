from datetime import datetime, timezone
from flask_smorest import Blueprint, abort
from flask_jwt_extended import current_user, jwt_required
from pymongo.errors import DuplicateKeyError
from werkzeug.security import generate_password_hash
from app.schemas import CreateSchema, EditSchema, AssignRoleSchema
from .db import employees
from .utils import roles_required, validate_employee, ROLES

blp = Blueprint("employees", __name__, url_prefix="/employees")

# Create employee
@blp.route("/create", methods=["POST"])
@blp.doc(security=[{"bearerAuth":[]}])
@blp.arguments(CreateSchema)
@roles_required("hr", "admin")
def create_emp(data):
  if data["manager_id"]:
    validate_employee(data["manager_id"])

  data["password_hash"] = generate_password_hash(data.pop("password"))
  
  # defaults to intern since HR can create a user too
  data["role"] = "intern"
  data["is_deleted"] = False

  try:
    result = employees.insert_one(data)
  except DuplicateKeyError:
    abort(409, message="Email already exists")

  return {"id": str(result.inserted_id)}, 201

# Edit Employee 
@blp.route("/<emp_id>", methods=["PATCH"])
@blp.doc(security=[{"bearerAuth": []}])
@roles_required("admin", "hr")
@blp.arguments(EditSchema)
def edit_emp(data, emp_id):
  emp = validate_employee(emp_id)

  if emp["role"] == "admin" and current_user["role"] != "admin":
      abort(403, message="Non-admin can't edit an admin")
  
  if not data:
      abort(400, message="Nothing to update")
  
  manager_id = data.get("manager_id")
  if manager_id:
      if manager_id == emp_id:
          abort(400, message="Cannot be your own manager")
      if not validate_employee(manager_id):
          abort(404, message="Manager not Found")

  email = data.get("email")
  
  # check if the same email already exists
  if email and employees.find_one({"email": email, "_id": {"$ne": emp["_id"]}}):
    abort(409, message="Email already exists")

  employees.update_one({"_id": emp["_id"]}, {"$set": data})
  return {"message": "updated"}

# Assign Role
@blp.route("/<emp_id>/role", methods=["PATCH"])
@blp.doc(security=[{"bearerAuth": []}])
@roles_required("admin")
@blp.arguments(AssignRoleSchema)
def assign_role(data, emp_id):
  emp = validate_employee(emp_id)

  if emp["_id"] == current_user["_id"]:
    abort(403, message="Can't change your own role")

  employees.update_one({"_id": emp["_id"]}, {"$set": data})
  return {"message": "new role assigned"}


# Delete Employee
@blp.route("/<emp_id>", methods=["DELETE"])
@blp.doc(security=[{"bearerAuth": []}])
@roles_required("admin")
def del_emp(emp_id):
  emp = validate_employee(emp_id)

  if emp["_id"] == current_user["_id"]:
    abort(403, message="Can't delete yourself")

  # soft delete, not removing from the database.
  employees.update_one(
    {"_id": emp["_id"]}, {"$set" : {
    "is_deleted" : True,
    "deleted_at" : datetime.now(timezone.utc)
  }})

  return {"message" : "deleted successfully"}


# Check Salary
@blp.route("/<emp_id>/salary", methods=["GET"])
@blp.doc(security=[{"bearerAuth": []}])
@jwt_required()
def salary_cal(emp_id):
  emp = validate_employee(emp_id)
  if (emp["_id"] != current_user["_id"]):
    if (emp["role"] not in ["admin", "hr"]):
      abort(403, message="Can't be accessed")
  
  level, base, allowance = ROLES[emp["role"]]    # here emp IS correct
  reports = employees.count_documents({"manager_id": emp_id, "is_deleted": False})

  allowance_amount = base * allowance
  bonus = reports * 2000      # 2000 per direct report

  return {
    "role": emp["role"],
    "level": level,
    "base": base,
    "allowance": allowance_amount,
    "reports": reports,
    "bonus": bonus,
    "total": base + allowance_amount + bonus,
  }