from marshmallow import Schema, fields, validate

CATEGORY_VALUES = ["stock", "quality", "sales", "equipment"]
DATA_TYPE_VALUES = [
    "string",
    "integer",
    "decimal",
    "boolean",
    "enum",
    "list",
]
SOURCE_VALUES = ["tps", "user"]


class FactSchema(Schema):
    id = fields.Int()
    code = fields.Str()
    label = fields.Str()
    category = fields.Str()
    data_type = fields.Str()
    source = fields.Str()
    description = fields.Str(allow_none=True)
    is_active = fields.Bool()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class FactInputSchema(Schema):
    code = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    label = fields.Str(required=True, validate=validate.Length(min=1, max=160))
    category = fields.Str(required=True, validate=validate.OneOf(CATEGORY_VALUES))
    data_type = fields.Str(required=True, validate=validate.OneOf(DATA_TYPE_VALUES))
    source = fields.Str(load_default="user", validate=validate.OneOf(SOURCE_VALUES))
    description = fields.Str(load_default=None, allow_none=True)
    is_active = fields.Bool(load_default=True)


class RuleSchema(Schema):
    id = fields.Int()
    code = fields.Str()
    name = fields.Str()
    category = fields.Str()
    conditions = fields.Dict()
    conclusion = fields.Dict()
    explanation = fields.Str()
    priority = fields.Int()
    is_active = fields.Bool()
    source_article_id = fields.Int(allow_none=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class RuleInputSchema(Schema):
    code = fields.Str(required=True, validate=validate.Length(min=1, max=60))
    name = fields.Str(required=True, validate=validate.Length(min=1, max=160))
    category = fields.Str(required=True, validate=validate.OneOf(CATEGORY_VALUES))
    conditions = fields.Dict(required=True)
    conclusion = fields.Dict(required=True)
    explanation = fields.Str(required=True, validate=validate.Length(min=1))
    priority = fields.Int(load_default=100, validate=validate.Range(min=0, max=9999))
    is_active = fields.Bool(load_default=True)
    source_article_id = fields.Int(load_default=None, allow_none=True)


class ConsultationInputSchema(Schema):
    category = fields.Str(required=True, validate=validate.OneOf(CATEGORY_VALUES))
    branch_id = fields.Int(load_default=None, allow_none=True)
    item_id = fields.Int(load_default=None, allow_none=True)
    period_days = fields.Int(load_default=7, validate=validate.Range(min=1, max=90))
    input_facts = fields.Dict(load_default=dict)


class ConsultedFactSchema(Schema):
    code = fields.Str()
    label = fields.Str()
    value = fields.Raw(allow_none=True)
    operator = fields.Str()
    expected = fields.Raw(allow_none=True)


class ExpertResultSchema(Schema):
    rule_id = fields.Int(allow_none=True)
    rule_code = fields.Str(allow_none=True)
    rule_name = fields.Str(allow_none=True)
    priority = fields.Int(allow_none=True)
    conclusion = fields.Dict()
    explanation = fields.Str()
    facts_used = fields.List(fields.Nested(ConsultedFactSchema))


class ConsultationSchema(Schema):
    id = fields.Int()
    user_id = fields.Int()
    branch_id = fields.Int(allow_none=True)
    branch_name = fields.Str(allow_none=True)
    category = fields.Str()
    input_facts = fields.Dict()
    facts = fields.Dict()
    created_at = fields.DateTime()
    results = fields.List(fields.Nested(ExpertResultSchema))
