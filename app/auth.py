from flask_smorest import Blueprint
from .schemas import LoginSchema

blp = Blueprint("auth", __name__, url_prefix="/auth")

@blp.route("/login", methods=["POST"])
@blp.arguments(LoginSchema)
def login(data):
    return {"you_sent": data["email"]}
