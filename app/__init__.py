import os
from flask import Flask
from flask_smorest import Api
from flask_jwt_extended import JWTManager
from bson import ObjectId
from .db import employees

from .auth import blp as auth_blp
from .emp_routes import blp as emp_blp

def create_app():
  app = Flask(__name__)

  app.config.update(
    API_TITLE="Employee API", API_VERSION="v1",

    # Configure Swagger
    OPENAPI_VERSION="3.0.3", OPENAPI_URL_PREFIX="/",
    OPENAPI_SWAGGER_UI_PATH="/docs",
    OPENAPI_SWAGGER_UI_URL="https://cdn.jsdelivr.net/npm/swagger-ui-dist/",
    API_SPEC_OPTIONS={"components": {"securitySchemes": {
      "bearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}}}},
  
    # Configure jWT
    JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY")
  )
  jwt = JWTManager(app)

  # runs on every protected request: deleted users are locked out
  @jwt.user_lookup_loader
  def load_user(_header, data):
    return employees.find_one({"_id": ObjectId(data["sub"])}, {"is_delected" : False})

  api = Api(app)
  api.register_blueprint(auth_blp)
  api.register_blueprint(emp_blp)
  return app