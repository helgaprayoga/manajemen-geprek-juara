import os

from flask import Flask
from flask_cors import CORS
from flask_smorest import Api

from app.cli import register_cli
from app.core import events as _event_models  # noqa: F401
from app.core.config import get_config
from app.core.db import db, jwt
from app.core.errors import register_error_handlers
from app.core.events import init_events, start_scheduler
from app.core.logging import register_logging
from app.core.security import register_jwt_handlers
from app.health import blp as health_blp
from app.modules.announcement import models as _announcement_models  # noqa: F401
from app.modules.announcement.api import blp as announcement_blp
from app.modules.catalog import models as _catalog_models  # noqa: F401
from app.modules.catalog.api import blp as catalog_blp
from app.modules.customer import models as _customer_models  # noqa: F401
from app.modules.customer.api import blp as customer_blp
from app.modules.decision import models as _decision_models  # noqa: F401
from app.modules.decision.api import blp as decision_blp
from app.modules.distribution import models as _distribution_models  # noqa: F401
from app.modules.distribution.api import blp as distribution_blp
from app.modules.executive import models as _executive_models  # noqa: F401
from app.modules.executive.api import blp as executive_blp
from app.modules.expenses import models as _expense_models  # noqa: F401
from app.modules.expenses.api import blp as expenses_blp
from app.modules.expert import models as _expert_models  # noqa: F401
from app.modules.expert.api import blp as expert_blp
from app.modules.identity import models as _identity_models  # noqa: F401
from app.modules.identity.api import blp as identity_blp
from app.modules.inventory import models as _inventory_models  # noqa: F401
from app.modules.inventory.api import blp as inventory_blp
from app.modules.knowledge import models as _knowledge_models  # noqa: F401
from app.modules.knowledge.api import blp as knowledge_blp
from app.modules.organization import models as _organization_models  # noqa: F401
from app.modules.organization.api import blp as organization_blp
from app.modules.procurement import models as _procurement_models  # noqa: F401
from app.modules.procurement.api import blp as procurement_blp
from app.modules.reporting import models as _reporting_models  # noqa: F401
from app.modules.reporting.api import blp as reporting_blp
from app.modules.sales import models as _sales_models  # noqa: F401
from app.modules.sales.api import blp as sales_blp
from app.modules.workflow import models as _workflow_models  # noqa: F401
from app.modules.workflow.api import blp as workflow_blp
from app.modules.workforce import models as _workforce_models  # noqa: F401
from app.modules.workforce.api import blp as workforce_blp


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(
        get_config(config_name or os.getenv("FLASK_ENV", "development"))
    )
    app.json.ensure_ascii = False

    db.init_app(app)
    jwt.init_app(app)
    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
    )

    register_logging(app)
    register_jwt_handlers(jwt)
    register_cli(app)

    api = Api(app)
    api.register_blueprint(health_blp)
    api.register_blueprint(identity_blp)
    api.register_blueprint(customer_blp)
    api.register_blueprint(sales_blp)
    api.register_blueprint(organization_blp)
    api.register_blueprint(workflow_blp)
    api.register_blueprint(workforce_blp)
    api.register_blueprint(announcement_blp)
    api.register_blueprint(expenses_blp)
    api.register_blueprint(catalog_blp)
    api.register_blueprint(inventory_blp)
    api.register_blueprint(knowledge_blp)
    api.register_blueprint(procurement_blp)
    api.register_blueprint(reporting_blp)
    api.register_blueprint(decision_blp)
    api.register_blueprint(expert_blp)
    api.register_blueprint(executive_blp)
    api.register_blueprint(distribution_blp)
    register_error_handlers(app)

    init_events(app)
    start_scheduler(app)
    return app
