from marshmallow import Schema, fields, validate


class AnnouncementSchema(Schema):
    id = fields.Int()
    author_id = fields.Int()
    title = fields.Str()
    body = fields.Str()
    audience_type = fields.Str()
    area_id = fields.Int(allow_none=True)
    branch_id = fields.Int(allow_none=True)
    published_at = fields.DateTime(allow_none=True)
    is_active = fields.Bool()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class AnnouncementInputSchema(Schema):
    title = fields.Str(required=True, validate=validate.Length(min=1, max=160))
    body = fields.Str(required=True, validate=validate.Length(min=1))
    audience_type = fields.Str(
        required=True, validate=validate.OneOf(["all", "area", "branch"])
    )
    area_id = fields.Int(load_default=None, allow_none=True)
    branch_id = fields.Int(load_default=None, allow_none=True)
    is_active = fields.Bool(load_default=True)


class NotificationSchema(Schema):
    id = fields.Int()
    user_id = fields.Int()
    announcement_id = fields.Int(allow_none=True)
    title = fields.Str()
    body = fields.Str()
    read_at = fields.DateTime(allow_none=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()
