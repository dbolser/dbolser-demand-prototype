import azure.functions as func

# Import all the blueprints
from app.api.analysis import analysis_bp
from app.api.demand import demand_bp
from app.api.org import org_bp
from app.api.portfolio import portfolio_bp
from app.api.report import report_bp
from app.api.report_types import report_types_bp

# Create the main app
app = func.FunctionApp()

# Register all blueprints
app.register_blueprint(analysis_bp)
app.register_blueprint(demand_bp)
app.register_blueprint(org_bp)
app.register_blueprint(portfolio_bp)
app.register_blueprint(report_bp)
app.register_blueprint(report_types_bp)
