from marshmallow import Schema, fields, validate

from app.utils import ROLES

class LoginSchema(Schema):
  email = fields.Email(required=True)
  password = fields.Str(required=True)

class CreateSchema(LoginSchema):
  name = fields.Str(required=True, validate=validate.Length(min=1))
  manager_id = fields.Str(load_default=None)

class EditSchema(Schema):
  name = fields.Str(validate=validate.Length(min=1))
  email = fields.Email()
  manager_id = fields.Str(allow_none=True)

class AssignRoleSchema(Schema):
  role = fields.Str(required=True, validate=validate.OneOf(ROLES))