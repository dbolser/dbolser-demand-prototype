import azure.functions as func
import uuid

from app.api.util import build_response, get_json_body
from app.services.database import CosmosDBClient

portfolio_bp = func.Blueprint()

@portfolio_bp.route(route="portfolio", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def create_portfolio(req: func.HttpRequest) -> func.HttpResponse:
    db = CosmosDBClient()
    body = get_json_body(req)
    org_uuid = body.get('org_uuid')

    if not org_uuid or not db.org_exists(org_uuid):
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    portfolio_uuid = str(uuid.uuid4())

    db.create_portfolio(portfolio_uuid, org_uuid)

    return build_response({"portfolio_uuid": portfolio_uuid}, status_code=201)

@portfolio_bp.route(route="records", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def add_records(req: func.HttpRequest) -> func.HttpResponse:
    db = CosmosDBClient()
    body = get_json_body(req)

    org_uuid = body.get('org_uuid')
    portfolio_uuid = body.get('portfolio_uuid')
    records_data = body.get('records')

    if not portfolio_uuid or not db.portfolio_exists(portfolio_uuid):
        return build_response({"error": "Valid portfolio_uuid required in body"}, status_code=404)

    if not org_uuid or not db.org_exists(org_uuid):
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not isinstance(records_data, list):
         return build_response({"error": "'records' field must be a list"}, status_code=400)

    created_ids = []

    # Get current portfolio to append records
    portfolio = db.get_portfolio(portfolio_uuid)

    if portfolio["org_uuid"] != org_uuid:
        return build_response({"error": "Org_uuid does not match potfolio record"}, status_code=404)

    for item in records_data:
        record_uuid = str(uuid.uuid4())
        record_entry = {
            "uuid": record_uuid,
            "title": item.get("title", "Untitled"),
            "summary": item.get("summary", ""),
            "metadata": item.get("record_metadata", {})
        }

        db.create_record(record_uuid, record_entry)
        portfolio["records"].append(record_uuid)
        created_ids.append(record_uuid)

    # Update portfolio with new records list
    db.update_portfolio(portfolio_uuid, portfolio)

    return build_response({"record_uuids": created_ids}, status_code=201)

@portfolio_bp.route(route="portfolio-records", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def get_portfolio_records(req: func.HttpRequest) -> func.HttpResponse:
    db = CosmosDBClient()
    body = get_json_body(req)

    portfolio_uuid = body.get('portfolio_uuid')
    org_uuid = body.get('org_uuid')

    if not org_uuid or not db.org_exists(org_uuid):
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not portfolio_uuid or not db.portfolio_exists(portfolio_uuid):
        return build_response({"error": "Valid portfolio_uuid required in body"}, status_code=404)

    portfolio = db.get_portfolio(portfolio_uuid)

    if portfolio["org_uuid"] != org_uuid:
        return build_response({"error": "Org_uuid does not match potfolio record"}, status_code=404)


    record_uuids = portfolio["records"]
    records_list = db.get_records_by_ids(record_uuids)

    return build_response({
        "portfolio_uuid": portfolio_uuid,
        "records": records_list
    })
