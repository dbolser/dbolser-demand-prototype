import azure.functions as func
import uuid

from app.api.util import build_response, get_json_body,process_state
from app.services.database import CosmosDBClient

report_bp = func.Blueprint()

@report_bp.route(route="report", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def generate_report(req: func.HttpRequest) -> func.HttpResponse:
    db = CosmosDBClient()
    body = get_json_body(req)

    org_uuid = body.get("org_uuid")
    analysis_uuid = body.get("analysis_uuid")
    report_type = body.get("report_type")

    if not org_uuid or not db.org_exists(org_uuid):
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not analysis_uuid or not db.analysis_exists(analysis_uuid):
        return build_response({"error": "Valid analysis_uuid required in body"}, status_code=404)
    
    analysis_results = db.get_analysis(analysis_uuid)

    if analysis_results["org_uuid"] != org_uuid:
        return build_response({"error": "Org_uuid does not match analysis record"}, status_code=404)


    report_uuid = str(uuid.uuid4())

    db.create_report(report_uuid, {
        "status":process_state.init,
        "org_uuid":org_uuid,
        "analysis_uuid":analysis_uuid,
        "report_type":report_type,
        "report":{}
    })

    return build_response({"report_uuid": report_uuid}, status_code=201)

@report_bp.route(route="fetch-report", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def get_report(req: func.HttpRequest) -> func.HttpResponse:
    db = CosmosDBClient()
    body = get_json_body(req)

    org_uuid = body.get("org_uuid")
    report_uuid = body.get('report_uuid')

    if not org_uuid or not db.org_exists(org_uuid):
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not report_uuid or not db.report_exists(report_uuid):
        return build_response({"error": "Valid report_uuid required in body"}, status_code=404)

    report_data = db.get_report(report_uuid)

    if report_data["org_uuid"] != org_uuid:
        return build_response({"error": "Org_uuid does not match report record"}, status_code=404)
    
    if report_data["status"] != process_state.complete:
        return build_response({"error": "Report not ready"}, status_code=404)

    return build_response(report_data)
