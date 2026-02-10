import azure.functions as func
import uuid

from app.api.util import build_response, get_json_body
from app.services.database import MOCK_DB

portfolio_bp = func.Blueprint()

@portfolio_bp.route(route="portfolio", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def create_portfolio(req: func.HttpRequest) -> func.HttpResponse:
    body = get_json_body(req)
    org_uuid = body.get('org_uuid')

    if not org_uuid or org_uuid not in MOCK_DB["orgs"]:
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    portfolio_uuid = str(uuid.uuid4())

    MOCK_DB["portfolios"][portfolio_uuid] = {
        "org_uuid": org_uuid,
        "records": []
    }

    return build_response({"portfolio_uuid": portfolio_uuid}, status_code=201)

@portfolio_bp.route(route="records", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def add_records(req: func.HttpRequest) -> func.HttpResponse:
    body = get_json_body(req)

    org_uuid = body.get('org_uuid')
    portfolio_uuid = body.get('portfolio_uuid')
    records_data = body.get('records')

    if not portfolio_uuid or portfolio_uuid not in MOCK_DB["portfolios"]:
        return build_response({"error": "Valid portfolio_uuid required in body"}, status_code=404)

    if not org_uuid or org_uuid not in MOCK_DB["orgs"]:
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not isinstance(records_data, list):
         return build_response({"error": "'records' field must be a list"}, status_code=400)

    created_ids = []

    for item in records_data:
        record_uuid = str(uuid.uuid4())
        record_entry = {
            "uuid": record_uuid,
            "title": item.get("title", "Untitled"),
            "summary": item.get("summary", ""),
            "metadata": item.get("record_metadata", {})
        }

        MOCK_DB["records"][record_uuid] = record_entry
        MOCK_DB["portfolios"][portfolio_uuid]["records"].append(record_uuid)
        created_ids.append(record_uuid)

    return build_response({"record_uuids": created_ids}, status_code=201)

@portfolio_bp.route(route="portfolio-records", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def get_portfolio_records(req: func.HttpRequest) -> func.HttpResponse:
    body = get_json_body(req)

    portfolio_uuid = body.get('portfolio_uuid')
    org_uuid = body.get('org_uuid')

    if not org_uuid or org_uuid not in MOCK_DB["orgs"]:
        return build_response({"error": "Valid org_uuid required in body"}, status_code=404)

    if not portfolio_uuid or portfolio_uuid not in MOCK_DB["portfolios"]:
        return build_response({"error": "Valid portfolio_uuid required in body"}, status_code=404)

    record_uuids = MOCK_DB["portfolios"][portfolio_uuid]["records"]
    records_list = [MOCK_DB["records"][rid] for rid in record_uuids if rid in MOCK_DB["records"]]

    return build_response({
        "portfolio_uuid": portfolio_uuid,
        "records": records_list
    })
