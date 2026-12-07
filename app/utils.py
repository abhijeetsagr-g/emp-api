from functools import wraps
from flask_smorest import abort
from flask_jwt_extended import jwt_required, current_user

# Reuable to authorize  allowed user's action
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

