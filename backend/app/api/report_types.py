import azure.functions as func

from app.api.util import build_response
from app.services.database import REPORT_TYPES

report_types_bp = func.Blueprint()

@report_types_bp.route(route="report-types", methods=["GET"], auth_level=func.AuthLevel.FUNCTION)
def get_report_types(req: func.HttpRequest) -> func.HttpResponse:
    return build_response(REPORT_TYPES)
