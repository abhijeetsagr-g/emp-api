from flask_smorest import Blueprint, abort
from flask_jwt_extended import current_user
from pymongo.errors import DuplicateKeyError
from werkzeug.security import generate_password_hash
from app.schemas import CreateSchema, EditSchema, AssignRoleSchema
from .db import employees
from .utils import roles_required, validate_employee

blp = Blueprint("employees", __name__, url_prefix="/employees")

# Create employee
@blp.route("", methods=["POST"])
@blp.doc(security=[{"bearerAuth":[]}])
@blp.arguments(CreateSchema)
@roles_required("hr", "admin")
def create_emp(data):
  if data["manager_id"]:
    validate_employee(data["manager_id"])

  data["password_hash"] = generate_password_hash(data.pop("password"))
  
  # defaults to intern since HR can create a user too
  data["role"] = "intern"
  data["is_delected"] = False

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
  if not emp:
      abort(404, message="Employee Not Found")

  if emp["role"] == "admin" and current_user["role"] != "admin":
      abort(403, message="Non-admin can't edit an admin")
  
  if not data:
      abort(400, message="Nothing to update")
  
  manager_id = data.get("manager_id")
  if manager_id:
      if manager_id == emp_id:
          abort(400, message="Cannot be your own manager")
      if not validate_employee(manager_id):
          abort(404, message="Manager Not Found")

  email = data.get("email")
  
  # check if the same email already exists
  if email and employees.find_one({"email": email, "_id": {"$ne": emp["_id"]}}):
    abort(409, message="Email already exists")

  employees.update_one({"_id": emp["_id"]}, {"$set": data})
  return {"message": "updated"}


# Asign New Role