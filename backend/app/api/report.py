import azure.functions as func
import uuid

from app.api.util import build_response, get_json_body
from app.services.database import MOCK_DB

report_bp = func.Blueprint()

@report_bp.route(route="report", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def generate_report(req: func.HttpRequest) -> func.HttpResponse:
    body = get_json_body(req)

    org_uuid = body.get("org_uuid")
    analysis_uuid = body.get("analysis_uuid")
    report_type = body.get("report_type")

    if not org_uuid or org_uuid not in MOCK_DB["orgs"]:
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not analysis_uuid or analysis_uuid not in MOCK_DB["analysis"]:
        return build_response({"error": "Valid analysis_uuid required in body"}, status_code=404)

    report_uuid = str(uuid.uuid4())

    MOCK_DB["reports"][report_uuid] = {
                                            "status":"initialized",
                                            "org_uuid":org_uuid,
                                            "analysis_uuid":analysis_uuid,
                                            "report_type":report_type,
                                            "report":{}
                                        }

    return build_response({"report_uuid": report_uuid}, status_code=201)

@report_bp.route(route="fetch-report", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def get_report(req: func.HttpRequest) -> func.HttpResponse:
    body = get_json_body(req)

    org_uuid = body.get("org_uuid")
    report_uuid = body.get('report_uuid')

    if not org_uuid or org_uuid not in MOCK_DB["orgs"]:
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not report_uuid or report_uuid not in MOCK_DB["reports"]:
        return build_response({"error": "Valid report_uuid required in body"}, status_code=404)

    report_data = MOCK_DB["reports"][report_uuid]

    return build_response(report_data)
