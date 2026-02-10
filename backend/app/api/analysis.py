import azure.functions as func
import uuid
import logging

from app.api.util import build_response, get_json_body
from app.services.database import MOCK_DB

analysis_bp = func.Blueprint()

@analysis_bp.route(route="analyze", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def analyze_portfolio(req: func.HttpRequest) -> func.HttpResponse:
    body = get_json_body(req)


    org_uuid = body.get("org_uuid")
    portfolio_uuid = body.get("portfolio_uuid")
    sources = body.get("sources")

    if not org_uuid or org_uuid not in MOCK_DB["orgs"]:
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not portfolio_uuid or portfolio_uuid not in MOCK_DB["portfolios"]:
        return build_response({"error": "Valid portfolio_uuid required in body"}, status_code=404)

    analysis_id = str(uuid.uuid4())

    logging.info(f"Analysis {analysis_id} started by {org_uuid} using sources {sources}")

    MOCK_DB['analysis'][analysis_id] = {
                                            "status":"initialized",
                                            "org_uuid":org_uuid,
                                            "portfolio_uuid":portfolio_uuid,
                                            "sources":sources,
                                            "analysis_results":[]
                                        }


    return build_response({"analysis_uuid": analysis_id}, status_code=200)

@analysis_bp.route(route="scores", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def get_portfolio_scores(req: func.HttpRequest) -> func.HttpResponse:
    body = get_json_body(req)

    org_uuid = body.get("org_uuid")
    analysis_uuid = body.get("analysis_uuid")

    if not org_uuid or org_uuid not in MOCK_DB["orgs"]:
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not analysis_uuid or analysis_uuid not in MOCK_DB["analysis"]:
        return build_response({"error": "Valid analysis_uuid required in body"}, status_code=404)

    analysis_results = MOCK_DB["analysis"][analysis_uuid]

    return build_response(analysis_results)
