from marshmallow import Schema, fields, validate


class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True)


class TokenSchema(Schema):
    access_token = fields.Str()
    refresh_token = fields.Str()
    token_type = fields.Str()
    actor_type = fields.Str()
    user = fields.Dict()


class UserSchema(Schema):
    id = fields.Int()
    email = fields.Str()
    full_name = fields.Str()
    is_active = fields.Bool()
    roles = fields.List(fields.Str())
    permissions = fields.List(fields.Str())


class MeSchema(Schema):
    actor_type = fields.Str()
    user_id = fields.Int(allow_none=True)
    customer_id = fields.Int(allow_none=True)
    email = fields.Str(allow_none=True)
    full_name = fields.Str(allow_none=True)
    roles = fields.List(fields.Str())
    permissions = fields.List(fields.Str())
    scope_all = fields.Bool()
    branch_ids = fields.List(fields.Int())
    area_ids = fields.List(fields.Int())
    warehouse_ids = fields.List(fields.Int())


class CustomerRegisterSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(
        required=True, load_only=True, validate=validate.Length(min=8)
    )
    full_name = fields.Str(required=True, validate=validate.Length(min=2))
    phone = fields.Str(allow_none=True, validate=validate.Length(max=30))
