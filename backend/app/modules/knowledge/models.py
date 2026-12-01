from app.core.db import ID_TYPE, TimestampMixin, db


class KnowledgeArticle(TimestampMixin, db.Model):
    __tablename__ = "knowledge_articles"
    __bind_key__ = "kms"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    type = db.Column(db.String(20), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    summary = db.Column(db.String(280), nullable=True)
    body = db.Column(db.Text, nullable=False)
    current_version = db.Column(db.Integer, nullable=False, default=1)
    status = db.Column(db.String(20), nullable=False, default="draft", index=True)
    author_id = db.Column(ID_TYPE, nullable=True, index=True)
    published_at = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    tags = db.relationship("Tag", secondary="article_tags", lazy="selectin")
    versions = db.relationship(
        "ArticleVersion",
        backref="article",
        order_by="ArticleVersion.version.desc()",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    __table_args__ = (
        db.CheckConstraint("type IN ('sop', 'resep', 'faq')", name="ck_article_type"),
        db.CheckConstraint(
            "status IN ('draft', 'published', 'archived')", name="ck_article_status"
        ),
    )


class ArticleVersion(db.Model):
    __tablename__ = "article_versions"
    __bind_key__ = "kms"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    article_id = db.Column(
        ID_TYPE,
        db.ForeignKey("knowledge_articles.id"),
        nullable=False,
        index=True,
    )
    version = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(160), nullable=False)
    summary = db.Column(db.String(280), nullable=True)
    body = db.Column(db.Text, nullable=False)
    note = db.Column(db.Text, nullable=True)
    changed_by = db.Column(ID_TYPE, nullable=True)
    changed_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    __table_args__ = (
        db.UniqueConstraint("article_id", "version", name="uq_article_version"),
    )


class Tag(db.Model):
    __tablename__ = "tags"
    __bind_key__ = "kms"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    slug = db.Column(db.String(80), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)


class ArticleTag(db.Model):
    __tablename__ = "article_tags"
    __bind_key__ = "kms"

    article_id = db.Column(
        ID_TYPE,
        db.ForeignKey("knowledge_articles.id"),
        primary_key=True,
    )
    tag_id = db.Column(ID_TYPE, db.ForeignKey("tags.id"), primary_key=True)


class TrainingModule(TimestampMixin, db.Model):
    __tablename__ = "training_modules"
    __bind_key__ = "kms"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    title = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(80), nullable=False, default="Umum")
    description = db.Column(db.Text, nullable=True)
    content = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    questions = db.relationship(
        "TrainingQuestion",
        backref="module",
        order_by="TrainingQuestion.position.asc(), TrainingQuestion.id.asc()",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    @property
    def question_count(self) -> int:
        return len(self.questions)


class TrainingQuestion(db.Model):
    __tablename__ = "training_questions"
    __bind_key__ = "kms"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    module_id = db.Column(
        ID_TYPE,
        db.ForeignKey("training_modules.id"),
        nullable=False,
        index=True,
    )
    prompt = db.Column(db.Text, nullable=False)
    options = db.Column(db.JSON, nullable=False, default=list)
    correct_index = db.Column(db.Integer, nullable=False, default=0)
    position = db.Column(db.Integer, nullable=False, default=0)


class TrainingProgress(TimestampMixin, db.Model):
    __tablename__ = "training_progress"
    __bind_key__ = "kms"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    user_id = db.Column(ID_TYPE, nullable=False, index=True)
    module_id = db.Column(
        ID_TYPE,
        db.ForeignKey("training_modules.id"),
        nullable=False,
        index=True,
    )
    score = db.Column(db.Integer, nullable=False, default=0)
    completed_at = db.Column(db.DateTime, nullable=True)
    module = db.relationship("TrainingModule", lazy="joined")
    __table_args__ = (
        db.UniqueConstraint("user_id", "module_id", name="uq_training_progress"),
        db.CheckConstraint("score >= 0 AND score <= 100", name="ck_training_score"),
    )

    @property
    def module_title(self) -> str | None:
        return self.module.title if self.module else None
