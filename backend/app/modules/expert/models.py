from app.core.db import ID_TYPE, TimestampMixin, db

CATEGORIES = ("stock", "quality", "sales", "equipment")


class ExpertFact(TimestampMixin, db.Model):
    __tablename__ = "es_facts"
    __bind_key__ = "es"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    code = db.Column(db.String(80), nullable=False, unique=True, index=True)
    label = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(20), nullable=False, index=True)
    data_type = db.Column(db.String(20), nullable=False, default="string")
    source = db.Column(db.String(20), nullable=False, default="user")
    description = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    __table_args__ = (
        db.CheckConstraint(
            "category in ('stock','quality','sales','equipment')",
            name="ck_es_fact_category",
        ),
        db.CheckConstraint(
            "data_type in ('string','integer','decimal','boolean','enum','list')",
            name="ck_es_fact_data_type",
        ),
        db.CheckConstraint("source in ('tps','user')", name="ck_es_fact_source"),
    )


class ExpertRule(TimestampMixin, db.Model):
    __tablename__ = "es_rules"
    __bind_key__ = "es"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    code = db.Column(db.String(60), nullable=False, unique=True, index=True)
    name = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(20), nullable=False, index=True)
    conditions = db.Column(db.JSON, nullable=False, default=dict)
    conclusion = db.Column(db.JSON, nullable=False, default=dict)
    explanation = db.Column(db.Text, nullable=False)
    priority = db.Column(db.Integer, nullable=False, default=100)
    is_active = db.Column(db.Boolean, nullable=False, default=True, index=True)
    source_article_id = db.Column(ID_TYPE, nullable=True, index=True)
    __table_args__ = (
        db.CheckConstraint(
            "category in ('stock','quality','sales','equipment')",
            name="ck_es_rule_category",
        ),
        db.CheckConstraint("priority >= 0", name="ck_es_rule_priority"),
    )


class ExpertSession(db.Model):
    __tablename__ = "es_sessions"
    __bind_key__ = "es"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    user_id = db.Column(ID_TYPE, nullable=False, index=True)
    branch_id = db.Column(ID_TYPE, nullable=True, index=True)
    category = db.Column(db.String(20), nullable=False, index=True)
    input_facts = db.Column(db.JSON, nullable=False, default=dict)
    facts_snapshot = db.Column(db.JSON, nullable=False, default=dict)
    created_at = db.Column(
        db.DateTime, server_default=db.func.now(), nullable=False, index=True
    )
    __table_args__ = (
        db.CheckConstraint(
            "category in ('stock','quality','sales','equipment')",
            name="ck_es_session_category",
        ),
    )


class ExpertResult(db.Model):
    __tablename__ = "es_results"
    __bind_key__ = "es"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    session_id = db.Column(
        ID_TYPE,
        db.ForeignKey("es_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    rule_id = db.Column(ID_TYPE, nullable=True, index=True)
    conclusion = db.Column(db.JSON, nullable=False, default=dict)
    explanation = db.Column(db.Text, nullable=False)
    facts_used = db.Column(db.JSON, nullable=False, default=list)
    created_at = db.Column(
        db.DateTime, server_default=db.func.now(), nullable=False, index=True
    )
