from app.core.db import ID_TYPE, db


class DecisionParam(db.Model):
    __tablename__ = "decision_params"
    __bind_key__ = "dss"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    key = db.Column(db.String(80), nullable=False, index=True)
    value = db.Column(db.JSON, nullable=False)
    scope = db.Column(db.String(80), nullable=False, default="global")
    __table_args__ = (
        db.UniqueConstraint("key", "scope", name="uq_decision_param_key_scope"),
    )


class MenuFeature(db.Model):
    __tablename__ = "menu_features"
    __bind_key__ = "dss"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    menu_id = db.Column(ID_TYPE, nullable=False, index=True)
    branch_id = db.Column(ID_TYPE, nullable=False, index=True)
    qty_30d = db.Column(db.Integer, nullable=False, default=0)
    popularity_rank = db.Column(db.Integer, nullable=False, default=0)
    avg_price = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    margin_pct = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    updated_at = db.Column(
        db.DateTime,
        server_default=db.func.now(),
        onupdate=db.func.now(),
        nullable=False,
    )
    __table_args__ = (
        db.UniqueConstraint("menu_id", "branch_id", name="uq_menu_feature_branch"),
    )


class ForecastResult(db.Model):
    __tablename__ = "forecast_results"
    __bind_key__ = "dss"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    branch_id = db.Column(ID_TYPE, nullable=False, index=True)
    item_id = db.Column(ID_TYPE, nullable=False, index=True)
    window_days = db.Column(db.Integer, nullable=False)
    forecast_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    safety_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    recommended_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    created_at = db.Column(
        db.DateTime, server_default=db.func.now(), nullable=False, index=True
    )


class SupplierCriterion(db.Model):
    __tablename__ = "supplier_criteria"
    __bind_key__ = "dss"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    criterion = db.Column(db.String(40), nullable=False, unique=True)
    type = db.Column(db.String(20), nullable=False, default="benefit")
    weight = db.Column(db.Numeric(6, 4), nullable=False, default=0)
    __table_args__ = (
        db.CheckConstraint(
            "type in ('benefit','cost')", name="ck_supplier_criterion_type"
        ),
        db.CheckConstraint(
            "weight >= 0 and weight <= 1", name="ck_supplier_criterion_weight"
        ),
    )


class SupplierEvaluation(db.Model):
    __tablename__ = "supplier_evaluations"
    __bind_key__ = "dss"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    supplier_id = db.Column(ID_TYPE, nullable=False, index=True)
    item_id = db.Column(ID_TYPE, nullable=True, index=True)
    scores = db.Column(db.JSON, nullable=False, default=dict)
    total_score = db.Column(db.Numeric(8, 4), nullable=False, default=0)
    evaluated_at = db.Column(
        db.DateTime, server_default=db.func.now(), nullable=False, index=True
    )


class PriceSimulation(db.Model):
    __tablename__ = "price_simulations"
    __bind_key__ = "dss"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    menu_id = db.Column(ID_TYPE, nullable=False, index=True)
    scenario = db.Column(db.JSON, nullable=False, default=dict)
    result = db.Column(db.JSON, nullable=False, default=dict)
    created_by = db.Column(ID_TYPE, nullable=False)
    created_at = db.Column(
        db.DateTime, server_default=db.func.now(), nullable=False, index=True
    )


class MenuAnalysis(db.Model):
    __tablename__ = "menu_analysis"
    __bind_key__ = "dss"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    menu_id = db.Column(ID_TYPE, nullable=False, index=True)
    period = db.Column(db.String(20), nullable=False, default="30d")
    popularity = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    margin = db.Column(db.Numeric(6, 2), nullable=False, default=0)
    quadrant = db.Column(db.String(20), nullable=False, default="review")
    __table_args__ = (
        db.UniqueConstraint("menu_id", "period", name="uq_menu_analysis_period"),
        db.CheckConstraint(
            "quadrant in ('star','volume','potential','review')",
            name="ck_menu_analysis_quadrant",
        ),
    )


class MenuRecommendationLog(db.Model):
    __tablename__ = "menu_recommendation_logs"
    __bind_key__ = "dss"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    customer_id = db.Column(ID_TYPE, nullable=True, index=True)
    branch_id = db.Column(ID_TYPE, nullable=False, index=True)
    input = db.Column(db.JSON, nullable=False, default=dict)
    result = db.Column(db.JSON, nullable=False, default=dict)
    created_at = db.Column(
        db.DateTime, server_default=db.func.now(), nullable=False, index=True
    )
