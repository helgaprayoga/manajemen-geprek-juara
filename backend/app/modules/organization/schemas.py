from marshmallow import Schema, fields


class AreaSchema(Schema):
    id = fields.Int()
    code = fields.Str()
    name = fields.Str()


class BranchSchema(Schema):
    id = fields.Int()
    area_id = fields.Int()
    code = fields.Str()
    name = fields.Str()
    is_active = fields.Bool()


class WarehouseSchema(Schema):
    id = fields.Int()
    branch_id = fields.Int(allow_none=True)
    code = fields.Str()
    name = fields.Str()
    type = fields.Str()
