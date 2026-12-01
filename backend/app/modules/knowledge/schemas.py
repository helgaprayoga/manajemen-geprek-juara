from marshmallow import Schema, fields, validate


class TagSchema(Schema):
    id = fields.Int()
    name = fields.Str()
    slug = fields.Str()


class ArticleVersionSchema(Schema):
    id = fields.Int()
    version = fields.Int()
    title = fields.Str()
    summary = fields.Str(allow_none=True)
    body = fields.Str()
    note = fields.Str(allow_none=True)
    changed_by = fields.Int(allow_none=True)
    changed_at = fields.DateTime()


class ArticleSchema(Schema):
    id = fields.Int()
    type = fields.Str()
    title = fields.Str()
    summary = fields.Str(allow_none=True)
    body = fields.Str()
    current_version = fields.Int()
    status = fields.Str()
    author_id = fields.Int(allow_none=True)
    published_at = fields.DateTime(allow_none=True)
    is_active = fields.Bool()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()
    tags = fields.Nested(TagSchema, many=True)


class ArticleDetailSchema(ArticleSchema):
    versions = fields.Nested(ArticleVersionSchema, many=True)


class ArticleInputSchema(Schema):
    type = fields.Str(required=True, validate=validate.OneOf(["sop", "resep", "faq"]))
    title = fields.Str(required=True, validate=validate.Length(min=1, max=160))
    summary = fields.Str(
        load_default=None, allow_none=True, validate=validate.Length(max=280)
    )
    body = fields.Str(required=True, validate=validate.Length(min=1))
    status = fields.Str(
        load_default="draft",
        validate=validate.OneOf(["draft", "published", "archived"]),
    )
    is_active = fields.Bool(load_default=True)
    tags = fields.List(fields.Str(), load_default=list)
    note = fields.Str(load_default=None, allow_none=True)


class ArticleListMetaSchema(Schema):
    page = fields.Int()
    per_page = fields.Int()
    total = fields.Int()
    pages = fields.Int()


class ArticleListSchema(Schema):
    items = fields.Nested(ArticleSchema, many=True)
    meta = fields.Nested(ArticleListMetaSchema)


class QuestionSchema(Schema):
    id = fields.Int()
    prompt = fields.Str()
    options = fields.List(fields.Str())
    position = fields.Int()
    correct_index = fields.Int(allow_none=True)


class TrainingModuleSchema(Schema):
    id = fields.Int()
    title = fields.Str()
    category = fields.Str()
    description = fields.Str(allow_none=True)
    content = fields.Str(allow_none=True)
    is_active = fields.Bool()
    question_count = fields.Int()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class TrainingModuleDetailSchema(TrainingModuleSchema):
    questions = fields.Nested(QuestionSchema, many=True)


class QuestionInputSchema(Schema):
    prompt = fields.Str(required=True, validate=validate.Length(min=1))
    options = fields.List(fields.Str(), required=True, validate=validate.Length(min=2))
    correct_index = fields.Int(required=True, validate=validate.Range(min=0))
    position = fields.Int(load_default=0)


class TrainingModuleInputSchema(Schema):
    title = fields.Str(required=True, validate=validate.Length(min=1, max=160))
    category = fields.Str(load_default="Umum", validate=validate.Length(max=80))
    description = fields.Str(load_default=None, allow_none=True)
    content = fields.Str(load_default=None, allow_none=True)
    is_active = fields.Bool(load_default=True)
    questions = fields.List(fields.Nested(QuestionInputSchema), load_default=list)


class TrainingSubmitSchema(Schema):
    answers = fields.List(fields.Int(), required=True)


class TrainingProgressSchema(Schema):
    id = fields.Int()
    user_id = fields.Int()
    module_id = fields.Int()
    module_title = fields.Str(allow_none=True)
    score = fields.Int()
    completed_at = fields.DateTime(allow_none=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()
