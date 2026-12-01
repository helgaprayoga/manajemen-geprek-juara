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
    roles = fields.List(fields.Str(), attribute="role_codes")
    permissions = fields.List(fields.Str(), attribute="permission_codes")


class UserCreateSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(
        required=True, load_only=True, validate=validate.Length(min=8)
    )
    full_name = fields.Str(required=True, validate=validate.Length(min=2))
    role_codes = fields.List(
        fields.Str(), required=True, validate=validate.Length(min=1)
    )
    assignments = fields.List(fields.Nested("AssignmentInputSchema"), load_default=[])


class UserUpdateSchema(Schema):
    email = fields.Email()
    full_name = fields.Str(validate=validate.Length(min=2))
    is_active = fields.Bool()
    role_codes = fields.List(fields.Str(), validate=validate.Length(min=1))


class AssignmentInputSchema(Schema):
    scope_type = fields.Str(
        required=True, validate=validate.OneOf(["all", "warehouse", "area", "branch"])
    )
    scope_id = fields.Int(allow_none=True)


class AssignmentSchema(AssignmentInputSchema):
    id = fields.Int()


class RoleSchema(Schema):
    id = fields.Int()
    code = fields.Str()
    name = fields.Str()
    permissions = fields.List(fields.Str(), attribute="permission_codes")


class RoleInputSchema(Schema):
    code = fields.Str(required=True, validate=validate.Length(min=2, max=60))
    name = fields.Str(required=True, validate=validate.Length(min=2, max=120))
    permission_codes = fields.List(fields.Str(), load_default=[])


class PermissionSchema(Schema):
    id = fields.Int()
    code = fields.Str()
    name = fields.Str()


class PasswordChangeSchema(Schema):
    current_password = fields.Str(required=True, load_only=True)
    new_password = fields.Str(
        required=True, load_only=True, validate=validate.Length(min=8)
    )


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


class CustomerUpdateSchema(Schema):
    full_name = fields.Str(validate=validate.Length(min=2))
    phone = fields.Str(allow_none=True, validate=validate.Length(max=30))


class CustomerSchema(Schema):
    id = fields.Int()
    email = fields.Email()
    full_name = fields.Str()
    phone = fields.Str(allow_none=True)
