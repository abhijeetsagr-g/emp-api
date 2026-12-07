from flask_smorest import Blueprint, abort
from werkzeug.security import check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, current_user
from .schemas import LoginSchema
from .db import employees

blp = Blueprint("auth", __name__, url_prefix="/auth")

@blp.route("/login", methods=["POST"])
@blp.arguments(LoginSchema)
def login(data):
  user = employees.find_one({"email" : data["email"]}, {"is_delected" : False})

  # validates the user
  if not user or not check_password_hash(user["password_hash"], data["password"]):
    abort(401, message="Invalid credentials")

  token = create_access_token(identity=str(user["_id"]))   # id must be a string
  return {"access_token": token}

@blp.route("/me", methods=["GET"])
@blp.doc(security=[{"bearerAuth": []}])  # shows the lock in Swagger
@jwt_required()
def me():
  return {"name": current_user["name"], "role": current_user["role"]}
