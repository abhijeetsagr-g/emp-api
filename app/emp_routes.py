from flask_smorest import Blueprint
from .utils import roles_required

blp = Blueprint("employees", __name__, url_prefix="/employees")

@blp.route("", methods=["POST"])
@blp.doc(security=[{"bearerAuth":[]}])
@roles_required("hr", "admin")
def create_emp():
  return {"message": "you are allowed to create"}
