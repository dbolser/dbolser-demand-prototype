import azure.functions as func
import uuid
import logging

from app.api.util import build_response, get_json_body,process_state
from app.services.database import CosmosDBClient

analysis_bp = func.Blueprint()

@analysis_bp.route(route="analyze", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def analyze_portfolio(req: func.HttpRequest) -> func.HttpResponse:
    db = CosmosDBClient()
    body = get_json_body(req)


    org_uuid = body.get("org_uuid")
    portfolio_uuid = body.get("portfolio_uuid")
    sources = body.get("sources")

    if not org_uuid or not db.org_exists(org_uuid):
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not portfolio_uuid or not db.portfolio_exists(portfolio_uuid):
        return build_response({"error": "Valid portfolio_uuid required in body"}, status_code=404)
    
    # Get current portfolio to append records
    portfolio = db.get_portfolio(portfolio_uuid)

    #Todo: check portfolio uuid and org uuid match
    if portfolio["org_uuid"] != org_uuid:
        return build_response({"error": "Org_uuid does not match potfolio record"}, status_code=404)
    
    #Todo: check sources




    analysis_id = str(uuid.uuid4())

    logging.info(f"Analysis {analysis_id} started by {org_uuid} using sources {sources}")

    db.create_analysis(analysis_id, {
        "status":process_state.init,
        "org_uuid":org_uuid,
        "portfolio_uuid":portfolio_uuid,
        "sources":sources,
        "analysis_results":[]
    })


    return build_response({"analysis_uuid": analysis_id}, status_code=200)

@analysis_bp.route(route="scores", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def get_portfolio_scores(req: func.HttpRequest) -> func.HttpResponse:
    db = CosmosDBClient()
    body = get_json_body(req)

    org_uuid = body.get("org_uuid")
    analysis_uuid = body.get("analysis_uuid")

    if not org_uuid or not db.org_exists(org_uuid):
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not analysis_uuid or not db.analysis_exists(analysis_uuid):
        return build_response({"error": "Valid analysis_uuid required in body"}, status_code=404)
    
    analysis_results = db.get_analysis(analysis_uuid)

    if analysis_results["org_uuid"] != org_uuid:
        return build_response({"error": "Org_uuid does not match analysis record"}, status_code=404)
    
    if analysis_results["status"] != process_state.complete:
        return build_response({"error": "Analysis not ready"}, status_code=404)


    return build_response(analysis_results)
